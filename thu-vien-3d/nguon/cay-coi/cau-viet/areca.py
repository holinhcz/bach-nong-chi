"""Areca catechu. Metres, z up. python3 areca.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
ids=['cau-non','cau-truong-thanh','cau-sai-qua','cau-gia','cau-moc-cum']
stem=ids[var];dry=var==3
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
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
 if (name=='Trunk' and lod<2) or name=='Leaves':
  if UV is None:UV=np.full((len(V),2),.24) if name=='Leaves' else V[:,[0,2]]*.68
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
def stem_body(path,H,r,green,age,phase):
 # Ring scars compressed at the crown and near the root collar.
 n=[24,12,8][lod]
 a=np.linspace(0,tau,n+1)
 axes=np.stack((np.cos(a),np.sin(a),0*a),axis=1)
 base=rgb([0xb69966,0xc5b191,0xc1ac8e,0xa28a70,0xb9ab94][var])
 count=round(H/.212)
 w=np.array([(.63+.56*sin((i+.4)*pi/count))*R(.63,1.39) for i in range(count)])
 stops=np.r_[0,w.cumsum()/sum(w)]
 rows=[]
 for i,(x,y) in enumerate(zip(stops,stops[1:])):
  if lod==2 and i%4:continue
  shape=[[(0,1.045,.82),(.061,1.016,1.09),(.33,1,1),(.821,1,.99),(.922,1.01,.72),(.974,1.027,.63)],[(0,1.03,1.13),(.79,1,1),(.96,1.03,.59)],[(0,1.028,.84),(.19,1.012,1.055)]][lod]
  for t,bulge,value in shape:rows.append((mix(x,y,t),bulge,value))
 rows.append((1,1,.68))
 V=[];N=[];C=[];uv=[]
 for t,b,v in rows:
  h=t*H
  radius=r*(1+.54*exp(-h*6.25)+.06*cos(t*5)-.079*t+.078*sin(3*t))
  radius*=1+age*.067*cos(t*10)+.018*sin(t*22+phase)
  shifts=(.021*np.sin(a+phase+t*23)+.008*np.cos(3*a+13*t)+.005*np.sin(5*a+t*29))*sin(t*pi)**.36
  rx=radius*b*(1+.021*np.sin(a*3+4*t+phase)+.037*np.cos(a*7)*exp(-h*5))
  P=path(t)+axes*rx[:,None]+shifts[:,None]*Z
  worn=.5+.25*np.cos(a*2+t*18)+.25*np.sin(a*5-t*29+phase)
  silver=.37+.28*np.sin(11*t+phase)+.21*np.cos(24*t+1)
  c=mix(base,rgb(0xccc9b1),silver*(.79 if age else .58))
  c=mix(c,rgb(0x735030),exp(-h*1.72)*.97)
  c=mix(c,rgb(0x756840),max(0,t-.81)*3.8)
  c=mix(c,rgb(0x637029),green*.28)
  mask=.51+.21*np.sin(5*a+18*t)+.27*np.sin(a*3-t*47+phase)+.14*np.sin(11*a+81*t)
  lichen=np.clip((mask-.48)*1.38,0,.89)*(.34+.39*age+.51*exp(-h*1.15))
  erosion=.32+.68*np.clip(.44+.32*np.sin(a*2.0+57*t)+.28*np.cos(t*31+phase),0,1)
  value=1-(1-v)*erosion
  color=c*(value*(.95+.14*worn))[:,None]
  color=mix(color,rgb(0x5c6536),lichen[:,None])
  patina=np.maximum(0,np.sin(a*4+phase+t*28)*.48+np.cos(a*7-t*53)*.48-.36)
  color=mix(color,rgb(0xa3a577 if age else 0x938766),patina[:,None]*.56)
  color*=1+.033*np.cos(13*a[:,None]+t*7+phase)
  if h<.48:
   color=mix(color,rgb(0x805836),.94*exp(-h*4.9))
  if H-h<.33:
   color=mix(color,rgb(0x877a45),.66*exp((h-H)*8))
  C.extend(color*1.092)
  slope=(path(t+.0003)-path(t-.0003))/(.0006*H)
  V.extend(P);N.extend(norm(axes+Z*(.54*exp(-h*6.25)+.03-(axes@slope)[:,None])))
  uv.extend(np.stack((a/tau+phase,a*0+h*.86),axis=1))
 emit('Trunk',V,quilt(len(rows),n+1),C,N,uv)
 # The first ring of the crown uses the exact last ring and normals of the trunk.
 return P[:-1].copy(),np.asarray(N[-n-1:-1]),np.asarray(C[-n-1:-1])
def shaft(path,H,r,size,old,joint,phase):
 p=path(1)
 lean=(p-path(.999))/(.001*H)-Z
 def axis(t):
  return p+Z*(t*size)+lean*size*(t-.419*t*t)
 n=len(joint[0])
 angles=np.arange(n)*tau/n
 cols=np.stack([np.cos(angles),np.sin(angles),np.zeros(n)],axis=1)
 rows=[(0,.96,0x807243),(.014,.967,0x8c7c46),(.025,.989,0x91763e),(.037,1.013,0x938836),(.078,1.077,0x8e9b2d),(.158,1.137,0x8ca32f),(.264,1.165,0x829c28),(.423,1.112,0x6f9722),(.59,1.019,0x5d8724),(.76,.964,0x537625),(.921,.862,0x567b1d),(1.047,.734,0x526d15),(1.127,.466,0x465b19),(1.15,.01,0x384311)]
 if lod==2:rows=rows[::3]+rows[-1:]
 elif lod and not old:rows=rows[:4]+rows[5:10:2]+rows[10:]
 T,B,_=np.asarray(rows).T
 def radius(t,a):
  return r*np.interp(t,T,B)*(1+.021*np.sin(3*a-t*1.9)+.013*np.cos(5*a+t*1.7))
 def skin(t,a,extra=0):
  return axis(t)+vec(a)*(radius(t,a)+extra)
 def hue(t):
  col=np.array([np.interp(t,T,q) for q in np.array([rgb(x[2]) for x in rows]).T])
  return mix(col,rgb(0x8d692e),old*.32)
 V=[joint[0]];N=[joint[1]];C=[joint[2]*.923]
 for t,sz,shade in rows[1:]:
  bump=r*(.047*np.sin(2*angles+phase)+.032*np.cos(3*angles-t*4))*min(1,t*47)*exp(-t*10)
  section=axis(t)+cols*radius(t,angles)[:,None]+Z*bump[:,None]
  if t<.06:
   section=mix(joint[0]+axis(t)-p,section,min(1,t/.06))
  V.append(section)
  luma=.978+.053*np.sin(11*angles+t*2.7)+.076*np.sin(angles*3-t)+.083*np.cos(2*angles+t)+.031*np.cos(angles*7+2*t)
  stain=np.clip(.37*np.sin(angles*3+t*7+phase)+.38*np.cos(angles*5-t*1.8)+.13,0,1)
  base=mix(hue(t),rgb(0xc4ad5f),stain[:,None]*(.09+.22*old+.14*exp(-t*5)))
  C.append(luma[:,None]*base)
 V=np.stack(V)
 normal=norm(np.cross(np.roll(V,-1,1)-np.roll(V,1,1),np.gradient(V,axis=0)))
 normal[0]=joint[1]
 emit('Crown',V,rings(len(rows),n),np.vstack(C),normal)
 if not lod:
  # Weathered underside of the last two fallen sheaths. Edges thin out into the green.
  for i in range(2):
   a0=phase+pi*i+.31
   w=22
   verts=[];colors=[]
   for v in [0,.19,.3,.41,.51,.81,1]:
    for q in np.linspace(-1,1,w):
     a=a0+q*1.93+.082*v
     t=.033+.013*sin(3*a+.83)+.005*sin(a*6)+.007*sin(4*q)+(.021+.009*cos(a))*(v-.45)
     f=sin(pi*v)**.64*(1-q**4)
     extra=r*(.074*f+.022*sin(a*7)*f-.012)
     verts.append(skin(t,a,extra))
     tone=mix(rgb(0x745321),rgb(0xc49c56),.5+.25*cos(q*7)+.25*sin(29*q))
     colors.append(mix(hue(t),tone,min(1,f*1.7))*(.76+.25*v+.13*sin(a*14)))
   emit('Crown',verts,quilt(7,w),colors)
 # Fine, tapered scars left by successive wraps of the leaf sheath.
 if lod<2:
  for j in range(5 if not lod else 3):
   V=[];C=[];nq=22 if not lod else 13
   for f in np.linspace(0,1,nq):
    a=phase+2.4*j+(f-.5)*2.96
    h=.065+j*.093+.448*f**1.45+.012*sin(7*f+phase)
    for k in [-1,0,1]:
     t=h+k*.009*sin(pi*f)
     V.append(skin(t,a,r*(.039+.022*(1-abs(k))-(abs(2*f-1)**5)*.13)))
     C.append(mix(hue(t),rgb(0xc4a964 if old else 0xbfc15e),.11+.26*sin(pi*f))*(.93+.12*k))
   emit('Crown',V,quilt(nq,3),C)
 return axis,skin,hue
def petiole(mid,L,a,tone,dead,crown,t,r):
 # Flattened flared base that cups the stem, then rolls into a grooved leaf stalk.
 axis,skin,hue=crown
 col=mix(tone,rgb(0xa0793d if dead else 0xc1ad53),.36)
 n=[10,7,5][lod]
 theta=np.arange(n)*tau/n
 vertices=[];colors=[]
 if lod<2:
  sections=[(-.39,1.31,-.152),(-.32,1.283,-.035),(-.244,1.206,.012),(-.167,1.005,.071),(-.125,.836,.113)] if not lod else [(-.29,1.05,-.19),(-.135,.91,.074)]
  for z,span,relief in sections:
   level=t+z*(1.04 if dead else .93)
   for q in theta:
    side=sin(q)
    ang=a+side*span+.198*z
    outward=cos(q)
    rise=level+side*.018+.032*side**2
    ridge=(.032+.039*side**2+.10*max(0,z+.18))*outward
    offset=r*(relief+ridge-.045*side**2-.032)
    verts=skin(rise,ang,offset)
    vertices.append(verts)
    start=mix(hue(rise),rgb(0x84622d),.88 if dead else 0)
    c=mix(start,col,max(0,1+z*4.4)*.6)
    c=mix(c,rgb(0xc99955 if dead else 0xb8be61),abs(side)**12*.53)
    colors.append(c*(.92+.091*outward+.087*side))
 # Midrib coordinates stay locked to the leaflet bases.
 s0=.081 if dead else .062
 sample=[s0,.096,.126]+list(np.linspace(.17,1,16)) if lod<2 else list(np.linspace(0,1,8))
 lateral=vec(a+pi/2)
 start=len(vertices)
 for b in sample:
  center=mid(b)
  tangent=unit(mid(min(1,b+.002))-mid(max(0,b-.002)))
  lateral=unit(lateral-tangent*lateral.dot(tangent))
  out=np.cross(lateral,tangent)
  fade=exp(-b*26)
  width=L*(.0153-.0139*b)+r*.27*fade
  depth=L*(.0121-.011*b)+r*.123*fade
  if lod==2:width*=1.16
  for q in theta:
   side=sin(q);face=cos(q)
   groove=(.095*face+.20*max(0,-face))*(1-side*side)
   pos=center+side*width*lateral+(face+groove-.62*side**2*fade)*out*depth
   vertices.append(pos)
   edge=abs(side)**6
   c=mix(hue(t) if not dead else rgb(0x80612c),col,.4+.6*(1-fade))
   colors.append(c*(.95+.12*edge+.068*face+.084*side))
 if start:
  # Roll each edge of the wrapped sheath continuously into the curved underside.
  A=np.array(vertices[start-n:start]);D=np.array(vertices[start:start+n])
  span=np.linalg.norm(D-A,axis=1)[:,None]
  B=A+span*.49*norm(A-np.array(vertices[start-2*n:start-n]))
  C=D-span*.38*norm(np.array(vertices[start+n:start+2*n])-D)
  steps=5 if lod==0 else 2
  arcs=[];hues=[]
  for k in range(1,steps+1):
   t=k/(steps+1)
   arcs.extend((1-t)**3*A+3*t*(1-t)**2*B+3*t*t*(1-t)*C+t**3*D)
   hues.extend(mix(np.array(colors[start-n:start]),np.array(colors[start:start+n]),t))
  vertices[start:start]=arcs;colors[start:start]=hues
 emit('Rachis',vertices,rings(len(vertices)//n,n),colors)
 # The polygonal spine is the anchor, even where its chord cuts across the spline.
 points=np.array([mid(t) for t in sample])
 def anchor(t):
  j=min(len(sample)-2,max(0,np.searchsorted(sample,t)-1))
  return mix(points[j],points[j+1],(t-sample[j])/(sample[j+1]-sample[j]))
 return anchor
def leafuv(lane,t,tile):
 # Eight patches: four living leaves, four dry; 4px guard bands for mipmapping.
 return ((tile%4*128+4+(lane+1)*59.5)/512,
         (tile//4*256+4+t*247)/512)
def frond(crown,t0,r,a,L,elev,bow,tone,flavor,young=False,dead=False):
 # The rachis bends most at its outer third. Leaflets are staggered in groups.
 seed(flavor)
 u=vec(a);v=vec(a+pi/2)
 axis,skin,hue=crown
 p=skin(t0,a,-r*.33 if lod==2 else r*.152)
 sway=R(-.154,.154);wave=R(-.043,.043)
 theta=np.linspace(0,1,101)
 phi=elev-bow*(theta-.095*np.sin(theta*pi))+wave*np.sin(theta*6)
 if dead:phi=elev-1.64*np.sin(np.minimum(1,theta*1.84)*pi*.5)+theta*.38+.124*np.sin(8*theta)
 rr=np.r_[0,np.cumsum(np.cos(phi))[:-1]]*.01*L
 zz=np.r_[0,np.cumsum(np.sin(phi))[:-1]]*.01*L
 def mid(t):
  offset=sway*t*t+wave*sin(pi*t)
  if dead:offset+=.043*sin(8*t)*t
  return p+u*np.interp(t,theta,rr)+Z*np.interp(t,theta,zz)+v*L*offset
 anchor=petiole(mid,L,a,tone,dead,crown,t0,r)
 num=16 if young else 22
 for side in [-1,1]:
  seed(flavor*991+side)
  gaps=np.array([R(.71,1.27)*(.86+.31*cos(i*1.83+side*.73)) for i in range(num)])
  frac=(gaps.cumsum()-gaps*(.54-.17*side))/gaps.sum()
  for i in range(num):
   seed(flavor*3763+side*37+i*11)
   if (lod==2 and i%2) or (dead and R(0,1)<.135):continue
   t=.125+.864*frac[i]
   if lod==2:t=.125+.864*(frac[i]+frac[i+1])*.5
   q=anchor(t);angle=np.interp(t,theta,phi)
   fwd=u*cos(angle)+Z*sin(angle);up=Z*cos(angle)-u*sin(angle)
   arch=sin(pi*(t-.074)*1.071)**.72
   group=sin(i*1.88+side+flavor)
   length=L*(.176+.235*arch)*R(.89,1.12)*(1+.09*group)
   width=L*(.0116+.015*arch)*R(.82,1.19)*(1.18 if young else 1)*[1,1.021,2.142 if not dead else 2.277][lod]
   if i>num-3:width*=1.12
   s=(.21+.53*(1-t)**.63)*R(.83,1.16)+.061*group
   lift=R(.1,.36)+.12*group
   drop=R(.39,.69)+.062*group+.055*(1-t)
   if young:drop*=.86;lift+=.045
   if dead:
    length*=R(.58,1.14);width*=R(.77,1.31);s*=.74;drop*=1.26
   d=unit(fwd*(1.11-s)+side*v*s+up*lift)
   twist=side*R(-.26,.86)
   curl=R(-.11,.11)
   phase=R(0,tau)
   if dead:twist*=2.25;curl*=1.49
   c=tone*R(.875,1.098)*(1+.052*group)
   if dead:c=mix(c,rgb(0xcca362),R(.04,.44))
   elif R(0,1)<.06:c=mix(c,rgb(0xc5aa4a),.25)
   V=[];C=[];Normals=[];UV=[]
   profile=[[(0,.024),(.083,.51),(.215,.875),(.38,1),(.53,.952),(.68,.825),(.81,.622),(.904,.402),(.97,.161),(1,.008)],
            [(0,.024),(.27,.967),(.53,1),(.82,.695),(1,.009)],
            [(0,.019),(.31,.98),(.586,1.018),(.811,.809),(1,.42)]][lod]
   lanes=[-1,0,1] if not lod else [-1,1]
   def curve(b):
    offset=side*curl*sin(b*pi)*b
    sag=drop*(b**2.31+.031*sin(pi*2*b)*b)+.035*b*b*sin(4*b+phase)
    if dead:
     offset+=.086*b*sin(phase+b*7)
     sag+=.09*b*sin(phase+b*5)
    return q+length*(d*b+up*.049*sin(b*pi)-Z*sag+v*offset)
   # Transport the section along the blade so the tip can roll without flipping.
   prev=unit(np.cross(up,d))
   for j,(b,w) in enumerate(profile):
    point=curve(b)
    tangent=unit(curve(b+.002)-curve(max(0,b-.002)))
    lateral=unit(prev-tangent*prev.dot(tangent));prev=lateral
    normal=unit(np.cross(tangent,lateral))
    roll=twist*b**1.31+.096*sin(b*6+phase)
    lateral,normal=lateral*cos(roll)+normal*sin(roll),normal*cos(roll)-lateral*sin(roll)
    for lane in lanes:
     breadth=w*width*(1+.078*sin(7*b+phase)*lane)
     if dead and b>.3 and lane and lod!=2:breadth*=.72+.26*sin(j*3.7+phase+lane)
     if lane and .55<b<.95 and not lod and (flavor+i*3+j+lane)%19==0:breadth*=.71
     if b==0:breadth=w*width
     V.append(point+breadth*(lane*lateral+normal*(.305*(1-b*.56) if not lane and j else 0)))
     Normals.append(unit(normal*.78+Z*.25+lateral*lane*(.30 if not lod else .18)+v*side*.093))
     base=c*(.62+.36*b+.176*sin(pi*b)+(.11 if lane==0 else .052*lane))
     if b>.79:base=mix(base,rgb(0xd1984b),((b-.79)/.21)**2*(.62 if dead else (.41 if dry else .087+.28*((flavor+i)%9==0))))
     if lane and dead:base*=.9+.13*sin(b*31+phase)
     C.append(base)
     tile=(i+int(side>0)*3+flavor)%4 + (4 if dead else 0)
     UV.append(leafuv(lane,b,tile))
   faces=quilt(len(profile),len(lanes))
   if dead and lod==0 and i%3!=0:
    # Short tears open along one side of the central vein.
    cut=4*(4+i%3)+(2 if i%4 else 0)
    faces=np.delete(faces,[cut,cut+1],axis=0)
   emit('Leaves',V,faces,C,Normals,UV)
   if dead and not lod and i%4==0:
    # Long straw filaments run down from tears on a hanging leaf.
    tail=np.array(V)[14]
    rod('Leaves',[tail,tail+.035*v*side-Z*.084,tail+.057*v*side-Z*.21],[.003,.002,.00035],c*.78,3)
def nut(o,axis,rad,shade,ratio,ripe):
 n=[10,7,6][lod];A=unit(np.cross(axis,Y));B=np.cross(axis,A)
 a=np.arange(n)*tau/n
 D=np.cos(a)[:,None]*A+np.sin(a)[:,None]*B
 V=[];N=[];C=[]
 rows=[[(0,.013,.44),(.084,.62,.66),(.29,.965,.94),(.47,1,1.05),(.67,.908,1.05),(.86,.604,.94),(.983,.185,.76),(1,.012,.42)],[(0,.02,.49),(.24,.86,.91),(.48,1,1.03),(.78,.78,.89),(1,.016,.46)],[(0,.12,.56),(.185,.812,.92),(.46,1,1.1),(.789,.867,1.02),(1,.135,.72)]][lod]
 length=ratio*rad
 for t,w,k in rows:
  center=o+axis*t*length+A*(.092*rad*sin(t*pi))
  V.extend(center+D*w*rad)
  N.extend(norm(D*w+axis*((2*t-.94)**3)))
  tip=rgb(0xf7c34b if ripe else 0xb2bd51)
  color=mix(mix(shade,tip,t**2*.29),rgb(0x947122 if ripe else 0x496424),.71*exp(-t*5.5))
  C.extend(color*k*(.98+.058*np.sin(a*3+t)+.032*np.cos(a*5-t*2))[:,None])
 emit('Fruit',V,rings(len(rows),n),C,N)
 if lod!=2:
  # The three small lobes of the calyx wrap the top of each fruit.
  col=mix(rgb(0x596122),rgb(0x935523),.78 if ripe else .03)
  emit('Bunch',np.vstack((o-axis*.013+D*.012,o+axis*length*.041+D*rad*.561,o+axis*length*(.122+.044*np.cos(3*a)[:,None])+D*rad*.832)),rings(3,n),col)
  end=o+axis*length
  emit('Fruit',np.vstack((end-axis*.008+D*rad*.23,end+axis*.006+D*.001)),rings(2,n),shade*.37)
def bunch(p,side):
 ripe=side>0
 az=-.615 if ripe else pi+.445
 u=vec(az);v=vec(az+pi/2)
 base=p+u*.109+Z*(.028 if ripe else .116)
 wo=rgb(0xaf7329 if ripe else 0x748237)
 size=1 if ripe else .86
 def main(t):
  return base+size*(u*((1.32 if ripe else 1.04)*t-.46*t*t)+v*(.174*sin(t*4.1)*side)+Z*(.56*t-(1.61 if ripe else 1.32)*t*t))
 def chord(fn,steps,t):
  u=min(1,max(0,t))*(len(steps)-1)
  j=min(len(steps)-2,int(u))
  return mix(fn(steps[j]),fn(steps[j+1]),u-j)
 ts=np.linspace(0,1,[21,12,8][lod])
 rod('Bunch',[main(t) for t in ts],np.linspace(.054,.009,len(ts)),wo,[9,5,4][lod])
 # Each secondary stalk has its own insertion, reach and fruit count.
 slots=[]
 for j in range(12 if ripe else 10):
  seed(476+side*381+31*j)
  pos=.318+j*.049+R(-.012,.012)
  a=j*2.4+side*.817
  out=u*cos(a)+v*sin(a)
  lateral=unit(np.cross(out,Z))
  reach=R(.208,.374)*size*(1-.29*pos)
  length=R(.64,.94)*size*(1.11-.34*pos)
  arc=R(-.145,.145)
  def branch(t):
   return chord(main,ts,pos)+out*(reach*sin(t*1.96))+lateral*arc*t*t+u*.147*t-Z*length*(.42*t+.58*t*t)
  st=np.linspace(0,1,[8,5,4][lod])
  rod('Bunch',[branch(t) for t in st],np.linspace(.019,.005,len(st)),wo,[5,4,3][lod])
  total=pick([3,4,4,5]) if ripe else pick([3,3,4])
  for k in range(total):
   seed(7321+side*2257+28*j+k)
   b=chord(branch,st,.31+.69*k/(total-1)+R(-.027,0))
   d=unit(-Z+out*R(.31,.9)+(-1)**k*R(.27,.86)*lateral)
   rad=R(.064,.086)*size
   ratio=R(2.58,3.03)
   color=rgb(pick([0xe59f28,0xd5771a,0xe88929,0xeab135,0xc66916,0xb5a834,0xf1a226] if ripe else [0x79902a,0x95ae39,0x4d772a,0x608021,0x6a9330,0xb1aa2a]))
   slots.append((b,d,rad,color,ratio))
 # Relax neighboring fruits in a vertically scaled space and then join the pedicels.
 roots,dirs,radii,colors,ratios=map(np.array,zip(*slots))
 ends=roots+dirs*(radii*ratios*.5+.068)[:,None]
 metric=np.array([1.,1.,.676])
 for it in range(45):
  delta=(ends[:,None]-ends[None,:])*metric
  distances=np.linalg.norm(delta,axis=2)+1.e-6
  force=np.maximum(0,(radii[:,None]+radii[None,:])*1.07-distances)
  ends+=.365*(delta*(force/distances)[:,:,None]).sum(1)/metric
 for j,(b,d,rad,col,ratio) in enumerate(slots):
  if lod==2 and j%4==3:continue
  axis=unit((ends[j]-b)*.56+d*.054-Z*.048)
  r=rad*[1,1.014,1.087][lod]
  o=ends[j]-axis*(r*ratio*.5)
  if lod<2:rod('Bunch',[b,mix(b,o,.49)+Z*.013,o+axis*.017],[.011,.008,.006],wo,[4,3][lod])
  else:rod('Bunch',[b,o+axis*.016],[.013,.008],wo,3)
  nut(o,axis,r,col,ratio,ripe)
def root_system(path,origin,H,r,idx,age):
 # Short adventitious roots emerge in staggered bunches. All tips enter the soil.
 seed(83299+var*7301+idx*8753)
 collar=r*(.49+.28*age)
 whorls=[12,16,17,18,14][var]+idx
 clusters=[]
 for i in range(whorls):
  a=tau*(i+R(-.44,.44))/whorls+.36*sin(idx+var+i*.49)
  clusters.append((a,R(.65,1.17)*collar,R(1.68,2.29),R(-.39,.39),R(.81,1.12)))
 # Fine stubs and compact knotted tissue at the bottom of the leaf scars.
 n=[53,23,10][lod]
 zsteps=[(-.18,1.92,.59),(.18,1.778,.76),(.29,1.745,.81),(.43,1.675,.83),(.61,1.56,.88),(.79,1.493,.9),(.96,1.36,.94),(1.16,1.067,.94)]
 V=[];C=[]
 if lod==2:zsteps=zsteps[::3]+zsteps[-1:]
 for z,rad,bright in zsteps:
  for j in range(n):
   a=tau*j/n
   wave=.139*sin(5*a+idx)+.11*cos(a*3+var)+.081*sin(a*9+z)+.089*cos(a*2+var)
   h=collar*z*(1+wave)-.012
   q=path((h-origin[2])/H)
   V.append(q+vec(a)*r*(rad+wave*.54+.058*sin(a*21+z*1.8)+.037*cos(a*13-z*4)))
   C.append(mix(rgb(0x543d28),rgb(0x786540),max(0.,z*.77))*bright*(1+.109*sin(7*a+z)+.088*cos(a*12+z)))
 emit('Roots',V,rings(len(zsteps),n),C)
 for k,(a,base,extent,bend,scale) in enumerate(clusters):
  if lod==2 and k%2:continue
  for i in range([(5 if age>.47 else 4),2,1][lod]):
   seed(217+var*763+idx*113+51*k+13*i)
   angle=a+R(-.205,.205)
   z0=base*R(.74,1.24)
   dz=z0+.044
   d=vec(angle);side=vec(angle+pi*.5)
   w=r*R(.038,.085)*scale*[1,1.35,1.79][lod]
   stop=r*(extent+R(-.10,.25)+(.54 if i==0 and k%3==0 else 0))
   curl=bend+R(-.14,.14)
   rise=R(.615,.86)*dz
   o=path((z0-origin[2])/H)
   A=o+d*r*.91
   B=o+r*(d*1.737+side*R(-.31,.33))-Z*dz*.035
   C=o+d*(stop*.964)+side*r*curl-Z*rise*.87
   D=o+d*stop+side*r*curl-Z*dz
   assert D[2]<-.04 and A[2]>0
   t=np.linspace(0,1,[9,5,3][lod])[:,None]
   centers=A*(1-t)**3+3*B*t*(1-t)**2+3*C*t*t*(1-t)+D*t**3
   centers+=side*w*.49*np.sin(t*6.28)*np.sin(pi*t)
   shade=rgb(pick([0x765131,0x916336,0x603e25,0x876042,0x644124,0x97724b]))
   sides=5 if not lod else 3
   widths=w*(1.04-.724*t[:,0]+.189*np.sin(8.1*t[:,0]))
   clrs=shade[None,:]*(.56+.42*np.sin(t*pi)-t*.21)
   assert np.all(centers[1:,2]<centers[:-1,2])
   assert centers[-1,2]+widths[-1]<-.018
   rod('Roots',centers,widths,np.repeat(clrs,sides,axis=0),sides)
   if lod==0 and i%2==0:
    p=centers[4]
    b=p+d*w*3+side*w*R(-3,3)-Z*.012
    e=b+side*w*R(-5,5)+d*w*3
    e[2]=-.025
    rod('Roots',[p,b,mix(b,e,.4)+d*.009,e],[w*.58,w*.51,w*.39,w*.18],shade*.78,4)
def groundcover(o,r):
 if lod:return
 for j in range(9):
  a=R(0,tau)
  start=o+vec(a)*r*R(1.9,3.38)
  stem=start+Z*R(.132,.246)+vec(a)*.069
  rod('Grass',[mix(start,stem,t)+vec(a)*.023*sin(t*pi) for t in np.linspace(0,1,6)],np.linspace(.006,.0027,6),rgb(0x667533),4)
  for k in range(3):
   d=vec(a+k*2.09);u=vec(a+k*2.09+pi/2)
   length=R(.065,.137)
   V=[];C=[]
   for t,w in [(0,.008),(.22,.143),(.46,.261),(.71,.235),(.88,.147),(1,.008)]:
    for i in [-1,0,1]:
     V.append(stem+length*(d*t+u*w*i+Z*((.41+.18*sin(j+k))*t-.355*t*t+.29*abs(i)*w)))
     C.append(rgb(0x799933)*(.58+.48*t+.07*i))
   emit('Grass',V,quilt(6,3),C)
def tree(idx,x,y,H,tx,ty,r,L,fronds,age):
 seed(994+idx*53+var)
 young=age<.4;old=age>.85
 origin=pt(x,y,-.034)
 def path(t):
  if old:return origin+pt(tx*(t*t*(2.83-1.83*t))-.078*sin(pi*t),ty*t,H*t)
  ramp=t+.648*t**3*(1-t)
  return origin+pt(tx*ramp,ty*ramp,H*t)+pt(.037,.047,0)*sin(pi*t)**2+X*.014*sin(t*6.28)**2
 joint=stem_body(path,H,r,float(young),float(old),idx*.42)
 p=path(1)
 size=L*(.466 if young else (.474 if old else .543))
 crown=shaft(path,H,r,size,float(old),joint,idx*.61+var*.804)
 if var==2:bunch(p,-1);bunch(p,1)
 for i in range(fronds):
  seed(224+idx*135+var*273+i)
  q=i/(fronds-1)
  a=i*2.399+idx*1.47+[.53,1.81,-.47,.18,.88][var]+R(-.24,.24)+.52
  t0=.772+.324*q
  l=L*(1.045-.293*q**3)*R(.91,1.122)
  e=.461+1.076*q+R(-.135,.135)
  bend=1.63-.59*q+R(-.19,.2)
  if var==2 and sin(a)<-.49 and q<.42:e+=.225
  if young:e+=.16-.14*q;bend-=.032
  if var==4:
   # Younger palms fan out from the shaded centre, tangling only at the edges.
   inner=(cos(a)*(1 if idx==1 else -1)+.32*sin(a))
   if idx>0:l*=1-.31*max(inner,0);e+=.148*inner
   else:e+=.076*cos(a+.34)
  if old:e-=.08;bend+=.111
  tone=mix(rgb(0x245630 if not old else 0x405728),rgb(0x7da442 if not old else 0x8e963f),q**1.4)
  if young:tone=mix(tone,rgb(0x5b9a30),.27)
  frond(crown,t0,r,a,l,e,bend,tone,5000+var*234+idx*51+i,young)
 # Folded new central leaves emerge from a common petiole
 for k in range(4):
  seed(805+k+idx)
  a=2.4*k+idx+.48
  d=vec(a);v=vec(a+pi/2)
  V=[];C=[]
  for t,w in [(0,.1),(.3,.78),(.55,1),(.81,.65),(1,.015)]:
   o=crown[0](.89)+Z*(L*t*(.76-.073*k))+d*L*(.013+t*t*(.11+.037*k))
   for j in [-1,0,1]:
    V.append(o+v*j*L*.029*w+d*(.016*L*w*(1-abs(j))))
    C.append(mix(rgb(0x4a700e),rgb(0xa0b838),t)*(1-.11*j))
  uv=[leafuv(j,t,(k+idx)%4) for t in (0,.3,.55,.81,1) for j in (-1,0,1)]
  emit('Leaves',V,quilt(5,3),C,UV=uv)
 if old:
  for j,a in enumerate([3.8,1.16]):
   frond(crown,.642+.064*j,r,a,L*(.92-.32*j),-.025,2.12,rgb(0x935532),7986+j,dead=True)
 root_system(path,origin,H,r,idx,age)
 groundcover(origin,r)
 seed(274+idx*884+91*var)
 clusters=[(vec(R(0,tau))*r*R(1.94,4.32),R(.38,1.05)) for _ in range(8)]
 if var==4:clusters[:2]=[(-origin*.42,.92),(-origin*.75,.65)]
 for j in range([48,25,12][lod]):
  seed(344+idx*240+j)
  point,height=pick(clusters)
  b=origin+point+vec(R(0,tau))*R(.028,.15)+Z*.022
  b[2]=-.012
  for k in range([5,4,3][lod]):
   a=R(0,tau)
   u=vec(a);v=vec(a+pi/2)
   length=R(.12,.325)*height;w=length*R(.043,.091)*[1,1.2,1.58][lod]
   tip=b+u*length*R(.48,1.21)+Z*length*R(.28,1.14)
   center=(b+tip)*.5+Z*length*.207
   col=rgb(pick([0x65842d,0x55722a,0x819133,0x9a7637]))
   emit('Grass',[b,center-w*v,center+v*w,tip],[(0,1,2),(2,1,3)],np.vstack([col*.5,col,col,col*1.19]))
 if not lod:
  for j in range(25):
   a=R(0,tau);p=origin+vec(a)*r*R(1.68,4.4)+Z*.03
   t=a+R(-1.54,1.54)
   u=vec(t)*R(.116,.299);v=vec(t+pi/2)*R(.009,.021)
   c=rgb(pick([0x95662f,0x885323,0x916e36,0x6a4828]))
   V=[]
   for q in np.linspace(0,1,5):
    pos=p+u*q+Z*.013*sin(q*pi)
    V.extend([pos+v*(.014+.986*sin(pi*q)),pos+Z*.004,pos-v*(.014+.986*sin(pi*q))])
   emit('Grass',V,quilt(5,3),c)
designs=[
 [(0,0,1.18,-.028,.01,.129,1.97,14,.22)],
 [(0,0,6.61,.082,.094,.145,3.08,16,.55)],
 [(0,0,6.21,.116,.05,.157,3.14,15,.68)],
 [(0,0,7.03,1.17,.16,.169,2.94,12,.94)],
 [(.044,.425,6.42,.327,.59,.149,2.72,14,.72),(-.413,-.22,4.54,-.73,.133,.128,2.47,13,.53),(.365,-.345,2.54,.919,-.67,.12,2.07,11,.32)]]
for i,row in enumerate(designs[var]):tree(i,*row)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Cau Viet V5'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
if lod<2:
 # Tileable luminance texture. Fine lengthwise fibres, mottled bloom, flecks and weather checks.
 import io
 from PIL import Image
 Rand=np.random.default_rng(473 if dry else 552)
 def field(y,x):
  f=gaussian_filter(Rand.standard_normal((512,512)),(y,x),mode='wrap')
  return f/f.std()
 def ramp(a):return np.clip(a,0,1)
 patch=field(17,10)*.63+field(7,5)*.45+field(2,2)*.32+field(.3,.3)*.23
 band=field(23,1)*.63+field(7,.45)*.32+field(41,3)*.64
 crack=ramp((field(24,.42)-2.03)*2.84)*ramp(field(25,10)+.44)
 stain=ramp((patch-1.05)*1.97)
 speckle=ramp((field(.78,.75)+patch*.52-1.54)*1.84)
 luminance=229+band*8+field(.4,.4)*4+patch*7-stain*26-speckle*46-crack*(67 if dry else 33)
 if dry:luminance+=band*6-stain*13
 buf=io.BytesIO()
 Image.fromarray(np.clip(luminance,60,255).astype('uint8')).save(buf,'PNG')
 packed=buf.getvalue()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Van cau')]
 g['textures']=[dict(source=0)]
 g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
 data.extend(packed)

# Grayscale blade detail, with forked fans and alpha gaps for the far mesh.
# Neutral grayscale veining multiplies the original living/dry leaf colour.
import io
from PIL import Image
atlas=np.empty((512,512,2),dtype=np.uint8)
yy,xx=np.mgrid[0:256,0:128]
u=np.clip((xx-4)/119,0,1)*2-1
v=np.clip((yy-4)/247,0,1)
for tile in range(8):
 rng_leaf=np.random.default_rng(8191+tile*31)
 dry_leaf=tile>=4
 x=u+.014*np.sin(v*9+tile)
 f=v-.13*abs(x)**1.2+.018*np.sin(6*v+tile)
 phase=(x*(7+tile%4)+.38*v+.047*np.sin(v*13+tile))
 vein=np.exp(-(np.sin(np.pi*phase)/.23)**2)
 vein_offset=np.exp(-(np.sin(np.pi*(phase-.084))/.18)**2)
 rib=np.exp(-(x/.030)**2)
 rib_shadow=np.exp(-((abs(x)-.089)/.050)**2)
 fibres=.5+.5*np.sin(x*(65+tile%4*4)+np.sin(v*12+tile)*.52)
 mottling=gaussian_filter(rng_leaf.normal(size=(256,128)),(7,4))
 mottling/=max(mottling.std(),.01)
 fine=gaussian_filter(rng_leaf.normal(size=(256,128)),.55)
 shade=245 + rib*16 - rib_shadow*34 - vein_offset*(24 if dry_leaf else 20) + vein*9 - fibres*7 + mottling*(3.7 if dry_leaf else 2.6) + fine*1.3
 specks=gaussian_filter(rng_leaf.random((256,128)),.75)
 shade-=np.maximum(specks-.64,0)*(115 if dry_leaf else 54)
 shade-=np.clip((abs(x)-.87)*14,0,2)
 # Tapered tips, narrow edge cuts and twin blades on the curved far strip.
 margin=1.07-.018*np.sin(v*38+tile)-.042*v
 for j in range(6 if dry_leaf else 2):
  h=rng_leaf.uniform(.38,.92)
  side=1 if j%2 else -1
  margin-=np.where(x*side>0, (.54 if dry_leaf else .19)*np.exp(-((v-h+.054*(1-abs(x)))/.009)**2),0)
 if lod==2:
  separation=.105+.142*v+.135*v**4
  xt=x+.08*np.sin(4*v+tile)*v
  gap=np.maximum(0,(v-.136)*separation)
  end=1.0-np.where(xt>0,.056+.026*np.cos(tile),.003)
  outer=(1.02-.07*v-.62*np.maximum(0,(v-.85)/.15)**1.8)
  margin=np.minimum(margin,outer)
  margin=np.where(abs(xt)<gap,-1,margin)
  margin=np.where(v>end-.34*np.abs(abs(xt)-.48)**1.12,-1,margin)
  shade=shade*.983+np.where(xt>0,6,-3)+13*np.exp(-((abs(xt)-.46)/.047)**2)
 else:margin-=np.where(v>.98,(v-.98)*9,0)
 alpha=np.clip((margin-np.abs(x))*67+.5,0,1)
 sl=atlas[tile//4*256:(tile//4+1)*256,tile%4*128:(tile%4+1)*128]
 sl[:,:,0]=np.clip(shade,0,255)
 sl[:,:,1]=alpha*255
while len(data)%4:data.append(0)
leaf_bytes=io.BytesIO()
Image.fromarray(atlas).save(leaf_bytes,format='PNG',optimize=True)
leaf_bytes=leaf_bytes.getvalue()
leaf_tex=len(g.setdefault('textures',[]))
image_index=len(g.setdefault('images',[]))
g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Cau V5 · gân song song và nếp lá'))
g['textures'].append(dict(source=image_index))
g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(leaf_bytes)))
data.extend(leaf_bytes)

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
 if name=='Grass':col*=np.clip(.47+pos[:,1:2]*2.27,.37,1.03)
 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Leaves':g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.4)
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.29
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .51
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':leaf_tex if name=='Leaves' else 0}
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
