"""Prepare the exposed flap of EP01 WhitePaper on a disposable PaperStage."""
from math import radians
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HINGE = "EP01.PaperHinge"
GRIP = "EP01.PaperGrip"
AXIS_X = .054
KEYS = ((565, 0), (575, -12), (594, -12), (612, 0))


def _controller(scene, name, parent, world_location):
    obj = bpy.data.objects.new(name, None)
    scene.collection.objects.link(obj)
    obj.parent = parent
    obj.matrix_world = parent.matrix_world.copy()
    obj.matrix_world.translation = world_location
    obj.empty_display_size = .012
    return obj


def apply(scene):
    """Install a right-edge hinge once. Leave actor animation to the acting module."""
    if (scene != bpy.context.scene or scene.frame_start != 1 or scene.frame_end != 740
            or scene.render.fps != 20 or scene.render.fps_base != 1):
        raise ValueError("Expected active 1..740 EP01 Stage at 20 fps")
    paper = scene.objects["WhitePaper"]
    desk = scene.objects["Desk"]
    marks = [scene.objects["EP01.Wax." + name] for name in ("FirstStar", "Shadow")]
    if (paper.parent != desk or paper.animation_data or paper.constraints
            or paper.data.users != 1 or paper.data.shape_keys or len(paper.data.vertices) != 8
            or any(m.parent != paper or m.type != 'CURVE' for m in marks)
            or any(name in bpy.data.objects for name in (HINGE, GRIP))):
        raise ValueError("Use a fresh PaperStage with unmodified white sheet and wax")
    if ((paper.location - Vector((-.069, -.283, .553))).length > 1e-5
            or (paper.rotation_euler.to_matrix().col[2] - Vector((0, 0, 1))).length > 1e-5
            or abs(paper.rotation_euler.z - .114) > 1e-5):
        raise ValueError("Unexpected white sheet placement")
    saved = scene.frame_current, scene.frame_subframe
    try:
        scene.frame_set(KEYS[0][0])
        night = scene.objects["NightPaper"]
        if night.parent != desk or night.location.x + night.dimensions.x/2 > AXIS_X - .002:
            raise ValueError("NightPaper still covers the fold")
        # Cut the base mesh in desk space, before bevel. Use a single rigid
        # flap so the star and shadow can follow it without stretching.
        to_sheet = paper.matrix_local.inverted()
        bm = bmesh.new()
        try:
            bm.from_mesh(paper.data)
            bmesh.ops.bisect_plane(
                bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-6,
                plane_co=to_sheet @ Vector((AXIS_X, 0, 0)),
                plane_no=to_sheet.to_3x3() @ Vector((1, 0, 0)))
            if len(bm.verts) != 12:
                raise ValueError("Fold did not cross both long edges")
            bm.to_mesh(paper.data)
        finally:
            bm.free()
        flap = paper.vertex_groups.new(name=HINGE)
        flap.add([v.index for v in paper.data.vertices
                  if (paper.matrix_local @ v.co).x > AXIS_X + 1e-5], 1, 'REPLACE')
        pivot = desk.matrix_world @ Vector((AXIS_X, -.283, .553))
        hinge = _controller(scene, HINGE, desk, pivot)
        bpy.context.view_layer.update()
        hook = paper.modifiers.new(HINGE, 'HOOK')
        hook.object = hinge
        hook.vertex_group = flap.name
        hook.falloff_type = 'NONE'
        hook.matrix_inverse = hinge.matrix_world.inverted() @ paper.matrix_world
        paper.modifiers.move(len(paper.modifiers) - 1, 0)

        # Only 1 mm between stacked sheets. Keep XY stroke width while
        # compressing the relief so both marks fit below the blue underside.
        for mark, z in zip(marks, (.00281, .00259)):
            mark.scale.z = .12
            mark.location.z = z
            mark.parent = hinge
            mark.matrix_parent_inverse = hook.matrix_inverse.copy()
        grip = _controller(scene, GRIP, hinge,
                           paper.matrix_world @ Vector((.328, .218, .0025)))
        for frame, degrees in KEYS:
            hinge.rotation_euler.y = radians(degrees)
            hinge.keyframe_insert(data_path="rotation_euler", index=1, frame=frame)
    finally:
        scene.frame_set(saved[0], subframe=saved[1])
    return grip


if __name__ == "__main__":
    path = Path.cwd() / "LiftStage.blend"
    if path.exists():
        raise FileExistsError(path)
    apply(bpy.context.scene)
    bpy.ops.wm.save_as_mainfile(filepath=str(path), copy=True)
