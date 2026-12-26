"""Regression checks on saved LiftStage.blend. Never save the test poses."""
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paper_lift import GRIP, HINGE, apply
from tip_contact import measure


def surface(obj, graph):
    evaluated = obj.evaluated_get(graph)
    mesh = evaluated.to_mesh()
    try:
        pts = [evaluated.matrix_world @ v.co for v in mesh.vertices]
        tree = BVHTree.FromPolygons(pts, [p.vertices[:] for p in mesh.polygons])
        return tree, pts
    finally:
        evaluated.to_mesh_clear()


def check_lift(scene):
    s = scene.objects
    assert scene.frame_end == 740 and scene.render.fps == 20
    assert s[HINGE].parent == s["Desk"] and s[GRIP].parent == s[HINGE]
    try:
        apply(scene)
    except ValueError:
        pass
    else:
        raise AssertionError("Duplicate lift")
    positions = {}
    minimum = float("inf")
    maximum = 0
    for f in (*range(1, 361), *range(501, 741)):
        scene.frame_set(f)
        graph = bpy.context.evaluated_depsgraph_get()
        white, points = surface(s["WhitePaper"], graph)
        blue, _ = surface(s["NightPaper"], graph)
        assert not white.overlap(blue), ("sheet collision", f)
        minimum = min(minimum, min(p.z for p in points) - .55)
        assert abs(min(p.z for p in points) - .5505) < .00001, ("base moved", f)
        for name in ("EP01.Wax.FirstStar", "EP01.Wax.Shadow"):
            obj = s[name]
            if obj.hide_render:
                continue
            mark, vertices = surface(obj, graph)
            assert vertices and not mark.overlap(blue), (name, f)
            # Measure every control point independently of the hinge transform.
            for p in obj.data.splines[0].points:
                distance = white.find_nearest(obj.matrix_world @ p.co.xyz)[3]
                maximum = max(maximum, distance)
                assert distance < .0005, ("detached", name, f, distance)
        grip = s[GRIP].matrix_world.translation
        assert white.find_nearest(grip)[3] < .0001, ("grip detached", f)
        if f <= 565 or f >= 612:
            assert abs(grip.z - .5555) < .00001, ("unexpected tilt", f)
        if 565 <= f <= 612:
            positions[f] = grip.copy()
    assert all(positions[i].z < positions[i+1].z for i in range(565, 575))
    assert all(positions[i].z > positions[i+1].z for i in range(594, 612))
    assert all((positions[i]-positions[575]).length < 1e-6 for i in range(575, 595))
    assert abs(positions[575].z - .5925) < .0001
    print(f"600 frames: min tabletop clearance {minimum*1000:.3f} mm, "
          f"max wax centre gap {maximum*1000:.3f} mm, grip {positions[575]}")


def check_tip(scene):
    root = scene.objects["Crayon"]
    for f in (361, 500):
        scene.frame_set(f)
        try:
            measure(scene)
        except ValueError:
            continue
        raise AssertionError("Accepted insert")
    scene.frame_set(254)
    for angle in (0, 92):
        root.rotation_euler.y = radians(angle)
        try:
            measure(scene)
        except ValueError:
            continue
        raise AssertionError(f"Expected rejection of angle {angle}")
    for angle in (180, 170, 160, 150):
        root.rotation_euler.y = radians(angle)
        root.location = (.089, -.186, .75)
        start = measure(scene)
        assert start.gap_mm > 4
        root.location += start.correction_world
        hit = measure(scene)
        assert abs(hit.gap_mm) < .01 and hit.miss_mm < .01, hit
        assert abs(hit.tilt_deg - (180-angle)) < .01
        if angle == 180:
            assert (root.location - Vector((.089, -.186, .7455))).length < 1e-5
        root.location.x += .01
        root.location.z -= .003
        miss = measure(scene)
        assert abs(miss.gap_mm + 3) < .01 and abs(miss.miss_mm - 10) < .01
        print(f"Test tilt {hit.tilt_deg:.1f}: gap {hit.gap_mm:.5f} mm, miss {hit.miss_mm:.5f} mm")


if __name__ == "__main__":
    check_lift(bpy.context.scene)
    check_tip(bpy.context.scene)
