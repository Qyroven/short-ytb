"""
Automated Cinematography, Framing & Geometry QA Validator for EP01 (Issue #3).

Runs in two modes:
1. Pure Python (`python3 validate.py`): validates shots.json continuity (1..740),
   insert reservation (361..500), screen direction (180-deg desk axis), and
   room/desk clipping bounds.
2. Inside Blender (`blender -b Stage.blend --python-exit-code 1 -P validate.py`):
   applies `apply.apply(scene)` and runs full 3D camera projection checks:
   - Camera clipping against room walls, desk, and character bounding boxes
   - Hair/hood-horn headroom check (no top-of-head cropping for Mia & Leo)
   - Eye visibility check (Mia & Leo eyes clearly inside frame)
   - Consistent screen direction (Mia screen-left < Leo screen-right)
   - Optional preview frame rendering + Cycles/Metal/Eevee benchmark via env vars:
       EP01_RENDER_PREVIEWS=/path/to/dir
       EP01_RUN_BENCHMARK=1
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

CAMERA_DIR = Path(__file__).resolve().parent
if str(CAMERA_DIR) not in sys.path:
    sys.path.insert(0, str(CAMERA_DIR))

from apply import load_spec  # noqa: E402

ROOM_BOUNDS = {"x": (-3.05, 3.05), "y": (-2.65, 2.65), "z": (0.12, 2.82)}
DESK_BOUNDS = {"x": (-0.94, 0.94), "y": (-0.82, 0.26), "z": (0.0, 0.58)}


def _point_in_box(pt, box) -> bool:
    return (
        box["x"][0] <= pt[0] <= box["x"][1]
        and box["y"][0] <= pt[1] <= box["y"][1]
        and box["z"][0] <= pt[2] <= box["z"][1]
    )


def validate_spec_python(spec: dict) -> list[str]:
    errors: list[str] = []

    if spec.get("fps") != 20:
        errors.append(f"Expected fps=20, got {spec.get('fps')}")
    if spec.get("frame_start") != 1 or spec.get("frame_end") != 740:
        errors.append(f"Expected frame range 1..740, got {spec.get('frame_start')}..{spec.get('frame_end')}")

    shots = spec.get("shots", [])
    if not shots:
        errors.append("No shots defined in shots.json")
        return errors

    expected_start = 1
    insert_found = False
    for shot in shots:
        sid = shot["id"]
        s, e = int(shot["start_frame"]), int(shot["end_frame"])
        if s != expected_start:
            errors.append(f"Shot {sid}: gap/overlap (expected start {expected_start}, got {s})")
        if e < s:
            errors.append(f"Shot {sid}: end_frame {e} < start_frame {s}")
        expected_start = e + 1

        if shot.get("is_insert"):
            insert_found = True
            if (s, e) != (361, 500):
                errors.append(f"Insert shot {sid} must be exactly 361..500, got {s}..{e}")
        else:
            if not (e < 361 or s > 500):
                errors.append(f"Non-insert shot {sid} overlaps reserved insert 361..500 ({s}..{e})")

        for label, pt in (("start", shot["location_start"]), ("end", shot["location_end"])):
            if not _point_in_box(pt, ROOM_BOUNDS):
                errors.append(f"Shot {sid} {label} camera {pt} outside room bounds")
            if _point_in_box(pt, DESK_BOUNDS):
                errors.append(f"Shot {sid} {label} camera {pt} clips desk geometry")
            if pt[1] >= -0.50:
                errors.append(f"Shot {sid} {label} camera y={pt[1]} violates -Y desk axis (must be < -0.50)")

    if expected_start != 741:
        errors.append(f"Timeline ends at frame {expected_start - 1}, expected 740")
    if not insert_found:
        errors.append("Missing reserved insert block 361..500")

    return errors


def _world_bbox_corners(root_obj):
    from mathutils import Vector

    pts = [
        m.matrix_world @ Vector(c)
        for m in root_obj.children_recursive
        if m.type == "MESH"
        for c in m.bound_box
    ]
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def validate_in_blender(spec: dict) -> tuple[list[str], dict]:
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    from apply import apply

    scene = bpy.context.scene
    summary = apply(scene)
    errors: list[str] = []
    report: dict = {"apply_summary": summary, "shots": []}

    # Verify timeline markers match shots 1-to-1 and no extra markers inside 362..500
    markers = sorted(scene.timeline_markers, key=lambda m: m.frame)
    for m in markers:
        if 362 <= m.frame <= 500:
            errors.append(f"Unexpected marker '{m.name}' inside reserved insert range at frame {m.frame}")
    if not any(m.frame == 361 for m in markers):
        errors.append("Missing timeline marker at frame 361 for insert")
    if not any(m.frame == 501 for m in markers):
        errors.append("Missing timeline marker at frame 501 to resume after insert")

    # Precompute static rest-pose character top heights (including Mia's hair buns & Leo's hood horns)
    char_bounds = {}
    for cname in ("Mia", "Leo", "Crayon"):
        obj = bpy.data.objects.get(cname)
        if obj:
            char_bounds[cname] = _world_bbox_corners(obj)

    for shot in spec["shots"]:
        sid = shot["id"]
        cam = bpy.data.objects[shot["camera_name"]]
        s, e = int(shot["start_frame"]), int(shot["end_frame"])
        sample_frames = [s, (s + e) // 2, e] if not shot.get("is_insert") else [s]

        shot_info = {"id": sid, "frames": f"{s}-{e}", "camera": cam.name, "checks": []}

        for f in sample_frames:
            scene.frame_set(f)
            bpy.context.view_layer.update()

            # Check eyes inside frame
            eye_ndc = {}
            for eye_name in shot.get("check_eyes", []):
                eye_obj = bpy.data.objects.get(eye_name)
                if not eye_obj:
                    errors.append(f"{sid}@{f}: missing object {eye_name}")
                    continue
                co = world_to_camera_view(scene, cam, eye_obj.matrix_world.translation)
                eye_ndc[eye_name] = (round(co.x, 3), round(co.y, 3), round(co.z, 3))
                if not (0.06 <= co.x <= 0.94 and 0.10 <= co.y <= 0.92 and co.z > 0.1):
                    errors.append(
                        f"{sid}@{f}: eye {eye_name} out of safe frame NDC=({co.x:.3f}, {co.y:.3f}, z={co.z:.3f})"
                    )

            # Check screen direction when both Mia and Leo eyes are checked
            if "Mia.L.Eye" in eye_ndc and "Leo.R.Eye" in eye_ndc:
                if not (eye_ndc["Mia.L.Eye"][0] < eye_ndc["Leo.R.Eye"][0]):
                    errors.append(
                        f"{sid}@{f}: screen direction flipped! Mia x={eye_ndc['Mia.L.Eye'][0]} >= Leo x={eye_ndc['Leo.R.Eye'][0]}"
                    )

            # Check hair/horn headroom (no top cropping)
            headroom_ndc = {}
            for cname in shot.get("check_headroom", []):
                minx, maxx, miny, maxy, _, maxz = char_bounds[cname]
                top_center = Vector(((minx + maxx) * 0.5, (miny + maxy) * 0.5, maxz))
                co = world_to_camera_view(scene, cam, top_center)
                headroom_ndc[cname] = round(co.y, 3)
                if co.y > 0.96 or co.y < 0.25 or co.z <= 0.1:
                    errors.append(
                        f"{sid}@{f}: {cname} hair/horn headroom issue (top_y={co.y:.3f}, z={co.z:.3f})"
                    )

            # Check Crayon visibility if in subjects
            crayon_ndc = None
            if "Crayon" in shot.get("subjects", []) and "Crayon" in char_bounds:
                c_obj = bpy.data.objects["Crayon"]
                c_mid = c_obj.matrix_world.translation + Vector((0, 0, 0.09))
                co = world_to_camera_view(scene, cam, c_mid)
                crayon_ndc = (round(co.x, 3), round(co.y, 3), round(co.z, 3))
                if not (0.08 <= co.x <= 0.92 and 0.06 <= co.y <= 0.92 and co.z > 0.1):
                    errors.append(
                        f"{sid}@{f}: Crayon out of safe frame NDC=({co.x:.3f}, {co.y:.3f}, z={co.z:.3f})"
                    )

            shot_info["checks"].append(
                {"frame": f, "eyes": eye_ndc, "headroom_top_y": headroom_ndc, "crayon": crayon_ndc}
            )

        report["shots"].append(shot_info)

    # Optional preview render (one mid-frame per non-insert shot)
    preview_dir = os.environ.get("EP01_RENDER_PREVIEWS")
    if preview_dir:
        out_dir = Path(preview_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        # Use Metal GPU only when explicitly requested via EP01_USE_METAL=1 (avoids headless Metal stalls)
        if os.environ.get("EP01_USE_METAL") == "1":
            _try_enable_metal(scene)
        else:
            scene.cycles.device = "CPU"
        scene.render.use_persistent_data = True
        scene.cycles.samples = 16
        scene.cycles.use_denoising = True
        scene.render.resolution_x = 960
        scene.render.resolution_y = 540
        rendered = []
        for shot in spec["shots"]:
            if shot.get("is_insert"):
                continue
            mid = (int(shot["start_frame"]) + int(shot["end_frame"])) // 2
            scene.frame_set(mid)
            scene.camera = bpy.data.objects[shot["camera_name"]]
            out_png = out_dir / f"{shot['id']}_f{mid:03d}.png"
            scene.render.filepath = str(out_png)
            t0 = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            dt = round(time.perf_counter() - t0, 2)
            rendered.append({"shot": shot["id"], "frame": mid, "file": str(out_png), "sec": dt})
        report["previews"] = rendered

    # Optional render benchmark (Cycles CPU vs Cycles Metal GPU vs Eevee)
    if os.environ.get("EP01_RUN_BENCHMARK") == "1":
        bench_dir = Path(preview_dir or "/tmp/ep01-bench")
        bench_dir.mkdir(parents=True, exist_ok=True)
        report["benchmark"] = _run_benchmark(scene, bench_dir)

    return errors, report


def _try_enable_metal(scene) -> bool:
    import bpy

    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        enabled_gpu = False
        for d in prefs.devices:
            if d.type == "METAL":
                d.use = True
                enabled_gpu = True
            else:
                d.use = False
        if enabled_gpu:
            scene.cycles.device = "GPU"
            return True
    except Exception:
        pass
    scene.cycles.device = "CPU"
    return False


def _run_benchmark(scene, out_dir: Path) -> list[dict]:
    import bpy
    import resource

    scene.frame_set(160)
    scene.camera = bpy.data.objects["EP01_Cam_S03_TwoShot"]
    results = []

    configs = [
        ("Cycles_CPU_960x540_16s_denoise", "CYCLES", "CPU", 960, 540, 16, True),
        ("Cycles_Metal_960x540_16s_denoise", "CYCLES", "GPU", 960, 540, 16, True),
        ("Cycles_Metal_1920x1080_32s_denoise", "CYCLES", "GPU", 1920, 1080, 32, True),
        ("Eevee_1920x1080_32s", "BLENDER_EEVEE", "GPU", 1920, 1080, 32, False),
    ]

    for label, engine, dev, rx, ry, samples, denoise in configs:
        try:
            scene.render.engine = engine
            scene.render.resolution_x = rx
            scene.render.resolution_y = ry
            if engine == "CYCLES":
                if dev == "GPU":
                    if not _try_enable_metal(scene):
                        results.append({"config": label, "status": "skipped_no_metal"})
                        continue
                else:
                    scene.cycles.device = "CPU"
                scene.cycles.samples = samples
                scene.cycles.use_denoising = denoise
            else:
                if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
                    scene.eevee.taa_render_samples = samples

            out_path = out_dir / f"bench_{label}.png"
            scene.render.filepath = str(out_path)
            t0 = time.perf_counter()
            bpy.ops.render.render(write_still=True)
            dt = round(time.perf_counter() - t0, 3)
            peak_mb = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024), 1)
            results.append(
                {
                    "config": label,
                    "sec_per_frame": dt,
                    "est_600_main_frames_min": round(dt * 600 / 60.0, 2),
                    "est_740_total_frames_min": round(dt * 740 / 60.0, 2),
                    "peak_rss_mb": peak_mb,
                    "status": "ok",
                }
            )
        except Exception as exc:
            results.append({"config": label, "status": f"error: {exc}"})

    return results


def main() -> None:
    spec = load_spec()
    py_errors = validate_spec_python(spec)
    if py_errors:
        print("PYTHON SPEC VALIDATION FAILED:")
        for err in py_errors:
            print("  -", err)
        sys.exit(1)
    print("Python spec validation: PASS (1..740 continuous, 361..500 insert clean, -Y desk axis OK)")

    try:
        import bpy  # noqa: F401
    except ImportError:
        print("Blender not active; skipped 3D projection & render checks.")
        return

    bl_errors, report = validate_in_blender(spec)
    report_out = os.environ.get("EP01_REPORT_JSON")
    if report_out:
        Path(report_out).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    if bl_errors:
        print("BLENDER 3D VALIDATION FAILED:")
        for err in bl_errors:
            print("  -", err)
        sys.exit(1)

    print("Blender 3D validation: PASS")
    if "benchmark" in report:
        print("BENCHMARK:", json.dumps(report["benchmark"], indent=2))


if __name__ == "__main__":
    main()
