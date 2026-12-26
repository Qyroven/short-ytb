"""Disposable Stage fixture for the gaze helper. No acting or camera imports."""
from math import atan2, degrees, radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gaze

# Test targets only, not a shot/cue schedule. Poses are local Z yaw and X pitch.
FIXTURES = (
    (1, 230, (0, -.28, .662), (18, 12), (-18, 12)),
    (231, 360, (.089, -.186, .5625), (28, 14), (-14, 16)),
    (501, 640, (-.292, -.178, .565), (-3.5, 22), (-38, 10)),
    (641, 740, (.155, -.269, .5575), (27, 13), (-8, 16)),
)
FRAMES = (*range(1, 361), *range(501, 741))


def reject(scene, tag, targets, message):
    try:
        gaze.bake(scene, tag, targets)
    except ValueError as exc:
        assert message in str(exc), str(exc)
        return
    raise AssertionError(f"Expected failure: {message}")


def setup(scene, tag, index):
    head = scene.objects[tag + ".Head"]
    for first, last, _, *angles in FIXTURES:
        yaw, pitch = angles[index]
        head.rotation_euler = (radians(pitch), 0, radians(yaw))
        for f in (first, last):
            head.keyframe_insert(data_path="rotation_euler", frame=f)
    for side in ("L", "R"):
        eye = scene.objects[f"{tag}.{side}.Eye"]
        lid = scene.objects[f"{tag}.{side}.Lid"]
        for f, opened in [(244, 1), (245, .5), (246, 0), (247, .5), (248, 1)]:
            eye.scale = (opened,) * 3
            lid.scale = (1 - opened,) * 3
            eye.keyframe_insert(data_path="scale", frame=f)
            lid.keyframe_insert(data_path="scale", frame=f)


def main():
    scene = bpy.context.scene
    tags = ("Mia", "Leo")
    camera = scene.camera
    markers = list(scene.timeline_markers)
    targets = {f: point for a, b, point, *_ in FIXTURES for f in (a, b)}
    # Key across the closed blink and two sub-steps of a moving point.
    targets.update({245: (.090, -.186, .5625), 246: (.091, -.186, .5625),
                    247: (.090, -.186, .5625), 248: targets[231]})
    targets[244] = targets[231]
    for index, tag in enumerate(tags):
        scene.frame_set(1)
        assert max(x["usage"] for x in gaze.measure(scene, tag, targets[231]).values()) > 1
        setup(scene, tag, index)
    scene.frame_set(254, subframe=.25)
    relative = {}
    for tag in tags:
        reject(scene, tag, {361: targets[231]}, "Invalid stage")
        reject(scene, tag, {500: targets[231]}, "Invalid stage")
        reject(scene, tag, {1: targets[1], 254: (0, 10, 0)}, "behind")
        reject(scene, tag, {1: targets[1], 254: (0, -.28, -1)}, "turn head")
        reject(scene, tag, {254: (float("nan"), 0, 0)}, "finite")
        for side in ("L", "R"):
            eye = scene.objects[f"{tag}.{side}.Eye"]
            pupil = scene.objects[f"{tag}.{side}.Pupil"]
            for obj in eye.children:
                assert obj.animation_data is None
                if obj.type == "MESH" and obj.active_material.name in ("66382b", "ffffff"):
                    relative[obj.name] = (pupil, obj.location - pupil.location)
        gaze.bake(scene, tag, targets)
        assert (scene.frame_current, scene.frame_subframe) == (254, .25)
        reject(scene, tag, targets, "Preserve existing")
    assert len(relative) == 12
    for obj in {scene.objects[n] for n in relative} | {p for p, _ in relative.values()}:
        curves = obj.animation_data.action.fcurves
        assert {(c.data_path, c.array_index) for c in curves} == {("location", 0), ("location", 2)}
        for curve in curves:
            assert sorted(k.co.x for k in curve.keyframe_points) == sorted(targets)

    peak = 0
    count = closed = 0
    for f in FRAMES:
        scene.frame_set(f)
        goal = next(p for a, b, p, *_ in FIXTURES if a <= f <= b)
        point = Vector(targets.get(f, goal))
        for tag in tags:
            for side in ("L", "R"):
                prefix = f"{tag}.{side}."
                eye = scene.objects[prefix + "Eye"]
                pupil = scene.objects[prefix + "Pupil"]
                lid = scene.objects[prefix + "Lid"]
                assert abs(eye.scale.x + lid.scale.x - 1) < 1e-5
                if f == 246:
                    assert abs(eye.scale.x) < 1e-5
                    assert gaze.measure(scene, tag, point)[side]["error_deg"] is None
                    closed += 1
                    continue
                ray = pupil.matrix_world.translation - eye.matrix_world.translation
                direction = point - eye.matrix_world.translation
                assert ray.length > .001
                error = degrees(atan2(ray.cross(direction).length, ray.dot(direction)))
                assert error < .01, (f, tag, side, error)
                peak = max(peak, error)
                count += 1
        for name, (pupil, offset) in relative.items():
            assert (scene.objects[name].location - pupil.location - offset).length < 1e-6
    assert scene.camera == camera and list(scene.timeline_markers) == markers
    assert count == 2396 and closed == 4
    if "--" in sys.argv and "--save" in sys.argv[sys.argv.index("--") + 1:]:
        path = Path.cwd() / "GazeFixture.blend"
        if path.exists():
            raise FileExistsError(path)
        scene.frame_set(254)
        bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True)
    print(f"Gaze fixture: {count} rays, {closed} closed samples, worst {peak:.6f} degrees")


if __name__ == "__main__":
    main()
