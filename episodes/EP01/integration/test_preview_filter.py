"""Exercise the real FFmpeg filter chain with a disposable 600-image fixture."""
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory
import unittest
import zlib
import struct
import subprocess

from preview_filter import filter_stage, graph


def solid(rgb):
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data))
    header = struct.pack(">2I5B", 32, 18, 8, 2, 0, 0, 0)
    pixels = (b"\0" + bytes(rgb) * 32) * 18
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


class PreviewTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / "raw 100%"
        self.output = Path(tmp.name) / "new 100%"
        self.source.mkdir()
        self.frames = [*range(1, 361), *range(501, 741)]
        for i in self.frames:
            (self.source / f"{i:04d}.png").write_bytes(solid((i % 256, i // 256, 80)))

    def test_missing(self):
        (self.source / "0360.png").unlink()
        with self.assertRaises(ValueError):
            filter_stage(self.source, self.output, "combined")
        self.assertFalse(self.output.exists())

    def test_unexpected_insert(self):
        (self.source / "0500.png").touch()
        with self.assertRaises(ValueError):
            filter_stage(self.source, self.output, "median")

    def test_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            filter_stage(self.source, self.source, "median")

    def test_unknown_filter(self):
        with self.assertRaises(KeyError):
            graph("bad")

    @unittest.skipUnless(shutil.which("ffmpeg"), "needs FFmpeg")
    def test_two_cuts(self):
        filter_stage(self.source, self.output, "combined")
        self.assertEqual(sorted(p.name for p in self.output.iterdir()),
                         [f"{i:04d}.png" for i in self.frames])
        for i in (1, 360, 501, 740):
            name = f"{i:04d}.png"
            rgb = bytes((i % 256, i // 256, 80))
            self.assertEqual((self.source / name).read_bytes(), solid(rgb))
            decoded = subprocess.check_output([
                "ffmpeg", "-v", "error", "-f", "png_pipe", "-i", self.output / name,
                "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"])
            self.assertEqual(decoded, rgb * 32 * 18)
