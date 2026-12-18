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
    light('POINT',(-5.11,2.38,2.417),102,(1,.83,.69),.6)
    light('POINT',(5.17,2.54,2.427),98,(1,.84,.65),.6)
    light('POINT',(6.193,-6.158,2.084),123,(1,.829,.677),.75)
    light('POINT',(2.169,-1.471,2.055),6,(1,.439,.089),.065)
    light('AREA',(0,1.658,2.791),194,(1,.917,.8),2.1,(0,4.1,1.405))
    light('POINT',(-2.714,2.491,2.434),82,(1,.872,.748),.61)
    light('POINT',(-5.618,-5.469,1.306),56,(1,.912,.83),.54)
    light('POINT',(0,-3.591,2.961),213,(1,.872,.766),1.6)
    light('POINT',(5.927,-6.41,1.819),87,(1,.863,.721),.94)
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
      'home':((8.6,-27.2,13.708),(0,-2.31,1.624),34),
      'gate':((-3.81,-16.31,3.726),(0,-8.978,1.81),36),
      'front':((.29,-8.355,2.025),(0,-.361,2.279),19),
      'roof':((2.199,-4.838,5.46),(3.276,-.431,4.15),41),
      'plan':((0,-2.746,30.512),(0,-2.396,1.005),36),
      'inside':((.042,.481,1.955),(0,3.756,1.46),15),
      'altar':((.634,1.223,1.99),(0,4.202,1.61),28),
      'tea':((-1.531,.573,1.687),(-2.727,2.285,.953),24),
      'bed':((-4.414,.923,1.829),(-5.239,2.864,1.17),22),
      'granary':((4.456,.897,1.822),(5.433,3.213,1.139),28),
      'daybed':((1.348,.464,1.771),(2.75,2.61,1.025),25),
      'well':((-1.475,-8.74,2.697),(-3.43,-5.62,.952),31),
      'kitchen':((3.118,-6.116,1.712),(6.676,-6.176,1.164),21),
      'stove':((5.595,-6.378,1.351),(7.251,-7.614,.621),28),
      'coop':((-3.088,-7.131,1.379),(-5.096,-7.244,1.021),23),
      'shed':((-4.08,-4.084,1.489),(-6.587,-5.053,.71),26),
      'porch':((-1.912,-4.717,1.836),(0,-.449,1.706),31),
      'jar':((3.618,-1.026,2.033),(4.916,-.727,.965),28)
    }
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi','Mai_bep','Mai_cong','Mai_kho']:
            bpy.data.objects[key].hide_render=name=='plan'
        for obj in sc.objects:
            if obj.name.startswith('Cua_'):
                obj.rotation_mode='XYZ';obj.rotation_euler.z=obj['hinge']*(0 if name in ('door','lock','porch') else 1.525)
        latch=bpy.data.objects['Then_truot']
        latch.location.x=H-(0 if name in ('door','lock','porch') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

