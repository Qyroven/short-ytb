import os,sys,bpy as b
from mathutils import Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from states import POSES,CLIPS,pose,clip
s=b.context.scene
for name in ['Room','Desk','Crayon']:
    for o in [s.objects[name]]+list(s.objects[name].children_recursive):o.hide_render=True
s.world.color=(.76,.86,1)
b.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.004))
ground=b.context.object
ground.name='Preview ground'
ground.data.materials.append(b.data.materials['fff5dc'])
cam=s.camera
cam.data.type='ORTHO'
cam.data.ortho_scale=3.12
cam.location=(.85,-4,2.15)
cam.rotation_euler=(Vector((-.12,.06,.57))-cam.location).to_track_quat('-Z','Y').to_euler()
s.render.resolution_x=544
s.render.resolution_y=358
s.cycles.samples=3
s.cycles.max_bounces=1
s.render.use_persistent_data=True
for tag,x in [('Mia',-.59),('Leo',.59)]:
    for label in POSES:
        pose(tag,label,origin=(x,0,0))
    start=1
    for label in CLIPS:
        if tag=='Mia':s.timeline_markers.new(label,frame=start)
        start=clip(tag,label,start,origin=(x,0,0))+9
    for o in [s.objects[tag]]+list(s.objects[tag].children_recursive):
        if o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for k in fc.keyframe_points:
                    if k.interpolation!='CONSTANT':k.interpolation='LINEAR'
# Review timeline only, not EP01.
s.frame_end=start-9
s.frame_set(1)
print('Checked',len(POSES),'states',len(CLIPS),'clips on each character')
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Movement.blend'))
