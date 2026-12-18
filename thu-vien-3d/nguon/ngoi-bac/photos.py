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
    light('POINT',(1.83,11.38,2.084),123,(1,.829,.677),.75)
    light('POINT',(2.583,-2.214,2.255),6,(1,.439,.089),.065)
    light('AREA',(0,3.1,2.579),194,(1,.917,.8),2.1,(0,6.1,1.485))
    light('POINT',(-3.53,3.792,2.434),82,(1,.872,.748),.61)
    light('POINT',(6.614,11.463,1.306),56,(1,.912,.83),.54)
    light('POINT',(0,-3.591,2.961),213,(1,.872,.766),1.6)
    light('POINT',(3.691,11.252,1.819),87,(1,.863,.721),.94)
    light('POINT',(-7.008,11.05,2.075),88,(1,.868,.741),.57)
    light('POINT',(-4.684,11.217,2.103),99,(1,.902,.797),.54)
    light('POINT',(-3.039,9.224,2.251),107,(1,.87,.749),.67)
    light('AREA',(0,-4.48,2.813),448,(1,.921,.77),4.6,(0,0,1.23))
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
        'home':((10.42, -30.49, 14.91), (0, 2.249, 1.807), 42),
        'front':((0.2, -15.423, 2.779), (0, -0.61, 2.446), 26),
        'roof':((1.46, -5.65, 5.99), (2.809, -0.436, 4.265), 41),
        'plan':((0, 2.99, 38.5), (0, 3.04, 0), 36),
        'inside':((0.1, 0.422, 2.114), (0, 4.367, 1.526), 13),
        'altar':((0.58, 2.785, 1.992), (0, 5.938, 1.566), 29),
        'tea':((-2.061, 1.314, 1.899), (-3.498, 3.22, 0.935), 25),
        'bed':((-5.811, 1.151, 1.923), (-6.93, 4.41, 1.242), 25),
        'second':((5.701, 1.327, 1.872), (6.987, 4.416, 0.921), 26),
        'wardrobe':((5.573, 1.298, 1.532), (7.699, 1.273, 1.301), 17),
        'granary':((6.715, 9.614, 1.781), (6.746, 12.069, 0.95), 22),
        'daybed':((2.196, 0.532, 1.815), (3.282, 3.556, 1.062), 26),
        'passage':((4.424, 5.154, 1.835), (4.463, 9.71, 1.311), 20),
        'rear':((7.719, 7.569, 2.29), (2.478, 9.987, 1.58), 21),
        'kitchen':((2.039, 9.746, 1.763), (2.011, 11.671, 1.129), 15),
        'stove':((2.314, 10.294, 1.496), (3.717, 12.147, 0.747), 29),
        'shelf':((1.16, 10.559, 1.38), (0.974, 12.394, 1.193), 19),
        'porch':((-2.327, -5.466, 1.992), (0, -0.552, 1.664), 28),
        'jar':((4.848, -1.576, 2.09), (6.105, -0.795, 0.988), 28),
        'door':((0.75, -5.628, 1.96), (0, -0.093, 1.502), 39),
        'opened':((0.75, -5.628, 1.96), (0, -0.093, 1.502), 39),
        'window':((-6.369, -3.198, 2.067), (-6.74, -0.065, 1.971), 33),
        'shut':((-6.369, -3.198, 2.067), (-6.74, -0.065, 1.971), 33),
        'bath':((-4.768, 10.611, 1.818), (-4.642, 12.043, 0.823), 16),
        'wc':((-7.017, 10.539, 1.773), (-7.063, 12.011, 0.727), 17),
        'courtyard':((-1.39, 7.76, 2.093), (-4.615, 10.773, 1.501), 22),
        'wash':((-3.183, 9.227, 1.802), (-6.011, 10.387, 1.391), 20),
    }
    joints=json.loads((studio/'layout.json').read_text())['motion']
    rest={k:bpy.data.objects[k].location.copy() for k,*_ in joints}
    latch=bpy.data.objects['Then_truot']
    latched=latch.location.copy()
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi','Mai_bep','Mai_tam']:
            bpy.data.objects[key].hide_render=name=='plan'
        for key,kind,angle,parent in joints:
            enabled={'main':name not in ('door','shut','porch'),'window':name!='shut',
                     'private':name in ('plan','bath','wc','wash')}[kind]
            obj=bpy.data.objects[key]
            obj.rotation_mode='XYZ'
            obj.rotation_euler.z=angle if enabled else 0
            obj.location=rest[key]
            if parent and enabled:
                obj.location=rest[parent]+Matrix.Rotation(-angle,3,'Z')@(rest[key]-rest[parent])
        latch.location=latched-X*(0 if name in ('door','shut','porch') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

