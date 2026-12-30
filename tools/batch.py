from script import *

rows = inventory()
g = groups(rows)
for name in sys.argv[1:]:
    rs = g[name]
    lines = (enroot / (name + ".txt")).read_text(encoding="utf8").splitlines()
    if len(rs) != len(lines):
        print(name, len(rs), len(lines))
        continue
    d = {}
    for i, (r, line) in enumerate(zip(rs, lines)):
        try:
            render(r, line)
        except Exception as e:
            print(name, i, e)
            break
        d[r["id"]] = dict(en=line, sha256=r["sha256"])
    else:
        print(name, len(d), lines[0])
        (enroot / (name + ".en.json")).write_text(json.dumps(d, indent=1))
ch = table(rows)
print("matched", sum(r["sha256"] in ch for r in rows.values()))
repack(rows, ch)
