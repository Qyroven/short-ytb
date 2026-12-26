"""Fast checks without Blender or input assets."""
from fractions import Fraction
from pathlib import Path
import unittest

try:
    import numpy as np
    from PIL import Image
except ImportError as exc:
    raise unittest.SkipTest("audit needs NumPy and Pillow") from exc

from audit_edit import check_clock, check_foley, source_path, RATE


class EditTests(unittest.TestCase):
    def test_cut_mapping(self):
        stage, insert = Path("s"), Path("i")
        for n, path in [(1, "s/0001.png"), (360, "s/0360.png"), (361, "i/0001.png"),
                        (500, "i/0140.png"), (501, "s/0501.png"), (740, "s/0740.png")]:
            self.assertEqual(source_path(stage, insert, n), Path(path))

    def test_bad_index(self):
        for n in [0, 741]:
            with self.assertRaises(ValueError):
                source_path(Path("s"), Path("i"), n)

    def test_cfr(self):
        check_clock([n*512 for n in range(740)], Fraction(1, 10240))

    def test_missing_last(self):
        with self.assertRaisesRegex(ValueError, "739"):
            check_clock(range(739), Fraction(1, 20))

    def test_wrong_pts_same_average_rate(self):
        for bad in [None, 719, 721, 722]:
            ticks = [n*2 for n in range(740)]
            ticks[360] = bad
            with self.assertRaisesRegex(ValueError, "frame 361"):
                check_clock(ticks, Fraction(1, 40))

    def test_foley_offset(self):
        ref = np.zeros(7*RATE, dtype=np.int16)
        ref[RATE//2] = 20000
        for shift in (0, -2400, 2400):
            audio = np.zeros(37*RATE, dtype=np.int16)
            audio[18*RATE + RATE//2 + shift] = 12000
            if shift:
                with self.assertRaisesRegex(ValueError, f"lag {shift} samples"):
                    check_foley(audio, ref)
            else:
                self.assertEqual(check_foley(audio, ref)["lag_samples"], 0)

    def test_missing_foley(self):
        with self.assertRaisesRegex(ValueError, "correlation"):
            check_foley(np.zeros(37*RATE), np.zeros(7*RATE))
