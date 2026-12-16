"""Trám đen V2. Z up, export in metres. python tram_den.py SHAPE LOD (both 0..2)."""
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
 [(5,-1.77,-.84,5.92),(6,1.63,.19,6.94),(6,-.25,2.04,6.87),
 (7,-.41,-1.92,7.36),(7,-1.98,1.1,7.67),(8,1.73,1.23,7.76),
 (8,-1.92,-.67,8.39),(9,.09,1.91,8.71),(9,1.61,-1.03,8.41),
 (10,-.61,-.91,9.32),(11,1.21,.71,9.44),(12,-.63,.26,10.23)],
 [(4,-3.19,-.79,4.1),(5,3.43,.86,4.86),(5,-.67,2.56,4.87),
 (6,1.96,-2.3,5.39),(6,-1.85,-2.28,5.43),(7,-2.83,1.99,5.28),
 (7,2.09,2.12,5.91),(7,3.33,-.73,5.35),(8,-.16,-1.69,6.45),
 (8,-2.49,-.22,6.32),(9,-.94,1.81,6.54),(10,1.19,1.53,6.43),
 (11,1.16,-.77,7.02),(12,-1.02,.29,7.49)],
 [(5,-.86,.76,4.46),(6,1.92,-1.94,5.04),(6,1.09,1.99,5.51),
 (7,4.92,.7,5.33),(7,.11,-.65,5.83),(8,3.71,1.71,6.11),
 (8,4.71,-1.33,6.06),(9,1.99,-1.79,6.76),(9,1.21,.98,6.91),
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
  [(.27,.85,.1),(1.3,1.12,.136),(2.57,1.68,.148),(3.53,1.88,.166),(4.56,1.28,.123),(5.79,.78,.089)]
 ][var]
 for i,(a,reach,r) in enumerate(roots):
  d=vec(a);s=vec(a+pi/2)
  # Each principal root has its own free length before going below grade.
  crown=[{0:.54,2:.82,4:.68},{0:.79,3:.49,4:.71,5:.38},{1:.5,2:.69,3:.93,4:.43}][var].get(i,.18)
  base=np.array(leaders[0][1][:3])*pt(1,1,0)
  h=.29+crown*.62
  bend=rr(-.22,.22)
  arch=.44+crown*.38
  p=[base+Z*h,base*.7+d*.18+Z*h*.55,d*.29+s*bend*.28+Z*r*(.48+crown*1.12),
     d*(reach*.36+.09)+s*bend*.76+Z*r*(crown-.52),
     d*reach*arch+s*bend+Z*r*(crown*.46-.54),d*reach+s*bend*.48-Z*.147]
  axes.append((p,[r*.57,r*.93,r*1.04,r*.69,r*.347,.019],min(.11,r*.81)))
  if crown<.35:continue
  for j,sign in enumerate([-1,1]):
   b=p[3];v=vec(a+sign*rr(.54,.97))
   e=b+v*rr(.19,.38)+d*rr(.03,.16)
   # Fine roots sink faster than the supporting buttress.
   drop=.042+.037*crown+.024*j
   q=[b,b+.11*v+Z*(rr(-.018,.019)-drop*.55),e-Z*(rr(.008,.041)+drop),e+.12*d+v*.16-Z*.171]
   u=vec(a+sign*rr(.8,1.48))
   if not j: axes.append((q,[.059,.044,.029,.019],.042))
   if lod<2:
    if j:limb('Roots',q,[.042,.032,.021,.007],7,0x857a65)
    node=q[1]
    limb('Roots',[node,node+u*.09-Z*.012,node+u*.21+d*.073-Z*.059,node+u*.28+d*.13-Z*.105],
         [.024,.018,.012,.004],6,0x887053)
 # Callus ridges surround old broken limbs.
 scars=[];collars=[]
 for idx,a,k in [[(4,-1.17,.095),(6,2.75,.27)],[(3,-2.11,.085),(6,.61,.196)],[(4,2.97,.193),(7,-1.41,.112)]][var]:
  *xyz,r=leaders[idx//20][idx%20];b=np.array(xyz);v=vec(a)
  end=b+v*(r+k)+Z*(.52*k+.04)
  axes.append(([b,b+v*r+Z*.073,end],[.112,.091,.057],.089))
  scars.append((end,unit(end-b)))
  if not lod and k>.15:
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
  if r>.083:
   axis=unit(path[1]-b)
   collars.append((b+axis*r*1.56,axis,radii[1]))
  axes.append((path[:5],radii[:5],.075))
  limb('Boughs',path[3:],radii[3:],10,0x938675)
  # Secondary branches divide into staggered fans that carry the upper leaf sprays.
  for k in range(4):
   theta=a+[-1.16,1.22,-.48,.37][k]+R(-.3,.3)
   start=path[3+k]
   dest=start+vec(theta)*R(.47,1.02)*[.91,1.01,.98][var]+Z*R(.25,.76)
   if var==1 and k==0:dest[2]+=.31
   # Lift the interior without separating the two sides of the canopy.
   if var==1 and j in (0,1,3,4,8):dest[2]+=.24
   if var==2 and j in (0,1,4):dest[2]+=.135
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
    if n!=6 and (j,k) in [
     {(1,0),(2,2),(5,1),(9,0)}, {(0,0),(1,1),(2,0),(3,0),(4,1),(6,1),(7,0),(8,0),(10,0),(12,2)},
     {(1,0),(2,1),(3,1),(5,0),(7,0),(9,2)}
    ][var] and n in (1,2,3,4):continue
    if n!=6 and (j*41+k*13+n*17+var*37)%13 < 2:continue
    mid=o+(tip-o)*.48+vec(u+.9)*.112-Z*.09
    if lod<2:limb('Twigs',[o,mid,tip],[.016,.012,.0045],4,0x837449)
    else:strip('Twigs',o,tip,.021,0x765d42)
    pads.append((tip,u,j,k,n))
 from heartwood import sculpt
 P,F,C,uv=sculpt(axes,lod,scars,collars)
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
 base=205+12*noise(35,8,warp)+9*noise(133,32,warp)+8*noise(372,126)+8*noise(744,569)
 lichen=np.clip((noise(21,22)+.39*noise(133,90)-1.13)*1.3,0,1)
 grain=(base-82*fissure+20*np.exp(-np.abs(seams-.33)*7))*(1-lichen*.43)+lichen*117
 bark=np.stack([grain*(1-.065*lichen),grain*(1+.14*lichen),grain*(.994+.03*lichen)],2)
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
   def pos(t,k):return b+delta*t+side*(k*(sin(t*pi)**.71)*(1-.31*t)+.11*sin(t*3.5)+.048*sin(6*t+i))
   for sign in [-1,1]:
    # A few edge notches on older leaves, a swept tip and secondary veins.
    edge=[]
    for m in range(41):
     t=m/40
     loss=0.
     if not lod and i==3 and sign>0:
      loss=.27*np.exp(-((t-.37)/.044)**2)+.17*np.exp(-((t-.7)/.022)**2)
     edge.append(xy(pos(t,sign*(1-loss+.018*sin(27*t+2*i)))))
    dr.polygon(edge+[xy(pos(j/14,0)) for j in reversed(range(15))],fill=grey(c+sign*9))
    if vein:
     for t in [.16,.29,.43,.56,.69,.8]:
      rod(pos(t,0),pos(t+.055,.59*sign),.003,c+21)
      rod(pos(t+.055,.59*sign),pos(t+.13,.9*sign),.002,c+13)
   if vein:dr.line([xy(pos(j/14,0)) for j in range(15)],grey(c+42),4)
  def compound(b,a,h,shade,pairs=3):
   d=axis(a)*h
   rod(b,b+d*.7,.012*h,192)
   for j in range(pairs):
    for sign in (-1,1):
     t=.155+.444*j/(pairs-1)+sign*.007
     point=b+d*t
     tip=point+axis(a+sign*(1.25-.356*j/(pairs-1)+r(-.04,.04)))*h*(.349-.024*j/(pairs-1))
     rod(point,point+(tip-point)*.12,.009*h,189)
     leaflet(point+(tip-point)*.079,tip,.276,r(211,247)*shade,lod==1)
   leaflet(b+d*.68,b+d,.285,247*shade,lod==1)
  if not lod:
   b=np.zeros(2)
   rod(b,np.array([0,.09]),.02,199)
   leaflet(np.array([0,.061]),axis(r(-.037,.037))*.993,.424,228,True)
  else:
   compound(np.zeros(2),r(-.041,.041),.963,1,[2,3,3,4][i])
  tile=tile.resize((256,512),Image.Resampling.LANCZOS)
  pix=np.array(tile)
  pix[pix[:,:,3]<32,:3]=222
  im.paste(Image.fromarray(pix),(512+256*(i%2),512*(i//2)))
 out=io.BytesIO()
 im.save(out,format='PNG')
 return out.getvalue()

def spray(p,d,side,col,i,up,fold,accent=None):
 # The centre edge of each card follows the leaf axis.
 x=.5+.25*(i%2);y=.5*(i//2)
 if fold:
  # Vary arch and twist along the midrib rather than tilting a flat blade.
  mid=p+d*.51+up*(.009+.006*sin(53*p[0]+17*p[1]+11*p[2]))
  tipSide=side+up*(.006*sin(7*p[0]+17*p[2]))
  if i==3:d=d-Z*.024
  V=[p-side,p+side,mid-side,mid+side,p+d-tipSide,p+d+tipSide]
  uv=[[x,y+.5],[x+.25,y+.5],[x,y+.25],[x+.25,y+.25],[x,y],[x+.25,y]]
  F=[[0,1,2],[2,1,3],[2,3,4],[4,3,5]]
  normals=np.array([unit(up-d*.8),unit(up-d*.8),up,up,unit(up+d*2.4),unit(up+d*2.4)])
  C=[col*.85,col*.85,col,col,col*1.09,col*1.09]
 else:
  V=[p-side,p+side,p+d-side,p+d+side]
  uv=[[x,y+.5],[x+.25,y+.5],[x,y],[x+.25,y]]
  F=[[0,1,2],[2,1,3]]
  C=col if accent is None else [col*.87,col*.87,accent,accent];normals=np.tile(up,(4,1))
 emit('Leaves',V,F,C,normals,uv)

leaf_centres=[]
fruit_sites=[]

leafletCounts=[]
shoots=[]
def leaf(p,a,tilt,length,c,twist,seed,young):
 d=vec(a)*cos(tilt)+Z*sin(tilt)
 s=vec(a+pi/2)*cos(twist)+np.cross(d,vec(a+pi/2))*sin(twist)
 up=unit(np.cross(d,s)+Z*.58)
 # Leaf age and position affect both leaflet count and spacing.
 v=(seed*491+37)%100
 pairs=2 if v<(55 if young else 17) else (4 if v>83 and not young else 3)
 leafletCounts.append(2*pairs+1)
 for t in (.16,.36,.56,.76,.96):
  leaf_centres.append(p+d*length*t)
  for sign in (-1,1):leaf_centres.append(p+d*length*t+sign*s*length*.291)
 if lod:
  tile=0 if pairs==2 else (3 if pairs==4 else 1+seed%2)
  if lod==2:
   shoots[-1][1].append((p,d*length*1.112,s*length*.439,c,tile,up))
  else:spray(p,d*length*1.112,s*length*.439,c,tile,up,False)
  return
 strip('Petioles',p,p+length*.69*d,.0021,0x9e933d if not young else 0xbd8148)
 for j in range(pairs):
  for sign in (-1,1):
   t=.155+.444*j/(pairs-1)+sign*.007
   angle=1.25-.356*j/(pairs-1)+.084*sin(seed+5*j)
   axis=unit(s*sign*sin(angle)+d*cos(angle)-Z*(.075+.142*sin(seed*7+j+sign)))
   side=unit(np.cross(up,axis))
   h=length*(.349-.024*j/(pairs-1))*(.989+.074*sin(seed+3*j+sign))
   damaged=not young and (seed+3*j+sign)%21==0
   tile=3 if damaged else (seed+j+sign)%3
   tone=rgb(0x917035)*.91 if damaged and seed%5==0 else c*(1+.078*sin(seed+j*7+sign))
   spray(p+d*t*length,axis*h,side*h*(.232+.022*sin(j+seed)),tone,tile,up,True)
 spray(p+d*.69*length,d*.32*length,s*.078*length,c*1.04,seed%3,up,True)

# Hanging drupes, each with a shallow three-sided section, stem collar,
# waxy bloom and a slightly off-axis tip. Ripeness varies within the panicle.
fruitFaces=[]
bunchSizes=[]
def bunch(p,a,seed,b):
 global fruitCount
 source=random.Random(9931+seed*173)
 r=source.uniform
 bend=p+vec(a)*.072-Z*.048
 limb('Fruit',[p,bend,b],[.0045,.0034,.0027],5,0x977743)
 count=source.choices([3,4,5,6,7],[1,3,5,3,1])[0]
 bunchSizes.append(count)
 # Bias the hanging stems to one side while keeping the fruits apart.
 phase=r(0,tau)
 drift=vec(a+r(-1,1))*r(.012,.043)
 ripeness=r(.07,.91)
 for i in range(count):
  ang=phase+i*tau/count+r(-.086,.086)
  u=vec(ang);s=vec(ang+pi/2)
  d=unit(u*r(.073,.38)-Z+drift*2)
  normal=np.cross(d,s)
  t=i/max(1,count-1)
  start=b+(bend-b)*(.42*t)
  arm=r(.044,.059)+.006*(count-3)
  q=start+u*arm+drift*(1-.54*t)-Z*(.048+r(.002,.053)+.037*(1-t))
  joint=start+(q-start)*r(.34,.6)+Z*r(.004,.016)
  limb('Fruit',[start,joint,q],[.0027,.0021,.00245],4,0x928344 if i%3 else 0x858b43)
  h=r(.046,.062)
  stage=r(0,1)+.32*ripeness
  if stage<.285:c=rgb(source.choice([0x82923e,0x83994a,0x718037]))
  elif stage<.396:c=rgb(source.choice([0x594453,0x554151,0x575141]))
  else:c=rgb(source.choice([0x241f34,0x201e2d,0x211c30,0x2c1f38,0x201c29,0x291c2e]))
  V=[];C=[];F=[]
  sections,sides=(11,9) if not lod else (6,5)
  width=r(.251,.299)
  for ix,t in enumerate(np.linspace(0,1,sections)):
   centre=q+d*h*t+u*.0013*sin(t*pi)
   radius=h*(.009+width*sin(pi*t)**.73)*(1.08-.16*t)
   if ix==0:radius=.0024
   for k in range(sides):
    angle=tau*k/sides
    V.append(centre+radius*(1+.054*cos(3*angle+.24*t))*(s*cos(angle)+normal*sin(angle)))
    wax=rgb(0x0d1216)*sin(pi*t)*(.81+.26*cos(angle*2+seed))
    C.append(rgb(0x84713d) if ix==0 else c*(1.14-.31*t+.065*sin(angle*3))+wax)
    if ix:
     x=(ix-1)*sides+k;y=(ix-1)*sides+(k+1)%sides
     F.extend([[x,y,x+sides],[x+sides,y,y+sides]])
  end=(sections-1)*sides
  for k in range(1,sides-1):F.extend([[0,k+1,k],[end,end+k,end+k+1]])
  fruitFaces.append([sum(len(m[1]) for m in groups['Fruit']),len(F)])
  emit('Fruit',V,F,C)
  fruitCount+=1

def crown():
 for idx,(p,a,j,k,n) in enumerate(pads):
  rng=random.Random(12302+var*2121+idx*856)
  r=rng.uniform
  tint=rgb(rng.choice([0x306345,0x496e32,0x477638,0x487744,0x5b803c,0x285942,0x65893a]))*r(.89,1.11)
  tint*=.86+.18*np.clip((p[2]-4.5)/4,0,1)
  # New growth is concentrated on a small set of terminal twigs.
  flush=(j*43+k*71+var*29)%17<4 and n>=2
  spring=rgb([0x9da342,0xbe7740,0x9dba4b,0xb59443][(j*5+k+var)%4])
  if flush:tint=tint*.79+spring*.21
  for i in range(6):
   ang=a+i*2.39996+r(-.43,.43)
   tip=p+vec(ang)*r(.18,.39)+Z*r(-.24,.37)
   if i==5:tip=p+vec(ang)*.114+Z*.321
   mid=p+(tip-p)*.49+vec(ang+1)*.083-Z*.045
   budding=flush and (i+idx)%3!=0
   if lod==2:shoots.append((p,[]))
   elif not lod:limb('Twigs',[p,mid,tip],[.009,.005,.002],3,0x76663a)
   else:
    strip('Twigs',p,mid,.009,0x76663a)
    strip('Twigs',mid,tip,.006,0x866e35)
   if tip[2]<p[2]:fruit_sites.append((tip,ang,idx*783+var+i))
   for t in range(4):
    start=mid+(tip-mid)*(t/3)
    az=ang+2.4*t+r(-.33,.33)
    col=tint*r(.84,1.17)
    young=budding and t>=2
    if young:col=spring*r(.89,1.16)
    if t==0 and not young and (idx*5+i)%32==0:col=rgb(0x8e7335)
    tilt=r(-.74,.43)+.084*t
    length=r(.338,.505)*(.81 if young else 1)
    twist=r(-.84,.84)
    leaf(start,az,tilt,length,col,twist,idx*349+i*19+t,young)

def envelope():
 # Sample the opaque area of each leaf and project from several directions.
 # Trim the most redundant cards in small batches, preserving the crown edges.
 from scipy.sparse import csr_matrix
 blades=[leaf for _,leaves in shoots for leaf in leaves]
 p,d,w=map(np.array,zip(*(leaf[:3] for leaf in blades)))
 ink=Image.open(io.BytesIO(atlas())).getchannel('A')
 positions=[];owners=[]
 for i in range(4):
  x=512+256*(i%2);y=512*(i//2)
  alpha=ink.crop((x,y,x+256,y+512)).resize((14,20),Image.Resampling.BOX)
  row,col=np.where(np.array(alpha)>=82)
  idx=np.array([k for k,b in enumerate(blades) if b[4]==i])
  points=p[idx,None]+d[idx,None]*(1-(row+.5)/20)[:,None]+w[idx,None]*((col+.5)/7-1)[:,None]
  positions.append(points.reshape(-1,3))
  owners.append(np.repeat(idx,len(row)))
 points=np.concatenate(positions)
 rows=np.concatenate(owners)
 views=[]
 for elevation,n in ((.18,4),(.97738,8)):
  for angle in np.arange(n)*2*pi/n:
   u=vec(angle);v=vec(angle+pi/2)*sin(elevation)+Z*cos(elevation)
   xy=np.floor((points@np.stack((u,v),1))*21).astype(np.int32)
   views.append(xy[:,0]*700+xy[:,1]+len(views)*450000+225000)
 cols=np.concatenate(views)
 M=csr_matrix((np.ones(len(cols),np.float32),(np.tile(rows,len(views)),cols)),shape=(len(blades),cols.max()+1))
 M.data.fill(1)
 M=M[:,np.asarray(M.sum(axis=0)).ravel()>0]
 active=np.ones(len(blades),np.float32)
 target=int(len(blades)*.42)
 while active.sum()>target:
  score=M@(1/np.maximum(1,M.T@active)**2)
  score[active==0]=np.inf
  count=min(int(active.sum())-target,int(active.sum()*.09))
  active[np.argsort(score)[:count]]=0
 for index,(origin,leaves) in enumerate(shoots):
  selected=[b for k,b in enumerate(leaves) if active[index*4+k]]
  if not selected:continue
  end=selected[-1][0]
  side=unit(np.cross(end-origin,vec(index*2.4)))*.012
  emit('Twigs',[origin-side,origin+side,end],[[0,1,2]],rgb(0x715036))
  for start,axis,width,col,tile,up in selected:
   spray(start,axis,width,col,tile,up,False)


def fruit():
 if lod==2:return
 from scipy.spatial import cKDTree
 cloud=cKDTree(leaf_centres)
 sites=[]
 for tip,a,seed in fruit_sites:
  for offset in (0,.75,-.75,1.46,-1.46):
   u=a+offset
   b=tip+vec(u)*.157-Z*.244
   clearance=cloud.query([b+Z*.043,b-Z*.02,b-Z*.099,b-Z*.167])[0].min()
   sites.append((clearance,tip,u,seed,b))
 selected=[]
 for clearance,tip,a,seed,b in sorted(sites,key=lambda s:-s[0]):
  if len(selected)>=[27,41,33][var] or clearance<.185:break
  if all(np.linalg.norm(q-b)>.68 for q in selected):
   selected.append(b)
   bunch(tip,a,seed,b)
 print('Bunches',len(selected),'fruits',fruitCount)

def ground():
 if lod==2:return
 r=random.Random(333+var).uniform
 # Wind traps dry leaves and grasses in pockets, leaving bare soil between roots.
 pockets=[vec(j*2.4+r(-.36,.36))*r(.43,1.28) for j in range(9)]
 for k in range(78 if not lod else 38):
  a=r(0,tau);p=pockets[(k*k+2*k)%len(pockets)]+vec(a)*r(.025,.37)+Z*.004
  size=r(.46,1.31)
  for j in range(int(r(5,11))):
   ang=a+j*2.4+r(-.62,.65)
   s=vec(ang+pi/2)*r(.004,.012)
   h=r(.025,.142)*size
   q=p+vec(ang)*h*r(.16,.88)+Z*h
   end=q+vec(ang)*h*r(.27,.84)-Z*h*r(-.28,.53)
   emit('Grass',[p-s,p+s,q-s*.67,q+s*.67,end],[[0,1,2],[2,1,3],[2,3,4]],rgb([0x617437,0x818849,0x526534,0x897236][k%4])*r(.57,1.19))
 if not lod:
  for i in range(103):
   a=r(0,tau);p=pockets[i%len(pockets)]+vec(a)*r(.04,.46)+Z*r(.002,.006)
   d=vec(a+r(0,tau))*r(.051,.122);s=np.cross(d,Z)*.26
   emit('Litter',[p,p+d*.44+s,p+d,p+d*.53-s,p+d*.47+Z*.009],[[0,1,4],[1,2,4],[2,3,4],[3,0,4]],rgb([0x87623b,0x654126,0x9d6b2f,0xac884f,0x736335][i%5])*r(.61,1.09))

frame()
crown()
if lod==2:envelope()
fruit()
ground()
g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / Tram den V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
g['extras']=dict(species='Canarium tramdenum',form=stem,level=lod,fruitCount=fruitCount,fruitFaces=fruitFaces,clusters=len(pads),leafletCounts=leafletCounts,bunchSizes=bunchSizes)
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
