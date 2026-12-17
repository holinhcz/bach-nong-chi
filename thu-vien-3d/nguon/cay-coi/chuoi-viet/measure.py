from pathlib import Path
import json,struct,numpy as np
from PIL import Image,ImageDraw
def mesh(path):
 b=path.read_bytes();l=struct.unpack('<I',b[12:16])[0];g=json.loads(b[20:20+l]);B=b[28+l:]
 def vals(i):
  a=g['accessors'][i]
  return np.frombuffer(B,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=g['bufferViews'][a['bufferView']]['byteOffset'],count=a['count']*(3 if a['type']=='VEC3' else 1)).reshape(-1,3)
 for m in g['meshes']:
  if m['name']!='Leaves':continue
  p=m['primitives'][0]
  return vals(p['attributes']['POSITION']),vals(p['indices'])
def mask(m,az):
 v,f=m;e=.89
 u=v[:,0]*np.cos(az)-v[:,2]*np.sin(az)
 w=v[:,1]*np.cos(e)-np.sin(e)*(v[:,0]*np.sin(az)+v[:,2]*np.cos(az))
 a=Image.new('1',(1600,1600));d=ImageDraw.Draw(a)
 p=np.rint(np.stack([u,w-1.45],1)*180+800).astype(int)
 assert p.min()>0 and p.max()<1600
 for face in p[f].reshape(-1,6).tolist():d.polygon(face,1)
 return np.asarray(a)
for name in ['non','truong-thanh','tro-hoa','triu-buong','moc-bui']:
 models=[mesh(Path('patch/thu-vien-3d/tep/chuoi-'+name+s+'.glb')) for s in ('','-lod1','-lod2')]
 for i in [1,2]:
  area=[];sim=[]
  for az in [-.65,.92,2.49,4.06]:
   a,b=[mask(models[j],az) for j in [0,i]]
   area.append(b.sum()/a.sum()*100);sim.append((a&b).sum()/(a|b).sum()*100)
  print(name,i,'area',np.round(area,2),'IoU',np.round(sim,2))
