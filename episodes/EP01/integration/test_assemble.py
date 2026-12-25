"""Exercise the actual encoder and decoder using generated lossless fixtures."""
from array import array
import os
from pathlib import Path
import shutil
import struct
import sys
import subprocess
import tempfile
import unittest
import wave
import zlib

from assemble import assemble, check_inputs


def png(size, rgb):
    def chunk(name, payload):
        return (struct.pack(">I", len(payload)) + name + payload
                + struct.pack(">I", zlib.crc32(name + payload)))

    header = struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0)
    pixels = (b"\0" + bytes(rgb) * size) * size
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


def sequence(folder, start, stop, data):
    first = folder / f"{start:04d}.png"
    first.write_bytes(data)
    for number in range(start + 1, stop + 1):
        os.link(first, folder / f"{number:04d}.png")


class AssemblyTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.stage, self.insert = base / "stage", base / "insert"
        self.wav, self.output = base / "fx.wav", base / "out.mp4"
        self.stage.mkdir()
        self.insert.mkdir()
        sequence(self.stage, 1, 360, png(32, (255, 0, 0)))
        sequence(self.insert, 1, 139, png(16, (0, 255, 0)))
        sequence(self.insert, 140, 140, png(16, (255, 255, 0)))
        sequence(self.stage, 501, 740, png(32, (0, 0, 255)))
        with wave.open(str(self.wav), "wb") as wav:
            wav.setparams((1, 2, 48000, 0, "NONE", "NONE"))
            start = struct.pack("<h", 26000)
            wav.writeframes(start + bytes(335998 * 2) + start)
        self.inputs = self.stage, self.insert, self.wav

    def test_missing_resume(self):
        (self.stage / "0501.png").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "0501.png"):
            check_inputs(*self.inputs)

    def test_missing_insert_tail(self):
        (self.insert / "0140.png").unlink()
        with self.assertRaisesRegex(FileNotFoundError, "0140.png"):
            check_inputs(*self.inputs)

    def test_stale_insert(self):
        sequence(self.insert, 141, 141, png(16, (0, 0, 0)))
        with self.assertRaisesRegex(ValueError, "0140"):
            check_inputs(*self.inputs)

    def test_truncated_foley(self):
        self.wav.write_bytes(self.wav.read_bytes()[:-2])
        with self.assertRaisesRegex(ValueError, "foley"):
            check_inputs(*self.inputs)

    def test_resolution_change(self):
        (self.stage / "0740.png").unlink()
        sequence(self.stage, 740, 740, png(16, (255, 0, 0)))
        with self.assertRaisesRegex(ValueError, "0740.png"):
            check_inputs(*self.inputs)

    def test_no_overwrite(self):
        self.output.write_bytes(b"keep")
        with self.assertRaises(FileExistsError):
            assemble(*self.inputs, self.output)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def decode(self, *args):
        return subprocess.check_output(["ffmpeg", "-v", "error", "-i", self.output, *args, "-"])

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_edit(self):
        for full in (False, True):
            with self.subTest(full_stage=full):
                if full:
                    sequence(self.stage, 361, 500, png(32, (0, 0, 0)))
                assemble(*self.inputs, self.output)
                pixels = self.decode("-an", "-vf", "scale=1:1", "-pix_fmt", "rgb24", "-f", "rawvideo")
                frames = [tuple(v > 127 for v in pixels[i:i+3]) for i in range(0, len(pixels), 3)]
                self.assertEqual(frames, [(1,0,0)]*360 + [(0,1,0)]*139 + [(1,1,0)] + [(0,0,1)]*240)
                pcm = array("h", self.decode("-vn", "-f", "s16le"))
                if sys.byteorder == "big":
                    pcm.byteswap()
                for pos in (18*48000, 25*48000-1):
                    window = pcm[pos-2400:pos+2400]
                    peak = max(range(len(window)), key=lambda i: abs(window[i]))
                    self.assertGreater(abs(window[peak]), 1000)
                    self.assertLessEqual(abs(peak - 2400), 2)
                self.assertFalse(any(pcm[:17*48000]))
                self.assertFalse(any(pcm[26*48000:]))
                self.output.unlink()


if __name__ == "__main__":
    unittest.main()
