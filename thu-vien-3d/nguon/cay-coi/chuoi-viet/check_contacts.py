from mathutils.bvhtree import BVHTree as BV
import numpy as np,json,struct,pathlib

failures=[]
files=sorted(pathlib.Path('patch/thu-vien-3d/tep').glob('chuoi-*.glb'))
assert len(files)==15
for f in files:
 print(f.stem,end=" ")
 raw=f.read_bytes();l=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+l]);buf=raw[28+l:]
 def read(idx,n):
  a=g['accessors'][idx];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*n,offset=b['byteOffset']).reshape((-1,3))
 def tree(v,F):return BV.FromPolygons(v.tolist(),F.tolist(),all_triangles=True)
 data={};B={}
 for m in g['meshes']:
  p=m['primitives'][0];v=read(p['attributes']['POSITION'],3);F=read(p['indices'],1)
  B[m['name']]=tree(v,F);data[m['name']]=(v,F)
 def verify(desc,problem):
  if problem:
   failures.append((f.stem,desc,problem))
   print(desc,problem,end=" ")
 def labels(name):
  out=np.zeros(len(data[name][1]),int)
  for start,j,k in g['extras'][name]:out[start:]=j*100+k
  return out
 blade=labels('Leaves')
 rib=labels('Ribs')
 def countpairs(x,y):
  return {tuple(sorted((int(x[i]),int(y[j])))) for i,j in B['Leaves'].overlap(B['Leaves']) if i<j and x[i]!=y[j]}
 verify('leaf/leaf',countpairs(blade,blade))
 dry_count=12 if "lod2" in f.name else 48 if "lod1" in f.name else 192
 touches={i for i,j in B["Sheaths"].overlap(B["Trunk"])}
 for start,j,k in g["extras"]["Sheaths"]:
  if k>=20:verify("dry base",not any(i in touches for i in range(start,start+dry_count)))
 verify("wrong rib",{(int(blade[i]),int(rib[j])) for i,j in B["Leaves"].overlap(B["Ribs"]) if blade[i]%100!=99 and blade[i]!=rib[j]})
 verify('missing rib',set(blade.tolist())-{int(blade[i]) for i,j in B['Leaves'].overlap(B['Ribs']) if blade[i]==rib[j]}-{99,199,299})
 verify('disconnected spear',({99,199,299}&set(blade.tolist()))-{int(blade[i]) for i,j in B['Leaves'].overlap(B['Trunk'])+B['Leaves'].overlap(B['Ribs'])})
 for part in ['Fruit','Stalk','Flower']:
  if part in B:
   verify('leaf/'+part,{int(blade[i]) for i,j in B['Leaves'].overlap(B[part])})
 if 'Fruit' in B:
  for obj in ['Ribs','Flower','Trunk','Sheaths']:
   verify(obj+'/fruit',len(B[obj].overlap(B['Fruit'])))
  if "lod2" in f.name:
   number=8 if "triu" in f.name else 6
   verify("loose hands",set(range(number))-{i//72 for i,j in B["Fruit"].overlap(B["Stalk"])})
   verify("hand collisions",{(i//72,j//72) for i,j in B["Fruit"].overlap(B["Fruit"]) if i//72<j//72})
  if 'lod2' not in f.name:
   faces=45 if 'lod1' in f.name else 125
   count=97 if 'triu' in f.name else 75
   assert len(data['Fruit'][1])==faces*count
   verify('free fruits',set(range(count))-{i//faces for i,j in B['Fruit'].overlap(B['Stalk'])})
   pairs={(i//faces,j//faces) for i,j in B['Fruit'].overlap(B['Fruit']) if i//faces<j//faces}
   verify('crossings',sorted(pairs))
   print(count,'fruits',end=' ')
 print()
if failures:raise RuntimeError(str(len(failures))+' contact checks failed')
print("All contacts checked")
