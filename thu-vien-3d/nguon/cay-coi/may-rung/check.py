"""Check topology, counts, GLB dimensions and the junctions of the leaflets."""
from pathlib import Path
import json,struct
import numpy as np

def read(path):
 raw=path.read_bytes()
 magic,version,size,n=struct.unpack_from('<4sIII',raw)
 assert magic==b'glTF' and version==2 and size==len(raw)
 g=json.loads(raw[20:20+n])
 def load(i):
  a=g['accessors'][i]
  v=g['bufferViews'][a['bufferView']]
  t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(raw,t,v['byteLength']//np.dtype(t).itemsize,28+n+v['byteOffset']).reshape(a['count'],-1)
 parts={}
 for mesh in g['meshes']:
  name=mesh['name'];p=mesh['primitives'][0]
  attr={k:load(v) for k,v in p['attributes'].items()}
  pos=attr['POSITION']
  f=load(p['indices']).reshape(-1,3)
  assert f.max()<len(pos) and all(len(a)==len(pos) and np.isfinite(a).all() for a in attr.values())
  assert np.allclose(np.linalg.norm(attr['NORMAL'],axis=1),1,atol=1e-4)
  if name in ['Leaves','Spear','Litter']:
   uv=attr['TEXCOORD_0']
   assert uv.min()>=0 and uv.max()<=1
   assert g['materials'][p['material']]['alphaMode']=='MASK'
  else:
   edges=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
   assert (np.unique(edges,axis=0,return_counts=True)[1]==2).all(),name
  a,b,c=pos[f].transpose(1,0,2)
  assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>0,name
  parts[name]=pos,f
 return parts,g['extras']

def junctions(parts,meta,lod):
 n=meta['counts']['fronds']
 sides=[9,6,3][lod]
 # Separate shoot tips (3 stations) from expanded leaves.
 offsets=meta['frondsPerShoot']
 assert sum(offsets)==n
 line=parts['Rachis'][0]
 spans=[27,15,9][lod]
 start=0;paths=[]
 for count in offsets:
  length=count*spans*sides
  paths.append(line[start:start+length].reshape(count,spans,sides,3).mean(2))
  start+=length+3*[10,6,4][lod]
 assert start==len(line)
 path=np.concatenate(paths)
 roots=parts['Leaves'][0].reshape(-1,[17,8,6][lod],[7,3,2][lod],3)[:,0].mean(1)
 assert len(roots)==meta['counts']['Leaves']
 a=path[:,:-1].reshape(-1,3)
 d=path[:,1:].reshape(-1,3)-a
 rel=roots[:,None]-a
 along=np.clip((rel*d).sum(-1)/(d*d).sum(-1),0,1)
 err=np.linalg.norm(rel-along[:,:,None]*d,axis=-1).min(1)
 return err.max()

if __name__=='__main__':
 for stem in ['may-rung-bui-non','may-rung-bui-xoe','may-rung-vuon-moc']:
  for level,ext in enumerate(['','-lod1','-lod2']):
   parts,meta=read(Path(__file__).resolve().parents[3]/'tep'/(stem+ext+'.glb'))
   assert meta['form']==stem and meta['level']==level
   assert ('Spines' in parts)==(level<2)
   assert ('Whips' in parts)==('whip' in meta['focus'])
   dist=junctions(parts,meta,level)
   assert dist<.00002,dist
   height=max(p[:,1].max() for p,f in parts.values())
   print(stem,level,'height',height,'triangles',sum(len(f) for p,f in parts.values()),'leaflet offset (mm)',round(float(dist*1000),3),meta['counts'])
