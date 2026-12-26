"""Blender CPU test on the original EP01 Stage. Never save the input scene."""
import json
from pathlib import Path
import sys
from time import perf_counter

import bpy


def main(folder):
    scene = bpy.context.scene
    views = ("01_Hero", "08_Crayon", "09_Mia", "10_Leo")
    if scene.timeline_markers or any(name not in scene.objects for name in views):
        raise ValueError("Expected an uncut Stage with all four reference cameras")
    folder.mkdir(parents=True, exist_ok=False)
    scene.frame_set(1)
    render = scene.render
    render.engine = "CYCLES"
    render.resolution_x, render.resolution_y = 320, 180
    render.resolution_percentage = 100
    render.image_settings.file_format = "PNG"
    render.image_settings.color_mode = "RGB"
    render.image_settings.color_depth = "8"
    render.use_persistent_data = True
    cycles = scene.cycles
    cycles.device = "CPU"
    cycles.use_adaptive_sampling = False
    cycles.use_denoising = False
    cycles.use_animated_seed = False
    rows = []
    for view in views:
        scene.camera = scene.objects[view]
        for n, seed in [(1, 7), (4, 7), (8, 7), (4, 19), (64, 101)]:
            cycles.samples = n
            cycles.seed = seed
            render.filepath = str(folder / f"{view}-{n}-{seed}.png")
            start = perf_counter()
            if bpy.ops.render.render(write_still=True) != {"FINISHED"}:
                raise RuntimeError(render.filepath)
            rows.append([view, n, seed, round(perf_counter() - start, 4)])
    with (folder / "samples.json").open("x") as f:
        json.dump(dict(blender=bpy.app.version_string, timings=rows), f, indent=2)


if __name__ == "__main__":
    main(Path(sys.argv[sys.argv.index("--") + 1]).resolve())
