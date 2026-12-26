"""Optional mouth shapes for unanimated Stage children. No keys on import or setup."""
from math import cos, sin, pi, sqrt
import bpy

# Half width, half height and corner lift in mm. Keep the bottom lip above the chin.
SHAPES = {"Rest": (42, 5, 3), "Smile": (55, 6, 18), "Worry": (39, 6, -10),
          "Oh": (23, 27, 0), "Talk": (44, 20, 6), "Joy": (56, 31, 15)}
STEPS = 32


def points(name):
    width, height, lift = SHAPES[name]
    for i in range(STEPS + 1):
        a = pi * i / STEPS
        u = -cos(a)
        x = width * u / 1000
        mid = (-105 + lift * u*u) / 1000
        half = height * sin(a) / 1000
        # Lower band opens into a tongue on open poses, tapers at both corners.
        band = max(height - 6, 0) * .00068 * sin(a)**3
        levels = (mid,) if i in (0, STEPS) else (mid-half, mid-half+band+.0001, mid+half)
        for z in levels:
            # Stage face in Head space, with a small clearance from the curved skin.
            y = -.071 - .20 * sqrt(1 - (x/.248)**2 - ((z+.013)/.227)**2) - .002
            yield x, y, z


def faces():
    for i in range(STEPS):
        left = (0,)*3 if i == 0 else tuple(range(3*i-2, 3*i+1))
        right = (3*STEPS-2,)*3 if i == STEPS-1 else tuple(range(3*i+1, 3*i+4))
        for row in (0, 1):
            yield tuple(dict.fromkeys((left[row], right[row], right[row+1], left[row+1])))


def install(scene, tag):
    """Call once on a fresh working copy before acting. Refuse existing mouth animation."""
    if tag not in ("Mia", "Leo"):
        raise ValueError(tag)
    head, smile = scene.objects[tag+".Head"], scene.objects[tag+".Smile"]
    name = tag+".Mouth"
    if (name in bpy.data.objects or smile.type != 'CURVE' or smile.parent != head
            or smile.animation_data or smile.data.animation_data or smile.data.shape_keys
            or smile.constraints or smile.hide_render or smile.hide_viewport):
        raise ValueError("Expected untouched Stage smile for " + tag)
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(list(points("Rest")), [], list(faces()))
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = head
    for color in ("532035", "df6373"):
        material = bpy.data.materials.new(name+"."+color)
        material.use_nodes = True
        shader = material.node_tree.nodes.get("Principled BSDF")
        rgb = tuple((v/255)**2.2 for v in bytes.fromhex(color)) + (1,)
        material.diffuse_color = rgb
        shader.inputs["Base Color"].default_value = rgb
        shader.inputs["Roughness"].default_value = .8
        mesh.materials.append(material)
    for poly in mesh.polygons:
        poly.material_index = int(poly.index % 2 == 0)
        poly.use_smooth = True
    for shape in SHAPES:
        key = obj.shape_key_add(name=shape, from_mix=False)
        for vertex, xyz in zip(key.data, points(shape)):
            vertex.co = xyz
    smile.hide_render = smile.hide_viewport = True
    return obj


def pose(obj, name, frame=None):
    """Select a single pose. Explicit frame numbers create linear interpolation."""
    if name not in SHAPES:
        raise ValueError(name)
    if frame is not None and (type(frame) is not int or not 1 <= frame <= 740 or 361 <= frame <= 500):
        raise ValueError("Expected a studio frame")
    keys = obj.data.shape_keys
    for key in list(keys.key_blocks)[1:]:
        key.value = float(key.name == name)
        if frame is not None:
            key.keyframe_insert(data_path="value", frame=frame)
    if frame is not None:
        for curve in keys.animation_data.action.fcurves:
            for point in curve.keyframe_points:
                if point.co.x == frame:
                    point.interpolation = 'LINEAR'
