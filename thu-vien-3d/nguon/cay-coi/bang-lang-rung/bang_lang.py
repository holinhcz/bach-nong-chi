"""Bằng lăng rừng V2. Z up, metres. python bang_lang.py SHAPE LOD (both 0..2)."""
from math import sin, cos, pi, tau
from collections import defaultdict
from pathlib import Path
import io, json, random, struct, sys
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.ndimage import map_coordinates
from PIL import Image, ImageDraw

var,lod=map(int,sys.argv[1:])
assert var in range(3) and lod in range(3)
target=Path(__file__).resolve().parents[3]/'tep'
target.mkdir(parents=True,exist_ok=True)
stem='bang-lang-'+['than-thang','than-doi','than-nghieng'][var]
groups=defaultdict(list)
uvs=defaultdict(list)
rng=random.Random(2407+var*445)
R=rng.uniform
def rgb(x):return np.array([x>>16,(x>>8)&255,x&255],float)
def pt(x,y,z):return np.array([x,y,z],float)
def unit(a):return a/max(np.linalg.norm(a),1e-10)
def norm(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def vec(t):return pt(cos(t),sin(t),0)
Z=pt(0,0,1)
def emit(name,V,F,C,N=None,UV=None):
 V=np.asarray(V).reshape(-1,3);F=np.asarray(F,int).reshape(-1,3)
 if name=='Blossoms' and lod and UV is None:UV=np.tile([.68,.27],(len(V),1))
 if UV is not None:uvs[name].append(np.asarray(UV).reshape(len(V),2))
 if N is None:
  a,b,c=V[F].transpose(1,0,2)
  n=np.cross(b-a,c-a)
  N=np.zeros_like(V,dtype=float)
  for j in range(3):np.add.at(N,F[:,j],n)
  N=norm(N)
 groups[name].append((V,F,np.broadcast_to(C,V.shape),np.asarray(N).reshape(-1,3)))
def grid(r,n):
 k=np.arange((r-1)*n)
 k=k[k%n!=n-1]
 return np.stack([k,k+1,k+n,k+1,k+n+1,k+n],1).reshape(-1,3)

def limb(name,path,radii,n,colour=0xc39d78):
 # Parallel transport along a tapered, irregular axis. Keep collar and flare at every LOD.
 P=np.array(path); W=np.array(radii)
 wood=name in ('Trunk','Boughs','Roots')
 d=np.r_[0,np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum()]
 if wood and lod<2 and len(P)>3:
  t=np.linspace(0,d[-1],(len(d)-1)*(3-lod)+1)
  P=CubicSpline(d,P,bc_type='natural')(t)
  W=PchipInterpolator(d,W)(t)
  d=t
 n=max(3,round(n*[1,.67,.35][lod]))
 E=norm(np.gradient(P,axis=0))
 axis=pt(0,1,0) if abs(E[0,1])<.85 else pt(1,0,0)
 side=[]
 for e in E:
  axis=unit(axis-e*axis.dot(e))
  side.append(axis)
 a=np.linspace(0,tau,n+1)
 D=np.array(side)[:,None,:]*np.cos(a)[None,:,None]+np.cross(E,side)[:,None,:]*np.sin(a)[None,:,None]
 t=d[:,None]
 w=W[:,None]*(1+.048*np.sin(a*3+2*t)+.042*np.cos(a*5-1.4*t))
 V=P[:,None,:]+D*w[:,:,None]
 C=np.broadcast_to(rgb(colour),V.shape).copy()
 if wood:
  C*=np.clip(.65+V[:,:,2:3]*.47,.48,1.04)
  C*=1+.062*np.sin(3*a+t)[:,:,None]
 uv=np.stack(np.broadcast_arrays(.015+.47*a/tau,t/1.65+P[0,2]*.47),axis=-1) if wood else None
 F=grid(len(P),n+1)
 # Close both ends under the parent branch or inside the emerging shoot.
 cap=[[0,i+1,i] for i in range(1,n-1)]
 end=(len(P)-1)*(n+1)
 F=np.vstack((F,cap,[[end,end+i,end+i+1] for i in range(1,n-1)]))
 emit(name,V,F,C.reshape(-1,3),D,uv)

# Each leader carries a separate crown. Coordinates mark branch collars, not offsets.
trunks=[
 [[(0,0,-.12,.38),(.01,0,.12,.31),(.046,.03,.54,.232),(.164,-.055,1.34,.206),
   (.034,.01,2.35,.188),(-.134,.11,3.02,.17),(.03,.15,3.72,.143),(.21,.09,4.47,.119),
   (.17,-.02,5.16,.091),(-.03,.07,5.95,.057),(.09,.1,6.7,.031)]],
 [[(0,0,-.14,.43),(-.03,0,.14,.35),(-.08,-.015,.62,.285),(-.05,.02,1.18,.26),
   (-.20,.07,1.63,.20),(-.49,.14,2.15,.167),(-.79,.1,2.97,.143),(-1.04,.22,3.7,.112),
   (-1.52,.37,4.53,.093),(-1.71,.43,5.49,.043)],
  [(-.06,.02,1.09,.216),(.26,-.1,1.57,.176),(.69,-.32,1.98,.14),(1.01,-.55,2.71,.119),
   (1.21,-.38,3.40,.108),(1.54,-.27,4.07,.081),(1.83,-.23,4.66,.039)]],
 [[(0,0,-.12,.41),(.03,0,.14,.32),(.16,.015,.61,.249),(.45,.09,1.27,.229),
   (1.02,.12,1.99,.202),(1.41,.06,2.37,.186),(1.54,.03,2.97,.16),(1.92,.16,3.44,.129),
   (2.43,.24,4.06,.108),(2.55,.24,4.8,.071),(2.9,.18,5.43,.037)],
  [(1.36,.06,2.32,.141),(1.14,-.06,2.87,.12),(.76,-.17,3.35,.102),
   (.28,-.17,3.68,.078),(-.13,-.04,4.29,.055),(-.36,.12,4.89,.029)]]
][var]
# (leader, node, x, y, z, spread) – hand-placed volumes, with light wells between them.
crowns=[
 [(0,4,-1.96,-.46,3.78,.83),(0,5,1.98,.33,4.03,.91),(0,5,-.48,1.86,4.64,.95),
  (0,6,.71,-1.62,4.82,.93),(0,6,-1.72,.72,5.05,1.01),(0,7,-1.47,-1.16,5.45,1.06),
  (0,7,1.78,-.69,5.75,.84),(0,7,1.11,1.45,5.65,.97),(0,8,-.75,1.42,6.18,.9),
  (0,8,.08,-1.19,6.35,.99),(0,9,1.04,.51,6.92,.94),(0,9,-1.17,-.24,6.82,.86),
  (0,10,-.09,.05,7.33,.93)],
 [(0,5,-2.77,-.89,3.28,1.02),(0,6,-1.05,2.07,3.87,1.05),(0,6,-2.86,1.03,4.21,.97),
  (0,7,-1.32,-1.82,4.34,1.08),(0,7,-.92,.74,4.91,.75),(0,8,-2.67,-.28,5.12,.88),
  (0,8,-1.57,1.21,5.61,.96),(0,9,-1.49,-.47,6.45,.98),
  (1,2,2.68,.73,3.31,.94),(1,3,1.8,-1.87,3.96,1.04),(1,3,.34,1.81,4.41,1.06),
  (1,4,2.98,-.49,4.61,.98),(1,4,.62,-1.56,4.67,.72),(1,5,1.98,1.13,5.17,1.02),
  (1,6,1.95,-.31,5.43,.88),(1,5,1.31,.72,5.26,.69)],
 [(0,5,3.55,-.76,3.03,.88),(0,6,2.53,1.8,3.72,.98),(0,6,1.22,-1.97,3.91,.77),
  (0,7,3.92,.67,4.25,1.04),(0,7,2.66,-1.37,4.55,.97),(0,8,1.31,1.38,4.84,.91),
  (0,8,1.91,-.82,5.09,.78),(0,9,3.88,-.39,5.41,.81),(0,9,2.86,1.07,5.8,.98),
  (0,10,2.49,-.21,6.32,.89),(1,2,-1.41,-.51,3.99,.94),(1,3,-.68,1.47,4.62,.91),
  (1,4,-.38,-1.22,4.83,.9),(1,5,.07,.16,5.57,.89)]
][var]

def frame():
 axes=[]
 for leader in trunks:
  p=np.array(leader)
  axes.append((p[:,:3],p[:,3],.146))
 # Hand-placed principal roots. The leaning tree has a long counterbrace.
 patterns=[
  [(.19,1.04,.119),(1.35,.89,.094),(2.51,1.22,.145),(3.31,.96,.109),(4.57,1.28,.152),(5.42,.74,.082)],
  [(-.44,1.23,.135),(.67,.94,.107),(1.98,1.24,.14),(2.72,1.53,.158),(3.87,1.05,.127),(4.54,.76,.077),(5.04,1.09,.122)],
  [(-.44,.86,.105),(.94,1.12,.112),(2.35,1.36,.147),(3.27,1.85,.186),(4.04,1.48,.145),(5.21,.91,.098)]
 ][var]
 rr=random.Random(733+var).uniform
 for i,(a,length,r) in enumerate(patterns):
  d,s=vec(a),vec(a+pi/2)
  sweep=rr(-.23,.23)
  start=pt([.03,-.06,.14][var],0,.46+r)
  p=[start,start*.5+d*.175+Z*.038,d*.339+s*sweep*.17+Z*(r+.018),
     d*.46*length+s*sweep*.79+Z*(r*.37),d*.72*length+s*sweep+Z*rr(-.023,.053),
     d*length+s*sweep*.58-Z*.084]
  # Keep the short root paths monotone near the base.
  p[3]=p[3]+d*max(0,.452-length*.46)
  p[4]=p[4]+d*max(0,.605-length*.72)
  axes.append((p,[r*.71,r*1.05,r,r*.72,r*.4,.023],r*.76))
  for sign in [-1,1]:
   f=rr(.48,.83)*sign
   b=p[3 if sign==1 else 4]
   e=vec(a+f)
   q=[b,b+e*.19-Z*.022,b+e*.34+s*.06*sign-Z*.026,b+vec(a+.82*f)*rr(.51,.79)-Z*.145]
   if sign==1:
    axes.append((q,[.055,.042,.029,.018],.038))
   elif lod<2:
    limb('Roots',q,[.035,.025,.018,.007],7,0x977654)
 for j,(leader,idx,x,y,z,size) in enumerate(crowns):
  A=np.array(trunks[leader][idx][:3]);B=pt(x,y,z)
  a=np.arctan2(y-A[1],x-A[0])
  side=vec(a+pi/2);bend=R(-.36,.36)
  path=[A]
  for f in [.16,.31,.52,.69,.83,1]:
   path.append(A+(B-A)*f+side*(bend*sin(f*pi)+R(-.07,.07))+Z*R(-.105,.07))
  w=min(trunks[leader][idx][3]*.76,np.linalg.norm(B-A)*.036+.022)
  radii=np.maximum([.041,.039,.035,.03,.026,.021,.014],w*np.array([1.26,1,.86,.73,.58,.4,.26]))
  axes.append((path[:5],radii[:5],min(.089,w*.91)))
  limb('Boughs',path[3:],radii[3:],10,0xb99a70)
  for k in range(8):
   angle=a+k*2.39996+R(-.32,.32)
   length=(.29 if k==7 else R(.58,1.04))*size
   b=path[3+k%4]
   p=B+vec(angle)*length+Z*(.49 if k==7 else R(-.32,.39))*size
   m=b+(p-b)*.43+Z*R(-.19,.02)+vec(angle+.96)*.104
   h=(m+p)/2+vec(angle-.7)*.095
   if k==6 and j%3==2:continue
   if lod<2:limb('Boughs',[b,m,h,p],[.024,.017,.012,.007],6,0xae8965)
   else:
    for start,stop,radius in [(b,m,.021),(m,h,.016),(h,p,.011)]:
     ribbon('Boughs',start,stop,radius,rgb(0x927657))
   tuft([m,h,p],angle,size,10000*var+100*j+k)
 # Old pruning scars grow from the trunk, with a broken side twig.
 for k,(idx,ang) in enumerate([[(4,-.67),(6,2.8)],[(5,-1.4),(6,1.15)],[(4,-.84),(7,2.39)]][var]):
  o=np.array(trunks[0][idx][:3]);d=vec(ang)
  reach=trunks[0][idx][3]+[.082,.21][k]
  end=o+d*reach+Z*reach*.47
  axes.append(([o,(o+end)/2,end],[.081,.063,.035],.065))
  if not lod and k:
   limb('Twigs',[end-d*.018,end+d*.118+Z*.096,end+vec(ang+.31)*.23+Z*.177],[.034,.019,.006],7,0x795032)
 from heartwood import sculpt
 P,F,C,uv=sculpt(axes,lod)
 emit('Trunk',P,F,C,UV=uv)

def basis(d):
 u=unit(np.cross(d,Z if abs(d[2])<.94 else pt(0,1,0)))
 return u,np.cross(d,u)

def ribbon(name,a,b,r,c):
 # Tapered twig, two-sided at game distances.
 u=basis(unit(b-a))[0]*r
 uv=[[.12,.1],[.14,.1],[.14,.35],[.12,.35]] if name=='Boughs' else None
 emit(name,[a-u,a+u,b+u*.48,b-u*.48],[[0,1,2],[0,2,3]],c,UV=uv)

def card(name,p,d,side,c,rect):
 x,y,w,h=rect
 emit(name,[p-side,p+side,p+d-side,p+d+side],[[0,1,2],[2,1,3]],c,
      np.tile(unit(Z*.85+unit(d)),(4,1)),[[x,y+h],[x+w,y+h],[x,y],[x+w,y]])

def bud(p,d,r,c):
 u,v=basis(d)
 angles=np.arange(6)*pi/3
 ring=u*np.cos(angles[:,None])+v*np.sin(angles[:,None])
 V=np.vstack((p+r*(ring*.8-d*.38),p+r*(ring*.87+d*.45),p+d*r*1.11,p-d*r*.82))
 f=[]
 for i in range(6):
  j=(i+1)%6
  f.extend([[i,j,i+6],[i+6,j,j+6],[i+6,j+6,12],[j,i,13]])
 emit('Blossoms',V,f,[c*.73]*6+[c]*6+[c*1.15,c*.57],norm(V-p))

def flower(p,d,r,col,phase):
 u,v=basis(d)
 if lod:
  card('Blossoms',p-r*v,2*r*v,r*u,col,(.51,.759,.229,.23))
  return
 # Fluted outer fan, narrow claw and a cupped base. Irregularity varies per bloom.
 V=[];C=[];F=[]
 for j in range(6):
  a=j*pi/3+phase
  e=u*cos(a)+v*sin(a)
  s=v*cos(a)-u*sin(a)
  m=len(V)
  V.extend([p,p+r*(e*.51-s*.246+d*.068),p+r*(e*.57+d*.097),p+r*(e*.51+s*.246+d*.056)])
  C.extend([col*.49,col*.92,col*.78,col*.92])
  F.extend([[m,m+1,m+2],[m,m+2,m+3],[m+1,m+4,m+2],[m+2,m+10,m+3]])
  for k in range(7):
   x=k/3-1
   angle=x*.625
   fold=.12*sin(3.87*k+phase+j)+.055*cos(5*k-a)
   lift=.22+.126*sin(a*3+phase)+.085*x*x+fold
   V.append(p+r*(e*(.48+(.50-.089*x*x+.054*sin(4*k+a))*cos(angle))+s*x*(.48-.046*x*x)+d*lift))
   C.append(col*(1.015+.07*cos(k*3+a))+rgb(0x0d1307))
   if k:F.append([m+2,m+3+k,m+4+k])
 # Filaments and pollen tips are slender double-sided triangles.
 for j in range(7):
  a=phase+2.4*j
  side=u*cos(a)+v*sin(a);cross=v*cos(a)-u*sin(a)
  b=p+side*r*.041
  end=p+r*(side*(.082+.018*j)+d*(.29+.13*sin(a+4*j)))
  m=len(V)
  V.extend([b-cross*.018*r,b+cross*.018*r,end,end-cross*.043*r,end+cross*.043*r,end+d*.09*r])
  C.extend([rgb(0xc48028)]*2+[rgb(0xffe99b)]*4)
  F.extend([[m,m+1,m+2],[m+3,m+4,m+5]])
 emit('Blossoms',V,F,C)

# Record the flower volumes first. The same layout drives all three levels.
centres=[]
leaves=[]
blossoms=0
panicles=0
def panicle(p,a,rand,tone,base):
 global blossoms,panicles
 panicles+=1
 d=unit(Z+vec(a)*rand(.14,.79))
 L=rand(.31,.485)
 u,v=basis(d)
 tint=rgb(tone)*rand(.92,1.06)
 opening=rand(0,1)
 count=round(5+opening*8)
 blossoms+=count
 n=count+round(rand(2,5)+(1-opening)*3)
 curve=u*rand(-.041,.041)
 top=p+L*d
 if lod==2:
  ribbon('Twigs',base,p+d*L*.45,.01,rgb(0x746131))
  # A fan seen from above and an upright spray share the same rounded atlas.
  for direction,side in [(d,u),(unit(d*.68-u*.72),v)]:
   span=L*(.65+.24*opening)
   card('Blossoms',p+d*L*.44-direction*span*.5,direction*span,side*(.125+.042*opening),tint,(.757,.758,.236,.233))
  return
 stemcol=0x887139
 def point(t):return p+d*L*t+(curve*sin(pi*t) if not lod else 0)
 if lod==0:limb('Blossoms',[point(t) for t in [0,.26,.55,.77,1]],[.0041,.0035,.0028,.002,.0013],3,stemcol)
 else:ribbon('Blossoms',p,top,.004,stemcol)
 for j in range(n):
  t=.135+(j+.15)*.853/n
  b=point(t)
  ang=2.4*j+a+rand(-.34,.34)
  e=u*cos(ang)+v*sin(ang)
  axis=unit(e+d*(.19+t*.87))
  centre=b+axis*rand(.81,1.14)*(.147-.113*t)
  size=rand(.042,.057)
  shade=rand(.87,1.085)
  if lod and j>=count:continue
  if not lod:limb('Blossoms',[b,centre],[.0022,.0012],3,stemcol)
  else:ribbon('Blossoms',b,centre,.0019,stemcol)
  if j<count:
   flower(centre,axis,size,tint*shade,ang)
   centres.append(centre)
  elif not lod:
   bud(centre,axis,.0145-.004*t,rgb(0xba668b if j<count+2 else 0x809346))
 if not lod:bud(top,d,.011,rgb(0x88a04a))

def tuft(path,a,size,key):
 rand=random.Random(key+337).uniform
 tone=[0xb16aea,0xc187ed,0x9654d7,0xd69aec,0xbe6bd4][int(rand(0,5))]
 green=[0x558535,0x608c36,0x42772e,0x73923e,0x417947,0x7f9d44][int(rand(0,6))]
 tint=rgb(green)*rand(.92,1.12)
 bloom=rand(0,1)<[.72,.76,.75][var]
 for j in range(5):
  b=path[min(2,(j+1)//2)]
  ang=a+2.4*j+rand(-.35,.35)
  mid=b+vec(ang)*rand(.14,.32)*size+Z*rand(-.16,.25)
  tip=mid+vec(ang+rand(-.68,.68))*rand(.13,.26)+Z*rand(.054,.31)
  if not lod:limb('Twigs',[b,mid,tip],[.009,.006,.003],4,0x86643a)
  elif lod==1:
   ribbon('Twigs',b,mid,.009,rgb(0x86643a))
   ribbon('Twigs',mid,tip,.006,rgb(0x86643a))
  else:
   d=unit(tip-b)*.8
   side=vec(ang+pi/2)*.375
   card('Leaves',b-.06*Z,d,side,tint,(.51,.51,.48,.226))
   if j%2==0:card('Leaves',b-.06*Z,d,unit(np.cross(d,side))*.352,tint,(.51,.51,.48,.226))
  for k in range(3):
   q=mid if k==0 else tip
   theta=ang+rand(-1.3,1.3)+k*2.26
   end=q+vec(theta)*rand(.165,.355)+Z*rand(-.044,.31)
   leafy=random.Random(key*117+37*j+k+489).uniform
   flowering=bloom and k==2 and j in [1,3,4]
   if flowering:end+=Z*.104
   if lod<2:
    if not lod:limb('Twigs',[q,end],[.004,.0018],3,0x8e8b40)
    else:ribbon('Twigs',q,end,.004,rgb(0x887539))
    c=tint*leafy(.84,1.17)
    for i in range(4):
     az=theta+1.61*i+leafy(-.29,.29)
     start=q+(end-q)*(.096+.238*i)
     for side in [0,pi]:
      color=c*leafy(.89,1.09)
      stage=leafy(0,1)
      if i==3 and stage<.16:color=rgb(0x9c863c if stage<.09 else 0xb46d42)
      elif i==0 and stage<.065:color=rgb(0xb99743)
      leaves.append((start,az+side,leafy(-.73,.42)+i*.065,leafy(.168,.274),color,leafy(-.84,.84)))
   if flowering:
    if lod==2:
     axis=unit(end-tip)
     card('Leaves',tip-axis*.096,axis*(np.linalg.norm(end-tip)+.11),basis(axis)[0]*.225,tint,(.51,.51,.48,.226))
    panicle(end,theta,random.Random(key*23+j).uniform,tone,b)

def foliage():
 if not leaves:return
 from scipy.spatial import cKDTree
 cloud=cKDTree(centres)
 p,az,tilt,L,c,twist=map(np.array,zip(*leaves))
 chosen=np.zeros_like(p)
 keep=np.zeros(len(p),bool)
 # Bound both the bent blade and the flower by conservative envelopes.
 # A short petiole leads into the widest part, then narrows to the tip.
 stations=np.linspace(0,1,12)
 for yaw,pitch,shrink in [(0,0,1),(.63,-.28,.97),(-.78,-.43,.96),(1.34,.12,.84),(-1.58,-.58,.81),(2.47,.42,.68)]:
  ids=np.flatnonzero(~keep)
  a=az[ids]+yaw;t=tilt[ids]+pitch
  direction=np.stack((np.cos(a)*np.cos(t),np.sin(a)*np.cos(t),np.sin(t)),1)
  length=L[ids]*shrink
  probe=p[ids,None,:]+direction[:,None,:]*length[:,None,None]*stations[None,:,None]
  dist=cloud.query(probe,distance_upper_bound=.165)[0]
  free=np.all(dist>.088+length[:,None]*(.065+.18*np.sin(pi*stations)),axis=1)
  good=ids[free]
  chosen[good]=direction[free]
  keep[good]=True;az[good]+=yaw;L[good]*=shrink
 print('Leaves accepted',keep.sum(),'of',len(p),'flowers',blossoms,'panicles',panicles)
 for i in np.flatnonzero(keep):
  d=chosen[i]; side=vec(az[i]+pi/2)
  side=side*cos(twist[i])+np.cross(d,side)*sin(twist[i])
  up=np.cross(d,side)
  if lod==1:
   V=[p[i],p[i]+L[i]*(d*.5+side*.204),p[i]+L[i]*d,p[i]+L[i]*(d*.5-side*.204)]
   emit('Leaves',V,[[0,3,2],[0,2,1]],c[i],np.tile(up,(4,1)),[[.75,.01],[.987,.245],[.75,.49],[.513,.245]])
   continue
  # Central rib and two bowed edges. Two narrow triangles form the petiole.
  V=[];uv=[];C=[]
  for t,f in [(0,.026),(.104,.028),(.244,.68),(.472,1),(.73,.81),(.912,.41),(1,.009)]:
   for j in [-1,1]:
    V.append(p[i]+L[i]*(d*t+side*(.197*f*j)+up*(.28*t*(.88-t)+.031*f+.036*t*j)))
    uv.append([.75+.229*j*f,.01+.48*t])
    C.append(c[i]*(.83+.204*t+.04*j) if t>.11 else rgb(0x84853b))
  emit('Leaves',V,grid(7,2)[:,[0,2,1]],C,UV=uv)

def litter():
 if lod:return
 rand=random.Random(777+var).uniform
 for i in range(70):
  a=rand(0,tau);b=rand(0,tau)
  p=vec(a)*rand(.61,1.53)+Z*rand(.004,.012)
  d=vec(b)*rand(.083,.185);s=vec(b+pi/2)*rand(.018,.034)
  c=rgb([0x966039,0x956c2d,0xb78e44,0x898342][i%4])
  v=[p,p+d*.44+s+Z*.008,p+d*.58-Z*.002,p+d*.46-s+Z*.011,p+d+Z*.008]
  emit('Litter',v,[[0,2,1],[0,3,2],[1,2,4],[2,3,4]],[c*.92,c,c*.81,c,c*1.11])
def atlas():
 # RGBA atlas: dappled exfoliating bark, veined blade and cutouts for far canopies.
 n=[1024,512,512][lod]
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(709)
 def noise(x,y):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,u*x],order=3,mode='grid-wrap')
 grain=noise(197,32)
 base=noise(21,6)+.48*noise(39,14)+.26*noise(76,27)+.12*grain
 skin=np.where((base>.74)[:,:,None],[.75,.709,.653],np.where((base<-.66)[:,:,None],[.99,.99,.96],[.902,.883,.847]))
 peel=np.clip((noise(12,6)+.38*noise(39,18)+.15*grain-.61)*6,0,1)
 lichen=np.clip((noise(17,11)+.47*noise(74,53)+.23*grain-1.28)*2,0,1)
 skin=skin*(1-peel[:,:,None]*.44)+peel[:,:,None]*[.45,.433,.396]
 skin*=1-lichen[:,:,None]*[.31,.104,.28]
 skin*=1+(.027*grain+.028*noise(44,7)+.019*noise(315,153)-.11*(abs(base-.74)<.063))[:,:,None]
 x=abs(u-.75)*4
 t=v*2
 f=8.1*(t-.095*x-.091*x*x)
 rib=np.exp(-((f-np.rint(f))/.061)**2)
 vein=np.exp(-(x/.021)**2)
 blade=.878+.128*rib+.16*vein+.03*np.sin(tau*f)+.019*grain
 pixels=np.clip(np.where((u>.5)[:,:,None],blade[:,:,None],skin)*255,0,255).astype('uint8')
 im=Image.fromarray(pixels).convert('RGBA')
 im.paste((237,237,237,0),(n//2,n//2,n,n))
 draw=ImageDraw.Draw(im)
 rnd=random.Random(997).uniform
 def disk(x,y,r,c):
  draw.ellipse(((x-r)*n,(y-r)*n,(x+r)*n,(y+r)*n),fill=c)
 def florets(x,y,r):
  for j in range(6):
   a=j*pi/3
   g=int(rnd(175,255))
   disk(x+r*cos(a)*.56,y+r*sin(a)*.56,r*.401,(g,g,g))
  disk(x,y,r*.16,(255,239,68))
  for j in range(6):
   disk(x+r*.186*cos(j*pi/3),y+r*.186*sin(j*pi/3),r*.044,(255,250,123))
 florets(.625,.875,.118)
 draw.line([(.875*n,.82*n),(.875*n,.981*n)],fill=(184,171,138),width=3)
 for i in range(12):
  a=2.4*i
  radius=.078*(i/12)**.58
  x=.875+radius*cos(a)*.84
  y=.872+radius*sin(a)*1.03
  draw.line([(.875*n,.94*n),(x*n,y*n)],fill=(136,131,96),width=1)
  florets(x,y,rnd(.026,.037))
 for j in range(7):
  x=.75+(j-3)*.053
  y=.548+abs(j-3)*.021+rnd(0,.033)
  draw.line([(.75*n,.74*n),(x*n,y*n)],fill=(121,112,93),width=2)
  for k in range(12):
   t=k/11
   a=rnd(-.83,.86)+(k%2)*pi-.37
   g=int(rnd(180,255))
   p=.75+(x-.75)*t
   q=.71+(y-.71)*t
   draw.polygon([((p+.058*b*cos(a)-.011*w*sin(a))*n,(q+.033*b*sin(a)+.008*w*cos(a))*n)
                for b,w in [(0,0),(.37,1),(.76,.82),(1,0),(.73,-.75),(.38,-1)]],fill=(g,g,g))
 # Clear the gutters around the cutouts before mipmapping.
 for rect in [(.5,.5,1,.515),(.5,.741,1,.754),(.5,.5,.514,1),(.986,.5,1,1),(.5,.984,1,1)]:
  if lod:im.paste((237,237,237,0),tuple(round(x*n) for x in rect))
 out=io.BytesIO()
 im.save(out,format='PNG')
 return out.getvalue()

frame()
foliage()
litter()
g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / Bang lang rung V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
packed=atlas()
g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Vo va gan la')]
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
 if (name=='Leaves' and lod==2) or (name=='Blossoms' and lod):
  g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['extras']=dict(panicles=panicles,flowers=blossoms)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
