"""Pack the three thatched houses from Blender exports. See shared_props.md."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import struct

WEB = Path(__file__).resolve().parents[3]
ASSETS = WEB/'thu-vien-3d/tep'
PLANS = WEB/'nha-dat-360/mat-bang.json'
KINDS = ('hien-tre', 'chai-bep', 'ba-gian')
COMMON = 'nha-tranh-do-chung.bin'

def stem(k):
    return 'nha-dat-'+k+'-do-dac'

def read_glb(file):
    raw = file.read_bytes()
    size = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20+size]), memoryview(raw)[28+size:]

def materialize(k, dest):
    # Same concatenation as the viewer. Standalone files are build products.
    doc = json.loads((ASSETS/(stem(k)+'.gltf')).read_text())
    data = bytearray()
    for i, buf in enumerate(doc['buffers']):
        for view in doc['bufferViews']:
            if view['buffer']==i:
                view['byteOffset'] += len(data)
                view['buffer'] = 0
        data.extend((ASSETS/buf['uri']).read_bytes())
    doc['buffers'] = [{'byteLength':len(data)}]
    meta = json.dumps(doc,separators=(',',':')).encode()
    meta += b' '*(-len(meta)%4)
    (dest/(stem(k)+'.glb')).write_bytes(struct.pack('<4sIII4s',b'glTF',2,
        28+len(meta)+len(data),len(meta),b'JSON')+meta+struct.pack('<I4s',len(data),b'BIN\0')+data)

def offsets(wing):
    # Source and destination in Blender floor coordinates, in metres.
    # Preserve linked bowls, stacked settings, pot bases and tea inserts.
    moves = {}
    def move(keys,x,y,u=0,v=0):
        for key in keys.split():
            assert key not in moves
            moves[key]=(u-x,0,y-v)
    move('Ban_tra Ghe_ngoai Ghe_trong Dia_oi Chieu_tra Am_tra Khay_dong '+
         'Chen_1 Chen_2 Chen_3 Chen_4 Chen_5 Nuoc_tra_2 Nuoc_tra_3 Nuoc_tra_5',
         -1.847,1.014,*((-1.718,1.26) if wing else (0,0)))
    move('Giuong_chieu Chieu_coi Goi_trai Goi_phai Chan_vai Man_tuyn',-.991,.636)
    move('Dem_ngoi Ruong_ao',-.991,.387)
    move('Khan_treo',-1.27,0)
    move('Chan_bat Vo_1 Vo_2 Vo_3 Hu_1 Hu_2 Hu_3 Hu_4 Ro_tre Lop_1 Lop_2 Day_ot '+
         'Bat_1 Bat_2 Bat_3 Bat_4 Bat_5 Bat_1_2 Bat_1_3 Bat_2_2 Bat_3_2 Bat_3_3 Bat_3_4 Bat_4_2 Bat_5_2 Bat_5_3',
         -.149,6.75,*((1.93,-.107) if wing else (0,0)))
    move('Bep_cui Lo_1 Lo_2 Than_1 Than_2 Noi_dat Chao Gia_treo Dung_cu_1 Dung_cu_2 Dung_cu_3 Dung_cu_4 Dung_cu_5',
         .968,6.75,*((2.346,-.84) if wing else (0,0)))
    move('Ke_bep Cui_bep Thot Dao_bep Gia_vi',1.19,6.528,*((2.334,-.998) if wing else (0,0)))
    move('Choi',1.30,-.04)
    move('Den_dau Den_dau_moc',.591,-.026)
    move('Non_la',-1.221,-.026)
    move('Hanh_tim',-.279,-.026)
    move('Bap_kho',3.724,-.026)
    move('Guoc_moc',-.24,-.026)
    move('Nia_tre',0,.5)
    move('Lu_nuoc Gao_dua',.464,-.262)
    move('Chum_nho',1.082,.108)
    move('Sap_tre Thung_bi',-1.16,.186)
    move('Gio_ca',-.43,.522)
    move('Chau_phai Chau_phai_gom',-.125,.532)
    move('Chau_trai Chau_trai_gom',.004,.257)
    move('Mon_trai',-1.34,-.145,*((-.07,-.145) if wing else (0,0)))
    move('Mon_phai',1.42,-.63,*((2.57,-.63) if wing else (0,0)))
    move('Cui_ngoai',1.27,-.421,*((2.42,-.421) if wing else (0,0)))
    return moves

def pack(src, master_file=None):
    inputs = {k:read_glb(src/(stem(k)+'.glb')) for k in KINDS}
    if master_file:inputs['ba-gian']=read_glb(master_file)
    master = inputs['ba-gian'][0]
    plans = json.loads(PLANS.read_text())
    models = {o['name']:o for o in master['nodes'][1:]}
    common = bytearray()
    common_index = {}
    outputs = {}
    for k in KINDS:
        private = bytearray()
        doc = deepcopy(master)
        root = doc['nodes'][0]
        root.update(name='nha-dat-'+k,children=[])
        doc.update(nodes=[root],meshes=[],accessors=[],bufferViews=[])
        mapped = {}
        def view(source,idx,shared):
            token = (source,idx)
            if token not in mapped:
                g,b = inputs[source]
                v = g['bufferViews'][idx].copy()
                start = v['byteOffset']
                data = b[start:start+v['byteLength']]
                dst = common if shared else private
                if not shared or token not in common_index:
                    offset = len(dst)
                    dst.extend(data)
                    dst.extend(bytes(-len(dst)%4))
                    if shared:common_index[token]=offset
                v.update(buffer=0 if shared else 1,byteOffset=common_index[token] if shared else offset)
                mapped[token] = len(doc['bufferViews'])
                doc['bufferViews'].append(v)
            return mapped[token]
        for image in doc['images']:
            image['bufferView']=view('ba-gian',image['bufferView'],True)
        # A private screen may still use a mat finish absent from the new master.
        # Preserve the material table across pack/unpack, including its images.
        material = {m['name']:i for i,m in enumerate(doc['materials'])}
        for source in ('hien-tre','chai-bep'):
            original=inputs[source][0]
            for old in original['materials']:
                if old['name'] in material:continue
                extra=deepcopy(old)
                pbr=extra['pbrMetallicRoughness']
                for ref in (pbr.get('baseColorTexture'),extra.get('normalTexture'),pbr.get('metallicRoughnessTexture')):
                    if not ref:continue
                    texture=deepcopy(original['textures'][ref['index']])
                    image=deepcopy(original['images'][texture['source']])
                    image['bufferView']=view(source,image['bufferView'],True)
                    texture['source']=len(doc['images'])
                    ref['index']=len(doc['textures'])
                    doc['images'].append(image)
                    doc['textures'].append(texture)
                material[extra['name']]=len(doc['materials'])
                doc['materials'].append(extra)
        mesh_ids = {}
        def add(source,node,shared,delta=(0,0,0)):
            g,_ = inputs[source]
            item = deepcopy(node)
            item['translation']=[round(a+b,7) for a,b in zip(item['translation'],delta)]
            # Drop the vessels onto the three rounded clay seats (Y is vertical in glTF).
            if item['name'] in ('Noi_dat','Chao'):
                drop=.002272 if item['name']=='Noi_dat' else .001077
                item['translation'][1]=round(delta[1]-drop,7)
            # Ground the tilted tray on the raised courtyard or on bare earth.
            if item['name']=='Nia_tre':
                item['translation'][1]=round(delta[1]+(.2063 if k=='ba-gian' else .00169),7)
                item['translation'][2]=round(delta[2]-(.009 if k=='ba-gian' else .002),7)
            if item['name']=='Non_la' and k!='ba-gian':
                item['translation'][2]=round(delta[2]+.002,7)
            if item['name']=='Choi':
                item['translation'][1]=round(delta[1]-.0022,7)
            if item['name']=='Gao_dua':
                item['translation'][1]=round(delta[1]-.000688,7)
            if item['name']=='Den_dau_moc' and k!='ba-gian':
                # Shorter porch hanger, same attachment point on the lamp.
                scale=(2.261-2.193)/(2.284-2.193)
                item['scale']=[1,scale,1]
                item['translation'][1]=2.193*(1-scale)
            token=(source,item['mesh'])
            if token not in mesh_ids:
                mesh = deepcopy(g['meshes'][item['mesh']])
                def accessor(index):
                    a = g['accessors'][index].copy()
                    a['bufferView']=view(source,a['bufferView'],shared)
                    doc['accessors'].append(a)
                    return len(doc['accessors'])-1
                for prim in mesh['primitives']:
                    prim['material']=material[g['materials'][prim['material']]['name']]
                    prim['indices']=accessor(prim['indices'])
                    prim['attributes']={key:accessor(i) for key,i in prim['attributes'].items()}
                mesh_ids[token]=len(doc['meshes'])
                doc['meshes'].append(mesh)
            item['mesh']=mesh_ids[token]
            root['children'].append(len(doc['nodes']))
            doc['nodes'].append(item)
        moves = offsets(k=='chai-bep')
        for name,delta in moves.items():
            add('ba-gian',models[name],True,delta if k!='ba-gian' else (0,0,0))
        if k=='ba-gian':
            for name,node in models.items():
                if name not in moves:add(k,node,False)
        else:
            screen=next(o for o in inputs['hien-tre'][0]['nodes'] if o['name']=='Phen_ngan')
            add('hien-tre',screen,True)
            add(k,next(o for o in inputs[k][0]['nodes'] if o['name']=='Bui_mon_va_co'),False)
            plan=plans['nha-dat-'+k]
            related=plans['nha-dat-ba-gian']['related']
            plan['related']={n:items for n,items in related.items() if n in moves}
            for _,keys,_ in sum(plan['catalog'],[]):
                for key in list(keys):
                    for extra in plan['related'].get(key,[]):
                        if extra not in keys:keys.append(extra)
        assert len(set(o['name'] for o in doc['nodes']))==len(doc['nodes'])
        outputs[k]=doc,private
    (ASSETS/COMMON).write_bytes(common)
    for k,(doc,private) in outputs.items():
        filename=stem(k)+'.bin'
        doc['buffers']=[dict(uri=COMMON,byteLength=len(common)),dict(uri=filename,byteLength=len(private))]
        (ASSETS/filename).write_bytes(private)
        (ASSETS/(stem(k)+'.gltf')).write_text(json.dumps(doc,separators=(',',':')))
        print(k,len(doc['nodes'])-1,len(doc['meshes']),len(common),len(private))
    PLANS.write_text(json.dumps(plans,ensure_ascii=False,separators=(',',':')))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pack',type=Path,help='Directory of Blender source exports')
    parser.add_argument('--unpack',type=Path,help='Write transient GLBs for Blender and ZIPs')
    parser.add_argument('--master',type=Path,help='Rebuild all layouts from one updated three-bay furnishings GLB')
    args=parser.parse_args()
    if args.master:
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            for k in KINDS:materialize(k,Path(tmp))
            pack(Path(tmp),args.master)
    if args.pack:pack(args.pack)
    if args.unpack:
        args.unpack.mkdir(parents=True,exist_ok=True)
        for k in KINDS:materialize(k,args.unpack)
