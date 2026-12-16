"""Lim xanh đại thụ V2. Z up, export in metres. python lim_xanh.py SHAPE LOD (both 0..2)."""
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
stem='lim-'+['than-tru','tan-o','song-than'][var]
scale=3.25
groups=defaultdict(list)
uvs=defaultdict(list)
rng=random.Random(7240+var*173)
R=rng.uniform
def rgb(x):return np.array([x>>16,(x>>8)&255,x&255],float)
def pt(x,y,z):return np.array([x,y,z],float)
def unit(a):return a/max(np.linalg.norm(a),1e-10)
def norm(a):return a/np.maximum(1e-10,np.linalg.norm(a,axis=-1,keepdims=True))
def vec(t):return pt(cos(t),sin(t),0)
Z=pt(0,0,1)
def emit(name,V,F,C,N=None,UV=None):
 V=np.asarray(V).reshape(-1,3);F=np.asarray(F,int).reshape(-1,3)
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
  t=np.r_[np.concatenate([np.linspace(a,b,2 if lod else 3,endpoint=False) for a,b in zip(d,d[1:])]),d[-1]]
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

# Control points for the individual leaders. Units are scaled to metres on export.
leaders=[
 [[(0,0,-.23,.38),(.015,0,.12,.327),(-.012,.004,.59,.287),(-.044,.05,1.6,.254),
   (.022,.079,3,.222),(.016,0,4.42,.197),(-.07,-.04,5.16,.182),(.09,0,5.83,.16),
   (.2,.11,6.66,.138),(-.06,.2,7.51,.107),(-.17,.12,8.1,.071),(-.03,.1,8.77,.039)]],
 [[(0,0,-.22,.495),(-.04,.02,.18,.424),(-.1,.07,.75,.35),(-.06,.02,1.43,.323),
   (.13,-.04,2.06,.304),(.22,.08,2.7,.275),(.08,.19,3.29,.212),(-.3,.12,4,.186),
   (-.36,.25,4.6,.151),(.11,.23,5.22,.119),(.56,.28,5.71,.081),(.59,.38,6.22,.043)]],
 [[(.01,0,-.22,.445),(0,.04,.18,.389),(-.12,0,.69,.343),(-.17,-.04,1.27,.295),
   (-.33,.02,1.9,.246),(-.62,.31,2.76,.215),(-.81,.58,3.67,.182),(-.94,.74,4.77,.168),
   (-1.05,.72,5.53,.14),(-1.31,.64,6.35,.114),(-1.29,.95,7.16,.083),(-1.51,1.09,7.85,.046)],
  [(-.17,-.04,1.27,.221),(.21,-.15,1.86,.208),(.66,-.36,2.42,.197),(.98,-.69,3.13,.179),
   (1.13,-.84,3.86,.153),(1.42,-1.03,4.72,.126),(1.72,-1.14,5.64,.107),(1.64,-1.28,6.26,.084),(1.91,-1.12,6.94,.047)]]
][var]
# A set of fans, each tied to a real fork on its leader. Leave windows between tiers.
fans=[
 [(5,-2.32,-.73,5.87),(6,1.98,-.85,6.62),(6,-.52,2.04,6.42),
  (7,-1.59,-1.7,7.83),(7,1.56,1.65,7.54),(8,.68,-1.98,7.14),
  (8,-1.96,1.14,7.96),(8,2.04,.63,7.77),(9,-1.66,-.46,8.76),
  (9,.11,1.56,8.8),(10,.93,-.79,8.64),(11,-.63,.09,9.75)],
 [(4,-3.47,-.83,4.42),(5,3.48,.14,5.04),(5,-.62,2.8,5.15),
  (6,1.94,-2.59,5.09),(6,-2.13,-2.29,5.44),(6,2.51,2.06,5.61),
  (7,-2.93,1.68,5.53),(7,-2.67,-1.28,5.87),(8,-.14,-1.78,6.15),
  (8,-1.56,1.88,6.04),(9,2.69,-1.12,5.83),(9,1.66,1.28,6.29),
  (10,-1.31,-.11,6.69),(11,.75,.13,6.43)],
 [(6,-3.12,-.28,5.32),(7,-1.79,2.44,6.36),(7,-1.49,-1.33,6.49),
  (8,-2.96,1.14,7.15),(9,-.89,2.07,7.53),(9,-2.03,-.73,7.8),
  (10,-1.13,.17,8.08),(11,-1.95,1.36,8.66),
  (23,3.13,.05,4.91),(24,2.2,-2.47,5.49),(24,1.64,.86,5.74),
  (25,3.43,-1.24,6.19),(26,2.98,.35,6.53),(27,1.49,-1.88,6.57),(28,2.05,-.96,7.21)]
][var]
pads=[]
fruitCount=0

def strip(name,p,q,w,c):
 d=unit(q-p)
 u=unit(np.cross(d,Z if abs(d[2])<.96 else pt(0,1,0)))*w
 emit(name,[p-u,p+u,q+u*.54,q-u*.54],[[0,1,2],[0,2,3]],rgb(c))

def frame():
 axes=[]
 for leader in leaders:
  t=np.array(leader)
  axes.append((t[:,:3],t[:,3],.155))
 rr=random.Random(456+var).uniform
 # Separate elevated buttresses from shorter anchors buried early in the soil.
 roots=[
  [(.12,1.41,.17),(.96,.91,.087),(2.18,1.21,.145),(3.43,1.58,.184),(4.21,.93,.10),(5.41,1.14,.132)],
  [(.44,1.76,.208),(1.06,1.07,.116),(1.92,1.53,.161),(2.83,1.88,.204),
   (3.91,1.18,.103),(4.47,1.34,.151),(5.64,1.05,.091)],
  [(.08,1.52,.15),(1.06,.97,.095),(2.41,1.78,.198),(3.47,1.09,.121),
   (4.33,1.31,.142),(5.46,1.86,.201)]
 ][var]
 for i,(a,reach,r) in enumerate(roots):
  d=vec(a);s=vec(a+pi/2)
  bend=rr(-.28,.28)
  h=r*rr(4.2,6.5)
  base=np.array(leaders[0][2][:3])*pt(1,1,0)
  lift=rr(.5,1.16) if r>.14 else rr(-.45,.11)
  p=[base+Z*h,base*.58+d*.214+Z*h*.49,d*.38+s*bend*.35+Z*(r+.044),
     d*(.39*reach+.096)+s*bend+Z*(r*lift*.61),
     d*reach*.74+s*bend*.74+Z*(r*lift*.51-.076),d*reach+s*bend*.46-Z*.188]
  axes.append((p,[r*.77,r*1.18,r,r*.76,r*.44,.028],min(.123,r*.83)))
  if r<.115:continue
  for j,sign in enumerate([-1,1]):
   b=p[3];v=vec(a+sign*rr(.49,1.04))
   e=b+v*rr(.24,.43)+s*.066
   q=[b,b+.14*v-Z*.02,e-Z*rr(.042,.107),e+.19*d+v*.14-Z*.212]
   if not j: axes.append((q,[.072,.049,.033,.021],.044))
   elif lod<2:limb('Roots',q,[.047,.034,.021,.01],7,0x89694b)
 # Callus ridges surround old broken limbs.
 scars=[]
 for idx,a,k in [[(4,-1.13,.16),(5,2.92,.34)],[(3,-2.12,.21),(6,.72,.37)],[(5,3.21,.31),(23,-1.08,.22)]][var]:
  *xyz,r=leaders[idx//20][idx%20];b=np.array(xyz);v=vec(a)
  end=b+v*(r+k)+Z*(.52*k+.04)
  axes.append(([b,b+v*r+Z*.073,end],[.112,.091,.057],.089))
  scars.append((end,unit(end-b)))
  if not lod:
   limb('Twigs',[end-v*.026,end+.058*v+Z*.042,end+.11*v+Z*.081],[.052,.038,.029],9,0x79543a)
   limb('Twigs',[end+.062*v+Z*.05,end+.072*v+Z*.118],[.016,.004],5,0x9d7854)
 # Small old branch sockets on the lower bole, offset for each form.
 for index,a,radius in [[(3,-1.35,.081),(4,-2.38,.063)],[(3,-1.85,.093),(4,-.52,.059)],[(4,-1.62,.086),(22,-1.08,.072)]][var]:
  *xyz,r=leaders[index//20][index%20]
  b=np.array(xyz);normal=unit(vec(a)+Z*.21)
  end=b+normal*(r+.022)
  axes.append(([b,b+normal*r*.71,end],[radius*1.17,radius,radius*.76],.044))
  scars.append((end,normal))
 for j,(idx,x,y,z) in enumerate(fans):
  *xyz,r=leaders[idx//20][idx%20];b=np.array(xyz);end=pt(x,y,z)
  a=np.arctan2(y-b[1],x-b[0]);v=vec(a);s=vec(a+pi/2)
  bend=R(-.43,.43)
  reach=np.linalg.norm(end-b)
  w=min(r*.89,reach*.044+.019)
  path=[b]
  for t in [.18,.35,.55,.72,.88,1]:
   q=b+(end-b)*t+s*(sin(t*pi)*bend+R(-.09,.09))
   q+=Z*(R(-.1,.11)+.16*sin(t*2*pi)) + v*R(-.079,.079)
   path.append(q)
  radii=np.maximum([.067,.061,.052,.048,.039,.031,.019],np.array([1.28,1,.86,.75,.59,.39,.2])*w)
  axes.append((path[:5],radii[:5],.075))
  limb('Boughs',path[3:],radii[3:],10,0xa28669)
  # Secondary branches divide into staggered fans that carry the upper leaf sprays.
  for k in range(4):
   theta=a+[-1.16,1.22,-.48,.37][k]+R(-.3,.3)
   start=path[3+k]
   dest=start+vec(theta)*R(.55,1.16)*(1.14 if var==1 else .91)+Z*R(.25,.76)
   if var==2:
    # A continuous slot at the crown split, with each leader in its own depth plane.
    side=-1 if idx<20 else 1
    dest[0]=side*max(.89,side*dest[0])
   if var==1 and k==0:dest[2]+=.31
   m=(start+dest)*.5+vec(theta+1.31)*R(-.22,.18)-Z*R(.02,.16)
   if lod<2:limb('Boughs',[start,m,dest],[.043,.028,.013],6,0xa18a68)
   else:
    strip('Twigs',start,m,.038,0x775d41)
    strip('Twigs',m,dest,.022,0x816746)
   for n in range(7):
    o=m if n<2 else dest
    u=theta+2.39996*n+R(-.44,.44)
    tip=o+vec(u)*R(.32,.83)+Z*R(-.46,.48)
    if n==6:tip=o+vec(u)*.17+Z*.54
    # Consume the same random stream at every LOD, even on open portions.
    if var==2:
     tip[0]=side*max(.65+(.18 if j in (4,6,10,13) else 0),side*tip[0])
    if var==1 and (k==0 and j in (0,1,3,4,5,7,8,10) or k==1 and j in (1,3,8)) and n!=6:continue
    if var==0 and (j,k) in [(1,0),(3,1),(5,2),(8,0),(10,0)] and n!=6:continue
    if n!=6 and (j*41+k*13+n*17+var*37)%11 < (2 if var==1 else 1):continue
    mid=o+(tip-o)*.48+vec(u+.9)*.112-Z*.09
    if lod<2:limb('Twigs',[o,mid,tip],[.016,.012,.0045],4,0x837449)
    else:strip('Twigs',o,tip,.021,0x765d42)
    pads.append((tip,u,j,k,n))
 from heartwood import sculpt
 P,F,C,uv=sculpt(axes,lod,scars)
 emit('Trunk',P,F,C,UV=uv)

def atlas():
 # Repeatable bark on the left. Each right-hand tile holds a pinna, leaf or spray.
 n=1024
 y,x=np.mgrid[0:n,0:n//2]/n
 rg=np.random.default_rng(142)
 def noise(w,h,u=x,v=y):
  return map_coordinates(rg.normal(size=(h,w)),[v*h,u*w],order=3,mode='grid-wrap')
 warp=x+.012*noise(17,6)+.0016*noise(61,31)
 seams=np.abs(noise(51,5,warp)+.17*noise(152,18,warp))
 fissure=np.exp(-seams*6.5)*np.clip(1+noise(36,9)*.5,.15,1)
 base=193+15*noise(35,8,warp)+9*noise(133,32,warp)+8*noise(372,126)+8*noise(744,569)
 lichen=np.clip((noise(21,22)+.39*noise(133,90)-1.13)*1.3,0,1)
 grain=(base-125*fissure+26*np.exp(-np.abs(seams-.33)*7))*(1-lichen*.43)+lichen*117
 bark=np.stack([grain,grain*(1+.075*lichen),grain*(.994-.085*lichen)],2)
 im=Image.new('RGBA',(n,n),(225,225,225,0))
 im.paste(Image.fromarray(np.uint8(np.clip(bark,46,255))),(0,0))
 r=random.Random(3167).uniform
 for i in range(4):
  tile=Image.new('RGBA',(512,1024),(220,220,220,0))
  dr=ImageDraw.Draw(tile)
  def grey(c):
   c=int(max(0,min(255,c)))
   return (c,c,c,255)
  def xy(p):
   return (round(256+484*p[0]),round(996-968*p[1]))
  def axis(a):return np.array([sin(a),cos(a)])
  def rod(b,e,w,col):dr.line([xy(b),xy(e)],grey(col),max(2,round(w*750)))
  def leaflet(b,e,width,c,vein):
   delta=e-b
   side=np.array([delta[1],-delta[0]])*width
   def pos(t,k):return b+delta*t+side*(k*(sin(t*pi)**.67)*(1-.31*t)+.14*sin(t*3.5))
   for sign in [-1,1]:
    edge=[xy(pos(j/14,sign)) for j in range(15)]
    dr.polygon(edge+[xy(pos(j/14,0)) for j in reversed(range(15))],fill=grey(c+sign*9))
    if vein:
     for t in [.16,.29,.43,.56,.69,.8]:
      rod(pos(t,0),pos(t+.112,.84*sign),.0026,c+19)
   if vein:dr.line([xy(pos(j/14,0)) for j in range(15)],grey(c+42),4)
  def pinna(b,a,h,count,fat,shade):
   d=axis(a)*h
   rod(b,b+d*.91,.018*h,209)
   for j in range(count):
    t=.116+.765*j/count+r(-.016,.016)
    angle=a+(-1 if j%2 else 1)*(1.36-.51*t+r(-.1,.08))
    start=b+d*t
    v=axis(angle)*h*(.33-.102*t)*r(.9,1.1)
    rod(start,start+v*.14,.009*h,220)
    leaflet(start+v*.071,start+v,fat,r(197,249)*shade,lod==0)
   leaflet(b+d*.825,b+d*1.053,fat,228*shade,lod==0)
  def compound(b,a,h,shade):
   d=axis(a)*h
   rod(b,b+d*.8,h*.021,189)
   for j in range(3):
    for sign in [-1,1]:
     t=.2+.27*j+sign*.012
     pinna(b+d*t,a+sign*(1.22-.19*j+r(-.11,.11)),h*(.434-.035*j),9,.311,shade)
  if not lod:
   pinna(np.zeros(2),r(-.048,.052),.935,9+2*(i%2),.276,1)
  elif lod==1:compound(np.zeros(2),r(-.038,.038),.932,1)
  else:
   # A rounded spray of overlapping bipinnate leaves with an irregular, porous edge.
   for j in range(11):
    t=j/10
    a=(-1 if j%2 else 1)*r(.52,1.21)
    b=np.array([.047*sin(j),.024+.572*t])
    h=(.248+.191*sin(t*pi)**.61)*r(.84,1)
    rod(np.zeros(2),b,.019,166)
    compound(b,a,h,.77+.025*j)
   for sign in (-1,1):
    compound(np.array([0,.555]),sign*r(.14,.52),r(.35,.41),r(.88,1.05))
  tile=tile.resize((256,512),Image.Resampling.LANCZOS)
  pix=np.array(tile)
  pix[pix[:,:,3]<32,:3]=222
  im.paste(Image.fromarray(pix),(512+256*(i%2),512*(i//2)))
 out=io.BytesIO()
 im.save(out,format='PNG')
 return out.getvalue()

def spray(p,d,side,col,i,up,fold):
 # The centre edge of each card follows the secondary rachis.
 x=.5+.25*(i%2);y=.5*(i//2)
 if fold:
  mid=p+d*.51+Z*.013
  V=[p-side,p+side,mid-side,mid+side,p+d-side,p+d+side]
  uv=[[x,y+.5],[x+.25,y+.5],[x,y+.25],[x+.25,y+.25],[x,y],[x+.25,y]]
  F=[[0,1,2],[2,1,3],[2,3,4],[4,3,5]]
  normals=np.array([up,up,up,up,unit(up+d*1.8),unit(up+d*1.8)])
  C=[col*.85,col*.85,col,col,col*1.09,col*1.09]
 else:
  V=[p-side,p+side,p+d-side,p+d+side]
  uv=[[x,y+.5],[x+.25,y+.5],[x,y],[x+.25,y]]
  F=[[0,1,2],[2,1,3]]
  C=col;normals=np.tile(up,(4,1))
 emit('Leaves',V,F,C,normals,uv)

leaf_centres=[]
fruit_sites=[]

def leaf(p,a,tilt,length,c,twist,seed):
 d=vec(a)*cos(tilt)+Z*sin(tilt)
 leaf_centres.append(p+d*length*.52)
 s=vec(a+pi/2)*cos(twist)+np.cross(d,vec(a+pi/2))*sin(twist)
 up=unit(np.cross(d,s)+Z*.72)
 if lod:
  spray(p,d*length*.933,s*length*.346,c,seed%4,up,False)
  return
 strip('Petioles',p,p+length*.758*d,.0026,0x8c9841)
 for j in range(3):
  for sign in [-1,1]:
   t=.2+.27*j+sign*.012
   angle=1.22-.19*j+.09*sin(seed+j)
   axis=unit(s*sign*sin(angle)+d*cos(angle)-Z*(.064+.17*sin(seed*7+j+sign)))
   side=unit(np.cross(up,axis))
   h=length*(.446-.027*j)*(.987+.068*sin(seed+3*j))
   spray(p+d*t*length,axis*h,side*h*.346,c*(1+.063*sin(seed+j*7+sign)),(seed+j+sign)%4,up,True)

# The two raised sutures enclose a row of shallow, irregular seed chambers.
podFaces=[]
def pods(p,a,seed):
 global fruitCount
 r=random.Random(seed).uniform
 b=p+vec(a)*.148-Z*.212
 bend=(p+b)/2+vec(a+.48)*.025+Z*.018
 strip('Fruit',p,bend,.004,0x806336)
 strip('Fruit',bend,b,.0035,0x776333)
 for i in range(2+seed%2):
  ang=a+i*2.4
  u=vec(ang)
  d=unit(u*r(.24,.73)-Z)
  s=vec(ang+pi/2)
  normal=np.cross(d,s)
  q=b+u*.03-Z*.024
  strip('Fruit',b,q,.0024,0x796133)
  h=r(.0975,.135)
  c=rgb([0x93512a,0x704125,0xa36431,0x849238,0x81502b][(seed+i)%5])
  V=[];C=[];F=[]
  sections,sides=(19,12) if not lod else (7,6)
  for ix,t in enumerate(np.linspace(0,1,sections)):
   centre=q+d*h*t+u*.009*sin(t*pi)+s*.006*sin(1.25*pi*t)
   chambers=sin(t*pi*(4+seed%2))**2
   width=h*(.013+.092*sin(pi*t)**.38)*(.94+.079*chambers)
   depth=h*(.009+.021*chambers)*(.39+.61*sin(t*pi))
   for k in range(sides):
    angle=tau*k/sides
    edge=k in (0,sides//2)
    V.append(centre+width*s*cos(angle)*(1.046 if edge else 1)+depth*normal*sin(angle))
    C.append(c*(1.32 if edge else (.68 if abs(cos(angle))>.81 else .94+.16*chambers))*(.85+.16*t))
    if ix:
     x=(ix-1)*sides+k;y=(ix-1)*sides+(k+1)%sides
     F.extend([[x,y,x+sides],[x+sides,y,y+sides]])
  end=(sections-1)*sides
  for k in range(1,sides-1):F.extend([[0,k+1,k],[end,end+k,end+k+1]])
  podFaces.append([sum(len(m[1]) for m in groups['Fruit']),len(F)])
  emit('Fruit',V,F,C)
  fruitCount+=1

def crown():
 for idx,(p,a,j,k,n) in enumerate(pads):
  rng=random.Random(12302+var*2121+idx*856)
  r=rng.uniform
  tint=rgb(rng.choice([0x3d713c,0x496a2d,0x487633,0x567f39,0x537b32,0x325939,0x668542]))*r(.89,1.11)
  tint*=.86+.18*np.clip((p[2]-4.5)/4,0,1)
  # Use the same shoot tips and colour phases at every distance.
  for i in range(6):
   ang=a+i*2.39996+r(-.43,.43)
   tip=p+vec(ang)*r(.21,.49)+Z*r(-.24,.37)
   if i==5:tip=p+vec(ang)*.114+Z*.422
   mid=p+(tip-p)*.49+vec(ang+1)*.083-Z*.045
   if lod==2:
    d=unit(tip-p)
    side=vec(ang+pi/2)
    side=unit(side*cos(i*1.07)+np.cross(d,side)*sin(i*1.07))
    length=np.linalg.norm(tip-p)+.239
    glow=.075 if i==5 else .048*sin(idx+3*i)
    spray(p-.014*d,d*length,side*(.224 if var==2 else .235),tint*(1.065+glow),(idx+i)%4,unit(Z+d*.49),False)
   elif not lod:limb('Twigs',[p,mid,tip],[.009,.005,.002],3,0x76663a)
   else:
    strip('Twigs',p,mid,.009,0x76663a)
    strip('Twigs',mid,tip,.006,0x866e35)
   if tip[2]<p[2]:fruit_sites.append((tip,ang,idx*783+var+i))
   for t in range(5):
    start=mid+(tip-mid)*(.25*t)
    az=ang+2.4*t+r(-.33,.33)
    col=tint*r(.84,1.17)
    if t==4 and r(0,1)<.20:col=rgb(rng.choice([0x9cab43,0x90a647,0xb5873f,0x98ac52]))
    tilt=r(-.86,.57)+.084*t
    length=r(.226,.393)
    twist=r(-1.01,1.01)
    if lod!=2:leaf(start,az,tilt,length,col,twist,idx*349+i*19+t)

def fruit():
 # Rank shoot tips by the clearance beneath the foliage, then space out the bunches.
 if lod==2:return
 from scipy.spatial import cKDTree
 cloud=cKDTree(leaf_centres)
 sites=[]
 for tip,a,seed in fruit_sites:
  for offset in (0,.9,-.9,1.8,-1.8):
   u=a+offset
   base=tip+vec(u)*.148-Z*.212
   clearance=cloud.query([base-Z*.037,base-Z*.12,base-Z*.16])[0].min()
   sites.append((clearance,tip,u,seed,base))
 selected=[]
 for clearance,tip,a,seed,base in sorted(sites,key=lambda s:-s[0]):
  if len(selected)>=38 or clearance<.31:break
  if all(np.linalg.norm(q-base)>.85 for q in selected):
   selected.append(base)
   pods(tip,a,seed)
 print('Pod clusters',len(selected),'pods',fruitCount)

def ground():
 if lod==2:return
 r=random.Random(134+var).uniform
 # Wind traps dry leaves and grasses in pockets, leaving bare soil between roots.
 pockets=[vec(j*2.4+r(-.26,.26))*r(.64,1.53) for j in range(8)]
 for k in range(103 if not lod else 46):
  a=r(0,tau);p=pockets[k%len(pockets)]+vec(a)*r(.025,.37)+Z*.004
  size=r(.46,1.31)
  for j in range(int(r(5,11))):
   ang=a+j*2.4+r(-.62,.65)
   s=vec(ang+pi/2)*r(.004,.012)
   h=r(.034,.113)*size
   q=p+vec(ang)*h*r(.16,.88)+Z*h
   end=q+vec(ang)*h*r(.27,.84)-Z*h*r(-.28,.53)
   emit('Grass',[p-s,p+s,q-s*.67,q+s*.67,end],[[0,1,2],[2,1,3],[2,3,4]],rgb(0x788537)*r(.53,1.27))
 if not lod:
  for i in range(287):
   a=r(0,tau);p=pockets[i%len(pockets)]+vec(a)*r(.055,.56)+Z*r(.002,.006)
   d=vec(a+r(0,tau))*r(.024,.068);s=np.cross(d,Z)*.26
   emit('Litter',[p,p+d*.44+s,p+d,p+d*.53-s,p+d*.47+Z*.009],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],rgb(0xb17636)*r(.54,1.18))

frame()
crown()
fruit()
ground()
g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / Lim xanh V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
 pos=np.vstack(P)[:,[0,2,1]];pos[:,2]*=-1;pos*=scale
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Leaves':
  g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['extras']=dict(species='Erythrophleum fordii',form=stem,level=lod,fruitCount=fruitCount,podFaces=podFaces,clusters=len(pads))
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
