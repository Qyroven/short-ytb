"""Pose and movement library for both articulated EP01 characters. Angles in degrees."""
from math import radians as rad, sin, cos, pi
import bpy as b

# torso pitch, head pitch, head tilt, body yaw, left/right upper arms (pitch,spread),
# forearm bend, hip flexion, knee bend, optional eyelid closure.
POSES={
 'idle':{}, 'listen':dict(head=8,tilt=14), 'wonder':dict(head=-18,elbow=42,spread=12),
 'look_down':dict(head=24,chest=8), 'look_left':dict(gaze=38), 'look_right':dict(gaze=-38),
 'nod':dict(head=17), 'shake':dict(gaze=-20), 'wave':dict(left=125,spread=17,elbowL=28),
 'reach':dict(arm=72,chest=12), 'point':dict(right=71,head=6),
 'hug':dict(arm=49,elbow=55,spread=14), 'cheer':dict(arm=131,spread=29,elbow=17),
 'balance':dict(spread=67), 'shy':dict(tilt=-12,head=16,elbow=51),
 'stretch':dict(arm=140,spread=24,eyes=1,head=-10),
 'step_left':dict(stride=23,swing=22), 'step_right':dict(stride=-23,swing=-22),
 'run_left':dict(stride=37,swing=33,elbow=51,chest=16,knee=27),
 'run_right':dict(stride=-37,swing=-33,elbow=51,chest=16,knee=27),
 'crouch':dict(hip=58,knee=107,chest=23,arm=42),
 'kneel':dict(hip=5,knee=100,chest=6),
 'jump':dict(arm=134,spread=20,knee=31,lift=.17),
 'land':dict(hip=36,knee=72,chest=17,arm=25),
 'sit':dict(hip=90,arm=18,elbow=29),
 'sit_rest':dict(hip=90,head=22,chest=9,elbow=25,eyes=1),
 'recline':dict(hip=65,knee=36,back=44,head=14,arm=-19),
 'lie_back':dict(back=79,spread=15),
 'lie_left':dict(back=80,roll=90,hip=18,knee=35,arm=43,elbow=39),
 'lie_right':dict(back=80,roll=-90,hip=18,knee=35,arm=43,elbow=39),
 'sleep':dict(back=80,roll=-65,hip=24,knee=50,arm=48,elbow=43,eyes=1),
 'wake':dict(back=79,roll=-42,hip=10,knee=23,arm=53,elbow=32),
 'turn_left':dict(yaw=90),'turn_back':dict(yaw=180),'turn_right':dict(yaw=270),
 'spin_end':dict(yaw=360),'blink':dict(eyes=1),
}
CLIPS={
 'turn': [(1,'idle'),(11,'turn_left'),(21,'turn_back'),(31,'turn_right'),(41,'spin_end')],
 'rest':[(1,'idle'),(13,'crouch'),(25,'sit'),(40,'sit_rest'),(55,'recline'),(70,'lie_back'),(88,'sleep'),(119,'sleep'),(131,'wake'),(143,'lie_back'),(159,'recline'),(175,'sit'),(189,'crouch'),(204,'idle'),(219,'stretch'),(232,'idle')],
 'walk_in_place':[(1,'idle'),(6,'step_left'),(11,'idle'),(16,'step_right'),(21,'idle')],
 'run_in_place':[(1,'idle'),(4,'run_left'),(7,'idle'),(10,'run_right'),(13,'idle')],
 'jump':[(1,'idle'),(9,'crouch'),(15,'jump'),(22,'land'),(31,'idle')],
 'hello':[(1,'idle'),(9,'listen'),(21,'wave'),(38,'wave'),(49,'idle')],
 'discover':[(1,'idle'),(10,'look_down'),(19,'reach'),(30,'wonder'),(39,'cheer'),(52,'idle')]
}
def put(o,prop,v,frame):
    setattr(o,prop,v)
    if frame is not None:o.keyframe_insert(data_path=prop,frame=frame)
def pose(tag,name,frame=None,origin=(0,0,0),heading=0,**changes):
    """Origin is the standing floor anchor. Lying down pivots around the pelvis."""
    opts={**POSES[name],**changes}
    def n(key,default=0):return opts.get(key,default)
    def get(key):return b.data.objects[tag+key]
    root=get('')
    def rotate(key,x=0,y=0,z=0):
        put(get(key),'rotation_euler',tuple(map(rad,(x,y,z))),frame)
    # Local character faces -Y. Spin about world Z, recline about X, roll about body Z.
    from mathutils import Euler,Vector
    back=n('back')
    yaw=heading+n('yaw')
    if back:
        mat=Euler((-rad(back),0,rad(heading))).to_matrix() @ Euler((0,0,rad(n('roll')))).to_matrix()
        rot=mat.to_euler('XYZ')
    else:rot=(0,0,rad(yaw))
    put(root,'rotation_euler',rot,frame)
    rotate('.Torso',n('chest'))
    rotate('.Head',n('head',2),n('tilt'),n('gaze'))
    for side,q in [('L',1),('R',-1)]:
        prefix='.'+side+'.'
        rotate(prefix+'Shoulder',-n('left' if q==1 else 'right',n('arm'))+q*n('swing'),-q*n('spread'))
        rotate(prefix+'Elbow',-n('elbow'+side,n('elbow')))
        rotate(prefix+'Wrist',0,0,q*n('wave'))
        hip=n('hip')+q*n('stride')
        knee=n('knee')
        rotate(prefix+'Hip',-hip)
        rotate(prefix+'Knee',knee)
        rotate(prefix+'Ankle',hip-knee if knee>60 and hip>30 else 0)
        closure=n('eyes')
        put(get(prefix+'Eye'),'scale',(1-closure,)*3,frame)
        put(get(prefix+'Lid'),'scale',(closure,)*3,frame)
    # Snap to actual mesh bounds in the posed space. Ignore control empties.
    put(root,'location',Vector(origin)+Vector((0,0,.364))-root.rotation_euler.to_matrix()@Vector((0,0,.364)),None)
    b.context.view_layer.update()
    meshes=[o for o in root.children_recursive if o.type=='MESH']
    bounds=[(min((o.matrix_world@Vector(c)).z for c in o.bound_box),o) for o in meshes]
    low=min(h for h,o in bounds)
    lowest=min((o.matrix_world@v.co).z for h,o in bounds if h<=low+.14 for v in o.data.vertices)
    loc=root.location.copy()
    loc.z+=origin[2]+n('lift')-lowest
    put(root,'location',loc,frame)
def clip(tag,name,start=1,origin=(0,0,0),heading=0):
    for f,state in CLIPS[name]:
        b.context.scene.frame_set(start+f-1)
        # Face the audience when lying on one side.
        angle=heading
        if name=='rest':
            angle+=min(1,max(0,(f-40)/48),max(0,(175-f)/44))*72
        pose(tag,state,start+f-1,origin,angle)
    if name=='turn':
        root=b.data.objects[tag]
        root.rotation_euler.z=rad(heading)
        root.keyframe_insert(data_path='rotation_euler',frame=start+41)
        for fc in root.animation_data.action.fcurves:
            if fc.data_path=='rotation_euler':
                for k in fc.keyframe_points:
                    if k.co.x==start+40:k.interpolation='CONSTANT'
    return start+CLIPS[name][-1][0]-1
