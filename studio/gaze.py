"""EP01 rigid-eye diagnostics and optional pupil keys on a working copy."""
from math import atan2, degrees, hypot, isfinite

import bpy
from mathutils import Vector


def _parts(scene, tag, side):
    prefix = f"{tag}.{side}."
    eye = scene.objects[prefix + "Eye"]
    pupil = scene.objects[prefix + "Pupil"]
    if eye.parent != scene.objects[tag + ".Head"] or pupil.parent != eye:
        raise ValueError(f"Unexpected hierarchy at {prefix}Eye")

    def meshes(material):
        return [o for o in eye.children if o.type == 'MESH' and o.active_material
                and o.active_material.name == material]

    # On Stage the iris and glints have generated names. Never use mesh indices.
    iris, glints = meshes("66382b"), meshes("ffffff")
    if len(iris) != 1 or len(glints) != 2:
        raise ValueError(f"Unexpected iris or glints at {prefix}Eye")
    return eye, (pupil, *iris, *glints)


def _project(eye, pupil, point):
    # Project the local -Y sight line onto the existing pupil plane. Do not
    # invert the scaled eye matrix during a blink (both eyes can have scale 0).
    if eye.constraints or eye.rotation_mode != 'XYZ':
        raise ValueError(f"{eye.name}: expected unconstrained Stage eye in XYZ mode")
    if max(eye.scale) - min(eye.scale) > 1e-5 or min(eye.scale) < 0:
        raise ValueError(f"{eye.name}: expected a uniform blink")
    basis = eye.parent.matrix_world.to_3x3() @ eye.rotation_euler.to_matrix()
    local = basis.inverted() @ (point - eye.matrix_world.translation)
    if local.y >= -1e-5 or pupil.location.y >= 0:
        raise ValueError(f"{eye.name}: target behind eye or invalid pupil depth")
    desired = local * (pupil.location.y / local.y)
    shift = desired - pupil.location
    shift.y = 0
    # Normalized ellipse with 1 mm margin inside the Stage sclera/iris radii.
    usage = hypot(desired.x / .018, desired.z / .016)
    error = None
    if eye.scale.x > 1e-5:
        ray = pupil.matrix_world.translation - eye.matrix_world.translation
        direction = point - eye.matrix_world.translation
        error = degrees(atan2(ray.cross(direction).length, ray.dot(direction)))
    return shift, usage, error


def _point(target):
    point = Vector(target)
    if len(point) != 3 or not all(isfinite(x) for x in point):
        raise ValueError("Expected a finite world-space XYZ point")
    return point


def measure(scene, tag, target):
    """Return current angular error (degrees or None when shut) and required travel ratio."""
    if scene != bpy.context.scene:
        raise ValueError("Use the active scene")
    bpy.context.view_layer.update()
    point = _point(target)
    result = {}
    for side in ("L", "R"):
        eye, parts = _parts(scene, tag, side)
        _, usage, error = _project(eye, parts[0], point)
        result[side] = {"error_deg": error, "usage": usage}
    return result


def bake(scene, tag, targets):
    """Key X/Z only after checking both eyes at all requested EP01 stage frames.

    targets is an explicit frame -> world point mapping for this helper only.
    Samples are independent of the acting module. Supply each desired key,
    including boundary poses. Blender interpolates between and holds outside.
    """
    if (scene != bpy.context.scene or not targets or scene.frame_start != 1
            or scene.frame_end != 740 or scene.render.fps != 20 or scene.render.fps_base != 1):
        raise ValueError("Expected active EP01 Stage and nonempty targets")
    for f in targets:
        if type(f) is not int or not 1 <= f <= 740 or 361 <= f <= 500:
            raise ValueError(f"Invalid stage frame {f}")
    rigs = [_parts(scene, tag, side) for side in ("L", "R")]
    for eye, parts in rigs:
        for obj in parts:
            if (obj.animation_data or obj.constraints or obj.lock_location[0]
                    or obj.lock_location[2]):
                raise ValueError(f"Preserve existing controls on {obj.name}")
    saved = scene.frame_current, scene.frame_subframe
    keys = []
    try:
        for f in sorted(targets):
            scene.frame_set(f)
            point = _point(targets[f])
            for eye, parts in rigs:
                shift, usage, _ = _project(eye, parts[0], point)
                if usage > 1:
                    raise ValueError(f"{eye.name} at {f}: turn head first (ratio {usage:.3f})")
                for obj in parts:
                    keys.append((f, obj, obj.location + shift))
        for f, obj, location in keys:
            for axis in (0, 2):
                obj.location[axis] = location[axis]
                if not obj.keyframe_insert(data_path="location", index=axis, frame=f):
                    raise RuntimeError(f"Could not key {obj.name} at {f}")
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
