from pathlib import Path
import json,struct,numpy as np,zipfile,csv
import os
root=Path(__file__).resolve().parent
k=os.environ['HOUSE']
folder=Path(os.environ['STUDIO'])/'props'
layout=json.load(open(folder.parent/'layout.json'))
catalog=sum(layout['catalog'],[])
count=len(catalog)
data=list(csv.reader((folder/'Danh-muc.csv').open(encoding='utf-8-sig')))[1:]
assert len(data)==count and len(list(folder.rglob('*.glb')))==count
for name,file,width,depth,height,*offset in data:
    p=(folder/file).read_bytes()
    magic,version,n,j,kind=struct.unpack_from('<4sIII4s',p)
    assert (magic,version,n,kind)==(b'glTF',2,len(p),b'JSON')
    g=json.loads(p[20:20+j]);binary=p[28+j:]
    assert g['buffers'][0]['byteLength']==len(binary)
    assert all('bufferView' in im for im in g['images'])
    def arr(i):
        a=g["accessors"][i];v=g['bufferViews'][a['bufferView']]
        q=binary[v['byteOffset']:v['byteOffset']+v['byteLength']]
        r=np.frombuffer(q,{5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']])
        return r.reshape(a['count'],-1)
    points=[]
    for node in g['nodes'][1:]:
        for prim in g['meshes'][node['mesh']]['primitives']:
            attrs={k:arr(v) for k,v in prim['attributes'].items()}
            assert all(np.isfinite(v).all() for v in attrs.values())
            assert all(len(v)==len(attrs['POSITION']) for v in attrs.values()),(file,node['name'])
            assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.001),file
            assert arr(prim['indices']).max()<len(attrs['POSITION'])
            points.append(attrs['POSITION']+np.array(node['translation']))
    xyz=np.concatenate(points)
    lo=xyz.min(0);hi=xyz.max(0)
    assert abs(lo[1])<.00001 and np.max(abs((lo+hi)[[0,2]]))<.00001,name
    assert np.allclose((hi-lo)*100,[float(width),float(height),float(depth)],atol=.01)
print(k,count,'GLBs verified')
assert [i[0] for i in catalog]==[row[0] for row in data]
icons=sorted((folder.parent/'items').glob('item-*.png'),key=lambda p:int(p.stem.split('-')[-1]))
assert len(icons)==count
dest=root.parents[1]/'tep'/f'{k}-v{os.environ["VERSION"]}-{count}-glb.zip'
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for path in sorted(folder.rglob('*')):
        if path.is_file():z.write(path,str(path.relative_to(folder)))
    for i,p in enumerate(icons):
        z.write(p,'Anh/'+Path(data[i][1]).stem+'.png')
    z.writestr('Nguon-vat-lieu.txt','Ảnh vật liệu gốc'+(root.parent/'hien-tre/sources.txt').read_text().split('Ảnh vật liệu gốc')[1])
    z.writestr('Huong-dan.txt',os.environ['TITLE']+f''' • V{os.environ["VERSION"]} • Nông Bách Chí
{count} mục gồm {len(layout["catalog"][0])} lựa chọn trong nhà và {len(layout["catalog"][1])} ngoài nhà.
Mỗi tệp GLB đã có vân vật liệu, gốc tại tâm đáy, đơn vị mét, Y hướng lên.
Danh-muc.csv ghi kích thước (cm) và toạ độ (m) trong mô hình gốc.
Một số bộ có cả vật dụng đã tách riêng. Chọn bộ hoặc món đơn để tránh trùng hình.
Khi dùng riêng, đặt đệm, ấm chén và đồ treo lên đúng mặt đỡ.
''')
with zipfile.ZipFile(dest) as f:assert f.testzip() is None
print(dest,dest.stat().st_size,flush=True)
