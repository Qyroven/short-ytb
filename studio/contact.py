"""Vertical ground contact for EP01's unparented, articulated Blender rigs."""
from math import isfinite

import bpy
from mathutils import Vector


def _lowest(meshes, graph):
    # Bounding boxes only prune candidates. A rotated box can extend far below a shoe.
    candidates = []
    for mesh in meshes:
        obj = mesh.evaluated_get(graph)
        bound = min((obj.matrix_world @ Vector(c)).z for c in obj.bound_box)
        candidates.append((bound, obj))
    low = float("inf")
    for bound, obj in sorted(candidates, key=lambda pair: pair[0]):
        if bound > low + 1e-6:
            break
        matrix = obj.matrix_world
        for vertex in obj.data.vertices:
            low = min(low, (matrix @ vertex.co).z)
    if not isfinite(low):
        raise ValueError("No finite mesh height")
    return low


def measure(scene, tags, start, end):
    """Return lowest visible mesh Z and original root Z at each integer frame."""
    if scene != bpy.context.scene or not scene.frame_start <= start <= end <= scene.frame_end:
        raise ValueError("Expected an inclusive interval in the active scene")
    rigs = {}
    for tag in tags:
        root = scene.objects.get(tag)
        if root is None or root.parent or root.constraints or tag in rigs:
            raise ValueError(f"Expected a distinct unconstrained root: {tag}")
        meshes = [m for m in root.children_recursive if m.type == 'MESH' and not m.hide_render]
        if not meshes:
            raise ValueError(f"No render meshes under {tag}")
        rigs[tag] = root, meshes
    if not rigs:
        raise ValueError("No characters")
    samples = {tag: {} for tag in rigs}
    saved = scene.frame_current, scene.frame_subframe
    try:
        for f in range(start, end + 1):
            scene.frame_set(f)
            graph = bpy.context.evaluated_depsgraph_get()
            for tag, (root, meshes) in rigs.items():
                samples[tag][f] = _lowest(meshes, graph), root.location.z
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
    return samples


def bake(scene, tags, start, end, *, floor_z, airborne):
    """Key only root Z. Pass explicit airborne frame sets per character.

    Use a working copy. A change to a key may affect interpolation outside the
    requested span. This operates on rigid meshes, not cloth, IK or terrain.
    """
    tags = tuple(tags)
    if not isfinite(floor_z) or set(airborne) != set(tags):
        raise ValueError("Specify a flat floor and flight frames for each rig")
    free = {tag: set(airborne[tag]) for tag in tags}
    for frames in free.values():
        if any(type(f) is not int or not start <= f <= end for f in frames):
            raise ValueError("Flight frame outside the requested interval")
    # Solve from the original animation before inserting any new keys.
    before = measure(scene, tags, start, end)
    saved = scene.frame_current, scene.frame_subframe
    try:
        for tag, samples in before.items():
            root = scene.objects[tag]
            for frame, (low, original) in samples.items():
                delta = floor_z - low
                if frame in free[tag]:
                    delta = max(0.0, delta)
                root.location.z = original + delta
                if not root.keyframe_insert(data_path="location", index=2, frame=frame):
                    raise RuntimeError(f"Cannot key {tag} at frame {frame}")
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
    return before
