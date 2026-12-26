"""Inject four reversible errors into a disposable Blender process."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_insert import check


def expect_failure(scene, obj, attr, axis, offset, reason):
    value = getattr(obj, attr)
    old = value[axis]
    try:
        value[axis] += offset
        check(scene)
    except ValueError as exc:
        if reason not in str(exc):
            raise
        print("Detected", exc)
    else:
        raise AssertionError("Missed " + reason)
    finally:
        value[axis] = old


if __name__ == "__main__":
    scene = bpy.context.scene
    mint = scene.objects["SpareMint"]
    x = mint.location.x
    try:
        mint.location.x = 5
        expect_failure(scene, mint, "location", 1, 1.63, "obstructs")
    finally:
        mint.location.x = x
    expect_failure(scene, scene.objects["Chalk | pivot"], "delta_location", 2, .01, "floating")
    expect_failure(scene, scene.objects["WaxStar"], "location", 0, .001, "tip off path")
    expect_failure(scene, scene.camera, "delta_location", 0, 2, "camera margin")
    check(scene)
