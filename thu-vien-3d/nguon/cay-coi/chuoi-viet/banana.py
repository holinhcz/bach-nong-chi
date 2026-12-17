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
 if name in ('Trunk','Sheaths','Leaves','Fruit','Flower'):
  if UV is None or UV[0] is None:
   if name=='Leaves':UV=np.stack([np.full(len(V),.53),V[:,2]*.57],1)
   elif name in ('Flower','Fruit'):UV=np.stack([.914+.074*np.sin(V[:,0]*15+V[:,1]*9),V[:,2]*2.76+V[:,1]*.75],1)
   else:UV=np.stack([.718+.086*np.sin(V[:,0]*12+V[:,1]*8),V[:,2]*.61],1)
  elif name in ('Trunk','Sheaths'):
   UV=np.array(UV);UV[:,0]=.627+.51*(UV[:,0]-.62)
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
# Ranges of triangles used to validate the exported mesh directly in Blender.
marks={name:[] for name in ['Leaves','Ribs','Sheaths','Trunk']}
def tag(name,serial,i):
 marks[name].append([sum(len(p[1]) for p in groups.get(name,[])),serial,i])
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
 radius=(.148 if small else .174 if young else .187)*scale
 def core(t):return base+Z*(H*t)+lean*max(t,0)**1.78
 def size(t):return radius*(1.025-.43*t+.37*exp(-t*14)+.049*sin(t*8.3))
 crown=core(1)
 tag('Trunk',serial,0)
 n=quality(23,14,9)
 def stem_point(t,x):
  a=x*tau
  p=core(t)+vec(a)*size(t)*(1+.026*sin(7*a+4*t)+.01*sin(17*a-t))
  c=mix(rgb(0x735032),rgb(0xADBD58),smooth(t*1.31))*(.81+.12*cos(a*11+t*6)+.075*cos(4*a))
  return p,c,(.64+.344*x,t*1.68)
 surface('Trunk',steps(quality(16,9,5)),steps(n+1),stem_point)
 # The short rootstock flares out at ground level. The mother sends out two runners.
 def corm(t,w):
  a=w*tau
  p=base+vec(a)*radius*(1.02+.456*(1-t)**1.7+.057*sin(6*a)*(1-t))+Z*radius*(1.13*t-.067)
  return p,mix(rgb(0x493322),rgb(0x735030),t)*(.9+.12*sin(12*a)),(.65+.31*w,.75*t)
 surface('Trunk',steps(quality(11,7,4)),steps(n+1),corm)
 if var==4 and not serial:
  for tip in [pt(-.46,.083,0),pt(-.038,-.426,0)]:
   path=[mix(base,tip,t)-Z*(.046+.026*sin(pi*t)) for t in steps(6)]
   rod('Trunk',path,np.linspace(.171,.084,6),rgb(0x694424),quality(10,7,4))
 # Shallow adventitious roots radiate from the underground corm.
 rngroot=random.Random(initial+707).uniform
 for k in range(quality(19,12,7) if not serial else quality(10,7,4)):
  a=phase+2.39996*k+rngroot(-.19,.19);d=vec(a);b=vec(a+pi/2)
  r=radius*rngroot(1.65,2.84);height=radius*rngroot(.27,.67)
  curve=radius*rngroot(-.48,.51);thick=radius*rngroot(.043,.092)
  ts=steps(quality(10,6,4))
  path=[base+d*mix(radius*.85,r,t)+b*(curve*t*t+.015*scale*sin(10*t+k))+Z*(height*(1-t)**3+.015*scale*sin(t*pi*2+k)-.016*t*scale) for t in ts]
  rod('Trunk',path,thick*(1-.91*ts),mix(rgb(0x573822),rgb(0xaa7943),rngroot(.12,.7)),quality(6,4,3))
 # Overlapping sheath margins and ragged old leaves curl away at the foot.
 for k in range(11):
  tag('Sheaths',serial,k)
  seed(initial+k*19+34)
  a=k*2.4+phase
  t0=0 if k<7 else R(.19,.48)
  h=min(.928,(.29+.081*k)*R(.83,1.03))
  width=R(.7,1.11)
  peel=R(.027,.09) if k<6 else .025
  def sheath(q,w):
   t=mix(t0,h,q)-(.048*w*w+.021*w+.007*sin(17*w+k))*q**5
   ang=a+.29*t+.106*sin(t*3+a)+w*width*(.985-.68*q**4)
   off=(.025+.018*cos(w*pi*.87)+.011*cos(ang*10+4*t)+peel*q**7+.014*k/10-.135*abs(w)**6-.123*(1-q)**7)
   p=core(t)+vec(ang)*size(t)*(1.03+off-.139*q**9*(k>=6))
   tint=mix(rgb(0x865235),rgb(0x9BA947),smooth(1.45*t+.055*k-.23))
   tint=mix(tint,rgb(0xD29A54),(.25+.55*(k<6))*abs(w)**7)
   c=tint*(.82+.17*cos(5*w+.38)+.075*cos(13*w+3*t)+.087*sin(a))
   if young:c=mix(c,rgb(0x91AE48),.44+.26*t)
   return p,c,(.8+.148*w,1.73*t+.34*k)
  surface('Sheaths',steps(quality(16,9,5)),np.linspace(-1,1,quality(15,9,5)),sheath)
 for k in range(1 if small else 3 if young else quality(5,4,3)):
  tag('Sheaths',serial,20+k)
  seed(initial+62+k)
  a=phase+2.4*k
  z=H*R(.24,.47) if small else H*R(.35,.84)
  r=R(.053,.108)*scale if young else R(.098,.206)*scale
  span=R(.21,.46)
  end=max(.025,z-H*R(.23,.48))
  def dryskin(t,w):
   theta=a+.086*sin(5*t+a)+w*span*(1-.52*t*t)
   h=max(.004,mix(z,end,t)+.017*scale*w*sin(12*t+w)+t**5*scale*(.068*sin(9*w+k)+.027*cos(19*w)+.013*sin(32*w)))
   p=core(h/H)+vec(theta)*(size(h/H)*(.923+.16*sin(3*t)) +r*(.61*sin(2.59*t)+.33*t)+scale*.013*t*sin(8*w+3*t))
   return p,mix(rgb(0x785037),rgb(0xA97D49),.51+.36*sin(12*w+2*t)+.12*t),(.77+.121*w,t)
  surface('Sheaths',steps(quality(17,10,6)),np.linspace(-1,1,quality(13,7,5)),dryskin)
  if lod<=1:
   for j in range(10 if not lod else 3):
    w=R(-.93,.93)
    path=[dryskin(t,w)[0]+vec(a)*(.003*scale) for t in np.linspace(.03,1,9)]
    path.extend([path[-1]+(vec(a)*.019-Z*.048)*scale,path[-1]+(vec(a)*.014-Z*R(.071,.19))*scale])
    path=[pt(x,y,max(.004,z)) for x,y,z in path]
    rod('Sheaths',path,np.linspace(.0039,.00064,len(path))*scale,pick([rgb(0x68412C),rgb(0xC69B60)]),3)
  if not small and k<3:
   # Short, cut sheath scar with pale cross-section and a torn edge.
   e=vec(a);b=vec(a+pi/2)
   root=core(z/H)+e*size(z/H)*.87
   blade=root+scale*(e*.102+Z*.127)
   caprod('Sheaths',[root,root+scale*(e*.047+Z*.082),blade],scale*np.array([.079,.061,.045]),rgb(0x856033),quality(9,6,4))
   caprod('Sheaths',[blade-.005*scale*Z,blade+.004*scale*Z],scale*np.array([.046,.042]),rgb(0xC39C63),quality(9,6,4))
 # Each rachis is sampled from the same arc as its two blade halves.
 for i in range(num):
  tag('Ribs',serial,i)
  tag('Leaves',serial,i)
  seed(initial+127*i+191)
  youth=i/(num-1)
  angle=phase+i*2.39996+R(-.145,.145)
  diff=(angle+.72+pi)%tau-pi
  if mode and abs(diff)<.67:angle+=copysign(.73-abs(diff),diff)
  if small and i==0:angle-=.39
  if var==2 and i==6:angle+=.23
  D=vec(angle);B=vec(angle+pi/2)
  if i==num-1:lastAngle=angle
  lift=R(-.085,.085)+.105+1.31*youth**1.17+(.28 if small else .152 if young else 0)
  flexibility=R(.87,1.11)
  length=scale*R(2.45,2.86)*(1-.22*(2*youth-1)**2)
  stalk=R(.39,.72)*scale
  width=R(.39,.513)*scale*(1-.21*youth)*(.91 if young else 1)
  twist=R(-.57,.57);swivel=R(-.19,.19)
  if not mode:lift=min(lift,1.26+.046*sin(i*2))
  if serial==1 and i>=num-2:lift-=.135
  if var==4 and serial==0 and i==0:lift+=.321
  if var==2:lift+=.068*sin(i*1.97)
  if var==1:swivel+=.087*cos(angle)
  # A stiff midrib carries a broad blade. Gravity bends its distal third most.
  # Older basal leaves hang lower; the rolled centre spear is independent.
  senescent=(1-smooth(youth/.38))*(.36 if young else 1.)
  unfolding=smooth((youth-.58)/.42)
  lift=.68*lift-.165+.255*unfolding+.035*sin(2.06*i+phase)
  if young:lift+=.065
  bend=(.57+.58*senescent-.32*unfolding)*flexibility
  # Each flat blade can bank as a whole, without curling its two margins.
  bank=.112*sin(phase+i*1.81)+.063*cos(angle*.81)
  twist*=.66+.18*senescent
  width*=1.054-.035*unfolding
  lift-=.129*senescent+.028*sin(phase+i*1.13)
  swivel*=.71
  start=.811+.175*youth
  foot=core(start)
  root=foot+D*size(start)*.739
  p0=root+D*stalk*(.79*cos(lift)+.155)+Z*stalk*(.54+.55*sin(lift))
  # Sample a unit tangent by arc length. The same curve drives ribs and both half-blades at all LODs.
  def tilt(t):
   return lift-bend*(.23*t+.77*t**2.35)
  ts=steps(193)
  slopes=tilt((ts[:-1]+ts[1:])*.5)
  distance=length/(len(ts)-1)
  radii=np.r_[0,np.cumsum(np.cos(slopes))*distance]
  heights=np.r_[0,np.cumsum(np.sin(slopes))*distance]
  from functools import lru_cache
  @lru_cache(None)
  def point(t):
   return p0+D*np.interp(t,ts,radii)+Z*np.interp(t,ts,heights)+B*length*swivel*t*t
  guide1=root+D*.062*scale+Z*.292*scale
  guide2=p0-(D*cos(lift)+Z*sin(lift))*.31*stalk
  def joint(t):
   return root*(1-t)**3+3*t*(1-t)**2*guide1+3*t*t*(1-t)*guide2+p0*t**3
  # Flared channel from a sheath into the base of each petiole.
  def shoulder(t,w):
   e=vec(angle+w*.69*(1-.57*t))
   low=core(start-.177*(1-.3*w*w)) + e*size(start-.177)*.942
   # Wrap the upper sheath around the cupped petiole. Taper the edge into the rib.
   u=t**1.22
   high=joint(.47-.17*w*w)+scale*(B*w*.042+D*.024*(1-.87*w*w))
   p=mix(low,high,u)+D*scale*(.056*sin(pi*u))+B*scale*w*.027*sin(pi*u)
   c=mix(rgb(0x718339),rgb(0x9FAA49),t)*(.89+.11*cos(7*w)+.069*sin(13*w))
   return p,c,(.79+.13*w,.69*t)
  surface('Sheaths',steps(quality(16,9,5)),np.linspace(-1,1,quality(11,7,4)),shoulder)
  path=[foot]+[joint(t) for t in steps(quality(12,8,5))]+[point(t) for t in steps(quality(64,34,20))[1:]]
  rr=[.072]+list(np.linspace(.07,.033,quality(12,8,5)))+list(np.linspace(.033,.003,quality(64,34,20))[1:])
  rib=mix(rgb(0x899747),rgb(0xC2CA6A),youth)
  rod('Ribs',path,np.array(rr)*scale,rib,quality(10,7,5))
  if not lod:
   # Two raised lips on the petiole.
   for direction in [-1,1]:
    rod('Ribs',[joint(t)+direction*B*scale*(.057-.029*t)+Z*.022*scale for t in steps(7)],np.linspace(.021,.004,7)*scale,rib*1.06,4)
  shade=R(.91,1.07)
  tint=mix(rgb([0x488344,0x2D6645,0x386E3A,0x456D35,0x306440][var]),rgb(0x85AE48),youth**2)*shade
  if i==0 and not young:tint=rgb(0x91813C)
  for side in [-1,1]:
   seed(initial+i*117+side*23+84)
   tears=round((1-youth)**1.26*R(4,11)) if not young else int(i==0)
   gaps=[]
   for j in range(tears*3):
    x=R(.102,.934)
    if all(abs(x-y)>.033 for y in gaps):gaps.append(x)
    if len(gaps)==tears:break
   gaps.sort()
   if lod==2:gaps=gaps[::2]
   cuts=[0]+gaps+[1]
   for k,(left,right) in enumerate(zip(cuts,cuts[1:])):
    drop=R(-.036,.093)*(1-youth)*(.42+.58*senescent)
    cut=R(.048,.58)
    trim=R(.015,.16)*(1-youth) if tears else 0
    def blade(t,w):
     a=tilt(t)
     arch=-D*sin(a)+Z*cos(a)
     roll=twist*t**1.16+bank*smooth(t*3.4)+.039*sin(7*t+angle)
     across=side*(B*cos(roll)+arch*sin(roll))
     up=arch*cos(roll)-B*sin(roll)
     u=sin(pi*(.001+.998*t))**.42
     margin=.99+.028*sin(18*t+angle+side)+.016*sin(51*t+side)+.009*sin(97*t+angle)
     sw=width*u*(1.065-.127*t)*margin
     sw*=1-trim*smooth((w-cut)/(1-cut))
     ragged=(1-youth)**1.2*(.48 if young else 1)
     sw*=1-ragged*w**6*(.026+.021*sin(132*t+1.81*side+i)+.016*cos(223*t+angle))
     gap=smooth((w-cut)/(1-cut))
     tip=1 if t==left and k>0 else -1 if t==right and right!=1 else 0
     split=tip*gap*scale*(.004+.008*(1-youth)+.006*sin(39*t+side))
     reach=D*cos(a)+Z*sin(a)
     # Narrow relief at the rib, a flat lamina and a slight weathered margin.
     fold=.049*(1-exp(-9*w))-(.076+.072*senescent+.016*sin(angle+side))*w*w
     fold+=.024*sin(13*t+angle)*w+.017*sin(47*t+side)*w*w
     fold+=.016*sin(63*t+.55*w+angle)*w+.009*cos(143*t+w)*w*w
     fold+=ragged*(.038*sin(t*86+side)+.022*cos(t*184))*w**6
     offset=across*w*sw+up*sw*fold+reach*(.205*sw*w+split)
     p=point(t)+offset-Z*(drop*gap*sw*1.9)
     val=(.87+.13*sin(t*pi)+.063*sin(36*t+angle)+.036*sin(74*t+side))*(.81+.26*sin(w*2.7))
     color=tint*val
     edge=smooth((w-.92)*13)*(.26+.28*(1-youth)+.16*sin(t*34))
     color=mix(color,rgb(0xA4AC51),edge*.72)
     old=(1-youth)**2*(.21 if young else 1.)
     dry=smooth((w-.71)*4+.47*sin(23*t+angle+side)+.21*sin(48*t+2*side))
     color=mix(color,rgb(0xBE963C),.66*dry*old)
     color=mix(color,rgb(0x784529),old*smooth((w-.88)*7+.45*sin(25*t+side)+.26*cos(68*t)))
     if i<3 and not young:
      color=mix(color,rgb(0xAD783A),smooth(12*(t-.916))*.81+(.54 if i==0 else .21)*smooth(18*(w-.94))*(.5+.45*sin(23*t+side)))
     stress=ragged*smooth((w-.80)*6)*(.48+.46*sin(61*t+angle+side))
     color=mix(color,rgb(0x855025),stress*.57)
     if tip:
      color=mix(color,rgb(0xb18a4b),.56*gap*(.4+ragged*.55))
     return p,color,(.012+.59*w,t+.031*i+.027*side)
    rows=steps(max(3,1+round((right-left)*quality(80 if not serial else 58,40,18))))*(right-left)+left
    rows[0]=left;rows[-1]=right
    surface('Leaves',rows,steps(quality(10 if not serial else 8,6,4)),blade,side==1)
    # Short torn fibres grow out of the frayed margins of the oldest blades.
    if i<3 and not young and right<1 and lod<=1:
     for slot in range(3 if not lod else 1):
      w=1-(1+slot)/quality(9,5,3)
      p,col,_=blade(right,w)
      d=unit(blade(right,1)[0]-p)
      h=(.037+.026*cos(12*k+slot))*scale
      rod('Leaves',[p-d*.002*scale,p+d*h*.62-Z*h*.37,p+d*h-Z*h*(.81+.16*slot)],scale*np.array([.0025,.0016,.00054]),mix(col,rgb(0xB28A50),.63),3)
 # New cigar leaf, rolled around its own rising axis.
 if not mode:
  tag('Leaves',serial,99)
  A=vec(lastAngle+pi-.44)
  def spear(t,q):
   a=8.52*q+1.6*t-1.63*t*t*q
   r=(.026+.054*q+.153*q**3*t**2.6)*scale*(1-.954*t**7)
   p=core(.94)+Z*scale*((2.39 if small else 2.23)*t-.57*t**3*q**2)+A*scale*.36*t*t+X*scale*(-.29 if small else -.2)*t**4+vec(a)*r
   return p,mix(rgb(0x70A83B),rgb(0xD1DF67),.32*q+.61*t),(.01+.58*q,t)
  surface('Leaves',steps(quality(26,15,9)),steps(quality(26,15,9)),spear)
 if mode:bunch(crown,scale,mode,initial)
 seed(initial+17)
 # Patchy grass growing between fallen leaves, with room around the rhizome.
 if not serial:
  for m in range(1 if young else 2):
   az=phase+1.53+m*2.47
   p=base+vec(az)*scale*(.39+.053*m)
   for z in range(3):
    def sucker(t,w):
     d=vec(az+z*2.4)
     a=az+z*2.4+w*(1.9-.6*t)
     h=(.19+.067*z+.057*m)*scale
     x=p+Z*h*(t-.12*w*w*t)+vec(a)*scale*(.064-.009*z)*(1-.981*t**3)+d*scale*.105*t**2
     return x,mix(rgb(0x764730),rgb(0xA8BD54),t)*(.99+.13*cos(w*7)),(.67+.11*(w+1),t)
    surface('Sheaths',steps(quality(10,7,5)),np.linspace(-1,1,quality(13,7,5)),sucker)
 for k in range(quality(12,7,4) if not serial else quality(4,3,2)):
  a=phase+1.87*(k%3)+R(-.38,.42);D=vec(a);B=vec(a+pi/2)
  p=base+D*R(.32,.79)*scale
  for j in range(quality(6,4,3)):
   d=vec(R(0,tau));h=scale*R(.054,.19)
   v=p+d*h*.25
   emit('Grass',[v-Z*.016-B*.009*scale,v-Z*.016+B*.009*scale,v+Z*h*.72+d*h*.44,v+Z*h*.89+d*h*.86],[[0,1,2],[2,1,3]],[rgb(c) for c in [0x514426,0x615430,0x74842E,0xA8AF42]])
 seed(initial+923)
 for j in range(2 if young else 6):
  d=vec(phase+j*1.84+R(-.45,.51));b=np.cross(Z,d)
  start=base+d*R(.16,.39)*scale
  length=R(.29,.93);hue=pick([0x684631,0x8E6441,0x826829,0xB08949])
  def scraps(t,w):
   p=start+scale*(d*(length*t+.041*w)+b*(.157*w*(1-.74*t)+.12*sin(4*t))+Z*(.024+.01*sin(t*7+2*w)+.014*w*w*cos(t*12)))
   p[2]=scale*(-.003+.052*(sin(pi*t)**1.3)*(.45+.52*w*w+.18*sin(11*t+w))+.007*w*w*sin(t*13+j))
   return p,rgb(hue)*(.8+.26*cos(w*7)+.11*sin(14*t)),None
  surface('Litter',steps(quality(12,7,4)),np.linspace(-1,1,quality(7,4,3)),scraps)
def bunch(origin,s,stage,key):
 A=vec(-.72);B=vec(.85)
 def bend(t):return origin+s*(A*(1.08*sin(t*pi/2))+Z*(.43*sin(t*pi)-.156*t)+B*.043*sin(pi*t))
 elbow=bend(1)
 def down(h):
  # The younger flower stalk bends less under its own weight.
  if stage==1:return elbow+s*(A*(.073*sin(h*2.29)+.026*h)+B*.019*sin(h*2.85)-Z*h)
  return elbow+s*(A*(.075*sin(h*2.29)+.108*h)+B*.031*sin(h*2.85)-Z*h)
 count=[0,0,8,6][stage]
 heights=[.159+sum(.184-.0049*k for k in range(j)) for j in range(count)]
 depth=heights[-1]+.274 if count else .207
 path=[origin-Z*s*.15]+[bend(t) for t in steps(quality(22,12,7))]+[down(h) for h in np.linspace(0,depth,quality(22,13,7))[1:]]
 # Continuous transition from rachis to receptacle, including the flower-only tree.
 neck=down(depth)
 path=[p for p in path if p[2]>neck[2]+.061*s or np.linalg.norm(p-neck)>.4*s]
 path.extend([down(depth-u) for u in [.059,.032,.011,0,-.014,-.034,-.073]])
 sides=quality(18,11,7)
 rod('Stalk',path,s*np.r_[np.linspace(.077,.034,len(path)-7),.034,.035,.039,.048,.058,.054,.024],rgb(0x78933D),sides)
 coll=groups['Stalk'][-1]
 gradient=np.array([mix(rgb(0x78933D),rgb(0x852439),smooth((i-len(path)+7)/5)) for i in range(len(path))])
 groups['Stalk'][-1]=(coll[0],coll[1],np.repeat(gradient,sides,axis=0),coll[3])
 for j,h in enumerate(heights):
  # Each hand has a swollen collar. Two interleaved arcs differ in height and reach.
  q=j/(count-1)
  number=13-j//3
  center=down(h)
  offset=-1.16+.68*cos(j*2.41+stage)+.14*sin(j*1.763+stage)
  span=5.29-.13*q+.117*cos(j)
  taper=1.035-.204*q+.026*sin(j*1.27)
  size=taper*s
  rod('Stalk',[center+size*Z*r for r in [-.043,-.021,.015,.047]],np.array([.036,.092,.094,.035])*size,rgb(0x63782E),quality(16,10,7))
  for k in range(number):
   seed(key+421*j+29*k)
   u=k/(number-1)-.5
   a=offset+span*u+R(-.016,.016)
   D=vec(a);side=vec(a+pi*.5)
   outer=k%2==0
   length=R(.966,1.047)*(1-.064*(2*u)**2)*(1.125 if outer else .922)
   roll=.005*cos(u*5+j)-.009*(outer-.5)+.003*sin(a)
   height=R(.989,1.065) if outer else R(.882,.964)
   if stage==3 and j==2:height*=.89
   drift=R(-.012,.012)
   yellow=np.clip(.93-1.48*q+.116*cos(a)+R(-.16,.14),0,1) if stage==2 else R(0,.14)
   tint=mix(rgb(0x75923D),rgb(0xFFCE49),yellow)*R(.93,1.09)
   thick=R(.033,.038)
   # A curved neck, five faint longitudinal ridges and a narrow blossom scar.
   T=[(.062,0,.3),(.096,-.01,.378),(.128,-.017,.59),(.163,-.017,.79),(.195,-.006,.94),(.221,.007,1),(.248,.027,1),(.269,.05,.964),(.285,.076,.932),(.296,.105,.82),(.3,.125,.669),(.298,.14,.43),(.295,.147,.18)]
   T=[T[idx] for idx in (range(13),[0,2,4,6,8,10,12],[0,3,6,9,12])[lod]]
   n=quality(12,7,4)
   pts=np.array([center+size*(D*x*length+Z*(z*height+roll)+side*drift*(x/.3)**2) for x,z,r in T])
   forw=norm(np.gradient(pts,axis=0))
   axis=norm(np.cross(forw,side));across=np.cross(axis,forw)
   angles=np.arange(n)[None,:]*tau/n
   b=np.linspace(0,1,len(T))[:,None]
   r=np.array([r for x,z,r in T])[:,None]*thick*size
   ridge=np.cos(5*angles+.54*b+.32*k)
   shell=pts[:,None,:]+(axis[:,None,:]*np.cos(angles)[...,None]+across[:,None,:]*np.sin(angles)[...,None])*(r*(1+.053*ridge))[:,:,None]
   shade=(.76+.24*np.sin(pi*b*.83)**.75)*(.965+.062*ridge+.053*np.cos(angles))
   col=tint*shade[:,:,None]
   col=mix(col,rgb(0x577031),(.39*(1-b)**4+.18*b**9)[:,:,None])
   # Use the fruit arc for the long UV axis to prevent spots stretching along the bend.
   uv=np.stack([.913+.078*np.cos(angles+.22*k)+np.zeros_like(b),.68*b+.11*k+.18*j+.032*np.sin(angles)],axis=2)
   emit('Fruit',shell,rings(len(T),n),col.reshape(-1,3),UV=uv)
   emit('Fruit',np.vstack([shell[-1],pts[-1]]),[[ii,(ii+1)%n,n] for ii in range(n)],tint*.73)
   v=forw[-1]
   caprod('Fruit',[pts[-1]-.006*size*v,pts[-1]+.005*size*v,pts[-1]+.012*size*v-D*.003*size],np.array([.007,.005,.002])*size,rgb(0x492B1C),quality(6,4,3))
 # Long tapered heart. Outer bracts turn back as the cream flowers open.
 neck=down(depth)
 size=s*(1.095 if stage==1 else .631)
 def axis(t):return neck+size*(.064*A*t*t-Z*.614*t)
 for i in range(quality(9,7,5)):
  a=i*2.399
  def bud(t,w):
   angle=a+w*1.54+.44*t
   r=(.039*(1-t)+.141*sin(pi*t**.66)**.82+.001)*(1+.045*cos(w*pi))*(1-.048*i)
   z=t+.106*(1-w*w)*sin(pi*t)*(.4+i*.1)
   p=axis(z)+size*vec(angle)*r
   c=mix(rgb(0x511537),rgb(0xB93046),.48*t+.35*abs(w)**5+.083*cos(9*w)+.065*sin(22*w))
   c=mix(c,rgb(0xDC7257),.31*abs(w)**8+.135*t**8)
   return p,c*(1-.036*i)*(.95+.044*cos(57*w+2*t)),None
  surface('Flower',steps(quality(23,14,8)),np.linspace(-1,1,quality(19,11,7)),bud,True)
 for i in range(4 if stage==1 else 2):
  a=-1.38+2.4*i
  D=vec(a);B=vec(a+pi/2)
  def bract(t,w):
   reach=.021+(.439-.038*i)*t-.19*t**4
   width=.141*(sin(pi*(.007+.986*t))**.665)
   rise=-.117*sin(pi*t)+(.039+.042*i)*t*t+.051*w*w*sin(t*pi)-.03*i+.024*w*t+.016*sin(i*3.13+2*w)*t
   p=neck+size*(D*reach+B*width*w+Z*rise)
   c=mix(rgb(0x75153B),rgb(0xEA5A56),.068+.49*t+.25*w*w+.063*cos(13*w))
   return p,c*(.98+.067*cos(w*36+.29*t))*(1+.18*abs(w)**6),None
  surface('Flower',steps(quality(21,13,8)),np.linspace(-1,1,quality(17,11,6)),bract)
  # Pale individual flowers emerge beneath each unfurling bract.
  for j in range(quality(10,8,6)):
   seed(key+38*i+19*j)
   e=vec(a+mix(-.77,.77,j/(quality(10,8,6)-1))+R(-.033,.033));cross=np.cross(Z,e)
   p=neck-Z*size*(.026+.024*i+.008*sin(8*j))
   start=p+size*(.111*e-.084*Z)
   opening=R(.18,1)
   q=start+size*((.039+.034*opening)*e-R(.033,.06)*Z)
   end=q+size*(.012*e-.037*Z)
   tint=mix(rgb(0xD6A451),rgb(0xFFEFBA),opening)
   caprod('Flower',[p,start,q,end],np.array([.012,.014,.012,.004])*size,tint,quality(7,5,3))
   for k in range(quality(4,3,2)):
    phi=k*1.5708+.44*j
    d=e*cos(phi)+cross*sin(phi);lateral=np.cross(Z,d)
    def petal(t,w):
     width=.0096*sin(pi*(t*.99+.005))**.58
     c=mix(tint,rgb(0xFFF4D6),.23+.68*t)
     pos=mix(q,end,t)+size*(d*(.006+.009*t+.013*opening*t**4+.003*w*w)+lateral*w*width-Z*.009*t)
     return pos,c*(.9+.1*abs(w)),None
    surface('Flower',steps(quality(7,4,3)),steps(quality(5,3,2))*2-1,petal)
   for sign in ([-1,1] if not lod else [0]):
    tip=end+size*(cross*.008*sign+e*.004-Z*(.018+.011*opening))
    rod('Flower',[q,tip],np.array([.0025,.0016])*size,rgb(0xF5C063),quality(5,4,3))
    caprod('Flower',[tip+Z*.004*size,tip,tip-.004*size*Z],size*np.array([.002,.003,.001]),rgb(0xB95418),quality(5,4,3))

if var==0:plant(pt(0,0,0),.50,.389,pt(.018,.014,0),6,-.42,0,0)
if var==1:plant(pt(0,0,0),2.42,1,pt(-.083,.074,0),12,.22,0,0)
if var==2:plant(pt(0,0,0),2.69,1.02,pt(-.076,.048,0),11,2.92,1,0)
if var==3:plant(pt(0,0,0),2.93,1.02,pt(.167,-.016,0),11,3.52,2,0)
if var==4:
 plant(pt(.23,.13,0),2.64,1,pt(.148,.13,0),10,2.98,3,0)
 plant(pt(-.46,.083,0),1.041,.602,pt(-.25,.055,0),7,2.47,0,1)
 plant(pt(-.038,-.426,0),.34,.302,pt(-.063,-.05,0),5,.54,0,2)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Chuoi Viet V3.1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
g["extras"]=marks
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
 n=quality(1024,512,256)
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(28173+var)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 # An atlas. Left side, oblique secondary veins on the blade. Right, axial fibres.
 w=u/.61
 # Curved, branching veins, wax bloom and isolated lesions. Keep veins legible after downsampling.
 line=v*quality(72,54,30)+.41*np.sin(w*3+v*7)+.158*np.sin(w*5+v*29)+.18*noise(4,14)+.29*noise(1,33)
 d=line-np.floor(line)
 leaf=.936+.038*noise(3,37)+.022*noise(16,130)+.012*noise(77,75)
 leaf+=.043*np.sin(line*tau)-.158*np.exp(-((d-.29)/.094)**2)+.043*np.sin(line*2*tau)
 leaf-=.035*np.maximum(0,np.sin(line*4*tau+w))**6
 lesions=noise(68,185)+.68*noise(24,56)+.26*noise(7,11)+.25*w
 fleck=np.clip((lesions-2.57)*1.64,0,1)**2
 leaf-=fleck*.46
 fibre=u+.002*noise(10,6)
 stem=.93+.082*noise(90,6,fibre)+.043*noise(158,12,fibre)+.042*noise(65,14)
 stem-=.39*np.maximum(noise(57,28)+.51*noise(82,121)-1.43,0)
 skin=.97+.025*noise(75,6)+.014*noise(173,144)
 spots=np.clip((noise(108,262)+.46*noise(62,130)-2.42)*1.72,0,1)
 skin-=.32*spots
 shade=np.where(u<.62,leaf,np.where(u<.823,stem,skin))
 img=np.repeat(np.clip(shade,.2,1.)[:,:,None],3,2)
 img[:,:,1:]*=1-np.where(u<.62,.27*fleck,np.where(u>.823,.43*spots,0))[:,:,None]
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
packed=veins()
g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Gan la, so be va vo qua')]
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
