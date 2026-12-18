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
    light('POINT',(-2.303,-1.604,3.485),5.7,(1,.439,.089),.065)
    light('POINT',(2.0,3.45,2.196),3.2,(1,.15,.01),.107)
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
        'tea':((1.18,.54,2.972),(1.886,1.136,2.503),48),
        'bed':((-.779,1.36,3.236),(-2.107,2.728,2.594),26),
        'rack':((.358,2.021,2.93),(.07,3.883,2.83),25),
        'stove':((1.158,2.198,2.981),(1.988,3.746,2.329),34),
        'prep':((1.877,2.261,2.825),(2.656,2.71,2.378),40),
        'under':((3.924,-4.696,1.19),(1.313,-1.167,.98),31),
        'steps':((6.477,-3.024,2.404),(4.155,-1.071,1.453),28),
        'wash':((7.643,-1.369,1.874),(6.337,.381,.898),33),
        'prow':((7.092,-5.116,1.994),(5.829,-3.409,.781),43),
        'seat':((2.506,-4.637,1.872),(2.542,-3.576,.567),31),
        'pot':((-6.03,-2.435,2.99),(-6.765,-1.634,2.53),39),
        'lock':((.765,-1.532,3.266),(.34,-.17,2.951),41),
        'jar':((1.433,-1.256,3.516),(2.397,-.451,2.496),29),
        'lily':((-3.888,-4.188,1.057),(-3.56,-3.53,.386),41),
        'eaves':((4.46,-3.85,5.425),(2.27,-1.669,4.213),48),
        'lamp':((-2.104,-2.496,3.61),(-2.313,-1.621,3.57),33),
        'palm':((-4.21,3.157,3.596),(-6.86,3.339,2.991),25),
        'shutter':((5.23,-.56,3.23),(3.1,1.386,3.262),40),
        'post':((-1.94,-3.515,3.127),(-.949,-1.627,2.979),39),
        'lo':((7.535,-.829,1.286),(6.782,-.073,.896),44),
       'home':((12.2,-23.52,11.83),(0,.28,2.441),43),
       'plan':((0,-.861,28.7),(0,.339,.989),37),
       'inside':((.32,.438,3.31),(.081,3.439,2.878),18),
       'boat':((6.31,-8.235,3.995),(3.673,-3.334,.771),27),
       'pier':((10.313,-5.173,3.209),(3.903,-.368,1.544),28),
       'bridge':((-9.22,-5.343,4.319),(-3.573,-.279,2.376),28),
       'hammock':((.055,-1.198,3.245),(-2.007,-.877,2.61),23),
       'net':((3.349,-4.038,2.969),(2.224,-1.34,2.91),36)
    }
    for name in (list(views)[:20] if os.getenv('VIEWS')=='detail' else os.getenv('VIEWS','home').split(',')):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi']:
            bpy.data.objects[key].hide_render=name=='plan'
        for obj in sc.objects:
            if obj.name.startswith('Cua_'):
                obj.rotation_mode='XYZ';obj.rotation_euler.z=obj['hinge']*(0 if name in ('door','lock') else 1.525)
        latch=bpy.data.objects['Then_truot']
        latch.location.x=H-(0 if name in ('door','lock') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

