import unittest

from camera_adapter import adapt


class CameraAdapterTest(unittest.TestCase):
    def setUp(self):
        self.spec = {
            "fps": 20, "frame_start": 1, "frame_end": 740, "insert_range": [361, 500],
            "shots": [
                {"start_frame": 1, "end_frame": 360, "camera_name": "A"},
                {"start_frame": 361, "end_frame": 500, "camera_name": "REF", "is_insert": True},
                {"start_frame": 501, "end_frame": 740, "camera_name": "B"},
            ],
        }

    def test_reference_is_not_a_render_camera(self):
        self.assertEqual(adapt(self.spec)["shots"], [
            {"start": 1, "end": 360, "camera": "A"},
            {"start": 361, "end": 500, "kind": "insert"},
            {"start": 501, "end": 740, "camera": "B"},
        ])
        self.assertEqual(self.spec["shots"][1]["camera_name"], "REF")

    def test_inconsistent_metadata(self):
        for key, value in (("fps", 24), ("frame_start", False), ("frame_end", 739),
                           ("insert_range", [360, 500])):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                adapt({**self.spec, key: value})

    def test_bad_marker(self):
        for key, value in (("camera_name", ""), ("is_insert", "false")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, key):
                adapt({**self.spec, "shots": [{**self.spec["shots"][1], key: value}]})
