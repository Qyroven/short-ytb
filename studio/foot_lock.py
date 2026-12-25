"""Horizontal support for rigid studio shoes. No animation is changed on import."""
from dataclasses import dataclass
from math import isfinite

import bpy
from mathutils import Vector


@dataclass(frozen=True)
class Hold:
    first: int
    last: int
    reference: int
    sides: tuple = ("L", "R")


def plan(scene, tag, start, end, holds, *, tolerance=.0001):
    """Compute root XY translations without editing keys. Use explicit flat-foot holds."""
    holds = tuple(holds)
    if (scene != bpy.context.scene or type(start) is not int or type(end) is not int
            or not scene.frame_start <= start < end <= scene.frame_end
            or not holds or not isfinite(tolerance) or tolerance <= 0):
        raise ValueError("Expected an active scene, valid range, holds and positive tolerance")
    root = scene.objects[tag]
    if root.parent or root.constraints or root.lock_location[0] or root.lock_location[1]:
        raise ValueError(f"{tag} needs a free, unparented root")
    previous = start - 1
    feet = {}
    for h in holds:
        if (not all(type(i) is int for i in (h.first, h.reference, h.last))
                or not previous < h.first <= h.reference <= h.last <= end
                or h.sides not in (("L",), ("R",), ("L", "R"))):
            raise ValueError("Expected ordered, disjoint holds with an internal reference")
        for side in h.sides:
            foot = scene.objects[f"{tag}.{side}.Ankle"]
            if foot not in root.children_recursive:
                raise ValueError(f"{foot.name} is not under {tag}")
            feet[side] = foot
        previous = h.last

    saved = scene.frame_current, scene.frame_subframe
    base, matrices = {}, {}
    try:
        for f in range(start, end + 1):
            scene.frame_set(f)
            base[f] = root.location.xy.copy()
            matrices[f] = {s: obj.matrix_world.copy() for s, obj in feet.items()}
    finally:
        scene.frame_set(saved[0], subframe=saved[1])

    # A translation fixes every point of a rigid shoe only if its basis is fixed.
    offsets = {start: Vector((0, 0)), end: Vector((0, 0))}
    for h in holds:
        for f in range(h.first, h.last + 1):
            deltas = []
            for side in h.sides:
                a = matrices[h.reference][side]
                b = matrices[f][side]
                if max(abs(a[i][j] - b[i][j]) for i in range(3) for j in range(3)) > 1e-5:
                    raise ValueError(f"{tag}.{side} changes shoe orientation or scale at {f}")
                deltas.append(a.translation.xy - b.translation.xy)
            shift = sum(deltas, Vector((0, 0))) / len(deltas)
            if any((d - shift).length > tolerance for d in deltas):
                raise ValueError(f"{tag}: incompatible foot anchors at {f}")
            if f in (start, end) and shift.length > tolerance:
                raise ValueError(f"{tag}: leave space to blend at frame {f}")
            if f not in (start, end):
                offsets[f] = shift

    # Blend only the correction between planted ranges, keeping authored motion.
    keys = sorted(offsets)
    for a, b in zip(keys, keys[1:]):
        for f in range(a + 1, b):
            t = (f - a) / (b - a)
            offsets[f] = offsets[a].lerp(offsets[b], t * t * (3 - 2 * t))
    return {f: base[f] + offsets[f] for f in base}


def bake_xy(scene, tag, start, end, holds):
    """On a working copy, key only root X and Y after validating the entire interval."""
    positions = plan(scene, tag, start, end, holds)
    root = scene.objects[tag]
    saved = scene.frame_current, scene.frame_subframe
    try:
        for frame, xy in positions.items():
            for axis in (0, 1):
                root.location[axis] = xy[axis]
                if not root.keyframe_insert(data_path="location", index=axis, frame=frame):
                    raise RuntimeError(f"Cannot key {tag} XY at {frame}")
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
