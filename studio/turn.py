"""Render eight matching full-body views per child from Stage.blend."""
import bpy as b, os
from math import pi,sin,cos
from mathutils import Vector
s=b.context.scene
s.render.use_persistent_data=True
s.render.resolution_x=480
s.render.resolution_y=640
s.world.color=(.87,.83,.77)
s.cycles.samples=6
cam=s.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=1.51
def visible(name,show):
    root=s.objects[name]
    for obj in [root]+list(root.children_recursive):obj.hide_render=not show
for name in ['Room','Desk','Crayon']:visible(name,False)
for tag in ['Mia','Leo']:
    for name in ['Mia','Leo']:visible(name,name==tag)
    root=s.objects[tag]
    root.rotation_euler.z=0
    target=root.location+Vector((0,0,.67))
    for a in range(0,360,45):
        angle=pi*a/180
        cam.location=target+Vector((3*sin(angle),-3*cos(angle),0))
        cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=os.path.abspath(f'{tag}_{a:03}.png')
        b.ops.render.render(write_still=True)
