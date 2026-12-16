import json,struct,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
files=sorted(Path('patch/thu-vien-3d/tep').glob('thong-*.glb'))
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
 geo={}
 for m in g['meshes']:
  p=m['primitives'][0];v=read(p['attributes']['POSITION']);tri=read(p['indices']).reshape(-1,3)
  geo[m['name']]=(v,tri)
 lod=2 if 'lod2' in f.name else 1 if 'lod1' in f.name else 0
 def tree(m,eps=0):
  v,t=geo[m]
  return BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True,epsilon=eps)
 def parts(m):
  v,t=geo[m];ends=t.max(1);starts=t.min(1)
  j=np.flatnonzero(np.maximum.accumulate(ends)[:-1]<np.minimum.accumulate(starts[::-1])[::-1][1:])+1
  return np.split(t,j)
 def contact(m,sizes,target,eps=0):
  src=tree(m,eps);hit=np.zeros(len(geo[m][1]),bool)
  for tar in target.split():
   pair=src.overlap(tree(tar,eps))
   if pair:hit[np.asarray(pair)[:,0]]=True
  k=0;ok=[]
  for piece in parts(m):
   if piece.max()-piece.min()+1 in sizes:ok.append(hit[k:k+len(piece)].any())
   k+=len(piece)
  return [int(len(ok)-sum(ok)),len(ok)]

 result={}
 result['leaf']=contact('Leaves',[[6],[4],[3]][lod],'Twigs')
 result['branches']=contact('Boughs',range(18,270),'Trunk')
 result['root']=contact('Roots',[[170],[49],[20]][lod],'Trunk')
 result['rootAir']=sum(geo['Roots'][0][np.unique(tri),1].min()>0 for tri in parts('Roots'))
 # The last group of Twigs is the spine of each needle-bearing shoot.
 tg=parts('Twigs')
 def bvh(m,ts):
  a=geo[m][0];ix,ii=np.unique(np.array(ts),return_inverse=True)
  return BVHTree.FromPolygons(a[ix].tolist(),ii.reshape(-1,3).tolist(),all_triangles=True)
 trunks=tree('Trunk');limbs=tree('Boughs')
 twigCount={'non':96,'truong-thanh':154,'don-gio':131,'co-thu':125,'song-doi':183}[f.name.replace('thong-','').split('-lod')[0].split('.')[0]]+4*('co-thu' in f.name)
 twigBvh=bvh('Twigs',np.vstack(tg[:twigCount]))
 result['twig']=[sum(not bvh('Twigs',t).overlap(limbs) for t in tg[:twigCount]),twigCount]
 result['spines']=[sum(not (bvh('Twigs',t).overlap(twigBvh) or bvh('Twigs',t).overlap(trunks)) for t in tg[twigCount:]),len(tg)-twigCount]
 pieces=parts('Candles')
 budcore=bvh('Candles',pieces[0])
 assert len(pieces)==1+g['extras']['scalesPerBud']+g['extras']['shootsPerBud']
 result['budScales']=[sum(not budcore.overlap(bvh('Candles',piece)) for piece in pieces[1:]),len(pieces)-1]
 verts,faces=geo['Candles']
 cap=verts[:[216,70,30][lod]]
 matrices=[np.array(n['matrix']).reshape(4,4).T for n in g['nodes'] if n['name']=='Candles']
 assert len(matrices)==g['extras']['buds']
 missed=0
 spines=tree('Twigs')
 for matrix in matrices:
  transformed=cap@matrix[:3,:3].T+matrix[:3,3]
  assert np.linalg.det(matrix[:3,:3])>0
  test=BVHTree.FromPolygons(transformed.tolist(),pieces[0].tolist(),all_triangles=True)
  missed+=not test.overlap(spines)
 result['buds']=[missed,len(matrices)]
 if 'Cones' in geo:
  result['stem']=contact('Cones',[[12],[9],[9]][lod],'Twigs')
  pts=parts('Cones');bodies=[];miss=0;ns=0;bad=0
  for i,a in enumerate(pts):
   if len(a)==[122,94,66][lod]:
    body=bvh('Cones',a);bodies.append(body)
    bad+=not body.overlap(bvh('Cones',pts[i-1]))
   elif len(a)==[6,2,1][lod]:
    miss+=not body.overlap(bvh('Cones',a));ns+=1
  result['cone']=[bad,len(bodies)]
  result['scales']=[miss,ns]
  result['overlap']=sum(bool(a.overlap(b)) for j,a in enumerate(bodies) for b in bodies[j+1:])
  result['fallen']=[round(float(geo['Litter'][0][np.unique(tri),1].min())*100,2) for tri in parts('Litter') if len(tri)==[108,84,60][lod]]
 print(f.name,json.dumps(result,default=int),flush=True)
 for key,pair in result.items():
  if isinstance(pair,list) and key!='fallen': assert pair[0]==0 and pair[1]>0,(f,key,pair)
 assert result['rootAir']==result.get('overlap',0)==0 and all(x<=0 for x in result.get('fallen',[])),f
