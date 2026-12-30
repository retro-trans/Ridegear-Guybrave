from pathlib import Path
import hashlib, json, sys

src, cd = sorted(Path(".").glob("*Track *.bin"))
root = Path("work/source")


def sha(p):
    return hashlib.file_digest(p.open("rb"), "sha256").hexdigest()


def scan(p):
    f = p.open("rb")

    def read(l, n):
        f.seek(l * 2352)
        return b"".join(f.read(2352)[24:2072] for _ in range((n + 2047) // 2048))[:n]

    files = {}

    def walk(r, name):
        l = int.from_bytes(r[2:6], "little")
        n = int.from_bytes(r[10:14], "little")
        if r[25] & 2:
            b = read(l, n)
            i = 0
            while i < n:
                if not b[i]:
                    i = (i // 2048 + 1) * 2048
                    continue
                d = b[i : i + b[i]]
                i += len(d)
                if d[33] > 1:
                    walk(d, name + "/" + d[33 : 33 + d[32]].decode().split(";")[0])
        else:
            files[name[1:]] = [l, n]

    v = read(16, 2048)
    walk(v[156:], "")
    return files, read


if __name__ == "__main__":
    files, read = scan(src)
    manifest = Path("docs/disc.json")
    info = dict(hashes={p.name: sha(p) for p in (src, cd)}, files=files)
    if manifest.exists() and json.loads(manifest.read_text()) != info:
        raise ValueError("Disc differs from the project baseline")
    print(info["hashes"], len(files), "files")
    if "--write" not in sys.argv:
        sys.exit()
    manifest.write_text(json.dumps(info, indent=1))
    for name, (l, n) in files.items():
        if n < 16000000 and not name.endswith((".STR", ".XA")):
            p = root / name
            p.parent.mkdir(exist_ok=True, parents=True)
            p.write_bytes(read(l, n))
