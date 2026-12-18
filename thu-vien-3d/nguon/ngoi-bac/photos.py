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
    light('POINT',(4.19,10.58,2.084),123,(1,.829,.677),.75)
    light('POINT',(2.583,-2.214,2.255),6,(1,.439,.089),.065)
    light('AREA',(0,3.1,2.579),194,(1,.917,.8),2.1,(0,6.1,1.485))
    light('POINT',(-3.53,3.792,2.434),82,(1,.872,.748),.61)
    light('POINT',(8.974,10.663,1.306),56,(1,.912,.83),.54)
    light('POINT',(0,-3.591,2.961),213,(1,.872,.766),1.6)
    light('POINT',(6.051,10.452,1.819),87,(1,.863,.721),.94)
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
      'home':((13.2,-31.42,16.64),(.513,2.05,2.08),42),
      'front':((.18,-13.8,2.59),(0,-.44,2.371),26),
      'roof':((1.46,-5.65,5.99),(2.809,-.436,4.265),41),
      'plan':((1.1,2.558,36.8),(1.1,2.628,0),37),
      'inside':((.1,.422,2.114),(0,4.367,1.526),13),
      'altar':((.58,2.785,1.992),(0,5.938,1.566),29),
      'tea':((-2.061,1.314,1.899),(-3.498,3.22,.935),25),
      'bed':((-5.811,1.151,1.923),(-6.93,4.41,1.242),25),
      'second':((5.701,1.327,1.872),(6.987,4.416,.921),26),
      'wardrobe':((5.581,1.941,1.748),(7.699,1.273,1.261),24),
      'granary':((9.075,8.814,1.781),(9.106,11.269,.95),22),
      'daybed':((2.196,.532,1.815),(3.282,3.556,1.062),26),
      'passage':((4.424,5.154,1.835),(4.463,9.71,1.311),20),
      'rear':((9.077,6.814,2.371),(5.41,9.863,1.61),17),
      'kitchen':((4.399,8.946,1.763),(4.371,10.871,1.129),15),
      'stove':((4.674,9.494,1.496),(6.077,11.347,.747),29),
      'shelf':((3.52,9.759,1.38),(3.334,11.594,1.193),19),
      'porch':((-2.327,-5.466,1.992),(0,-.552,1.664),28),
      'jar':((4.848,-1.576,2.09),(6.105,-.795,.988),28)
    }
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in ['Mai_thao_roi','Mai_bep']:
            bpy.data.objects[key].hide_render=name=='plan'
        for obj in sc.objects:
            if obj.name.startswith('Cua_'):
                obj.rotation_mode='XYZ';obj.rotation_euler.z=obj['hinge']*(0 if name in ('door','lock','porch') else 1.525)
        latch=bpy.data.objects['Then_truot']
        latch.location.x=H-(0 if name in ('door','lock','porch') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

