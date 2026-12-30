from disc import *
import subprocess, tempfile


def patch(tool):
    out = Path("work/output")
    build = out / "Guybrave-0.1.4.bin"
    target = build.with_suffix(".xdelta")
    assert sha(src) == json.load(open("docs/disc.json"))["hashes"][src.name]

    def run(*args):
        subprocess.run([tool, "-f", *args], check=True)

    print(src, build, target)
    if "--write" not in sys.argv:
        return
    run("-e", "-s", src, build, target)
    with tempfile.TemporaryDirectory(dir=out) as d:
        p = Path(d) / "verify.bin"
        run("-d", "-s", src, target, p)
        assert sha(p) == sha(build)
        print(sha(p), target.stat().st_size)


if __name__ == "__main__":
    patch(sys.argv[1])
