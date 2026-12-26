"""EP01 Stage motion diagnostics. Run in Blender on an inspected local scene."""
import json
import math
from collections import defaultdict

FRAMES = (*range(1, 361), *range(501, 741))
TARGETS = ("Crayon",) + tuple(
    f"{child}.{part}" for child in ("Mia", "Leo")
    for part in ("Head", "L.Pupil", "R.Pupil", "L.Wrist", "R.Wrist",
                 "L.Ankle", "R.Ankle")
)


def summarize(samples, dimensions, cuts=()):
    """Rank second differences. None denotes a projection outside the frame."""
    if len(samples) != len(FRAMES):
        raise ValueError("incomplete Stage track")
    for point in samples:
        if point is not None and (len(point) != dimensions or
                                  not all(map(math.isfinite, point))):
            raise ValueError("invalid point")
    changes = []
    for i in range(1, len(samples) - 1):
        a, b, c = samples[i-1:i+2]
        if FRAMES[i+1] - FRAMES[i-1] != 2 or None in (a, b, c):
            continue
        if dimensions == 2 and (FRAMES[i] in cuts or FRAMES[i+1] in cuts):
            continue
        changes.append((math.hypot(*(z - 2*y + x for x, y, z in zip(a, b, c))), FRAMES[i]))
    return {
        "triples": len(changes),
        "rms": math.sqrt(math.fsum(v*v for v, _ in changes)/len(changes)) if changes else None,
        "peaks": [{"frame": frame, "change": value}
                  for value, frame in sorted(changes, reverse=True)[:5] if value > 0],
    }


def audit(scene):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view

    render = scene.render
    if (scene.frame_start, scene.frame_end, render.fps / render.fps_base) != (1, 740, 20):
        raise ValueError("expected frames 1..740 at 20 fps")
    objects = {name: scene.objects[name] for name in TARGETS}
    world, screen = defaultdict(list), defaultdict(list)
    cuts = {m.frame for m in scene.timeline_markers if m.camera and m.frame in FRAMES}
    width = render.resolution_x * render.resolution_percentage // 100
    height = render.resolution_y * render.resolution_percentage // 100
    initial = scene.frame_current, scene.frame_subframe, scene.camera
    previous = None
    try:
        for frame in FRAMES:
            scene.frame_set(frame)
            if not scene.camera or scene.camera.type != "CAMERA":
                raise ValueError(f"missing camera at {frame}")
            graph = bpy.context.evaluated_depsgraph_get()
            camera = scene.camera.evaluated_get(graph)
            if previous and previous != camera.name:
                cuts.add(frame)
            previous = camera.name
            for name, obj in objects.items():
                p = obj.evaluated_get(graph).matrix_world.translation
                world[name].append(tuple(p))
                x, y, depth = world_to_camera_view(scene, camera, p)
                if not all(map(math.isfinite, (x, y, depth))):
                    raise ValueError(f"invalid projection {name} at {frame}")
                inside = (camera.data.clip_start <= depth <= camera.data.clip_end
                          and 0 <= x <= 1 and 0 <= y <= 1)
                screen[name].append((x*width, (1-y)*height) if inside else None)
    finally:
        scene.frame_set(initial[0], subframe=initial[1])
        scene.camera = initial[2]
    return {"resolution": [width, height], "camera_boundaries": sorted(cuts),
            "stage_frames": len(FRAMES),
            "tracks": {name: {"world_units_per_frame2": summarize(world[name], 3),
                              "pixels_per_frame2": summarize(screen[name], 2, cuts)}
                       for name in TARGETS}}


if __name__ == "__main__":
    import bpy
    print("EP01_MOTION " + json.dumps(audit(bpy.context.scene), allow_nan=False))
