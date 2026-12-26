"""Blender 4.3 fixture. No acting module, camera changes or writes to the input."""
from itertools import permutations
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mouth


def rejected(fn, *args):
    try:
        fn(*args)
    except ValueError:
        return
    raise AssertionError("Expected rejection")


def check():
    s = bpy.context.scene
    camera = s.camera
    for tag in ("Mia", "Leo"):
        original = s.objects[tag+".Smile"]
        original.keyframe_insert("location", frame=1)
        rejected(mouth.install, s, tag)
        assert not original.hide_render
        original.animation_data_clear()
        obj = mouth.install(s, tag)
        rejected(mouth.install, s, tag)
        assert original.hide_render and obj.parent == s.objects[tag+".Head"]
        assert not obj.data.shape_keys.animation_data
        for f in (0, 361, 420, 500, 741, 4.2):
            rejected(mouth.pose, obj, "Talk", f)
        rejected(mouth.pose, obj, "Unknown")
        assert not obj.data.shape_keys.animation_data
        pairs = list(permutations(mouth.SHAPES, 2))
        for i, (a, b) in enumerate(pairs):
            mouth.pose(obj, a, 1 + 10*i)
            mouth.pose(obj, b, 9 + 10*i)
        for i, (a, b) in enumerate(pairs):
            for step in (0, 2, 4, 6, 8):
                s.frame_set(1 + 10*i + step)
                mesh = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
                assert len(mesh.polygons) == 64 and len(mesh.vertices) == 95
                assert all(p.area > 0 and p.normal.y < 0 for p in mesh.polygons)
                for v, start, end in zip(mesh.vertices, mouth.points(a), mouth.points(b)):
                    expected = [u + (w-u)*step/8 for u, w in zip(start, end)]
                    assert max(abs(t-r) for t, r in zip(v.co, expected)) < 1e-6
                for point in [v.co for v in mesh.vertices] + [p.center for p in mesh.polygons]:
                    x, y, z = point
                    assert (x/.248)**2 + ((y+.071)/.20)**2 + ((z+.013)/.227)**2 > 1
        print(tag, len(pairs), "directed transitions checked at 5 samples each")
    assert s.camera == camera and (s.frame_start, s.frame_end, s.render.fps) == (1, 740, 20)


if __name__ == "__main__":
    check()
