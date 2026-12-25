import bpy as b
s=b.context.scene
assert s.frame_end==740 and s.render.fps==20
assert len([o for o in s.objects if o.type=='CAMERA'])==12
for tag in ['Mia','Leo']:
    for side in ['.L.','.R.']:
        for name in 'Knee Hip Shoulder Elbow Ankle Wrist Eye Lid Pupil Brow'.split():
            assert tag+side+name in s.objects,tag+side+name
    assert s.objects[tag+'.Head'].parent==s.objects[tag+'.Torso']
print('OK',len(s.objects))
