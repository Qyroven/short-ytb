"""Standard-library tests of the EP01 render queue, independent of Blender."""
from pathlib import Path
import struct
import tempfile
import unittest
from unittest.mock import patch
import zlib

from render_stage import exclusive, frames, render_batch


def pixel(value):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data)))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\0" + bytes([value, 0, 0]))) + chunk(b"IEND", b""))


class RenderStageTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.config = dict(width=1, height=1, blend="scene1", samples=1)
        self.calls = []
        self.cut = frames(359, 502)

    def draw(self, frame, path):
        self.calls.append(frame)
        path.write_bytes(pixel(frame % 256))

    def batch(self, draw=None, **kwargs):
        return render_batch(self.folder, self.config, self.cut, draw or self.draw, **kwargs)

    def test_ranges_are_global_and_inclusive(self):
        self.assertEqual(self.cut, [359, 360, 501, 502])
        self.assertEqual(frames(1, 740), list(range(1, 361)) + list(range(501, 741)))
        self.assertEqual(frames(740, 740), [740])
        for start, end in [(0, 10), (1, 741), (361, 500), (520, 519)]:
            with self.assertRaises(ValueError):
                frames(start, end)

    def test_interrupt_and_resume(self):
        def crash(f, path):
            if f == 501:
                path.write_bytes(b"partial")
                raise InterruptedError
            self.draw(f, path)

        with self.assertRaises(InterruptedError):
            self.batch(crash)
        self.assertFalse((self.folder / "0501.png").exists())
        result = self.batch()
        self.assertEqual(self.calls, self.cut)
        self.assertEqual(result["reused"], 2)
        self.assertEqual(self.batch(verify=True)["rendered"], 0)

    def test_restart_between_checkpoint_and_rename(self):
        import os
        replace = os.replace

        def interrupt(source, dest):
            if dest.name == "0360.png":
                raise InterruptedError
            replace(source, dest)

        with patch("render_stage.os.replace", side_effect=interrupt):
            with self.assertRaises(InterruptedError):
                self.batch()
        self.assertEqual(self.batch()["reused"], 1)
        self.assertEqual(self.calls, [359, 360, 360, 501, 502])

    def test_partial_png_not_published(self):
        with self.assertRaises(ValueError):
            self.batch(lambda f, path: path.write_bytes(pixel(1)[:-4]))
        self.assertFalse(list(self.folder.glob("*.png")))

    def test_verify_missing_never_draws(self):
        self.batch()
        (self.folder / "0502.png").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            self.batch(verify=True)
        self.assertEqual(self.calls, self.cut)
        self.assertEqual(self.batch()["rendered"], 1)

    def test_changed_pixel_requires_explicit_repair(self):
        self.batch()
        path = self.folder / "0360.png"
        path.write_bytes(pixel(99))
        with self.assertRaisesRegex(ValueError, "corrupt"):
            self.batch()
        self.assertEqual(path.read_bytes(), pixel(99))
        self.assertEqual(self.batch(repair=True)["rendered"], 1)
        self.assertEqual(path.read_bytes(), pixel(360 % 256))

    def test_scene_or_profile_change(self):
        self.batch()
        for change in ({"blend": "other"}, {"samples": 2}, {"width": 2}):
            with self.assertRaisesRegex(ValueError, "Different"):
                render_batch(self.folder, {**self.config, **change}, self.cut, self.draw, repair=True)
        self.assertEqual(self.calls, self.cut)

    def test_foreign_image_not_overwritten(self):
        conflict = self.folder / "0359.png"
        conflict.write_bytes(b"keep")
        with self.assertRaises(ValueError):
            self.batch(repair=True)
        self.assertEqual(conflict.read_bytes(), b"keep")
        conflict.unlink()
        self.batch()
        (self.folder / "0361.png").write_bytes(pixel(1))
        with self.assertRaisesRegex(ValueError, "Untracked"):
            self.batch(repair=True)

    def test_exclusive_writer(self):
        with exclusive(self.folder):
            with self.assertRaises(BlockingIOError):
                self.batch()
        self.assertFalse(self.calls)
