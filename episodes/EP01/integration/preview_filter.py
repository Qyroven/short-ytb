"""Spatial filters for disposable EP01 previews. Keep original stage renders."""
import argparse
from pathlib import Path
import subprocess
import shutil

BILATERAL = "bilateral=sigmaS=2:sigmaR=0.15:planes=7"
MEDIAN = "median=radius=1:planes=7"
FILTERS = {
    "bilateral": BILATERAL,
    "median": MEDIAN,
    "combined": MEDIAN + "," + BILATERAL,
}
CUTS = ((1, 360), (501, 740))


def graph(mode):
    return "format=gbrp," + FILTERS[mode] + ",format=rgb24"


def pattern(folder):
    return str(folder.resolve()).replace("%", "%%") + "/%04d.png"


def filter_stage(source, output, mode):
    """Read only verified stage PNGs, never synthesize a missing frame."""
    vf = graph(mode)
    required = {f"{i:04d}.png" for start, end in CUTS for i in range(start, end + 1)}
    names = {p.name for p in source.glob("*.png") if p.is_file()}
    if names != required:
        raise ValueError(f"stage: missing {sorted(required-names)[:3]}, unexpected {sorted(names-required)[:3]}")
    output.mkdir(parents=True, exist_ok=False)
    for start, end in CUTS:
        # image2 can probe beyond 0360 into the insert gap. Feed exactly
        # the verified filenames of each range, keeping memory bounded.
        cmd = [
            "ffmpeg", "-v", "error", "-xerror", "-n", "-filter_threads", "2",
            "-f", "image2pipe", "-c:v", "png", "-framerate", "20", "-i", "pipe:0",
            "-vf", vf, "-fps_mode", "passthrough", "-start_number", str(start),
            pattern(output)
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
            with proc.stdin:
                for i in range(start, end + 1):
                    with (source / f"{i:04d}.png").open("rb") as image:
                        shutil.copyfileobj(image, proc.stdin)
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)
    if {p.name for p in output.glob("*.png")} != required:
        raise ValueError("Incomplete preview output")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("mode", choices=FILTERS)
    filter_stage(**vars(parser.parse_args()))
