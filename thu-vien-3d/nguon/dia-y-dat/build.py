from forms import *
from surfaces import atlas
import sys,struct,json
def export(mode):
 parts,n=scene(mode)
 images=atlas(mode)
 key=keys[mode]
 g=dict(asset=dict(version='2.0',generator='Bách Nông Chí • Địa y và đất rừng 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],images=[],textures=[],materials=[],extras=dict(form=key,title=names[mode],assemblies=n))
 data=bytearray()
 def block(blob):
  while len(data)%4:data.extend(b'\0')
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)))
  data.extend(blob);return len(g['bufferViews'])-1
 def arr(x,d='f',normalized=False):
  x=np.ascontiguousarray(x,dtype={'f':'<f4','i':'<u4','b':'u1','s':'<u2'}[d])
  assert np.isfinite(x).all()
  a=dict(bufferView=block(x.tobytes()),componentType=dict(f=5126,i=5125,b=5121,s=5123)[d],count=len(x),type='SCALAR' if x.ndim==1 else 'VEC'+str(x.shape[1]))
  if normalized:a['normalized']=True
  if x.ndim>1 and x.shape[1]==3:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  g['accessors'].append(a);return len(g['accessors'])-1
 for i,name in enumerate(['base.jpg','normal.jpg','rough.jpg']):
  g['images'].append(dict(bufferView=block(images[i]),mimeType='image/jpeg' ,name=name.split('.')[0]))
  g['textures'].append(dict(source=i))
 allp=[]
 for i,(name,pieces) in enumerate(parts.items()):
  a,b,c,f=zip(*pieces)
  p=np.concatenate(a);uv=np.concatenate(b);colors=np.concatenate(c)
  F=np.concatenate([tri+o for tri,o in zip(f,np.cumsum([0]+list(map(len,a)))[:-1])])
  # Cuts in a torn margin may isolate a vertex. Keep the same indexed
  # surface in glTF and Blender, whose importer drops unused points.
  used=np.unique(F)
  if len(used)<len(p):
   F=np.searchsorted(used,F)
   p,uv,colors=p[used],uv[used],colors[used]
  p=p[:,[0,2,1]]*[1,1,-1]
  allp.append(p)
  normals=np.zeros_like(p);tang=np.zeros_like(p)
  a,b,c=F.T;ab=p[b]-p[a];ac=p[c]-p[a];m=uv[b]-uv[a];r=uv[c]-uv[a]
  normal=np.cross(ab,ac);det=m[:,0]*r[:,1]-m[:,1]*r[:,0]
  tangent=unit(ab*r[:,1:]-ac*m[:,1:])*np.sign(det)[:,None]
  for j in (a,b,c):
   np.add.at(normals,j,normal);np.add.at(tang,j,tangent)
  N=unit(normals);N[np.linalg.norm(N,axis=1)<.9]=[0,1,0]
  T=unit(tang-(tang*N).sum(1)[:,None]*N)
  bad=np.linalg.norm(T,axis=1)<.9
  T[bad]=unit(np.cross(N[bad],np.eye(3)[np.argmin(abs(N[bad]),axis=1)]))
  hand=np.zeros(len(p));np.add.at(hand,F.ravel(),np.repeat(np.sign(det),3));handed=np.where(hand>=0.,1.,-1.)
  attrs=dict(POSITION=arr(p),NORMAL=arr(N),TANGENT=arr(np.column_stack([T,handed])),TEXCOORD_0=arr(uv),COLOR_0=arr(np.round(255*np.c_[colors,np.ones(len(colors))]),'b',True))
  g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=arr(F.ravel(),'s' if len(p)<65536 else 'i'),material=i)]))
  g['nodes'].append(dict(mesh=i,name=name));g['scenes'][0]['nodes'].append(i)
  mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.39 if name=="Nuoc" else 1,baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1,scale=.12 if name=="Nuoc" else .94))
  g['materials'].append(mat)
 while len(data)%4:data.extend(b'\0')
 g['buffers']=[dict(byteLength=len(data))]
 P=np.concatenate(allp)
 g['extras']['dimensions']=np.ptp(P,axis=0)[[0,2,1]].tolist()
 js=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
 js+=b' '*(-len(js)%4)
 with (ROOT/'tep'/(key+'.glb')).open('wb') as out:
  out.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print(key,n,len(P),np.round(P.min(0),5),np.round(P.max(0),5),len(data),flush=True)
if __name__=='__main__':
 (ROOT/'tep').mkdir(exist_ok=True)
 for mode in list(map(int,sys.argv[1:])) or range(len(keys)):export(mode)
