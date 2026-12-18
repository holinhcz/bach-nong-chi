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
    light('POINT',(5.06,14.18,2.484),123,(1,.829,.677),.75)
    light('POINT',(2.583,-2.214,2.255),6,(1,.439,.089),.065)
    light('AREA',(0,3.1,2.579),194,(1,.917,.8),2.1,(0,6.1,1.485))
    light('POINT',(-3.53,3.792,2.434),82,(1,.872,.748),.61)
    light('POINT',(6.614,11.463,2.38),56,(1,.912,.83),.54)
    light('POINT',(0,-3.591,2.461),86,(1,.872,.766),1.6)
    light('POINT',(3.691,11.252,1.819),87,(1,.863,.721),.94)
    light('POINT',(-6.55,14.77,2.075),88,(1,.868,.741),.57)
    light('POINT',(-4.3,14.95,2.103),99,(1,.902,.797),.54)
    light('POINT',(-3.039,9.224,2.251),107,(1,.87,.749),.67)
    light('AREA',(0,-4.48,2.183),246,(1,.921,.77),4.6,(0,0,1.23))
    # Continuous sweep behind the studio floor
    path=[(-50,-.004),(19,-.004)]+[(19+7*sin(i*pi/24),6.996-7*cos(i*pi/24)) for i in range(1,13)]+[(26,45)]
    sweep=bpy.data.meshes.new('Backdrop')
    sweep.from_pydata([(x,y,z) for y,z in path for x in (-85,85)],[],[(i,i+1,i+3,i+2) for i in range(0,2*(len(path)-1),2)])
    for f in sweep.polygons:f.use_smooth=True
    backdrop=bpy.data.objects.new('Backdrop',sweep);bpy.context.collection.objects.link(backdrop)
    floor=bpy.data.materials.new('Studio');floor.diffuse_color=(.58,.538,.449,1)
    backdrop.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam=bpy.context.object;sc.camera=cam
    views={
        'inlay':((.387,3.387,1.177),(0,5.067,.998),49),
        'seasons':((.121,1.29,2.354),(0,4.77,2.635),34),
        'column':((-1.245,-3.01,.898),(-1.75,-1.91,.687),44),
        'bench':((-3.148,2.12,1.63),(-4.453,3.1,1.1),28),
        'floor':((1.345,-.812,1.97),(.712,.859,.39),38),
        'wall':((3.12,1.618,2.08),(5.25,3.546,1.847),25),
        'leaf':((.745,-1.506,1.337),(.728,-.264,1.025),44),
        'home':((11.73,-27.5,11.72),(0,2.97,2.347),48),
        'plan':((0,5.58,43),(0,5.59,0),35),
        'dining':((4.1,8.441,2.12),(5.636,11.137,1.018),23),
        'kitchen':((4.46,12.94,2.18),(5.55,16.65,1.287),22),
        'stove':((5.873,14.778,1.811),(6.575,16.23,.937),25),
        'bath':((-4.274,14.081,1.85),(-4.238,15.624,.846),17),
        'wc':((-6.585,14.112,1.866),(-6.639,15.55,.64),16),
        'court':((-1.72,7.7,3.065),(-2.02,13.904,1.151),21),
        'back':((-14,28,16),(0,8.7,1.3),37),
        'basin':((-.635,12.625,1.905),(.77,15.32,.714),26),
        'front':((-.55,-14,3.7),(0,-.3,2.627),25),
        'tea':((-1.471,1.395,1.917),(-3.499,3.087,1.0),24),
        'altar':((0,2.071,1.692),(0,5.35,1.573),25),

        'detail':((.1,-3.9,2.11),(0,-1.914,3.07),36),
        'inside':((0,.571,1.861),(0,4.61,1.44),14),
        'door':((.27,-5.77,1.981),(0,-.097,1.694),41),
        'hall':((1.914,7,1.92),(4.5,7.28,1.59),18),
    }
    joints=json.loads((studio/'layout.json').read_text())['motion']
    rest={k:bpy.data.objects[k].location.copy() for k,*_ in joints}
    latch=bpy.data.objects['Then_truot']
    latched=latch.location.copy()
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi','Mai_bep','Mai_tam','Mai_loi']:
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
        cam.data.type='ORTHO' if name=='plan' else 'PERSP'
        cam.data.ortho_scale=25.81
        sc.render.resolution_x,sc.render.resolution_y=(1216,1580) if name=='plan' else (1450,948)
        backdrop.hide_render=name=='back'
        sc.cycles.samples=int(os.getenv('SPP','9')) 
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)


render_views()
