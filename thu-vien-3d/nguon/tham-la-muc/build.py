"""Five forest-floor studies. Model space uses metres and Z up. GLB is Y up."""
import numpy as np
from numpy import sin,cos,pi,exp,stack
from pathlib import Path
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
import sys,struct,json
from PIL import Image
from atlas import bake,tile as pattern
ROOT=Path(__file__).resolve().parents[2]
keys=['kho-thua','kho-day','sau-mua','lo-gan','mun-canh']
names=['Lá khô rải thưa','Lá khô phủ dày','Lá ẩm sau mưa','Lá mục lộ gân','Lá mục xen cành và mùn']
def unit(v):
 return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def lin(code):return (np.array(list(bytes.fromhex(code)))/255.)**2.2
def coords(i,x,y):
 return np.stack([(i%5+.5+x*.47)/5,(i//5+.03+.94*y)/3],axis=-1)
def grid(n,m):
 k=np.arange(n*m).reshape(n,m)[:-1,:-1].ravel()
 return np.concatenate([stack([k,k+m,k+1],1),stack([k+1,k+m,k+m+1],1)])
def scene(mode):
 R=np.random.default_rng(84415+mode*411);u=R.uniform;pick=R.choice
 parts={};count=0
 wet=mode==2
 A=np.asarray(Image.open('base.png').convert('RGBA'))[:,:,3]
 def add(name,p,uv,c,f=None):
  if f is None:f=grid(*p.shape[:2])
  c=np.clip(np.broadcast_to(c,p.shape).reshape(-1,3),.004,1)
  parts.setdefault(name,[]).append((p.reshape(-1,3),uv.reshape(-1,2),c,f))
 # A millimetre height field catches the next leaf on top of the last layer.
 floor=np.zeros((1024,1024),'f')
 def sample(p):
  if p.ndim==1:return sample(p[None,:])[0]
  return map_coordinates(floor,[(p[...,0]*1000+512),(p[...,1]*1000+512)],order=1,mode='nearest')
 def imprint(p,uv=None,step=4):
  n,m=p.shape[:2]
  xi,yi=np.mgrid[0:n-1:complex((n-1)*step+1),0:m-1:complex((m-1)*step+1)]
  def val(a):return map_coordinates(a,[xi,yi],order=1)
  x,y,z=[val(p[:,:,j]) for j in range(3)]
  a=(x*1000+512).round().astype(int);b=(y*1000+512).round().astype(int)
  if uv is not None:
   mask=A[(val(uv[:,:,1])*len(A)).astype(int),(val(uv[:,:,0])*A.shape[1]).astype(int)]>0
   a,b,z=a[mask],b[mask],z[mask]
  lo=a.min()-2;hi=a.max()+3;l=b.min()-2;r=b.max()+3
  assert min(lo,l)>=0 and max(hi,r)<=1024
  local=np.zeros((hi-lo,r-l),'f')
  np.maximum.at(local,(a-lo,b-l),z)
  floor[lo:hi,l:r]=np.maximum(floor[lo:hi,l:r],maximum_filter(local,3))
 def stem(p,r,c,name='Cuong',sides=7,bark=False):
  t=unit(np.gradient(p,axis=0));a=unit(np.cross(t,[0,0,1.]));b=np.cross(t,a)
  v=np.linspace(0,2*pi,sides+1)[None,:]
  radius=np.broadcast_to(r,(len(p),))[:,None]
  if bark:radius=radius*(1+.085*sin(6*v+u(0,4))+.045*R.normal(size=(len(p),sides+1)));radius[:,-1]=radius[:,0]
  ring=p[:,None,:]+radius[:,:,None]*(a[:,None,:]*cos(v)[:,:,None]+b[:,None,:]*sin(v)[:,:,None])
  tex=coords(13,*np.meshgrid(np.linspace(-.93,.93,sides+1),np.linspace(.02,.98,len(p))))
  # Reversed winding for the outside of a tube. Close both ends.
  f=grid(*ring.shape[:2])[:,::-1]
  cap=np.array([[0,i+1,i] for i in range(1,sides-1)])
  f=np.concatenate((f,cap,cap[:,::-1]+(len(p)-1)*(sides+1)))
  add(name,ring,tex,c,f)
  return ring
 def soil():
  v,t=np.meshgrid(np.linspace(0,2*pi,204),np.linspace(.001,1,48))
  r=t*(1+.094*sin(3*v-.9)+.036*sin(8*v)+.029*sin(15*v+.67)+.018*sin(37*v))
  x=.28*r*cos(v);y=.184*r*sin(v)
  rough=R.normal(0,.00145,t.shape);rough[:,-1]=rough[:,0]
  z=(.022+.004*sin(37*x+15*y)+.004*cos(45*y)+rough)*np.minimum(1,(1.001-t)*4.8)**.65
  z[0,:]=.026;z[-1,:]=.00012
  p=stack([x,y,z],2)
  uv=coords(14,x/.34,.5+y/.46)
  f=grid(*t.shape)
  edge=(np.arange(203)+(len(t)-1)*204)
  f=np.concatenate([f,stack([edge,edge*0+p.size//3,edge+1],1)])
  add('Mun',np.vstack([p.reshape(-1,3),[0,0,0]]),np.vstack([uv.reshape(-1,2),coords(14,0,.5)]),lin('61432d'),f)
  imprint(p,step=7)
  for _ in range(250):
   a=u(0,2*pi);r=np.sqrt(u(.01,1.26));x=.268*r*cos(a);y=.176*r*sin(a)
   d=u(.001,.0062);z=max(d*.62,float(sample(np.array([x,y]))))
   v,t=np.meshgrid(np.linspace(0,2*pi,8),np.linspace(.06,pi-.06,5))
   p=stack([x+d*sin(t)*cos(v),y+.82*d*sin(t)*sin(v),z-.61*d*cos(t)],2)
   add('Mun',p,coords(14,cos(v)*.17,.5+.3*cos(t)),lin(pick(['72553d','503b2c','9d7552','644836'])),grid(*v.shape)[:,::-1])
  # Loose humus granules sit on the actual uneven surface.
  gen=np.random.default_rng(3912)
  for _ in range(1550):
   a=gen.uniform(0,2*pi);r=np.sqrt(gen.uniform(.001,1.12))
   x=.276*r*cos(a);y=.182*r*sin(a);z=sample(np.array([x,y]))
   if z<.002:continue
   radii=gen.uniform(.0005,.00345)*gen.uniform(.55,1.35,3)
   points=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1],[0,0,-1]])*radii+[x,y,z-.00047]
   faces=np.array([[i,(i+1)%4,4] for i in range(4)]+[[(i+1)%4,i,5] for i in range(4)])
   add('Mun',points,coords(14,np.linspace(-.7,.7,6),np.ones(6)*gen.uniform(.09,.9)),lin(gen.choice(['8a5b37','63462c','98623e','63391f','b38a58','674c2d'])),faces)
 if mode==4:soil()
 colors=[['d1863d','a96029','be793d','bc6936','ad6d36','824723','a58c3d','d5a257','845432','895029','a36a3b','ae5830'],['aa4c20','8d4b2a','bb7329','d99c40','964931','985129','ba822c','92502a','844321','cca152','6f4323','9c762d','74502e'],['713716','754526','96491f','59421c','695128','717229','88862b','40511d','ada233','9d5416','5b351e'],['c69b61','bd8949','d2ab70','90613a','9c6c41','d8bc84','d0aa67','835028'],['7d4927','b17635','7c512c','654121','965a2e','724125','b99053','62331d','896334','777029']][mode]
 def drop(p,r,normal,dropColor):
  a=unit(np.cross(normal,[1,0,0]));b=np.cross(normal,a)
  theta,t=np.meshgrid(np.linspace(0,2*pi,11),np.linspace(.016,2.26,7))
  q=p+r*(sin(t)[:,:,None]*(cos(theta)[:,:,None]*a+sin(theta)[:,:,None]*b)+(.34+.66*cos(t))[:,:,None]*normal)
  add('Suong',q,coords(13,theta*0,.5+theta*0),dropColor)
 def leaf(cx,cy,L,ang,tile,hero=False):
  nonlocal count
  count+=1
  family=R.integers(5)
  W=L*[.47,.33,.53,.275,.397][family]*u(.81,1.14)
  s,t=np.meshgrid(np.linspace(-1,1,19),np.linspace(0,1,39))
  ph=u(0,2*pi)
  shape=(np.maximum(.0002,sin(pi*t))**[.63,.81,.53,.73,.68][family])*(1+u(-.78,.49)*(t-.5))
  shape=shape*(1-.31*np.clip((t-.79)*4.8,0,1))
  width=.5*W*(.012+.988*shape)
  edge=1+(.022*sin(19*t+ph+s)+.023*sin(63*t+ph+s*3)+.021*R.normal(size=t.shape))*abs(s)**3
  flat=s*width*edge
  twist=u(-.38,.38);bend=u(-.14,.14);lean=u(-.056,.056)
  curl=u(.27,1.45)*(.31 if wet else .68 if mode==3 else 1)
  if mode in (0,1) and u()<.17:curl=u(1.6,2.48)
  k=curl*(1+.34*cos(6*t+ph)+.29*s)
  roll=k*s
  y=flat*np.sinc(roll/pi)+L*bend*sin(pi*t)+L*.013*sin(t*8)
  tip=u(-.025,.096) if not wet else u(-.01,.019)
  arc=u(-.061,.043)*(.28 if wet else 1)
  x=(t-.5)*L+flat*(twist*(t-.5)+.037*sin(ph+9*t))-.75*L*max(0,tip)*np.clip((t-.86)/.14,0,1)**2
  z=width*(1-cos(roll))/k+abs(flat)*.115
  z+=flat*(twist*sin(4*t+ph)+.084*sin(12*t+ph))+.046*width*abs(s)**2*sin(36*t+ph+s)
  z+=L*(arc*sin(pi*t)+lean*(t-.5)+tip*np.clip((t-.79)/.21,0,1)**2)
  z+=.0013*sin(65*t-abs(s)*6+ph)*shape*(1-.41*abs(s))
  z*=.49 if wet else 1
  p=stack([cx+x*cos(ang)-y*sin(ang),cy+x*sin(ang)+y*cos(ang),z],2)
  uv=coords(tile,s,t)
  ground=sample(p)
  # A long central rib resists bending more than the sides.
  req=ground-z
  lift=gaussian_filter(maximum_filter(req,(9,7)),(3.6,2.4))
  lift=.26*lift.max()+.74*lift
  new=z+lift
  for _ in range(3):new+=gaussian_filter(maximum_filter(np.maximum(0,ground-new),(4,3)),(1.35,1.1))
  new+=np.max(ground-new)+.00024
  p[:,:,2]=new
  c=lin(pick(colors))
  if mode==3 and tile>=9:c=lin(pick(['ebc98e','c79459','e8b572','c49963']))
  grad=(.87+.24*t+.11*s+.09*sin(8*t+s*2+ph))[:,:,None]
  color=c*grad
  add('Phien',p,uv,color)
  imprint(p,uv,5)
  mid=p[:,9,:].copy()
  r=L*u(.0045,.0067)
  ribs=lin('d5a863' if not wet else 'ae7b36')*.55+c*.59
  stem(mid,r*np.linspace(.89,.084,len(mid)),ribs)
  if tile>=8:
   # Vein ribs follow the same layout as the alpha map and remain visible edge-on.
   for side,pos,slope,jj in pattern(tile,True):
    if pos<.04 or pos>.94:continue
    v=np.linspace(0,.935,14)
    t0=pos+slope*(v+.35*v**3)+.011*sin(v*4+jj)
    ok=(t0<.988)
    q=np.stack([map_coordinates(p[:,:,h],[38*t0[ok],9+9*side*v[ok]],order=1) for h in range(3)],axis=1)
    if len(q)>3:
     stem(q,L*(.0017 if mode==3 else .00112)*np.linspace(.99,.19,len(q)),ribs*.78,'Gan',5)
  d=unit(mid[0]-mid[2]);d[2]=0
  a=np.linspace(0,1,10)
  stalk=mid[0]+(a*L*u(.09,.25))[:,None]*d
  stalk[:,:2]+=np.outer(a**2*L*u(-.036,.036),[-d[1],d[0]])
  stalk[:,2]=np.maximum((1-a)*mid[0,2]+a*(sample(stalk[-1])+r)+.0012*sin(pi*a),sample(stalk)+.61*r)
  stalk[0]=mid[0]
  stem(stalk,r*(1+.28*a**7),ribs*.71)
  if wet:
   for _ in range(R.integers(4,14)):
    i=R.integers(6,33);j=R.integers(3,16);q=p[i,j]
    if A[int(uv[i,j,1]*len(A)),int(uv[i,j,0]*A.shape[1])]<128:continue
    N=unit(np.cross(p[i+1,j]-p[i-1,j],p[i,j+1]-p[i,j-1]))
    drop(q,u(.00031,.00205),N,c*.44)
 def twig(cx,cy,L,ang,r):
  t=np.linspace(0,1,34)
  a=(t-.5)*L;b=L*(.047*sin(5*t)+.017*sin(13*t)+.007*sin(29*t))
  p=stack([cx+a*cos(ang)-b*sin(ang),cy+a*sin(ang)+b*cos(ang),t*0],1)
  v=r*(1-.6*t+.085*cos(t*25))
  p[:,2]=gaussian_filter(maximum_filter(sample(p)+v,8),3)
  p[:,2]+=max(sample(p)+v-p[:,2])-.0006
  c=lin(pick(['674732','563822','7a5231','483120']))
  ring=stem(p,v,c,'Canh',12,True)
  imprint(ring,step=7)
  for m in (10,19,26):
   a=ang+pick([-1,1])*u(.41,1.16);T=np.linspace(0,1,11)
   q=p[m]+np.outer(L*T*u(.084,.36),[cos(a),sin(a),u(.03,.26)])
   q[:,0]+=.003*sin(6*T)
   q[1:,2]=np.maximum(q[1:,2],sample(q[1:])+.001)
   ring=stem(q,v[m]*np.linspace(.65,.2,len(q)),c,'Canh',8,True)
   imprint(ring)
 def fragments(n):
  for _ in range(n):
   a=u(0,pi*2);r=np.sqrt(u(0,1))
   cx,cy=.315*r*cos(a),.203*r*sin(a)
   L=u(.004,.034);b=u(0,pi*2)
   if u()<.16:
    T=np.linspace(-.5,.5,8);p=stack([cx+T*L*1.6*cos(b),cy+T*L*1.6*sin(b),T*0],1)
    p[:,2]=gaussian_filter(sample(p),1)+.0009+.0004*sin(9*T)
    p[:,2]+=np.max(sample(p)-p[:,2])+.00061
    stem(p,np.linspace(.0009,.00035,len(T)),lin(pick(colors))*.8,'Vun',5)
   else:
    s,t=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,6))
    y=L*s*u(.12,.34)*u(.4,1.1,s.shape)*(.38+.62*sin(pi*t));x=L*(t-.5)+y*.3
    z=L*(.07*s*s+.069*sin(t*4)+u(-.038,.036,x.shape))
    p=stack([cx+x*cos(b)-y*sin(b),cy+x*sin(b)+y*cos(b),z],2)
    p[:,:,2]+=np.max(sample(p)-z)+.00022
    add('Vun',p,coords(pick([0,1,2,3,6]),s*.71,(t+1)*.3),lin(pick(colors))*u(.48,.97))
 fragments([28,83,34,90,227][mode])
 centers=[]
 for i in range([11,63,25,16,33][mode]):
  if mode==4 and i in [4,17,29]:
   twig(*[(.01,.014,.49,.54,.009),(.012,-.031,.304,-.73,.006),(-.12,.05,.21,1.18,.004)][[4,17,29].index(i)])
  candidates=[]
  for _ in range(20):
   a=u(0,2*pi);r=np.sqrt(u(0,1))
   x=.257*r*cos(a);y=.156*r*sin(a)
   if mode==1:x=x*.95+.028*sin(y*24);y*=.95
   clearance=min([np.hypot(x-X,y-Y) for X,Y in centers] or [1])
   candidates.append((clearance*u(.83,1.3),x,y))
  _,x,y=max(candidates[:[19,3,8,13,5][mode]])
  centers.append((x,y))
  L=u(.092,.175) if mode!=4 else u(.065,.146)
  if i%7==1:L*=1.24
  if mode==1 and i<19:L*=1.23
  a=u(0,2*pi)
  tile=int(pick([[0,1,2,3,4,5,6,7],[0,1,2,3,4,5,6,7,8,12],[0,1,3,4,5,6,2],[7,8,9,10,11,12],[2,6,7,8,9,12]][mode]))
  if mode==3 and i%3==0:tile=10
  leaf(x,y,L,a,tile)
 return parts,count

def export(mode):
 parts,n=scene(mode)
 key='la-muc-'+keys[mode]
 g=dict(asset=dict(version='2.0',generator='Bách Nông Chí • Lá mục 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],images=[],textures=[],materials=[],extras=dict(form=key,title=names[mode],leaves=n))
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
 for i,name in enumerate(['base.png','normal.jpg','rough.jpg']):
  g['images'].append(dict(bufferView=block(Path(name).read_bytes()),mimeType='image/jpeg' if i else 'image/png',name=name.split('.')[0]))
  g['textures'].append(dict(source=i))
 allp=[]
 for i,(name,pieces) in enumerate(parts.items()):
  a,b,c,f=zip(*pieces)
  p=np.concatenate(a);uv=np.concatenate(b);colors=np.concatenate(c)
  F=np.concatenate([tri+o for tri,o in zip(f,np.cumsum([0]+list(map(len,a)))[:-1])])
  p=p[:,[0,2,1]]*[1,1,-1]
  low=p[:,1]<.0009
  p[low,1]=.0009*np.exp((p[low,1]-.0009)/.0009)-.00027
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
  handed=1 if name in ('Cuong','Canh','Mun','Gan') else -1
  attrs=dict(POSITION=arr(p),NORMAL=arr(N),TANGENT=arr(np.column_stack([T,np.full(len(T),handed)])),TEXCOORD_0=arr(uv),COLOR_0=arr(np.round(255*np.c_[colors,np.ones(len(colors))]),'b',True))
  g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=arr(F.ravel(),'s' if len(p)<65536 else 'i'),material=i)]))
  g['nodes'].append(dict(mesh=i,name=name));g['scenes'][0]['nodes'].append(i)
  rough=.13 if name=='Suong' else .44 if mode==2 else 1
  mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=rough))
  if name!='Suong':
   mat['pbrMetallicRoughness'].update(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2))
   mat.update(normalTexture=dict(index=1,scale=.91))
  if name in ('Phien','Vun'):mat.update(alphaMode='MASK',alphaCutoff=.5)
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
 if not Path('base.png').exists():bake(Path.cwd())
 for mode in list(map(int,sys.argv[1:])) or range(5):export(mode)
