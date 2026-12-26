"""Run only on a disposable copy of main Stage in background Blender."""
import bpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_motion import audit

scene = bpy.context.scene
scene.frame_set(19, subframe=0.5)
initial = scene.camera
for frame, camera in [(1, initial), (150, scene.objects["06_Library"])]:
    scene.timeline_markers.new("test", frame=frame).camera = camera
obj = scene.objects["Leo.L.Wrist"]
base = obj.location.x
for frame, offset in [(99, 0), (100, .04), (101, 0), (360, 0), (361, .2), (500, .2), (501, 0)]:
    obj.location.x = base + offset
    obj.keyframe_insert(data_path="location", frame=frame)
report = audit(scene)
assert scene.camera == initial and scene.frame_current_final == 19.5
assert 150 in report["camera_boundaries"]
w = report["tracks"]["Leo.L.Wrist"]
print("wrist", w)
peak = w["world_units_per_frame2"]["peaks"][0]
assert peak["frame"] == 100 and abs(peak["change"] - .08) < 1e-5
assert w["pixels_per_frame2"]["peaks"][0]["frame"] == 100
for name, track in report["tracks"].items():
    assert track["world_units_per_frame2"]["triples"] == 596
    if name != "Leo.L.Wrist":
        assert track["pixels_per_frame2"]["rms"] in (0, None), name
print("PASS", len(report["tracks"]))
