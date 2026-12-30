"""Audit complete pages and preserve the lookup from a visible line to every matching ID."""

from script import *


def audit(rows, choices):
    pages = []
    issues = []
    entries = {}
    card = json.loads((enroot / "card.en.json").read_text())
    for k, r in rows.items():
        h = r["sha256"]
        if k in card:
            t = card[k]["en"]
            assert vwf.encode(t)
            entries[k] = dict(sha256=h, en=t, status="inserted")
            continue
        if h not in choices:
            assert not any(isinstance(p, str) for p in split(raw(r)))
            entries[k] = dict(sha256=h, status="controls only")
            continue
        tr = choices[h]
        entries[k] = dict(sha256=h, en=tr, status="inserted")
        if h in pages:
            continue
        pages.append(h)
        parts = split(raw(r))
        t = iter(tr.split("~"))
        col = 0
        row = 1
        for index, p in enumerate(parts):
            if isinstance(p, str):
                s = wrap(next(t))
                for i, line in enumerate(s.split("\n")):
                    if i:
                        row += 1
                        col = 0
                    col += len(vwf.line(line)) // 2
                    if col > 14 or row > 3:
                        issues.append((k, row, col, tr))
            elif p in (b"e", b"E"):
                break
            elif p == b"C":
                row = 1
                col = 0
            elif p == b"K":
                row = 0
                col = 0
            elif p == b"\n":
                if index and parts[index - 1] != b"C":
                    row += 1
                col = 0
            elif p[:1] in (b"D", b"G"):
                col += {
                    b"D0": 5,
                    b"D1": 4,
                    b"D2": 6,
                    b"DG": 6,
                    b"DW": 8,
                    b"DS": 8,
                    b"DI": 6,
                }.get(p, 1)
                if col > 14 or row > 3:
                    issues.append((k, row, col, tr))
    return entries, list(dict.fromkeys(issues))


if __name__ == "__main__":
    rows = inventory()
    entries, warnings = audit(rows, table(rows))
    print(len(entries), "entries", len(warnings), "layout warnings")
    for w in warnings[:20]:
        print(w[0:3], w[3][:70])
    if "--write" in sys.argv:
        (enroot / "records.en.json").write_text(json.dumps(entries, indent=1))
        Path("docs/layout.json").write_text(json.dumps(warnings, indent=1))
    if "--find" in sys.argv:
        query = sys.argv[sys.argv.index("--find") + 1].lower()
        for k, e in entries.items():
            if query in e.get("en", "").lower() or k.lower() == query:
                print(k, e)
