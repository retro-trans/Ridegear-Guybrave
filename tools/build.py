from messages import *
import shutil, subprocess


def lut(i):
    for _ in range(8):
        i = (i >> 1) ^ ((i & 1) * 0xD8018001)
    return i


crc = list(map(lut, range(256)))
fw = [(i << 1) ^ (0x11D if i >= 128 else 0) for i in range(256)]
bw = {i ^ v: i for i, v in enumerate(fw)}


def ecc(b, n, m, s, k):
    out = bytearray(2 * n)
    for i in range(n):
        j = (i // 2) * s + (i % 2)
        a = c = 0
        for _ in range(m):
            a ^= b[j]
            c ^= b[j]
            a = fw[a]
            j = (j + k) % (n * m)
        a = bw[fw[a] ^ c]
        out[i] = a
        out[n + i] = a ^ c
    return out


def fix(b):
    assert b[15] == 2 and not b[18] & 32
    x = 0
    for c in b[16:2072]:
        x = (x >> 8) ^ crc[(x ^ c) & 255]
    b[2072:2076] = struct.pack("<I", x)
    d = bytes(4) + b[16:2076]
    b[2076:2248] = ecc(d, 86, 24, 2, 86)
    b[2248:] = ecc(d + b[2076:2248], 52, 43, 86, 88)
    return b


def encode(s):
    return "".join(
        "　" if c == " " else c if c == "\n" else chr(ord(c) + 0xFEE0) for c in s
    ).encode("cp932")


def card(rows, lines):
    assert len(rows) == len(lines)
    out = {}
    for r, line in zip(rows, lines):
        line = line.replace("|", "\n")
        assert re.fullmatch(r"C[^\x00-\x09\x0b-\x7f]+[Ee]\n", r["jp"])
        out[r["id"]] = dict(en=line, sha256=r["sha256"])
    return out


import vwf, script

if __name__ == "__main__":
    encode = vwf.encode
    name = "MSGDAT/CARDMSG.DAT"
    rows = [r for r in inventory().values() if r["file"] == name]
    path = Path("work/translation/en/card.en.json")
    data = (
        card(rows, path.with_name("card.txt").read_text().splitlines())
        if "--draft" in sys.argv
        else json.loads(path.read_text())
    )
    b = bytearray((root / name).read_bytes())
    pos = rows[0]["offset"]
    for r in rows:
        item = data[r["id"]]
        assert item["sha256"] == r["sha256"]
        s = item["en"]
        assert max(map(len, s.splitlines())) <= 30 and len(s.splitlines()) <= 3, s
        raw = b"C" + encode(s) + r["jp"][-2:].encode()
        struct.pack_into("<I", b, r["pointer"], pos - r["base"])
        b[pos : pos + len(raw)] = raw
        pos += len(raw)
    print(len(rows), data[rows[0]["id"]], pos, "of", len(b))
    files, read = scan(src)
    l, n = files[name]
    assert pos <= n and len(b) == n
    b[pos:] = bytes(n - pos)
    import graphics

    changes = {
        **graphics.assets(),
        name: b,
        "SLPS_009.05": vwf.install((root / "SLPS_009.05").read_bytes()),
    }
    allrows = inventory()
    newfiles, stats = script.repack(allrows, script.table(allrows))
    changes.update(newfiles)
    print(len(newfiles), "archives", min(stats.values()), "minimum free bytes")
    for file, edits in json.load(
        open(path.with_name("menu.en.json"), encoding="utf8")
    ).items():
        overlay = bytearray(read(*files[file]))
        for addr, (original, en) in edits.items():
            x = int(addr, 16)
            old = original.encode("cp932")
            nchar = len(en) // 2
            new = b"".join(
                vwf.line(en[i : i + nchar].rstrip(), nchar, True) for i in [0, nchar]
            )
            if addr == "148":
                new = b"".join(
                    vwf.line(p + "P", 3, True) + vwf.line("Slot " + p, 5, True)
                    for p in "12"
                )
            print(file, addr, en)
            assert len(old) == len(new) and overlay[x : x + len(old)] == old
            overlay[x : x + len(old)] = new
        changes[file] = overlay
    for file, edits in json.loads(path.with_name("labels.en.json").read_text()).items():
        overlay = bytearray(changes.get(file, read(*files[file])))
        for addr, (original, en) in edits.items():
            x = int(addr, 16)
            old = original.encode("cp932")
            new = vwf.line(en, len(original), True)
            assert len(old) == len(new) and overlay[x : x + len(old)] == old, (
                file,
                addr,
            )
            overlay[x : x + len(old)] = new
        changes[file] = overlay
    for x, count, en in [
        (0x4DC1, 13, "Closed in the demo."),
        (0x4DE3, 9, "! Press it!"),
        (0x4DF8, 12, "Message ID missing"),
        (0x4E14, 7, "Missing code"),
    ]:
        m = changes["SLPS_009.05"]
        assert m[x + count * 2] in b"Me", hex(x)
        m[x : x + count * 2] = vwf.line(en, count, True)
    if "--write" not in sys.argv:
        sys.exit()
    if "--draft" in sys.argv:
        path.write_text(json.dumps(data, indent=2))
    for p in (src, cd):
        assert sha(p) == json.load(open("docs/disc.json"))["hashes"][p.name]
    folder = Path("work/output")
    dest = folder / "Guybrave-0.8.0.bin"
    folder.mkdir(parents=True, exist_ok=True)
    licenses = vwf.folder / "fusion12"
    shutil.copyfile(licenses / "OFL.txt", folder / "OFL.txt")
    shutil.copytree(licenses / "LICENSES", folder / "LICENSES", dirs_exist_ok=True)
    shutil.copyfile(src, dest)
    with dest.open("r+b") as h:
        for stem in ["GB2OP", "GB_END"]:
            lba, size = files[stem + ".STR"]
            movie = (root / (stem + ".en.str")).read_bytes()
            assert len(movie) == size // 2048 * 2352
            h.seek(lba * 2352)
            h.write(movie)
        for file, buf in changes.items():
            sector, length = files[file]
            assert len(buf) == length
            for i in range(0, length, 2048):
                off = (sector + i // 2048) * 2352
                h.seek(off)
                q = bytearray(h.read(2352))
                part = buf[i : i + 2048]
                if q[24 : 24 + len(part)] == part:
                    continue
                assert fix(q.copy()) == q
                q[24 : 24 + len(part)] = part
                h.seek(off)
                h.write(fix(q))
    for file, buf in changes.items():
        assert scan(dest)[1](*files[file]) == buf
    cue = next(Path(".").glob("*.cue")).read_text().replace(src.name, dest.name)
    shutil.copyfile(cd, folder / cd.name)
    dest.with_suffix(".cue").write_text(cue)
    got = scan(dest)[1](l, n)
    assert got == b
    for r in extract(name, got):
        assert r["jp"].encode("cp932", "surrogateescape")[1:-2] == encode(
            data[r["id"]]["en"]
        )
    print(sha(dest))
