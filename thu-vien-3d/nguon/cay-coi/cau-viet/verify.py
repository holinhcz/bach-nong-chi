import json,struct,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
files=sorted(Path('patch/thu-vien-3d/tep').glob('cau-*.glb'))
assert len(files)==15
bases={}
for f in files:
 raw=f.read_bytes()
 magic,ver,total,length=struct.unpack('<4s3I',raw[:16]);assert magic==b'glTF' and total==len(raw)
 g=json.loads(raw[20:20+length]);data=raw[length+28:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 names={m['name'] for m in g['meshes']}
 assert {'Trunk','Leaves','Rachis','Crown'}.issubset(names)
 assert ('Fruit' in names)==('Bunch' in names)==f.name.startswith('cau-sai-qua')
 assert {'Roots','Grass'}<=names
 nt=0;seams={};geo={}
 for mesh in g['meshes']:
  p=mesh['primitives'][0];idx=read(p['indices']).ravel();nt+=len(idx)//3
  v,n,c=[read(p['attributes'][key]) for key in ['POSITION','NORMAL','COLOR_0']]
  geo[mesh["name"]]=(v,idx.reshape(-1,3))
  assert len(idx)%3==0 and idx.max()<len(v)==len(n)==len(c) and np.isfinite(v).all()
  assert np.max(abs(np.linalg.norm(n,axis=1)-1))<.001
  if mesh['name'] in ['Trunk','Crown']:
   seams[mesh['name']]=set(map(tuple,np.hstack([v,n])))
 match=len(seams['Trunk'] & seams['Crown'])
 expected=(8 if 'lod2' in f.name else 12 if 'lod1' in f.name else 24)*(3 if 'cau-moc-cum' in f.name else 1)
 assert match==expected,(f,match,expected)
 print(f.name,nt,match)
 lod=2 if 'lod2' in f.name else 1 if 'lod1' in f.name else 0
 def tree(m):
  v,t=geo[m]
  return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
 def parts(m):
  v,t=geo[m];ends=t.max(1);starts=t.min(1)
  s=np.flatnonzero(np.maximum.accumulate(ends)[:-1]<np.minimum.accumulate(starts[::-1])[::-1][1:])+1
  return np.split(t,s)
 def probe(m,target,count):
  v,t=geo[m];components=parts(m)
  spans=np.array([p.max()-p.min()+1 for p in components])
  hit=set(b for a,b in tree(target).overlap(tree(m)))
  length=0;miss=[];ok=0
  for tri,size in zip(components,spans):
   end=length+len(tri)
   if size==count:
    ok+=1
    if not any(i in hit for i in range(length,end)):miss.append(tri)
   length=end
  print(m,target,ok,len(miss),'missing',flush=True)
  assert ok and not miss,(f,m,len(miss))
  return ok
 assert g['asset']['generator'].endswith('V5')
 assert len(g['images'])==[2,2,1][lod]
 mat=next(m for m in g['materials'] if m['name']=='Leaves')
 assert 'baseColorTexture' in mat['pbrMetallicRoughness'] and mat['alphaMode']=='MASK'
 leafsize=[30,10,10][lod]
 probe('Leaves','Rachis',leafsize)
 if lod!=2:
  position=geo['Leaves'][0]
  attached=np.array([position[p.min()+1] if lod==0 else position[p.min():p.min()+2].mean(0) for p in parts('Leaves') if p.max()-p.min()+1==leafsize])
  k=f.stem.replace('-lod1','')
  if k in bases:assert np.allclose(attached,bases[k],atol=.00001)
  bases[k]=attached
 probe('Rachis','Crown',[290,161,40][lod])
 if 'Fruit' in geo:probe('Fruit','Bunch',[80,35,30][lod])
 roots=geo['Roots'][0]
 assert all(roots[np.unique(piece),1].min()<0 for piece in parts('Roots'))
 assert tree('Roots').overlap(tree('Trunk'))
print('Validated 15 files',sum(len(x) for x in bases.values()),'matching blade anchors')
