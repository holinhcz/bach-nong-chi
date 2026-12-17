"""Forest fungi. All surfaces are built in mm, Z up. GLBs are metres, Y up."""
from pathlib import Path
import sys,struct,json
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
OUT=Path(__file__).resolve().parents[3]/'tep'
names=['Mũ đỏ','Chuông nâu','Phễu vàng','Ô vảy','Mũ tím','Tai nâu','Vân chi','Sò xám','Sơn đỏ']
slugs=['mu-do','chuong-nau','pheu-vang','o-vay','mu-tim','tai-nau','van-chi','so-xam','son-do']
Z=np.array([0.,0.,1.]);X=np.array([1.,0.,0.]);Y=np.array([0.,1.,0.])
def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def unit(p):return p/np.maximum(1.e-16,np.linalg.norm(p,axis=-1,keepdims=True))
def radial(a):return vec(cos(a),sin(a),0.)
def rgb(h):return (np.array([h>>16,h>>8&255,h&255])/255.)**2.2
def mix(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def ramp(t,stops):
 x,c=zip(*stops)
 return np.stack([np.interp(t,x,q) for q in np.array([rgb(i) for i in c]).T],-1)
def clip(t):return np.clip(t,0.,1.)
def phase(x,y):
 return .4*sin(.53*x+.49*y)+.28*cos(.82*y-.79*x)+.21*sin(1.36*x+sin(2*y))+.11*sin(3.2*y+2.1*x)
class Model:
 def __init__(self,k,lod):
  self.k=k;self.lod=lod;self.seed=8712+541*k;self.parts={};self.stem='nam-rung-'+slugs[k]
  self.focus={}
  self.first={}
 def add(self,key,p,f,c):
  self.parts.setdefault(key,[]).append((p.reshape(-1,3),np.asarray(f).reshape(-1,3),np.broadcast_to(c,p.shape).reshape(-1,3)))
 def surface(self,key,p,c,wrap=True,ends=False,flip=False):
  n,m=p.shape[:2]
  i=np.arange(n*m).reshape(n,m)
  a=i[:-1];b=np.roll(a,-1,axis=1)
  if not wrap:a=a[:,:-1];b=b[:,:-1]
  f=np.concatenate((vec(a,b,a+m).reshape(-1,3),vec(b,b+m,a+m).reshape(-1,3)))
  c=np.broadcast_to(c,p.shape)
  if ends:
   p=np.vstack((p.reshape(-1,3),p[[0,-1]].mean(1)))
   c=np.vstack((c.reshape(-1,3),c[[0,-1]].mean(1)))
   f=np.vstack((f,vec(i[0],n*m,np.roll(i[0],-1)),vec(i[-1],np.roll(i[-1],-1),n*m+1)))
  self.add(key,p,f[:,::-1] if flip else f,c)
 def tube(self,key,path,r,c,sides=7,fiber=0):
  v=unit(np.gradient(path,axis=0))
  a=unit(np.cross(v[0],X if abs(v[0,0])<.9 else Z))
  angles=np.arange(sides)*2*pi/sides
  rings=[]
  for d in v:
   b=unit(np.cross(d,a));a=np.cross(b,d)
   rings.append(cos(angles[:,None])*a+sin(angles[:,None])*b)
  wave=sin(angles*7+.52*sin(angles*3))+cos(angles*3)*.34
  p=path[:,None]+np.array(rings)*np.asarray(r).reshape(-1,1,1)*(1+.035*wave[None,:,None])
  color=np.asarray(c).reshape(-1,1,3)*(1+fiber*wave[None,:,None])
  self.surface(key,p,color,ends=True)
 def ground(self):
  k=self.k;lod=self.lod;g=np.random.default_rng(self.seed)
  self.scale=[84,65,79,83,67][k]
  s=self.scale
  def top(x,y):
   return 9+.9*sin(4*x/s+1)+.8*cos(y*.13+x*.04)+.91*phase(x*.48,y*.48)+.44*phase(x,y)
  self.top=top
  a=np.arange([126,74,42][lod])[None,:]*2*pi/[126,74,42][lod]
  r=np.linspace(.018,1,[27,17,10][lod])[:,None]
  q=r*s*(1+.057*sin(a*5+k)+.051*cos(a*3)+.034*cos(a*11)+.026*sin(24*a+k))
  x,y=q*cos(a),q*sin(a)*.71
  z=top(x,y)-r**7*4.8+.69*r**4*sin(14*a+k)
  p=vec(x,y,z)
  c=mix(rgb(0x281913),rgb(0x67412c),clip(.48+.43*phase(x,y)+.2*sin(x*.6+y)))
  p=np.vstack((p,p[-1:]*[.99,.99,.54],p[-1:]*[.93,.93,0]))
  c=np.vstack((c,c[-1:]*.57,c[-1:]*.29))
  self.surface('Humus',p,c,ends=True,flip=True)
  # Interpolate directly on the triangles of the current level. A continuous
  # terrain function alone leaves gaps where coarser triangles span hollows.
  grid=p[:-2]
  m=grid.shape[1]
  def sample(v):
   x,y=v[...,0],v[...,1]
   i=np.floor(np.arctan2(y/.71,x)*m/(2*pi)).astype(int)%m
   j=(i+1)%m
   A,B=grid[-1,i],grid[-1,j]
   det=A[...,0]*B[...,1]-A[...,1]*B[...,0]
   u=(x*B[...,1]-y*B[...,0])/det
   v=(y*A[...,0]-x*A[...,1])/det
   h=clip(u+v)
   v=h*v/np.maximum(u+v,1.e-10)
   l=np.maximum(np.searchsorted(r[:,0],h)-1,0)
   a,b=r[l,0],r[l+1,0]
   alpha=(h-a)/(b-a)
   split=a*(1-alpha)
   z=grid[l,i,2]*(1-alpha)+grid[l+1,i,2]*alpha
   z+=np.minimum(v,split)/a*(grid[l,j,2]-grid[l,i,2])
   z+=np.maximum(0,v-split)/b*(grid[l+1,j,2]-grid[l+1,i,2])
   return z
  for j in range(40):
   a=g.uniform(0,2*pi)
   center=radial(a)*s*g.uniform(.34,.81)*[1,.67,1]
   self.tuft(center,Z,j,sample)
  for j in range(11):
   a=2*pi*j/11+g.uniform(-.16,.16)
   center=radial(a)*s*g.uniform(.53,.735)*[1,.66,1]
   d=radial(a+pi/2+g.uniform(-.55,.55));w=np.cross(Z,d)
   L=g.uniform(17,30);curl=g.uniform(.09,.22);rag=g.uniform(0,6)
   t=np.linspace(.014,.986,[13,9,5][lod])[:,None]
   u=np.linspace(-1,1,[7,5,3][lod])[None,:]
   notch=clip((cos(32*t+2*u+rag)-.45)*2)*abs(u)**4
   breadth=(.202+.037*sin(9*t+rag))*sin(pi*t)**.83
   outline=u*breadth*(1-.41*notch)+.044*sin(5*t+rag)
   v=center+d*((t-.45)*L)[...,None]+w*(outline*L)[...,None]
   height=L*(.056*u*u+curl*t**4+.018*u*sin(8*t+rag)+.033*(t-.38)**2)
   v[...,2]=sample(v)+height-.115
   rib=cos(38*t-4*abs(u))
   color=rgb(int(g.choice([0x874820,0x9a5819,0x734126,0xab773d,0x68381d])))
   col=color*(.73+.17*cos(u*4)+.21*rib+.16*phase(v[...,0],v[...,1]))[...,None]
   self.surface('Litter',v,col,wrap=False)
   if lod<2:
    vein=v[:,len(u[0])//2].copy()
    vein[:,2]+=.069
    self.tube('Litter',vein,.17-.126*t,color*1.51,4)
  for j in range(7):
   a=g.uniform(-pi,pi)
   v=radial(a)*s*.645*[1,.69,1]
   t=np.linspace(-1,1,9)
   p=v+radial(a+1.5)*t[:,None]*g.uniform(9,18)+radial(a)*sin(t[:,None]*3)*1.7
   p[:,2]=sample(p)+.24+.71*t*t
   self.tube('Litter',p,.84-.45*t,rgb(0x64402a),6,.2)
  # Crumbs of soil, seed husks and fragments of stone.
  for j in range([98,48,17][lod]):
   a=g.uniform(-pi,pi)
   v=radial(a)*s*g.uniform(.27,.84)*[1,.69,1]
   v[2]=sample(v)
   size=g.uniform(.54,2.16)
   col=rgb(int(g.choice([0x533528,0x35201a,0x987958,0x6b4c37,0x48342b])))
   self.tube('Humus',v+np.array([[-.14,0,-.18],[0,0,.31],[.19,.08,.62]])*size,
             size*np.array([.89,1,.47]),col,5,.27)
 def tuft(self,center,normal,j,sampler=None):
  g=np.random.default_rng(self.seed+952+j)
  w=unit(np.cross(X,normal));v=np.cross(normal,w)
  count=[49,22,10][self.lod]
  a=g.uniform(0,2*pi,(count,1));u=w*cos(a)+v*sin(a)
  radius=g.uniform(.0,5.6,(count,1))
  roots=center+u*radius
  if sampler is not None:roots[:,2]=sampler(roots)
  else:
   # Scatter on faces local to the wood tuft, including chipped bark.
   facets=self.facets
   ids=np.argpartition(((self.centres-center)**2).sum(1),16)[:16]
   triangles=facets[g.choice(ids,count)]
   roots=(triangles*(.22+.34*g.dirichlet([1.,1.,1.],count)[:,:,None])).sum(1)
   normal=unit(np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0]))
  base=roots-.048*normal
  tip=roots+normal*(g.uniform(2.2,5.2,(count,1))*(1-.084*radius))+u*g.uniform(.45,2.45,(count,1))
  width=unit(np.cross(u,normal))*g.uniform(.28,.68,(count,1))*[1,1.36,1.82][self.lod]
  mid=roots*.56+tip*.44
  green=mix(rgb(0x365523),rgb(0x9cae34),g.uniform(0,1,count))*g.uniform(.58,1.16)
  points=np.stack([base,mid-width,roots+normal*.093,mid+width,tip],axis=1)
  colors=green[:,None,:]*np.array([.13,.56,.84,.59,1.12])[None,:,None]
  for p,c in zip(points,colors):
   self.add('Moss',p,[[0,1,2],[0,2,3],[1,4,2],[2,4,3]],c)
 def wood(self):
  lod=self.lod
  n,m=[(73,144),(49,96),(25,48)][lod]
  a=2*pi*np.arange(m)[None,:]/m
  t=np.linspace(-1,1,n)[:,None]
  style=self.k-5
  twist=[.87,.51,.65,.39][style]
  def shell(t,a):
   q=(7+style)*a+twist*sin(3*t+a*4)+.42*cos(7*t+5*a+style)
   channel=(.5+.5*cos(q*3+sin(4*a)+.9*sin(20*t+3*a)))**5
   broken=sin(5*a+7*t)*cos(11*a-3*t)
   r=28-[3,1,-2,2][style]*t+1.24*sin(4*a+t+style)+.82*sin(q)-channel*(1.44+.95*broken)
   r+=.94*sin(7*a+3*t)*cos(15*a-1.4*t)+.67*phase(3*t+style,13*cos(a))
   if style==2:r-=2.3*clip((sin(5*a+4*t)+cos(10*t)-.72)*1.5)
   if style==3:r+=1.48*sin(11*a+4*t)*sin(7*t)
   fracture=sin(5*a)*1.65+sin(15*a)*.97+sin(27*a)*.6
   if style==1:fracture=9*cos(a+.7)+2.35*fracture+1.45*sin(41*a)
   if style==2:fracture=4*sin(3*a)+1.28*fracture
   x=t*[81,81,82,86][style]+fracture*t**9
   return vec(x,cos(a)*r+2*cos(3*t+style),sin(a)*r*.91+25.2+1.56*t*t),channel
  p,ch=shell(t,a)
  p[:,:,2]=np.maximum(.0,p[:,:,2])
  c=mix(rgb([0x22130f,0x3b271c,0x342f26,0x301712][style]),rgb([0x76442c,0xab8357,0x948268,0x924725][style]),
        clip(.51+.17*cos(8*a)+.24*sin(21*a+cos(5*t))-.75*ch+.18*sin(47*a+44*t)))
  patches=phase(6*t+sin(a*3),9*cos(a)+2.1*sin(a*5)+style)
  c=mix(c,rgb(0x47532a),clip((patches-.16)*1.38))
  c*=.74+.29*phase(p[:,:,0]*.45,p[:,:,2]*.89)[...,None]
  self.surface('Bark',p,c)
  self.facets=p.reshape(-1,3)[self.parts['Bark'][0][1]]
  self.centres=self.facets.mean(1)
  for end,sign in [(p[0],-1),(p[-1],1)]:
   mid=np.array([sign*[81,81,82,86][style],2*cos(3*sign+style)+1.84*sin(style+sign),26.76+2*sin(style)])
   r=np.linspace(.014,1,[49,29,15][lod])[:,None]
   w=mix(mid,end,r)
   wave=sin(r*(73+style*6)+1.47*sin(3*a+r*2+style)+sin(a*7)*.6)
   crack=clip((cos((6+style)*a+sin(a*4+style)*1.5+r*.61)-.918)*15)*clip((r-.34)*5)
   w[:,:,0]+=sign*(.24*wave-2.47*crack)*sin(r*pi)
   c=mix(rgb(0x6c381d),rgb(0xc8935b),clip(.31+.19*wave+.4*r-.32*r**9))
   c*=1-.73*crack[:,:,None]
   c[r[:,0]>.94]*=.39
   if style==0:
    hollow=clip((.56+.095*sin(5*a)+.062*sin(14*a)-r)*4)
    w[:,:,0]-=sign*12*hollow
    mid[0]-=sign*12
    c*=(.77-.68*hollow)[...,None]
   if style==1:w[:,:,0]+=sign*1.6*sin(a*23)*sin(pi*r)
   if style==2:c*=np.array([.71,.86,.93])
   self.surface('Heartwood',w,c,flip=sign>0)
   ids=np.arange(m)
   faces=vec(ids,np.roll(ids,-1),m)
   self.add('Heartwood',np.vstack((w[0],mid)),faces if sign>0 else faces[:,::-1],c[0].mean(0))
  g=np.random.default_rng(self.seed)
  for j in range([45,32,41,36][style]):
   at=g.uniform(.5,2.96);t0=g.uniform(-.92,.92)
   loc=shell(np.array(t0),np.array(at))[0]
   direct=vec(0,cos(at),sin(at))
   self.tuft(loc,direct,j)
  for j in range([21,12,5][lod]):
   a0=g.uniform(.32,3.26)
   s=g.uniform(-.88,.52)
   ts=np.linspace(s,s+g.uniform(.12,.38),18)[:,None]
   angles=a0+sin(ts*8+a0)*.055+np.linspace(-.062,.062,6)[None,:]*sin(np.linspace(.14,2.98,18)[:,None])
   # Each loose strip emerges from the actual bark triangles at both ends.
   u=(ts+1)*(n-1)/2;v=angles*m/(2*pi)
   i=u.astype(int);j=v.astype(int)
   u=u-i;v=v-j
   a,b=p[i,j],p[i+1,j]
   c,d=p[i,j+1],p[i+1,j+1]
   pos=a+(b-a)*u[...,None]+(c-a)*v[...,None]+(d-c-b+a)*np.maximum(0,u+v-1)[...,None]
   lift=(.059*sin(np.linspace(0,pi,18))-.008)[:,None,None]
   pos+=(pos-vec(pos[:,:,0],0,26))*lift
   self.surface('Bark',pos,rgb([0x61311a,0x915a33,0x827059,0x70351b][style])*np.linspace(.48,1.12,6)[:,None],wrap=False)
 def mushroom(self,j,x,y,dx,dy,h,R,b,tilt,turn,young=0):
  k=self.k;lod=self.lod
  g=np.random.default_rng(self.seed+j*1327);ph=g.uniform(0,6.28)
  wood=k>=5
  origin=np.array([x,y,self.top(x,y)-3 if not wood else 42.])
  o=origin+vec(dx,dy,h)
  if wood:
   shift=([0,0,0,0,4,4] if k==7 else [0,0,4])[j]
   o+=unit(vec(0,o[1],o[2]-26))*shift
  D=radial(turn)
  ex=cos(tilt)*D+sin(tilt)*Z;ey=np.cross(Z,D);up=np.cross(ex,ey)
  amp=[.052,.037,.19,.048,.115,.20,.10,.064,.068][k]*(1-young*.35)
  arch=[.38,.88,-.55,.34,.02,-.42,.06,.18,.25][k]+young*.47
  if k==1:arch+=.04+.11*young
  if k==2:arch-=young*.72
  if k==4:arch+=young*.35
  # Offset the centre of the depression without moving the attachment.
  def hollow(r,a):
   x,y=r*cos(a),r*sin(a)
   return exp(-7*((x-.145*cos(ph))**2+(y-.11*sin(ph))**2))
  # Profile of the outer surface. The cap rim turns back underneath.
  def height(r,a):
   dome=np.maximum(0,1-r**2)**.64
   if k==1:return arch*(1-r**(1.74+.59*young))**(1.05+.24*young)+.058*exp(-r*r*14)
   if k==2:return arch*(1-r**1.31)**(1.45-young*.69)+.068*dome
   if k==3:return arch*(1-r*r)+.115*exp(-r*r*23)
   if k==4:return arch*dome-(.25-.32*young)*hollow(r,a)+.045*sin(pi*r)
   if k==7:return arch*dome-.094*exp(-r*r*10)
   if k==8:return arch*dome+.062*sin(r*5)
   return arch*dome-.16*hollow(r,a)*(1-young)
  def surface(r,a,lower=False):
   lobes=sin(3*a+ph)+.66*sin(5*a-ph)+.38*cos(8*a+ph)+.21*sin(16*a)
   ripple=(.47*sin(3*a+ph+.65)+.43*cos(5*a+ph)+.37*sin(8*a-ph)+.12*sin(14*a))
   fluting=.012*cos(a*32+.82*r+ph)*r**3 if k in [1,3,4] else 0
   nick=clip((cos(9*a+ph+sin(4*a))-.89)*9)*r**6
   rho=r*(1+amp*.6*lobes+fluting-.032*nick)
   if k==2:rho*=1-young*.29*r**2
   if k==1:rho*=1-.115*young*r**2
   ell=[.94,.97,.88,.95,.93,.78,.72,.87,.82][k]
   side=rho*sin(a);along=rho*cos(a)
   if wood:
    along=along*(.965 if k==7 else .905)+rho*(.43 if k==7 else .38)
    # Spread laterally in a fan from the point of attachment.
    side*=1+.11*cos(a)
   else:side*=ell
   relief=height(r,a)
   if lower:
    # Face beneath the cap. Pleats meet both the stalk and the rounded lip.
    sink=[.065,.14,.32,.09,.19,0,0,.20,.09][k]
    center=min(height(0,0)-.19,-sink)
    relief=center*(1-r**1.23)-.064-.12*sin(r*pi)
    if k in [1,2,7]:relief=height(r,a)-(.112 if k==1 else .072)-(.43 if k==1 else .32)*(1-r*r)
    if k==3:relief=-.052-.071*sin(r*pi)+.13*(1-r)
    if k==8:relief=-.112-.14*sin(r*pi)
    if k==4:relief=min(height(0,0)-.21,-.2)*(1-r)-.085-.115*sin(pi*r)
    if k in (0,4):relief+=young*.42*(1-r)
    relief=np.minimum(relief,height(r,a)-(.056+.208*(1-r*r)))
   z=relief+amp*r**1.9*ripple+.012*sin(13*a+5*r)*r*r
   if k in [0,4]:z+=r**6*(.023*cos(7*a+ph)-.034*nick)
   return o+R*(along[...,None]*ex+side[...,None]*ey+z[...,None]*up)
  capcolors=[
   [(0,0x82281b),(.28,0xac2217),(.64,0xcb3923),(.87,0xd95132),(.97,0xe99261),(1,0xffc58e)],
   [(0,0x74381a),(.25,0xa6521b),(.63,0xce792d),(.95,0xd2944e),(1,0xffdf9c)],
   [(0,0xcc5606),(.41,0xe97b0c),(.78,0xf3990d),(.94,0xffae26),(1,0xffd658)],
   [(0,0x673518),(.12,0x8c512d),(.25,0xdebd86),(.48,0xf3dcaf),(1,0xfff0cc)],
   [(0,0x45264f),(.38,0x804679),(.68,0x9c6097),(.94,0xad74aa),(1,0xe8b2d2)],
   [],[],[(0,0x544b42),(.36,0x736858),(.71,0x9c9285),(.9,0xc5b8a0),(1,0xeadabb)],
   [(0,0x4c1510),(.31,0x68160a),(.63,0x952407),(.81,0xb4440e),(.92,0xe49822),(.98,0xfbd187),(1,0xffecce)]
  ][k]
  flesh=rgb([0xffe5bd,0xf3c389,0xffb625,0xffefce,0xd89ed6,0x924924,0xe0b781,0xfff3d6,0xffdb94][k])
  step=[1,.68,.39][lod]
  N=int([108,86,120,130,102,92,112,100,124][k]*step*(.82 if j>1 else 1))
  M=int([33,20,12][lod]*(.77 if j>1 else 1))
  a=2*pi*np.arange(N)[None,:]/N
  r=sin(np.linspace(.012,1.571-1e-3,M)[:,None])
  p=surface(r,a)
  v=phase(p[:,:,0]*.74,p[:,:,1]*.76)
  t=r+.041*v+.035*sin(4*a+ph)*r
  if k in (0,4):t+=.145*(1-r)*(.5-hollow(r,a))+.045*phase(p[:,:,0]*.21,p[:,:,1]*.18)
  c=ramp(t,capcolors)*g.uniform(.78,1.07)
  if k in (1,4,7):c*=np.array([1.06,1,.92])**(cos(ph)*2)
  if k==2:c*=np.array([.91,.72,.65])
  striae=cos(a*int(N*.34)+1.7*sin(a*7)+r*2.2)*r**4
  c*=(1+.091*v+striae*(.27 if k==1 else .092)+.032*sin(29*a+r*2)*r)[...,None]
  if k==8:
   varnish=sin((t*.35+r*.65)*43+sin(3*a)+sin(6*a+ph)*.47)*r**.53
   c*=(1+.29*varnish-.18*clip(sin(16*t+ph)))[...,None]
   p+=up*(varnish*R*.009*r)[...,None]
  if k==3:
   # Scales with broad embedded roots, a lifted lip and torn points.
   for u in np.linspace(.185,.92,7):
    for angle in np.arange(int(7+u*28))*2*pi/int(7+u*28)+g.uniform(0,2):
     if g.random()<.29:continue
     l=u+g.uniform(-.048,.048)
     size=g.uniform(.041,.091)*(1-.52*u)
     theta=angle+g.uniform(-.068,.068)
     off=np.linspace(-1,1,[6,5,3][lod])[None,:]
     dr=np.linspace(-.93,1,[5,4,3][lod])[:,None]
     tear=.24*sin(off*6+theta*8)+.17*sin(off*9-theta)
     rr=np.minimum(.998,l+size*(dr*(1-.37*off**2+tear)+.17*off))
     aa=theta+off*size/l*(.85-.31*dr)+dr*size/l*sin(theta*8)*.39
     lift=R*size*(.082+.49*dr-.13*off**2+.11*tear)
     pp=surface(rr,aa)+up*lift[...,None]
     col=mix(rgb(0x582819),rgb(0xc18b54),clip(.48+.38*dr+tear*.27))*g.uniform(.54,1.25)
     self.surface('Scales',pp,col,False,flip=True)
  if k in [0,3,4,7]:
   stain=clip((v-.35)*2)*clip((.98-r)*9)
   c=mix(c,rgb(0x87452e),stain*(.12 if k!=3 else .34))
  W=[13,9,5][lod]
  pu=surface(r,a,True)
  # A smooth rolled edge joins the two faces.
  rim=(p[-1:]+pu[-1:])*.5+unit(p[-1:]-o-up*((p[-1:]-o)*up).sum(-1)[...,None])*R*.018
  underside=np.broadcast_to(flesh,pu.shape)*(.62+.25*r[...,None]+.09*striae[...,None])
  if k==8:underside*=1+.11*v[...,None]
  self.surface('Caps',np.vstack([p,rim,pu[::-1]]),np.vstack([c,c[-1:]*.55+flesh*.45,underside[::-1]]),ends=True,flip=True)
  if k!=8:
   count=int([74,48,48,92,34,0,0,63,0][k]*[1,.66,.41][lod])
   for i in range(count):
    start=(b*.74/R if i%3 else .52)+g.uniform(-.02,.03)
    if k in [2,7]:start=.036 if i%3 else g.uniform(.33,.67)
    elif not i%3:start=g.uniform(.34,.76)
    if k==2 and i%3==0:start=g.uniform(.32,.54)
    rs=np.linspace(start,g.uniform(.904,.955) if k==1 else g.uniform(.934,.976),W)[:,None]
    ang=2*pi*i/count+.036*sin(3*rs+ph+i*.01)
    delta=2*pi/count
    if k==2 and i%3==0:
     ang-=delta*.96*exp(-((rs-start)/.17)**2)
    ang+=.078*delta*sin(10*rs+i*2)
    ang=ang+delta*np.array([-.28,0,.28])[None,:]
    blade=surface(rs,ang,True)
    depth=R*(.087 if k!=2 else .094)*(.94+.14*cos(7*i+ph))*sin(np.linspace(0,pi,W))**.68
    blade-=up*(depth[:,None]*np.array([[-.16,1.,-.16]])-.009*R)[...,None]
    shade=flesh*np.array([.39,1.18,.62])[:,None]*(.81+.19*rs)[...,None]
    self.surface('Gills',blade,shade,wrap=False,flip=True)
  # Connect the stalk well inside the cap, including the hanging bell.
  center=surface(np.array(0.),np.array(0.),True)
  join=center+up*(.076*R)
  t=np.linspace(0,1,[18,12,8][lod])[:,None]
  bow=radial(ph)*min(R*.155,h*.16)
  if k==7:bow-=D*.094*R
  if wood:
   origin[2]=min(origin[2],center[2]-.96*R)
   origin[:2]+=(center[:2]-origin[:2])*.39
  path=origin+(join-origin)*t+sin(t*pi)*(1-t)*bow
  if k==1:path+=sin(t*pi)*t**2*(origin-join+up*np.dot(join-origin,up))*(-.31)
  width=b*(1+.58*exp(-t*8)+.34*t**4-.13*sin(4*t)+.071*sin(8*t+ph))
  if k==1:width*=.82
  if k==8:width*=1.24
  width*=(1-.87*t**4) if wood else (1-.84*t**9)
  foot=rgb([0x99714e,0x8e5221,0xb96016,0x976a3f,0x553260,0,0,0xa8956e,0x51190c][k])
  stalk=mix(foot,flesh if k!=8 else rgb(0xa62d0e),clip(t.ravel()*2.1))
  self.tube('Stems',path,width,stalk,[32,18,10][lod],.16)
  if k==3:
   at=origin+(join-origin)*.67+bow*sin(.67*pi)*.33
   w=1+.094*cos(11*a+ph)+.12*sin(5*a)+.041*sin(27*a)
   r=np.array([.72,1.23,1.76,2.28,2.39,2.07,1.44,.72])[:,None]
   z=np.array([.5,.27,.04,-.21,-.48,-.46,-.22,-.17])[:,None]
   veil=at+radial(a)*(b*w*r)[...,None]+Z*(b*(z-.20*r**2+.17*sin(5*a+ph)*r+.07*sin(15*a)*r))[...,None]
   self.surface('Veil',veil,flesh*(1+.12*sin(23*a))[...,None],ends=True,flip=True)
  if not j:
   focus=o+up*R*(arch*.24 if k==2 else arch*.46)
   if wood:focus+=ex*R*.55
   self.focus['cap']=[*focus,(3.42 if k==2 else 3.08)*R]
   self.focus['gill']=[*(center+(ex*R*.44 if wood else 0)-up*R*(.61 if k==1 else (-.47 if k==2 else .085))),(3.42 if k==2 else 3.1)*R]
 def fan(self,j,x,y,z,R,turn,tilt):
  ear=self.k==5
  g=np.random.default_rng(self.seed+j*211)
  phase0=g.uniform(0,6.28)
  root=vec(x,y,z).astype(float)
  foot=root.copy()
  # Place each rim just clear of the irregular bark at every level.
  gap=([8,6,10,5,11,6,8] if ear else [11,7,16,9,13,14,14,8])[j]
  root+=unit(vec(0,y,z-26))*gap
  d=radial(turn)
  ex=d*cos(tilt)+Z*sin(tilt);ey=np.cross(Z,d);normal=np.cross(ex,ey)
  n=[96,64,36][self.lod];m=[34,23,14][self.lod]
  a=2*pi*np.arange(n)[None,:]/n
  r=np.linspace(.009,1,m)[:,None]
  lobes=.7*sin(4*a+phase0)+.51*sin(7*a-phase0)+.31*sin(12*a+phase0)+.13*cos(22*a)
  rho=r*(1+.106*lobes)
  if ear:
   along=rho*(.84*cos(a)+.42)
   side=rho*sin(a)*(.845+.135*cos(a))
   height=(.54+.19*cos(phase0))*r**2+.14*r**3*lobes+.14*r**1.4*sin(3*a+3*r)+.06*r**1.9*cos(8*a+phase0)
   height+=.19*r*sin(4*a+phase0+r)*sin(r*pi)
   height+=.13*exp(-((r-.57)/.1)**2)*(.54+.42*cos(3*a+phase0))
   width=.116-.068*r**1.7+.022*cos(a*3)*r+.028*sin(a*4+phase0)**2*r
   t=r+.05*sin(4*a+r*6)*r
   c=ramp(t,[(0,0x4a1910),(.36,0x702415),(.76,0x9c3c1c),(.944,0xb75827),(1,0xe99752)])
   c*=g.uniform(.69,1.18)*(1+.19*sin(a*6+phase0)*r)[...,None]
   back=c*.65+rgb(0x521d12)
  else:
   along=rho*(.905*cos(a)+.49)
   side=rho*sin(a)*(.94+.115*cos(a))
   t=np.hypot(along*.71,side*.87)+.03*sin(8*a+phase0)*r+.015*sin(17*a)*r
   t=t*.39+r*.61+.037*sin(8*r+phase0+sin(a*3))*r+.031*cos(phase0)*r
   height=.137*lobes*r**2+.14*sin(2*a)*r**1.6+.08*r**2+.012*sin(71*t)*r
   width=.154-.104*r
   c=ramp(t,[(0,0x49332b),(.21,0x734524),(.31,0xab6d3c),(.34,0x553327),(.41,0x6a5446),(.44,0xb39667),(.49,0xb48252),(.55,0x763f1d),(.62,0x553830),(.65,0xc69761),(.7,0x734722),(.78,0xae6d37),(.82,0x644536),(.91,0xc09768),(1,0xffe7bc)])
   c*=g.uniform(.8,1.14)*(1+.11*sin(t*96)+.096*sin(43*a+r*2))[...,None]
   c=mix(c,rgb(0xe9c597),clip((r-.941+.017*cos(7*a+phase0))*15))
   back=rgb(0xf2cf99)*(.64+.34*r+.054*cos(49*a))[...,None]
  p=root+R*(ex*along[...,None]+ey*side[...,None]+normal*height[...,None])
  q=p-normal*R*width[...,None]
  mid=(p[-1:]+q[-1:])*.5+R*.014*unit(ex*along[-1:,...,None]+ey*side[-1:,...,None])
  self.surface('Ears' if ear else 'Fans',np.vstack((p,mid,q[::-1])),np.vstack((c,c[-1:]*(1.08 if ear else .87),back[::-1])),ends=True,flip=True)
  # Short, spreading attachment to the decaying log.
  base=foot+unit(vec(0,-y,25-z))*min(12,R*.59)
  base[2]=min(base[2],root[2]-.83*R)
  end=root-normal*(.042*R)
  t=np.linspace(0,1,6)[:,None]
  path=base*(1-t)+end*t-normal*(R*.139*sin(pi*t))
  self.tube('Stems',path,R*(.034+.235*(1-t**2)),c[0,0],12)
  if j==0:
   self.focus['cap']=[*(root+ex*R*.59+normal*.26*R),2.96*R]
   self.focus['gill']=[*(root+ex*R*.65),2.85*R]
 def build(self):
  k=self.k
  if k<5:self.ground()
  else:self.wood()
  sets=[
   [(-11,4,-6,1,43,32,6.8,.12,.52,0),(32,-10,5,-3,23,17,4.8,-.23,.33,.79),(-45,-15,-4,-5,16,11,3.5,.15,1,.92)],
   [(-4,8,-6,5,58,13,1.43,.08,2,.2),(2,-2,12,-2,48,12,1.27,-.14,.2,.1),(-14,6,-19,3,38,10,1.3,.26,0,.43),(8,9,18,8,35,9,1.17,-.22,1,.6),(-9,-8,-9,-10,29,8.3,1,.14,1,.35),(1,-9,1,-12,24,7.4,1.1,.27,2,.52),(26,-3,8,-9,20,7.7,.96,.18,1,.63),(-28,-2,-11,-8,17,6.8,.95,-.29,1,.55),(29,9,15,-3,13,5.8,.88,-.12,0,.79)],
   [(-6,8,-9,3,59,29,4.6,.08,1.2,0),(26,1,10,-5,43,21,3.5,.16,1.2,0),(-30,-7,-13,-13,33,15,3.6,.23,1.3,.26),(5,-16,0,-12,26,12,2.8,.33,1.3,.61)],
   [(-7,6,-7,1,91,45,4.52,.10,.91,0),(32,-7,10,-9,40,18,3.56,-.19,0,.99)],
   [(-12,9,-9,4,52,21,2.9,.19,1,0),(11,6,14,1,44,17.5,2.24,-.24,.45,.24),(0,-10,-3,-12,33,15,2.48,.26,.82,.11),(-30,-4,-11,-8,24,12,1.94,.17,1,.41),(25,-8,10,-9,23,10,1.68,.32,.42,.87)],
   [(-7,-18,44,23,-1.4,.41),(25,-14,47,18,-.67,.22),(-37,-13,46,18,-2.44,.26),(3,-25,25,14,-1.63,-.36),(-55,-21,36,10,-2.11,.08),(49,-17,41,12,-.84,.26),(-27,-24,22,8,-1.81,-.11)],
   [(4,-17,43,24,-1.52,.17),(-37,-13,48,19,-2.02,.13),(43,-20,39,22,-1.14,.16),(-18,-25,33,20,-1.77,.06),(18,-26,28,18,-1.51,.03),(-52,-20,30,14,-2.35,.14),(49,-27,22,16,-1.12,-.03),(-12,-26,18,13,-1.77,-.1)],
   [(-6,-10,-5,-13,35,28,5.3,.19,-1.58,0),(10,-10,20,-16,18,21,4.4,.14,-1.20,.28),(-21,-12,-15,-14,14,20,4.3,.09,-2.14,.25),(1,-12,0,-21,2,17,3.6,.11,-1.44,.18),(36,-12,12,-9,6,13,3.1,.32,-.67,.4),(-43,-10,-12,-10,2,11,2.9,.23,-2.43,.36)],
   [(-12,0,-7,-10,40,34,5.6,.11,-1.68,0),(22,-6,13,-14,17,22,4.2,.15,-1.1,0),(-42,-11,-9,-9,9,13,3.4,.19,-2.5,0)]]
  for j,params in enumerate(sets[k]):
   if k in [5,6]:self.fan(j,*params)
   else:self.mushroom(j,*params)
   # Index spans for inspecting one unobstructed underside in the viewer.
   if j==0:
    for key in ('Caps','Fans','Ears','Stems','Gills','Veil','Scales'):
     if key in self.parts:self.first[key]=sum(f.size for _,f,_ in self.parts[key])
  self.focus['base']=[0,0,9 if k<5 else 27,139]
 def write(self):
  self.build()
  data=bytearray()
  g={'asset':{'version':'2.0','generator':'Bach Nong Chi / Forest Fungi 2'},'scene':0,'scenes':[{'nodes':[]}],
     'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[],
     'extras':{'first':self.first,'form':self.stem,'title':names[self.k],'level':self.lod,'focus':{k:list(np.array(v)[[0,2,1,3]]*[.001,.001,-.001,.001]) for k,v in self.focus.items()}}}
  def push(a,typ,kind,idx=False,position=False):
   while len(data)%4:data.append(0)
   v=len(g['bufferViews'])
   g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=34963 if idx else 34962))
   data.extend(a.tobytes())
   att=dict(bufferView=v,componentType=typ,count=len(a),type=kind)
   if typ==5121:att['normalized']=True
   if position:att.update(min=a.min(0).tolist(),max=a.max(0).tolist())
   g['accessors'].append(att)
   return len(g['accessors'])-1
  total=0
  for name,pieces in self.parts.items():
   p=np.vstack([t[0] for t in pieces])[:,[0,2,1]]*[.001,.001,-.001]
   ptr=np.cumsum([0]+[len(t[0]) for t in pieces])
   f=np.vstack([t[1]+start for t,start in zip(pieces,ptr)])
   c=np.vstack([t[2] for t in pieces])
   norm=np.zeros_like(p)
   a,b,d=p[f].transpose(1,0,2)
   fn=unit(np.cross(b-a,d-a))
   for j in range(3):np.add.at(norm,f[:,j],fn)
   rgba=np.column_stack((c,np.ones(len(c))))
   attrs={'POSITION':push(p.astype('<f4'),5126,'VEC3',position=True),'NORMAL':push(unit(norm).astype('<f4'),5126,'VEC3'),
          'COLOR_0':push(np.clip(np.rint(rgba*255),0,255).astype('u1'),5121,'VEC4')}
   small=len(p)<65535
   idx=push(f.flatten().astype('<u2' if small else '<u4'),5123 if small else 5125,'SCALAR',True)
   i=len(g['meshes'])
   g['scenes'][0]['nodes'].append(i)
   g['nodes'].append(dict(name=name,mesh=i))
   g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=idx,material=i)]))
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.25 if name=='Caps' and self.k==8 else (.32 if name=='Ears' else (.56 if name=='Caps' else .82)))))
   total+=len(f)
  while len(data)%4:data.append(0)
  g['buffers']=[dict(byteLength=len(data))]
  h=json.dumps(g,separators=(',',':')).encode()
  h+=b' '*(-len(h)%4)
  out=OUT/(self.stem+['','-lod1','-lod2'][self.lod]+'.glb')
  out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
  print(out.name,total,len(data),flush=True)

if __name__=='__main__':
 for k in list(map(int,sys.argv[1:])) or range(9):
  for lod in range(3):Model(k,lod).write()
