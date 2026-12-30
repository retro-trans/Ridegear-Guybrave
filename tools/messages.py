from disc import *
import struct, collections, re


def extract(name, b):
    u = lambda i: struct.unpack_from("<I", b, i)[0]
    if len(b) < 8 or not 0 < u(0) < 256 or u(4) != 4 + 4 * u(0):
        return
    offsets = list(struct.unpack_from("<%dI" % u(0), b, 4)) + [len(b)]
    for j, (a, z) in enumerate(zip(offsets, offsets[1:])):
        if a + 14 > z or z > len(b):
            continue
        n = u(a)
        if not 0 < n < 5000 or a + 8 + 6 * n > z:
            continue
        t = a + 8 + 2 * n
        if u(t) != 8 + 6 * n:
            continue
        ptr = [a + u(t + i * 4) for i in range(n)]
        assert ptr == sorted(ptr) and ptr[-1] < z, (name, j)
        ends = dict(zip(sorted(set(ptr)), sorted(set(ptr))[1:] + [z]))
        for i, x in enumerate(ptr):
            mid = struct.unpack_from("<H", b, a + 8 + i * 2)[0]
            raw = b[x : ends[x]].rstrip(b"\0")
            s = raw.decode("cp932", "surrogateescape")
            assert s.encode("cp932", "surrogateescape") == raw
            yield dict(
                id=f"{name}:{j}:{mid}",
                file=name,
                group=j,
                index=i,
                offset=x,
                size=len(raw),
                pointer=t + i * 4,
                base=a,
                sha256=hashlib.sha256(raw).hexdigest(),
                jp=s,
                tokens=re.findall(r"[\x00-\x7f]+", s),
            )


def inventory():
    records = {}
    for p in root.rglob("*"):
        if (
            p.is_file()
            and p.relative_to(root).as_posix()
            in json.load(open("docs/disc.json"))["files"]
        ):
            for r in extract(p.relative_to(root).as_posix(), p.read_bytes()):
                assert r["id"] not in records, r["id"]
                records[r["id"]] = r
    return records


if __name__ == "__main__":
    rows = inventory()
    print(
        len(rows),
        len(set(r["jp"] for r in rows.values())),
        collections.Counter(k.split("/")[0] for k in rows),
    )
    if "--write" in sys.argv:
        (root / "records.json").write_text(json.dumps(rows, indent=1))
    else:
        for r in list(rows.values())[:2]:
            print(r["id"], r["offset"], r["tokens"])
