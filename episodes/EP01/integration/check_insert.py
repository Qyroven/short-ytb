"""Blender check for the standalone 140-frame EP01 insert, after reopening."""
from itertools import combinations

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from mathutils.bvhtree import BVHTree

EPS = 1e-5
LANDINGS = {1, 24, 46, 124, 140}
PROPS = ("SpareRed", "SpareHoney", "SpareMint", "SpareBlue",
         "BlockMint", "BlockRed", "BlockBlue")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def vertices(obj):
    return [obj.matrix_world @ v.co for v in obj.data.vertices]


def surface(obj):
    return BVHTree.FromPolygons(vertices(obj), [p.vertices[:] for p in obj.data.polygons])


def check_props(scene, deps):
    objects = scene.objects
    white = objects["InsertWhite"].evaluated_get(deps)
    desk = objects["InsertDesk"].evaluated_get(deps)
    top = max(v.z for v in vertices(white))
    desk_z = max(v.z for v in vertices(desk))
    sheet = surface(white)
    props = {}
    for name in PROPS:
        obj = objects[name].evaluated_get(deps)
        require(not obj.animation_data and not obj.parent and not obj.constraints,
                f"{name} must be static for the swept-volume check")
        points = vertices(obj)
        z = min(v.z for v in points)
        props[name] = surface(obj)
        if name == "SpareRed":
            require(abs(z - top) < EPS, f"{name} not level with white sheet")
            local = white.matrix_world.inverted()
            for point in points:
                p = local @ point
                require(abs(p.x) < 3.5 - .02 and abs(p.y) < 2.5 - .02,
                        "Red crayon overhangs white sheet")
        else:
            require(abs(z - desk_z) < EPS, f"{name} not grounded on desk")
            require(not sheet.overlap(props[name]), f"{name} intersects white sheet")
        # Entire travel of the unrotated blue sheet, including between frames.
        require(max(v.x for v in points) < -3.35 or min(v.x for v in points) > 11.35
                or max(v.y for v in points) < -2.275 or min(v.y for v in points) > 2.275,
                f"{name} obstructs sliding paper")
    for a, b in combinations(props, 2):
        require(not props[a].overlap(props[b]), f"{a} intersects {b}")
    return top


def check(scene):
    require((scene.frame_start, scene.frame_end, scene.frame_step) == (1, 140, 1)
            and scene.render.fps / scene.render.fps_base == 20, "Expected 361–500 at 20 fps")
    scene.frame_set(1)
    deps = bpy.context.evaluated_depsgraph_get()
    white_top = check_props(scene, deps)
    night = scene.objects["InsertNight"]
    hero = scene.objects["Chalk | pivot"]
    stroke = scene.objects["WaxStar"]
    cones = [o for o in hero.children if o.type == "MESH"
             and any(mod.type == "BEVEL" for mod in o.modifiers)]
    require(len(cones) == 5, "Expected body, tip and three wrapper parts")
    # Locate the actual tip cap on evaluated geometry, including the bevel.
    local = hero.matrix_world.inverted()
    body = [local @ v for o in cones for v in vertices(o.evaluated_get(deps))]
    peak = max(v.z for v in body)
    cap = [v for v in body if v.z >= peak - EPS]
    tip_local = sum(cap, Vector((0, 0, 0))) / len(cap)
    margin = 1.
    last_x = 8.
    max_error = 0.
    for f in range(1, 141):
        scene.frame_set(f)
        label = f"EP01 {360+f} (insert {f})"
        for child in hero.children:
            # Evaluated curve bounds include a unit control radius in 4.3.2.
            obj = child if child.type == "CURVE" else child.evaluated_get(deps)
            for corner in obj.bound_box:
                uv = world_to_camera_view(scene, scene.camera, obj.matrix_world @ Vector(corner))
                margin = min(margin, uv.x, uv.y, 1-uv.x, 1-uv.y)
        require(margin >= .05, label + " less than 5% camera margin")
        sheet = night.evaluated_get(deps)
        x = sheet.matrix_world.translation.x
        require(-EPS <= x <= last_x + EPS and (f > 25 or abs(x-8) < EPS)
                and (f < 46 or abs(x) < EPS), label + " unexpected slide")
        last_x = x
        corners = [sheet.matrix_world @ Vector(c) for c in sheet.bound_box]
        for axis, center, half in ((0, x, 3.35), (1, 0., 2.275), (2, 0., .02)):
            require(all(abs(abs(c[axis]-center)-half) < EPS for c in corners),
                    label + " paper outside expected bounds")
        left = x - 3.35
        points = [v for o in cones for v in vertices(o.evaluated_get(deps))]
        gap = min(v.z - (.02 if v.x >= left else white_top) for v in points)
        require(gap >= -EPS, label + f" body penetrates paper by {-gap}")
        if f in LANDINGS:
            require(abs(gap) < EPS, label + f" floating by {gap}")
        if 69 <= f <= 109:
            data = stroke.evaluated_get(deps).data
            require(data.bevel_factor_mapping_end == 'SEGMENTS', label + " stroke mapping")
            require(abs(data.bevel_factor_end - (f-69)/40) < EPS, label + " stroke time")
            knots = data.splines[0].points
            require(len(knots) == 6, label + " expected five strokes")
            t = data.bevel_factor_end * 5
            i = min(int(t), 4)
            end = stroke.matrix_world @ knots[i].co.xyz.lerp(knots[i+1].co.xyz, t-i)
            tip = hero.matrix_world @ tip_local
            error = (tip-end).length
            require(error < EPS, label + f" tip off path by {error}")
            max_error = max(error, max_error)
    print(f"PASS 140 frames, 7 props, 5 landings, 41 stroke frames, max tip error {max_error:.8f}, margin {margin:.3%}")


if __name__ == "__main__":
    check(bpy.context.scene)
