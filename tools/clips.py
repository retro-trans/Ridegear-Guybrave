from disc import *

files, _ = scan(src)
with src.open("rb") as f:
    for k, (l, n) in files.items():
        if not k.endswith(".STR"):
            continue
        f.seek(l * 2352)
        print(k, l, n // 2048)
        if "--write" in sys.argv:
            (root / k).write_bytes(f.read(n // 2048 * 2352))
