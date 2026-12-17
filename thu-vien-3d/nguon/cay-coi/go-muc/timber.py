"""Decaying timber. All surfaces are built in mm, Z up. GLBs are metres, Y up."""
from pathlib import Path
import sys,struct,json
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
OUT=Path(__file__).resolve().parents[3]/'tep'
names=['Thân gãy','Thân rỗng','Gốc mục']
slugs=['than-gay','than-rong','goc-muc']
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
  self.k=k;self.lod=lod;self.parts={};self.stem='go-muc-'+slugs[k]
  self.focus={}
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
 def panel(self,key,p,c,mask,flip=False):
  # A missing band on the hollow trunk forms a through-window. A separate
  # torn edge joins the outer and inner rings along every exposed cell.
  n,m=p.shape[:2];i=np.arange(n*m).reshape(n,m)[:-1]
  a=i[mask];b=np.roll(i,-1,axis=1)[mask]
  f=np.vstack([vec(a,b,a+m),vec(b,b+m,a+m)])
  ids,rev=np.unique(f.ravel(),return_inverse=True)
  f=rev.reshape(-1,3)
  self.add(key,p.reshape(-1,3)[ids],f[:,::-1] if flip else f,c.reshape(-1,3)[ids])
 def bark(self,t,a):
  k=self.k
  w=a+.039*sin(7*a+4*t)+.026*sin(9*t+3*a)+.015*cos(22*t+5*a)
  clove=sin(19*w+1.6*sin(7*w+k)+sin(5*t)+.27*sin(63*t+8*a))
  deep=(.5+.5*clove)**7
  grain=(.5+.5*cos(47*w+1.6*sin(25*t+6*a)))**4
  cell=phase(15*t+k,14*cos(a))+sin(57*t+sin(17*a))*sin(12*w)*.39
  block=clip((abs(sin(12*t+2*sin(6*a)+.4*sin(35*a)))-.77)*5)
  worn=clip((phase(6*t+3*k,7*cos(a)+2*sin(a*3))+cell*.4-.24)*3.2)
  fissure=clip(deep*.84+grain*.39+block*.33)
  r=.039*cos(8*a+3*t)+.026*sin(16*w+4*t)+.026*cell-.089*fissure-.055*worn
  c=mix(rgb([0x302016,0x241813,0x30241d][k]),rgb([0x896140,0x79543c,0x77634e][k]),clip(.54+.31*cell+.13*sin(43*w)))
  c=mix(c,rgb([0xb77a44,0x98623d,0x976139][k]),worn*.88)
  # Thin grey-green lichen on areas of bark that have not sloughed off.
  patches=phase(16*t+1.1,12*sin(a)+4*cos(5*a+t))+.3*phase(49*t,24*cos(a))
  c=mix(c,rgb(0x858968),clip((patches-.47)*3.8)*(1-worn)*.69)
  c*=((1-.84*fissure)*(.91+.15*sin(67*w+18*t)))[...,None]
  return r,c
 def disk(self,ring,mid,sign,axis,kind='Endgrain',basin=False):
  m=len(ring);a=np.arange(m)[None,:]*2*pi/m
  r=np.linspace(.017,1,[48,30,15][self.lod])[:,None]
  p=mix(mid,ring,r)
  wav=sin(r*91+1.22*sin(3*a+4*r)+.57*sin(7*a+2*r))
  crack=clip((cos(7*a+1.3*sin(3*a+.6)+.83*r+.21*sin(12*r)+.14*cos(23*r))-.94)*19)*clip((r-.21)*5)
  if not (self.k==2 and sign<0):
   p+=axis*sign*(sin(r*pi)*(wav*1.35-27*crack+3*phase(r*20,20*cos(a))))[...,None]
  c=mix(rgb(0x683416),rgb(0xd19351),clip(.42+.28*r+.19*wav+.14*phase(r*32,23*sin(a))))
  c*=((1-crack*.94)*(1-.69*clip((r-.92)*16)))[...,None]
  if basin:c*=.17+.12*phase(25*r,16*sin(a))[...,None]
  self.surface(kind,p,c,flip=sign>0)
  ids=np.arange(m);f=vec(ids,np.roll(ids,-1),m)
  self.add(kind,np.vstack([p[0],mid]),f if sign>0 else f[:,::-1],c[0].mean(0))
 def trunk(self):
  k=self.k;lod=self.lod
  n,m=[(145,192),(89,120),(49,64)][lod]
  R=[202,248,251][k]
  t=np.linspace(0,1,n)[:,None];a=np.arange(m)[None,:]*2*pi/m
  axis=Z if k==2 else X
  D=radial(a) if k==2 else vec(0,cos(a),sin(a))
  detail,col=self.bark(t,a)
  teeth=(.5+.5*cos(11*a+1.33*sin(5*a+k)+.39*sin(16*a)))**6
  scar=clip(.41+.58*sin(3*a+k)+.46*cos(2*a+1.8))
  teeth*=.23+.77*scar
  chip=sin(a*21+k)+.72*cos(33*a+k)+.59*sin(56*a)+.33*sin(83*a)
  if k==2:
   # Buttresses share the trunk rings down to the contact plane.
   roots=0
   for i,(ang,length,width) in enumerate([(-2.72,1.31,.17),(-1.81,.78,.21),(-.89,.96,.137),(-.09,.77,.27),(.94,1.12,.19),(2.11,.97,.21)]):
    roots+=length*exp((cos(a-ang+.17*sin(4*t+i)) -1)/width**2)
   height=600+89*cos(3*a+.46)+43*sin(5*a)+(7+11*scar)*chip+64*teeth+81*cos(a+1.54)
   z=t*height
   center=vec(0.,0.,z)
   radius=R*(.98-.13*t+.28*(1-t)**4+roots*(1-t)**4.7+.055*sin(5*a+t)+detail)
   inner=R*(.435+.092*sin(5*a+t)+.052*cos(8*a-4*t)+.036*sin(21*a+t)+.086*t)
   q=vec(0,0,153+t*(height-153)-38*t**2*(1+teeth))+D*inner[...,None]
  else:
   L=[1520,1210][k]
   left=36*sin(2*a+.45)+(4+9*scar)*chip+39*teeth+67*cos(a)+16*cos(6*a)
   right=82*cos(a+.45)+28*sin(4*a)+12*cos(6*a)+(5+12*scar)*chip+teeth*(72 if k==0 else 27)
   x=L*(t-.5)+right*t**2-left*(1-t)**2
   bend=x*.044
   center=vec(x,bend,R*.92+x*.025)
   radius=R*(1.09-.17*t+.047*sin(4*a+4*t)+.036*sin(9*t)+detail)
   radius=R+(radius-R)*clip(2.55+3.2*sin(a))
   inner=R*(.54+.065*cos(a*3+4*t)+.046*sin(6*a+t*7)+.035*sin(17*a+2*t)+.023*sin(31*a+4*t))
   xi=x+38*((1-t)**4-t**4)*(1+.43*teeth)
   q=vec(xi,xi*.044+12,R*.92+xi*.025+10)+D*inner[...,None]
  p=center+D*radius[...,None]
  p[...,2]=np.maximum(0,p[...,2])
  col*=(.48+.52*clip(p[...,2]/128))[...,None]
  mask=np.ones((n-1,m),bool)
  if k==1:
   u=(np.arange(n-1)[:,None]+.5)/(n-1)
   v=(np.arange(m)[None,:]+.5)*2*pi/m
   border=((u-.47)/.214)**2+((v-2.44+.13*sin(13*u))/.51)**2
   mask=border>1+.12*sin(61*u+v*6)+.13*cos(v*9)+.07*sin(v*23+19*u)
   # Relax the rim along its two neighbouring boundary edges to break up
   # the stair steps where the damaged patch cuts diagonally across the grid.
   ids=np.arange(n*m).reshape(n,m)
   along=ids[:-1][mask!=np.roll(mask,1,axis=1)]
   across=ids[1:-1][mask[1:]!=mask[:-1]]
   a0=np.r_[along,across];a1=np.r_[along+m,across+1]
   loop=np.r_[a0,a1];neighbors=np.r_[a1,a0]
   for shell in [p,q]:
    flat=shell.reshape(-1,3)
    for step in range(2):
     shift=np.zeros_like(flat)
     np.add.at(shift,loop,flat[neighbors]-flat[loop])
     flat+=.213*shift
  self.panel('Bark',p,col,mask)
  if k==0:
   for side,i in [(-1,0),(1,-1)]:
    mid=center[i].mean(0)-axis*side*66+vec(0,24,17)
    self.disk(p[i],mid,side,axis)
  else:
   lum=.13+.84*(t**5 if k==2 else (2*t-1)**4)
   if k==1:lum=lum+.34*exp(-((t-.47)/.24)**2)*(.5+.5*cos(a-2.4))
   rot=mix(rgb(0x412414),rgb(0x86502e),clip(.42+.34*sin(17*a+3*t)+.26*phase(38*t,26*cos(a))))*lum[...,None]
   self.panel('Rot',q,rot,mask,True)
   if k==2:
    self.disk(p[0],np.zeros(3),-1,Z)
    self.disk(q[0],vec(0,0,112),1,Z,'Rot',True)
   else:
    # Collect directed edges of the broken window, excluding the end rings.
    faces=self.parts['Bark'][0][1]
    used=np.unique(np.concatenate([np.flatnonzero(mask),np.flatnonzero(np.roll(mask,1,1)),np.flatnonzero(mask)+m,np.flatnonzero(np.roll(mask,1,1))+m]))
    edges=np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]))
    _,idx,cnt=np.unique(np.sort(edges,axis=1),axis=0,return_index=True,return_counts=True)
    edges=used[edges[idx[cnt==1]]]
    edges=edges[(edges.min(1)>=m)&(edges.max(1)<(n-1)*m)]
    A=p.reshape(-1,3)[edges];B=q.reshape(-1,3)[edges]
    u=np.linspace(0,1,7)[:,None]
    for pair,deep in zip(A,B):
     strip=mix(pair,deep,u)
     # The exposed fibres bend along the grain, not in separate square tiles.
     strip+=X*(sin(u*pi)*3.2*sin(3*u+pair[:,0]*.016+pair[:,2]*.018))[...,None]
     self.surface('Fracture',strip,mix(rgb(0x905530),rgb(0x42200f),u),wrap=False,flip=True)
   for side,i in ([(1,-1)] if k==2 else [(-1,0),(1,-1)]):
    r=np.linspace(0,1,[29,18,10][lod])[:,None]
    edge=mix(q[i],p[i],r)
    split=clip((cos(9*a+.37*sin(7*r)+sin(4*a)*1.48+.21*sin(14*r))-.88)*10)*clip(1.57-1.49*r)
    stripe=sin(r*38+sin(7*a+2*r)*1.6+cos(11*a))
    edge+=axis*side*(sin(pi*r)*(1.8*stripe-22*split+3.5*chip+3.6*sin(a*41+3*r)))[...,None]
    c=mix(rgb(0x714322),rgb(0xd4a367),clip(.45+.18*stripe+.13*chip+.21*cos(21*a)+.14*r))
    c*=((1-.87*split)*(.35+.65*clip(r*4))*(1-.65*clip(11*r-10)))[...,None]
    self.surface('Endgrain',edge,c,flip=side>0)
  self.p=p;self.mask=mask
 def limb(self,base,tip,radius,seed):
  # Irregular branch collar, tapering wood and a snapped tip.
  axis=unit(tip-base);U=unit(np.cross(axis,Y));V=np.cross(axis,U)
  n,m=[(29,58),(19,36),(12,22)][self.lod]
  a=np.arange(m)[None,:]*2*pi/m;t=np.linspace(0,1,n)[:,None]
  d=cos(a)[...,None]*U+sin(a)[...,None]*V
  chip=.14*sin(5*a+seed)+.056*cos(13*a)+.32*sin(2*a+seed)+.29*(.5+.5*sin(a*9))**8
  dr,col=self.bark(t*.4+seed,a)
  rad=radius*(1-.49*t+.19*cos(4*a)*exp(-4*t)+dr+.19*exp(-((t-.31)/.14)**2))
  if self.k:rad*=1-.85*exp(-10*t)
  p=mix(base,tip,t)+d*rad[...,None]+axis*(radius*chip*t**2)[...,None]
  self.surface('Limbs',p,col)
  ids=np.arange(m)
  self.add('Limbs',np.vstack([p[0],base]),vec(ids,m,np.roll(ids,-1)),col[0].mean(0))
  u=np.linspace(.025,1,[15,10,6][self.lod])[:,None]
  mid=tip-axis*radius*.17
  w=mix(mid,p[-1],u)
  tone=mix(rgb(0x653419),rgb(0xe3ae68),clip(.41+.21*sin(u*29+cos(3*a))+.24*u+.16*sin(13*a)))
  self.surface('Endgrain',w,tone,flip=True)
  self.add('Endgrain',np.vstack([w[0],mid]),vec(ids,np.roll(ids,-1),m),tone[0].mean(0))
 def toes(self):
  # Flared roots continue as tapering toes laid over the contact plane.
  for j,(a,length,bow,rise) in enumerate([(-2.72,697,84,113),(-1.81,534,-45,83),(-.89,631,96,101),(-.09,582,-48,74),(.94,677,-78,103),(2.11,618,96,86)]):
   n,m=[(35,36),(21,24),(13,14)][self.lod]
   u=np.linspace(0,1,n)[:,None]
   v=2*pi*np.arange(m)[None,:]/m
   d=radial(a);w=np.cross(Z,d)
   along=211+(length-211)*u
   meander=bow*(.83*u**2+.15*sin(u*7+j))
   r=(1-u)**1.16
   height=8+rise*r
   width=7+75*r*(1-.39*exp(-8*u))
   base=d*along[...,None]+w*meander[...,None]
   dr,c=self.bark(u*.24+j,v)
   off=dr*1.23+1
   # Keep the underside just clear of the planar base disk to avoid flicker.
   floor=.72+1.3*cos(8*u+j)
   p=base+w*(width*cos(v)*off)[...,None]+Z*(np.maximum(.15,floor)+(height*(.5+.5*sin(v))**1.14)*off)[...,None]
   self.surface('Roots',p,c*(.61+.28*sin(v))[...,None],ends=True)
 def strips(self):
  # Curl strips of exposed bark up from the actual triangles, keeping the
  # first two rows buried and the last row split into weathered fibres.
  k=self.k;g=np.random.default_rng(311+k)
  n,m=self.p.shape[:2]
  occupied=[]
  for i in range([67,45,24][self.lod]):
   t0=g.uniform(.09,.78);a0=g.uniform(-pi,pi) if k==2 else g.uniform(.26,3.23)
   length=g.uniform(.067,.21);width=g.uniform(.026,.104)
   u=np.linspace(0,1,[15,10,6][self.lod])[:,None];v=np.linspace(-1,1,[7,5,3][self.lod])[None,:]
   if any(abs(np.angle(exp(1j*(a0-b))))<width+w+.087 and t0<z+l+.04 and t0+length>z-.04 for z,b,l,w in occupied):continue
   occupied.append((t0,a0,length,width))
   t=(t0+length*u*(.92+.064*sin(3*v+i)*u**2))*(n-1)
   a=(a0+width*v*(1-.19*u))*m/(2*pi)
   I=t.astype(int);J=np.floor(a).astype(int)%m
   if not self.mask[I,J].all():continue
   A=self.p[I,J];B=self.p[I+1,J];C=self.p[I,(J+1)%m];E=self.p[I+1,(J+1)%m]
   x=(t-I)[...,None];y=(a-np.floor(a))[...,None]
   w=A+(B-A)*x+(C-A)*y+(E-B-C+A)*np.maximum(0,x+y-1)
   normal=radial(a*2*pi/m) if k==2 else vec(0,cos(a*2*pi/m),sin(a*2*pi/m))
   lift=g.uniform(9,32)*(u**2-.12+.19*sin(u*pi))*(1+.17*v+.21*v**2)
   w+=normal*lift[...,None]
   col=mix(rgb(0x493020),rgb(0xa5764b),clip(.21+.34*u+.14*cos(6*v+i)+.14*sin(4*u+v)))
   self.surface('Flakes',w,col,wrap=False)
 def colony(self):
  # Select exact barycentric points on upward and side-facing bark.
  k=self.k;lod=self.lod;g=np.random.default_rng(421+17*k)
  p,f,c=self.parts['Bark'][0]
  tri=p[f];cent=tri.mean(1)
  norm=unit(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]))
  x,y,z=cent.T
  wet=phase(x*.011+1.7*k,y*.019+z*.006)+.43*phase(y*.039,x*.034+z*.025)
  if k==2:wet+=.74*exp(-z/182)+.23*sin(5*np.arctan2(y,x))
  else:wet+=.51*norm[:,2]-.25
  valid=(norm[:,2]>-.34)&(z>28)
  pool=np.flatnonzero(valid&(wet>.27))
  # A coherent carpet with bright shoots along its borders.
  green=mix(rgb(0x283314),rgb(0x576c25),clip(.49+.35*phase(x*.078,y*.068+z*.09)))
  colors=np.zeros_like(c);weight=np.zeros(len(c))
  for j in range(3):
   np.add.at(colors,f[:,j],mix(c[f[:,j]],green,clip((wet-.22)*3)*valid))
   np.add.at(weight,f[:,j],1.)
  self.parts['Bark'][0]=(p,f,colors/weight[:,None])
  count=[5100,2250,820][lod]
  ids=g.choice(pool,count)
  points=(tri[ids]*g.dirichlet([2,2,2],count)[:,:,None]).sum(1)
  N=norm[ids];U=unit(np.cross(N,vec(.12,.24,.97)));V=np.cross(N,U)
  spin=g.uniform(0,2*pi,(count,1));D=U*cos(spin)+V*sin(spin);S=np.cross(N,D)
  size=g.uniform(4,14,(count,1))*(.64+.62*clip(wet[ids,None]))*[1,1.32,1.69][lod]
  root=points-N*1.3;tip=points+size*(N+.36*D+.31*Z)
  mid=points+size*(N*.47+.09*D)
  side=S*size*.29
  verts=np.stack([root,mid-side,points+N*.74,mid+side,tip],1)
  faces=np.array([[0,1,2],[0,2,3],[1,4,2],[2,4,3]])+5*np.arange(count)[:,None,None]
  green=mix(rgb(0x39501c),rgb(0xaab846),clip(.46+.21*phase(points[:,0]*.047,points[:,2]*.078)+g.uniform(-.4,.39,count)))
  colors=green[:,None,:]*np.array([.15,.52,.39,.71,1.13])[None,:,None]
  self.add('Moss',verts,faces,colors)
  for j in range([93,36,0][lod]):
   i=j*3
   h=N[i]+Z*.62
   line=points[i]+np.array([-1.6,8,17,21])[:,None]*h+D[i]*np.array([0,1,3,6])[:,None]
   self.tube('Spores',line,[.54,.45,1.4,.61],rgb(0xad6823),4)
 def conks(self):
  # Small overlapping brackets positioned on a patch of damp bark.
  if self.k!=1:return
  for j,(x,z,R) in enumerate([(-366,247,77),(-437,196,57),(-324,146,44),(-393,93,33),(-472,164,27)]):
   p=self.parts['Bark'][0][0]
   root=p[np.argmin((p[:,0]-x)**2+(p[:,2]-z)**2+np.maximum(0,p[:,1]+100)**2)]
   a=np.arange([62,38,22][self.lod])[None,:]*2*pi/[62,38,22][self.lod]
   r=np.linspace(.016,1,[17,11,6][self.lod])[:,None]
   s=r*(1+.06*sin(a*5+j)+.029*cos(13*a))
   t=r+.035*sin(7*a+j)*r
   plane=root+R*vec(s*sin(a),-s*(.7*cos(a)+.47),.13*(1-r*r)+.074*sin(3*a+j)*r*r+.025*sin(11*a)*r)
   color=ramp(t,[(0,0x542e17),(.29,0x9b5c2d),(.41,0x60331a),(.56,0xad6b34),(.67,0x764122),(.82,0xb37334),(.94,0xd9a45a),(1,0xf7ddac)])
   lower=plane-Z*(R*(.22-.157*r))[...,None]
   rim=(plane[-1:]+lower[-1:])*.5+R*.018*vec(sin(a),-cos(a),0)
   self.surface('Conks',np.vstack((plane,rim,lower[::-1])),np.vstack((color,color[-1:],np.broadcast_to(rgb(0xc79d6e),color.shape))),ends=True,flip=True)
 def build(self):
  self.trunk()
  branches=[
   [([-257,12,236],[-394,-93,582],104),([198,20,232],[271,228,429],80),([392,-74,192],[454,-247,254],66)],
   [([352,113,427],[441,145,540],77)],
   [([-176,96,366],[-335,164,495],104)]][self.k]
  for i,(base,tip,R) in enumerate(branches):self.limb(np.array(base),np.array(tip),R,i)
  if self.k==2:self.toes()
  self.strips();self.colony();self.conks()
  self.focus=dict(zip(('end','detail','base'),[
   [[754,0,194,697],[-344,-72,454,632],[354,-174,176,694]],
   [[589,0,216,737],[-24,-186,331,820],[-379,-235,206,498]],
   [[0,0,570,905],[-71,-158,389,735],[116,-254,92,926]]][self.k]))
 def write(self):
  self.build()
  data=bytearray()
  g={'asset':{'version':'2.0','generator':'Bach Nong Chi / Decaying timber 1'},'scene':0,'scenes':[{'nodes':[]}],
     'meshes':[],'nodes':[],'materials':[],'bufferViews':[],'accessors':[],
     'extras':{'form':self.stem,'title':names[self.k],'level':self.lod,'focus':{k:list(np.array(v)[[0,2,1,3]]*[.001,.001,-.001,.001]) for k,v in self.focus.items()}}}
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
   g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.64 if name in ('Rot','Moss','Conks') else .89)))
   total+=len(f)
  while len(data)%4:data.append(0)
  g['buffers']=[dict(byteLength=len(data))]
  h=json.dumps(g,separators=(',',':')).encode()
  h+=b' '*(-len(h)%4)
  out=OUT/(self.stem+['','-lod1','-lod2'][self.lod]+'.glb')
  out.write_bytes(struct.pack('<4s3I4s',b'glTF',2,len(h)+len(data)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(data),b'BIN\0')+data)
  print(out.name,total,len(data),flush=True)

if __name__=='__main__':
 for k in list(map(int,sys.argv[1:])) or range(3):
  for lod in range(3):Model(k,lod).write()
