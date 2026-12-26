"""Measure a rigid Studio finger against an evaluated paper marker, in mm."""
import json
from math import isfinite

import bpy
from mathutils.bvhtree import BVHTree


def surface(obj):
    if obj.type != 'MESH' or not obj.data.polygons or obj.matrix_world.determinant() <= 0:
        raise ValueError(f"Expected an outward-facing mesh with positive scale: {obj.name}")
    matrix = obj.matrix_world
    return BVHTree.FromPolygons([matrix @ v.co for v in obj.data.vertices],
                               [tuple(p.vertices) for p in obj.data.polygons])


def fingers(wrist):
    # Stage's five finger ellipsoids are smaller than the palm and cuff.
    # Avoid generated Round.xxx identifiers. Fail closed if the rig changes.
    children = [o for o in wrist.children if o.type == 'MESH']
    selected = [o for o in children if max(o.dimensions) < 0.065]
    if len(selected) != 5 or len(children) != 7:
        raise ValueError(f"Unexpected hand geometry under {wrist.name}")
    return selected


def sample(finger, point):
    nearest, normal, _, distance = surface(finger).find_nearest(point)
    gap = distance * 1000
    if (point - nearest).dot(normal) < 0:
        gap = -gap
    return gap, nearest


def scan(scene, *, wrist="Leo.R.Wrist", marker="EP01.PaperGrip", paper="WhitePaper",
         start=565, end=612, gap_mm=2.0, slip_mm=3.0, paper_mm=0.5):
    """Track one material point on a rigid finger, even if another finger takes over."""
    if scene != bpy.context.scene or not (501 <= start <= end <= 740):
        raise ValueError("Use the active scene and an inclusive post-insert interval")
    if any(not isfinite(x) or x < 0 for x in (gap_mm, slip_mm, paper_mm)):
        raise ValueError("Tolerances must be finite and nonnegative")
    target, sheet = scene.objects[marker], scene.objects[paper]
    saved = scene.frame_current, scene.frame_subframe
    rows = []
    try:
        scene.frame_set(start)
        digits = fingers(scene.objects[wrist])
        for frame in range(start, end + 1):
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            point = target.evaluated_get(graph).matrix_world.translation
            _, normal, _, miss = surface(sheet.evaluated_get(graph)).find_nearest(point)
            hand = {o.name: o.evaluated_get(graph) for o in digits}
            contacts = {key: sample(obj, point) for key, obj in hand.items()}
            if frame == start:
                key = min(contacts, key=lambda k: (abs(contacts[k][0]), k))
                anchored = abs(contacts[key][0]) <= gap_mm and miss * 1000 <= paper_mm
                local = hand[key].matrix_world.inverted() @ contacts[key][1]
            delta = hand[key].matrix_world @ local - point
            slip = (delta - normal * delta.dot(normal)).length * 1000
            gap = contacts[key][0]
            deepest = min(value[0] for value in contacts.values())
            flags = []
            if miss * 1000 > paper_mm:
                flags.append("marker_off_paper")
            if gap > gap_mm:
                flags.append("gap")
            if deepest < -gap_mm:
                flags.append("inside_finger")
            if anchored and slip > slip_mm:
                flags.append("slip")
            rows.append(dict(frame=frame, gap_mm=round(gap, 3),
                             min_gap_mm=round(deepest, 3), slip_mm=round(slip, 3) if anchored else None,
                             marker_miss_mm=round(miss * 1000, 3), flags=flags))
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
    return dict(wrist=wrist, finger=key, anchored=anchored, frames=len(rows), samples=rows)


if __name__ == "__main__":
    report = scan(bpy.context.scene)
    print(json.dumps(report))
    if any(row["flags"] for row in report["samples"]):
        raise RuntimeError("Review grip flags in the JSON above")
