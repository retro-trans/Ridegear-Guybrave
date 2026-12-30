from disc import *
import struct
import numpy as np
from PIL import Image, ImageDraw


def decode(b):
    magic, mode = struct.unpack_from("<II", b)
    if magic != 16 or mode not in (2, 8, 9):
        return
    i = 8
    if mode & 8:
        size, x, y, w, h = struct.unpack_from("<I4H", b, i)
        pal = np.frombuffer(b, "<u2", w * h, i + 12).reshape(h, w)
        i += size
    size, x, y, w, h = struct.unpack_from("<I4H", b, i)
    if mode == 2:
        a = np.frombuffer(b, "<u2", w * h, i + 12).reshape(h, w)
    else:
        a = np.frombuffer(b, "u1", w * 2 * h, i + 12).reshape(h, w * 2)
        if mode == 8:
            a = np.stack((a & 15, a >> 4), axis=2).reshape(h, w * 4)
        a = pal[0][a]
    return Image.fromarray(
        np.stack([(a >> c & 31) * 8 for c in [0, 5, 10]], axis=2).astype("u1")
    )


if __name__ == "__main__":
    paths = list(root.rglob("*.TIM"))
    out = Image.new("RGB", (800, 130 * ((len(paths) + 3) // 4)))
    d = ImageDraw.Draw(out)
    for k, p in enumerate(paths):
        im = decode(p.read_bytes())
        if im:
            im.thumbnail((199, 112))
            x = k % 4 * 200
            y = k // 4 * 130
            out.paste(im, (x, y))
            d.text((x, y + 113), p.name)
    out.save(root / "tim.png")
