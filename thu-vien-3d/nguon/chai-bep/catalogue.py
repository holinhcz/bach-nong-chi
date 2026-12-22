"""Extract catalogue GLBs from the two scene layers without rebuilding the house."""
import json,struct,csv,io,re,unicodedata,os
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from copy import deepcopy
import numpy as np
root=Path(__file__).resolve().parent
web=root.parents[2]
studio=Path(os.environ['STUDIO'])
catalog=json.loads((web/'nha-dat-360/mat-bang.json').read_text())['nha-dat-chai-bep']['catalog']
from runpy import run_path
shared=run_path(str(root.parent/'hien-tre/shared_props.py'))
shared['materialize']('chai-bep',studio)
layers={}
for path in [web/'nha-dat-360/nha-dat-chai-bep-chi-nha.glb',studio/'nha-dat-chai-bep-do-dac.glb']:
    raw=path.read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    for node in doc['nodes'][1:]:
        layers[node['name']]=(node,doc,memoryview(raw)[28+length:])

def extract(keys):
    keys=keys+[part+key[4:] for key in keys if key.startswith("Chop_") for part in ("Moc","Khoen","DeMoc") if part+key[4:] not in keys]
    g={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':list(range(len(keys)))}]}
    data=bytearray()
    seen={}
    lo=[];hi=[]
    def copy_ref(table,i):
        key=table,i
        if key in seen:return seen[key]
        item=deepcopy(src[table][i])
        if table=='bufferViews':
            pos=item['byteOffset']
            item['byteOffset']=len(data)
            data.extend(binary[pos:pos+item['byteLength']])
            data.extend(bytes(-len(data)%4))
        elif table in ['accessors','images']:
            item['bufferView']=copy_ref('bufferViews',item['bufferView'])
        elif table=='textures':
            item['source']=copy_ref('images',item['source'])
        elif table=='materials':
            p=item['pbrMetallicRoughness']
            for t in [p.get('baseColorTexture'),p.get('metallicRoughnessTexture'),item.get('normalTexture')]:
                if t:t['index']=copy_ref('textures',t['index'])
        elif table=='meshes':
            for prim in item['primitives']:
                a=prim['attributes']
                solo=a.pop('_SOLO',None)
                if solo is not None and len(keys)==1:a['COLOR_0']=solo
                prim['attributes']={k:copy_ref('accessors',v) for k,v in a.items()}
                prim['indices']=copy_ref('accessors',prim['indices'])
                prim['material']=copy_ref('materials',prim['material'])
        out=g.setdefault(table,[])
        seen[key]=len(out)
        out.append(item)
        return seen[key]
    g['nodes']=[]
    for name in keys:
        node,src,binary=layers[name]
        assert src is layers[keys[0]][1]
        for prim in src['meshes'][node['mesh']]['primitives']:
            pos=src['accessors'][prim['attributes']['POSITION']]
            lo.append(np.array(pos['min'])*node.get('scale',1)+node['translation'])
            hi.append(np.array(pos['max'])*node.get('scale',1)+node['translation'])
        g['nodes'].append(dict(node,mesh=copy_ref('meshes',node['mesh'])))
    a,b=np.min(lo,axis=0),np.max(hi,axis=0)
    center=(a+b)/2;center[1]=a[1]
    for node in g['nodes']:node['translation']=(node['translation']-center).tolist()
    g['buffers']=[{'byteLength':len(data)}]
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    blob=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON')+meta+struct.pack('<I4s',len(data),b'BIN\0')+data
    return blob,np.round((b-a)[[0,2,1]]*100,2),np.round(center,5)

out=web/'thu-vien-3d/tep/chai-bep-v6-58-glb.zip'
table=io.StringIO()
w=csv.writer(table)
w.writerow(['Tên','Tệp','Ngang (cm)','Sâu (cm)','Cao (cm)','Vị trí gốc X (m)','Vị trí gốc Y (m)','Vị trí gốc Z (m)'])
with ZipFile(out,'w',ZIP_DEFLATED,compresslevel=9) as archive:
    for i,(label,keys,_) in enumerate(sum(catalog,[])):
        slug=unicodedata.normalize('NFD',label.lower().replace('đ','d'))
        slug=f'{i+1:02d}-'+re.sub('[^a-z0-9 ]','',slug).replace(' ','-')
        path=('Noi-that/' if i<len(catalog[0]) else 'Ngoai-that/')+slug+'.glb'
        blob,dims,center=extract(keys)
        w.writerow([label,path,*dims,*center])
        archive.writestr(path,blob)
        from PIL import Image
        preview=io.BytesIO()
        with Image.open(studio/"items"/f"item-{i:02d}.png") as im:
            im.save(preview,"WEBP",quality=92)
        archive.writestr("Anh/"+slug+".webp",preview.getvalue())
    archive.writestr('Danh-muc.csv',table.getvalue().encode('utf-8-sig'))
    archive.writestr('Huong-dan.txt','Nhà tranh có chái bếp • Đơn vị mét, trục Y hướng lên. Đặt tâm đáy theo Danh-muc.csv. Chọn bộ hoặc món đơn để tránh trùng. Cánh cửa xoay theo trục Y tại bản lề.')
    archive.write(root.parent/'hien-tre/sources.txt','Nguon-vat-lieu.txt')
with ZipFile(out) as archive:assert archive.testzip() is None
print(out.stat().st_size)
