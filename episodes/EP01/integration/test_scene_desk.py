"""Blender-only fixture. Run on a fresh Stage in a disposable process."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_desk import frame_numbers, penetration, resolve, scan, tabletop


scene = bpy.context.scene
assert list(frame_numbers()) == list(range(1, 361)) + list(range(501, 741))
slab, groups = resolve(scene)
assert len(groups) == 8
tree, bounds = tabletop(slab.evaluated_get(bpy.context.evaluated_depsgraph_get()))

# Fully enclosed probe and an outside probe inside the rounded rim's AABB.
bpy.ops.mesh.primitive_cube_add(size=0.002)
probe = bpy.context.object


def measure(x, y, z):
    probe.location = x, y, z
    bpy.context.view_layer.update()
    return penetration(probe, tree, bounds)


assert measure(0, -0.28, 0.515) > 33.9
assert measure(0.912, 0.237, 0.547) == 0
assert measure(0, -0.28, 0.552) == 0
assert 0.18 < measure(0, -0.28, 0.5508) < 0.22
assert measure(0, -0.28, 0.478) == 0

# Move the actual fingers through the top while the wrist stays above it.
key = "Leo.R.Wrist"
wrist = scene.objects[key]
rest = wrist.location.copy()
low = min((obj.matrix_world @ vertex.co).z
          for obj in groups[key] for vertex in obj.data.vertices)
delta = Vector((0, -0.35, 0.544 - low))
offset = wrist.parent.matrix_world.to_3x3().inverted() @ delta
for frame in (99, 100, 101, 360, 361, 500, 501):
    wrist.location = rest + offset if frame in (100, 361, 500) else rest
    wrist.keyframe_insert("location", frame=frame)
scene.frame_set(100)
assert wrist.matrix_world.translation.z > 0.55
scene.frame_set(72, subframe=0.25)
result = scan(scene)
assert result["frames"] == 600
assert [(h["frame"], h["joint"]) for h in result["hits"]] == [(100, key)], result
assert abs(result["hits"][0]["depth_mm"] - 6) < 0.01, result
assert (scene.frame_current, scene.frame_subframe) == (72, 0.25)
assert not scan(scene, [100], tolerance_mm=6.1)["hits"]
assert len(scan(scene, [361, 500])["hits"]) == 2
print("PASS tabletop fixture", result)
