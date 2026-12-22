# This file is evaluated in house.py's scene namespace by Blender.
def export(path,parts,obstacles,plan_file):
    # Samples of short and long rays capture creases as well as shade under the canopy.
    verts=[];tris=[]
    for key,obj in obstacles.items():
        if key.startswith(('Cua_','Chop_','Khoen_','Moc_','DeMoc_')) or key=='Then_truot':continue
        for m,(points,tri,ns,cs,uv) in obj.items():
            off=len(verts)
            tris.extend((a+off,b+off,c+off) for a,b,c in tri)
            if key in globals().get('linked',{}):
                verts.extend(placed_vertex(key,p) for p in points)
            else:verts.extend(points)
    placements=globals().get('foot_instances',{})
    master=next(iter(placements),None)
    if master in obstacles:
        for name,anchor in list(placements.items())[1:]:
            delta=anchor-anchors[master]
            for points,tri,*_ in obstacles[master].values():
                off=len(verts)
                tris.extend((a+off,b+off,c+off) for a,b,c in tri)
                verts.extend(p+delta for p in points)
    print(len(verts),'vertices',len(tris),'triangles',flush=True)
    tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
    samples=int(os.getenv('AO','20'))
    kernel=[]
    for i in range(samples):
        az=2.399963*(i+.4)
        r=sqrt((i+.5)/samples)
        kernel.append((r*cos(az),r*sin(az),sqrt(1-r*r)))
    @lru_cache(None)
    def ao(x,y,z,nx,ny,nz,local=None):
        if not samples:return .78
        p=V((x,y,z));a,b,n=basis((nx,ny,nz));p+=n*.006
        if n.length<.9:return .65
        amount=0
        for dx,dy,dz in kernel:
            d=a*dx+b*dy+n*dz
            hit=(local if local is not None else tree).ray_cast(p,d,3.44)[3]
            if hit is not None:amount+=.47*max(0,1-hit*.26)+.49*exp(-hit*4.55)
        return max(.115,(1-.965*amount/samples)**1.82)
    g={'asset':{'version':'2.0','generator':'Nong Bach Chi | Hien tre 6','copyright':'CC0 textures from Poly Haven. See sources.txt.'},'scenes':[{'nodes':[0]}],'scene':0,'nodes':[{'name':slug,'children':[]}],'meshes':[],'accessors':[],'bufferViews':[],'images':[],'textures':[],'materials':[]}
    buf=bytearray()
    def blob(by):
        i=len(g['bufferViews'])
        g['bufferViews'].append({'buffer':0,'byteLength':len(by),'byteOffset':len(buf)})
        buf.extend(by);buf.extend(b'\0'*(-len(buf)%4))
        return i
    # Pigment layout and physical thread/pore scale are independent.
    relief_uv={'khan':(6,6),'cloth':(4,4),'celadon':(5,1),'su':(5,2)} if 'Ban_tra' in parts else {}
    @lru_cache(None)
    def material(m):
        base={'glaze':'pottery'}.get(m,m)
        metal=m in ('metal','steel','iron')
        pbr={'metallicFactor':1 if metal else 0,'roughnessFactor':{'glass':.115,'wood':.69,'palm':.72}.get(m,.873)}
        spec={'name':m,'doubleSided':True,'pbrMetallicRoughness':pbr}
        if m=='muslin':
            spec['alphaMode']='BLEND'
            pbr.update(roughnessFactor=.88,baseColorFactor=[1,.985,.958,.94])
        if m=='flame':spec['emissiveFactor']=[1,.61,.109]
        if m=='chimney':
            spec['alphaMode']='BLEND'
            pbr.update(roughnessFactor=.14,baseColorFactor=[1,1,1,.21])
        if m=='ember':spec['emissiveFactor']=[.51,.046,.004]
        if m in mapped:
            for suffix in ('','-n','-r'):
                ext='.png' if m in ('muslin','terracotta') else '.jpg'
                key=base
                if 'culm' in mats:
                    key={'wood':'timber','daub':'lime','earth':'soil'}.get(base,base)
                    if base=='earth' and 'Nen_dap' in parts:key='packed'
                    if suffix and base=='straw':key='reed'
                if m=='split' and suffix and 'bay_windows' in globals():
                    key='bay-split'
                    ext='.png'
                p=studio/'tex'/(key+suffix+ext)
                if 'Ban_tra' in parts or ('Phen_tam' in parts and m in ('khan','clay','glaze')):
                    close=p.with_name('close-'+p.name)
                    if close.is_file():p=close
                if not p.is_file():
                    if not suffix:raise FileNotFoundError(p)
                    continue
                ident=len(g['textures'])
                g['images'].append({'name':m+suffix,'bufferView':blob(p.read_bytes()),
                    'mimeType':'image/png' if ext=='.png' else 'image/jpeg'})
                g['textures'].append({'source':ident})
                if suffix=='-n':spec['normalTexture']={'index':ident,'scale':{'wood':.7,'daub':.74,'earth':.8,'culm':.68}.get(m,.88) if 'culm' in mats else .88}
                elif suffix=='-r':
                    pbr['metallicRoughnessTexture']={'index':ident}
                    pbr['roughnessFactor']=1
                else:pbr['baseColorTexture']={'index':ident}
        if 'Ban_tra' in parts:
            # Tune the physical response only on the furnishings pass.
            # Preserve high-frequency variations in the existing PBR maps.
            if m in ('metal','steel','iron'):
                pbr['metallicFactor']={'metal':.79,'steel':.94,'iron':.81}[m]
            if m=='iron':pbr['roughnessFactor']=.83
            if m=='glass':pbr['roughnessFactor']=.092
            if m in ('celadon','su','cloth','wood','weave','leaf','petal','clay'):
                tint={'celadon':[.88,.90,.84],'su':[.89,.91,.87],
                      'cloth':[.93,.88,.78],'wood':[.89,.81,.71],
                      'weave':[.91,.83,.68],'leaf':[.91,1,.82],
                      'petal':[1,.98,.9],'clay':[.84,.78,.73]}[m]
                pbr['baseColorFactor']=tint+[1]
            if 'normalTexture' in spec:
                if m in relief_uv:spec['normalTexture']['texCoord']=1
                spec['normalTexture']['scale']={
                    'su':.53,'celadon':.63,'glaze':.54,'wood':.61,'steel':.68,
                    'metal':.56,'skin':.56,'fruit':.51,'petal':.44,'leaf':.65,
                    'cloth':.78,'khan':.82,'iron':.91,'leather':.68,
                    'clay':.97,'rattan':.93,'cut':.73,'coir':.8}.get(m,.88)
            if 'roughnessFactor' in pbr:
                pbr['roughnessFactor']*={'timber':.9,'wood':.89,'rings':.94,
                    'metal':.96,'steel':.88,'leather':.91,'clay':.95,
                    'leaf':.95,'coir':.96,'glaze':.94}.get(m,1)
        g['materials'].append(spec)
        return len(g['materials'])-1
    def attr(data,ty='VEC3',code=5126,position=False):
        data=np.asarray(data,dtype={5126:'<f',5121:'u1',5123:'<u2',5125:'<u4'}[code])
        assert np.all(np.isfinite(data))
        spec={'bufferView':blob(data.tobytes()),'componentType':code,'count':len(data),'type':ty}
        if code==5121:spec['normalized']=True
        if position:spec.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        g['accessors'].append(spec);return len(g['accessors'])-1
    def axis(p):return (p[0],p[2],-p[1])
    refs=globals().get('linked',{})
    prototypes=set(refs.values())
    mesh_index={}
    for key,obj in parts.items():
        node={'name':key,'mesh':len(g['meshes']),'translation':axis(anchors[key])}
        if key.startswith('Cua_'):node['extras']={'hinge':1 if key.endswith('phai') else -1,'travel':pi}
        if key.startswith('Chop_'):
            node['extras']=shutters[key]
        if key in globals().get('catch_yaw',{}):
            yaw=catch_yaw[key]
            node['rotation']=[0,sin(yaw/2),0,cos(yaw/2)]
            node['extras']={'windowIndex':int(key.split('_')[1]),'yaw':yaw}
        g['nodes'][0]['children'].append(len(g['nodes']));g['nodes'].append(node)
        if key in globals().get('batches',{}):
            node['extras']={'batch':batches[key]}
        if key in refs:
            if key in linked_scales:
                sx,sy,sz=linked_scales[key]
                node['scale']=[sx,sz,sy]
            node['mesh']=mesh_index[refs[key]]
            continue
        mesh_index[key]=node['mesh']
        if key==master:
            for name,anchor in list(placements.items())[1:]:
                g['nodes'][0]['children'].append(len(g['nodes']))
                g['nodes'].append(dict(node,name=name,translation=axis(anchor)))
        mesh={'name':key,'primitives':[]};g['meshes'].append(mesh)
        # Preserve a local-only occlusion pass for surfaces that can be viewed empty.
        local=None
        # A shutter moves through 180 degrees. Wall shadows baked while closed
        # must never darken its exposed back, even in a small shell-only export.
        shutter=key.startswith('Chop_')
        if shutter or (len(parts)>24 and key not in (
                'Nen_dap','Vach_dat_va_khung','Mai_thao_roi','Cua_trai','Cua_phai','Then_truot','Bui_mon_va_co')):
            v=[];t=[]
            for pts,faces,*_ in obj.values():
                start=len(v)
                t.extend((a+start,b+start,c+start) for a,b,c in faces)
                v.extend(pts)
            local=BVHTree.FromPolygons(v,t,all_triangles=True)
        for m,(points,tri,ns,cs,uv) in obj.items():
            bounce=(.84 if key=='Am_tra' and m in ('celadon','glaze') else
                    .7 if key in ('Chau_phai','Chau_trai') and m in ('leaf','petal','plain') else .48 if key in ('Gio_ca','Choi','Non_la') else .68 if m=='khan' else .23 if key in ('Noi_dat','Lo_1','Lo_2','Chao','Ro_tre','Thung_bi') else 0)
            colors=[];isolated=[]
            for p,n,col in zip(points,ns,cs):
                sample=tuple(round(float(v),3) for v in (*p,*n))
                if not shutter:f=bounce+(1-bounce)*ao(*sample)
                # Keep the reflected floor light on the table frame in the combined scene.
                if key in ('Ban_tra','Ghe_trong','Ghe_ngoai','Ke_bep') and m=='wood':
                    f=.37+.63*f
                if local is not None:
                    factor=bounce+(1-bounce)*ao(*sample,local)
                    isolated.append([max(1,min(255,round(factor*v*255))) for v in col]+[255])
                # Hinged leaves move away from the wall. Use only their own
                # occlusion and one exposure on every side of the house.
                if local is not None and (key==master or key in prototypes):f=factor
                if shutter:f=.68*factor
                colors.append([max(1,min(255,round(f*v*255))) for v in col]+[255])
            attrs={'POSITION':attr([axis(p-anchors[key]) for p in points],position=True),
                'NORMAL':attr([axis(n if n.length>.9 else Z) for n in ns]),'COLOR_0':attr(colors,'VEC4',5121)}
            if isolated:attrs['_SOLO']=attr(isolated,'VEC4',5121)
            if m in mapped:attrs['TEXCOORD_0']=attr([(x,1-y) for x,y in uv],'VEC2')
            if m in relief_uv:
                a,b=relief_uv[m]
                attrs['TEXCOORD_1']=attr([(u*a,(1-v)*b) for u,v in uv],'VEC2')
            prim={'material':material(m),'attributes':attrs,'indices':attr(np.asarray(tri).ravel(),'SCALAR',5123 if len(points)<65535 else 5125)}
            mesh['primitives'].append(prim)
        print(key,ao.cache_info(),flush=True)
    g['buffers']=[{'byteLength':len(buf)}]
    meta=json.dumps(g,separators=(',',':')).encode('utf8');meta+=b' '*(-len(meta)%4)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(meta)+len(buf)+28,len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    plan={'structureBlocks':boundary,'half':H,'door':E,'w':W,'d':D,'porch':P,'center':[0,1.05,2.003],'blocks':[[round(float(x),4) for x in b]for b in (bounds[:boundary] if plan_file=='shell-plan.json' else bounds)]}
    plan['openingRanges']=[opening_spans['entry']]+[opening_spans[aperture(w[0])] for w in windows]
    (studio/plan_file).write_text(json.dumps(plan,separators=(',',':')))
    print(path,path.stat().st_size,flush=True)
def load_house():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system='METRIC'
    furnishings=props_path
    if os.getenv('BUILD')=='0' and props_path.with_suffix('.gltf').exists():
        furnishings=props_path.with_suffix('.gltf')
    for path in ([shell_path] if shell else [shell_path,furnishings]):
        bpy.ops.import_scene.gltf(filepath=str(path),merge_vertices=True,import_pack_images=True)
    for name,obj in bpy.data.objects.items():
        if name.startswith('Khoen_'):
            matrix=obj.matrix_world.copy()
            obj.parent=bpy.data.objects[name.replace('Khoen_','Chop_')]
            obj.matrix_world=matrix
        if name.startswith('Chop_'):
            obj.rotation_mode='XYZ'
        if name=='Then_truot':
            hinge=bpy.data.objects['Cua_trai']
            matrix=obj.matrix_world.copy()
            obj.parent=hinge
            obj.matrix_world=matrix
    bpy.ops.object.select_all(action='DESELECT')
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.shading.color_type='TEXTURE'
            sp.region_3d.view_location=(0,1.0,2.05);sp.region_3d.view_distance=12
            sp.region_3d.view_rotation=V((-.49,1,-.31)).to_track_quat('-Z','Y')
    if os.getenv('SAVE','1')=='1':
        bpy.ops.wm.save_as_mainfile(filepath=str(shell_path.with_suffix('.blend') if shell else out/(slug+'.blend')),compress=True)
def photo():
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
    if 'Den_dau' in bpy.data.objects:light('POINT',(2.192,-1.604,1.87),4.7,(1,.414,.085),.056)
    if 'Lo_1' in bpy.data.objects:light('POINT',(1.507,3.448,.46),3.3,(1,.147,.014),.106)
    light('POINT',(0,1.67,2.28),153,(1,.936,.851),1.1)
    light('POINT',(-2.131,2.45,1.942),108,(.815,.891,1),.76)
    light('POINT',(2.323,2.56,2.155),114,(1,.896,.781),.735)
    # Continuous sweep behind the studio floor
    path=[(-50,-.004),(9,-.004)]+[(9+7*sin(i*pi/24),6.996-7*cos(i*pi/24)) for i in range(1,13)]+[(16,45)]
    sweep=bpy.data.meshes.new('Backdrop')
    sweep.from_pydata([(x,y,z) for y,z in path for x in (-85,85)],[],[(i,i+1,i+3,i+2) for i in range(0,2*(len(path)-1),2)])
    for f in sweep.polygons:f.use_smooth=True
    backdrop=bpy.data.objects.new('Backdrop',sweep);bpy.context.collection.objects.link(backdrop)
    floor=bpy.data.materials.new('Studio');floor.diffuse_color=(.58,.538,.449,1)
    backdrop.data.materials.append(floor)
    bpy.ops.object.camera_add()
    cam=bpy.context.object;sc.camera=cam
    views={
      'flowers':((2.641,-3.072,1.26),(2.302,-1.677,.58),48),
      'pot':((1.631,.763,1.097),(1.843,1.16,.917),48),
      'behind':((-6.02,11.38,3.32),(0,2.75,2.04),32),
      'right':((9.94,5.887,2.211),(2,1.67,1.799),33),
      'left':((-9,-4.6,2.11),(-1,1.373,1.738),33),
      'out':((.164,3.014,1.618),(.491,0,1.275),18),
      'frombed':((-1.044,1.981,1.383),(2.272,2.72,1.312),20),
      'shelf':((.053,1.435,1.546),(.06,3.941,1.211),26),
      'chop':((1.764,2.127,1.142),(2.693,2.735,.734),32),
      'lantern':((1.658,-3.393,1.702),(2.2,-1.412,1.846),43),
      'home':((5.77,-12.67,4.98),(0,.916,2.037),40),
      'front':((-3.316,-12.58,3.33),(0,.955,2.045),39),
      'porch':((-3.76,-4.13,1.674),(-.828,-.467,1.427),32),
      'door':((.528,-3.762,1.564),(.45,-.12,1.39),34),
      'cook':((.15,1.147,1.829),(2.04,3.601,1.07),27),
      'bed':((.554,.826,1.685),(-1.929,2.539,1.143),26),
      'tea':((.681,2.325,1.566),(2.044,1.249,.925),36),
      'logs':((1.447,2.641,.572),(2.667,2.725,.409),41),
      'jar':((2.519,-1.604,1.868),(2.29,-.702,1.025),38),
      'lock':((E-.32,1.34,1.52),(E-.22,-.067,1.4),44),
      'main':((.34,.132,1.711),(.18,3.341,1.32),19),
      'plan':((.08,-2.13,13.8),(0,1.23,.76),34),
      'ground':((.72,-2.61,.942),(.27,-1.71,.192),31),
      'shade':((-2.18,-.942,1.534),(-1.824,0,1.432),36),
      'woodwork':((.964,-1.352,1.55),(.653,-.151,1.254),45),
      'plaster':((4.49,1.235,1.36),(3.196,.63,1.175),39),
      'roof':((4.432,-4.41,4.98),(1.788,.052,3.182),45)
    }
    for name in os.getenv('VIEWS','home').split(','):
        eye,target,f=views[name]
        bpy.data.objects['Mai_thao_roi'].hide_render=name=='plan'
        for obj in sc.objects:
            if obj.name.startswith("Moc_"):
                obj.rotation_mode="XYZ"
                obj.rotation_euler=(0 if os.getenv("SHUT")=="1" else -3.65,0,obj["yaw"])
            if obj.name.startswith('Chop_'):
                obj.rotation_euler.z=0 if os.getenv('SHUT')=='1' else obj['angle']
            if obj.name.startswith('Cua_'):
                obj.rotation_mode='XYZ';obj.rotation_euler.z=obj['hinge']*(0 if name in ('door','lock','woodwork') else pi)
        latch=bpy.data.objects['Then_truot']
        latch.location.x=.812-(0 if name in ('door','lock','woodwork') else .265)
        cam.location=eye;cam.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler();cam.data.lens=f
        sc.render.filepath=str(studio/'stills'/(name+'.png'));bpy.ops.render.render(write_still=True)

