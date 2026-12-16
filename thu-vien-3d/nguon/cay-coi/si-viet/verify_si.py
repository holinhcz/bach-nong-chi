from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('si-*.glb'))
assert len(models)==9
for f in models:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Roots','Boughs','Twigs','Leaves'}.issubset(names)
 assert ('Petioles' in names)==('lod2' not in f.name)
 assert ('Fruit' in names)==('si-non' not in f.name and 'lod2' not in f.name)
 assert ('AirRoots' in names)==('si-non' not in f.name)
 assert ('Stone' in names)==('si-om-da' in f.name)
 assert ('Litter' in names)==('Grass' in names)==('lod2' not in f.name)
 assert g['images'] and g['asset']['version']=='2.0'
 nt=0;coords={}
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  coords[mesh['name']]=v
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if 'TEXCOORD_0' in p['attributes']:assert np.isfinite(read(p['attributes']['TEXCOORD_0'])).all()
  assert np.all(np.isfinite(c)) and np.all(np.isfinite(n))
  if mesh["name"]=="Leaves":
   assert (g['materials'][p['material']].get('alphaMode')=='MASK')
   assert 'TEXCOORD_0' in p['attributes']
 lod=g['extras']['lod']
 leaves=g['extras']['individualLeaves']
 if lod!=2:
  assert len(coords['Leaves'])==leaves*[15,6][lod]
  assert coords['Leaves'][:,1].min()>=0
  assert nt < (185000 if lod==0 else 38000)
  # Centerlines are stored by ring. Use the indexed topology to recover each twig.
  from scipy.spatial import cKDTree
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import connected_components
  twigs=coords['Twigs']
  mesh=next(m for m in g['meshes'] if m['name']=='Twigs')
  faces=read(mesh['primitives'][0]['indices']).reshape(-1,3)
  a=faces.ravel()
  b=np.roll(faces,-1,axis=1).ravel()
  _,label=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(len(twigs),)*2),directed=False)
  parts=np.split(twigs,np.where(np.diff(label)!=0)[0]+1)
  stems=[]
  for pts in parts:
   if lod==0 and len(pts)==13:stems.append(pts[:-1].reshape(-1,3,3).mean(axis=1))
   if lod==1 and len(pts)==8:stems.append(pts.reshape(-1,2,3).mean(axis=1))
  stemsPerRow=3 if lod==0 else 2
  connectors=coords['Petioles'].reshape(leaves,2,stemsPerRow,3).mean(axis=2)
  starts=connectors[:,0]
  blades=coords['Leaves'].reshape(leaves,-1,stemsPerRow,3)
  insertion=blades[:,0].mean(axis=1)
  assert np.max(np.linalg.norm(insertion-connectors[:,1],axis=1))<1.e-5
  assert np.min(np.linalg.norm(starts-insertion,axis=1))>.003
  # Identify the nearest segment of the shoots for each petiole.
  A=np.vstack([p[:-1] for p in stems])
  D=np.vstack([np.diff(p,axis=0) for p in stems])
  near=cKDTree(A+D*.5).query(starts,k=48)[1]
  offsets=starts[:,None,:]-A[near]
  tangent=D[near]
  u=np.clip((offsets*tangent).sum(-1)/(tangent*tangent).sum(-1),0,1)
  error=np.linalg.norm(offsets-tangent*u[:,:,None],axis=2).min(axis=1)
  assert error.max()<.00001,(f.name,error.max())
 else:assert nt<6500
 print(f.name,nt,'triangles',leaves,'individual leaves')
