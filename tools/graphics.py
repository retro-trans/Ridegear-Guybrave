from tim import *
from vwf import fusion, line, RAMP
from build import encode


def typeset(b, offset, lines, leading):
    # Generate a new 4bpp text page against the original CLUT.
    header = struct.unpack_from("<III", b, offset)
    assert header == (16, 8, 44)
    w, h = struct.unpack_from("<HH", b, offset + 60)
    w *= 4
    palette = np.frombuffer(b, "<u2", 16, offset + 20)
    white = int(np.argmax(palette & 31))
    assert (palette[white] & 31) == 31 and (palette[15] & 31) == 0
    font = fusion()
    # Each standalone page owns a 16-entry palette.
    levels = [31, 28, 24, 5]
    palette[:4] = [n * 1057 for n in levels]
    pixels = np.full((h, w), 15, dtype="u1")
    for i, t in enumerate(lines):
        strip = Image.new("1", (w, 16))
        d = ImageDraw.Draw(strip)
        assert d.textlength(t, font) <= w - 8, t
        d.text((w // 2, -2), t, anchor="ma", font=font, fill=1)
        y = (h - leading * (len(lines) - 1)) // 2 + i * leading - 8
        assert 0 <= y and y + 16 <= h
        mask = np.asarray(strip)
        tile = pixels[y : y + 16]
        tile[1:, 1:][mask[:-1, :-1]] = 3
        for j in range(16):
            tile[j, mask[j]] = levels.index(RAMP[j])
    payload = (pixels[:, 0::2] | pixels[:, 1::2] << 4).tobytes()
    b[offset + 64 : offset + 64 + len(payload)] = payload


def assets():
    data = json.loads(Path("work/translation/en/graphics.en.json").read_text())
    names = ["FIXDAT/CAUTION.TIM", "FIXDAT/YOKOKU.DAT", "EXEDAT/CARD.BIN"]
    pages, cast, card = [bytearray((root / name).read_bytes()) for name in names]
    typeset(pages, 0, data["caution"], 18)
    for i, a in enumerate(struct.unpack_from("<3I", cast, 4)):
        typeset(cast, a, data["cast"][i], 32)
    for i, title in enumerate(data["card"]):
        off = 16 + i * 60
        s = "GUYBRAVE" + (" VS: " + title if title else "")
        assert len(s) <= 28 and card[off : off + 4] == bytes.fromhex("834b8343")
        card[off : off + 56] = encode(s.ljust(28))
    return dict(zip(names, [pages, cast, card]))


if __name__ == "__main__":
    for name, b in assets().items():
        print(name, len(b))
        if name.endswith(".TIM"):
            decode(b).save("work/ui/caution.png")
        if name.endswith(".DAT"):
            for i, a in enumerate(struct.unpack_from("<3I", b, 4)):
                decode(b[a:]).save(f"work/ui/cast{i}.png")
