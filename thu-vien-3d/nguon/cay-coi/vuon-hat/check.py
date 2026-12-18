from pathlib import Path
import numpy as np,json,struct,sys
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
root=Path('patch/thu-vien-3d/tep')
files=sorted(root.glob('*.glb'))
assert len(files) in (9,18,27)
seen={}
for file in files:
 raw=file.read_bytes()
 magic,ver,total,size=struct.unpack('<4s3I',raw[:16])
 assert magic==b'glTF' and total==len(raw) and ver==2
 g=json.loads(raw[20:size+20]);data=raw[size+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 parts={};nt=0
 for mesh in g['meshes']:
  p=mesh['primitives'][0];a=p['attributes']
  f=read(p['indices']).astype('int64').reshape((-1,3));v=read(a['POSITION'])
  assert np.all(np.isfinite(v)) and 0<=f.min() and f.max()<len(v)
  assert np.max(abs(np.linalg.norm(read(a['NORMAL']),axis=1)-1))<.001
  if 'TEXCOORD_0' in a:assert np.all(np.isfinite(read(a['TEXCOORD_0'])))
  a,b,c=v[f].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>0,(file,mesh['name'])
  parts[mesh['name']]=(v,f);nt+=len(f)
  if mesh['name'] in ('Trunk','Fruit','Peduncle','Nuts'):
   x=f.ravel();y=np.roll(f,1,axis=1).ravel()
   e=x*len(v)+y
   assert len(np.unique(e))==len(e) and np.array_equal(np.sort(e),np.sort(y*len(v)+x))
   nc,components=connected_components(coo_matrix((np.ones(len(x)),(x,y)),shape=(len(v),len(v))),directed=False)
   assert len(v)-len(e)//2+len(f)==2*nc
   if mesh['name']=='Trunk':assert nc==1
   if mesh['name'] in ('Fruit','Nuts'):assert nc==len(g['extras']['fruit'])
   a1,b1,c1=v[f].transpose(1,0,2)
   area=np.linalg.norm(np.cross(b1-a1,c1-a1),axis=1)
   assert area.min()>0,(file,mesh['name'])
 info=g['extras'];lod=info['lod']
 print(file.name,nt,len(info['fruit']),'fruit',info['individualLeaves'],'leaves',info['focus'],flush=True)

 key=info['species']
 other=seen.setdefault(key,info)
 assert info['focus']==other['focus'] and info['tags']==other['tags'],file
 assert np.allclose(info['fruit'],other['fruit'],atol=1e-5),file
 assert not info['fruit'] or len(info['focus'])==5,file
 if info['fruit'] and not lod:
  assert info['flowerViews'] and 'Blossoms' in parts
  assert info['flowerClusters']>0 and len(info['views'])==5
 if lod:assert nt<=[0,45000,12000][lod],file
