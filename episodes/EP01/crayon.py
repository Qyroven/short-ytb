"""Build the silent EP01 insert. Run in Blender 4.3 from the output directory."""
import bpy as b, math, os
from math import pi, sin, cos
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=4
s.cycles.max_bounces=2
s.cycles.use_denoising=False
s.render.use_persistent_data=True
s.render.resolution_x=768
s.render.resolution_y=432
s.render.resolution_percentage=100
s.render.fps=20
s.frame_end=140
s.render.filepath='//frames/'
s.world=b.data.worlds.new('Daylight')
s.world.color=(.52,.59,.75)
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
def paint(hexcode):
    m=b.data.materials.new(hexcode)
    m.diffuse_color=tuple((i/255)**2.2 for i in bytes.fromhex(hexcode))+(1,)
    return m
white,ink,blue,teal,rose,honey,navy,wood,red,mint=[paint(c) for c in
    'fffdf3 241935 6fcffb 067091 ff8794 ffb333 16285d e2a369 f15144 45c9ac'.split()]
def finish(o,m,parent=None,bevel=0):
    o.data.materials.append(m)
    o.parent=parent
    if bevel:
        mod=o.modifiers.new('Soft edge','BEVEL')
        mod.width=bevel
        mod.segments=4
    return o
def box(pos,size,m,edge=.03):
    b.ops.mesh.primitive_cube_add(location=pos)
    o=b.context.object
    o.dimensions=size
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,m,None,edge)
def ball(pos,size,m,parent=None):
    b.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,location=pos)
    o=b.context.object
    o.scale=size
    for p in o.data.polygons:p.use_smooth=True
    return finish(o,m,parent)
def key(o,f,attr,value):
    setattr(o,attr,value)
    o.keyframe_insert(data_path=attr,frame=f)
def tube(points,m,width,owner=None):
    c=b.data.curves.new('Stroke','CURVE')
    c.dimensions='3D'
    c.bevel_depth=width
    c.bevel_resolution=3
    line=c.splines.new('POLY')
    line.points.add(len(points)-1)
    for p,v in zip(line.points,points):p.co=(*v,1)
    o=b.data.objects.new('Stroke',c)
    s.collection.objects.link(o)
    return finish(o,m,owner)
def lathe(z,r1,r2,h,m,parent=None):
    b.ops.mesh.primitive_cone_add(vertices=64,radius1=r1,radius2=r2,depth=h,location=(0,0,z))
    o=finish(b.context.object,m,parent,min(.035,h*.25))
    for p in o.data.polygons:p.use_smooth=len(p.vertices)==4
    return o
box((0,0,-.21),(34,28,.3),wood).name="InsertDesk"
sheet=box((-.45,0,-.04),(7,5,.04),white)
sheet.name="InsertWhite"
sheet.rotation_euler.z=.11
page=box((0,0,0),(6.7,4.55,.04),navy,.019)
page.name="InsertNight"
# Match the wax dot left on NightPaper before the cut (studio scale 1:10).
ball((-2.96,-1.8,.030),(.09,.09,.013),white,page).name="WaxDot"
for f,x in [(1,8),(25,8),(46,0)]:key(page,f,'location',(x,0,0))
# Keep the whole sliding lane clear. Red rests on the white sheet.
for label,x,y,z,a,m in [
    ("Red",-3.74,.8,.15,.11,red), ("Honey",-4.52,.8,.11,.11,honey),
    ("Mint",2.36,-2.63,.11,pi/2,mint), ("Blue",2.05,-3.08,.11,pi/2,blue)
]:
    o=lathe(0,.17,.17,2.45,m)
    o.name="Spare"+label
    o.location=(x,y,z)
    o.rotation_euler=(pi/2,0,a)
for label,x,y,m in [("Mint",-3,-3.2,mint),("Red",3,3.25,red),("Blue",-2.5,2.75,blue)]:
    o=box((x,y,.12),(.49,.5,.36),m,.07)
    o.name="Block"+label
    o.rotation_euler.z=x
b.ops.object.empty_add(type='PLAIN_AXES')
hero=b.context.object
hero.name='Chalk | pivot'
lathe(-.18,.39,.39,1.36,white,hero)
lathe(.74,.39,.051,.5,white,hero)
lathe(-.60,.402,.402,.50,blue,hero)
for z in [-.76,-.45]:lathe(z,.408,.408,.047,teal,hero)
eyes=[]
for sign in [-1,1]:
    x=.156*sign
    eyes.append(ball((x,-.36,.15),(.067,.042,.092),ink,hero))
    eyes.append(ball((x-.018,-.4,.18),(.019,.014,.023),white,hero))
    ball((sign*.251,-.298,.007),(.072,.032,.04),rose,hero)
mouth=tube([(x,-.394+x*x,-.103+5*x*x) for x in [i*.009 for i in range(-10,11)]],ink,.018,hero)
for f,k in [(1,-.75),(36,-.75),(49,1),(140,1)]:key(mouth,f,'scale',(1,1,k))
for eye in eyes:
    a,b1,c=eye.scale
    for f in (15,54,122):
        for j,h in [(-2,1),(0,.07),(2,1)]:key(eye,f+j,'scale',(a,b1,c*h))
def pose(f,pos,angle=0):
    key(hero,f,'location',pos)
    key(hero,f,'rotation_euler',(0,angle,0))
pose(1,(-1.3,-.25,.84))
pose(13,(-1.45,-.25,.94),-.23)
pose(24,(-1.3,-.25,.84))
pose(34,(-1.3,-.25,1.50),.22)
pose(46,(-1.4,-.25,.88))
pose(53,(-1.42,-.25,1.14),-.16)
pose(61,(-.6,.45,1.64),pi/2)
pts=[(1.42*sin(4*pi*i/5),1.45*cos(4*pi*i/5)-.18,.046) for i in range(6)]
path=tube(pts,white,.045)
path.name="WaxStar"
path.data.bevel_factor_mapping_end='SEGMENTS'
for i,(x,y,z) in enumerate(pts):
    f=69+i*8
    pose(f,(x,y,z+.99),pi)
    key(path.data,f,'bevel_factor_end',i/5)
    dot=ball((x,y,z),(.046,)*3,white)
    key(dot,f-1,'hide_render',True)
    key(dot,f,'hide_render',False)
pose(116,(1,.8,1.60),pi*1.5)
pose(124,(2.12,0,.88),2*pi)
pose(131,(2.12,0,1.39),2*pi+.17)
pose(140,(2.12,0,.88),2*pi)
for i in range(12):
    a=i*2*pi/12
    x,y=2.2*cos(a),1.9*sin(a)
    if x>1.7:continue
    for w,h in [(.14,.026),(.026,.14)]:
        o=ball((x,y,.06),(w,h,.03),honey if i%2 else white)
        f=111+i
        for j,k in [(0,.001),(5,1.35),(11,.7)]:key(o,f+j,'scale',(w*k,h*k,.03*k))
for o in [hero,path.data]:
    for curve in o.animation_data.action.fcurves:
        for point in curve.keyframe_points:
            # Level the base on landing before tilting into the next hop.
            if curve.data_path=="rotation_euler" and point.co.x in (24,46):
                point.handle_left_type=point.handle_right_type='FREE'
                point.handle_left.y=point.handle_right.y=point.co.y
            if 69<=point.co.x<109: point.interpolation='LINEAR'
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,power,size,col in [((-4,-4,7),720,5,(1,.84,.65)),((2,4,6),550,4,(.72,.87,1))]:
    b.ops.object.light_add(type='AREA',location=pos)
    light=b.context.object
    light.data.energy=power
    light.data.size=size
    light.data.color=col
    aim(light,(0,0,0))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.type='ORTHO'
for f,pos,target,width in [(1,(-1,-9,4),(-1,0,.92),5),(45,(0,-8,6),(0,0,.56),8),(69,(0,-5,10),(0,0,.53),8.7),(109,(0,-5,10),(0,0,.53),8.7),(140,(0,-8,7),(0,0,.6),7.6)]:
    key(cam,f,'location',pos)
    aim(cam,target)
    cam.keyframe_insert(data_path='rotation_euler',frame=f)
    key(cam.data,f,'ortho_scale',width)
s.frame_set(1)
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('EP01.blend'))

