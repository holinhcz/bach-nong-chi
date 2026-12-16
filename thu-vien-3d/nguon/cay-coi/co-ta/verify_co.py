"""Check geometry, normals, embedded textures and closed trunk topology."""
from pathlib import Path
import struct,json,numpy as np
files=sorted(Path('patch/thu-vien-3d/tep').glob('co-ta-*.glb'))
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
   assert mat['doubleSided'] and (not lod or (mat['alphaMode']=='MASK' and mat['alphaCutoff']==.34))
   uv=read(att['TEXCOORD_0'])
   assert len(uv)==len(V) and uv.min()>=0 and uv.max()<=1
  P[m['name']]=V

 assert {'Trunk','Spears','Rachis','Leaves'}<=set(P)
 assert ('Skirt' in P)==('non' not in f.name and lod!=2)
 assert ('Roots' in P)==('Scars' in P)==('Boots' in P)==('Crown' in P)==(lod!=2)
 assert ('Fruit' in P)==('non' not in f.name and lod==0)
 assert P['Trunk'][:,1].min()<0 and (lod==2 or P['Roots'][:,1].min()<0)
 assert all(np.min(V[:,1])>0 for k,V in P.items() if k in ['Leaves','Skirt','Fruit','Spears'])
 assert count<[220000,27000,2000][lod]
 print(f.name,count,nf,ex['fruits'])
assert all(len(blobs)==1 for blobs in atlases)
