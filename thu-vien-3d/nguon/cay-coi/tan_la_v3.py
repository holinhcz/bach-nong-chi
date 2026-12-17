"""Upgrade the original V2 / V2.1 GLBs. See TAN-LA-V3.md for inputs and checks."""
from pathlib import Path
from math import sin,cos,pi,tau
import struct,io,json,sys,random
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
Y=np.array([0.,1.,0.])
def length(d):return np.linalg.norm(d,axis=-1,keepdims=True)
def unit(d):return d/np.maximum(1.e-10,length(d))
def frame(d):
 u=unit(np.cross(d,np.where(abs(d[...,1:2])<.9,Y,[1,0,0])))
 return u,np.cross(d,u)
def read(p):
 buf=p.read_bytes();n=struct.unpack_from('<I',buf,12)[0]
 g=json.loads(buf[20:20+n]);data=buf[28+n:]
 def block(i):
  v=g['bufferViews'][i];j=v.get('byteOffset',0);return data[j:j+v['byteLength']]
 def get(i):
  a=g['accessors'][i]
  return np.frombuffer(block(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1).copy()
 meshes={}
 for m in g['meshes']:
  p=m['primitives'][0]
  meshes[m['name']]=({k:get(i) for k,i in p['attributes'].items()},get(p['indices']).reshape(-1,3))
 im=Image.open(io.BytesIO(block(g['images'][0]['bufferView']))).convert('RGBA')
 return g,meshes,im
def write(out,g,M,im):
 data=bytearray();g['bufferViews']=[];g['accessors']=[]
 def block(blob):
  data.extend(bytes(-len(data)%4))
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)))
  data.extend(blob);return len(g['bufferViews'])-1
 b=io.BytesIO();im.save(b,format='PNG');g['images'][0]['bufferView']=block(b.getvalue())
 def acc(a,k):
  a=np.asarray(a);n=a.shape[-1];typ='SCALAR' if n==1 else 'VEC'+str(n)
  if k=='index':dt,ct=('<u4',5125) if a.max()>65535 else ('<u2',5123)
  elif k=='COLOR_0':dt,ct='u1',5121;a=np.clip(a,0,255).round()
  else:dt,ct='<f4',5126
  a=np.ascontiguousarray(a,dtype=dt).reshape(-1,n)
  assert np.isfinite(a).all()
  z=dict(bufferView=block(a.tobytes()),count=len(a),componentType=ct,type=typ)
  if k=='POSITION':z.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  if ct==5121:z['normalized']=True
  g['accessors'].append(z);return len(g['accessors'])-1
 for name,(a,f) in M.items():
  assert len(set(len(v) for v in a.values()))==1 and f.max()<len(a['POSITION']) and f.min()>=0
  if name=='Blossoms':
   i=len(g['meshes']);j=len(g['materials'])
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.72)))
   g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append(dict(name=name,mesh=i))
   g['meshes'].append(dict(name=name,primitives=[dict(material=j)]))
  p=next(m for m in g['meshes'] if m['name']==name)['primitives'][0]
  p.update(attributes={k:acc(v,k) for k,v in a.items()},indices=acc(f.reshape(-1,1),'index'))
 data.extend(bytes(-len(data)%4));g['buffers']=[dict(byteLength=len(data))]
 head=json.dumps(g,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
 assert len(data)+len(head)<95*1024**2
 out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(head)+len(data)+28,len(head),b'JSON')+head+struct.pack('<I4s',len(data),b'BIN\x00')+data)
 print(out.name,round(out.stat().st_size/1e6,1),'MB',sum(len(f) for a,f in M.values()),'triangles',flush=True)
def repeat_faces(f,n,stride):
 return (np.array(f)[None]+np.arange(n)[:,None,None]*stride).reshape(-1,3)
def mesh(p,n,c,f,uv=None):
 pts=p.reshape(-1,3)
 a=dict(POSITION=pts,NORMAL=unit(n.reshape(-1,3)),COLOR_0=np.c_[c.reshape(-1,3),np.full(len(pts),255)])
 if uv is not None:a['TEXCOORD_0']=uv.reshape(-1,2)
 return a,f
def combine(old,new):
 a,f=old;b,h=new
 return {k:np.vstack([v,b[k]]) for k,v in a.items()},np.vstack([f,h+len(a['POSITION'])])
def tubes(p,q,r,s,col,sides=5):
 d=unit(q-p);u,v=frame(d)
 angle=np.arange(sides)*tau/sides
 normal=u[:,None]*np.cos(angle)[None,:,None]+v[:,None]*np.sin(angle)[None,:,None]
 a=p[:,None]+normal*np.broadcast_to(r,(len(p),1))[:,None]
 b=q[:,None]+normal*np.broadcast_to(s,(len(p),1))[:,None]
 f=[]
 for j in range(sides):
  k=(j+1)%sides;f.extend([[j,k,j+sides],[k,k+sides,j+sides]])
 for j in range(1,sides-1):f.extend([[0,j+1,j],[sides,j+sides,j+sides+1]])
 n=np.concatenate([normal,normal],1)
 return mesh(np.concatenate([a,b],1),n,np.broadcast_to(col[:,None,:],n.shape)*np.repeat([.83,1.12],sides)[None,:,None],repeat_faces(f,len(p),2*sides))
# Procedural leaf plates. A margin remains outside the sampled rectangle on all sides.
def plate(kind,i):
 rng=random.Random(78271+i);R=rng.uniform
 w=512;h=1024
 img=Image.new('RGBA',(w,h),(217,217,217,0));draw=ImageDraw.Draw(img)
 def tone(k):
  c=int(min(255,max(0,k)));return c,c,c,255
 def line(a,b,n,c):draw.line((a,b),tone(c),n)
 def blade(a,b,ratio,k,large):
  dx=b[0]-a[0];dy=b[1]-a[1];bend=R(-.06,.06);skew=R(-.12,.12)
  def pos(t,z):
   y=(4*t*(1-t))**(.69 if large else .58)*(1.13-.32*t)*(1-.64*t**6)
   d=bend*sin(t*pi)+ratio*y*z*(1+skew*np.sign(z)+.013*sin(47*t+z*i)+.009*sin(97*t))
   return round(a[0]+dx*t-dy*d),round(a[1]+dy*t+dx*d)
  for sign in [-1,1]:
   outline=[]
   for j in range(101):
    t=j*.01;loss=0
    if i==3 and sign==1:loss=.21*np.exp(-((t-.37)/.023)**2)+.12*np.exp(-((t-.6)/.014)**2)
    outline.append(pos(t,sign*(1-loss)))
   draw.polygon(outline+[pos(j/36,0) for j in reversed(range(37))],tone(k+sign*8))
   draw.line(outline,tone(k+14),2 if large else 1)
   count=(9+i%3 if large else 6)
   for j in range(count):
    t=.078+.78*j/count+R(-.015,.015)
    def vein(z):return t+(.17-.087*t)*z+.041*z*z
    if large:
     for m in range(2,9):
      z=m*.092
      draw.line([pos(vein(z)+.06*v,sign*(z+.083*v+.017*sin(v*6))) for v in (0,.32,.74,1)],tone(k+R(6,19)),1)
    draw.line([pos(vein(z),sign*z) for z in (0,.24,.54,.72,.85,.926)],tone(k+32),3 if large else 1)
  for j in range(28):
   t=j/28;line(pos(t,0),pos(t+1/28,0),max(1,int((8 if large else 3)*(1-.82*t))),254)
 if kind=='tram':
  line((256,1016),(256,921),13,191)
  blade((256,959),(256+i*5-8,16),.224+R(-.018,.016),213,True)
 else:
  line((256,1017),(256,193),8,205)
  # Slightly displaced opposing leaflets on a tapering axis.
  count=5+(i%2)
  for j in range(count):
   for sign in [-1,1]:
    t=(j+.5)/count
    y=int(977-755*t+sign*R(13,37))
    x=int(256+sign*R(148,183)*(1-.21*t));dy=int(R(80,128)+49*t)
    line((256,y),(256+sign*29,y-23),5,196)
    blade((256+sign*13,y-10),(x,y-dy),R(.239,.295),R(198,220),False)
  blade((256,224),(256+R(-20,20),17),.26,218,False)
 ar=np.array(img);R=np.random.default_rng(671+i)
 fine=R.normal(size=(h,w));grain=gaussian_filter(fine,4)*39+fine*2.2
 ar[:,:,:3]=np.clip(ar[:,:,:3]+grain[:,:,None],0,255)
 return Image.fromarray(ar)
def atlas(im,kind,lod):
 if kind=='sao':
  if lod==2:return im
  a=np.array(im);v=a[:,:512,:3].astype(float)
  v=218+(v-222)*1.38
  a[:,:512,:3]=np.clip(v,0,255)
  return Image.fromarray(a)
 if not lod:
  im=im.resize((2048,2048),Image.Resampling.BILINEAR)
  for j in range(4):im.paste(plate(kind,j),(1024+512*(j%2),1024*(j//2)))
 else:
  d=ImageDraw.Draw(im)
  for j in range(4):
   x,y=640+256*(j%2),512*(j//2)
   d.line((x,y+506,x,y+(470 if lod==1 or kind=='tram' else 454)),(197,197,197,255),6)
 return im

def collared(T):
 # Open first ring of each V2 shoot lies in a plane through its parent.
 # Taper behind that ring, past the parent's centre line, to seal the socket.
 a,f=T;p=a['POSITION'];starts=np.unique(f[:,0])
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import connected_components
 x=f.ravel();y=np.roll(f,1,axis=1).ravel()
 _,lab=connected_components(csr_matrix((np.ones(len(x)),(x,y)),shape=(len(p),len(p))),directed=False)
 starts=np.unique(lab,return_index=True)[1]
 ix=starts[:,None]+np.arange(3)
 base=p[ix].mean(1);forward=unit(p[ix+3].mean(1)-base)
 tip=base-forward*length(p[starts]-base)*1.42
 new=np.arange(len(tip))+len(p)
 cap=np.stack([ix,np.roll(ix,1,1),np.tile(new[:,None],(1,3))],2).reshape(-1,3)
 a['POSITION']=np.vstack([p,tip]);a['NORMAL']=np.vstack([a['NORMAL'],-forward])
 a['COLOR_0']=np.vstack([a['COLOR_0'],a['COLOR_0'][starts]])
 return a,np.vstack([f,cap])
def infill(M,E,stem,lod):
 # Reconstruct centreline segments from the original shoot rings, then offset
 # each new axil along the segment and rotate around the local stem tangent.
 from scipy.sparse import csr_matrix
 from scipy.sparse.csgraph import connected_components
 A,f=M['Twigs'];P=A['POSITION'].astype(float)
 x=f.ravel();y=np.roll(f,1,axis=1).ravel()
 _,lab=connected_components(csr_matrix((np.ones(len(x)),(x,y)),shape=(len(P),len(P))),directed=False)
 starts=np.unique(lab,return_index=True)[1]
 w=2 if lod else 3
 starts=starts[np.bincount(lab)==(8 if lod else 13)]
 ax=P[starts[:,None]+np.arange(4*w)].reshape(-1,4,w,3).mean(2)
 a=ax[:,:-1].reshape(-1,3);d=np.diff(ax,axis=1).reshape(-1,3)
 m=3 if lod else 6
 roots=M['Petioles'][0]['POSITION'].reshape(-1,m,3)[:,:w].mean(1)
 ids=np.arange(len(roots))
 if stem=='sao-non':ids=ids[::2]
 elif stem=='sao-truong-thanh':ids=ids[ids%7!=2]
 start=roots[ids];idx=cKDTree(a+.5*d).query(start,k=32)[1]
 t=(((start[:,None]-a[idx])*d[idx]).sum(2)/(d[idx]**2).sum(2)).clip(0,1)
 nearest=length(start[:,None]-a[idx]-t[:,:,None]*d[idx])[:,:,0].argmin(1)
 seg=idx[np.arange(len(ids)),nearest];t=t[np.arange(len(ids)),nearest]
 assert length(start-a[seg]-t[:,None]*d[seg]).max()<.00001
 shifted=a[seg]+(t+np.where(t<.51,.164,-.159))[:,None]*d[seg]
 theta=(1.42+.326*np.sin(ids*18.32))[:,None,None]
 axis=unit(d[seg])[:,None]
 def rotate(Y):return Y*np.cos(theta)+np.cross(axis,Y)*np.sin(theta)+axis*(axis*Y).sum(2,keepdims=True)*(1-np.cos(theta))
 for name,k in [('Petioles',m),('Leaves',6 if lod else 12)]:
  A,F=M[name];B={}
  for key,v in A.items():
   values=v.reshape(len(roots),k,-1)[ids]
   if key=='POSITION':values=shifted[:,None]+rotate(values-start[:,None])*.969
   if key=='NORMAL':values=rotate(values)
   if key=='COLOR_0':values[:,:,:3]=np.clip(values[:,:,:3]*1.052,0,255)
   B[key]=values.reshape(-1,v.shape[1])
  faces=F[:len(F)//len(roots)]
  M[name]=combine((A,F),(B,repeat_faces(faces,len(ids),k)))
 E['individualLeaves']=len(roots)+len(ids)
def leaves(M,E,sp,lod,stem):
 L,F=M['Leaves'];p=L['POSITION'].astype(float);uv=L['TEXCOORD_0']
 if sp=='sao':
  if lod==2:return
  infill(M,E,stem,lod)
  L,F=M["Leaves"];p=L["POSITION"].astype(float)
  A,f=M['Petioles'];w=2 if lod else 3
  stalk=A['POSITION'].astype(float).reshape(-1,3 if lod else 6,3)
  base=stalk[:,:w].mean(1);tip=stalk[:,w:].mean(1)
  # Keep uneven phyllotaxy, reduce petiole length and the inflated tactical blades.
  factor={'sao-non':.80,'sao-truong-thanh':.705,'sao-co-thu':.667}[stem]
  end=base+(tip-base)*.78
  blade=p.reshape(len(base),-1,3)
  blade=end[:,None]+(blade-tip[:,None])*factor
  L['POSITION']=blade.reshape(-1,3)
  if lod:
   stalk[:,-1]=end;A['POSITION']=stalk.reshape(-1,3)
  else:
   M['Twigs']=collared(M['Twigs'])
   radius=length(stalk[:,0]-base)*.83
   M['Petioles']=tubes(base-unit(tip-base)*radius*.8,end,radius,radius*.59,A['COLOR_0'][::6,:3],5)
   inspect(E,blade,L['NORMAL'].reshape(len(base),-1,3),base,sp,1,12,16)
  return
 if not lod:
  pet=M['Petioles'][0];stalk=pet['POSITION'].reshape(-1,4,3).astype(float)
  base=stalk[:,:2].mean(1);tip=stalk[:,2:].mean(1)
  radius=length(stalk[:,0]-base)*(.71 if sp=='lim' else .94)
  M['Petioles']=tubes(base-unit(tip-base)*radius*.42,tip+unit(tip-base)*radius*.24,radius,radius*.39,pet['COLOR_0'][::4,:3],5)
  counts=np.full(len(base),6) if sp=='lim' else np.array(E['leafletCounts'])
  if sp=='lim':
   t=np.tile([.188,.212,.458,.482,.728,.752],len(base))/.758
  else:
   times={n:np.array([.155+.444*j/((n-1)//2-1)+s*.007 for j in range((n-1)//2) for s in (-1,1)]+[.69])/.69 for n in (5,7,9)}
   t=np.concatenate([times[n] for n in counts])
  origins=np.repeat(base,counts,0)+np.repeat(tip-base,counts,0)*t[:,None]
 stride=4 if lod else 6
 V=p.reshape(-1,stride,3);n=len(V)
 start=V[:,:2].mean(1);delta=V[:,-2:].mean(1)-start
 if not lod:start=origins
 s=(V[:,1]-V[:,0])*.5
 normal=unit(np.cross(delta,s))
 up=L['NORMAL'][::stride].astype(float)
 normal*=np.where((up*normal).sum(1,keepdims=True)<0,-1,1)
 color=L['COLOR_0'].reshape(n,stride,4)[:,:,:3].mean(1)
 row=3 if lod==1 else (2 if lod==2 else (6 if sp=='lim' else 5))
 col=3 if lod!=2 else 2
 rng=np.random.default_rng(472);tipRoll=rng.uniform(-.44,.44,(n,1))
 arch=rng.uniform(.037,.116,(n,1)) if lod!=2 else rng.uniform(-.016,.016,(n,1))
 fold=rng.uniform(.10,.36,(n,1))
 pts=[];normals=[];colors=[];tex=[];f=[]
 origin=uv[::stride].copy()
 for j,q in enumerate(np.linspace(0,1,row)):
  mid=start+q*delta+normal*(arch*length(delta)*(4*q*(1-q)))
  angle=tipRoll*(q-.33)
  for k,u in enumerate(np.linspace(-1,1,col)):
   # Independent torsion and sag at each pinna station, zero offset on the rachis.
   flex=rng.uniform(-.13,.14,(n,1)) if sp=='lim' and not lod else 0.
   drop=(angle*u-(fold+flex)*abs(u)) if lod!=2 else angle*u*.56
   pts.append(mid+s*u+normal*length(s)*drop)
   normals.append(unit(.65*normal+.35*up-unit(s)*(angle-u*(fold+flex))+unit(delta)*(q-.5)*.42))
   colors.append(color*(.86+.19*q+.038*(1-abs(u)))*rng.uniform(.961,1.041,(n,1)))
   # Do not sample the neighbouring atlas tile. Clamp the UV root inside the painted stem.
   tex.append(origin+[.125+u*(.121 if lod else .123),-(.012 if lod else .009)-q*(.479 if lod else .486)])
   if j and k:
    z=j*col+k;f.extend([[z-col-1,z-col,z-1],[z-1,z-col,z]])
 pts=np.stack(pts,1);normals=np.stack(normals,1)
 M['Leaves']=mesh(pts,normals,np.stack(colors,1),repeat_faces(f,n,row*col),np.stack(tex,1))
 if not lod:
  assert np.max(length(pts[:,1]-origins))<1.e-7
  inspect(E,pts,normals,base,sp,counts,len(f),16)
def inspect(E,pts,normals,base,sp,counts,faces,petfaces):
 # Store contiguous index ranges for the real leaf, including its petiole.
 counts=np.broadcast_to(counts,(len(base),)).astype(int)
 first=np.cumsum(counts)-counts
 i=np.argmax(base[:,2]-.04*base[:,1]+.22*abs(normals[first,1,2]))
 j=first[i];k=j+counts[i]
 v=np.vstack([pts[j:k].reshape(-1,3),base[i]])
 eye=unit(normals[j:k].mean((0,1)))
 if eye[2]<0:eye=-eye
 E['leafStudy']=dict(ranges=dict(Leaves=[int(j*faces*3),int((k-j)*faces*3)],Petioles=[int(i*petfaces*3),int(petfaces*3)]),point=[*((v.min(0)+v.max(0))*.5),float(np.ptp(v,axis=0).max()*1.07)],az=float(np.arctan2(eye[0],eye[2])),el=float(np.arcsin(eye[1])))


def blossom(M,E,sp,stem):
 # Inflorescences are tied to existing leaf axils, in metres, with no camera scaling.
 if stem=='sao-non':return
 A=M['Petioles'][0]
 origins=A['POSITION'].reshape(-1,10,3)[:,:5].mean(1)
 rng=random.Random(616);r=rng.uniform
 order=np.argsort(-(length(origins[:,[0,2]])[:,0]+origins[:,1]*.06))
 chosen=[np.argmax(origins[:,2]-.13*origins[:,1])]
 for i in order:
  if np.min(length(origins[chosen]-origins[i]))>({'lim':2.5,'tram':.68,'sao':1.4}[sp]):chosen.append(i)
  if len(chosen)>=dict(lim=32,tram=26,sao=28)[sp]:break
 pos=[];norm=[];col=[];faces=[]
 def ring(p,d,radius,c,shift=0,n=5):
  a,b=frame(d);ids=[]
  for j in range(n):
   ang=j*tau/n+shift;v=a*cos(ang)+b*sin(ang)
   ids.append(len(pos));pos.append(p+radius*v);norm.append(v+.12*d);col.append(c)
  return ids
 def skin(x,y):
  for j in range(len(x)):
   k=(j+1)%len(x)
   faces.extend([[x[j],x[k],y[k]],[x[j],y[k],y[j]]])
 def branch(p,q,w,t,c):
  d=unit(q-p);skin(ring(p,d,w,np.array(c)*.72,n=4),ring(q,d,t,c,n=4))
 def bead(p,d,s,c):
  a=ring(p-d*.41*s,d,s*.27,np.array(c)*.6);b=ring(p+d*.28*s,d,s*.72,c)
  e=ring(p+d*.94*s,d,s*.32,np.minimum(np.array(c)*1.19,255))
  skin(a,b);skin(b,e);faces.extend([[e[0],e[j],e[j+1]] for j in range(1,4)])
 def floret(p,d,sz,bud):
  a,b=frame(d)
  bead(p,d,sz*.45,[94,104,19])
  if bud:
   bead(p+.32*d*sz,d,.73*sz,[175,169,66]);return
  petals=3 if sp=='tram' else 5
  phase=r(0,6.28);cream=np.array([246,200,83] if sp=='lim' else [248,232,184] if sp=='tram' else [246,239,212])
  for j in range(petals):
   ang=phase+j*tau/petals
   u=a*cos(ang)+b*sin(ang);v=np.cross(d,u)
   offset=len(pos);s=sz*r(.88,1.1)
   for t,spread,w,lift in [(0,.045,.08,.08),(.56,.49,.39,.45),(1,.91,.21,.49)]:
    twist=t**2*(.48 if sp=='sao' else .14)
    for sign in (-1,1):
     pos.append(p+s*(spread*u+(twist+sign*w)*v+d*(lift+twist*sign*.22)))
     norm.append(unit(d-(.83-t)*u+sign*.22*v))
     col.append(cream*(.65+.36*t)*(1+.05*sign))
   faces.extend((offset+np.array([[0,2,1],[1,2,3],[2,4,3],[3,4,5]])).tolist())
  bead(p+d*sz*.56,d,.41*sz,[237,132,14])
 for h,i in enumerate(chosen):
  root=origins[i];out=unit(root*[1.,0.,1.])
  if h==0:out=unit(out+[0,0,1.7])
  H=dict(lim=.254,tram=.189,sao=.162)[sp]*r(.9,1.1)
  axis=unit(out+Y*(r(.47,1.3) if sp!='sao' else r(-1.4,-.43)))
  u,v=frame(axis);green=[67,74,15]
  branch(root,root+axis*H,.0024,.00085,green)
  for j in range(3 if sp=='lim' else 7):
   p=root+axis*H*(.18+j*(.245 if sp=='lim' else .116))
   side=u*cos(2.4*j)+v*sin(2.4*j)
   d=unit(side*.93+axis*(1.03 if sp=='lim' else .53))
   q=p+d*H*((.82-.15*j) if sp=='lim' else (.46-.04*j))
   if sp=='lim' and j==2:q=root+axis*H;d=axis
   else:branch(p,q,.0014,.00071,green)
   a,b=frame(d)
   count=29 if sp=='lim' else 4
   for k in range(count):
    t=.18+.82*k/(count-1);origin=p+t*(q-p)
    radial=a*cos(2.4*k)+b*sin(2.4*k)
    f=unit(radial+d*(.35+t*.31))
    size=dict(lim=.0051,tram=.0067,sao=.0054)[sp]*r(.84,1.23)
    end=origin+f*size*(.83 if sp=='lim' else 1.75)
    branch(origin,end,.00082,.00053,green)
    floret(end,f,size,r(0,1)<(.44 if t>.79 else .105))
  if h==0:
   pts=np.asarray(pos);center=(pts.min(0)+pts.max(0))*.5
   E['flowerStudy']=dict(point=[*center,float(np.ptp(pts,axis=0).max()*1.13)],ranges={'Blossoms':[0,len(faces)*3]},az=.34,el=.17)
 E['panicles']=len(chosen)
 M['Blossoms']=mesh(np.asarray(pos),np.asarray(norm),np.asarray(col),np.asarray(faces))
def build(path,folder):
 sp=path.name.split('-')[0];stem=path.stem.split('-lod')[0];lod=int(path.stem[-1]) if '-lod' in path.stem else 0
 g,M,im=read(path);E=g['extras']
 assert 'foliageVersion' not in E
 if sp=='lim' and lod==2:
  # Keep three staggered compound leaves per shoot instead of one oversized spray.
  _,medium,im=read(path.with_name(stem+'-lod1.glb'))
  M['Twigs']=medium['Twigs']
  a,_=medium['Leaves']
  mask=np.arange(len(a['POSITION'])//4)%5
  ids=np.flatnonzero((mask==0)|(mask==2)|(mask==4))
  a={k:v.reshape(-1,4,v.shape[1])[ids].reshape(-1,v.shape[1]) for k,v in a.items()}
  V=a['POSITION'].reshape(-1,4,3)
  V+=(V-V[:,:2].mean(1,keepdims=True))*.082
  M['Leaves']=a,repeat_faces([[0,1,2],[2,1,3]],len(ids),4)
 leaves(M,E,sp,lod,stem)
 if not lod:blossom(M,E,sp,stem)
 E['foliageVersion']=3
 write(folder/path.name,g,M,atlas(im,sp,lod))
if __name__=='__main__':
 for path in sys.argv[2:]:build(Path(path),Path(sys.argv[1]))
