from pathlib import Path
import struct, re
from PIL import Image, ImageFont, ImageDraw
from keystone import Ks, KS_ARCH_MIPS, KS_MODE_MIPS32

folder = Path(__file__).parent / "font"
alphabet = (
    " ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?'-:()/+%&"
    + '"'
    + "#*="
)
assert len(alphabet) == 80, len(alphabet)


def fusion():
    return ImageFont.truetype(
        str(folder / "fusion12/fusion-pixel-12px-proportional-latin.otf"), 12
    )


# Getter Robo Daikessen's white ramp quantized to three shades.
RAMP = [31, 31, 31, 31, 31, 28, 28, 28, 28, 24, 24, 24, 24, 24, 24, 24]


def makefont():
    face = fusion()
    out = bytearray()
    for ch in alphabet:
        if ch == " ":
            out.extend(bytes(15) + bytes([4]))
            continue
        im = Image.new("1", (24, 20))
        ImageDraw.Draw(im).text((1, -2), ch, font=face, fill=1)
        x, top, z, bottom = im.getbbox()
        assert top >= 1 and bottom <= 14
        w = z - x
        if ch == "W":
            # The native nine-column W needs a compact form for the byte-wide strip.
            out.extend(
                [0] * top
                + [0x82] * 3
                + [0x92] * 3
                + [0x54, 0x54, 0x28]
                + [0] * (15 - top - 9)
            )
            w = 7
        else:
            assert w <= 8
            out.extend(
                sum(im.getpixel((x + i, j)) << (7 - i) for i in range(w))
                for j in range(15)
            )
        out.append(w + 1)
    return bytes(out)


font = makefont()


def width(s):
    return sum(font[alphabet.index(c) * 16 + 15] for c in s)


def line(s, limit=15, pad=False):
    count = max((len(s) + 1) // 2, (width(s) + 15) // 16)
    assert count <= limit, (s, count)
    b = bytearray()
    for i in range(limit if pad else count):
        a, c = s[2 * i : 2 * i + 2].ljust(2)
        v = alphabet.index(a) * 80 + alphabet.index(c)
        b.extend([0xA0 + (32 if not i else 0) + v // 200, 48 + v % 200])
    return bytes(b)


def encode(s):
    return b"\n".join(line(t) for t in s.split("\n"))


def draw(im, xy, s):
    x, y = xy
    for ch in s:
        idx = alphabet.index(ch) * 16
        for j, row in enumerate(font[idx : idx + 15]):
            for i in range(8):
                if row & (128 >> i):
                    im.putpixel((x + i + 1, y + j + 1), (41,) * 3)
                    im.putpixel((x + i, y + j), (RAMP[j] * 255 // 31,) * 3)
        x += font[idx + 15]


def preview():
    im = Image.open("work/ui/load-jp.png").convert("RGB")
    d = ImageDraw.Draw(im)
    d.rectangle((116, 21, 208, 63), fill=(40, 12, 67))
    d.rectangle((36, 160, 290, 221), fill=(27, 17, 65))
    for x, y, s in [
        (118, 24, "Solo"),
        (118, 46, "Duo"),
        (40, 163, "1 player"),
        (40, 180, "Load slot 1"),
    ]:
        draw(im, (x, y), s)
    im.save("work/ui/vwf-sim.png")
    im = Image.new("RGB", (320, 240), (28, 18, 65))
    for i, s in enumerate(
        [
            "Check slot 1. Leave card in.",
            "Don't remove the memory card!",
            "Save?   Yes / No",
            "Willy, MM, Ill, 100% + 5",
            "Black Harpy unlocked!",
            alphabet[:26],
            alphabet[26:52],
            alphabet[52:],
        ]
    ):
        print(s, width(s))
        draw(im, (16, 12 + 24 * i), s)
    im.save("work/ui/vwf-test.png")


if __name__ == "__main__":
    preview()


def install(exe):
    b = bytearray(exe[2048:])
    asm = Ks(KS_ARCH_MIPS, KS_MODE_MIPS32)
    code = bytes(asm.asm((folder / "render.s").read_text(), addr=0x80012600)[0])
    print("font", len(font), "hook", len(code))
    assert len(font) == 1280 and len(code) <= 0x360
    # Preserve pointers to development paths by mapping to the retail ISO names.
    for m in re.finditer(rb"\\KD\\GEARDATA[^\0]+", bytes(b)):
        if not 0x20FC <= m.start() < 0x2960:
            continue
        new = b.find(m[0][3:] + b";1\0")
        assert 0 <= new < 0x2000, m[0]
        addr = struct.pack("<I", 0x80010000 + m.start())
        for ref in re.finditer(re.escape(addr), bytes(b)):
            if ref.start() % 4 == 0:
                struct.pack_into("<I", b, ref.start(), 0x80010000 + new - 3)
    # All three loaders copy from source+3. Only add the ISO suffix if absent.
    guard = bytes(
        asm.asm(
            """.set noreorder
 move $t0,$a0
 loop:
 lbu $t1,0($t0)
 addiu $t0,$t0,1
 bne $t1,$zero,loop
 nop
 lbu $t1,-3($t0)
 addiu $t2,$zero,59
 beq $t1,$t2,done
 move $v0,$a0
 j 0x800ace80
 nop
 done:
 jr $ra
 nop""",
            addr=0x80012800,
        )[0]
    )
    assert len(code) <= 512
    b[0x2800 : 0x2800 + len(guard)] = guard
    for off in (0x8EEC, 0x914C, 0x939C):
        assert struct.unpack_from("<I", b, off)[0] == 0xC000000 + 0xACE80 // 4
        struct.pack_into("<I", b, off, 0xC000000 + 0x12800 // 4)
    shade = bytes(asm.asm((folder / "shade.s").read_text(), addr=0x80012840)[0])
    assert len(guard) <= 64 and len(shade) <= 0x120
    b[0x2840 : 0x2840 + len(shade)] = shade
    # Inventory help uses the middle CLUT. Keep the same ramp across all
    # three text CLUTs, including shadow pixels at index 7.
    for offset in (0xA5BF4, 0xA5C14, 0xA5C34):
        expected = (
            "0000ffffc698e79c08a129a5"
            if offset == 0xA5C14
            else "0000ffff1ffc1f80e08300fc"
        )
        assert exe[offset : offset + 12].hex() == expected
        for i, level in [(2, 28), (5, 24), (7, 5)]:
            struct.pack_into("<H", b, offset - 2048 + 2 * i, 0x8000 | level * 1057)
    b[0x2100:0x2600] = font
    b[0x2600 : 0x2600 + len(code)] = code
    assert b[0x574EC:0x574F4].hex() == "e8ffbd271000bfaf"
    struct.pack_into("<II", b, 0x574EC, 0x08000000 + 0x12600 // 4, 0)
    return exe[:2048] + b
