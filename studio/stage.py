"""EP01 shared layout, Blender 4.3. Run in an empty output directory."""
import bpy as b
from math import pi,sin,cos,sqrt,radians
from mathutils import Vector
from random import Random
import os,json
R=Random(15)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=8
s.cycles.max_bounces=3
s.cycles.use_denoising=False
s.render.resolution_x=960
s.render.resolution_y=540
s.render.resolution_percentage=100
s.render.fps=20
s.frame_end=740
s.world=b.data.worlds.new('Sky')
s.world.color=(.4,.56,.83)
s.view_settings.look='AgX - Medium High Contrast'
mats={}
def mat(c):
    if c in mats:return mats[c]
    m=b.data.materials.new(c)
    m.use_nodes=True
    bs=m.node_tree.nodes['Principled BSDF']
    rgb=tuple((x/255)**2.2 for x in bytes.fromhex(c))+(1,)
    m.diffuse_color=rgb
    bs.inputs['Base Color'].default_value=rgb
    bs.inputs['Roughness'].default_value=.52
    if c in ('21132a','181320'):bs.inputs['Roughness'].default_value=.24
    mats[c]=m
    return m
P=None
def group(name,p=(0,0,0),parent=None):
    o=b.data.objects.new(name,None)
    s.collection.objects.link(o)
    o.parent=parent
    o.location=p
    o.empty_display_size=.035
    return o
parts=[]
def pivot(label,center,base):
    # Geometry is authored in the child's rest space.
    node=group(label,center,base)
    for part in parts:
        part.parent=node
        part.location-=Vector(center)
    parts.clear()
    return node
def nest(node,parent):
    node.location-=parent.location
    node.parent=parent
def obj(o,name,c):
    parts.append(o)
    o.name=name
    o.parent=P
    o.data.materials.append(mat(c))
    return o
def box(x,y,z,w,d,h,c,r=.012,name='Block'):
    b.ops.mesh.primitive_cube_add(location=(x,y,z))
    o=obj(b.context.object,name,c)
    o.dimensions=(w,d,h)
    b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if r:
        mod=o.modifiers.new('Round','BEVEL')
        mod.width=min(r,min(w,d,h)*.48)
        mod.segments=4
        mod.harden_normals=True
        o.modifiers.new('Normals','WEIGHTED_NORMAL')
    return o
def ball(x,y,z,w,d,h,c,name='Round'):
    b.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,location=(x,y,z))
    o=obj(b.context.object,name,c)
    o.scale=(w,d,h)
    for p in o.data.polygons:p.use_smooth=True
    return o
def rod(a,end,r,c,name='Rail',tip=None):
    v=Vector(end)-Vector(a)
    b.ops.mesh.primitive_cone_add(vertices=32,radius1=r,radius2=tip if tip!=None else r,depth=v.length,location=(Vector(a)+Vector(end))/2)
    o=obj(b.context.object,name,c)
    o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    for poly in o.data.polygons:poly.use_smooth=len(poly.vertices)==4
    m=o.modifiers.new('Round','BEVEL')
    m.width=min(.006,r*.25,v.length*.18)
    m.segments=3
    return o
def line(pts,r,c,name='Curve'):
    d=b.data.curves.new(name,'CURVE')
    d.dimensions='3D'
    d.bevel_depth=r
    d.bevel_resolution=3
    d.use_fill_caps=True
    k=d.splines.new('BEZIER')
    k.bezier_points.add(len(pts)-1)
    for p,v in zip(k.bezier_points,pts):
        p.co=v
        p.handle_left_type=p.handle_right_type='AUTO'
    o=b.data.objects.new(name,d)
    s.collection.objects.link(o)
    return obj(o,name,c)
iv='fff5dc'; navy='223968'; coral='f64c45'; yellow='ffb620'; aqua='31c4b1'; peach='ff9466'; blue='4892db'; wood='da915a'; birch='f4c283'; dark='291a25'; ink='21132a'
colors=[aqua,yellow,coral,blue,peach,iv]
def child(mia,x):
    global P
    tag='Mia' if mia else 'Leo'
    root=group(tag,(x,.43,0))
    root.rotation_euler.z=(-1 if not mia else 1)*.17
    P=root
    skin='ba663b' if mia else 'ffb780'
    cloth=yellow if mia else 'db2835'
    shoe='f56b36' if mia else '2851a4'
    hair='402127' if mia else '201928'
    for sign in [-1,1]:
        a=sign*.089
        parts.clear()
        side=tag+('.R' if sign<0 else '.L')
        rod((a,0,.08),(a,0,.22),.052,skin)
        ball(a,0,.214,.053,.053,.053,skin)
        shin=pivot(side+'.Knee',(a,0,.214),root)
        rod((a,0,.213),(a,0,.395),.052,skin)
        rod((a,0,.245),(a,0,.415),.087,cloth if mia else 'eab980')
        rod((a,0,.24),(a,0,.274),.091,'ffca42' if mia else 'f7ca92')
        thigh=pivot(side+'.Hip',(a,0,.364),root)
        rod((a,0,.078),(a,0,.177),.057,shoe if mia else iv)
        rod((a,0,.14),(a,0,.154),.059,shoe)
        ball(a,-.036,.071,.077,.115,.066,shoe)
        ball(a,-.036,.034,.078,.116,.036,iv)
        for j in range(2):box(a,-.109+j*.023,.111+j*.008,.075,.015,.012,iv)
        foot=pivot(side+'.Ankle',(a,0,.08),root)
        nest(foot,shin)
        nest(shin,thigh)
    ball(0,0,.48,.177,.128,.198,iv if mia else cloth)
    rod((0,0,.59),(0,0,.735),.065,skin)
    if mia:
        for z in [.512,.567,.612]:
            w=sqrt(1-((z-.48)/.198)**2)
            rod((0,0,z-.01),(0,0,z+.01),.18*w,aqua).scale.y=.73
        ball(0,0,.406,.181,.146,.133,yellow)
        box(0,-.118,.49,.212,.047,.14,yellow,.021)
        box(0,-.147,.483,.105,.014,.06,'f69e16')
        for q in [-1,1]:
            line([(q*.08,-.137,.54),(q*.105,-.08,.625),(q*.11,0,.635),(q*.1,.10,.54)],.024,yellow)
            ball(q*.08,-.155,.544,.014,.008,.014,iv)
        box(.125,-.1,.365,.09,.05,.113,peach,.02)
        line([(-.13,-.12,.425),(-.16,-.13,.36),(-.112,-.14,.365),(-.13,-.12,.425)],.009,aqua)
    else:
        ball(0,.07,.603,.2,.159,.082,cloth)
        box(0,0,.371,.322,.228,.092,cloth,.04)
        line([(.06,-.121,.58),(.026,-.133,.53),(.075,-.128,.53),(.03,-.126,.46)],.011,iv)
        line([(.117,.01,.617),(.092,-.118,.594),(0,-.147,.498),(-.124,-.124,.389),(-.13,.083,.42),(.117,.09,.6),(.117,.01,.617)],.019,navy)
        bag=box(-.128,-.116,.383,.146,.085,.117,navy,.035)
        bag.rotation_euler.y=-.28
        box(-.135,-.163,.405,.056,.017,.038,yellow)
    chest=pivot(tag+'.Torso',(0,0,.364),root)
    for q in [-1,1]:
        side=tag+('.R' if q<0 else '.L')
        shoulder=(q*.138,0,.557)
        elbow=(q*.204,-.035,.448)
        wrist=(q*.231,-.10,.374)
        top=iv if mia else cloth
        ball(*shoulder,.066,.069,.066,top)
        rod(shoulder,elbow,.066,top,tip=.057)
        if mia:
            for k in [.22,.63]:
                vec=Vector(elbow)-Vector(shoulder)
                rod(Vector(shoulder)+vec*k,Vector(shoulder)+vec*(k+.16),.067-k*.008,aqua)
        arm=pivot(side+'.Shoulder',shoulder,root)
        ball(*elbow,.056,.055,.056,skin if mia else cloth)
        rod(elbow,wrist,.049 if mia else .059,skin if mia else cloth,tip=.039 if mia else .048)
        fore=pivot(side+'.Elbow',elbow,root)
        ball(*wrist,.041,.041,.042,skin)
        ball(q*.236,-.115,.343,.046,.039,.057,skin)
        ball(q*.201,-.14,.353,.018,.022,.028,skin)
        for j in range(4):ball(q*(.208+j*.018),-.122,.313+abs(j-1)*.005,.013,.021,.027,skin)
        hand=pivot(side+'.Wrist',wrist,root)
        nest(hand,fore)
        nest(fore,arm)
        nest(arm,chest)
    P=group(tag+'.Head',(0,-.025,.85),root)
    head=P
    nest(head,chest)
    if mia:
        ball(0,.026,.06,.262,.231,.265,hair)
        for q in [-1,1]:
            cx,cz=q*.226,.222+q*.067
            ball(cx,.083,cz,.156,.151,.156,hair)
            for i in range(56):
                a=i*2.4
                h=1-2*(i+.5)/56
                w=sqrt(1-h*h)
                radius=R.uniform(.043,.065)
                ball(cx+.121*w*cos(a),.083+.121*w*sin(a),cz+.12*h,radius,radius,radius,R.choice([hair,'492628','512923']))
            for i in range(6):
                a=i*pi/3
                ball(cx*.73+.044*cos(a),-.033,cz*.72+.045*sin(a),.024,.022,.025,yellow if q>0 else aqua)
    else:
        ball(0,.052,.023,.303,.264,.296,cloth)
        ball(0,-.032,.034,.27,.214,.257,hair)
        for q in [-1,1]:
            rod((q*.129,.021,.237),(q*.162,.018,.363),.075,cloth,tip=.018)
            ball(q*.162,.018,.363,.018,.018,.018,cloth)
        line([(.283*sin(i*pi/18),-.102,.022+.267*cos(i*pi/18)) for i in range(-18,19)],.027,'f2393d')
    ball(0,-.071,-.013,.248,.20,.227,skin,'Face')
    for q in [-1,1]:
        ball(q*.235,-.065,-.044,.043,.036,.048,skin)
        ball(q*.249,-.097,-.044,.018,.007,.025,'dd7955')
    if mia:
        for q in [-1,1]:
            line([(q*.024,-.185,.185),(q*.132,-.178,.147),(q*.21,-.12,.087),(q*.217,-.145,.041),(q*.192,-.164,.064)],.014,hair)
        line([(-.082,-.17,.19),(.008,-.217,.145),(.027,-.232,.115),(.004,-.237,.112),(.01,-.235,.135)],.011,hair)
    else:
        for j in range(-5,6):
            xx=.035*j
            bang=ball(xx,-.186+xx*xx*2.4,.148,.047,.042,.081+cos(j)*.008,hair)
            bang.rotation_euler.x=-.46
    for q in [-1,1]:
        prefix=tag+('.R' if q<0 else '.L')
        eye=group(prefix+'.Eye',(.095*q,-.248,-.002),head)
        P=eye
        eye.rotation_euler.z=q*.31
        ball(0,0,0,.06,.025,.067,'fff9ea')
        ball(-.007*q,-.017,-.008,.041,.017,.05,'66382b')
        ball(-.007*q,-.027,-.008,.031,.013,.04,ink,prefix+'.Pupil')
        ball(-.018,-.039,.013,.011,.005,.011,'ffffff')
        ball(.006,-.04,-.014,.004,.003,.004,'ffffff')
        line([(-.058,-.005,.009),(-.035,-.01,.054),(0,-.008,.067),(.043,-.006,.044),(.059,-.003,.009)],.004,hair)
        P=head
        lid=line([(q*.095-.046,-.263,-.004),(q*.095,-.272,-.02),(q*.095+.046,-.263,-.004)],.006,hair,prefix+'.Lid')
        lid.scale=(0,0,0)
        line([(q*.05,-.25,.081),(q*.098,-.233,.097),(q*.144,-.211,.079)],.009,hair,prefix+'.Brow')
        for j in range(3 if mia else 0):
            xx=q*(.116+j*.016)
            ball(xx,-.071-.2*sqrt(1-(xx/.248)**2-.055)+.001,-.069+.009*(j%2),.004,.005,.004,'84422e')
    ball(0,-.269,-.042,.024,.019,.016,skin)
    line([(-.054,-.247,-.092),(0,-.252,-.112),(.054,-.247,-.092)],.006,'63242e',tag+'.Smile')
    head.rotation_euler.x=.04
    P=None
    return root
mia=child(True,-.36)
leo=child(False,.36)
P=group('Room')
for i in range(19):
    box(0,(i-9)*.30,-.046,6.6,.299,.09,R.choice(['eab783','f0bf88','ebb77f']))
box(0,0,2.95,6.6,5.8,.1,iv)
box(0,2.8,1.45,6.6,.1,2.9,'ffe7ce')
box(0,-2.8,1.45,6.6,.1,2.9,'b3e4dd')
for q in [-1,1]:
    box(q*3.24,0,1.45,.1,5.6,2.9,'fcedce')
    box(q*3.17,0,.085,.06,5.55,.17,iv)
    box(0,q*2.72,.085,6.35,.06,.17,iv)
# Window, wall panels and drapes
box(-3.15,0,1.59,.1,3.22,1.85,'9ae4ff')
for j in [-1.62,-.54,.54,1.62]:box(-3.08,j,1.59,.11,.065,1.91,iv)
for j in [.65,1.6,2.53]:box(-3.08,0,j,.13,3.36,.069,iv)
for q in [-1,1]:
    for j in range(5):rod((-3.01,q*(1.43+.105*j),.43),(-3.01,q*(1.43+.105*j),2.61),.073,'76d5bd')
box(-3,0,.64,.36,3.52,.08,birch)
# Reading corner, door and blocks
box(1.98,-2.69,1.06,1.15,.13,2.12,iv)
box(1.98,-2.6,1.02,1.02,.08,2.04,'429fa4')
ball(1.6,-2.52,.86,.067,.067,.067,yellow)
box(-1.34,-2.15,.206,2,.74,.415,coral,.13)
box(-1.34,-2.45,.54,2,.27,.81,peach,.105)
for i in range(3):box(-1.95+i*.61,-2.19,.65,.45,.21,.47,colors[i],.1).rotation_euler.y=.2-i*.19
ball(-.97,-1.53,.007,1.42,.88,.014,'ffca5f')
for j in range(6):box(-.35+j%3*.195,-1.54,.116+j//3*.192,.185,.185,.192,colors[j],.018)
# Library
for x in [-2,1.98]:
    box(x,2.44,.73,1.66,.44,1.46,birch,.05)
    for j in range(3):
        z=.12+j*.441
        box(x,2.204,z+.193,1.49,.08,.391,'b9754e')
        for k in range(2):
            if (k+j)%2==0:
                box(x-.365+.73*k,2.05,z+.15,.636,.39,.29,colors[j+1],.04)
                box(x-.365+.73*k,1.852,z+.18,.175,.018,.052,iv)
            else:
                for l in range(7):
                    h=R.uniform(.227,.36)
                    xx=x-.642+k*.736+l*.093
                    box(xx,2.06,z+h/2,.086,.31,h,R.choice(colors))
                    box(xx,1.899,z+.08,.063,.012,.027,iv)
        box(x,2.21,z-.025,1.59,.76,.05,birch)
    box(x,2.23,1.455,1.72,.81,.075,birch)
    rod((x,2.29,1.49),(x,2.29,1.76),.116,iv,tip=.165)
    for j in range(7):
        leaf=ball(x+.15*cos(j),2.29+.15*sin(j),1.87,.084,.045,.206,'42b183')
        leaf.rotation_euler=(.65*-sin(j),.65*cos(j),0)
# Art display on north wall
box(0,2.65,1.55,1.94,.084,1.25,wood,.04)
box(0,2.598,1.55,1.83,.03,1.15,'fff2dc')
for i,c in enumerate([coral,peach,yellow,aqua,blue]):
    r=.51-i*.084
    line([(r*cos(j*pi/16),2.565,1.32+r*sin(j*pi/16)) for j in range(17)],.044,c)
for q in [-1,1]:
    for j in range(3):ball(.36*q+j*.101*q,2.525,1.323,.115,.048,.075 if j!=1 else .14,'cbeaff')
for i in range(13):
    x=(i-6)*.448
    z=2.395+.039*x*x
    rod((x,2.43,z-.17),(x,2.43,z),.005,colors[i%5],tip=.115)
line([(-2.9,2.43,2.72),(0,2.43,2.395),(2.9,2.43,2.72)],.008,wood)
# East wall drawing board
box(3.09,0,1.5,.12,3,1.68,wood)
box(3.013,0,1.50,.04,2.85,1.52,'275865')
for i in range(3):
    for j in range(2):
        y=(i-1)*.87
        z=1.14+j*.74
        box(2.98,y,z,.021,.63,.62,iv)
        ball(2.95,y,z+.25,.023,.024,.023,coral)
        n=3+i+j*3
        line([(2.95,y+.2*sin(k*2*pi/n),z+.2*cos(k*2*pi/n)) for k in range(n+1)],.021,colors[(i+j)%5])
# Hero tabletop
P=group('Desk')
box(0,-.28,.515,1.83,1.04,.07,birch,.033)
for q in [-1,1]:
    for k in [-1,1]:rod((q*.82,-.28+k*.416,0),(q*.77,-.28+k*.38,.48),.047,wood,tip=.061)
box(-.069,-.283,.553,.68,.456,.005,iv,.002,'WhitePaper').rotation_euler.z=.114
box(0,-.28,.559,.67,.455,.005,'16285d',.002,'NightPaper')
for q in [-1,1]:
    rod((q*.718,-.34,.55),(q*.718,-.34,.739),.068,aqua if q<0 else peach,tip=.083)
    for j in range(7):
        a=j*2*pi/7
        x=q*.718+.042*cos(a)
        y=-.34+.042*sin(a)
        h=R.uniform(.795,.901)
        rod((x,-.34+.024*sin(a),.72),(x,y,h),.015,colors[j%5])
        rod((x,y,h),(x,y,h+.045),.015,birch,tip=.002)
    for j in range(3):
        x=q*(.46+.066*j)
        rod((x,-.59,.568),(x+.06,-.42,.568),.017,colors[j+1])
P=group('Crayon',(0,-.28,.562))
rod((0,0,0),(0,0,.136),.039,iv)
rod((0,0,.136),(0,0,.184),.039,iv,tip=.005)
for h in [.012,.037]:rod((0,0,h),(0,0,h+.009),.04,aqua)
for q in [-1,1]:
    ball(q*.015,-.036,.10,.006,.005,.008,ink)
    ball(q*.022,-.032,.084,.006,.003,.003,peach)
line([(-.008,-.039,.085),(0,-.039,.081),(.008,-.039,.085)],.0018,dark)
P=None
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for i,(loc,w,size,col) in enumerate([((-2.77,-.7,2.13),215,2.4,(1,.88,.72)),((1.23,-1.52,2.22),102,2,(.79,.91,1)),((.1,1.8,2.62),132,1.65,(1,.82,.57))]):
    b.ops.object.light_add(type='AREA',location=loc)
    lamp=b.context.object
    lamp.data.energy=w
    lamp.data.color=col
    lamp.data.size=size
    aim(lamp,(0,0,.54))
views={
'01_Hero':((0,-2.14,1.08),(0,.17,.819),43),
'02_Window':((2.53,1.86,1.68),(-.91,-.15,1),23),
'03_Door':((2.70,1.25,1.62),(.21,-1.05,.95),20),
'04_Reading':((1.55,.91,1.65),(-1.04,-1.85,.74),26),
'05_Art':((-2.62,-1.27,1.69),(1.3,.35,1.06),21),
'06_Library':((-.07,-2.45,1.77),(0,1.38,1.14),21),
'07_Top':((0,-.281,2.6),(0,-.28,.55),45),
'08_Crayon':((.109,-.79,.692),(0,-.28,.65),45),
'09_Mia':((-.44,-.89,1.03),(-.36,.36,.91),28),
'10_Leo':((.42,-.86,1.01),(.36,.37,.87),30),
'11_Back':((0,1.77,.84),(0,.43,.645),17),
'12_Profile':((-2.27,.65,1.07),(-.2,.28,.665),26)}
for name,(pos,target,lens) in views.items():
    b.ops.object.camera_add(location=pos)
    o=b.context.object
    o.name=name
    o.data.lens=lens
    o.data.clip_start=.01
    aim(o,target)
s.camera=b.data.objects['01_Hero']
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Stage.blend'))
