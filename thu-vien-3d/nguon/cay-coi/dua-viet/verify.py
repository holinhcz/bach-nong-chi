import json,struct,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
files=sorted(Path('patch/thu-vien-3d/tep').glob('dua-*.glb'))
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
 assert ('Fruit' in names)==('Bunch' in names)==f.name.startswith(('dua-sai-qua','dua-truong-thanh','dua-moc-cum'))
 assert ({'Roots','Grass'}<=names)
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
 cluster='moc-cum' in f.name
 expected=([16,12,9] if cluster else [20,14,10])[2 if 'lod2' in f.name else 1 if 'lod1' in f.name else 0]*(3 if cluster else 1)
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
  v,t=geo[m]
  bv=tree(target)
  hit=set(b for a,b in bv.overlap(tree(m)))
  length=0;miss=[];ok=0;dist=[]
  for tri in parts(m):
   end=length+len(tri)
   if tri.max()-tri.min()+1==count:
    ok+=1
    if not any(i in hit for i in range(length,end)):
     miss.append(tri)
     dist.append(min(bv.find_nearest(v[j])[-1] for j in range(tri.min(),tri.min()+[5,1,1][lod])))
   length=end
  i=['dua-non','dua-truong-thanh','dua-sai-qua','dua-gia','dua-moc-cum'].index(f.name.split('-lod')[0].split('.')[0])
  assert ok==([461,1377,1467,1194,1641] if m=='Leaves' else [11,20,21,19,39])[i]
  assert not miss,(f,m,len(miss))
  print(m,ok,len(miss),'missing',np.round(np.percentile(dist,[50,100])*100,3) if dist else 0,flush=True)
 probe('Leaves','Rachis',[80,11,8][lod])
 probe('Rachis','Crown',([133,80,48] if cluster else [176,90,52])[lod])
 mat=next(x for x in g['materials'] if x['name']=='Leaves')
 assert 'baseColorTexture' in mat['pbrMetallicRoughness'] and 'normalTexture' in mat
 print('Texture', 'baseColorTexture' in mat['pbrMetallicRoughness'],'normalTexture' in mat)
 if 'Roots' in geo:
  roots=geo['Roots'][0]
  assert tree('Roots').overlap(tree('Trunk'))
  assert all(roots[np.unique(piece),1].min()<0 for piece in parts('Roots'))
  fruit=[piece for piece in parts('Grass') if len(piece)==[270,120,90][lod]]
  assert len(fruit)==(3 if 'gia' in f.name else int('sai-qua' in f.name or 'truong-thanh' in f.name))
  assert all(geo['Grass'][0][np.unique(piece),1].min()<=0 for piece in fruit)
  print('roots above',sum(roots[np.unique(piece),1].min()>0 for piece in parts('Roots')),len(parts('Roots')))
