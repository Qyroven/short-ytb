"""Synthetic regressions on a fresh Stage. No keys or scene are saved to disk."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reach import measure
from foot_lock import Hold, bake_xy


def check_reach(scene):
    sheet = scene.objects["WhitePaper"]
    assert sheet.parent == scene.objects["Desk"]
    assert sheet != scene.objects["NightPaper"]
    for tag in ("Mia", "Leo"):
        for side in ("L", "R"):
            for name in ("WhitePaper", "NightPaper"):
                result = measure(scene, tag, side, name)
                assert result.nearest_hand_vertex >= result.shortfall > .14
                assert not result.intersects
                print(tag, side, name, "shortfall (mm)", round(result.shortfall * 1000, 2))
    # A surface crossing the wrist should trigger the intersection flag even
    # when no sampled vertex lies exactly on the sheet.
    original = sheet.location.copy()
    try:
        wrist = scene.objects["Leo.R.Wrist"].matrix_world.translation
        sheet.location = sheet.parent.matrix_world.inverted() @ wrist
        scene.view_layers[0].update()
        result = measure(scene, "Leo", "R")
        assert result.intersects and result.shortfall == 0
    finally:
        sheet.location = original
        scene.view_layers[0].update()
    assert abs(measure(scene, "Leo", "R").shortfall - .146) < .0001


def check_support(scene):
    root = scene.objects["Mia"]
    right = scene.objects["Mia.R.Ankle"]
    left = scene.objects["Mia.L.Ankle"]
    x, ankle_x = root.location.x, right.location.x
    for frame, delta in [(10, 0), (11, .013), (12, 0)]:
        scene.frame_set(frame)
        root.location.x = x + delta
        root.keyframe_insert(data_path="location", frame=frame)
        right.location.x = ankle_x + delta
        right.keyframe_insert(data_path="location", frame=frame)
    scene.frame_set(11)
    try:
        bake_xy(scene, "Mia", 10, 12, [Hold(10, 12, 10)])
    except ValueError as exc:
        assert "incompatible" in str(exc)
    else:
        raise AssertionError("Accepted conflicting supports")
    assert abs(root.location.x - x - .013) < 1e-6
    bake_xy(scene, "Mia", 10, 12, [Hold(10, 12, 10, ("L",))])
    scene.frame_set(10)
    p = left.matrix_world.translation.copy()
    scene.frame_set(11)
    assert (left.matrix_world.translation - p).length < 1e-6
    print("Single support and conflicting anchors passed")


if __name__ == "__main__":
    check_reach(bpy.context.scene)
    check_support(bpy.context.scene)
