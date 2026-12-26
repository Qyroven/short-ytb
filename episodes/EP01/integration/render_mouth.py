"""Private comparison stills on an unmodified Stage. Run in a fresh output folder."""
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mouth


def render():
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = 512, 288
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True
    scene.render.image_settings.file_format = 'PNG'
    scene.cycles.samples = 24
    scene.cycles.device = 'CPU'
    for tag, camera, shapes in (("Mia", "09_Mia", ("Rest", "Talk", "Joy")),
                                ("Leo", "10_Leo", ("Worry", "Oh", "Smile"))):
        scene.camera = scene.objects[camera]
        obj = mouth.install(scene, tag)
        for shape in shapes:
            path = Path.cwd() / f"{tag}-{shape}.png"
            if path.exists():
                raise FileExistsError(path)
            mouth.pose(obj, shape)
            scene.render.filepath = str(path)
            if bpy.ops.render.render(write_still=True) != {'FINISHED'}:
                raise RuntimeError(shape)


if __name__ == "__main__":
    render()
