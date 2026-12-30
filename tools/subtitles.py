from build import fix
from disc import *
import re, struct, numpy as np, functools
from PIL import Image, ImageDraw, ImageFont
from vwf import fusion, RAMP

tables = (root / "mpeg12data.c").read_text(encoding="utf8")


def table(name):
    s = tables.split(" " + name + "[")[1].split("};")[0].split("=")[1]
    return [int(n, 0) for n in re.findall("0x[0-9a-f]+|[0-9]+", s)]


vl = table("ff_mpeg1_vlc_table")
codes = [format(n, "0%db" % k) for n, k in zip(vl[::2], vl[1::2])]
ac = dict(zip(zip(table("ff_mpeg12_run"), table("ff_mpeg12_level")), codes))
unit = re.compile("(?:" + "|".join(c + "." for c in codes[:-2]) + "|000001.{16})")
block = re.compile(".{10}(?:" + unit.pattern + ")*10")
matrix = np.array(table("ff_mpeg1_default_intra_matrix")).reshape(8, 8)
matrix[0, 0] = 2
idx = np.arange(8)
D = np.cos(np.pi / 16 * idx[:, None] * (idx * 2 + 1)) * 0.5
D[0] /= 2**0.5
zig = sorted(
    range(64),
    key=lambda i: (i // 8 + i % 8, i // 8 if (i // 8 + i % 8) % 2 else -(i // 8)),
)


def word(i):
    return format(int(i) & 1023, "010b")


def coeff(a, q, threshold):
    v = D @ (a.astype(float) - 128) @ D.T
    out = [word(round(v[0, 0] / 2))]
    vals = (v * 8 / (matrix * q)).ravel()
    run = 0
    for i in zig[1:]:
        n = round(vals[i]) if abs(v.ravel()[i]) > threshold else 0
        if not n:
            run += 1
            continue
        c = ac.get((run, abs(n)))
        out.append(
            c + str(int(n < 0)) if c else "000001" + format(run, "06b") + word(n)
        )
        run = 0
    return "".join(out) + "10"


@functools.lru_cache(None)
def stripe(text, q, threshold):
    lines = text.split("|")
    img = Image.new("L", (320, 16 * len(lines)), 24)
    d = ImageDraw.Draw(img)
    for j, s in enumerate(lines):
        font = fusion()
        assert d.textlength(s, font) <= 306, s
        d.fontmode = "1"
        d.text((161, 16 * j - 1), s, anchor="ma", font=font, fill=0)
        d.text((160, 16 * j - 2), s, anchor="ma", font=font, fill=240, stroke_width=0)
    for y in range(img.height):
        row = img.crop((0, y, 320, y + 1))
        img.paste(
            row.point(lambda v: round(240 * RAMP[y % 16] / 31) if v > 24 else v), (0, y)
        )
    a = np.asarray(img)
    out = {}
    for x in range(20):
        for y in range(len(lines)):
            i = (x * 14 + 14 - len(lines) + y) * 6
            out[i] = out[i + 1] = "000000000010"
            for k in range(4):
                xx = x * 16 + k % 2 * 8
                yy = y * 16 + k // 2 * 8
                out[i + 2 + k] = coeff(a[yy : yy + 8, xx : xx + 8], q, threshold)
    return out


def rewrite(buf, text):
    size, magic, q, ver = struct.unpack_from("<4H", buf)
    assert (ver, magic) == (2, 0x3800)
    bits = np.unpackbits(np.frombuffer(buf[8:], "<u2").byteswap().view("u1"))
    s = (bits + 48).tobytes().decode()
    blocks = []
    p = 0
    for i in range(1680):
        m = block.match(s, p)
        assert m, (i, p)
        blocks.append(m[0])
        p = m.end()
    assert s[p : p + 10] == "0111111111", s[p : p + 32]
    for t in [5, 12, 20]:
        for i, b in stripe(text, q, t).items():
            blocks[i] = b
        res = "".join(blocks) + "0111111111"
        if len(res) <= (len(buf) - 8) * 8:
            break
    extra = len(res) - (len(buf) - 8) * 8
    if extra > 0:
        reserved = stripe(text, q, t)
        cuts = []
        for i, b in enumerate(blocks):
            if i in reserved:
                continue
            parts = list(unit.finditer(b, 10, len(b) - 2))
            for depth, part in enumerate(reversed(parts[4:])):
                cuts.append((depth, -len(b), i, part.start(), len(part[0])))
        for _, _, i, p, sz in sorted(cuts):
            blocks[i] = blocks[i][:p] + "10"
            extra -= sz
            if extra <= 0:
                break
        res = "".join(blocks) + "0111111111"
    assert len(res) <= (len(buf) - 8) * 8, (text, len(res), q)
    count = sum(2 + len(unit.findall(b, 10, len(b) - 2)) for b in blocks)
    length = (count + 63) // 64 * 32
    assert length < 0x8000
    packed = (
        np.packbits(
            np.frombuffer(res.ljust((len(res) + 31) // 32 * 32, "0").encode(), "u1")
            - 48
        )
        .view("<u2")
        .byteswap()
        .tobytes()
    )
    return struct.pack("<H", length) + buf[2:8] + packed, t


def burn(name, cues, limit=None):
    b = bytearray((root / (name + ".STR")).read_bytes())
    stats = []
    for i in range(0, len(b), 2352):
        if b[i + 24 : i + 30] != b"\x60\x01\x01\x80\0\0":
            continue
        n, frame = struct.unpack_from("<HI", b, i + 30)
        text = next(
            (s for start, end, s in cues if start <= (frame - 1) / 15 < end), None
        )
        if text is None:
            continue
        slots = []
        j = i
        while len(slots) < n:
            if b[j + 18] & 2:
                slots.append(j)
            j += 2352
        buf = b"".join(b[x + 56 : x + 2072] for x in slots)
        result, t = rewrite(buf, text)
        stats.append(t)
        for k, x in enumerate(slots):
            sec = b[x : x + 2352]
            assert struct.unpack_from("<I", sec, 32)[0] == frame
            sec[44:46] = result[:2]
            struct.pack_into("<I", sec, 36, len(result))
            sec[56:2072] = result[k * 2016 : (k + 1) * 2016].ljust(2016, b"\0")
            b[x : x + 2352] = fix(sec)
        if limit and len(stats) >= limit:
            break
    print(name, len(stats), max(stats), flush=True)
    return b


if __name__ == "__main__":
    for name, cues in json.load(open("work/translation/en/clips.en.json")).items():
        if not cues:
            continue
        b = burn(name, cues, None if "--all" in sys.argv else 1)
        if "--write" in sys.argv:
            (root / (name + ".en.str")).write_bytes(b)
