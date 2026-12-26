"""Disposable Stage fixture, never saves the scene or imports other modules."""
from pathlib import Path
import sys
from math import radians

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_grip import fingers, scan


scene = bpy.context.scene
# Independent moving plate. The real folded sheet is tested after integration.
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.22, -0.04, 0.553))
sheet = bpy.context.object
sheet.name = "TestPlate"
sheet.dimensions = (0.30, 0.16, 0.005)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
marker = bpy.data.objects.new("TestGrip", None)
scene.collection.objects.link(marker)
marker.parent = sheet
marker.location = (0.10, 0, 0.0025)
args = dict(marker=marker.name, paper=sheet.name)
wrist = scene.objects["Leo.R.Wrist"]
digit = min(fingers(wrist), key=lambda obj: obj.matrix_world.translation.z)
scene.frame_set(565)
rest = scan(scene, start=565, end=565, **args)
assert rest["samples"][0]["flags"] == ["gap"], rest
assert not rest["anchored"] and rest["samples"][0]["slip_mm"] is None

# Move the whole rigid hand as a test probe, not a proposed acting solution.
lowest = min((digit.matrix_world @ v.co for v in digit.data.vertices), key=lambda p: p.z)
pose = wrist.matrix_world.copy()
pose.translation -= lowest
wrist.parent = sheet
wrist.matrix_basis = pose
wrist.location += marker.location
for frame, tilt in [(565, 0), (575, -12), (594, -12), (612, 0)]:
    sheet.rotation_euler.y = radians(tilt)
    sheet.keyframe_insert("rotation_euler", frame=frame)
scene.frame_set(300, subframe=0.5)
good = scan(scene, **args)
assert good["frames"] == 48 and good["finger"] == digit.name
assert good["anchored"] and max(r["slip_mm"] for r in good["samples"]) < 0.01
assert not any(r["flags"] for r in good["samples"]), good
assert (scene.frame_current, scene.frame_subframe) == (300, 0.5)
base = wrist.location.copy()
for frame, shift in [(568, (0, 0, 0)), (569, (0, 0, .008)),
                     (570, (0, 0, 0)), (571, (0, .005, 0)),
                     (572, (0, 0, 0)), (573, (0, 0, -.005)),
                     (574, (0, 0, 0))]:
    wrist.location = base + Vector(shift)
    wrist.keyframe_insert("location", frame=frame)
bad = [r for r in scan(scene, **args)["samples"] if r["flags"]]
print("Injected faults", bad)
assert [(r["frame"], r["flags"]) for r in bad] == [
    (569, ["gap"]), (571, ["slip"]), (573, ["inside_finger"])]
assert abs(bad[0]["gap_mm"] - 8) < 0.1
assert abs(bad[1]["slip_mm"] - 5) < 0.1
marker.location.z += 0.004
off = scan(scene, start=600, end=600, **args)["samples"][0]
assert "marker_off_paper" in off["flags"] and abs(off["marker_miss_mm"] - 4) < 0.01
for invalid in (dict(start=500), dict(end=564), dict(gap_mm=float("nan"))):
    try:
        scan(scene, **args, **invalid)
    except ValueError:
        continue
    raise AssertionError(invalid)
print("PASS moving plate", good["frames"], "frames")
