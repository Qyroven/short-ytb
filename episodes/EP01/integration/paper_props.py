"""EP01 tabletop continuity, applied once to a fresh Stage before acting and cameras."""
from math import cos, pi, sin

import bmesh
import bpy

# Suggested paper blocking. No stage keys inside the standalone insert.
SLIDE = (
    (1, .50, -.006), (181, .50, -.006), (230, .385, -.006),
    (281, .385, -.006), (325, .50, -.006), (360, .50, -.006),
    (501, 0, -.28), (511, 0, -.28), (532, -.06, -.16),
    (570, -.292, -.16), (740, -.292, -.16),
)
DOT = (-.296, -.18, .0035)
PREFIX = "EP01.Wax."


def _white_sheet(scene):
    # Before WhitePaper was named, Blender assigned a non-portable Block.* name.
    desk = scene.objects["Desk"]
    if "WhitePaper" in scene.objects:
        paper = scene.objects["WhitePaper"]
        if paper.parent != desk or paper.type != "MESH":
            raise ValueError("WhitePaper must be a Desk mesh")
        return paper
    matches = [o for o in desk.children if o.type == "MESH"
               and abs(o.location.z - .553) < .00001
               and abs(o.dimensions.z - .005) < .00001]
    if len(matches) != 1:
        raise ValueError("Need exactly one white sheet")
    return matches[0]


def _mark(scene, parent, name, data, material, first):
    obj = bpy.data.objects.new(PREFIX + name, data)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.data.materials.append(material)
    for prop in ("hide_render", "hide_viewport"):
        setattr(obj, prop, True)
        obj.keyframe_insert(data_path=prop, frame=first - 1 if first != 501 else 360)
        setattr(obj, prop, False)
        obj.keyframe_insert(data_path=prop, frame=first)
    return obj


def _round(scene, parent, name, location, scale, material, first):
    mesh = bpy.data.meshes.new(PREFIX + name)
    bm = bmesh.new()
    try:
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1)
        bm.to_mesh(mesh)
    finally:
        bm.free()
    obj = _mark(scene, parent, name, mesh, material, first)
    obj.location = location
    obj.scale = scale
    for face in mesh.polygons:
        face.use_smooth = True
    return obj


def _star(scene, parent, name, centre, scale, depth, material, first):
    stroke = bpy.data.curves.new(PREFIX + name, "CURVE")
    stroke.dimensions = "3D"
    stroke.bevel_depth = depth
    stroke.bevel_resolution = 3
    line = stroke.splines.new("POLY")
    line.points.add(5)
    for i, point in enumerate(line.points):
        angle = 4 * pi * i / 5
        point.co = (scale * .142 * sin(angle), scale * (.145 * cos(angle) - .018), 0, 1)
    obj = _mark(scene, parent, name, stroke, material, first)
    obj.location = centre
    return obj


def apply(scene, *, dot_frame=254):
    """Add paper and wax keys only. Author the actor contact separately."""
    if scene != bpy.context.scene or (scene.frame_start, scene.frame_end,
            scene.render.fps, scene.render.fps_base) != (1, 740, 20, 1):
        raise ValueError("Expected active 1..740 Stage at 20 fps")
    if type(dot_frame) is not int or not 231 <= dot_frame <= 280:
        raise ValueError("Choose the touch frame in the dot shot")
    white = _white_sheet(scene)
    night = scene.objects["NightPaper"]
    if (night.parent != scene.objects["Desk"] or night.type != "MESH"
            or night.animation_data or night.constraints
            or any(o.name.startswith(PREFIX) for o in bpy.data.objects)):
        raise ValueError("Use a clean Stage with an unanimated NightPaper")
    wax = bpy.data.materials["fff5dc"]
    gold = bpy.data.materials["ffb620"]
    white.name = "WhitePaper"
    for frame, x, y in SLIDE:
        night.location = (x, y, .559)
        night.keyframe_insert(data_path="location", frame=frame)

    # Faint raised wax on white. Attachment stays local when the sheet is lifted.
    first_wax = wax.copy()
    first_wax.name = PREFIX + "RakingLight"
    shader = next(n for n in first_wax.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    shader.inputs["Roughness"].default_value = .18
    # Art-directed shadow on the raised edges as the white page comes into light.
    color = shader.inputs["Base Color"]
    color.keyframe_insert(data_path="default_value", frame=535)
    color.default_value = (.21, .27, .36, 1)
    color.keyframe_insert(data_path="default_value", frame=575)
    _star(scene, white, "Shadow", (.227, -.003, .0027), .63, .0045, first_wax, 81)
    _star(scene, white, "FirstStar", (.224, 0, .0045), .63, .0036, wax, 81)
    _round(scene, night, "Dot", DOT, (.009, .009, .0013), wax, dot_frame)
    # The insert's 6.7 x 4.55 sheet maps to .67 x .455 m. Its top is at .020.
    _star(scene, night, "Star", (0, 0, .0051), 1, .0045, wax, 501)
    for i in range(5):
        a = 4 * pi * i / 5
        _round(scene, night, f"Tip{i}", (.142*sin(a), .145*cos(a)-.018, .0051),
               (.0046,)*3, wax, 501)
    for i in range(12):
        a = 2 * pi * i / 12
        x, y = .22*cos(a), .19*sin(a)
        if x > .17:
            continue
        for axis, (w, h) in enumerate(((.0098, .00182), (.00182, .0098))):
            _round(scene, night, f"Spark{i}.{axis}", (x, y, .0065),
                   (w, h, .0021), gold if i % 2 else wax, 501)
    scene.frame_set(scene.frame_current, subframe=scene.frame_subframe)


if __name__ == "__main__":
    from pathlib import Path

    target = Path.cwd() / "PaperStage.blend"
    if target.exists():
        raise FileExistsError(target)
    apply(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), copy=True)
