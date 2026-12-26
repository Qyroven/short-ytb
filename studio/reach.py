"""Measure geometric reach at the current frame, without changing the scene."""
from dataclasses import dataclass

import bpy
from mathutils.bvhtree import BVHTree


@dataclass(frozen=True)
class Reach:
    arm_limit: float
    shoulder_distance: float
    nearest_hand_vertex: float
    intersects: bool

    @property
    def shortfall(self):
        """Lower bound on missing reach with a fixed shoulder and rigid links."""
        return max(0.0, self.shoulder_distance - self.arm_limit)


def _surface(obj):
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    faces = [p.vertices[:] for p in obj.data.polygons]
    if not vertices or not faces:
        raise ValueError(f"Empty surface: {obj.name}")
    return vertices, BVHTree.FromPolygons(vertices, faces)


def measure(scene, tag, side, target="WhitePaper"):
    """Rigid unit-scale joint chain and one mesh target. All distances in metres."""
    if scene != bpy.context.scene or side not in ("L", "R"):
        raise ValueError("Use the active scene and L or R")
    graph = bpy.context.evaluated_depsgraph_get()
    sheet = scene.objects[target]
    if sheet.type != "MESH":
        raise ValueError("The target must be one mesh")
    _, surface = _surface(sheet.evaluated_get(graph))
    arm, forearm, hand = [scene.objects[f"{tag}.{side}.{joint}"]
                           for joint in ("Shoulder", "Elbow", "Wrist")]
    if forearm.parent != arm or hand.parent != forearm:
        raise ValueError("Unexpected arm hierarchy")
    joints = [o.evaluated_get(graph).matrix_world for o in (arm, forearm, hand)]
    if any(not m.to_3x3().is_orthogonal or
           any(abs(scale - 1) > 1e-5 for scale in m.to_scale()) for m in joints):
        raise ValueError("Expected rigid arm transforms")
    shoulder, elbow, wrist = [m.translation for m in joints]
    radius = 0.0
    gap = float("inf")
    intersects = False
    for child in hand.children_recursive:
        if child.type != "MESH" or child.hide_render:
            continue
        vertices, hull = _surface(child.evaluated_get(graph))
        radius = max(radius, max((v - wrist).length for v in vertices))
        gap = min(gap, min(surface.find_nearest(v)[3] for v in vertices))
        intersects |= bool(surface.overlap(hull))
    if not radius:
        raise ValueError("Missing hand geometry")
    limit = (shoulder - elbow).length + (elbow - wrist).length + radius
    return Reach(limit, surface.find_nearest(shoulder)[3], gap, intersects)
