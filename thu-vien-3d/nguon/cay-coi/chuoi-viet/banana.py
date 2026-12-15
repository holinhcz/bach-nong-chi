"""Musa. Metres, z up. python3 banana.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(5) or lod not in range(3):raise SystemExit('python banana.py [0..4] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['chuoi-non','chuoi-truong-thanh','chuoi-tro-hoa','chuoi-triu-buong','chuoi-moc-bui']
stem=ids[var];dry=False
groups=defaultdict(list)
uvs=defaultdict(list)
rng=random.Random(63)
R=rng.uniform;pick=rng.choice;seed=rng.seed
def rgb(x):return np.array([x>>16,(x>>8)&255,x&255],float)
def pt(x,y,z):return np.array([x,y,z],float)
def unit(a):return a/max(np.linalg.norm(a),1e-10)
def norm(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def vec(t):return pt(cos(t),sin(t),0)
Z=pt(0,0,1);X=pt(1,0,0);Y=pt(0,1,0)
def emit(name,V,F,C,N=None,UV=None):
 V=np.array(V).reshape(-1,3);F=np.array(F,int).reshape(-1,3)
 if name in ('Trunk','Sheaths','Leaves') and lod==0:
  if UV is None:UV=np.stack([0.72+.17*np.sin(V[:,0]*12+V[:,1]*8),V[:,2]*.61],1)
  uvs[name].append(np.asarray(UV).reshape(len(V),2))
 if N is None:
  a,b,c=V[F].transpose(1,0,2)
  n=np.cross(b-a,c-a)
  N=np.zeros_like(V,dtype=float)
  for j in range(3):np.add.at(N,F[:,j],n)
  N=norm(N)
 groups[name].append((V,F,np.broadcast_to(C,V.shape),np.asarray(N).reshape(-1,3)))
def rings(r,n):
 k=np.arange((r-1)*n);l=k-k%n+(k+1)%n
 return np.stack((k,l,l+n,k,l+n,k+n),1).reshape(-1,3)
def rod(name,P,r,c,n=5):
 P=np.array(P);W=norm(np.gradient(P,axis=0));a=Y if abs(W[0,1])<.84 else X
 U=[]
 for tangent in W:
  a=unit(a-tangent*tangent.dot(a));U.append(a)
 U=np.array(U);V=np.cross(W,U)
 angle=np.arange(n)*tau/n
 normal=U[:,None,:]*np.cos(angle)[None,:,None]+V[:,None,:]*np.sin(angle)[None,:,None]
 v=P[:,None,:]+normal*np.asarray(r)[:,None,None]
 emit(name,v,rings(len(P),n),c,normal)
def mix(a,b,t):return a*(1-t)+b*t
def quilt(r,n):
 off=np.arange((r-1)*n)
 off=off[off%n<n-1]
 return np.stack([off,off+1,off+n,off+1,off+n+1,off+n],1).reshape(-1,3)
def smooth(a):
 a=max(0,min(1,a))
 return a*a*(3-2*a)
def steps(n):return np.linspace(0,1,n)
def quality(a,b,c):return (a,b,c)[lod]
def surface(name,rows,cols,fn,reverse=False):
 P,C,U=zip(*(fn(i,j) for i in rows for j in cols))
 f=quilt(len(rows),len(cols))
 emit(name,P,f[:,::-1] if reverse else f,C,UV=U)
def caprod(name,path,radii,tint,n):
 # End faces at the broken pedicels and rounded fruit tips.
 rod(name,path,radii,tint,n)
 p=np.array(path);t=unit(p[-1]-p[-2])
 a=groups[name][-1][0][-n:]
 f=[[i,(i+1)%n,n] for i in range(n)]
 emit(name,np.vstack([a,p[-1]]),f,tint,np.tile(t,(n+1,1)))
def plant(base,H,scale,lean,num,phase,mode,serial):
 # Every plant and leaf has an independent seed so the three LODs share a silhouette.
 initial=199+var*1083+serial*227
 seed(initial)
 young=H<1.7
 small=H<.8
 radius=.187*scale
 def core(t):return base+Z*(H*t)+lean*max(t,0)**1.78
 def size(t):return radius*(1.025-.43*t+.37*exp(-t*14)+.049*sin(t*8.3))
 crown=core(1)
 n=quality(34,19,10)
 def stem_point(t,x):
  a=x*tau
  p=core(t)+vec(a)*size(t)*(1+.026*sin(7*a+4*t)+.01*sin(17*a-t))
  c=mix(rgb(0x735032),rgb(0xADBD58),smooth(t*1.31))*(.81+.12*cos(a*11+t*6)+.075*cos(4*a))
  return p,c,(.64+.344*x,t*1.68)
 surface('Trunk',steps(quality(22,11,6)),steps(n+1),stem_point)
 # Overlapping sheath margins and ragged old leaves curl away at the foot.
 for k in range(11):
  seed(initial+k*19+34)
  a=k*2.4+phase
  t0=0 if k<7 else R(.19,.48)
  h=(.29+.081*k)*R(.83,1.03)
  width=R(.7,1.11)
  peel=R(.027,.09) if k<6 else .025
  def sheath(q,w):
   t=mix(t0,h,q)-(.048*w*w+.021*w)*q**5
   ang=a+.29*t+.106*sin(t*3+a)+w*width*(.985-.68*q**4)
   off=(.028+.024*cos(w*pi*.87)+.018*cos(ang*10+4*t)+peel*q**7+.014*k/10)
   p=core(t)+vec(ang)*size(t)*(1.03+off)
   tint=mix(rgb(0x865235),rgb(0x9BA947),smooth(1.45*t+.055*k-.23))
   tint=mix(tint,rgb(0xD29A54),(.25+.55*(k<6))*abs(w)**7)
   c=tint*(.82+.17*cos(5*w+.38)+.075*cos(13*w+3*t)+.087*sin(a))
   if young:c=mix(c,rgb(0x91AE48),.44+.26*t)
   return p,c,(.8+.148*w,1.73*t+.34*k)
  surface('Sheaths',steps(quality(20,9,4)),np.linspace(-1,1,quality(15,7,4)),sheath)
 for k in range(1 if small else 3 if young else quality(5,3,1)):
  seed(initial+62+k)
  a=phase+2.4*k
  z=H*R(.24,.47) if small else H*R(.35,.84)
  r=R(.053,.108)*scale if young else R(.098,.206)*scale
  span=R(.21,.46)
  end=max(.025,z-H*R(.23,.48))
  def dryskin(t,w):
   theta=a+.24*sin(5*t+a)+w*span*(1-.75*t*t)
   h=max(.004,mix(z,end,t)+.017*scale*w*sin(12*t+w)+.056*t**6*scale*sin(9*w+k))
   p=core(h/H)+vec(theta)*(size(h/H)*(.923+.16*sin(3*t)) +r*(.83*sin(2.59*t)+.46*t)+scale*.008*t*sin(8*w+3*t))
   return p,mix(rgb(0x785037),rgb(0xC08A4C),.51+.36*sin(12*w+2*t)+.12*t),(.77+.121*w,t)
  surface('Sheaths',steps(quality(16,8,4)),np.linspace(-1,1,quality(10,5,3)),dryskin)
 # Each rachis is sampled from the same arc as its two blade halves.
 for i in range(num):
  seed(initial+127*i+191)
  youth=i/(num-1)
  angle=phase+i*2.39996+R(-.145,.145)
  if mode and abs((angle+.67+pi)%tau-pi)<.41 and youth<.6:angle+=.75
  D=vec(angle);B=vec(angle+pi/2)
  if small and i==0:angle-=1.21
  lift=R(-.085,.085)+.105+1.31*youth**1.17+(.39 if small else .206 if young else 0)
  bend=(1.92-1.06*youth**1.6)*R(.87,1.11)
  length=scale*R(2.45,2.86)*(1-.22*(2*youth-1)**2)
  stalk=R(.39,.72)*scale
  width=R(.39,.513)*scale*(1-.21*youth)*(.91 if young else 1)
  twist=R(-.57,.57);swivel=R(-.19,.19)
  start=.836+.15*youth
  foot=core(start)
  root=foot+D*size(start)*.739
  p0=root+D*stalk*(.79*cos(lift)+.155)+Z*stalk*(.54+.55*sin(lift))
  def point(t):
   a=lift-bend*t
   return p0+length/bend*(D*(sin(lift)-sin(a))+Z*(cos(a)-cos(lift)))+B*length*swivel*t**2
  def joint(t):
   return root*(1-t)**2+2*t*(1-t)*(root+D*.062*scale+Z*.334*scale)+p0*t*t
  path=[foot]+[joint(t) for t in steps(quality(9,6,3))]+[point(t) for t in steps(quality(55,26,11))[1:]]
  rr=[.072]+list(np.linspace(.07,.033,quality(9,6,3)))+list(np.linspace(.033,.003,quality(55,26,11))[1:])
  rib=mix(rgb(0x94A246),rgb(0xD2DD72),youth)
  rod('Ribs',path,np.array(rr)*scale,rib,quality(11,6,4))
  if not lod:
   # Two raised lips on the petiole.
   for direction in [-1,1]:
    rod('Ribs',[joint(t)+direction*B*scale*(.057-.029*t)+Z*.022*scale for t in steps(11)],np.linspace(.024,.006,11)*scale,rib*1.09,6)
  shade=R(.91,1.07)
  tint=mix(rgb(0x317944),rgb(0x80BA3A),youth**2)*shade
  if i==0 and not young:tint=rgb(0x8D8734)
  for side in [-1,1]:
   seed(initial+i*117+side*23+84)
   tears=round((1-youth)**1.26*R(5,13)) if not young else int(i==0)
   gaps=sorted([.135+.763*(k+R(0,.85))/tears for k in range(tears)])
   if lod==2:gaps=gaps[1::3]
   cuts=[0]+gaps+[1]
   for k,(left,right) in enumerate(zip(cuts,cuts[1:])):
    drop=R(-.099,.177)*(1-youth)
    cut=R(.058,.41)
    def blade(t,w):
     a=lift-bend*t
     arch=-D*sin(a)+Z*cos(a)
     roll=twist*t**1.24+.077*sin(7*t+angle)
     across=side*(B*cos(roll)+arch*sin(roll))
     up=arch*cos(roll)-B*sin(roll)
     u=sin(pi*(.001+.998*t))**.51
     sw=width*u*(1.07-.19*t)*(.985+.024*sin(36*t+angle+side)+.022*sin(74*t+side))
     gap=smooth((w-cut)/(1-cut))
     tip=1 if t==left and k>0 else -1 if t==right and right!=1 else 0
     split=tip*gap*.011*scale
     reach=D*cos(a)+Z*sin(a)
     fold=.29*w-.62*w*w+.084*sin(t*16+angle)*w+.046*sin(52*t+side)*w**2
     offset=across*w*sw+up*sw*fold+reach*(.37*sw*w+split)
     p=point(t)+offset-Z*(drop*gap*sw*1.9)
     val=(.87+.13*sin(t*pi)+.063*sin(36*t+angle)+.036*sin(74*t+side))*(.81+.26*sin(w*2.7))
     color=tint*val
     edge=smooth((w-.92)*13)*(.26+.28*(1-youth)+.16*sin(t*34))
     color=mix(color,rgb(0xB6C24C),edge)
     if i<3 and not young:
      color=mix(color,rgb(0xAD783A),smooth(12*(t-.916))*.81+(.54 if i==0 else .21)*smooth(18*(w-.94))*(.5+.45*sin(23*t+side)))
     return p,color,(.012+.59*w,t+.031*i)
    rows=steps(max(3,1+round((right-left)*quality(83,34,12))))*(right-left)+left
    rows[0]=left;rows[-1]=right
    surface('Leaves',rows,steps(quality(10,6,3)),blade,side==1)
 # New cigar leaf, rolled around its own rising axis.
 if not mode:
  A=vec(phase+1.93)
  def spear(t,q):
   a=8.52*q+1.6*t
   r=(.032+.042*q)*scale*(1-.941*t**5)
   p=core(.94)+Z*scale*(1.92*t-.26*t**3*q)+A*scale*.32*t*t+vec(a)*r
   return p,mix(rgb(0x7EAE36),rgb(0xD1DF67),.32*q+.61*t),(.01+.58*q,t)
  surface('Leaves',steps(quality(28,14,7)),steps(quality(26,12,7)),spear)
 if mode:bunch(crown,scale,mode,initial)
 if lod<2:
  seed(initial+17)
  for k in range(quality(18,9,0)):
   a=R(0,tau);D=vec(a);B=vec(a+pi/2)
   p=base+D*R(.27,.63)*scale
   for j in range(quality(6,4,0)):
    d=vec(R(0,tau));h=scale*R(.06,.24)
    v=p+d*h*.25
    emit('Grass',[v-Z*.016-B*.009*scale,v-Z*.016+B*.009*scale,v+Z*h*.72+d*h*.44,v+Z*h*.89+d*h*.86],[[0,1,2],[2,1,3]],[rgb(c) for c in [0x514426,0x615430,0x74842E,0xA8AF42]])
  seed(initial+923)
  for j in range(2 if small else 5):
   d=vec(phase+j*2.4);b=np.cross(Z,d)
   start=base+d*R(.16,.39)*scale
   def scraps(t,w):
    p=start+scale*(d*(.46*t)+b*(.114*w*(1-.86*t)+.09*sin(4*t))+Z*(.021+.021*sin(t*6+2*w)))
    return p,rgb(0x9C6538)*(.8+.26*cos(w*7)+.11*sin(14*t)),None
   surface('Litter',steps(quality(10,5,0)),np.linspace(-1,1,quality(6,3,1)),scraps)
def bunch(origin,s,stage,key):
 seed(key+144)
 A=vec(-.72)
 # Arched peduncle. The first hand and last bract share the same central axis.
 def bend(t):return origin+s*(A*(.94*sin(t*pi/2))+Z*(.46*sin(t*pi)-.17*t))
 neck=bend(1)
 def down(h):return neck+s*(A*.132*sin(h*2.67)-Z*h)
 count=[0,0,8,6][stage]
 depth=.14+count*.163+(.109 if count else .041)
 path=[origin-Z*s*.15]+[bend(t) for t in steps(quality(26,13,8))]+[down(h) for h in np.linspace(0,depth,quality(22,13,7))[1:]]
 rod('Stalk',path,np.linspace(.083,.039,len(path))*s,rgb(0x8C9B36),quality(14,9,5))
 for j in range(count):
  h=.126+.129*j
  number=13-(j//3)
  center=down(h)
  offset=.73*j+.069*sin(j)
  radius=.037*(1-.119*j/count)
  if lod==2:
   def hand(t,q):
    a=tau*q
    r=(.052+.229*sin(pi*t)**.61)*(1-.18*j/count)
    return center+s*(vec(a)*r+Z*(.155*t-.038)),rgb(0xB5BC37 if stage==2 else 0x7EA538)*(.71+.37*t),None
   surface('Fruit',steps(5),steps(11),hand)
   continue
  for k in range(number):
   a=offset+tau*k/number
   D=vec(a)
   end=R(.966,1.05)*(1-.169*j/count+.052*sin(j*.87))
   pos=R(.94,1.09)
   high=.012*(k%2)+.024*sin(a*1.04+j)
   T=[(.021,0,.37),(.095,-.018,.43),(.147,-.023,.84),(.21,-.004,1),(.265,.038,.98),(.296,.089,.88),(.303,.131,.54),(.3,.147,.27)]
   if lod==1:T=T[::2]+[T[-1]]
   path=[center+s*(D*x*end+Z*(z*pos+high)) for x,z,r in T]
   yellow=max(0,(1-j*.19))*R(.76,1.) if stage==2 else .045
   color=mix(rgb(0x82A330),rgb(0xFCD041),yellow)*R(.92,1.081)
   caprod('Fruit',path,[s*radius*r for x,z,r in T],color,quality(8,5,4))
   if not lod:caprod('Fruit',[path[-1]-.004*s*Z,path[-1]+.014*s*Z,path[-1]+.022*s*Z-D*.006*s],[s*.011,s*.008,s*.003],rgb(0x543320),5)
 # Purple inflorescence, overlapping bracts and cream flowers.
 neck=down(depth)
 size=s*(1.12 if stage==1 else .68)
 for i in range(quality(9,6,3)):
  a=i*2.399
  def bud(t,w):
   angle=a+w*1.47+.33*t
   r=(.044*(1-t)+.126*sin(pi*t**.71)**.69+.002)*(1+.045*cos(w*pi))*(1-.026*i)
   p=neck+size*(vec(angle)*r-Z*(t*.515+.047*w*w*sin(t*pi)))
   c=mix(rgb(0x681D44),rgb(0xCE354F),.56*t+.38*abs(w)**5+.065*cos(12*w))
   return p,c*(1-.04*i),None
  surface('Flower',steps(quality(19,11,6)),np.linspace(-1,1,quality(15,8,5)),bud,True)
 for i in range(3 if stage==1 else 2):
  a=-1.55+2.4*i
  D=vec(a);B=vec(a+pi/2)
  def bract(t,w):
   reach=.026+.394*t-.119*t**4
   width=.122*(sin(pi*(.007+.986*t))**.71)
   p=neck+size*(D*reach+B*width*w+Z*(-.079*sin(t*pi)+(.109+.06*sin(a*2))*t*t+.067*w*w*sin(t*pi)-.023*i))
   c=mix(rgb(0x991539),rgb(0xFB6763),.08+.57*t+.29*w*w+.059*cos(11*w))
   return p,c,None
  surface('Flower',steps(quality(18,8,4)),np.linspace(-1,1,quality(11,6,4)),bract)
  if lod<2:
   for j in range(quality(12,7,0)):
    e=vec(a+mix(-.72,.72,j/(quality(12,7,1)-1)))
    p=neck-Z*size*(.023+.028*i+.007*sin(8*j))
    start=p+size*(.124*e-.079*Z);q=start+size*(R(.053,.081)*e-R(.031,.069)*Z)
    caprod('Flower',[p,start,q,q+size*(.009*e-.022*Z)],np.array([.011,.018,.014,.006])*size,rgb(0xF7CE73),quality(6,4,3))

    if not lod:
     caprod('Flower',[q,q+size*(.019*e-.031*Z),q+size*(.021*e-.041*Z)],np.array([.004,.004,.002])*size,rgb(0xE48529),4)

if var==0:plant(pt(0,0,0),.46,.389,pt(.018,.014,0),6,-.42,0,0)
if var==1:plant(pt(0,0,0),2.42,1,pt(-.083,.074,0),12,.22,0,0)
if var==2:plant(pt(0,0,0),2.69,1.02,pt(-.076,.048,0),11,2.92,1,0)
if var==3:plant(pt(0,0,0),2.93,1.02,pt(.167,-.016,0),11,3.52,2,0)
if var==4:
 plant(pt(.23,.13,0),2.64,1,pt(.148,.13,0),10,2.98,3,0)
 plant(pt(-.56,.09,0),1.27,.647,pt(-.291,.06,0),7,2.47,0,1)
 plant(pt(-.011,-.542,0),.34,.302,pt(-.063,-.05,0),5,.54,0,2)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Chuoi Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
data=bytearray()
def acc(vals,dtype,typ,ct,normal=False,bounds=False):
 while len(data)%4:data.append(0)
 vs=np.ascontiguousarray(vals,dtype=dtype)
 a=dict(bufferView=len(g['bufferViews']),componentType=ct,count=len(vs),type=typ)
 if normal:a['normalized']=True
 if bounds:a.update(min=vs.min(0).tolist(),max=vs.max(0).tolist())
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=vs.nbytes))
 data.extend(vs.tobytes());g['accessors'].append(a)
 return len(g['accessors'])-1
from scipy.ndimage import gaussian_filter, map_coordinates
def veins():
 from scipy.ndimage import map_coordinates
 import zlib
 n=512
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 # An atlas. Left side, oblique secondary veins on the blade. Right, axial fibres.
 w=u/.61
 line=v*83+.44*np.sin(w*3)+.11*np.sin(w*6+v*11)+.15*noise(3,13)
 d=line-np.floor(line)
 leaf=.925+.029*noise(3,69)+.019*noise(16,164)+.023*noise(77,75)
 leaf+=.045*np.sin(line*tau)-.12*np.exp(-((d-.29)/.11)**2)+.055*np.sin(line*2*tau)
 leaf-=.26*np.maximum(noise(44,126)+.5*noise(23,38)-2.,0)
 fibre=u+.002*noise(10,6)
 stem=.92+.066*noise(125,6,fibre)+.045*noise(221,11,fibre)+.031*noise(65,14)
 stem-=.34*np.maximum(noise(57,28)+.51*noise(82,121)-1.43,0)
 img=np.clip(np.where(u<.62,leaf,stem),.24,1.)[:,:,None]*np.ones(3)
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
if not lod:
 packed=veins()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Gan la va so be')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)

triangles=0
for name,pieces in groups.items():
 if not pieces:continue
 P,F,C,N=zip(*pieces)
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 offsets=np.cumsum([0]+list(map(len,P)))
 f=np.concatenate([x+o for x,o in zip(F,offsets)]).ravel()
 pos=np.vstack(P)[:,[0,2,1]];pos[:,2]*=-1
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .93
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
pathlib.Path('patch/thu-vien-3d/tep/'+stem+('' if lod==0 else '-lod'+str(lod))+'.glb').write_bytes(glb)
print('triangles',triangles,'size',len(glb))
