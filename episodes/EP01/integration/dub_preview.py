"""Place approved local dialogue clips into a Foley-only EP01 preview."""
import argparse
from array import array
from fractions import Fraction
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

RATE, FPS, LAST = 48000, 20, 740
STEP = RATE // FPS
BEGIN, RESUME = 360 * STEP, 500 * STEP


def pcm(path, limit, exact=False):
    with wave.open(str(path), 'rb') as src:
        if (src.getframerate(), src.getnchannels(), src.getsampwidth()) != (RATE, 1, 2):
            raise ValueError(f"{path}: expected 48 kHz mono PCM16")
        n = src.getnframes()
        if not 0 < n <= limit or (exact and n != limit):
            raise ValueError(f"{path}: {n} samples, expected {'exactly' if exact else '1 to'} {limit}")
        data = src.readframes(n)
        if len(data) != n * 2:
            raise ValueError(f"{path}: truncated PCM")
        return data


def mix(foley, lines):
    """Return little-endian PCM. Permit simultaneous lines only within PCM headroom."""
    out = array('i', [0]) * (LAST * STEP)
    for start, end, path in lines:
        if not (type(start) is int and type(end) is int and 1 <= start <= end <= LAST):
            raise ValueError(f"bad frame range {start}..{end}")
        offset = (start - 1) * STEP
        if offset < RESUME and end * STEP > BEGIN:
            raise ValueError(f"{path}: dialogue inside insert 361..500")
        clip = array('h', pcm(path, end * STEP - offset))
        if sys.byteorder != 'little':
            clip.byteswap()
        if not any(clip):
            raise ValueError(f"{path}: silent clip")
        for i, value in enumerate(clip, offset):
            out[i] += value
    if any(out[BEGIN:RESUME]):
        raise ValueError("speech stem leaks into insert")
    if min(out) < -32768 or max(out) > 32767:
        raise ValueError("overlapping dialogue clips exceed PCM16 range")
    samples = array('h', out)
    if sys.byteorder != 'little':
        samples.byteswap()
    data = bytearray(samples.tobytes())
    data[2*BEGIN:2*RESUME] = pcm(foley, RESUME - BEGIN, exact=True)
    return data


def check_video(path, codec=None):
    streams = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_streams', '-of', 'json', path
    ]))['streams']
    video = [s for s in streams if s['codec_type'] == 'video']
    if len(video) != 1 or video[0]['codec_name'] != 'h264':
        raise ValueError("expected one H.264 video")
    v = video[0]
    if (v.get('nb_frames') != str(LAST) or Fraction(v['avg_frame_rate']) != FPS
            or Fraction(v['start_time']) != 0 or Fraction(v['duration']) != 37):
        raise ValueError("expected 740 frames at 20 fps from zero")
    pts = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'packet=pts', '-of', 'json', path
    ]))['packets']
    tick = Fraction(v['time_base'])
    if sorted(int(p['pts']) * tick for p in pts) != [Fraction(i, FPS) for i in range(LAST)]:
        raise ValueError("irregular video presentation timestamps")
    if codec:
        tracks = [s for s in streams if s['codec_type'] == 'audio']
        if len(tracks) != 1:
            raise ValueError("expected one audio track")
        a = tracks[0]
        if (a['codec_name'] != codec or int(a['sample_rate']) != RATE or a['channels'] != 1
                or Fraction(a['start_time']) != 0 or Fraction(a['duration']) != 37):
            raise ValueError("expected 37 s mono audio at 48 kHz from zero")


def dub(edit, foley, lines, output):
    suffix = output.suffix.lower()
    if suffix not in ('.mp4', '.mov') or os.path.lexists(output):
        raise ValueError("choose a new .mp4 or .mov path")
    check_video(edit.resolve())
    data = mix(foley, lines)
    with tempfile.TemporaryDirectory(dir=output.parent) as folder:
        preview = Path(folder).resolve() / ('preview' + suffix)
        codec = 'pcm_s16le' if suffix == '.mov' else 'aac'
        options = ['-b:a', '160k'] if codec == 'aac' else []
        subprocess.run([
            'ffmpeg', '-v', 'error', '-nostdin', '-n', '-i', edit.resolve(),
            '-f', 's16le', '-ar', str(RATE), '-ac', '1', '-i', 'pipe:0',
            '-map', '0:v:0', '-map', '1:a:0', '-map_metadata', '-1', '-map_chapters', '-1',
            '-c:v', 'copy', '-c:a', codec, *options, '-movflags', '+faststart', preview
        ], input=data, check=True)
        check_video(preview, codec)
        if codec == 'pcm_s16le':
            decoded = subprocess.check_output([
                'ffmpeg', '-v', 'error', '-nostdin', '-i', preview,
                '-map', '0:a:0', '-f', 's16le', '-'
            ])
            if decoded != data:
                raise ValueError("decoded master differs from PCM mix")
        os.link(preview, output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('edit', 'foley', 'output'):
        parser.add_argument(name, type=Path)
    parser.add_argument('--line', nargs=3, action='append', required=True,
                        metavar=('START', 'END', 'WAV'))
    args = parser.parse_args()
    try:
        dub(args.edit, args.foley, [(int(a), int(b), p) for a, b, p in args.line], args.output)
    except (ValueError, KeyError, OSError, ZeroDivisionError, wave.Error, EOFError,
            subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
