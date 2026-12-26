import unittest

from audit_motion import FRAMES, summarize


class MotionTest(unittest.TestCase):
    def setUp(self):
        self.points = [(t, t if t < 361 else t+500) for t in FRAMES]

    def test_insert_discontinuity(self):
        report = summarize(self.points, 2)
        self.assertEqual(report, {"triples": 596, "rms": 0, "peaks": []})

    def test_pan_cut(self):
        pts = [(x, y+(x >= 150)*100) for x, y in self.points]
        self.assertEqual(summarize(pts, 2, {150})["rms"], 0)
        self.assertEqual(summarize(pts, 2, {150})["triples"], 594)
        self.assertEqual(summarize(pts, 2)["peaks"][0]["change"], 100)

    def test_motion_on_cut_still_measured_in_world(self):
        pts = [(x, y, int(x == 150)) for x, y in self.points]
        self.assertEqual(summarize(pts, 3, {150})["peaks"][0], {"frame": 150, "change": 2})

    def test_out_of_frame(self):
        self.points[6] = None
        self.assertEqual(summarize(self.points, 2)["triples"], 593)
        self.assertIsNone(summarize([None]*600, 2)["rms"])

    def test_invalid_sample(self):
        for value in [(1,), (0, float("nan")), (1, float("inf"))]:
            self.points[-1] = value
            with self.assertRaises(ValueError):
                summarize(self.points, 2)

    def test_missing_frame(self):
        with self.assertRaises(ValueError):
            summarize(self.points[:-1], 2)
