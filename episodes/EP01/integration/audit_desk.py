"""Read-only EP01 tabletop penetration scan for the rigid Studio hand meshes."""
from math import isfinite
import json
from mathutils import Vector

import bpy
from mathutils.bvhtree import BVHTree


def frame_numbers():
    yield from range(1, 361)
    yield from range(501, 741)


def resolve(scene):
    # The bevel belongs to the large desk slab, not either paper or a leg.
    slabs = [obj for obj in scene.objects["Desk"].children
             if obj.type == 'MESH' and obj.dimensions.x > 1.0
             and obj.dimensions.y > 0.8]
    if len(slabs) != 1:
        raise ValueError(f"Expected one Studio tabletop, found {len(slabs)}")
    parts = {}
    for name in ("Mia", "Leo"):
        for side in ("L", "R"):
            for joint in ("Elbow", "Wrist"):
                key = f"{name}.{side}.{joint}"
                meshes = [obj for obj in scene.objects[key].children
                          if obj.type == 'MESH']
                if not meshes:
                    raise ValueError(f"No direct meshes on {key}")
                parts[key] = meshes
    return slabs[0], parts


def tabletop(obj):
    # World-space distances in metres, including the evaluated bevel.
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    faces = [tuple(p.vertices) for p in obj.data.polygons]
    if not vertices or not faces or obj.matrix_world.determinant() <= 0:
        raise ValueError("Invalid tabletop or reversed orientation")
    bounds = [(min(axis), max(axis)) for axis in zip(*vertices)]
    return BVHTree.FromPolygons(vertices, faces), bounds


def penetration(obj, tree, bounds):
    matrix = obj.matrix_world
    corners = [matrix @ p for p in map(Vector, obj.bound_box)]
    if any(max(coords) < lo or min(coords) > hi
           for coords, (lo, hi) in zip(zip(*corners), bounds)):
        return 0.0
    deepest = 0.0
    for vertex in obj.data.vertices:
        point = matrix @ vertex.co
        if any(x < lo or x > hi for x, (lo, hi) in zip(point, bounds)):
            continue
        surface, normal, _, distance = tree.find_nearest(point)
        # The desk is closed, convex and outward-facing. A nearby point
        # outside its rounded rim must not be counted as inside the box.
        if (point - surface).dot(normal) < 0:
            deepest = max(deepest, distance)
    return deepest * 1000


def scan(scene, frames=None, tolerance_mm=0.5):
    if not isfinite(tolerance_mm) or tolerance_mm < 0:
        raise ValueError("Expected a nonnegative finite tolerance")
    slab, parts = resolve(scene)
    original = scene.frame_current, scene.frame_subframe
    hits = []
    count = 0
    try:
        for frame in frame_numbers() if frames is None else frames:
            scene.frame_set(frame)
            graph = bpy.context.evaluated_depsgraph_get()
            tree, bounds = tabletop(slab.evaluated_get(graph))
            for joint, meshes in parts.items():
                depth, mesh = max((penetration(obj.evaluated_get(graph), tree, bounds),
                                   obj.name) for obj in meshes)
                if depth > tolerance_mm:
                    hits.append(dict(frame=frame, joint=joint, mesh=mesh,
                                     depth_mm=round(depth, 4)))
            count += 1
    finally:
        scene.frame_set(original[0], subframe=original[1])
    return dict(frames=count, groups=len(parts), tolerance_mm=tolerance_mm, hits=hits)


if __name__ == "__main__":
    report = scan(bpy.context.scene)
    print(json.dumps(report))
    if report["hits"]:
        raise RuntimeError("Inspect EP01 arm/desk intersections above")
