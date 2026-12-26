import unittest
from audit_joints import FRAMES, measure


class JointTest(unittest.TestCase):
    def setUp(self):
        self.track = dict.fromkeys(FRAMES, ((0, 0, 0), (.06, .08, 0), (.12, 0, 0)))

    def measure(self):
        return measure(self.track, (.1, .1))

    def test_flip_with_stationary_endpoints(self):
        self.track[99] = ((0, 0, 0), (.06, -.08, 0), (.12, 0, 0))
        result = self.measure()
        self.assertEqual(result["frames_over_1mm"], 0)
        self.assertEqual({p["to_frame"] for p in result["bend_steps"]}, {99, 100})
        self.assertAlmostEqual(result["bend_steps"][0]["mm"], 160)

    def test_no_bridge_across_insert(self):
        for f in range(501, 741):
            self.track[f] = ((0, 0, 0), (.06, -.08, 0), (.12, 0, 0))
        self.assertEqual(self.measure()["pairs"], 598)
        self.assertFalse(self.measure()["bend_steps"])

    def test_translation(self):
        self.track[130] = tuple((x, y, z+2) for x, y, z in self.track[130])
        self.assertFalse(self.measure()["bend_steps"])

    def test_stretch(self):
        self.track[740] = ((0, 0, 0), (.06, .08, 0), (.18, .08, 0))
        result = self.measure()
        self.assertEqual(result["frames_over_1mm"], 1)
        self.assertAlmostEqual(result["max_span_error_mm"], 20)
        self.assertEqual(result["worst_span_frame"], 740)

    def test_bad_point(self):
        self.track[1] = [(0, 0, float("nan"))]*3
        with self.assertRaises(ValueError):
            self.measure()

    def test_gap_or_insert(self):
        self.track[361] = self.track.pop(360)
        with self.assertRaises(ValueError):
            self.measure()
