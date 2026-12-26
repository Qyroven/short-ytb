"""Check joint spans and rank elbow/knee reversals on EP01 Stage."""
import json
from math import dist, isfinite, hypot

FRAMES = (*range(1, 361), *range(501, 741))
# Differences between joint pivots in studio/stage.py, in character space.
CHAINS = {
    ("Shoulder", "Elbow", "Wrist"): (hypot(.066, .035, .109), hypot(.027, .065, .074)),
    ("Hip", "Knee", "Ankle"): (.150, .134),
}


def measure(track, rest):
    """Compare middle joint motion against the midpoint of the two ends."""
    if set(track) != set(FRAMES):
        raise ValueError("expected exactly the 600 Stage frames")
    previous = None
    spans, steps = [], []
    for frame in FRAMES:
        points = track[frame]
        if len(points) != 3 or any(len(p) != 3 or not all(map(isfinite, p)) for p in points):
            raise ValueError(f"invalid joint at {frame}")
        a, b, c = points
        spans.append((max(abs(dist(a, b)-rest[0]), abs(dist(b, c)-rest[1])), frame))
        offset = tuple(y - (x + z)/2 for x, y, z in zip(a, b, c))
        if previous is not None and frame != 501:
            steps.append((dist(previous, offset), frame))
        previous = offset
    peak, when = max(spans)
    return {
        "max_span_error_mm": peak * 1000,
        "worst_span_frame": when,
        "frames_over_1mm": sum(error > .001 for error, _ in spans),
        "pairs": len(steps),
        "bend_steps": [{"to_frame": f, "mm": v*1000}
                       for v, f in sorted(steps, reverse=True)[:5] if v > .00001],
    }


def audit(scene):
    import bpy
    if (scene.frame_start, scene.frame_end, scene.render.fps/scene.render.fps_base) != (1, 740, 20):
        raise ValueError("expected EP01 at 20 fps")
    specs = {}
    for child in ("Mia", "Leo"):
        for side in ("L", "R"):
            for parts, lengths in CHAINS.items():
                names = [f"{child}.{side}.{part}" for part in parts]
                basis = child + ".Torso" if parts[0] == "Shoulder" else child
                specs[names[1]] = (scene.objects[basis], [scene.objects[n] for n in names], lengths)
    tracks = {name: {} for name in specs}
    initial = scene.frame_current, scene.frame_subframe, scene.camera
    try:
        for frame in FRAMES:
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            for name, (basis, joints, _) in specs.items():
                inv = basis.evaluated_get(graph).matrix_world.inverted()
                tracks[name][frame] = [
                    tuple(inv @ obj.evaluated_get(graph).matrix_world.translation) for obj in joints
                ]
    finally:
        scene.frame_set(initial[0], subframe=initial[1])
        scene.camera = initial[2]
    return {name: measure(track, specs[name][2]) for name, track in tracks.items()}


if __name__ == "__main__":
    import bpy
    report = audit(bpy.context.scene)
    print("EP01_JOINTS", json.dumps(report, allow_nan=False))
    if any(t["frames_over_1mm"] for t in report.values()):
        raise ValueError("joint span changed by more than 1 mm")
