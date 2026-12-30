from messages import *
import vwf

enroot = Path("work/translation/en")


def split(raw):
    i = 0
    parts = []
    while i < len(raw):
        start = i
        if raw[i] >= 128:
            while i < len(raw):
                if raw[i] >= 128:
                    i += 2
                elif raw[i] == 10 and i + 1 < len(raw) and raw[i + 1] >= 128:
                    i += 1
                else:
                    break
            parts.append(raw[start:i].decode("cp932"))
        else:
            i += 1 + {84: 4, 70: 1, 78: 1, 68: 1, 71: 1}.get(raw[i], 0)
            parts.append(raw[start:i])
    return parts


def wrap(s, cap=14):
    lines = []
    for text in s.split("|"):
        line = ""
        prefix = text[: len(text) - len(text.lstrip())]
        for word in text.lstrip().split(" "):
            test = line + " " + word if line else prefix + word
            if len(test) > cap * 2 or vwf.width(test) > cap * 16:
                assert line, (s, word)
                lines.append(line)
                line = word
            else:
                line = test
        lines.append(line)
    return "\n".join(lines)


def raw(r):
    return r["jp"].encode("cp932", "surrogateescape")


def groups(rows):
    unique = {}
    for r in rows.values():
        if r["file"] == "MSGDAT/CARDMSG.DAT":
            continue
        parts = split(raw(r))
        if not any(isinstance(x, str) for x in parts):
            continue
        unique.setdefault(r["sha256"], r)
    out = collections.defaultdict(list)
    for r in unique.values():
        name = r["file"].split("/")[-1].split(".")[0]
        if name.startswith("MSG_") and r["group"] < 3:
            name = ["common", "location", "items"][r["group"]]
        out[name].append(r)
    return out


def table(rows):
    choices = {}
    for name, rs in groups(rows).items():
        path = enroot / (name + ".en.json")
        if not path.exists():
            continue
        for k, v in json.loads(path.read_text()).items():
            assert rows[k]["sha256"] == v["sha256"]
            choices[v["sha256"]] = v["en"]
    return choices


def render(r, en):
    parts = split(raw(r))
    ns = sum(isinstance(x, str) for x in parts)
    texts = en.split("~")
    assert ns == len(texts), (r["id"], parts, texts)
    it = iter(texts)
    out = bytearray()
    for p in parts:
        if isinstance(p, str):
            s = wrap(next(it))
            assert s.count("\n") <= 2, (r["id"], s)
            if (
                r["file"].startswith("SHPDAT/")
                and "|" in en
                and len(s.splitlines()) == len(p.splitlines())
            ):
                out.extend(
                    b"\n".join(
                        (b"\x81\x40" * 2 if jp.startswith("\u3000\u3000") else b"")
                        + vwf.line(t)
                        for jp, t in zip(p.splitlines(), s.splitlines())
                    )
                )
            else:
                out.extend(vwf.encode(s))
        else:
            out.extend(p)
    return bytes(out)


def repack(rows, choices):
    changes = {}
    stats = {}
    for file in sorted(set(r["file"] for r in rows.values())):
        if file == "MSGDAT/CARDMSG.DAT":
            continue
        b = bytearray((root / file).read_bytes())
        rr = list(extract(file, b))
        if not any(r["sha256"] in choices for r in rr):
            continue
        for j in sorted(set(r["group"] for r in rr)):
            group = [r for r in rr if r["group"] == j]
            start = group[0]["offset"]
            end = struct.unpack_from("<I", b, 8 + j * 4)[0] if j + 1 < b[0] else len(b)
            pos = start
            seen = {}
            for r in group:
                h = r["sha256"]
                chunk = render(r, choices[h]) if h in choices else raw(r)
                if r["offset"] not in seen:
                    seen[r["offset"]] = pos
                    b[pos : pos + len(chunk)] = chunk
                    pos += len(chunk)
                struct.pack_into("<I", b, r["pointer"], seen[r["offset"]] - r["base"])
            if pos > end and "batch.py" in sys.argv[0]:
                print(file, j, pos - end)
                break
            assert pos <= end, (file, j, pos - end)
            stats[file, j] = end - pos
            b[pos:end] = bytes(end - pos)
        changes[file] = b
    return changes, stats


if __name__ == "__main__":
    rows = inventory()
    g = groups(rows)
    if len(sys.argv) == 1:
        print({k: len(v) for k, v in g.items()})
    else:
        name = sys.argv[1]
        rs = g[name]
        if "--import" in sys.argv:
            lines = (
                (enroot / (name + ".txt"))
                .read_text(encoding="utf8")
                .strip()
                .splitlines()
            )
            d = {}
            for r, line in zip(rs, lines, strict=True):
                render(r, line)
                d[r["id"]] = dict(en=line, sha256=r["sha256"])
            print(name, len(d), next(iter(d.items())))
            (enroot / (name + ".en.json")).write_text(json.dumps(d, indent=1))
        else:
            for i, r in enumerate(rs):
                if i >= int(sys.argv[2] if len(sys.argv) > 2 else 0) and i < int(
                    sys.argv[3] if len(sys.argv) > 3 else 9999
                ):
                    print(
                        i,
                        "~".join(
                            x.replace("\n", "")
                            for x in split(raw(r))
                            if isinstance(x, str)
                        ),
                    )
