import os, bpy, json
from pathlib import Path
from math import sin, cos, pi
from mathutils import Vector as V, Matrix
X=V((1,0,0))
studio=Path(os.environ['STUDIO'])
(studio/'stills').mkdir(exist_ok=True)
def render_views():
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=int(os.getenv('SPP','6'))
    sc.cycles.use_denoising=False;sc.cycles.max_bounces=5
    sc.render.resolution_x=1450;sc.render.resolution_y=948;sc.render.resolution_percentage=int(os.getenv('SCALE','72'))
    sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
    sc.world=bpy.data.worlds.new('Day');sc.world.use_nodes=True
    bg=sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value=(.914,.882,.825,1);bg.inputs[1].default_value=.865
    def light(typ,loc,power,tint,size,target=(0,0,0)):
        bpy.ops.object.light_add(type=typ,location=loc)
        ob=bpy.context.object;ob.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
        ob.data.energy=power;ob.data.color=tint
        if typ=='SUN':ob.data.angle=size
        elif typ=='AREA':ob.data.size=size
        else:ob.data.shadow_soft_size=size
    light('SUN',(5,-6,8),3.86,(1,.913,.769),.14)
    light('AREA',(0,-5.1,4.4),426,(1,.921,.876),5)
    light('POINT',(0,1.67,3.75),146,(1,.936,.851),1.1)
    light('POINT',(-2.131,2.45,3.58),105,(.815,.891,1),.76)
    light('POINT',(2.323,2.56,3.624),135,(1,.896,.781),.735)
    light('POINT',(-6.46,3.1,2.417),188,(1,.83,.69),.6)
    light('POINT',(6.71,3.09,2.427),169,(1,.84,.65),.6)
    light('POINT',(5.06,10.78,2.484),123,(1,.829,.677),.75)
    light('POINT',(2.948,-2.214,2.255),6,(1,.439,.089),.065)
    light('AREA',(0,3.1,2.579),194,(1,.917,.8),2.1,(0,6.1,1.485))
    light('POINT',(-3.53,3.792,2.434),82,(1,.872,.748),.61)
    light('POINT',(.67,11.177,2.38),56,(1,.912,.83),.54)
    light('POINT',(0,-3.591,2.461),86,(1,.872,.766),1.6)
    light('POINT',(3.691,10.4,1.819),87,(1,.863,.721),.94)
    light('POINT',(-6.55,11.42,2.075),88,(1,.868,.741),.57)
    light('POINT',(-4.3,11.60,2.103),99,(1,.902,.797),.54)
    light('POINT',(-3.039,9.224,2.251),107,(1,.87,.749),.67)
    light('AREA',(0,-4.48,2.183),246,(1,.921,.77),4.6,(0,0,1.23))
    region=os.environ['HOUSE']
    royal=region=='ruong-hue'
    north=region=='ngoi-bac'
    if not north:
        for x,y in ([(-9,10),(-9,15),(9,10),(9,15),(-9,2),(9,2)]+[(x,21.84) for x in (-10.4,-6,0,6,10.4)] if royal else [(8,9),(8,14),(-8,11),(-8,14),(-7,21),(0,21),(7,21)]):
            light('POINT',(x,y,2.732),202,(1,.864,.73),.77)
    # Continuous sweep behind the studio floor
    path=[(-50,-.004),(19,-.004)]+[(19+7*sin(i*pi/24),6.996-7*cos(i*pi/24)) for i in range(1,13)]+[(26,45)]
    sweep=bpy.data.meshes.new('Backdrop')
    sweep.from_pydata([(x,y,z) for y,z in path for x in (-85,85)],[],[(i,i+1,i+3,i+2) for i in range(0,2*(len(path)-1),2)])
    for f in sweep.polygons:f.use_smooth=True
    backdrop=bpy.data.objects.new('Backdrop',sweep);bpy.context.collection.objects.link(backdrop)
    floor=bpy.data.materials.new('Studio');floor.diffuse_color=(.58,.538,.449,1)
    backdrop.data.materials.append(floor);backdrop.location.y=14
    bpy.ops.object.camera_add()
    cam=bpy.context.object;sc.camera=cam
    views={
        'home':((11.8,-29.2,11.5),(0,1.17,1.87),44),
        'front':((.01,-16.75,3.98),(0,-1.9,2.724),28),
        'plan':((0,1.59,45),(0,1.6,0),37),
        'inside':((0,.51,1.821),(0,4.72,1.645),15),
        'altar':((0,1.94,1.64),(0,5.35,1.615),25),
        'beam':((3.835,.645,1.952),(-1.4,2.71,4.37),20),
        'tea':((-1.08,1.943,1.847),(-3.499,3.087,1.0),24),
        'study':((1.998,4.032,1.97),(3.04,5.387,1.148),27),
        'porch':((.071,-5.34,1.98),(0,-.211,1.929),32),
        'hall':((4.3,6.4,1.813),(4.5,8.76,1.531),18),
        'door':((-1.54,-4.23,1.801),(-.071,-.1,1.682),38),
        'screen':((.44,-14.76,1.95),(0,-9.07,1.235),34),
        'basin':((1.373,-3.63,1.97),(0,-6.75,.814),26),
        'roof':((4.021,-4.91,6.614),(.38,2,6.237),43),
        'side':((-13.74,24.154,14.1),(0,6,1.825),37),
        'dining':((3.21,9.041,1.939),(.83,11.167,1.018),25),
        'kitchen':((4.167,9.63,2.06),(5.52,13.2,1.243),24),
        'wash':((-2.29,6.956,1.836),(-5.241,8.02,.99),23),
        'bath':((-4.274,10.731,1.85),(-4.238,12.274,.846),17),
        'wc':((-6.585,10.762,1.866),(-6.639,12.2,.64),16),
        'wing':((-5.733,1.591,1.67),(-6.69,4.25,1.088),23),
        'detail':((-1.01,-3.701,3.002),(-1.78,-1.91,3.035),44),
    }
    mid=6.72 if royal else 3.36 if north else 7.65
    views.update(plan=((0,mid,49),(0,mid+.01,0),37),
                 home=((22,-46,29),(0,5.4,1.9),43) if royal else ((10,-26,10),(0,1.8,1.72),40) if north else ((20,-43,27),(0,6,2),45))
    if not north:
        views.update(wing=((-7.48,9.67,1.9),(-9.2,12.22,1.12),20) if royal else ((6.32,8.76,1.92),(7.94,10.44,1.15),20),
                     hall=((-5.84,7.18,1.97),(-5.28,14.9,1.53),19) if royal else ((4.56,6.7,1.91),(4.23,13.5,1.46),19),
                     study=((-7.71,1.52,1.96),(-9.08,3.71,1.26),24) if royal else ((6.53,1.28,1.96),(7.92,3.71,1.26),24),
                     dining=((-2.7,20.33,1.94),(0,22,1.22),20) if royal else ((-3.02,18.98,1.98),(-.39,20.9,1.13),18),
                     kitchen=((4.31,20.53,2.09),(7.4,23.15,1.14),21) if royal else ((5.11,19.08,2.03),(8.33,22.47,1.1),20),
                     store=((-5.51,20.19,2.1),(-6.9,22.9,1.32),18) if royal else ((-7.73,19.68,2.1),(-5.5,20.93,1.18),18))
    if not north:
        r=8 if royal else 7.6
        end=18 if royal else 16.6
        x=5 if royal else 3.8
        views.update(aerial=((0,mid-2.6,51),(0,mid,1.1),37),
                     joint=((x-2,r+2.52,8.68),(x+1.1,r,3.4),33),
                     gutter=((x-1.72,end-1.36,5.45),(x+1.03,end,3.44),30),
                     court=((-1,r+.76,2.04),(0,end+.95,2),17),
                     west=((-.47,11.6,2.05),(-7.13,12.49,1.65),22),
                     wc=((-6.695,10.85,1.939),(-9.08,10.713,.896),18),
                     bath=((-6.36,13.69,1.92),(-8.94,13.831,1.02),19))
    joints=json.loads((studio/'layout.json').read_text())['motion']
    rest={k:bpy.data.objects[k].location.copy() for k,*_ in joints}
    latch=bpy.data.objects['Then_truot']
    latched=latch.location.copy()
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi']+json.loads((studio/'layout.json').read_text())['extraRoofs']:
            bpy.data.objects[key].hide_render=name=='plan'
        for key,kind,angle,parent in joints:
            enabled={'main':name not in ('door','shut','porch','leaf'),'window':name!='shut',
                     'private':name not in ('door','home')}[kind]
            obj=bpy.data.objects[key]
            obj.rotation_mode='XYZ'
            obj.rotation_euler.z=angle if enabled else 0
            obj.location=rest[key]
            if parent and enabled:
                obj.location=rest[parent]+Matrix.Rotation(-angle,3,'Z')@(rest[key]-rest[parent])
        latch.location=latched-X*(0 if name in ('door','shut','porch','leaf') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        cam.data.type='ORTHO' if name in ('aerial','plan') else 'PERSP'
        cam.data.ortho_scale=36.6 if royal else 24 if north else 34.1
        sc.render.resolution_x,sc.render.resolution_y=(1216,1580) if name in ('aerial','plan') else (1450,948)
        backdrop.hide_render=name=='side'
        sc.cycles.samples=int(os.getenv('SPP','9')) 
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)


render_views()
