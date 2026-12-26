"""Probe geometric visibility of EP01 eyes on the active Stage camera."""
from collections import Counter
import json
import math
import sys

EYES = tuple(f"{actor}.{side}.Pupil" for actor in ("Mia", "Leo") for side in "LR")
FRAMES = (*range(1, 361), *range(501, 741))


def sample(scene, graph, camera, eye):
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector

    if camera.data.type != 'PERSP':
        raise ValueError("expected perspective camera")
    pupil = eye.evaluated_get(graph)
    origin = camera.matrix_world.translation
    hits = Counter()
    extent = [max(abs(v[k]) for v in pupil.bound_box) for k in (0, 2)]
    for x, z in ((0, 0), (-.45, 0), (.45, 0), (0, -.45), (0, .45)):
        # Offset in local space, independent of whether scale was applied.
        p = pupil.matrix_world @ Vector((extent[0]*x, 0, extent[1]*z))
        u, v, depth = world_to_camera_view(scene, camera, p)
        if not all(map(math.isfinite, (u, v, depth))):
            raise ValueError("invalid projection")
        if not (0 <= u <= 1 and 0 <= v <= 1 and
                camera.data.clip_start < depth < camera.data.clip_end):
            hits["outside"] += 1
            continue
        direction = p - origin
        near = origin + direction * (camera.data.clip_start / depth)
        ok, _, _, _, hit, _ = scene.ray_cast(
            graph, near, direction.normalized(), distance=(p-near).length + 1e-6)
        if not ok:
            hits["miss"] += 1
        elif hit == eye or (eye.parent is not None and hit.parent == eye.parent):
            # Sclera, iris and catchlights are part of the same Stage eye.
            hits["eye"] += 1
        else:
            hits["blocked:" + hit.name] += 1
    return dict(sorted(hits.items()))


def audit(scene, frames):
    import bpy
    if (scene.frame_start, scene.frame_end, scene.render.fps / scene.render.fps_base) != (1, 740, 20):
        raise ValueError("expected 1..740 at 20 fps")
    if not frames or any(f not in FRAMES for f in frames):
        raise ValueError("expected Stage frames outside the insert")
    start = scene.frame_current, scene.frame_subframe, scene.camera
    report = {}
    try:
        for frame in frames:
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            if scene.camera is None:
                raise ValueError(f"no camera at {frame}")
            camera = scene.camera.evaluated_get(graph)
            report[frame] = {"camera": camera.name, "eyes": {
                name: sample(scene, graph, camera, scene.objects[name]) for name in EYES}}
    finally:
        scene.frame_set(start[0], subframe=start[1])
        scene.camera = start[2]
    return report


if __name__ == '__main__':
    import bpy
    args = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    frames = tuple(map(int, args)) or FRAMES
    print("EP01_EYES", json.dumps(audit(bpy.context.scene, frames)))
