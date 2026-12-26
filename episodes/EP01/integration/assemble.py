"""Assemble EP01 from two stage ranges and the separately rendered crayon insert."""
import argparse
from fractions import Fraction
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
from tempfile import TemporaryDirectory
import wave

FPS, RATE = 20, 48_000
FIRST, RESUME, END = 361, 501, 740
COUNT = RESUME - FIRST
OFFSET = (FIRST - 1) * RATE // FPS
SAMPLES = END * RATE // FPS


def dimensions(folder, numbers):
    size = None
    for number in numbers:
        path = folder / f"{number:04d}.png"
        with path.open("rb") as image:
            header = image.read(24)
        if len(header) != 24 or header[:16] != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR":
            raise ValueError(f"{path}: expected PNG")
        current = struct.unpack(">II", header[16:])
        if size is not None and current != size:
            raise ValueError(f"{path}: resolution changed from {size} to {current}")
        size = current
    return size


def check_inputs(stage, insert, foley):
    # Blender frame numbers are global on Stage and local on the insert.
    width, height = dimensions(stage, [*range(1, FIRST), *range(RESUME, END + 1)])
    iw, ih = dimensions(insert, range(1, COUNT + 1))
    if any(p.stem.isdecimal() and not 1 <= int(p.stem) <= COUNT
           for p in insert.glob("[0-9][0-9][0-9][0-9].png")):
        raise ValueError("insert: expected only 0001..0140")
    if min(width, height, iw, ih) <= 0 or width % 2 or height % 2 or width * ih != height * iw:
        raise ValueError("expected even Stage dimensions and matching aspect ratios")
    with wave.open(str(foley), "rb") as wav:
        expected = COUNT * RATE // FPS
        if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth(), wav.getnframes()) != (
                RATE, 1, 2, expected) or len(wav.readframes(expected)) != expected * 2:
            raise ValueError("foley: expected 7 s of mono 48 kHz PCM16")
    return width, height


def verify(path, size):
    streams = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-count_frames", "-show_streams", "-of", "json", path
    ]))["streams"]
    video, audio = streams
    if (video["codec_name"] != "h264" or int(video["nb_read_frames"]) != END
            or (video["width"], video["height"]) != size
            or Fraction(video["avg_frame_rate"]) != FPS
            or audio["codec_name"] != "aac" or int(audio["sample_rate"]) != RATE):
        raise ValueError(f"unexpected stream format or frame count: {video.get('nb_read_frames')} frames, {video.get('avg_frame_rate')} fps")
    for stream in streams:
        if (int(stream["start_pts"]) != 0
                or int(stream["duration_ts"]) * Fraction(stream["time_base"]) != Fraction(END, FPS)):
            raise ValueError("expected both streams to span exactly 0..37 s")


def assemble(stage, insert, foley, output):
    if output.suffix.lower() != ".mp4":
        raise ValueError("output must end with .mp4")
    if output.exists():
        raise FileExistsError(output)
    width, height = check_inputs(stage, insert, foley)
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-n"]
    filters = []
    # image2 can read ahead across a hole to frame 501. Give each cut its own
    # exact sequence, even if a previous render left Stage frames in the gap.
    with TemporaryDirectory(dir=output.parent) as tmp:
        for index, (folder, frames) in enumerate((
                (stage, range(1, FIRST)), (insert, range(1, COUNT + 1)),
                (stage, range(RESUME, END + 1)))):
            cut = Path(tmp).resolve() / str(index)
            cut.mkdir()
            for n, frame in enumerate(frames, 1):
                source = (folder / f"{frame:04d}.png").resolve()
                dest = cut / f"{n:04d}.png"
                try:
                    os.link(source, dest)
                except OSError:
                    shutil.copyfile(source, dest)
            pattern = str(cut).replace("%", "%%") + "/%04d.png"
            cmd += ["-framerate", str(FPS), "-start_number", "1", "-i", pattern]
            scale = f"scale={width}:{height}:flags=lanczos," if index == 1 else ""
            filters.append(f"[{index}:v]{scale}setsar=1,format=yuv420p[v{index}]")
        filters += ["[v0][v1][v2]concat=n=3:v=1:a=0[v]",
                    f"[3:a]adelay={OFFSET}S:all=1,apad=whole_len={SAMPLES},atrim=end_sample={SAMPLES}[a]"]
        result = Path(tmp) / "edit.mp4"
        subprocess.run(cmd + ["-i", foley.resolve(), "-filter_complex", ";".join(filters),
                             "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-fps_mode", "cfr",
                             "-c:v", "libx264", "-crf", "16", "-preset", "veryfast",
                             "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", result],
                       check=True)
        verify(result, (width, height))
        os.link(result, output)  # Atomic, even if another edit claimed the name during encoding.


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stage", "insert", "foley", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        assemble(**vars(args))
    except (OSError, ValueError, wave.Error, EOFError, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    print(f"{args.output}: verified 740 frames, 20 fps, 37 s, insert Foley only")
