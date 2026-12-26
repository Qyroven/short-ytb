"""Stage smoke test. Does not save changes or load acting/camera modules."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contact import bake, measure

scene = bpy.context.scene
tags = ("Mia", "Leo")
assert (scene.frame_start, scene.frame_end, scene.render.fps) == (1, 740, 20)
original = {tag: tuple(scene.objects[tag].location) for tag in tags}
markers = [(m.name, m.frame) for m in scene.timeline_markers]
camera = scene.camera

for bad in ({"Leo": []}, {"Leo": [], "Mia": [741]}):
    try:
        bake(scene, tags, 1, 740, floor_z=-.001, airborne=bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing or invalid flight specification accepted")
assert all(scene.objects[t].animation_data is None for t in tags)

# Room floor boards in stage.py have center Z -0.046 and thickness 0.090.
floor = -.046 + .090 / 2
scene.frame_set(501)
before = bake(scene, tags, 1, 740, floor_z=floor, airborne={t: [] for t in tags})
after = measure(scene, tags, 1, 740)
assert scene.frame_current == 501 and scene.camera == camera
assert markers == [(m.name, m.frame) for m in scene.timeline_markers]
for tag in tags:
    assert len(after[tag]) == 740
    assert all(abs(h - floor) < .0001 for h, z in after[tag].values())
    assert tuple(scene.objects[tag].location[:2]) == original[tag][:2]
    print(tag, "initial minimum Z", before[tag][1][0], "corrected", after[tag][1][0])
print("Stage static contact passed at 740 frames on both rigs")
