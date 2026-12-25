"""Run on a fresh Stage and separately on the regenerated EP01 insert."""
from math import cos, pi, sin
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_props


def near(a, b):
    assert (Vector(a) - Vector(b)).length < 1e-5, (a, b)


def check_star(star, scale):
    points = star.data.splines[0].points
    assert len(points) == 6
    for i, p in enumerate(points):
        angle = 4 * pi * i / 5
        xy = (star.matrix_world @ p.co.xyz).xy / scale
        near(xy, (.142*sin(angle), .145*cos(angle)-.018))


def check_insert(scene):
    dot = scene.objects["WaxDot"]
    page = dot.parent
    for f in range(1, 141):
        scene.frame_set(f)
        near((dot.matrix_world.translation - page.matrix_world.translation) / 10,
             (-.296, -.180, .003))
        if f in (1, 140):
            chalk = scene.objects["Chalk | pivot"]
            near(chalk.location.xy / 10, (-.13, -.025) if f == 1 else (.212, 0))
    near(page.location, (0, 0, 0))
    star, = [o for o in scene.objects if o.type == 'CURVE' and not o.parent
             and len(o.data.splines[0].points) == 6]
    check_star(star, 10)
    assert abs(star.data.bevel_factor_end - 1) < 1e-6
    print("Insert: 140 dot offsets, chalk entry/exit and finished star OK")


def bounds(obj):
    corners = [obj.matrix_world @ Vector(p) for p in obj.bound_box]
    return [(min(p[i] for p in corners), max(p[i] for p in corners)) for i in range(3)]


def check_stage(scene):
    camera = scene.camera
    marks = list(scene.timeline_markers)
    actors = {name: scene.objects[name].matrix_world.copy() for name in ("Mia", "Leo", "Crayon")}
    for invalid in (230, 361, True):
        try:
            paper_props.apply(scene, dot_frame=invalid)
        except ValueError:
            continue
        raise AssertionError("Accepted invalid dot timing")
    paper_props.apply(scene)
    count = len(scene.objects)
    try:
        paper_props.apply(scene)
    except ValueError:
        pass
    else:
        raise AssertionError("Applied twice")
    assert len(scene.objects) == count
    white, night = scene.objects["WhitePaper"], scene.objects["NightPaper"]
    wax = {o.name.removeprefix("EP01.Wax."): o for o in scene.objects
           if o.name.startswith("EP01.Wax.")}
    assert len(wax) == 27 and wax["FirstStar"].parent == white
    obstacles = [(o.name, bounds(o)) for o in scene.objects["Desk"].children
                 if o != night and o.type == "MESH"]
    for obj in [night, *wax.values()]:
        for curve in obj.animation_data.action.fcurves:
            assert all(not 361 <= k.co.x <= 500 for k in curve.keyframe_points)
    for f in (*range(1, 361), *range(501, 741)):
        scene.frame_set(f)
        for name, obj in wax.items():
            first = {"Dot": 254, "FirstStar": 81, "Shadow": 81}.get(name, 501)
            assert obj.hide_render == obj.hide_viewport == (f < first), (name, f)
        box = bounds(night)
        assert -.915 < box[0][0] < box[0][1] < .915
        assert -.80 < box[1][0] < box[1][1] < .24
        for name, other in obstacles:
            assert any(b < c or a > d for (a, b), (c, d) in zip(box, other)), (f, name)
        if f == 254:
            near(wax["Dot"].matrix_world.translation, (.089, -.186, .5625))
        if f == 501:
            near(night.location, (0, -.28, .559))
            near(wax["Dot"].location, (-.296, -.18, .0035))
            # Normalise back to the paper's coordinates.
            star = wax["Star"]
            for i, p in enumerate(star.data.splines[0].points):
                a = 4*pi*i/5
                near((star.matrix_world @ p.co.xyz).xy, (.142*sin(a), -.298+.145*cos(a)))
        if f >= 575:
            assert box[0][1] < bounds(wax["FirstStar"])[0][0]
            assert box[0][1] < .24  # The white sheet's near-right grip is exposed.
    assert camera == scene.camera and marks == list(scene.timeline_markers)
    for name, matrix in actors.items():
        assert scene.objects[name].matrix_world == matrix
    white.rotation_euler.x += .15
    bpy.context.view_layer.update()
    first = wax["FirstStar"]
    near(first.matrix_world.translation, white.matrix_world @ first.location)
    print("Stage: 600 frames, visibility, clearances, attachment and isolation OK")


if __name__ == "__main__":
    scene = bpy.context.scene
    assert scene.frame_start == 1 and scene.render.fps == 20 and scene.render.fps_base == 1
    if scene.frame_end == 140:
        check_insert(scene)
    else:
        check_stage(scene)
