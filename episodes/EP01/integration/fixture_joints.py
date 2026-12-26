"""In-memory regression scene. Use a disposable, unanimated main Stage."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_joints import audit

scene = bpy.context.scene
scene.frame_set(25, subframe=.25)
initial = scene.camera
objects = scene.objects
shoulder, elbow, wrist = (objects["Mia.L." + n] for n in ("Shoulder", "Elbow", "Wrist"))
a, b, c = (obj.matrix_world.translation.copy() for obj in (shoulder, elbow, wrist))
axis = (c-a).normalized()
mirror = a + 2 * (b-a).dot(axis) * axis - (b-a)
for frame in (99, 100, 101):
    elbow.matrix_world.translation = mirror if frame == 100 else b
    bpy.context.view_layer.update()
    wrist.matrix_world.translation = c
    bpy.context.view_layer.update()
    for obj in (elbow, wrist):
        obj.keyframe_insert(data_path="location", frame=frame)

ankle = objects["Leo.R.Ankle"]
base = ankle.location.copy()
for frame in (299, 300, 301, 360, 361, 500, 501):
    ankle.location = base
    if frame in (300, 361, 500):
        ankle.location.z -= .02
    ankle.keyframe_insert(data_path="location", frame=frame)
root = objects["Leo"]
for f, angle in ((1, 0), (120, 1), (200, 0)):
    root.rotation_euler.z = angle
    root.keyframe_insert(data_path="rotation_euler", frame=f)

report = audit(scene)
assert scene.camera == initial and scene.frame_current_final == 25.25
flip = report["Mia.L.Elbow"]
assert {p["to_frame"] for p in flip["bend_steps"]} == {100, 101}, flip
assert abs(flip["bend_steps"][0]["mm"] - 1000*(mirror-b).length) < .01
stretch = report["Leo.R.Knee"]
assert stretch["worst_span_frame"] == 300 and abs(stretch["max_span_error_mm"]-20) < .01
for name, row in report.items():
    assert row["frames_over_1mm"] == int(name == "Leo.R.Knee"), row
    assert row["pairs"] == 598
    if name not in ("Mia.L.Elbow", "Leo.R.Knee"):
        assert not row["bend_steps"], row
print("PASS", flip, stretch)
