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
 if name=='Trunk':
  if UV is None:UV=V[:,[0,2]]*.68
  uvs[name].append(np.asarray(UV).reshape(len(V),2))
 if name=='Leaves':
  if UV is None:UV=np.broadcast_to((.872,.5),(len(V),2))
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
 n=([16,12,9] if var==4 else [20,14,10])[lod]
 a=np.linspace(0,tau,n+1)
 axes=np.stack((np.cos(a),np.sin(a),0*a),axis=1)
 base=rgb([0xa27947,0x987456,0x916a44,0x926e51,0x997555][var])
 count=max(4,round(H/.207))
 w=np.array([(.72+.45*sin((i+.4)*pi/count))*R(.63,1.39) for i in range(count)])
 stops=np.r_[0,w.cumsum()/sum(w)]
 rows=[]
 for i,(x,y) in enumerate(zip(stops,stops[1:])):
  if lod==2 and i%2 and i>3:continue
  shape=[[(0,1.082,.63),(.061,1.038,1.15),(.55,1,1),(.887,1,.85),(.974,1.045,.46)],[(0,1.03,1.13),(.91,1,.55)],[(0,1.032,1.05),(.87,1,.67)]][lod]
  for t,bulge,value in shape:rows.append((mix(x,y,t),bulge,value))
 rows.append((1,1,.68))
 V=[];N=[];C=[];uv=[]
 for t,b,v in rows:
  h=t*H
  flare=exp(-h*(2.25 if age>.88 else 3.24))
  radius=r*(1+(.34 if green else .48)*flare+.083*cos(t*4.8)-.043*t+.079*sin(5*t)+.19*t**8)
  if green:radius*=1+.16*sin(pi*t)
  if age>.88:radius*=1+.071*sin(13*t+.9)+.029*sin(29*t)+.085*flare
  radius*=1+age*.067*cos(t*10)+.023*sin(t*22+phase)
  shifts=(.036*np.sin(a+phase+t*23)+.008*np.cos(3*a+13*t)+.005*np.sin(5*a+t*29))*sin(t*pi)**.36
  # Break old leaf scars along the weathered side. Windward roots flare out.
  fade=np.clip(.59+.38*np.sin(a*2+t*55+phase)+.24*np.sin(5*a-t*33)+.16*cos(48*t),.03,1)
  skirt=.086*np.sin(3*a+phase)+.053*np.cos(7*a+2*t)+.064*np.sin(5*a-.4)
  if age>.88:skirt+=.21*np.cos(a-.17)+.137*np.sin(2*a+.5)
  rx=radius*(1+(b-1)*fade)*(1+.027*np.sin(a*3+4*t+phase)+skirt*flare)
  P=path(t)+axes*rx[:,None]+shifts[:,None]*Z
  if t==0:
   P[:,2]=-.042+.011*np.sin(5*a+phase)
   P+=axes*(.036*r*np.cos(6*a))[:,None]
  worn=.5+.25*np.cos(a*2+t*18)+.25*np.sin(a*5-t*29+phase)
  silver=.37+.28*np.sin(11*t+phase)+.21*np.cos(24*t+1)
  c=mix(base,rgb(0xb2a38b),silver*(.79 if age else .58))
  c=mix(c,rgb(0x735030),exp(-h*1.72)*.97)
  c=mix(c,rgb(0x756840),max(0,t-.81)*3.8)
  c=mix(c,rgb(0x637029),green*.28)
  mask=.51+.21*np.sin(5*a+18*t)+.27*np.sin(a*3-t*47+phase)+.14*np.sin(11*a+81*t)
  lichen=np.clip((mask-.48)*1.38,0,.89)*(.34+.39*age+.51*exp(-h*1.15))
  erosion=.32+.68*np.clip(.44+.32*np.sin(a*2.0+57*t)+.28*np.cos(t*31+phase),0,1)
  sun=np.clip(.16+.17*np.cos(a-1.2)+.125*np.sin(a*2-t*27)+.093*np.cos(8*a+43*t),0,.48)
  c=mix(c[None,:],rgb(0xc8bda7),sun[:,None]*(.36+age*.71))
  value=1-(1-v)*erosion*fade
  color=c*(value*(.95+.14*worn))[:,None]
  color=mix(color,rgb(0x5c6536),lichen[:,None])
  if h<.48:
   color=mix(color,rgb(0x755237),.93*exp(-h*4.7))
  if H-h<.33:
   color=mix(color,rgb(0x877a45),.66*exp((h-H)*8))
  C.extend(color*1.092*(.64+.36*min(1,h/.16)))
  slope=(path(t+.0003)-path(t-.0003))/(.0006*H)
  V.extend(P);N.extend(norm(axes+Z*(.42*flare+.03-(axes@slope)[:,None])))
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
 # Layered, cupped remnants with broken lips, rolled edges and exposed fibres.
 for i in range(11 if var!=4 else 9):
  a=phase+i*2.4+R(-.15,.15)
  low=R(-.174,-.095)+i*.052
  w=R(.83,1.19);reach=R(.19,.46);lean=R(-.25,.39)
  height=R(.31,.49)
  col=mix(rgb(pick([0x956135,0x764d30,0x6e4223,0x966533])),rgb(0x8d8c36),max(0,(i-5)*.142))
  n=[13,7,4][lod]
  V=[];C=[]
  def edge(u,f,offset=0):
   angle=a+w*u*(1-.26*f)+lean*f
   tilt=height*(1-.57*abs(u)**1.42+.155*sin(3*u+i)+.108*sin(7*u+2*a))
   tear=(.034*sin(25*u+4*a)+.031*sin(42*u+i))*(f**5)
   radius=np.interp(f,[0,.31,.74,.93,1],[-.32,.057,reach*.76,reach,reach-.12])
   return skin(low+f*tilt+tear,angle,r*(radius-.29*u*u+.047*cos(18*u+i)+offset))
  steps=[0,.31,.72,.91,1] if not lod else [0,.58,1]
  for f in steps:
   for u in np.linspace(-1,1,n):
    V.append(edge(u,f))
    C.append(col*(.58+.61*f+.144*cos(24*u+f+i)+.097*sin(11*u+2*f))*(.73 if f==1 else 1))
  emit('Crown',V,quilt(len(steps),n),C)
  for j in range(7 if var!=4 else 4):
   u=R(-.71,.74);slant=R(-.25,.25);hang=R(.12,.46)
   S=[];shade=[]
   for f,b in [(.49,.022),(.85,.026),(.949,.017),(1.19,.001)]:
    for sign in [-1,1]:
     point=edge(u+slant*f+b*sign,min(.93,f),.025)
     if f>1:point+=r*(vec(a)*.16-Z*hang)
     S.append(point);shade.append(mix(col,rgb(0xd39a51),.26+.41*f)*(.94+.14*sign))
   if lod==0 or (lod==1 and j%3==0):emit('Crown',S,quilt(4,2),shade)
 return axis,skin,hue
def petiole(mid,L,a,tone,dead,crown,t,r):
 axis,skin,hue=crown
 col=rgb(0xb38643 if dead else 0xb1a447)
 n=([7,5,4] if var==4 else [8,5,4])[lod]
 v=vec(a+pi/2)
 V=[];C=[]
 steps=np.r_[[-.17,-.107,-.055,-.019] if not lod else [-.157,-.085,-.029] if lod==1 else [-.144,-.03],np.linspace(0,1,([15,13,10] if var==4 else [18,15,11])[lod])]
 for f in steps:
  tangent=unit(mid(min(1,max(f,0)+.001))-mid(max(0,f-.001)))
  normal=unit(np.cross(tangent,v));lat=unit(np.cross(normal,tangent))
  spread=1+3.46*max(0,1-f*6.6)**2 if f>=0 else 4.46
  W=(.013*L+.046*r)*(1-max(0,f)*.97)
  for j in range(n):
   b=j*tau/n;w=cos(b);deep=sin(b)
   if f<0:
    # Cradle each leaf in a broad, cupped sheath.
    k=(f+.17)/.17
    attached=skin(t-.37+.35*k,a+w*(1.01-.43*k),r*(-.26+.44*sin(k*pi)-deep*.143))
    base=mid(0)+W*(lat*w*spread**.72+normal*(deep*.67+.218*w*w*spread))
    q=mix(attached,base,k**2.3)
   else:
    flat=.62+.38*min(1,f*5)
    q=mid(f)+W*(lat*w*spread**.72+normal*(flat*deep+.218*w*w*spread))
   V.append(q)
   c=mix(rgb(0x825028),col,min(1,.71+f*3.96))
   C.append(mix(c,tone,min(.88,max(0,2*f)))*(.91+.19*deep+.072*cos(b*3+2*f)))
 emit('Rachis',V,rings(len(steps),n),C)
 # Interpolate between actual section centres, including the cupped base.
 centers=np.array(V).reshape(len(steps),n,3).mean(1)
 def seat(t):
  j=np.clip(np.searchsorted(steps,t),1,len(steps)-1)
  return mix(centers[j-1],centers[j],(t-steps[j-1])/(steps[j]-steps[j-1]))
 return seat
def frond(crown,t0,r,a,L,elev,bow,tone,flavor,young=False,dead=False,joined=False):
 # The rachis bends most at its outer third. Leaflets are staggered in groups.
 seed(flavor)
 u=vec(a);v=vec(a+pi/2)
 axis,skin,hue=crown
 p=skin(t0,a,-r*.35)
 sway=R(-.124,.124);wave=R(-.043,.043)
 theta=np.linspace(0,1,101)
 phi=elev-bow*(theta-.095*np.sin(theta*pi))+wave*np.sin(theta*6)
 if dead:phi=elev-1.94*np.sin(np.minimum(1,theta*1.81)*pi*.5)+theta*.32+.162*np.sin(8*theta)+.061*np.sin(17*theta)
 rr=np.r_[0,np.cumsum(np.cos(phi))[:-1]]*.01*L
 zz=np.r_[0,np.cumsum(np.sin(phi))[:-1]]*.01*L
 def mid(t):
  offset=sway*t*t+wave*sin(pi*t)
  if dead:offset+=.043*sin(8*t)*t
  return p+u*np.interp(t,theta,rr)+Z*np.interp(t,theta,zz)+v*L*offset
 anchor=petiole(mid,L,a,tone,dead,crown,t0,r)
 if joined:
  # Transitional juvenile frond: split at the base, continuous pleated tip.
  P=[];C=[]
  rows=[13,9,6][lod]
  for t in np.linspace(.54,1,rows):
   f=(t-.54)/.46
   half=L*(.024+.052*sin(pi*f)**.79)*max(.015,1-f**3)
   for lane in [-1,-.5,0,.5,1]:
    P.append(anchor(t)+lane*v*half+Z*half*(-.26*abs(lane)+(.08 if abs(lane)==.5 else 0)))
    C.append(tone*(.92+.17*f+(.095 if lane==0 else .028*lane)))
  chart=[((5+(lane+1)*90.5)/768,(5+757*f)/768) for f in np.linspace(0,1,rows) for lane in [-1,-.5,0,.5,1]]
  emit('Leaves',P,quilt(rows,5),C,UV=chart)
 num=(17 if var==4 else 23) if young else (24 if var==4 else 36)
 for side in [-1,1]:
  seed(flavor*991+side)
  gaps=np.array([R(.61,1.31)*(.93+.26*cos(i*1.83+side*.73)+.19*sin(i*.81+flavor)) for i in range(num)])
  frac=(gaps.cumsum()-gaps*(.54-.17*side))/gaps.sum()
  for i in range(num):
   seed(flavor*3763+side*37+i*11)
   damage=R(0,1)
   if (dead and damage<.32) or (dry and damage<.082) or (not young and damage<.032):continue
   t=.161+.831*frac[i]
   if joined and t>.60:continue
   q=anchor(t);angle=np.interp(t,theta,phi)
   fwd=u*cos(angle)+Z*sin(angle);up=Z*cos(angle)-u*sin(angle)
   arch=sin(pi*(t-.074)*1.071)**.72
   group=sin(i*1.88+side+flavor)
   length=L*(.094+.21*arch)*R(.83,1.14)*(1+.097*group)
   width=L*(.0059+.009*arch)*R(.69,1.24)*(1.29 if young else (1.04 if var==4 else .94))*[1,1.023,1.055][lod]
   if i>num-3:width*=1.16
   s=(.32+.49*(1-t)**.45)*R(.83,1.16)+.061*group
   lift=R(.12,.30)+.12*group
   drop=R(.39,.86)+.105*group+.036*sin(t*21+flavor)
   if young:drop*=.69;lift+=.044
   if dead:
    length*=R(.58,1.14);width*=R(.77,1.31);s*=.74;drop*=1.26
   d=unit(fwd*(1.074-s)+side*v*s+up*lift)
   twist=side*R(-.37,.73)
   curl=R(-.14,.18)
   phase=R(0,tau)
   if dead:twist*=3.41;curl*=1.93
   c=tone*R(.861,1.102)
   if dead:c=mix(c,rgb(0xcca362),R(.04,.44))
   elif R(0,1)<.06:c=mix(c,rgb(0xc5aa4a),.25)
   V=[];C=[];Normals=[];chart=[]
   # Preserve blade positions, shapes and seasonal damage across levels.
   tile=2 if dead else (i+int(side>0)+flavor)%2
   profile=[(0,.054),(.224,.875),(.477,.967),(.74,.664),(1,.005)]
   if lod==0:
    profile=[(b,(sin(pi*b)**.76)*(1+.16*sin(2*pi*b))*(1-.10*b)+.005+.049*(1-b)**9) for b in (0,.032,.072,.128,.202,.284,.37,.457,.543,.625,.70,.77,.836,.90,.958,1)]
    if dead:profile=[(b,w*(.9+.10*sin(7*b+phase))) for b,w in profile]


   if lod==2:profile=[(0,.048),(.235,.86),(.505,.956),(.764,.613),(1,.01)]
   lanes=[-1,-.52,0,.52,1] if not lod else ([-1,0,1] if lod==1 else [-1,1])
   if (.32<damage<.43 and dead) or (.113<damage<.127 and not young):
    length*=.73
    profile=profile[:-1]+[(1,.39)]
   scald=dead or (damage<.31 if dry else damage<.111)
   tear=(not lod and not young and i%7==1)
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
     if dead and b>.37 and lane:breadth*=R(.32,1.04)
     if tear and j==len(profile)-2 and lane==side:breadth*=.058
     if lod<2:
      # A folded midrib, cupped wings and an almost flat lip; no thick rod.
      ridge=.315*(1-abs(lane))**2.15-.118*sin(pi*abs(lane))+.035*abs(lane)**5
      ridge+=.059*lane*sin(12*b+phase)*abs(lane)**3
      V.append(point+breadth*(lane*lateral+normal*ridge))
      Normals.append(unit(normal*.84+Z*.17+lateral*lane*(.27+.072*sin(11*b+phase))+v*side*.065))

     else:
      V.append(point+breadth*(lane*lateral+normal*(.265 if not lane else 0)))
      Normals.append(unit(normal*.78+Z*.25+lateral*lane*.26+v*side*.093))
     chart.append(((tile*192+5+(lane+1)*90.5)/768,(5+757*b)/768))
     base=c*(.62+.36*b+.176*sin(pi*b)+(.11 if lane==0 else .052*lane))
     if scald and b>.58:base=mix(base,rgb(0xb38b42),.74*((b-.58)/.42)**2)
     if b>.94:base=mix(base,rgb(0xbc9044),.52 if dead else (.34 if dry else .13))
     C.append(base)
   faces=quilt(len(profile),len(lanes))
   if lod==1:
    # Taper to one vertex at each end and retain the folded midrib.
    for attr in [V,C,Normals,chart]:
     attr[:]=[attr[1]]+attr[3:-3]+[attr[-2]]
    V[0]=q
    faces=[[0,2,1],[0,3,2],*(quilt(3,3)+1),[7,8,10],[8,9,10]]
   if lod==2:
    # Keep a curved taper, merge the tip into one vertex.
    for attr in [V,C,Normals,chart]:
     for k in (-2,0):
      attr[k]=(np.asarray(attr[k])+attr[k+1])*.5
      attr.pop(k+1)
    V[0]=q
    faces=[[0,2,1],*(quilt(3,2)+1),[5,6,7]]
   if dead and lod==0 and i%3!=0:
    # Short tears open along one side of the central vein.
    cut=8*(3+i%2)+(6 if side>0 else 0)
    faces=np.delete(faces,[cut,cut+1],axis=0)
   emit('Leaves',V,faces,C,Normals,UV=chart)
def coconut(o,d,r,col,ripe,name='Fruit'):
 # Rounded triangular husk, three ribs, tapered blossom end and bracts.
 n=[15,12,9][lod];d=unit(d)
 A=unit(np.cross(d,Y));B=np.cross(d,A)
 a=np.arange(n)*tau/n;D=np.cos(a)[:,None]*A+np.sin(a)[:,None]*B
 rows=[[(0,.022,.31),(.074,.52,.51),(.17,.8,.79),(.36,.98,1.02),(.53,1,1.08),(.695,.927,1.02),(.847,.684,.94),(.943,.361,.85),(.995,.107,.53),(1,.001,.29)],[(0,.026,.45),(.16,.82,.81),(.44,1,1),(.72,.92,1),(.92,.48,.89),(1,.01,.41)],[(0,.024,.44),(.16,.788,.82),(.42,.994,1.03),(.68,.923,1),(.89,.557,.87),(1,.012,.48)]][lod]
 V=[];C=[];N=[]
 for t,w,k in rows:
  P=o+d*t*r*2.56+A*(r*.113*sin(pi*t))
  rib=np.cos(a*3+t*.71+.26*o[0])
  V.extend(P+D*(w*r*(1+rib*(.076+.148*t**2)+.019*np.cos(6*a+t)))[:,None])
  N.extend(norm((D+.11*np.sin(3*a+.6*t)[:,None]*(np.sin(a)[:,None]*A-np.cos(a)[:,None]*B))*w+d*(2*t-.926)**3*2))
  shade=(mix(col,rgb(0xc58533 if ripe else 0xb7bf41),t**2*.52) if name=='Fruit' else mix(col,rgb(0xa8773e if ripe else 0x9bab48),t**2*.38))
  fiber=.971+.074*rib+.058*np.cos(7*a+.11*t)+.045*np.sin(5*a+o[1]*9)
  weather=np.clip(np.sin(11*a+o[0]*15+t*18)*np.cos(a*5+t*31)-.63,0,1)
  tint=mix(shade*fiber[:,None],rgb(0x854c26),weather[:,None]*(1.41 if ripe else .61))
  C.extend(tint*k)
 if name=='Grass':
  V=np.asarray(V)
  V[:,2]-=V[:,2].min()+.012
 emit(name,V,rings(len(rows),n),C,N)
 if name=='Fruit':
  if lod==2:
   n=5;a=np.arange(n)*tau/n;D=np.cos(a)[:,None]*A+np.sin(a)[:,None]*B
  V=[];C=[]
  for t,w,k in [(-.06,.061,.46),(.044,.55,1),(.122,.791,.79)]:
   z=t+(.056*np.cos(a*3) if t>.1 else a*0)
   V.extend(o+d*r*2.56*z[:,None]+D*r*(w+1.47*(z-t))[:,None])
   C.extend([rgb(0x835021 if ripe else 0x81732a)*k]*n)
  emit('Bunch',V,rings(3,n),C)
# Individual fruit lengths retained from the previous 36-fruit model.
PACK_RADII = [[0.15283900499343872, 0.15972599387168884, 0.16339699923992157, 0.13490000367164612, 0.13012799620628357, 0.1321689933538437, 0.16568000614643097, 0.16241000592708588, 0.15368999540805817], [0.1844779998064041, 0.16648000478744507, 0.1810690015554428, 0.16557100415229797, 0.16670900583267212, 0.168381005525589, 0.16568000614643097, 0.16241000592708588, 0.15368999540805817], [0.16669400036334991, 0.17200200259685516, 0.1477610021829605, 0.14490599930286407, 0.15620000660419464, 0.14282700419425964, 0.16568000614643097, 0.16241000592708588, 0.15368999540805817], [0.1617330014705658, 0.18184100091457367, 0.1604979932308197, 0.15284700691699982, 0.15534399449825287, 0.16386599838733673, 0.16568000614643097, 0.16241000592708588, 0.15368999540805817]]
def curved_stalk(points,radii,col,sides,first=None,last=None):
 # Arc-length-scaled cubic Hermite. Every shared fork remains on the stalk,
 # but adjacent pieces meet with one common tangent rather than an elbow.
 P=np.asarray(points,dtype=float); widths=np.asarray(radii,dtype=float)
 steps=np.linalg.norm(np.diff(P,axis=0),axis=1)
 U=norm(np.diff(P,axis=0))
 tangent=np.vstack([U[0] if first is None else unit(first),
                     norm(U[:-1]+U[1:]),U[-1] if last is None else unit(last)])
 V=[];W=[]
 for i,h in enumerate(steps):
  for t in np.linspace(0,1,[8,4,2][lod],endpoint=False):
   t2=t*t;t3=t2*t
   V.append((2*t3-3*t2+1)*P[i]+(t3-2*t2+t)*.86*h*tangent[i]+
            (-2*t3+3*t2)*P[i+1]+(t3-t2)*.86*h*tangent[i+1])
   W.append(widths[i]*(1-t)+widths[i+1]*t)
 V.append(P[-1]);W.append(widths[-1])
 rod('Bunch',V,W,col,sides)
def compact_bunch(p,a,stage,key,idx):
 u=vec(a);v=vec(a+pi/2)
 c=p+u*1.0-Z*.606
 junction=c+Z*.365
 # The stem leaves the crown nearly sideways and rolls downward gradually.
 # Two origins below are also exact spline knots for connected fruit stalks.
 bend=p+u*.47+Z*.080
 elbow_soft=p+u*.77-Z*.056
 lower=c-Z*.175
 curved_stalk([p+u*.07+Z*.147,bend,elbow_soft,junction,lower,c-Z*.26],
              [.065,.054,.045,.036,.026,.017],rgb(0x8d7d3b),[12,7,5][lod],
              first=u+Z*.08,last=-Z-u*.055)
 g=[[0x77a634,0x699337,0x7f9d39,0x8ba644,0x678a2c,0x7da13d,0x648a31,0x8ba644,0x6c8e32],
 [0xa8a638,0xb19a38,0xa6a934,0xc0a33f,0xb39d35,0xab9739,0x9b9d35,0xc1aa49,0xa7a236],
 [0xa97743,0x9e7440,0xae804a,0xa17643,0xbe8850,0x9d773b,0xab824c,0xb49050,0x94713c]]
 for k,r in enumerate(PACK_RADII[idx]):
  top=k<5;pos=k if top else k-5; count=5 if top else 4
  th=pos*tau/count+(.132 if top else .72)+.046*sin(idx*4+k*7)
  d=vec(a+th)
  center=c+d*((.328 if top else .269)+.018*sin(k*1.7+idx))-Z*((.405 if not top else 0)+.017*sin(idx+k*2.7))
  if idx==1 and k==6:center+=d*.012-Z*.043
  axis=unit(d*(.38 if top else .25)+u*.07-Z*.95)
  neck=center-axis*r*1.265
  origin=junction if top else lower
  tip=neck+axis*.033
  hub=.49*origin+.51*tip+Z*.046-d*.024
  curved_stalk([origin,hub,tip],[.022,.019,.016],rgb(0x978344),[8,4,3][lod],last=axis)
  coconut(neck,axis,r,rgb(g[stage][k]),stage==2)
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
 rod('Bunch',[center(t) for t in [0,.18,.36,.55,.74,1]],[scale*x for x in [.084,.088,.077,.056,.037,.014]],rgb(0xb39036),[8,5,4][lod])
 # Each nut hangs by its own fork of the inflorescence.
 sites=[(.325,-1,.34),(.421,1,.37),(.49,0,.44),(.716,-1,.39),(.77,1,.37),(.904,0,.43)]
 if stage==0 and var!=2:sites=sites[:5]
 for j,(t,side,dist) in enumerate(sites):
  off=u*(.12 if side else .465)+v*(side*dist+.039*sin(key+4*j))
  d=unit(off*1.41-Z*.63)
  joint=center(t)+off*scale*.68+Z*scale*(.09 if side else -.013)
  stop=joint+d*scale*.086
  rod('Bunch',[attach(t-.057),joint,stop+d*.03],np.array([.031,.025,.019])*scale,rgb(0x907732 if ripe else 0xb8a134),[6,4,3][lod])
  shade=pick([[0x78a838,0x849f28,0x498a33],[0xb69f31,0x94ac2d,0xd0ae3c],[0xa77635,0xb9913f,0x987139]][stage])
  coconut(stop,d,scale*R(.137,.171)*([.93,1.035,.988][stage])*(1.045 if j<3 else .936),rgb(shade),ripe)
 if var==2:
  # The six original fruits are retained. Add a short hanging fork
  # below each existing bunch, so crowding is visible without scaling the nuts.
  foot=center(.94)
  root=foot+scale*(u*.087-Z*.27)
  end=foot+scale*(u*.136-Z*.585)
  rod('Bunch',[attach(.91),foot,root,end],[.028,.028,.023,.016],[151,130,66],[8,5,4][lod])
  for j,(anchor,spread,reach,drop,width) in enumerate([
          (root,-.185,-.045,.064,.152),
          (root,.193,.014,.092,.149),
          (end,.018,.09,.12,.141),
      ]):
   neck=anchor+scale*(v*spread+u*reach-Z*drop)
   d=unit(v*spread*.65+u*(.16 if j==2 else .03)-Z*.91)
   rod('Bunch',[anchor,mix(anchor,neck,.57),neck+d*.032],scale*np.array([.025,.023,.020]),rgb(0x9c8840),[6,4,3][lod])
   palette=[[0x80a837,0x609329,0x89a934],[0xbda536,0xa0ab32,0xc5a637],[0xaa793b,0x987536,0xb29243]]
   coconut(neck,d,width*scale,rgb(palette[stage][j]),ripe)
 if not lod:
  for j in range(11):
   t=R(.28,.83);s=pick([-1,1]);o=attach(t);d=vec(a+s*R(.52,1.57))
   points=[o+scale*(d*x*.36+Z*(.49*x-.51*x*x)+u*x*.12) for x in [0,.33,.55,.86,1]]
   rod('Bunch',points,[.012,.009,.007,.004,.001],rgb(0xb28e42),4)
def root_system(path,origin,H,r,idx,age):
 # Adventitious roots in patches, with embedded ends and a low mass of old fibres.
 seed(7193+idx*349+var*1789)
 old=age>.88
 whorls=[5,7,7,6,5][var]
 zscale=r*(.54+.36*age)
 patches=[]
 for k in range(whorls):
  a=tau*(k+R(-.25,.25))/whorls
  bias=max(0,cos(a)) if old else 0
  spread=R(.145,.375)
  extent=R(1.51,2.42)+.51*bias
  h=R(.38,.92)+.22*bias
  patches.append((a,spread,extent,h,R(-.38,.38)))
 n=[42,24,14][lod] if var!=4 else [31,19,12][lod]
 V=[];C=[]
 for t in [-.33,.11,.24,.58,.89,1.19]:
  for a in np.linspace(0,tau,n,endpoint=False):
   peak=max(exp(-((sin(.5*(a-b))*2.2/w)**2))*h for b,w,x,h,c in patches)
   rad=1.644+.31*peak-.56*t+.088*sin(9*a+idx*1.17+t*1.8)+.068*cos(14*a-t*2)
   rad+=.27*cos(a) if old else .045*sin(a*3)
   z=t*zscale*(.34+.54*peak)-.019
   V.append(path(max(0,z)/H)+vec(a)*r*rad+Z*min(0,z))
   C.append(mix(rgb(0x4b3321),rgb(0x865932),max(0.,t)*.73)*(.92+.13*sin(12*a+t)+.106*cos(23*a)))
 emit('Roots',V,rings(6,n),C)
 for k,(a,spread,extent,h,curl) in enumerate(patches):
  source=random.Random(615+var*99+k*741+idx)
  for j in range((8 if var!=4 else 5) if not lod else (5 if lod==1 else 3)):
   rn=source.uniform
   b=a+rn(-spread,spread);d=vec(b);side=vec(b+pi/2)
   width=r*rn(.039,.082)*[1,1.21,1.57][lod]
   z=zscale*h*rn(.47,1.28)
   drift=rn(-.43,.43)+curl
   length=extent*rn(.83,1.18)
   start=path(z/H)+d*r*.91
   end=origin+r*(d*length+side*drift)-Z*.069
   bow=rn(-.31,.31)
   lift=rn(.026,.164)
   A=path(z/H)+r*(d*1.75+side*bow+Z*lift)
   B=origin+r*(d*length+side*(drift-.42*bow))+Z*rn(-.016,.047)
   t=np.linspace(0,1,7 if not lod else 4)[:,None]
   P=start*(1-t)**3+3*A*(1-t)**2*t+3*B*(1-t)*t*t+end*t**3
   P+=side*r*rn(.055,.14)*np.sin(t*pi)*np.sin(8*t+k)
   W=width*(1.23-.91*t[:,0])*(1+.116*np.cos(11*t[:,0]+j))
   n=4 if not lod else 3
   shade=rgb(source.choice([0x785032,0x765136,0x926f4c,0x734829,0x73512d,0x86623b]))
   colors=shade[None,:]*(.34+.62*np.sin(t*pi))
   assert P[-1,2]+W[-1]<-.024
   rod('Roots',P,W,np.repeat(colors,n,axis=0),n)
   if j%3==0:
    fork=rn(.27,.51)
   if not lod and j%3==0:
    tip=P[-1]+side*r*fork
    rod('Roots',[P[3],P[4]+side*r*.11,tip+Z*.065,tip],W[3:]*.61,shade*.7,3)
 # Short tufts of dead root fibre among the larger arches.
 if not lod:
  for k in range(25 if var!=4 else 14):
   a,spread,*_=patches[k%len(patches)]
   a+=R(-spread,spread)
   d=vec(a);side=vec(a+pi/2)
   h=r*R(.13,.53)
   A=path(h/H)+d*1.21*r
   B=origin+d*r*R(1.72,2.12)+side*r*R(-.13,.15)+Z*h*.57
   D=origin+d*r*R(1.93,2.39)+side*r*R(-.32,.32)-Z*.042
   rod('Roots',[A,B,mix(B,D,.47)+Z*h*.14,D],r*np.array([.075,.054,.042,.021]),rgb(pick([0x7c5936,0x684326,0x663e28,0x966b3e])),3)
def groundcover(o,r):
 for j in range([4,7,4,3,3][var]):
  a=R(0,tau)
  start=o+vec(a)*r*R(2.27,4.28)-Z*.008
  stem=start+Z*R(.079,.229)+vec(a)*.103
  rod('Grass',[start,mix(start,stem,.54)+vec(a)*.044,stem],[.008,.006,.004],rgb(0x667533),4)
  for k in range(3):
   d=vec(a+k*2.09);u=vec(a+k*2.09+pi/2)
   length=R(.081,.163)
   V=[];C=[]
   for t,w in [(0,.05),(.38,.28),(.75,.34),(1,.019)]:
    for i in [-1,0,1]:
     V.append(stem+length*(d*t+u*w*i+Z*(.54*t-.32*t*t+.089*abs(i))))
     C.append(rgb(0x799933)*(.58+.48*t+.07*i))
   if lod==2:
    emit('Grass',[V[j] for j in (1,3,5,6,8,10)],[[0,2,1],[1,2,3],[2,4,3],[3,4,5]],[C[j] for j in (1,3,5,6,8,10)])
   else:emit('Grass',V,quilt(4,3),C)
def tree(idx,x,y,H,tx,ty,r,L,count,age):
 key=71209+var*1477+idx*197
 seed(key);o=pt(x,y,0);young=age<.2;old=age>.88
 phase=R(0,tau)
 def path(t):
  warp=t+.158*sin(pi*t)-.046*sin(2*pi*t) if not old else t+.183*sin(pi*t)-.018*sin(t*2*pi)-.112*(1-exp(-12*t))*(1-t)**2
  if old:warp+=.016*sin(4*pi*t)*sin(pi*t)**2
  return o+pt(tx,ty,0)*warp+Z*t*H+vec(phase)*sin(t*pi)**2*min(.23,.06*H)+X*sin(2*pi*t)**2*.019
 seam=stem_body(path,H,r,float(young),age,phase)
 crown=shaft(path,H,r,seam,phase)
 # Young centre leaves point up. Oldest leaves bend and fold around the perimeter.
 for i in range(count):
  seed(key+51*i)
  q=i/(count-1)
  a=phase+2.39996*i+R(-.219,.219)
  t=.38+.59*q
  elev=.16+1.33*q+R(-.12,.13)
  bow=1.82-.71*q+R(-.26,.28)
  if var in (1,2) and q<.58 and sin(a)<-.36:elev+=.36*(1-q);bow-=.08
  if young:
   elev+=.18*(1-q);bow*=.57
   if i<3:elev+=.075
  elif var==2:elev+=.071*(1-q)
  elif var==1:elev+=.101*cos(2*a+.7)
  elif old:elev+=.157*cos(a-.87)
  if var==4:
   inward=cos(a)*(-1 if idx==1 else 1)
   if idx==2:inward=sin(a)
   elev+=.17*inward
  length=L*R(.921,1.085)*(.78+.21*sin(q*pi)-.15*q**8)
  length*=1+.084*cos(2*a+phase)+.04*sin(i*.7)
  if var==4:length*=1-.126*inward
  color=mix(rgb(0x366124 if not old else 0x66692a),rgb(0x82ac39),q**1.74)
  if var==4:color*=np.array([[.91,.99,.97],[1.1,1,.8],[.96,1.04,.83]][idx])
  if young:color=mix(color,rgb(0x86b932),.38)
  if var==2:color*=np.array([.85,.964,1.02])
  color=color*R(.87,1.14)
  frond(crown,t,r,a,length,elev,bow,color,key+i,young,joined=young and i in (count-1,count-3))
 for j in range(0 if young else (3 if old else (1 if var==1 or idx==0 and var==4 else 0))):
  a=phase+2.4*(-1-j) if old else (-.22 if var==1 else -3.07)
  frond(crown,.278+j*.047,r,a,L*(.64-.083*j),.05,1.3,rgb(0x986736),key+400+j,False,True)
 # Unopened spear leaves
 for i in range(2):
  a=phase+i*2.4
  P=[];C=[]
  for t in np.linspace(0,1,[11,6,4][lod]):
   for w in [-1,0,1]:
    P.append(crown[0](.88)+L*(Z*t*(.726-.148*i)+vec(a)*(.061*t+.167*t*t)+vec(a+pi/2)*(.023*w*sin(pi*t)**.55)+vec(a)*(.012*abs(w))))
    C.append(mix(rgb(0x778532),rgb(0xc7d85f),t)*(.84+.138*w))
  chart=[((5+(lane+1)*90.5)/768,(5+757*t)/768) for t in np.linspace(0,1,len(P)//3) for lane in [-1,0,1]]
  emit('Leaves',P,quilt(len(P)//3,3),C,UV=chart)
 if var==2:
  for j,(a,stage) in enumerate([(-2.38,0),(-.85,1),(.77,0),(2.44,2)]):compact_bunch(path(1),a,stage,key+j,j)
 if var==1 or (var==4 and idx==0):
  for j,a in enumerate([-1.93,1.22]):bunch(path(1),a,0,.924,key+j)
 root_system(path,o,H,r,idx,age)
 seed(key+631)
 groundcover(o,r)
 # Grass forms small islands. The cluster shares a leaf-litter bed.
 for j in range([11,16,15,14,10][var]):
  a=phase+(j%4)*1.74+R(-.44,.44)
  if old and cos(a)<-.51:continue
  start=o+vec(a)*r*R(1.73,4.18)-Z*.016
  if var==4 and j%2==0:start=start*.61+o*.155
  for i in range(7):
   h=R(.083,.37)*[.61,1,.77,.82,.99][var];angle=R(0,tau)
   V=[];C=[]
   for t,w in [(0,.06),(.51,.089),(1,.005)]:
    for sign in [-1,1]:
     V.append(start+h*(Z*(1.37*t-.63*t*t)+vec(angle)*t**1.5+vec(angle+pi/2)*w*sign))
     C.append(mix(rgb(0x536121),rgb([0xa2ba3f,0x92b63d,0xa4af36,0xbaa15c,0x85aa4a][var]),t)*R(.81,1.13))
   if i<[7,5,3][lod]:emit('Grass',V,quilt(3,2),C)
 if var==4 and idx==0:
  # Creeping groundcover joins the three bases.
  for j in range(6):
   a=2.4*j;pos=vec(a)*R(.16,.41)-Z*.015
   for k in range(9):
    q=vec(a+k*2.4);d=np.cross(Z,q)
    V=[];C=[]
    h=R(.16,.5)
    for t,b in [(0,.02),(.41,.096),(.76,.083),(1,.004)]:
     for sign in [-1,1]:
      V.append(pos+h*(q*t*.76+d*b*sign+Z*(1.36*t-.86*t*t)))
      C.append(mix(rgb(0x3f4923),rgb(0x969e38),t))
    if k<[9,6,3][lod]:emit('Grass',V,quilt(4,2),C)
 if not young and var!=4:
  for j in range(3 if old else 1):
   d=vec(phase+j*.847)
   coconut(o+d*r*(2.89+.36*j)+Z*.131,vec(phase+1.37+j*.65)+Z*.055,.158,rgb(0x886033),True,'Grass')
 for j in range([11,22,18,33,14][var]):
  a=R(0,tau);d=vec(a)
  start=o+d*r*R(1.8,4.2)+Z*.002
  length=R(.16,.52);d=vec(a+R(-2.8,2.8));v=np.cross(Z,d)
  V=[];C=[]
  for t,w in [(0,.014),(.29,.035),(.72,.021),(1,.001)]:
   for sign in [-1,1]:
    V.append(start+d*t*length+v*(w*sign+.02*sin(6*t))+Z*(.024*sin(pi*t)**2+.006*sign))
    C.append(rgb(0xaf7736)*R(.68,1.18))
  if j%[1,2,4][lod]==0:emit('Grass',V,quilt(4,2),C)
# x,y, height to crown, displacement x/y, radius, frond length, count, maturity
designs=[
 [(0,0,.31,.042,0,.161,2.53,11,.05)],
 [(0,0,7.44,1.32,.43,.23,5.61,19,.68)],
 [(0,0,5.41,-.51,.17,.252,5.12,21,.57)],
 [(0,0,6.7,-5.74,.59,.295,5.25,16,1)],
 [(-.88,.21,7.12,-2.19,.78,.207,4.21,15,.75),(.77,.76,4.43,2.18,-.34,.187,3.97,13,.44),(.10,-.88,1.16,-.56,-.62,.149,2.41,10,.14)]]
for i,row in enumerate(designs[var]):tree(i,*row)
g=dict(asset=dict(version='2.0',generator='Lac Viet / Dua Viet V9'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
Image.fromarray(np.clip(luminance,60,255).astype('uint8')).resize(([512,256,128][lod],)*2,Image.Resampling.LANCZOS).save(buf,'PNG')
packed=buf.getvalue()
g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Van dua')]
g['textures']=[dict(source=0)]
g['bufferViews'].append(dict(buffer=0,byteOffset=0,byteLength=len(packed)))
data.extend(packed)
# Two living shades and one dried leaf. Fine fibrils run lengthwise;
# oblique secondary veins are much thinner and lower contrast than the midrib.
albedo=np.full((768,768,3),255,dtype=np.uint8)
normals_atlas=np.zeros_like(albedo);normals_atlas[:]=[128,128,255]
Y,U=np.indices((768,192),dtype=float);t=np.clip((Y-5)/757,0,1);u=np.clip((U-5)/181*2-1,-1,1)
for tile in range(3):
 leaf_rng=np.random.default_rng(20717+tile)
 fibers=gaussian_filter(leaf_rng.normal(size=t.shape),(17,.53))
 fibers/=max(.001,fibers.std())
 wax=gaussian_filter(leaf_rng.normal(size=t.shape),(21,6))
 wax/=max(.001,wax.std())
 rib_width=(.041-.018*t)*[1,1.25,1.62][lod]
 rib=np.exp(-(u/np.maximum(rib_width,.011))**2)
 offset=t-.095*np.abs(u)-.043*u*u
 veins=np.exp(-(np.sin(pi*(offset*25.5+.32*tile))/.25)**2)*(.35+.65*np.abs(u))*(1-.65*t)
 fibre=np.sin(33*pi*u+2*np.sin(pi*t*2+u*3+tile))
 edge=np.clip((np.abs(u)-.84)*6.2,0,1)**2
 weather=np.clip(wax+fibers*.26-1.25,0,1)*np.clip((t-.28)*1.65,0,1)
 groove=np.exp(-((np.abs(u)-rib_width*1.7)/(rib_width*.76))**2)
 green=220+fibers*4.1+wax*4.7+veins*20+fibre*4.1+rib*38-edge*17-groove*18
 green-=weather*(17 if tile==2 else 9)
 if tile==2:green-=6+12*t
 tint=np.array([5.,5.,-5.]) if tile<2 else np.array([12.,4.,-21.])
 albedo[:,tile*192:(tile+1)*192]=np.uint8(np.clip(green[:,:,None]+tint,35,255))
 relief=rib*.79-groove*.17+veins*.17+fibers*.032+fibre*.04
 sy,sx=np.gradient(relief)
 nn=norm(np.stack([-sx*1.5,sy*1.5,np.ones_like(sx)],axis=-1))
 normals_atlas[:,tile*192:(tile+1)*192]=np.uint8(np.clip((nn*.5+.5)*255,0,255))
for label,pixels in [('Gan va soi la dua',albedo),('Normal gan la dua',normals_atlas)]:
 tmp=io.BytesIO();Image.fromarray(pixels).resize(([768,384,192][lod],)*2,Image.Resampling.LANCZOS).save(tmp,'PNG',optimize=True);raw=tmp.getvalue()
 while len(data)%4:data.append(0)
 g['images'].append(dict(bufferView=len(g['bufferViews']),mimeType='image/png',name=label))
 g['textures'].append(dict(source=len(g['images'])-1))
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(raw)));data.extend(raw)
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
 if name=='Fruit':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.64
 if name=='Trunk':g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.72 if dry else .51
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':1 if name=='Leaves' else 0}
 if name=='Leaves':
  g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.68 if var!=3 else .78
  g['materials'][-1]['normalTexture']={'index':2,'scale':.45}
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
