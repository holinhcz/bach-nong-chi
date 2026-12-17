from pathlib import Path
import json,struct,numpy as np
models=sorted(Path('patch/thu-vien-3d/tep').glob('lieu-*.glb'))
assert len(models)==9
for f in models:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Roots','Leaves'}.issubset(names)
 assert 'Fruit' not in names and 'Blossoms' not in names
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
 # A single connected, oriented 2-manifold, no open ends or doubled edges.
 from scipy.sparse import coo_matrix
 from scipy.sparse.csgraph import connected_components
 trunk=next(m for m in g['meshes'] if m['name']=='Trunk')
 f0=read(trunk['primitives'][0]['indices']).reshape(-1,3).astype(np.int64)
 v0=coords['Trunk'];n0=len(v0)
 a0=f0.ravel();b0=np.roll(f0,-1,axis=1).ravel()
 codes=a0*n0+b0
 assert len(np.unique(codes))==len(codes)
 assert np.array_equal(np.sort(codes),np.sort(b0*n0+a0))
 assert n0-len(codes)//2+len(f0)==2
 assert connected_components(coo_matrix((np.ones(len(a0)),(a0,b0)),shape=(n0,n0)),directed=False)[0]==1
 a1,b1,c1=v0[f0].transpose(1,0,2)
 assert np.all(np.linalg.norm(np.cross(b1-a1,c1-a1),axis=1)>0)
 assert g['extras']['junctions'][:2]==([14,63] if 'non' in f.name else [19,112])
 assert len(g['extras']['shoots'])==g['extras']['junctions'][2]
 print('closed',f.name,g['extras']['junctions'])
 leaves=g['extras']['individualLeaves']
 if lod!=2:
  assert len(coords['Leaves'])==leaves*[8,4][lod]
  assert coords['Leaves'][:,1].min()>=0
  assert nt < (210000 if lod==0 else 60000)
  # Centerlines are stored by ring. Use the indexed topology to recover each twig.
  from scipy.spatial import cKDTree
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import connected_components
  twigs=coords['Trunk']
  stems=[twigs[o:o+n*k].reshape(n,k,3).mean(1) for o,n,k in g['extras']['shoots']]
  starts=coords['Leaves'].reshape(-1,[8,4][lod],3)[:,:2,:].mean(1)
  # Identify the nearest segment of the hanging shoots for each petiole.
  A=np.vstack([p[:-1] for p in stems])
  D=np.vstack([np.diff(p,axis=0) for p in stems])
  near=cKDTree(A+D*.5).query(starts,k=48)[1]
  offsets=starts[:,None,:]-A[near]
  tangent=D[near]
  u=np.clip((offsets*tangent).sum(-1)/(tangent*tangent).sum(-1),0,1)
  error=np.linalg.norm(offsets-tangent*u[:,:,None],axis=2).min(axis=1)
  assert error.max()<.00001,(f.name,error.max())
 else:assert nt<14000
 print(f.name,nt,'triangles',leaves,'individual leaves')
