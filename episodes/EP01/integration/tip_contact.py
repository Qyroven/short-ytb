"""Read-only diagnostics for the EP01 crayon, on a selected Stage frame."""
from dataclasses import dataclass
from math import degrees
from mathutils import Vector
import bpy


@dataclass(frozen=True)
class Contact:
    gap_mm: float
    miss_mm: float
    tilt_deg: float
    correction_world: Vector


def measure(scene):
    """Measure nib to paper, not nib to the raised decorative dot.

    correction_world is a translation in metres for the current orientation.
    It is not a key or a guarantee of whole-body collision clearance.
    """
    if scene != bpy.context.scene or not (1 <= scene.frame_current <= 360
                                         or 501 <= scene.frame_current <= 740):
        raise ValueError("Select an EP01 studio frame")
    graph = bpy.context.evaluated_depsgraph_get()
    paper = scene.objects["NightPaper"]
    dot = scene.objects["EP01.Wax.Dot"]
    if dot.parent != paper:
        raise ValueError("Wax dot detached from NightPaper")
    root = scene.objects["Crayon"]
    to_local = root.matrix_world.inverted()
    normal = (paper.matrix_world.to_3x3().inverted().transposed() @ Vector((0, 0, 1))).normalized()
    axis = (root.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    if axis.dot(normal) >= 0:
        raise ValueError("Point the nib toward the paper first")
    top = max((paper.matrix_world @ Vector(c)).dot(normal) for c in paper.bound_box)
    center = dot.matrix_world.translation
    target = center + normal * (top - center.dot(normal))
    # Resolve the tip by its local top face, not an unstable Rail.* suffix.
    bodies = []
    tips = []
    for child in root.children_recursive:
        if child.type != "MESH" or child.hide_render:
            continue
        obj = child.evaluated_get(graph)
        points = [obj.matrix_world @ v.co for v in obj.data.vertices]
        if abs(max((to_local @ p).z for p in points) - .184) < .0001:
            tips.append(points)
        else:
            bodies.extend(points)
    if len(tips) != 1:
        raise ValueError("Expected one 184 mm Stage nib")
    low = min(p.dot(normal) for p in tips[0])
    if any(p.dot(normal) < low - 1e-6 for p in bodies):
        raise ValueError("Body would touch before the tip")
    # Average the support face when the nib is perpendicular to the surface.
    face = [p for p in tips[0] if p.dot(normal) - low < 1e-6]
    support = sum(face, Vector((0, 0, 0))) / len(face)
    correction = target - support
    tangent = correction - normal * correction.dot(normal)
    return Contact((low - top) * 1000, tangent.length * 1000,
                   degrees(axis.angle(-normal)), correction)
