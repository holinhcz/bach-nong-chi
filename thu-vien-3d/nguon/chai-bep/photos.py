def render_views():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = int(os.getenv('SPP', '6'))
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 5
    sc.render.resolution_x = 1450
    sc.render.resolution_y = 948
    sc.render.resolution_percentage = int(os.getenv('SCALE', '72'))
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.world = bpy.data.worlds.new('Day')
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = (0.914, 0.882, 0.825, 1)
    bg.inputs[1].default_value = 0.865

    def light(typ, loc, power, tint, size, target=(0, 0, 0)):
        bpy.ops.object.light_add(type=typ, location=loc)
        ob = bpy.context.object
        ob.rotation_euler = (V(target) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
        ob.data.energy = power
        ob.data.color = tint
        if typ == 'SUN':
            ob.data.angle = size
        elif typ == 'AREA':
            ob.data.size = size
        else:
            ob.data.shadow_soft_size = size
    light('SUN', (5, -5, 7), 3.94, (1, 0.922, 0.796), 0.102)
    light('AREA', (0, -5.1, 3.3), 525, (1, 0.921, 0.876), 5)
    light('POINT', (1.949, -P, 1.87), 4.7, (1, 0.414, 0.085), 0.056)
    light('POINT', (4.023, 2.608, 0.46), 3.3, (1, 0.147, 0.014), 0.106)
    light('POINT', (0, 1.67, 2.28), 153, (1, 0.936, 0.851), 1.1)
    light('POINT', (-2.131, 2.45, 1.942), 108, (0.815, 0.891, 1), 0.76)
    light('POINT', (2.323, 2.56, 2.155), 114, (1, 0.896, 0.781), 0.735)
    path = [(-50, -0.004), (9, -0.004)] + [(9 + 7 * sin(i * pi / 24), 6.996 - 7 * cos(i * pi / 24)) for i in range(1, 13)] + [(16, 45)]
    sweep = bpy.data.meshes.new('Backdrop')
    sweep.from_pydata([(x, y, z) for y, z in path for x in (-85, 85)], [], [(i, i + 1, i + 3, i + 2) for i in range(0, 2 * (len(path) - 1), 2)])
    for f in sweep.polygons:
        f.use_smooth = True
    backdrop = bpy.data.objects.new('Backdrop', sweep)
    bpy.context.collection.objects.link(backdrop)
    floor = bpy.data.materials.new('Studio')
    floor.diffuse_color = (0.58, 0.538, 0.449, 1)
    backdrop.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    sc.camera = cam
    light('POINT', (4.49, 1.49, 1.746), 153, (1, 0.871, 0.718), 0.78)
    views = {'home': ((7.38, -16.25, 5.81), (0.89, 1.08, 2.03), 40), 'front': ((0, -14, 2.45), (0, 0, 2.45), 37), 'plan': ((1, -1.39, 16.9), (1, 1.175, 0.69), 37), 'inside': ((E, 0.35, 1.661), (0, 3.84, 1.28), 18), 'focus': ((3.61, 0.695, 1.615), (4.553, 2.855, 1.068), 27), 'side': ((11.93, -5.853, 3.424), (1.372, 1.2, 2.018), 33), 'bed': ((-0.565, 1.068, 1.53), (-2.25, 3.122, 1.176), 29)}
    views['lock']=((E-.32,1.34,1.52),(E-.22,-.067,1.4),44)
    for name in os.getenv('VIEWS', 'home').split(','):
        eye, target, f = views[name]
        bpy.data.objects['Mai_thao_roi'].hide_render = name == 'plan'
        for obj in sc.objects:
            if obj.name.startswith("Moc_"):
                obj.rotation_mode="XYZ"
                obj.rotation_euler=(-1.64,0,obj["yaw"])
            if obj.name.startswith('Chop_'):
                obj.rotation_euler.z = obj['angle']
            if obj.name.startswith('Cua_'):
                obj.rotation_mode = 'XYZ'
                obj.rotation_euler.z = obj['hinge'] * (0 if name in ('door', 'lock') else pi)
        latch = bpy.data.objects['Then_truot']
        latch.location.x = H - (0 if name in ('door', 'lock') else 0.265)
        cam.location = eye
        cam.rotation_euler = (V(target) - V(eye)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = f
        sc.render.filepath = str(studio / 'stills' / (name + '.png'))
        bpy.ops.render.render(write_still=True)
