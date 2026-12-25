"""Run against Movement.blend. Structural checks, not collision or acting QA."""
import bpy as b
import sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from states import POSES,CLIPS
s=b.context.scene
assert len(POSES)==37 and len(CLIPS)==7
assert [s.timeline_markers[c].frame for c in CLIPS]==[1,50,290,319,340,379,436]
for f in (1,11,21,31,41,74,89,119,137,168,180,224,295,322,354,399,474):
    s.frame_set(f)
    for tag in ('Mia','Leo'):
        root=s.objects[tag]
        assert all(math.isfinite(v) for row in root.matrix_world for v in row)
        if f<=41:assert abs(root.rotation_euler.z-(f-1)*math.pi/20)<1e-4
        for side in ('.L.','.R.'):
            eye=s.objects[tag+side+'Eye']
            lid=s.objects[tag+side+'Lid']
            assert abs(eye.scale.x+lid.scale.x-1)<1e-4
            if f in (137,168):assert lid.scale.x>.99
            if f in (1,180):assert eye.scale.x>.99
        if f==354:assert root.location.z>.13
print('Motion checks passed',s.frame_end)
