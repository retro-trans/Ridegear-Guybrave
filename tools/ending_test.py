from build import *

p = Path("work/output/Guybrave-0.1.4.bin")
dest = Path("work/source/ending-test.bin")
with p.open("rb") as f:
    f.seek(16 * 2352 + 24 + 156 + 2)
    l = int.from_bytes(f.read(4), "little")
    f.seek(l * 2352)
    b = bytearray(f.read(2352))
    a = b.index(b"GB2OP.STR;1") - 33
    z = b.index(b"GB_END.STR;1") - 33
    assert b[a + 2 : a + 6] == struct.pack("<I", 1135) and b[
        z + 2 : z + 6
    ] == struct.pack("<I", 19456)
    print(l, a, z)
    b[a + 2 : a + 18] = b[z + 2 : z + 18]
if "--write" in sys.argv:
    shutil.copyfile(p, dest)
    with dest.open("r+b") as h:
        h.seek(l * 2352)
        h.write(fix(b))
    dest.with_suffix(".cue").write_text(
        'FILE "ending-test.bin" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'
    )
