"""Exercise XY contact on a copy of the demo. Use -- --save for an optional Blender file."""
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from foot_lock import Hold, bake_xy, plan

TAGS = ("Mia", "Leo")
WINDOWS = (
    (50, 74, (Hold(50, 62, 50),)),
    (224, 253, (Hold(238, 253, 253),)),
    (340, 370, (Hold(340, 348, 340), Hold(361, 370, 370))),
)
HOLDS = [h for _, _, holds in WINDOWS for h in holds]


def samples(scene):
    # Track the same physical sole vertex throughout each hold, independently of
    # the solver's ankle position. Do not switch vertices when the foot rolls.
    fixed = {}
    soles = {}
    for f in range(1, scene.frame_end + 1):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        for tag in TAGS:
            root = scene.objects[tag]
            outside = all(not a < f < b for a, b, _ in WINDOWS)
            fixed[tag, f] = (tuple(root.location) if outside else (root.location.z,),
                             tuple(root.rotation_euler))
            for side in ("L", "R"):
                for joint in ("Hip", "Knee", "Ankle"):
                    obj = scene.objects[f"{tag}.{side}.{joint}"]
                    fixed[obj.name, f] = tuple(obj.rotation_euler)
                for h in HOLDS:
                    if not h.first <= f <= h.last:
                        continue
                    ankle = scene.objects[f"{tag}.{side}.Ankle"]
                    key = (tag, side, h.first)
                    if f == h.first:
                        candidates = (o.evaluated_get(graph) for o in ankle.children_recursive
                                      if o.type == "MESH" and not o.hide_render)
                        _, name, index = min(((o.matrix_world @ v.co).z, o.name, v.index)
                                             for o in candidates for v in o.data.vertices)
                        soles[key] = (name, index, {})
                    name, index, points = soles[key]
                    obj = scene.objects[name].evaluated_get(graph)
                    points[f] = obj.matrix_world @ obj.data.vertices[index].co
    return fixed, soles


def drift(points, reference):
    return max((p.xy - points[reference].xy).length for p in points.values())


def main():
    scene = bpy.context.scene
    if scene.frame_end != 487 or scene.timeline_markers["jump"].frame != 340:
        raise ValueError("Use the studio movement demo, not EP01")
    scene.frame_set(68, subframe=.25)
    for invalid in [
        [], [Hold(340, 348, 339)], [Hold(340, 345, 340), Hold(345, 348, 348)],
        [Hold(340, 348, 340, ("X",))], [Hold(340, 354, 340)], [Hold(340, 371, 340)],
    ]:
        try:
            plan(scene, "Mia", 340, 370, invalid)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Accepted invalid holds {invalid}")
    assert (scene.frame_current, scene.frame_subframe) == (68, .25)
    fixed, before = samples(scene)
    for tag in TAGS:
        for start, end, holds in WINDOWS:
            bake_xy(scene, tag, start, end, holds)
    unchanged, after = samples(scene)
    assert fixed == unchanged, "Root Z, rotation, leg angles or out-of-window position changed"
    for h in HOLDS:
        peak, error = 0, 0
        for tag in TAGS:
            for side in ("L", "R"):
                k = tag, side, h.first
                assert before[k][:2] == after[k][:2]
                original, result = before[k][2], after[k][2]
                assert len(result) == h.last - h.first + 1
                assert all(abs(p.z - original[f].z) < 1e-6 for f, p in result.items())
                assert (result[h.reference] - original[h.reference]).length < 1e-6
                peak = max(peak, drift(original, h.reference))
                error = max(error, drift(result, h.reference))
        assert error < .0001, (h, error)
        print(f"{h.first}-{h.last} maximum sole drift: {peak*1000:.3f} -> {error*1000:.5f} mm")
    scene.frame_set(1)
    if "--" in sys.argv and "--save" in sys.argv[sys.argv.index("--")+1:]:
        target = Path.cwd() / "Planted.blend"
        if target.exists():
            raise FileExistsError(target)
        bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)


if __name__ == "__main__":
    main()
