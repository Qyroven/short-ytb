"""Apply and test contact on Movement.blend only, writing to a separate file."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from contact import bake, measure

TAGS = ("Mia", "Leo")
FLIGHT = range(349, 361)  # Between the demo's crouch and landing keys.
TOLERANCE = 0.0001


def snapshot(scene):
    """Check that the solve preserves anchors, root orientation and joint rotations."""
    poses = []
    for frame in (1, 68, 131, 198, 231, 293, 321, 354, 361, 487):
        scene.frame_set(frame)
        for tag in TAGS:
            root = scene.objects[tag]
            poses.append(tuple(root.location[:2]) + tuple(root.rotation_euler))
            for obj in sorted(root.children_recursive, key=lambda o: o.name):
                if obj.type == 'EMPTY':
                    poses.append(tuple(obj.rotation_euler) + tuple(obj.scale))
    return poses


def main():
    scene = bpy.context.scene
    target = Path.cwd() / "Grounded.blend"
    if target.exists():
        raise FileExistsError(target)
    if ((scene.frame_start, scene.frame_end) != (1, 487)
            or scene.timeline_markers["jump"].frame != 340):
        raise ValueError("Expected the studio Movement demo")
    floor = scene.objects["Preview ground"].matrix_world.translation.z
    poses = snapshot(scene)
    scene.frame_set(68)
    before = bake(scene, TAGS, 1, 487, floor_z=floor,
                  airborne={tag: FLIGHT for tag in TAGS})
    assert scene.frame_current == 68
    after = measure(scene, TAGS, 1, 487)
    assert scene.frame_current == 68
    assert poses == snapshot(scene), "Unexpected change to root XY, orientation or joints"
    for tag in TAGS:
        old = [height - floor for f, (height, _) in before[tag].items() if f not in FLIGHT]
        new = [abs(height - floor) for f, (height, _) in after[tag].items() if f not in FLIGHT]
        assert len(new) == 475 and max(new) < TOLERANCE, (tag, max(new))
        for f in FLIGHT:
            height, z = after[tag][f]
            assert height > floor and abs(z - before[tag][f][1]) < 1e-6, (tag, f)
        print(f"{tag}: original contact range {min(old)*1000:.3f}..{max(old)*1000:.3f} mm, "
              f"corrected max error {max(new)*1000:.5f} mm, flight preserved")
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)


if __name__ == "__main__":
    main()
