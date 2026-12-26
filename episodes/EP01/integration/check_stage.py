"""Blender smoke test on the base stage, without loading agent modules."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from timeline import validate

scene = bpy.context.scene
if scene.frame_start != 1 or scene.render.fps_base != 1:
    raise ValueError("Expected frame_start=1 and fps_base=1")
shots = [
    {"start": 1, "end": 360, "camera": "01_Hero"},
    {"start": 361, "end": 500, "kind": "insert"},
    {"start": 501, "end": 740, "camera": "09_Mia"},
]
cameras = {o.name for o in scene.objects if o.type == "CAMERA"}
print("Stage fixture", validate({"shots": shots, "fps": scene.render.fps,
                                  "frame_end": scene.frame_end}, [], cameras))
