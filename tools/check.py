from messages import *
from build import fix
from script import *
from vwf import encode


def report():
    rows = inventory()
    folder = Path("work/translation/en")
    en = json.loads((folder / "card.en.json").read_text())
    disc = Path("work/output/Guybrave-0.1.4.bin")
    files, read = scan(disc)
    assert files == json.loads(Path("docs/disc.json").read_text())["files"]
    from graphics import assets

    for k, b in assets().items():
        assert read(*files[k]) == b
    choices = table(rows)
    expected, _ = repack(rows, choices)
    for file, buf in expected.items():
        assert read(*files[file]) == buf
    changed = []
    movies = {k: files[k] for k in ["GB2OP.STR", "GB_END.STR"]}
    allowed = [
        *assets(),
        "EXEDAT/MENU.BIN",
        "MSGDAT/CARDMSG.DAT",
        "SLPS_009.05",
        *json.loads((folder / "labels.en.json").read_text()),
        *expected,
    ]
    for file, edits in json.loads((folder / "labels.en.json").read_text()).items():
        buf = read(*files[file])
        for addr, (jp, t) in edits.items():
            x = int(addr, 16)
            assert buf[x : x + len(jp) * 2] == vwf.line(t, len(jp), True)
    with src.open("rb") as f, disc.open("rb") as g:
        for i in range(src.stat().st_size // 2352):
            a, b = f.read(2352), g.read(2352)
            if a == b:
                continue
            assert a[:24] == b[:24] and fix(bytearray(b)) == b
            if any(l <= i < l + n // 2048 for l, n in movies.values()):
                assert (
                    a[18] & 2
                    and a[:36] == b[:36]
                    and a[40:44] == b[40:44]
                    and a[46:56] == b[46:56]
                )
            else:
                assert any(
                    files[k][0] <= i < files[k][0] + (files[k][1] + 2047) // 2048
                    for k in allowed
                )
            changed.append(i)
        assert g.read() == b""
    assert sha(cd) == sha(disc.parent / cd.name)
    summary = {}
    for file in sorted(set(r["file"] for r in rows.values())):
        rr = list(extract(file, read(*files[file])))
        done = []
        for r in rr:
            k = r["id"]
            old = rows[k]
            if k in en:
                assert old["sha256"] == en[k]["sha256"]
                assert raw(r) == b"C" + encode(en[k]["en"]) + old["jp"][-2:].encode()
                done.append(k)
            elif old["sha256"] in choices:
                assert raw(r) == render(old, choices[old["sha256"]]), k
                done.append(k)
            else:
                assert raw(r) == raw(old)
                assert not any(isinstance(p, str) for p in split(raw(old)))
            if len(sys.argv) > 1 and sys.argv[1] in (
                k,
                str(en.get(k, {}).get("en", "")),
            ):
                print(
                    k,
                    "LBA",
                    files[file][0] + r["offset"] // 2048,
                    "offset",
                    r["offset"],
                    "tokens",
                    repr(r["tokens"]),
                    en.get(k),
                )
        summary[file] = dict(entries=len(rr), inserted=done)
    assert sum(x["entries"] for x in summary.values()) == len(rows)
    assert sum(len(x["inserted"]) for x in summary.values()) == len(en) + sum(
        r["sha256"] in choices for r in rows.values()
    )
    print(len(rows), sum(len(x["inserted"]) for x in summary.values()), len(changed))
    if "--write" in sys.argv:
        Path("docs/coverage.json").write_text(
            json.dumps(
                dict(
                    version="0.1.4",
                    sha256=sha(disc),
                    changed_sectors=len(changed),
                    archives=summary,
                    next_batch="Runtime and graphics audit",
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    report()
