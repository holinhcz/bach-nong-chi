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
       'home':((12.2,-23.52,11.83),(0,.28,2.441),43),
       'plan':((0,-.861,28.7),(0,.339,.989),37),
       'inside':((.32,.438,3.31),(.081,3.439,2.878),18),
       'boat':((6.31,-8.235,3.995),(3.673,-3.334,.771),27),
       'pier':((10.313,-5.173,3.209),(3.903,-.368,1.544),28),
       'bridge':((-9.22,-5.343,4.319),(-3.573,-.279,2.376),28),
       'hammock':((.055,-1.198,3.245),(-2.007,-.877,2.61),23),
       'net':((3.349,-4.038,2.969),(2.224,-1.34,2.91),36)
    }
    for name in os.getenv('VIEWS','home').split(','):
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

