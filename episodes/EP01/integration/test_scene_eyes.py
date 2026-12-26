"""Blender only. Run in memory on a fresh main Stage."""
import sys
from pathlib import Path


def run():
    import bpy
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from audit_eyes import audit, EYES
    scene = bpy.context.scene
    scene.frame_set(17, subframe=.25)
    start = scene.camera
    assert start.name == "01_Hero"
    eye = EYES[0]
    baseline = audit(scene, [1, 360, 501, 740])
    print(baseline[1])
    assert baseline[1]["eyes"][eye] == {"eye": 5}
    for invalid in (0, 361, 500, 741):
        try:
            audit(scene, [invalid])
        except ValueError:
            continue
        raise AssertionError(invalid)
    p = scene.objects[eye].matrix_world.translation
    center = start.matrix_world.translation.lerp(p, .5)
    bpy.ops.mesh.primitive_cube_add(size=.065, location=center)
    cube = bpy.context.object
    cube.name = "QA.screen"
    for f, delta in [(99, 3), (100, 0), (101, 3)]:
        cube.location.x = center.x + delta
        cube.keyframe_insert(data_path="location", frame=f)
    report = audit(scene, [99, 100, 101])
    print(report[100])
    assert report[100]["eyes"][eye] == {"blocked:QA.screen": 5}
    assert report[99] == report[101] == baseline[1]
    scene.camera = scene.objects["11_Back"]
    rear = audit(scene, [501])[501]
    print(rear)
    assert rear["eyes"][eye].get("eye", 0) == 0
    scene.camera = start
    assert scene.frame_current_final == 17.25
    print("PASS eyes")


if __name__ == "__main__":
    run()
