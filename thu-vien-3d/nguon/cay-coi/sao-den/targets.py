import struct,json,numpy as n
from pathlib import Path
from scipy.spatial import cKDTree
ids=['sao-non','sao-truong-thanh','sao-co-thu']
targets=[]
for idx,slug in enumerate(ids):
 target=[]
 raw=Path('patch/thu-vien-3d/tep/'+slug+'.glb').read_bytes()
 size=struct.unpack_from('<I',raw,12)[0]
 g=json.loads(raw[20:20+size]);data=raw[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return n.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M={m['name']:m['primitives'][0] for m in g['meshes']}
 def xyz(k):return read(M[k]['attributes']['POSITION'])
 def focus(name,P,zoom,az=.05,el=.38):
  x,y,z=P.T
  u=x*n.cos(az)-z*n.sin(az);v=y*n.cos(el)-n.sin(el)*(x*n.sin(az)+z*n.cos(az))
  d=y*n.sin(el)+n.cos(el)*(x*n.sin(az)+z*n.cos(az))
  k=n.argmax(d-.09*abs(u))
  target.append([name,float(az),float(el),zoom,float(u[k]),float(v[k])])
 print(slug,flush=True)

 p=xyz('Leaves').reshape(-1,12,3)[:,7]
 focus('leaf',p,[19.1,16.8,15.2][idx],az=-.79,el=.74)
 focus('spray',p,[9.2,7.21,6.88][idx],az=2.39,el=.45)
 focus('fern',xyz('Fern'),[12.9,8.,6.5][idx],az=-.22,el=.21)
 if idx:
  # Score panicles by foreground clearance, projected wing width and separation.
  fruit=xyz('Fruit').reshape(-1,26+4*181,3)[:,26:].reshape(-1,4,181,3)
  nuts=fruit[:,:,7:99].mean(2)
  wings=fruit[:,:,111:].reshape(-1,4,2,7,5,3)
  tip=wings[:,:,:,-1,2]
  center=nuts.mean(1)*.64+tip.mean((1,2))*.36
  points=n.vstack((p,xyz('Boughs')[::3],xyz('Trunk')[::4]))
  choices=[]
  for a in n.arange(-3,3.14,.296):
   for e in [-.62,-.31,-.14,.087]:
    basis=n.array([[n.cos(a),-n.sin(e)*n.sin(a),n.cos(e)*n.sin(a)],[0,n.cos(e),n.sin(e)],[-n.sin(a),-n.sin(e)*n.cos(a),n.cos(e)*n.cos(a)]])
    proj=points@basis
    c=center@basis
    grid=cKDTree(proj[:,:2])
    for j in n.argsort(c[:,2])[-6:]:
     x,y,z=c[j]
     near=proj[grid.query_ball_point([x,y],.602)]
     if (near[:,2]>z+.026).any():continue
     pts=n.vstack([nuts[j],tip[j].reshape(-1,3)])@basis
     u,v=n.ptp(pts[:,:2],axis=0)
     if max(u,v)<.29:continue
     widths=n.linalg.norm((wings[j,:,:,4,0]-wings[j,:,:,4,-1])@basis[:,:2],axis=2)
     dist=n.linalg.norm((tip[j,:,0]-tip[j,:,1])@basis[:,:2],axis=1)
     spread=n.linalg.norm(n.diff((nuts[j]@basis)[:,:2],axis=0),axis=1)
     backing=grid.query_ball_point([x,y],.813)
     score=widths.mean()*5+dist.mean()+.53*spread.min()+.11*min(1,len(backing)/95)-.043*abs(e)
     choices.append((score,float(a),float(e),float(13.85/max(.69,max(u,v))),float(x),float(y)))
  target.append(['fruit',*max(choices)[1:]])
 targets.append(target)
Path('targets.json').write_text(json.dumps(targets))
