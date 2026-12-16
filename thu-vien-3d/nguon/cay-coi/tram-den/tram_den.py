"""Trám đen V1. Z up, export in metres. python tram_den.py SHAPE LOD (both 0..2)."""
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
stem='tram-'+['than-thang','tan-rong','don-sang'][var]
scale=1.0
groups=defaultdict(list)
uvs=defaultdict(list)
rng=random.Random(8427+var*223)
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

# Distinct apical leaders. Coordinates and radii are in metres.
leaders=[[
 (0,0,-.19,.32),(.01,.01,.13,.282),(-.024,.03,.55,.239),(.041,.05,1.62,.202),
 (.10,.02,2.77,.186),(.035,-.06,3.83,.165),(.15,-.03,4.74,.146),
 (.06,.17,5.59,.129),(-.11,.22,6.43,.112),(.08,.31,7.24,.097),
 (.20,.20,7.92,.071),(.11,.06,8.67,.047),(.34,.16,9.39,.025)
],[
 (0,0,-.22,.39),(.04,.01,.14,.325),(.13,.05,.72,.263),(.14,.11,1.34,.246),
 (.04,.13,2.1,.219),(-.15,.05,2.81,.194),(-.22,-.03,3.58,.165),
 (-.03,-.22,4.27,.135),(-.04,-.25,4.92,.115),(-.34,-.23,5.48,.096),
 (-.55,-.11,6.14,.075),(-.36,.08,6.79,.042),(-.32,.28,7.14,.031)
],[
 (0,0,-.19,.344),(.025,-.02,.15,.294),(.26,-.02,.71,.25),(.75,.1,1.59,.222),
 (1.03,.14,2.36,.194),(1.09,.05,3.18,.175),(1.48,-.08,3.94,.145),
 (1.99,-.26,4.51,.127),(2.28,-.41,5.28,.108),(2.68,-.50,5.95,.096),
 (2.84,-.38,6.67,.07),(2.79,-.12,7.25,.053),(2.95,.07,7.91,.03)
]]
leaders=[leaders[var]]
# Fork index and shoulder of each major limb. Inner shoots are free to overlap.
fans=[
 [(5,-1.77,-.84,5.92),(6,2.01,-.51,6.59),(6,.11,1.82,6.72),
 (7,-.41,-1.92,7.36),(7,-1.98,1.1,7.67),(8,1.73,1.23,7.76),
 (8,-1.92,-.67,8.39),(9,.09,1.91,8.71),(9,1.48,-1.39,8.78),
 (10,-.61,-.91,9.32),(11,1.14,.68,9.56),(12,-.42,.45,10.1)],
 [(4,-2.98,-.68,4.21),(5,3.16,.4,4.71),(5,-.67,2.56,4.87),
 (6,1.96,-2.3,5.39),(6,-1.85,-2.28,5.43),(7,-2.88,1.59,5.51),
 (7,2.09,2.12,5.91),(7,3.13,-.83,5.85),(8,-.16,-2,6.19),
 (8,-2.49,-.22,6.32),(9,-.94,1.81,6.54),(10,1.22,1.04,6.68),
 (11,1.16,-.77,7.02),(12,-.77,.16,7.29)],
 [(5,-.86,.76,4.46),(6,1.92,-1.94,5.04),(6,1.09,1.99,5.51),
 (7,4.74,.45,5.21),(7,.11,-.65,5.83),(8,3.71,1.71,6.11),
 (8,4.81,-1.49,6.4),(9,1.99,-1.79,6.76),(9,1.21,.98,6.91),
 (10,4.66,-.21,7.46),(10,2.73,1.43,7.57),(11,3.35,-.91,7.95),
 (12,2.51,.32,8.43)]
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
  [(.33,1.21,.127),(1.34,.82,.093),(2.59,1.14,.142),(3.7,.96,.104),(4.83,1.32,.14),(5.64,.73,.079)],
  [(.13,1.35,.14),(.84,.88,.094),(1.68,1.11,.11),(2.61,1.41,.146),(3.81,1.25,.129),(4.8,1.09,.112),(5.85,.81,.082)],
  [(.27,.85,.1),(1.3,1.12,.136),(2.56,1.57,.154),(3.44,1.66,.163),(4.56,1.28,.123),(5.79,.78,.089)]
 ][var]
 for i,(a,reach,r) in enumerate(roots):
  d=vec(a);s=vec(a+pi/2)
  bend=rr(-.28,.28)
  h=r*rr(3.3,5.2)
  base=np.array(leaders[0][1][:3])*pt(1,1,0)
  lift=rr(.5,1.16) if r>.117 else rr(-.45,.11)
  p=[base+Z*h,base*.58+d*.214+Z*h*.49,d*.38+s*bend*.35+Z*(r+.044),
     d*(.39*reach+.096)+s*bend+Z*(r*lift*.61),
     d*reach*.74+s*bend*.74+Z*(r*lift*.51-.076),d*reach+s*bend*.46-Z*.188]
  axes.append((p,[r*.77,r*1.18,r,r*.76,r*.44,.028],min(.123,r*.83)))
  if r<.107:continue
  for j,sign in enumerate([-1,1]):
   b=p[3];v=vec(a+sign*rr(.49,1.04))
   e=b+v*rr(.24,.43)+s*.066
   q=[b,b+.14*v-Z*.02,e-Z*rr(.042,.107),e+.19*d+v*.14-Z*.212]
   if not j: axes.append((q,[.072,.049,.033,.021],.044))
   elif lod<2:limb('Roots',q,[.047,.034,.021,.01],7,0x908470)
 # Callus ridges surround old broken limbs.
 scars=[]
 for idx,a,k in [[(4,-1.17,.095),(6,2.75,.27)],[(3,-2.11,.085),(6,.61,.196)],[(4,2.97,.193),(7,-1.41,.112)]][var]:
  *xyz,r=leaders[idx//20][idx%20];b=np.array(xyz);v=vec(a)
  end=b+v*(r+k)+Z*(.52*k+.04)
  axes.append(([b,b+v*r+Z*.073,end],[.112,.091,.057],.089))
  scars.append((end,unit(end-b)))
  if not lod:
   limb('Twigs',[end-v*.026,end+.058*v+Z*.042,end+.11*v+Z*.081],[.052,.038,.029],9,0x79543a)
   limb('Twigs',[end+.062*v+Z*.05,end+.072*v+Z*.118],[.016,.004],5,0x9d7854)
 # Small old branch sockets on the lower bole, offset for each form.
 for index,a,radius in [[(3,-1.35,.081),(4,-2.38,.063)],[(3,-1.85,.093),(4,-.52,.059)],[(4,-1.62,.086),(3,-1.08,.056)]][var]:
  *xyz,r=leaders[index//20][index%20]
  b=np.array(xyz);normal=unit(vec(a)+Z*.21)
  end=b+normal*(r+.022)
  axes.append(([b,b+normal*r*.71,end],[radius*1.17,radius,radius*.76],.044))
  scars.append((end,normal))
 for j,(idx,x,y,z) in enumerate(fans):
  *xyz,r=leaders[idx//20][idx%20];b=np.array(xyz);end=pt(x,y,z)
  a=np.arctan2(y-b[1],x-b[0]);v=vec(a);s=vec(a+pi/2)
  bend=R(-.28,.28)
  reach=np.linalg.norm(end-b)
  w=min(r*.84,reach*.035+.014)
  path=[b]
  for t in [.18,.35,.55,.72,.88,1]:
   q=b+(end-b)*t+s*(sin(t*pi)*bend+R(-.09,.09))
   q+=Z*(R(-.077,.075)+.11*sin(t*2*pi)) + v*R(-.079,.079)
   path.append(q)
  radii=np.maximum([.067,.061,.052,.048,.039,.031,.019],np.array([1.28,1,.86,.75,.59,.39,.2])*w)
  axes.append((path[:5],radii[:5],.075))
  limb('Boughs',path[3:],radii[3:],10,0x938675)
  # Secondary branches divide into staggered fans that carry the upper leaf sprays.
  for k in range(4):
   theta=a+[-1.16,1.22,-.48,.37][k]+R(-.3,.3)
   start=path[3+k]
   dest=start+vec(theta)*R(.47,1.02)*[.91,1.01,.98][var]+Z*R(.25,.76)
   if var==1 and k==0:dest[2]+=.19
   m=(start+dest)*.5+vec(theta+1.31)*R(-.22,.18)-Z*R(.02,.16)
   if lod<2:limb('Boughs',[start,m,dest],[.043,.028,.013],6,0xa5927b)
   else:
    strip('Twigs',start,m,.038,0x775d41)
    strip('Twigs',m,dest,.022,0x816746)
   for n in range(7):
    o=m if n<2 else dest
    u=theta+2.39996*n+R(-.44,.44)
    tip=o+vec(u)*R(.27,.7)+Z*R(-.35,.46)
    if n==6:tip=o+vec(u)*.17+Z*.54
    # Consume the same random stream at every LOD, even on open portions.
    if n!=6 and (j*41+k*13+n*17+var*37)%13 < 2:continue
    mid=o+(tip-o)*.48+vec(u+.9)*.112-Z*.09
    if lod<2:limb('Twigs',[o,mid,tip],[.016,.012,.0045],4,0x837449)
    else:strip('Twigs',o,tip,.021,0x765d42)
    pads.append((tip,u,j,k,n))
 from heartwood import sculpt
 P,F,C,uv=sculpt(axes,lod,scars)
 emit('Trunk',P,F,C,UV=uv)

def atlas():
 # Repeatable bark on the left. Each right-hand tile holds a leaflet, leaf or spray.
 n=1024
 y,x=np.mgrid[0:n,0:n//2]/n
 rg=np.random.default_rng(431)
 def noise(w,h,u=x,v=y):
  return map_coordinates(rg.normal(size=(h,w)),[v*h,u*w],order=3,mode='grid-wrap')
 warp=x+.012*noise(17,6)+.0016*noise(61,31)
 seams=np.abs(noise(35,11,warp)+.17*noise(152,18,warp))
 fissure=np.exp(-seams*6.5)*np.clip(1+noise(36,9)*.5,.15,1)
 base=209+10*noise(35,8,warp)+9*noise(133,32,warp)+8*noise(372,126)+8*noise(744,569)
 lichen=np.clip((noise(21,22)+.39*noise(133,90)-1.13)*1.3,0,1)
 grain=(base-67*fissure+17*np.exp(-np.abs(seams-.33)*7))*(1-lichen*.43)+lichen*117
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
  def compound(b,a,h,shade):
   d=axis(a)*h
   rod(b,b+d*.7,.012*h,192)
   for j in range(3):
    for sign in (-1,1):
     t=.16+.215*j+sign*.006
     point=b+d*t
     tip=point+axis(a+sign*(1.25-.178*j+r(-.04,.04)))*h*(.341-.011*j)
     rod(point,point+(tip-point)*.12,.009*h,189)
     leaflet(point+(tip-point)*.079,tip,.276,r(211,247)*shade,lod==1)
   leaflet(b+d*.68,b+d,.285,247*shade,lod==1)
  if not lod:
   b=np.zeros(2)
   rod(b,np.array([0,.09]),.02,199)
   leaflet(np.array([0,.061]),axis(r(-.037,.037))*.993,.424,228,True)
  elif lod==1:
   compound(np.zeros(2),r(-.041,.041),.963,1)
  else:
   # Four compound leaves around the stem of each short shoot.
   for j in range(4):
    a=[-1.09,.97,-.57,.29][j]*r(.87,1.08)
    b=np.array([.038*sin(i+j),.19+.104*j])
    rod(np.zeros(2),b,.012,191)
    compound(b,a,[.42,.431,.456,.449][j],r(.89,1.05))
  tile=tile.resize((256,512),Image.Resampling.LANCZOS)
  pix=np.array(tile)
  pix[pix[:,:,3]<32,:3]=222
  im.paste(Image.fromarray(pix),(512+256*(i%2),512*(i//2)))
 out=io.BytesIO()
 im.save(out,format='PNG')
 return out.getvalue()

def spray(p,d,side,col,i,up,fold):
 # The centre edge of each card follows the leaf axis.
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
 # One terminal leaflet and three opposite pairs along a common axis.
 d=vec(a)*cos(tilt)+Z*sin(tilt)
 # Sample the entire compound blade to find clear sites for fruit.
 s=vec(a+pi/2)*cos(twist)+np.cross(d,vec(a+pi/2))*sin(twist)
 up=unit(np.cross(d,s)+Z*.58)
 for t in (.16,.36,.56,.76,.96):
  leaf_centres.append(p+d*length*t)
  for sign in (-1,1):leaf_centres.append(p+d*length*t+sign*s*length*.273)
 if lod:
  # Match mean foliage coverage at 56 degrees across the three levels.
  spray(p,d*length*1.12736,s*length*.43875,c,seed%4,up,False)
  return
 strip('Petioles',p,p+length*.69*d,.0021,0x9e9b43)
 for j in range(3):
  for sign in (-1,1):
   t=.16+.215*j+sign*.006
   angle=1.25-.178*j+.04*sin(seed+j)
   axis=unit(s*sign*sin(angle)+d*cos(angle)-Z*(.06+.113*sin(seed*7+j+sign)))
   side=unit(np.cross(up,axis))
   h=length*(.341-.011*j)*(.995+.052*sin(seed+3*j))
   spray(p+d*t*length,axis*h,side*h*.256,c*(1+.072*sin(seed+j*7+sign)),(seed+j+sign)%4,up,True)
 spray(p+d*.69*length,d*.32*length,s*.084*length,c*1.06,seed%4,up,True)

# Fruits grow in loose hanging panicles. Three subtle longitudinal ridges,
# a narrow neck under the stalk and a bloom on the dark skin.
fruitFaces=[]
def bunch(p,a,seed,b):
 global fruitCount
 r=random.Random(seed).uniform
 bend=p+vec(a)*.061-Z*.043
 limb('Fruit',[p,bend,b],[.0047,.0037,.0026],5,0xa58244)
 ripe=seed%6!=0
 count=4+seed%3
 for i in range(count):
  ang=a+i*tau/count+.042*sin(i*7+seed)
  u=vec(ang);s=vec(ang+pi/2)
  d=unit(u*r(.15,.56)-Z)
  normal=np.cross(d,s)
  start=b+(bend-b)*(.048*i)
  q=start+u*r(.052,.064)-Z*(.026+.017*i)
  limb('Fruit',[start,start+(q-start)*.6+Z*.009,q],[.0025,.002,.0026],4,0x99a543)
  h=r(.051,.069)
  c=rgb(rngFruit[(seed+i)%len(rngFruit)] if ripe or i<2 else 0x81933f)
  V=[];C=[];F=[]
  sections,sides=(10,10) if not lod else (5,6)
  for ix,t in enumerate(np.linspace(0,1,sections)):
   centre=q+d*h*t+u*.0018*sin(t*pi)
   radius=h*(.021+.281*sin(pi*t)**.55)*(.93+.12*t)
   for k in range(sides):
    angle=tau*k/sides
    V.append(centre+radius*(1+.039*cos(3*angle))*(s*cos(angle)+normal*sin(angle)))
    C.append(rgb(0x989447) if ix==0 else c*(1.34-.54*t+.108*sin(angle*3)) + rgb(0x0d1219)*sin(pi*t))
    if ix:
     x=(ix-1)*sides+k;y=(ix-1)*sides+(k+1)%sides
     F.extend([[x,y,x+sides],[x+sides,y,y+sides]])
  end=(sections-1)*sides
  for k in range(1,sides-1):F.extend([[0,k+1,k],[end,end+k,end+k+1]])
  fruitFaces.append([sum(len(m[1]) for m in groups['Fruit']),len(F)])
  emit('Fruit',V,F,C)
  fruitCount+=1

rngFruit=[0x29223f,0x38214c,0x201f39,0x31244a,0x392540,0x302349,0x211d39]
def crown():
 for idx,(p,a,j,k,n) in enumerate(pads):
  rng=random.Random(12302+var*2121+idx*856)
  r=rng.uniform
  tint=rgb(rng.choice([0x306345,0x496e32,0x477638,0x487744,0x5b803c,0x285942,0x65893a]))*r(.89,1.11)
  tint*=.86+.18*np.clip((p[2]-4.5)/4,0,1)
  # Use the same shoot tips and colour phases at every distance.
  for i in range(6):
   ang=a+i*2.39996+r(-.43,.43)
   tip=p+vec(ang)*r(.18,.39)+Z*r(-.24,.37)
   if i==5:tip=p+vec(ang)*.114+Z*.321
   mid=p+(tip-p)*.49+vec(ang+1)*.083-Z*.045
   if lod==2:
    d=unit(tip-p)
    side=vec(ang+pi/2)
    side=unit(side*cos(i*1.07)+np.cross(d,side)*sin(i*1.07))
    length=(np.linalg.norm(tip-p)+.469)*1.063
    glow=.075 if i==5 else .048*sin(idx+3*i)
    spray(p-.014*d,d*length,side*.422475,tint*(.997+glow),(idx+i)%4,unit(Z+d*.49),False)
   elif not lod:limb('Twigs',[p,mid,tip],[.009,.005,.002],3,0x76663a)
   else:
    strip('Twigs',p,mid,.009,0x76663a)
    strip('Twigs',mid,tip,.006,0x866e35)
   if tip[2]<p[2]:fruit_sites.append((tip,ang,idx*783+var+i))
   for t in range(4):
    start=mid+(tip-mid)*(t/3)
    az=ang+2.4*t+r(-.33,.33)
    col=tint*r(.84,1.17)
    if t==3 and r(0,1)<.23:col=rgb(rng.choice([0x9eb847,0x90aa3c,0xc38040,0xb2b442]))
    tilt=r(-.74,.43)+.084*t
    length=r(.342,.503)
    twist=r(-.84,.84)
    if lod!=2:leaf(start,az,tilt,length,col,twist,idx*349+i*19+t)

def fruit():
 if lod==2:return
 from scipy.spatial import cKDTree
 cloud=cKDTree(leaf_centres)
 sites=[]
 for tip,a,seed in fruit_sites:
  for offset in (0,.75,-.75,1.46,-1.46):
   u=a+offset
   b=tip+vec(u)*.152-Z*.252
   clearance=cloud.query([b-Z*.007,b-Z*.08,b-Z*.145])[0].min()
   sites.append((clearance,tip,u,seed,b))
 selected=[]
 for clearance,tip,a,seed,b in sorted(sites,key=lambda s:-s[0]):
  if len(selected)>=36 or clearance<.168:break
  if all(np.linalg.norm(q-b)>.68 for q in selected):
   selected.append(b)
   bunch(tip,a,seed,b)
 print('Bunches',len(selected),'fruits',fruitCount)

def ground():
 if lod==2:return
 r=random.Random(333+var).uniform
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
  for i in range(142):
   a=r(0,tau);p=pockets[i%len(pockets)]+vec(a)*r(.055,.56)+Z*r(.002,.006)
   d=vec(a+r(0,tau))*r(.066,.136);s=np.cross(d,Z)*.26
   emit('Litter',[p,p+d*.44+s,p+d,p+d*.53-s,p+d*.47+Z*.009],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],rgb(0xb17636)*r(.54,1.18))

frame()
crown()
fruit()
ground()
g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / Tram den V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
g['extras']=dict(species='Canarium tramdenum',form=stem,level=lod,fruitCount=fruitCount,fruitFaces=fruitFaces,clusters=len(pads))
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
