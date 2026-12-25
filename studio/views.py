import bpy as b, os
s=b.context.scene
s.render.use_persistent_data=True
for cam in sorted([o for o in s.objects if o.type=='CAMERA'],key=lambda o:o.name):
    s.camera=cam
    s.render.filepath=os.path.abspath(cam.name+'.png')
    b.ops.render.render(write_still=True)
