from pathlib import Path
import json,struct,numpy as np
shared_atlas=set()
models=sorted(Path('patch/thu-vien-3d/tep').glob('sao-*.glb'))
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
 assert ('Fern' in names)==('lod2' not in f.name)
 assert ('Fruit' in names)==(g['extras']['wingedFruits']>0)==('sao-non' not in f.name)
 assert 'Grass' in names and ('Litter' in names)==('lod2' not in f.name)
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
  assert len(coords['Leaves'])==leaves*[12,6][lod]
  assert coords['Leaves'][:,1].min()>=0
  assert nt < (450000 if lod==0 else 125000)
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
  if lod==1:
   strip=coords['Petioles'].reshape(leaves,3,3)
   connectors=np.stack([strip[:,:2].mean(axis=1),strip[:,2]],axis=1)
  else:connectors=coords['Petioles'].reshape(leaves,2,stemsPerRow,3).mean(axis=2)
  starts=connectors[:,0]
  blades=coords['Leaves'].reshape(leaves,-1,stemsPerRow,3)
  insertion=blades[:,0].mean(axis=1)
  lens=np.linalg.norm(blades[:,-1].mean(axis=1)-insertion,axis=1)
  print("median",np.median(lens))
  assert np.median(lens)<.5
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
 else:
  assert nt<6600
  # Every LOD 2 shoot uses a folded strip of two quads and one of eight atlas cells.
  assert len(coords['Leaves'])==g['extras']['sprays']*6
  leavesMesh=next(m for m in g['meshes'] if m['name']=='Leaves')
  uv=read(leavesMesh['primitives'][0]['attributes']['TEXCOORD_0']).reshape(-1,6,2)
  cells=(uv*np.array([4.,2.])).astype(int)
  assert np.all(cells==cells[:,0:1]) and len(np.unique(cells[:,0],axis=0))==8
  assert np.all(uv[:,:,0]<1.)
 view=g['bufferViews'][g['images'][0]['bufferView']]
 base=view['byteOffset']
 size=512 if lod==1 else 1024
 assert struct.unpack_from('>II',data,base+16)==(size,size)
 assert g['asset']['generator'].endswith('V2')
 print(f.name,nt,'triangles',leaves,'individual leaves',g['extras']['wingedFruits'],'fruits')
 # The buttresses, primary fork and primary roots belong to the same wood surface.
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 mesh=next(m for m in g['meshes'] if m['name']=='Trunk')
 F=read(mesh['primitives'][0]['indices']).reshape(-1,3)
 x=F.ravel();y=np.roll(F,1,axis=1).ravel()
 v=coords['Trunk']
 assert connected_components(coo_matrix((np.ones(len(x)),(x,y)),shape=(len(v),)*2),directed=False,return_labels=False)==1
 assert np.all(np.linalg.norm(np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]),axis=1)>1.e-8)
 edges=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),axis=1)
 ee,cc=np.unique(edges,axis=0,return_counts=True)
 assert len(v)-len(ee)+len(F)==2 and (cc==2).all()
 print('Topology',len(v)-len(ee)+len(F),'edges != 2',sum(cc!=2), 'base',v[:,1].min())
 # The buttresses should terminate just below the ground.
 assert -.65 <= v[:,1].min() < 0.
 if lod==2:shared_atlas.add(data[base:base+view['byteLength']])
# WebGL shares this texture across all three batches of instances.
assert len(shared_atlas)==1
