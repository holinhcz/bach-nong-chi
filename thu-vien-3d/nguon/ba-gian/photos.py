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
    light('SUN',(5,-5,7),3.94,(1,.922,.796),.102)
    light('AREA',(0,-5.1,3.3),525,(1,.921,.876),5)
    light('POINT',(2.783 if three else 1.949,-P,1.87),4.7,(1,.414,.085),.056)
    if not three:light('POINT',(4.023,2.608,.46),3.3,(1,.147,.014),.106)
    light('POINT',(0,1.67,2.28),153,(1,.936,.851),1.1)
    light('POINT',(-2.131,2.45,1.942),108,(.815,.891,1),.76)
    light('POINT',(2.323,2.56,2.155),114,(1,.896,.781),.735)
    if three:light('POINT',(.162,3.33,2.272),87,(1,.912,.752),.8)
    if three:
        light('POINT',(1.928,9.13,2.24),207,(1,.925,.799),1.0)
        light('POINT',(.856,8.89,1.934),86,(.899,.94,1),.694)
        light('POINT',(2.95,10.45,.456),3.4,(1,.147,.014),.106)
    # Continuous sweep behind the studio floor
    light('POINT',(-3.35,9.22,2.22),130,(1,.96,.879),.84)
    path=[(-50,-.004),(19,-.004)]+[(19+7*sin(i*pi/24),6.996-7*cos(i*pi/24)) for i in range(1,13)]+[(26,45)]
    sweep=bpy.data.meshes.new('Backdrop')
    sweep.from_pydata([(x,y,z) for y,z in path for x in (-85,85)],[],[(i,i+1,i+3,i+2) for i in range(0,2*(len(path)-1),2)])
    for f in sweep.polygons:f.use_smooth=True
    backdrop=bpy.data.objects.new('Backdrop',sweep);bpy.context.collection.objects.link(backdrop)
    floor=bpy.data.materials.new('Studio');floor.diffuse_color=(.58,.538,.449,1)
    backdrop.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam=bpy.context.object;sc.camera=cam
    if not three:light('POINT',(4.49,1.49,1.746),153,(1,.871,.718),.78)
    views={
        'home':((7.38,-16.25,5.81),(0 if three else .89,1.08,2.03),40),
        'front':((-.44,-15.65,3.53),(0 if three else 1.07,.73,2.05),41),
        'plan':((0 if three else 1,-1.39,16.9),(0 if three else 1,1.175,.69),37),
        'inside':((E,.35,1.661),(0,3.84,1.28),18),
        'focus':((.783,2.361,1.74),(0,4.413,1.382),26) if three else ((3.61,.695,1.615),(4.553,2.855,1.068),27),
        'side':((11.93,-5.853,3.424),(1.372,1.2,2.018),33),
        'bed':((-1.973 if three else -.565,1.068,1.53),(-3 if three else -2.25,3.122,1.176),29)
    }
    if three:
        views.update(home=((17.92,-13.4,13.45),(.56,4.51,1.61),40),
          plan=((0,3.81,24.83),(0,4.61,.43),35),
          outside=((11.45,4.28,5.351),(3.22,8.74,1.664),36),
          passage=((2.044,3.188,1.671),(2.04,8.55,1.398),22),
          kitchen=((2.05,7.81,1.73),(2.442,10.354,1.228),21),
          hearth=((2.986,8.671,1.49),(4.177,10.53,.974),34),
          sink=((1.019,8.227,1.65),(-.526,9.43,.959),30))
    views.update(yard=((-9.7,12.9,10.8),(0,6.33,1.13),28),bath=((-3.57,7.79,1.75),(-3.12,9.65,.93),20))
    views['lock']=((E-.32,1.34,1.52),(E-.22,-.067,1.4),44)
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        for key in (['Mai_thao_roi','Mai_loi','Mai_bep','Mai_tam'] if three else ['Mai_thao_roi']):
            bpy.data.objects[key].hide_render=name=='plan'
        for obj in sc.objects:
            if obj.name.startswith("Moc_"):
                obj.rotation_mode="XYZ"
                obj.rotation_euler=(-1.64,0,obj["yaw"])
            if obj.name.startswith('Chop_'):obj.rotation_euler.z=obj['angle']
            if obj.name.startswith('Cua_'):
                obj.rotation_mode='XYZ';obj.rotation_euler.z=obj['hinge']*(0 if name in ('door','lock') else pi)
        latch=bpy.data.objects['Then_truot']
        latch.location.x=H-(0 if name in ('door','lock') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

