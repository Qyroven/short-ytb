"""Independent regression check on the saved Grounded.blend, Blender 4.3."""
import bpy

scene = bpy.context.scene
floor = scene.objects["Preview ground"].matrix_world.translation.z
assert scene.frame_end == 487
for frame in (1, 62, 68, 74, 96, 131, 198, 231, 293, 321, 344, 348, 349, 354, 360, 361, 366, 487):
    scene.frame_set(frame)
    graph = bpy.context.evaluated_depsgraph_get()
    for tag in ("Mia", "Leo"):
        root = scene.objects[tag]
        for side in ("L", "R"):
            parent = root
            for joint in ("Hip", "Knee", "Ankle"):
                part = scene.objects[f"{tag}.{side}.{joint}"]
                assert part.parent == parent, (tag, side, joint)
                parent = part
        # Brute force all evaluated mesh vertices without bounding box pruning.
        heights = {}
        for child in root.children_recursive:
            if child.type == "MESH" and not child.hide_render:
                obj = child.evaluated_get(graph)
                world = obj.matrix_world
                heights[child.name] = min((world @ v.co).z for v in obj.data.vertices)
        gap = min(heights.values()) - floor
        if 349 <= frame <= 360:
            assert gap > .01, (tag, frame, gap)
            if frame == 354:
                assert abs(gap - .174) < .0001, (tag, frame, gap)
        else:
            assert abs(gap) < .0001, (tag, frame, gap)
            if frame in (1, 62, 293, 321, 344, 348, 361, 366, 487):
                shoe = min(heights[m.name] for side in ("L", "R")
                           for m in scene.objects[f"{tag}.{side}.Ankle"].children_recursive
                           if m.name in heights)
                assert abs(shoe - floor) < .0001, (tag, frame, shoe)
print("Saved contact and leg hierarchy checks passed on 18 frames per character")
