"""Cocos nucifera. Metres, z up. python3 coconut.py 0 0"""
from math import *
import numpy as np, random, json, struct, sys, pathlib
from collections import defaultdict
var,lod=map(int,sys.argv[1:3])
if var not in range(5) or lod not in range(3):raise SystemExit('python coconut.py [0..4] [0..2]')
pathlib.Path('patch/thu-vien-3d/tep').mkdir(parents=True,exist_ok=True)
ids=['dua-non','dua-truong-thanh','dua-sai-qua','dua-gia','dua-moc-cum']
stem=ids[var];dry=var==3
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
 if name in ('Trunk',) and lod==0:
  if UV is None:UV=V[:,[0,2]]*.68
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
 n=[20,10,6][lod]
 a=np.linspace(0,tau,n+1)
 axes=np.stack((np.cos(a),np.sin(a),0*a),axis=1)
 base=rgb([0xa27947,0x987456,0x916a44,0x926e51,0x997555][var])
 count=max(4,round(H/.188))
 w=np.array([(.72+.45*sin((i+.4)*pi/count))*R(.63,1.39) for i in range(count)])
 stops=np.r_[0,w.cumsum()/sum(w)]
 rows=[]
 for i,(x,y) in enumerate(zip(stops,stops[1:])):
  if lod==2 and i%5:continue
  shape=[[(0,1.082,.63),(.061,1.038,1.15),(.33,1,1),(.821,1,.99),(.922,1.01,.72),(.974,1.045,.46)],[(0,1.03,1.13),(.79,1,1),(.96,1.057,.49)],[(0,1,1)]][lod]
  for t,bulge,value in shape:rows.append((mix(x,y,t),bulge,value))
 rows.append((1,1,.68))
 V=[];N=[];C=[];uv=[]
 for t,b,v in rows:
  h=t*H
  radius=r*(1+.68*exp(-h*3.54)+.149*cos(t*4.8)-.067*t+.098*sin(5*t)+.22*t**8)
  radius*=1+age*.067*cos(t*10)+.018*sin(t*22+phase)
  shifts=(.036*np.sin(a+phase+t*23)+.008*np.cos(3*a+13*t)+.005*np.sin(5*a+t*29))*sin(t*pi)**.36
  rx=radius*b*(1+.021*np.sin(a*3+4*t+phase)+.037*np.cos(a*7)*exp(-h*5))
  P=path(t)+axes*rx[:,None]+shifts[:,None]*Z
  worn=.5+.25*np.cos(a*2+t*18)+.25*np.sin(a*5-t*29+phase)
  silver=.37+.28*np.sin(11*t+phase)+.21*np.cos(24*t+1)
  c=mix(base,rgb(0xb2a38b),silver*(.79 if age else .58))
  c=mix(c,rgb(0x735030),exp(-h*1.72)*.97)
  c=mix(c,rgb(0x756840),max(0,t-.81)*3.8)
  c=mix(c,rgb(0x637029),green*.28)
  mask=.51+.21*np.sin(5*a+18*t)+.27*np.sin(a*3-t*47+phase)+.14*np.sin(11*a+81*t)
  lichen=np.clip((mask-.48)*1.38,0,.89)*(.34+.39*age+.51*exp(-h*1.15))
  erosion=.32+.68*np.clip(.44+.32*np.sin(a*2.0+57*t)+.28*np.cos(t*31+phase),0,1)
  value=1-(1-v)*erosion
  color=c*(value*(.95+.14*worn))[:,None]
  color=mix(color,rgb(0x5c6536),lichen[:,None])
  if h<.48:
   color=mix(color,rgb(0x805836),.94*exp(-h*4.9))
  if H-h<.33:
   color=mix(color,rgb(0x877a45),.66*exp((h-H)*8))
  C.extend(color*1.092)
  slope=(path(t+.0003)-path(t-.0003))/(.0006*H)
  V.extend(P);N.extend(norm(axes+Z*(.54*exp(-h*3.54)+.03-(axes@slope)[:,None])))
  uv.extend(np.stack((a/tau+phase,a*0+h*.86),axis=1))
 emit('Trunk',V,quilt(len(rows),n+1),C,N,uv)
 # The first ring of the crown uses the exact last ring and normals of the trunk.
 return P[:-1].copy(),np.asarray(N[-n-1:-1]),np.asarray(C[-n-1:-1])
def shaft(path,H,r,joint,phase):
 # Cocos has no smooth crownshaft. Cut bases follow the spiral up the crown.
 p=path(1); dz=(path(1)-path(.999))/(.001*H)-Z
 def axis(t):return p+r*(3.06*t*Z+dz*(3*t-1.5*t*t))
 def skin(t,a,w=0):
  radius=r*np.interp(t,[0,.13,.36,.58,.89,1.08],[1.02,1.18,1.36,1.28,.72,.04])
  return axis(t)+vec(a)*(radius+w)
 def hue(t):return mix(rgb(0x624023),rgb(0x848033),min(1,max(0,t)))
 n=len(joint[0]);V=[joint[0]];C=[joint[2]*.92]
 for t in [.13,.36,.58,.89,1.08]:
  V.append([skin(t,j*tau/n) for j in range(n)])
  C.append([hue(t)]*n)
 V=np.asarray(V)
 N=norm(np.cross(np.roll(V,-1,1)-np.roll(V,1,1),np.gradient(V,axis=0)))
 N[0]=joint[1]
 emit('Crown',V,rings(len(V),n),np.array(C).reshape(-1,3),N)
 if lod!=2:
  for i in range(16):
   a=phase+i*2.4
   low=-.112+i*.034
   w=R(.78,1.18);reach=R(.29,.6)
   V=[];C=[]
   col=rgb(pick([0xa36b33,0x806037,0x875129,0x88602e,0xad8042]))
   n=11 if not lod else 6
   for f,h,b in [(0,-.24,.48),(.29,.089,.77),(.79,reach,.89),(.94,reach+.02,1.37),(1,reach-.19,.65)]:
    for u in np.linspace(-1,1,n):
     a0=a+w*u*(1-.44*f)+.19*f
     t=low+f*(.34-.168*abs(u)**1.4+.034*sin(a*4+u*7))
     V.append(skin(t,a0,r*(h-.34*u*u+.031*cos(21*u))))
     C.append(col*b*(.91+.096*sin(24*u+f)))
   emit('Crown',V,quilt(5,n),C)
 return axis,skin,hue
def petiole(mid,L,a,tone,dead,crown,t,r):
 axis,skin,hue=crown
 col=rgb(0xb38643 if dead else 0xb8ac46)
 n=[10,6,3][lod]
 v=vec(a+pi/2)
 V=[];C=[]
 steps=np.r_[[-.15,-.08,-.03],np.linspace(0,1,[21,12,8][lod])]
 for f in steps:
  tangent=unit(mid(min(1,max(f,0)+.001))-mid(max(0,f-.001)))
  normal=unit(np.cross(tangent,v));lat=unit(np.cross(normal,tangent))
  spread=1+4*max(0,1-f*7)**2 if f>=0 else 5
  W=(.014*L+.047*r)*(1-max(0,f)*.97)
  for j in range(n):
   b=j*tau/n;w=cos(b);deep=sin(b)
   if f<0:
    # Cradle each leaf in a broad, cupped sheath.
    k=(f+.15)/.15
    q=skin(t-.41*(1-k),a+w*(1.12-.63*k),r*(-.33+.38*sin(k*pi)-deep*.19))
   else:q=mid(f)+W*(lat*w*spread**.72+normal*(deep+.23*w*w*spread))
   V.append(q)
   c=mix(rgb(0x825028),col,min(1,.71+f*3.96))
   C.append(mix(c,tone,min(.88,max(0,2*f)))*(.94+.23*deep))
 emit('Rachis',V,rings(len(steps),n),C)
def frond(crown,t0,r,a,L,elev,bow,tone,flavor,young=False,dead=False):
 # The rachis bends most at its outer third. Leaflets are staggered in groups.
 seed(flavor)
 u=vec(a);v=vec(a+pi/2)
 axis,skin,hue=crown
 p=skin(t0,a,-r*.35)
 sway=R(-.124,.124);wave=R(-.043,.043)
 theta=np.linspace(0,1,101)
 phi=elev-bow*(theta-.095*np.sin(theta*pi))+wave*np.sin(theta*6)
 if dead:phi=elev-1.88*np.sin(np.minimum(1,theta*1.84)*pi*.5)+theta*.38+.124*np.sin(8*theta)
 rr=np.r_[0,np.cumsum(np.cos(phi))[:-1]]*.01*L
 zz=np.r_[0,np.cumsum(np.sin(phi))[:-1]]*.01*L
 def mid(t):
  offset=sway*t*t+wave*sin(pi*t)
  if dead:offset+=.043*sin(8*t)*t
  return p+u*np.interp(t,theta,rr)+Z*np.interp(t,theta,zz)+v*L*offset
 petiole(mid,L,a,tone,dead,crown,t0,r)
 num=19 if young else (24 if var==4 else 32)
 for side in [-1,1]:
  seed(flavor*991+side)
  gaps=np.array([R(.71,1.27)*(.86+.31*cos(i*1.83+side*.73)) for i in range(num)])
  frac=(gaps.cumsum()-gaps*(.54-.17*side))/gaps.sum()
  for i in range(num):
   seed(flavor*3763+side*37+i*11)
   if (lod==1 and (i+side)%2==0) or (lod==2 and i%4) or (dead and R(0,1)<.19):continue
   t=.161+.831*frac[i]
   q=mid(t);angle=np.interp(t,theta,phi)
   fwd=u*cos(angle)+Z*sin(angle);up=Z*cos(angle)-u*sin(angle)
   arch=sin(pi*(t-.074)*1.071)**.72
   group=sin(i*1.88+side+flavor)
   length=L*(.106+.213*arch)*R(.87,1.125)*(1+.09*group)
   width=L*(.0059+.009*arch)*R(.76,1.245)*(1.82 if young else 1)*[1,1.87,3.61][lod]
   if i>num-3:width*=1.35
   s=(.32+.49*(1-t)**.45)*R(.83,1.16)+.061*group
   lift=R(.12,.30)+.12*group
   drop=R(.46,.82)+.055*group
   if young:drop*=.78;lift+=.07
   if dead:
    length*=R(.58,1.14);width*=R(.77,1.31);s*=.74;drop*=1.26
   d=unit(fwd*(1.074-s)+side*v*s+up*lift)
   twist=side*R(-.24,.61)
   curl=R(-.11,.11)
   phase=R(0,tau)
   if dead:twist*=2.88;curl*=1.44
   c=tone*R(.861,1.102)
   if dead:c=mix(c,rgb(0xcca362),R(.04,.44))
   elif R(0,1)<.06:c=mix(c,rgb(0xc5aa4a),.25)
   V=[];C=[];Normals=[]
   profile=[[(0,.082),(.21,.88),(.49,1),(.74,.76),(.91,.44),(1,.01)],[(0,.08),(.43,1),(.82,.66),(1,.01)],[(0,.19),(.55,1),(1,.028)]][lod]
   lanes=[-1,0,1] if not lod else [-1,1]
   def curve(b):
    offset=side*curl*sin(b*pi)*b
    sag=drop*b**2.29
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
     if dead and b>.37 and lane:breadth*=R(.29,1.08)
     V.append(point+breadth*(lane*lateral+normal*(.265 if not lane else 0)))
     Normals.append(unit(normal*.78+Z*.25+lateral*lane*.26+v*side*.093))
     base=c*(.62+.36*b+.176*sin(pi*b)+(.11 if lane==0 else .052*lane))
     if b>.94:base=mix(base,rgb(0xbc9044),.52 if dead else (.31 if dry else .105))
     C.append(base)
   faces=quilt(len(profile),len(lanes))
   if dead and lod==0 and i%3!=0:
    # Short tears open along one side of the central vein.
    cut=4*(2+i%2)+(2 if i%4 else 0)
    faces=np.delete(faces,[cut,cut+1],axis=0)
   emit('Leaves',V,faces,C,Normals)
def coconut(o,d,r,col,ripe,name='Fruit'):
 # Rounded triangular husk, three ribs, tapered blossom end and bracts.
 n=[15,8,5][lod];d=unit(d)
 A=unit(np.cross(d,Y));B=np.cross(d,A)
 a=np.arange(n)*tau/n;D=np.cos(a)[:,None]*A+np.sin(a)[:,None]*B
 rows=[[(0,.022,.31),(.074,.52,.51),(.17,.8,.79),(.36,.98,1.02),(.53,1,1.08),(.695,.927,1.02),(.847,.684,.94),(.943,.361,.85),(.995,.107,.53),(1,.001,.29)],[(0,.026,.45),(.16,.82,.81),(.44,1,1),(.72,.92,1),(.92,.48,.89),(1,.01,.41)],[(0,.03,.6),(.34,1,1),(.72,.9,1),(1,.02,.6)]][lod]
 V=[];C=[];N=[]
 for t,w,k in rows:
  P=o+d*t*r*2.56+A*(r*.113*sin(pi*t))
  rib=np.cos(a*3+t*.6)
  V.extend(P+D*(w*r*(1+rib*(.048+.133*t**2)))[:,None])
  N.extend(norm((D+.11*np.sin(3*a+.6*t)[:,None]*(np.sin(a)[:,None]*A-np.cos(a)[:,None]*B))*w+d*(2*t-.926)**3*2))
  shade=mix(col,rgb(0xc58533 if ripe else 0xb7bf41),t**2*.52)
  C.extend(shade*k*(.974+.047*rib+.039*np.cos(7*a+.11*t))[:,None])
 emit(name,V,rings(len(rows),n),C,N)
 if lod<2 and name=='Fruit':
  V=[];C=[]
  for t,w,k in [(-.06,.061,.46),(.044,.55,1),(.122,.791,.79)]:
   z=t+(.056*np.cos(a*3) if t>.1 else a*0)
   V.extend(o+d*r*2.56*z[:,None]+D*r*(w+1.47*(z-t))[:,None])
   C.extend([rgb(0x835021 if ripe else 0x81732a)*k]*n)
  emit('Bunch',V,rings(3,n),C)
def bunch(p,a,stage,scale,key):
 seed(key)
 u=vec(a);v=vec(a+pi/2)
 ripe=stage==2
 def center(t):return p+scale*(u*(.116+1.194*t-.255*t*t)+Z*(.25+.085*t-.98*t*t)+v*.087*sin(4*t))
 def attach(t):
  # Sample the actual faceted stalk so every smaller branch meets it.
  keys=[0,.18,.36,.55,.74,1]
  i=next(i for i in range(5) if t<=keys[i+1])
  return mix(center(keys[i]),center(keys[i+1]),(t-keys[i])/(keys[i+1]-keys[i]))
 rod('Bunch',[center(t) for t in [0,.18,.36,.55,.74,1]],[scale*x for x in [.084,.088,.077,.056,.037,.014]],rgb(0xb39036),[8,5,3][lod])
 # Each nut hangs by its own fork of the inflorescence.
 sites=[(.35,-1,.32),(.41,1,.37),(.48,0,.44),(.7,-1,.37),(.72,1,.36),(.87,0,.43)]
 if stage==0 and var!=2:sites=sites[:5]
 for j,(t,side,dist) in enumerate(sites):
  off=u*(.11 if side else .48)+v*side*dist
  d=unit(off*1.41-Z*.63)
  joint=center(t)+off*scale*.68+Z*scale*(.09 if side else -.013)
  stop=joint+d*scale*.086
  rod('Bunch',[attach(t-.057),joint,stop+d*.03],np.array([.031,.025,.019])*scale,rgb(0x907732 if ripe else 0xb8a134),[6,4,3][lod])
  shade=pick([[0x8cb132,0x88a929,0x56942d],[0xc5ba35,0xa2b129,0xbdb734],[0xa77635,0xb9913f,0x987139]][stage])
  coconut(stop,d,scale*R(.151,.178)*(1 if stage else .938),rgb(shade),ripe)
 if not lod:
  for j in range(11):
   t=R(.28,.83);s=pick([-1,1]);o=attach(t);d=vec(a+s*R(.52,1.57))
   points=[o+scale*(d*x*.36+Z*(.49*x-.51*x*x)+u*x*.12) for x in [0,.33,.55,.86,1]]
   rod('Bunch',points,[.012,.009,.007,.004,.001],rgb(0xb28e42),4)
def root_system(path,origin,H,r,idx,age):
 # Short adventitious roots emerge in staggered bunches. All tips enter the soil.
 seed(83299+var*7301+idx*8753)
 collar=r*(.61+.32*age)
 whorls=[12,16,17,18,14][var]+idx
 clusters=[]
 for i in range(whorls):
  a=tau*(i+R(-.29,.29))/whorls
  clusters.append((a,R(.65,1.08)*collar,R(1.945,2.48),R(-.195,.195),R(.81,1.12)))
 # Fine stubs and compact knotted tissue at the bottom of the leaf scars.
 n=[64,20][lod]
 zsteps=[(-.18,1.92,.59),(.18,1.719,.76),(.29,1.627,.81),(.43,1.58,.83),(.61,1.471,.88),(.79,1.38,.9),(.96,1.265,.94),(1.16,1.067,.94)]
 V=[];C=[]
 for z,rad,bright in zsteps:
  for j in range(n):
   a=tau*j/n
   wave=.095*sin(5*a+idx)+.073*cos(a*3+var)+.066*sin(a*9+z)
   h=collar*z*(1+wave)-.012
   q=path((h-origin[2])/H)
   V.append(q+vec(a)*r*(rad*1.09+wave*.64+.058*sin(a*21+z*1.8)+.037*cos(a*13-z*4)))
   C.append(mix(rgb(0x60472f),rgb(0x785a39),max(0.,z*.75))*bright*(1+.138*sin(7*a+z)+.119*cos(a*12+z)))
 emit('Roots',V,rings(len(zsteps),n),C)
 for k,(a,base,extent,bend,scale) in enumerate(clusters):
  for i in range((5 if age>.47 else 4) if not lod else 2):
   angle=a+R(-.205,.205)
   z0=base*R(.74,1.24)
   dz=z0+.044
   d=vec(angle);side=vec(angle+pi*.5)
   w=r*R(.046,.079)*scale*(1.54 if lod else 1)
   stop=r*(extent+R(-.066,.24)+(.23 if i==1 and k%4==0 else 0))
   curl=bend+R(-.14,.14)
   rise=R(.615,.86)*dz
   o=path((z0-origin[2])/H)
   A=o+d*r*.99
   B=o+r*(d*1.85+side*.076)-Z*dz*.113
   C=o+d*(stop*.98)+side*r*curl-Z*rise
   D=o+d*stop+side*r*curl-Z*dz
   assert D[2]<-.04 and A[2]>0
   t=np.linspace(0,1,8 if not lod else 5)[:,None]
   centers=A*(1-t)**3+3*B*t*(1-t)**2+3*C*t*t*(1-t)+D*t**3
   centers+=side*w*.49*np.sin(t*6.28)*np.sin(pi*t)
   shade=rgb(pick([0x765131,0x916336,0x603e25,0x876042,0x644124,0x97724b]))
   sides=4 if not lod else 3
   widths=w*(1.21-.78*t[:,0]+.115*np.sin(11*t[:,0]))
   clrs=shade[None,:]*(.58+.53*np.sin(t*pi)-t*.29)
   assert np.all(centers[1:,2]<centers[:-1,2])
   assert centers[-1,2]+widths[-1]<-.018
   rod('Roots',centers,widths,np.repeat(clrs,sides,axis=0),sides)
def groundcover(o,r):
 if lod:return
 for j in range(7):
  a=R(0,tau)
  start=o+vec(a)*r*R(2.27,4.28)
  stem=start+Z*R(.115,.314)+vec(a)*.103
  rod('Grass',[start,mix(start,stem,.54)+vec(a)*.044,stem],[.008,.006,.004],rgb(0x667533),4)
  for k in range(3):
   d=vec(a+k*2.09);u=vec(a+k*2.09+pi/2)
   length=R(.081,.163)
   V=[];C=[]
   for t,w in [(0,.05),(.38,.28),(.75,.34),(1,.019)]:
    for i in [-1,0,1]:
     V.append(stem+length*(d*t+u*w*i+Z*(.54*t-.32*t*t+.089*abs(i))))
     C.append(rgb(0x799933)*(.58+.48*t+.07*i))
   emit('Grass',V,quilt(4,3),C)
def tree(idx,x,y,H,tx,ty,r,L,count,age):
 key=71209+var*1477+idx*197
 seed(key);o=pt(x,y,0);young=age<.2;old=age>.88
 phase=R(0,tau)
 def path(t):
  warp=t+.158*sin(pi*t)-.046*sin(2*pi*t) if not old else t+.183*sin(pi*t)-.018*sin(t*2*pi)-.112*(1-exp(-12*t))*(1-t)**2
  return o+pt(tx,ty,0)*warp+Z*t*H+vec(phase)*sin(t*pi)**2*min(.23,.06*H)+X*sin(2*pi*t)**2*.019
 seam=stem_body(path,H,r,float(young),age,phase)
 crown=shaft(path,H,r,seam,phase)
 # Young centre leaves point up. Oldest leaves bend and fold around the perimeter.
 for i in range(count):
  seed(key+51*i)
  q=i/(count-1)
  a=phase+2.39996*i+R(-.15,.15)
  t=.37+.61*q
  elev=.16+1.33*q+R(-.12,.13)
  bow=1.82-.71*q+R(-.26,.28)
  if var in (1,2) and q<.58 and sin(a)<-.36:elev+=.36*(1-q);bow-=.08
  if young:elev+=.24*(1-q);bow*=.72
  length=L*R(.921,1.085)*(.78+.21*sin(q*pi)-.15*q**8)
  color=mix(rgb(0x396424 if not old else 0x616e29),rgb(0x78a832),q**1.74)
  if young:color=mix(color,rgb(0x86b932),.38)
  if var==2:color*=np.array([.9,1.02,1.03])
  color=color*R(.87,1.14)
  frond(crown,t,r,a,length,elev,bow,color,key+i,young)
 for j in range(0 if young else (3 if old else (1 if var==1 or idx==0 and var==4 else 0))):
  a=phase+2.4*(-1-j)
  frond(crown,.278+j*.047,r,a,L*(.64-.083*j),.05,1.3,rgb(0x986736),key+400+j,False,True)
 # Unopened spear leaves
 for i in range(2):
  a=phase+i*2.4
  P=[];C=[]
  for t in np.linspace(0,1,[11,6,4][lod]):
   for w in [-1,0,1]:
    P.append(crown[0](.88)+L*(Z*t*(.52-.13*i)+vec(a)*(.083*t+.264*t*t)+vec(a+pi/2)*(.015*w*sin(pi*t)**.55)+vec(a)*(.008*abs(w))))
    C.append(mix(rgb(0x747c21),rgb(0xb1cf4b),t)*(.84+.138*w))
  emit('Leaves',P,quilt(len(P)//3,3),C)
 if var==2:
  for j,(a,stage) in enumerate([(-2.38,0),(-.85,1),(.77,0),(2.44,2)]):bunch(path(1),a,stage,1.09,key+j)
 if var==1 or (var==4 and idx==0):
  for j,a in enumerate([-1.93,1.22]):bunch(path(1),a,0,.924,key+j)
 if lod<2:
  root_system(path,o,H,r,idx,age)
  seed(key+631)
  groundcover(o,r)
  for j in range(15 if var!=4 else 9):
   a=phase+j*2.4
   start=o+vec(a)*r*R(1.87,3.94)-Z*.016
   for i in range(7 if lod==0 else 3):
    h=R(.075,.292);angle=R(0,tau)
    V=[];C=[]
    for t,w in [(0,.06),(.51,.089),(1,.005)]:
     for sign in [-1,1]:
      V.append(start+h*(Z*(1.37*t-.63*t*t)+vec(angle)*t**1.5+vec(angle+pi/2)*w*sign))
      C.append(mix(rgb(0x536121),rgb(0xa9b33d),t)*R(.81,1.13))
    emit('Grass',V,quilt(3,2),C)
  if not young and var!=4:
   for j in range(3 if old else 1):
    d=vec(phase+j*.847)
    coconut(o+d*r*(2.89+.36*j)+Z*.145,vec(phase+1.37+j*.65)+Z*.055,.158,rgb(0x886033),True,'Grass')
  if not lod:
   # Short carpet of fine side roots, dipping below the soil.
   for i in range(38 if var!=4 else 23):
    a=R(0,tau)
    u=vec(a);v=vec(a+pi/2)
    height=r*R(.19,.56)
    q=path(height/H)+r*1.38*u
    width=r*R(.021,.045)
    size=R(.85,1.46);bend=R(-.35,.35)
    rod('Roots',[q+r*(u*size*t+v*(bend*t+.07*sin(pi*t)))-Z*(height+.038)*(t**1.48) for t in (0,.22,.43,.67,.81,1)],np.array([1.3,1,.92,.87,.72,.4])*width,rgb(pick([0x765234,0x815d36,0x9c7648,0x5d402a])),4)
   for j in range(24):
    a=R(0,tau);d=vec(a)
    start=o+d*r*R(2.1,4.53)+Z*.013
    length=R(.16,.52);d=vec(a+R(-2.8,2.8));v=np.cross(Z,d)
    V=[];C=[]
    for t,w in [(0,.014),(.29,.035),(.72,.021),(1,.001)]:
     for sign in [-1,1]:
      V.append(start+d*t*length+v*(w*sign+.02*sin(6*t))+Z*(.024*sin(pi*t)**2+.006*sign))
      C.append(rgb(0xaf7736)*R(.68,1.18))
    emit('Grass',V,quilt(4,2),C)
# x,y, height to crown, displacement x/y, radius, frond length, count, maturity
designs=[
 [(0,0,.59,.06,0,.168,2.84,10,.05)],
 [(0,0,7.44,1.22,.32,.232,5.65,19,.68)],
 [(0,0,5.54,-.41,.07,.247,5.35,21,.57)],
 [(0,0,6.7,-5.74,.29,.289,5.36,16,1)],
 [(-.74,.18,6.87,-2.47,.52,.207,4.47,16,.75),(.54,.73,4.54,2.34,.29,.198,4.23,14,.44),(.38,-.89,1.52,.49,-.64,.158,2.65,10,.14)]]
for i,row in enumerate(designs[var]):tree(i,*row)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Dua Viet V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
if not lod:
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
 luminance=229+band*13+field(.4,.4)*5+patch*7-stain*38-speckle*46-crack*(67 if dry else 33)
 if dry:luminance+=band*6-stain*13
 buf=io.BytesIO()
 Image.fromarray(np.clip(luminance,60,255).astype('uint8')).save(buf,'PNG')
 packed=buf.getvalue()
 g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Van dua')]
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
 if name=='Grass':col*=np.clip(.47+pos[:,1:2]*2.27,.37,1.03)
 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.29
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .51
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
