"""Offline EP01 edit check. Compare the actual decoded edit to its source PNGs."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image

FPS, END, FIRST, LAST = 20, 740, 361, 500
RATE = 48000
SIZE = (96, 54)
CUTS = (360, 361, 500, 501)


def source_path(stage, insert, frame):
    if not 1 <= frame <= END:
        raise ValueError("episode frame out of range")
    if FIRST <= frame <= LAST:
        return insert / f"{frame-FIRST+1:04d}.png"
    return stage / f"{frame:04d}.png"


def check_clock(ticks, base):
    if len(ticks) != END:
        raise ValueError(f"expected 740 frames, decoded {len(ticks)}")
    for index, tick in enumerate(ticks):
        if tick is None or tick * base != Fraction(index, FPS):
            raise ValueError(f"frame {index+1}: expected PTS {index}/{FPS}, got {tick} * {base}")


def probe(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,time_base,start_pts,duration_ts,sample_rate:frame=media_type,pts",
        "-of", "json", path])
    meta = json.loads(result)
    streams = meta["streams"]
    if sorted(s["codec_type"] for s in streams) != ["audio", "video"]:
        raise ValueError("expected one audio and one video stream")
    for stream in streams:
        base = Fraction(stream["time_base"])
        if stream.get("start_pts") != 0 or stream.get("duration_ts", 0) * base != 37:
            raise ValueError(f"{stream['codec_type']}: expected 0..37 seconds")
        if stream["codec_type"] == "audio":
            if stream.get("sample_rate") != str(RATE):
                raise ValueError("expected 48 kHz audio")
        else:
            check_clock([f.get("pts") for f in meta["frames"] if f["media_type"] == "video"], base)


def decode(path, *options):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", path,
                                    *options, "pipe:1"])


def compare(images, stage, insert, tolerance):
    if len(images) != END or not 0 < tolerance < 255:
        raise ValueError("expected 740 decoded frames and valid RGB tolerance")
    errors = {}
    still = []
    for frame, pixels in enumerate(images, 1):
        file = source_path(stage, insert, frame)
        with Image.open(file) as image:
            ref = np.asarray(image.convert("RGB").resize(SIZE, Image.Resampling.LANCZOS),
                             dtype=np.int16)
        errors[frame] = round(float(np.abs(ref - pixels).mean()), 4)
        if frame > 1 and frame not in (FIRST, LAST+1):
            diff = np.abs(pixels.astype(np.int16) - images[frame-2]).mean()
            if diff < 1:
                still.append(frame)
    bad = [i for i, error in errors.items() if error > tolerance]
    if bad:
        raise ValueError(f"RGB MAE exceeds {tolerance} at {len(bad)} frames, first {bad[:8]}")
    peak = max(errors, key=errors.get)
    return {"cut_mae": {n: errors[n] for n in CUTS}, "worst_frame": peak,
            "max_mae": errors[peak], "near_static_pairs": len(still),
            "near_static_insert_pairs": sum(FIRST < n <= LAST for n in still)}


def check_foley(audio, ref):
    # Correlate over +/- 1 second around the intended start. The correct
    # peak must also be strong, so silence or missing Foley cannot pass.
    start = (FIRST-1)*RATE//FPS
    if len(audio) < 37*RATE or len(ref) != 7*RATE:
        raise ValueError("expected 37 s audio and 7 s reference")
    window = audio[start-RATE:start+len(ref)+RATE].astype(float)
    ref = ref.astype(float)
    size = 1 << (len(window)+len(ref)-1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(window, size) * np.fft.rfft(ref, size).conj(), size)
    lag = int(np.argmax(corr[:2*RATE+1])) - RATE
    norm = np.linalg.norm(ref) * np.linalg.norm(window[RATE:RATE+len(ref)])
    score = float(corr[RATE] / norm) if norm else 0.
    if abs(lag) > 48 or score < .80:
        raise ValueError(f"Foley lag {lag} samples, correlation at 18 s {score:.4f}")
    return {"lag_samples": lag, "correlation": round(score, 5)}


def audit(movie, stage, insert, foley=None, tolerance=6.):
    movie = movie.resolve()
    probe(movie)
    raw = decode(movie, "-map", "0:v:0", "-vf", "scale=96:54:flags=lanczos",
                 "-fps_mode", "passthrough", "-pix_fmt", "rgb24", "-f", "rawvideo")
    frames = np.frombuffer(raw, np.uint8).reshape(-1, SIZE[1], SIZE[0], 3)
    report = compare(frames, stage, insert, tolerance)
    if foley:
        with wave.open(str(foley), "rb") as wav:
            if (wav.getframerate(), wav.getnchannels(), wav.getsampwidth()) != (RATE, 1, 2):
                raise ValueError("expected mono 48 kHz PCM16 Foley")
            ref = np.frombuffer(wav.readframes(wav.getnframes()), "<i2")
        pcm = decode(movie, "-map", "0:a:0", "-ac", "1", "-f", "s16le")
        report["foley"] = check_foley(np.frombuffer(pcm, "<i2"), ref)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("movie", "stage", "insert"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--foley", type=Path, help="only for the Foley-only technical mix")
    parser.add_argument("--tolerance", type=float, default=6.)
    try:
        print(json.dumps(audit(**vars(parser.parse_args())), indent=2))
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError, wave.Error) as exc:
        parser.error(str(exc))
