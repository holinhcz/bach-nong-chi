"""Validate geometry, texture sharing and frond connections on the 9 fern GLBs."""
from pathlib import Path
import struct,json,numpy as np
from scipy.spatial import cKDTree
def attached(o,lines):
 a=lines[:,:-1].reshape(-1,3)
 d=np.diff(lines,axis=1).reshape(-1,3)
 ids=cKDTree(a+d*.5).query(o,k=24)[1]
 delta=o[:,None]-a[ids];axes=d[ids]
 t=np.clip((delta*axes).sum(-1)/(axes*axes).sum(-1),0,1)
 assert np.linalg.norm(delta-axes*t[:,:,None],axis=2).min(1).max()<.00001
files=sorted(Path('patch/thu-vien-3d/tep').glob('duong-xi-*.glb'))
assert len(files)==9
atlases=[set() for _ in range(3)]
for f in files:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw) and ver==2
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 ex=g['extras'];lod=ex['lod'];nf=ex['fronds'];P={};count=0
 tex=g['bufferViews'][g['images'][0]['bufferView']]
 buf=data[tex['byteOffset']:tex['byteOffset']+tex['byteLength']]
 atlases[lod].add(buf)
 assert struct.unpack_from('>II',buf,16)==((768,768) if not lod else (512,512))
 for m in g['meshes']:
  p=m['primitives'][0];att=p['attributes']
  F=read(p['indices']).reshape(-1,3);count+=len(F)
  V,N,C=[read(att[k]) for k in ('POSITION','NORMAL','COLOR_0')]
  assert np.isfinite(V).all() and np.isfinite(N).all() and np.max(abs(np.linalg.norm(N,axis=1)-1))<.001
  assert F.max()<len(V)==len(N)==len(C)
  a,b,c=V[F].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-11,(f,m['name'])
  if m['name']=='Trunk':
   # Closed, consistently oriented, and connected from soil to crown.
   from scipy.sparse import coo_matrix
   from scipy.sparse.csgraph import connected_components
   edges=np.stack((F.ravel(),np.roll(F,1,axis=1).ravel()),1)
   pairs,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
   assert np.all(counts==2) and len(V)-len(pairs)+len(F)==2
   assert len(np.unique(edges,axis=0))==len(edges)
   assert connected_components(coo_matrix((np.ones(len(edges)),edges.T),shape=(len(V),)*2),directed=False,return_labels=False)==1
  if m['name']=='Leaves':
   mat=g['materials'][p['material']]
   assert mat['alphaMode']=='MASK' and mat['doubleSided'] and mat['alphaCutoff']==.34
   uv=read(att['TEXCOORD_0'])
   assert len(uv)==len(V) and uv[:,0].max()<.5 and uv.min()>=0 and uv.max()<=1
  P[m['name']]=V
 assert {'Trunk','Croziers','Roots','Rachis','Leaves','Crown'}<=set(P)
 assert ('Skirt' in P)==('non' not in f.name)
 assert ('Ground' in P)==('Scars' in P)==(lod!=2)
 assert ('Veins' in P)==(lod==0)
 assert P['Roots'][:,1].min()<0 and P['Trunk'][:,1].min()<0
 assert count<[260000,24000,2000][lod]
 rod=P['Rachis'].reshape(nf,[33,19,4][lod],[10,5,3][lod],3).mean(2)
 assert np.max(np.linalg.norm(rod[:,0]-P['Crown'].mean(0),axis=1))<.49
 if lod==0:
  branches=P['Veins'].reshape(ex['pinnae'],5,2,3).mean(2)
  attached(branches[:,0],rod)
  attached(P['Leaves'].reshape(ex['pinnules'],12,3)[:,:2].mean(1),branches)
 elif lod==1:
  attached(P['Leaves'].reshape(ex['pinnae'],5,3,3)[:,0,1],rod)
 else:
  attached(P['Leaves'].reshape(nf,10,3,3)[:,0,1],rod)
 assert ('Sori' in P)==(not lod and 'non' not in f.name)
 if 'Sori' in P:assert len(P['Sori'])==ex['sori']*6
 print(f.name,count,ex['fronds'],ex['pinnules'],ex['sori'])
assert all(len(t)==1 for t in atlases)
