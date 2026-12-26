"""
EP01 Cinematography, Camera Markers & Lighting Applier (Issue #3).

Contract:
- Safe to import: does NOT mutate the Blender scene on import.
- Exports `apply(scene)` which reads `shots.json`, creates/updates dedicated
  `EP01_Cam_*` cameras (preserving all 12 studio reference cameras), binds
  timeline markers across frames 1..740 (keeping 361..500 as a single insert
  marker `INSERT_361_500`), and animates warm art-room lighting.
- Never modifies Mia, Leo, Crayon, Desk, or Room acting/geometry transforms.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SHOTS_PATH = Path(__file__).resolve().parent / "shots.json"
MARKER_PREFIX = ("S", "INSERT_")


def load_spec(path: Path | str | None = None) -> dict[str, Any]:
    target = Path(path) if path is not None else SHOTS_PATH
    with target.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _aim_euler(location, target):
    from mathutils import Vector

    direction = Vector(target) - Vector(location)
    return direction.to_track_quat("-Z", "Y").to_euler("XYZ")


def _ensure_camera(scene, name: str):
    import bpy

    obj = bpy.data.objects.get(name)
    if obj is None:
        cam_data = bpy.data.cameras.new(name)
        obj = bpy.data.objects.new(name, cam_data)
        scene.collection.objects.link(obj)
    elif obj.name not in scene.collection.objects:
        scene.collection.objects.link(obj)
    return obj


def _set_smooth_handles(obj) -> None:
    if not obj.animation_data or not obj.animation_data.action:
        return
    action = obj.animation_data.action
    fcurves = getattr(action, "fcurves", None)
    if fcurves is None:
        # Blender 5.x layered action API fallback
        for layer in getattr(action, "layers", []):
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = "BEZIER"
                            kp.handle_left_type = "AUTO_CLAMPED"
                            kp.handle_right_type = "AUTO_CLAMPED"
        return
    for fc in fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def _clear_action(datablock) -> None:
    if getattr(datablock, "animation_data", None):
        datablock.animation_data_clear()


def _configure_camera_shot(scene, shot: dict[str, Any]):
    import bpy

    cam_name = shot["camera_name"]
    if shot.get("is_insert"):
        # Reuse existing reference camera (e.g. 08_Crayon) without modifying it.
        cam = bpy.data.objects.get(cam_name)
        if cam is None:
            cam = _ensure_camera(scene, cam_name)
            cam.location = tuple(shot["location_start"])
            cam.rotation_euler = _aim_euler(shot["location_start"], shot["target_start"])
            cam.data.lens = float(shot["lens"])
            cam.data.clip_start = 0.01
        return cam

    cam = _ensure_camera(scene, cam_name)
    _clear_action(cam)
    _clear_action(cam.data)

    cam.data.lens = float(shot["lens"])
    cam.data.clip_start = 0.01
    cam.data.clip_end = 50.0

    dof_cfg = shot.get("dof", {})
    cam.data.dof.use_dof = bool(dof_cfg.get("use_dof", False))
    if cam.data.dof.use_dof:
        cam.data.dof.focus_distance = float(dof_cfg.get("focus_distance", 1.5))
        cam.data.dof.aperture_fstop = float(dof_cfg.get("fstop", 5.6))

    f_start = int(shot["start_frame"])
    f_end = int(shot["end_frame"])
    loc_start = tuple(shot["location_start"])
    loc_end = tuple(shot["location_end"])
    rot_start = _aim_euler(loc_start, shot["target_start"])
    rot_end = _aim_euler(loc_end, shot["target_end"])

    cam.location = loc_start
    cam.rotation_euler = rot_start
    cam.keyframe_insert(data_path="location", frame=f_start)
    cam.keyframe_insert(data_path="rotation_euler", frame=f_start)

    cam.location = loc_end
    cam.rotation_euler = rot_end
    cam.keyframe_insert(data_path="location", frame=f_end)
    cam.keyframe_insert(data_path="rotation_euler", frame=f_end)

    _set_smooth_handles(cam)
    return cam


def _ensure_area_light(scene, cfg: dict[str, Any]):
    import bpy

    name = cfg["object_name"]
    obj = bpy.data.objects.get(name)
    if obj is None:
        light_data = bpy.data.lights.new(name=name, type="AREA")
        obj = bpy.data.objects.new(name=name, object_data=light_data)
        scene.collection.objects.link(obj)
    obj.location = tuple(cfg["base_location"])
    obj.rotation_euler = _aim_euler(cfg["base_location"], cfg["base_target"])
    obj.data.energy = float(cfg["base_energy"])
    obj.data.color = tuple(cfg["base_color"])
    obj.data.size = float(cfg["size"])
    return obj


def _apply_lighting(scene, spec: dict[str, Any]) -> dict[str, Any]:
    rig = spec.get("lighting_rig", {})
    lights = {}
    for role, cfg in rig.items():
        lamp = _ensure_area_light(scene, cfg)
        _clear_action(lamp.data)
        lights[role] = lamp

    role_map = {
        "key_energy": "key_window",
        "fill_energy": "fill_cool",
        "rim_energy": "rim_warm",
        "desk_energy": "desk_practical",
    }

    for cue in spec.get("lighting_cues", []):
        frame = int(cue["frame"])
        for cue_key, role in role_map.items():
            if cue_key in cue and role in lights:
                lamp = lights[role]
                lamp.data.energy = float(cue[cue_key])
                lamp.data.keyframe_insert(data_path="energy", frame=frame)
        if "desk_color" in cue and "desk_practical" in lights:
            desk_lamp = lights["desk_practical"]
            desk_lamp.data.color = tuple(cue["desk_color"])
            desk_lamp.data.keyframe_insert(data_path="color", frame=frame)

    for lamp in lights.values():
        _set_smooth_handles(lamp.data)

    return lights


def _reset_ep01_markers(scene) -> None:
    to_remove = [
        m for m in list(scene.timeline_markers)
        if m.name.startswith(MARKER_PREFIX)
    ]
    for marker in to_remove:
        scene.timeline_markers.remove(marker)


def apply(scene, spec_path: Path | str | None = None) -> dict[str, Any]:
    """
    Apply EP01 camera layout, timeline markers, and animated art-room lighting
    to `scene`. Preserves all studio reference cameras and character acting.
    """
    spec = load_spec(spec_path)

    scene.render.fps = int(spec.get("fps", 20))
    scene.frame_start = int(spec.get("frame_start", 1))
    scene.frame_end = int(spec.get("frame_end", 740))

    _reset_ep01_markers(scene)

    created_cameras: list[str] = []
    markers_summary: list[tuple[int, str, str]] = []

    for shot in spec["shots"]:
        cam = _configure_camera_shot(scene, shot)
        created_cameras.append(cam.name)
        marker = scene.timeline_markers.new(
            name=shot["id"],
            frame=int(shot["start_frame"]),
        )
        marker.camera = cam
        markers_summary.append((int(shot["start_frame"]), shot["id"], cam.name))

    if spec["shots"]:
        first_cam_name = spec["shots"][0]["camera_name"]
        import bpy

        if first_cam_name in bpy.data.objects:
            scene.camera = bpy.data.objects[first_cam_name]

    lights = _apply_lighting(scene, spec)
    scene.frame_set(scene.frame_start)

    return {
        "episode": spec["episode"],
        "frame_range": (scene.frame_start, scene.frame_end),
        "fps": scene.render.fps,
        "shots_applied": len(spec["shots"]),
        "cameras": created_cameras,
        "markers": markers_summary,
        "lights": sorted(lights.keys()),
    }


if __name__ == "__main__":
    import bpy

    result = apply(bpy.context.scene)
    print(json.dumps(result, indent=2, ensure_ascii=False))
