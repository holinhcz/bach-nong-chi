"""Mây rừng, Calamus sp. Model in metres with Z up. Export glTF with Y up."""
from math import sin,cos,tau,pi
from pathlib import Path
from collections import defaultdict
import sys,struct,random,json,io
import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline

var,lod=map(int,sys.argv[1:])
assert var in range(3) and lod in range(3)
target=Path(__file__).resolve().parents[3]/'tep'
target.mkdir(parents=True,exist_ok=True)
stem='may-rung-'+['bui-non','bui-xoe','vuon-moc'][var]
groups=defaultdict(list)
focus={}
hookGroups=[]
counts=defaultdict(int)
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
 groups[name].append((V,F,np.broadcast_to(C,V.shape).copy(),np.asarray(N).reshape(-1,3)))

def atlas():
 # Four distinct leaf surfaces. Longitudinal veins, fine cross-veins,
 # sun-faded edges, insect damage and rusty tips on the oldest blade.
 y,x=np.mgrid[0:1024,0:512]
 slot=x//128
 u=(x%128-63.5)/64
 v=1-y/1024
 a=np.abs(u)
 noise=np.random.default_rng(9322)
 vein=lambda t,w:np.exp(-((a-t)/w)**2)
 grain=217+5*np.sin(58*u+v*2)+5*np.cos(u*138+v*4)+3*np.cos(360*v+17*a)
 grain+=26*vein(0,.053)+18*vein(.48,.027)+10*vein(.79,.02)-11*vein(.087,.033)
 grain+=noise.normal(0,3,u.shape)+7*np.sin(6*v+10*u+slot)
 grain+=11*a**8
 im=np.stack([grain+7*vein(0,.05),grain,grain-28*vein(0,.05)],-1)
 weather=np.clip((v-.87+.065*np.sin(u*6)+.014*np.sin(u*37))*12,0,1)*(slot==3)
 alpha=np.full(x.shape,255)
 for i in range(116):
  cy,cx=noise.uniform(.12,1),noise.uniform(250,516)
  r=noise.uniform(.6,5)
  d=((x-cx)**2+(y-cy*1024)**2)/r**2
  weather=np.maximum(weather,np.exp(-d*.64)*.98)
  if i%4==2:alpha[d<.55]=0
  if i%11==1:weather=np.maximum(weather,.33*np.exp(-d*.038))
 for n in range(8):
  cut=np.abs(x-(385 if n%2 else 510))*.003+np.abs(v-.14-.097*n)/.24
  alpha[cut<.061+.022*cos(n)]=0
 im=im*(1-weather[:,:,None]*[.07,.53,.64])
 out=io.BytesIO()
 Image.fromarray(np.dstack([im,alpha]).clip(0,255).astype('uint8')).save(out,format='PNG')
 return out.getvalue()

def grid(rows,n):
 k=np.arange((rows-1)*n)
 k=k[k%n!=n-1]
 return np.stack([k,k+1,k+n,k+1,k+n+1,k+n],1).reshape(-1,3)

def tube(name,line,radii,colour,sides=(10,6,4),flat=1):
 p=np.array(line)
 t=norm(np.gradient(p,axis=0))
 x=pt(1,0,0) if abs(t[0,0])<.88 else pt(0,1,0)
 axis=[]
 for e in t:
  x=unit(x-e*x.dot(e));axis.append(x)
 n=sides[lod]
 a=np.arange(n)*tau/n
 x=np.array(axis)[:,None]
 y=np.cross(t[:,None],x)
 direction=x*np.cos(a)[None,:,None]+y*np.sin(a)[None,:,None]*flat
 verts=p[:,None]+direction*np.asarray(radii)[:,None,None]
 colors=np.broadcast_to(np.array(colour),(len(p),3))[:,None,:]*(.96+.04*np.sin(a*3)[None,:,None])
 k=np.arange((len(p)-1)*n)
 j=k+1-(k%n==n-1)*n
 faces=np.stack([k,j,k+n,j,j+n,k+n],1).reshape(-1,3)
 top=len(k)
 caps=[[0,i+1,i] for i in range(1,n-1)]+[[top,top+i,top+i+1] for i in range(1,n-1)]
 emit(name,verts,np.vstack([faces,caps]),colors.reshape(-1,3),norm(direction))

def prickle(p,normal,back,size,hook=False,broken=False):
 if lod==2 or (lod and not hook and size<.023):return
 counts['hooks' if hook else 'spines']+=1
 # Ivory base, dark horn and a recurved point.
 a=normal*size;b=back*size
 path=[p,p+a*.61+b*.09,p+a*.78+b*.46,p+a*.61+b*.92] if hook else [p,p+a*.24+b*.14,p+a*.82+b*.63]
 w=size*(.146 if hook else .124)
 col=[rgb(c) for c in ([0xbb924d,0x855128,0x532e1a,0x281f15] if hook else [0xd7af63,0x664125,0x211f16])]
 widths=([w,w*.77,w*.51,w*.04] if hook else [w,w*.65,w*.036])
 if broken:
  path[-1]=p+a*.39+b*.21
  widths[-1]=w*.45
  col[-1]=rgb(0xb29967)
 if hook and not lod:
  v=np.linspace(0,1,10)
  stations=np.array([0,.39,.67,1])
  path=CubicSpline(stations,path,bc_type='natural')(v)
  widths=np.interp(v,stations,widths)
  col=np.array([np.interp(v,stations,x) for x in np.array(col).T]).T
 tube('Spines',path,widths,col,(6,3,3),.55)

def anchor(t,line,v):
 # Attach to the actual segment left after simplifying the rachis.
 return np.array([np.interp(v,t,x) for x in line.T])

def pinna(p,d,s,length,width,c,roll,droop,phase,tile,kind='Leaves'):
 # Pleated lanceolate blade, arched at the base and bending under its own weight.
 counts[kind]+=1
 t=np.linspace(0,1,[17,8,6][lod])
 across=np.array([[-1,-.56,-.09,0,.09,.56,1],[-1,0,1],[-1,1]][lod])
 spine=p+length*(t[:,None]*d+(.081*np.sin(t*pi)-droop*t**2.65)[:,None]*Z+.043*(np.sin(t*pi)*sin(phase))[:,None]*s)
 if kind=='Leaves':
  spine[1:,2]=.012+np.logaddexp(0,(spine[1:,2]-.012)*82)/82
 tang=norm(np.gradient(spine,axis=0))
 side=norm(s-tang*(tang@s)[:,None])
 theta=(roll*(.36+t*.99)+.135*np.sin(t*5+phase))[:,None]
 side=side*np.cos(theta)+np.cross(tang,side)*np.sin(theta)
 up=np.cross(tang,side)
 profile=(np.sin(pi*t)**.774*(1.22-.49*t)+.064*(1-t)+.006)*width*.5
 ripple=(.042*np.sin(t*19+phase))
 fold=.18*(1-np.abs(across))+.064*np.cos(2*pi*across)
 pts=spine[:,None]+profile[:,None,None]*(side[:,None]*across[None,:,None]+up[:,None]*(fold[None,:,None]+ripple[:,None,None]*across[None,:,None]**2))
 pts[0]+=p-pts[0].mean(0)
 if kind=='Leaves':
  pts[1:,:,2]=np.maximum(.0035,pts[1:,:,2])
 if kind=='Litter':
  pts[:,:,2]-=pts[:,:,2].min()
 if kind=='Leaves':
  c=c*(1+.034*sin(phase)*np.array([1,.7,-.4]))
 tint=c[None,None,:]*(.72+.41*t**.46)[:,None,None]*(1+.036*np.sin(4*across))[None,:,None]
 if tile==3:
  dry=np.clip((t-.65)*3.1,0,1)
  tint=tint*(1-dry[:,None,None]*.48)+dry[:,None,None]*rgb(0xaf873d)*.48
 uv=np.stack(np.broadcast_arrays((tile+.5+.484*across)[None,:]/4,.995-t[:,None]*.99),axis=2)
 emit(kind,pts,grid(len(t),len(across))[:,::-1],tint.reshape(-1,3),UV=uv)
 return spine

def whip(p,d,side,L,seed):
 # Unevenly spaced whorls, hanging under their own weight towards the tip.
 rand=random.Random(seed+87).uniform
 t=np.linspace(0,1,[41,24,14][lod])
 bends=[(.087,.43,.21),(.115,.58,-.23),(.155,.36,.29),(.06,.5,-.19)]
 lift,sag,swirl=bends[(2*var+counts['whips'])%4]
 z=lift*np.sin(t*pi)-sag*t**2.87+.067*t**7
 line=p+L*(d*t[:,None]+Z*z[:,None]+side*(.056*np.sin(t*6)*t+swirl*t**3.4)[:,None])
 line[:,2]=np.maximum(line[:,2],.04)
 tube('Whips',line,.00385-.00326*t**.86,(1-.29*t[:,None])*rgb(0x9f983e),(8,5,3))
 counts['whips']+=1
 spline=CubicSpline(t,line)
 pos=.056
 groupsOnWhip=[]
 while pos<.962:
  g=unit(spline(pos,1));n=unit(np.cross(g,side))
  num=2 if pos>.79 or rand(0,1)<.28 else (4 if rand(0,1)<.18 else 3)
  a=rand(0,tau)
  groupsOnWhip.append(num)
  for j in range(num):
   ang=a+tau*j/num+rand(-.18,.18)
   e=cos(ang)*n+sin(ang)*np.cross(g,n)
   v=pos+rand(-.0025,.0025)
   prickle(anchor(t,line,v),e,-g,(.009+.009*sin(pos*pi))*(1-.47*pos**3)*rand(.74,1.16),True)
  pos+=rand(.031,.066)*(1.12-.25*pos)/L
 hookGroups.append(groupsOnWhip)
 if 'whip' not in focus or L>focus['whip'][3]:
  focus['whip']=[*spline(.54),L]

def frond(start,ang,L,rank,seed,has_whip):
 rr=random.Random(seed);r=rr.uniform
 d=vec(ang);side=vec(ang+pi/2)
 # Curved petiole opens into an arch with age. Rank 1 is newest.
 lift=.62+.67*rank+r(-.125,.125)
 drop=.603-.35*rank+r(-.12,.12)
 if var==1:lift-=.065
 if var==0 and seed==224:lift-=.238
 if var==2 and seed in (20156,20197,20279):lift-=.14
 if start[2]<.22:drop*=.82
 # Leave room for the last leaflets to descend under their own weight.
 drop=min(drop,lift-.094+(start[2]-.118*L)/L)
 reach=1.016-.35*rank**2
 skew=r(-.26,.26)
 def path(v):
  return start+L*(d*(reach*(v*.61+.39*v**1.6))+Z*(lift*v-drop*v*v-.094*v**4)+side*skew*sin(v*3.4)*v)
 n=[27,15,9][lod]
 t=np.linspace(0,1,n)
 line=np.array([path(u) for u in t])
 line[1:,2]=np.maximum(line[1:,2],start[2]*(1-t[1:])+.065*t[1:])
 curve=CubicSpline(t,line)
 stem_col=rgb(0x958442 if rank<.2 else (0xb4b953 if rank>.8 else 0x819341))
 radii=(.0085+.004*L)*(1-t*.76)
 tube('Rachis',line,radii,(1-.17*t[:,None])*stem_col,(9,6,3))
 counts['fronds']+=1
 for k in range(12):
  v=.045+.026*k
  tangent=unit(curve(v,1))
  cross=unit(np.cross(tangent,side))
  h=side*(-1)**k*.77-cross*.63
  prickle(anchor(t,line,v)+h*(.004+.002*L),h,-tangent,.013+.012*(1-v*2))
 # Unequal gaps distinguish rattan pinnae from a regular feather palm.
 count=round((8 if var==0 else 12)*(.74+L*.25))+rr.randint(-1,1)
 spacing=np.array([r(.78,1.17)*(1.48 if (j+seed)%4==0 else 1) for j in range(count-1)])
 sites=.235+np.r_[0,np.cumsum(spacing)/spacing.sum()]*.738
 if rank<.12:colour=rgb(rr.choice([0x908239,0x647335,0x997638,0x67713a]))
 elif rank>.86:colour=rgb(rr.choice([0x84a13c,0x82a13c,0x8baa4b]))
 else:colour=rgb(rr.choice([0x40733a,0x497e3a,0x597d2b,0x406f34,0x316337,0x698935]))
 size=.301*L+.049
 twist=r(-.51,.51)
 for j,u in enumerate(sites):
  for sign in (-1,1):
   v=min(1,u+sign*.008+r(-.01,.01))
   q=anchor(t,line,v)
   g=unit(curve(v,1))
   vertical=unit(np.cross(g,side))
   span=np.cross(vertical,g)
   a=1.1-.59*u**3+r(-.105,.105)
   if j==count-1 and not has_whip:a=.245;v=.988 if sign<0 else 1;q=anchor(t,line,v)
   dip=.075+twist*sign*(u-.12)+r(-.15,.18)
   axis=unit(g*cos(a)+sign*span*sin(a)+dip*vertical)
   width_axis=unit(np.cross(vertical,axis))
   length=size*(.65+.39*sin((u-.19)*pi*1.15))*r(.89,1.10)
   if j==count-1:length*=1.16
   width=length*(.257 if var==0 else .168)*r(.88,1.22)
   tile=3 if (j+sign+seed)%19==0 or (rank<.08 and rr.random()<.46) else rr.randrange(3)
   col=colour*r(.89,1.13)
   p=pinna(q,axis,width_axis,length,width,col,twist+r(-.47,.47),r(.24,.61),seed+j,tile)
   if rank>.22 and j==count//2 and sign==-1 and ('blade' not in focus or p[2,1]<focus['blade'][1]):
    focus['blade']=[*p[len(p)//2],.56]
 if has_whip:
  whip(curve(1),unit(curve(1,1)+.39*Z),side,L*(.6 if var==1 else .83),seed)

# Each shoot has its own centreline, girth, number of expanded leaves,
# leaf length and initial bearing. Lowest points sit just below the soil.
forms=[
 [([(0,0,-.032),(.013,.02,.16),(-.052,.018,.39)],.018,7,.87,.5),
  ([(.083,-.04,-.023),(.135,-.078,.068),(.207,-.117,.172)],.012,5,.56,-.33)],
 [([(0,0,-.04),(.06,.071,.32),(.14,.12,.78)],.023,8,1.24,1.18),
  ([(-.11,0,-.037),(-.22,.06,.29),(-.51,.13,.57)],.02,6,1.03,2.87),
  ([(.14,-.065,-.034),(.245,-.12,.22),(.49,-.16,.45)],.018,5,.94,-.2),
  ([(-.046,-.133,-.04),(-.08,-.16,.17),(-.18,-.25,.32)],.015,4,.74,-1.54),
  ([(.08,.173,-.034),(.12,.32,.23),(.18,.46,.49)],.016,4,.87,1.39)],
 [([(0,0,-.04),(-.095,.07,.31),(-.12,.08,.66),(.112,.22,1.12),(.566,.18,1.53),(.79,.035,1.89),(.74,-.02,2.17)],.022,10,1.09,2.56),
  ([(-.127,-.015,-.03),(-.214,-.07,.39),(-.427,-.13,.75)],.019,6,.93,2.19),
  ([(.071,-.086,-.033),(.155,-.125,.16),(.29,-.12,.31)],.014,5,.68,-.54),
  ([(.07,.14,-.031),(.24,.17,.45),(.315,.27,.84)],.015,5,.83,.35)]
][var]

def shoot(k,spec):
 path,radius,n,L,phi=spec
 p=np.array(path)
 ts=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
 curve=CubicSpline(ts/ts[-1],p,bc_type='natural')
 t=np.linspace(0,1,len(path)*[8,5,3][lod])
 tube('Cane',curve(t),radius*(1-.24*t),rgb(0xb2955e)*(.62+.37*t[:,None]),(14,9,6))
 first=.33 if var==2 and k==0 else .18
 nodes=np.r_[np.linspace(.043,first,5 if var==2 and not k else 2,endpoint=False),np.linspace(first,.977,n)]
 if k==0:focus['sheath']=[*curve([.54,.48,.29][var]),.24]
 for i,v in enumerate(nodes):
  j=i-len(nodes)+n
  u=nodes[i-1] if i else .0
  base=curve(v);g=unit(curve(v,1));rad=radius*(1-.24*v)
  a=phi+j*2.39996+R(-.27,.27)
  if var==0 and k==0 and j==5:a+=.43
  if var==0 and k==1 and j==1:a-=.59
  if var==2 and k==1 and j==2:a+=.77
  if var==1 and k>0 and j>=0:
   # Turn side shoots towards the nearest opening, away from older canes.
   outward=unit(p[-1]*pt(1,1,0))
   a+=.59*np.dot(vec(a+pi/2),outward)
   if k==2 and j==1:a-=.71
  if var==2 and not k:
   if j==3:a+=.37
   if j==4:a=-1.26
   if j==6:a=-2.16
   if j==7:a=.86
  # Uneven papery sheath, raised lip and a longitudinal rolled edge.
  rand=random.Random(84431+var*77+k*151+i*1031).uniform
  c=rgb(0x977248 if j<0 else (0x807837 if j<2 else 0x6e8539))*rand(.8,1.1)
  f=np.array([0,.04,.08,.32,.79,.91,.954,.98,1.])
  centreline=curve(u+(v-u)*f)
  tube('Sheaths',centreline,rad*np.array([1.14,1.18,1.21,1.19,1.15,1.24,1.31,1.25,1.12]),
       c*np.array([.56,.66,.88,.96,1,1.07,1.13,.83,.54])[:,None],(18,9,5))
  vs,fs,cs,ns=groups['Sheaths'][-1]
  az=np.arctan2(ns[:,1],ns[:,0])
  s=np.repeat(f,len(vs)//len(f))
  ripple=.05*np.sin(az*4+a+.53*s)+.036*np.cos(3*az-a)+.091*np.exp(5*(np.cos(az-a)-1))
  vs+=rad*(ns*ripple[:,None]+g*((.16*np.cos(az-a)+.03*np.sin(7*az))*s**3)[:,None])
  cs*=1+(.09*np.sin(az*3.1+a)+.045*np.cos(10*az+s)+.05*np.sin(17*az+a))[:,None]
  # Alternate sparse and crowded arcs. Old sheaths carry some snapped stubs.
  for h in range(int(rand(1,3.98))):
   row=rand(.13,.84)
   for m in range(int(rand(3,8.99))):
    pos=u+(v-u)*(row+rand(-.046,.046))
    centre=anchor(u+(v-u)*f,centreline,pos)
    ang=m*1.07+i*.83+h*1.8+rand(-.37,.37)
    direction=unit(vec(ang)-g*vec(ang).dot(g))
    prickle(centre+direction*rad*.88,direction,-g,rad*rand(.92,2.49),broken=j<2 and rand(0,1)<.27)
  if lod<2:
   # Reinforce one edge and split the oldest lips into dry peeling strips.
   for l in range(1+(3 if j<1 else 0)):
    ang=a+.47+l*1.68
    d=unit(vec(ang)-g*vec(ang).dot(g))
    side=np.cross(g,d)
    tail=rand(.35,1.31) if l else .03
    root=curve(u+.69*(v-u))+d*rad*1.04
    end=base+rad*1.26*d
    tip=end+rad*(tail*d+tail*.36*side+g*(.36+tail*.45))
    tube('Sheaths',[root,root*.45+end*.55+.001*d,end,tip,tip+rad*(.36*d-.21*g)*tail+.001*g],
         np.array([.13,.16,.14,.093,.012])*rad,rgb(0x9a693a if l else 0x9b984e)*rand(.78,1.24),(6,3,3),.47)
  if j<0:
   tube('Sheaths',[base,base+vec(a)*rad*1.65+g*rad,base+vec(a)*rad*2.02+g*rad*1.53],
        [rad*.61,rad*.52,rad*.43],[rgb(0x806132),rgb(0x99834a),rgb(0x60482d)],(10,5,3))
   continue
  whips=(var==2 and not k and j in (2,5,8)) or (var==1 and not k and j==6)
  if whips:a=.16 if var==1 else {2:3.27,5:.11,8:2.59}[j]
  frond(base,a,L*R(.93,1.08)*(.83 if j==n-1 else 1),j/(n-1),10007*var+304*k+41*j+19,whips)
 # Emerging pleated spear, partly unfurled at the tip.
 tip=curve(1);a=phi+n*2.4
 d=unit((.56 if var==0 else .29)*vec(a)+Z+unit(curve(1,1))*.46)
 if var==0 and not k:L*=1.33
 tube('Rachis',[tip,tip+L*.2*d,tip+L*.54*d],[.009,.007,.0018],rgb(0xb5bc49))
 for j in range(8):
  side=vec(a+j*2.4)
  pinna(tip+d*L*(.09+j*.032),unit(d+side*(.084+.14*(1-j/8))),np.cross(Z,side),L*(.52-j*.014),.027*L,
        rgb(0xb6c64c)*R(.84,1.14),R(-.42,.42),.06,j,1,'Spear')
for k,spec in enumerate(forms):shoot(k,spec)
# Layered fibres curve back towards the basal sheath.
if lod!=2:
 for k,(path,rad,*_) in enumerate(forms):
  for i in range(27):
   a=R(0,tau);d=vec(a);h=R(.019,.108)
   root=np.array(path[0]);root[2]=0
   centre=root+rad*d
   delta=vec(a+1.57)*R(-.021,.021)
   bend=R(-.01,.033)
   w=R(.002,.007)
   tube('Sheaths',[root+Z*.007,centre+d*.008+Z*h*.22,centre+d*.012+Z*h*.63+delta*.4,centre+d*bend+Z*h+delta],
        [w,w*.98,w*.48,.00021],rgb(0x886038)*R(.56,1.45),(5,3,3),.32)
 # Place the dry blades in pockets and rest their lowest edge on the soil.
 litter=random.Random(911+var)
 patches=[vec(i*2.4)*litter.uniform(.18,.44) for i in range(6)]
 occupied=[]
 for j in range(35):
  for _ in range(120):
   d=vec(litter.uniform(0,tau))
   direction=vec(litter.uniform(0,tau))
   length=litter.uniform(.074,.218)
   mid=patches[j%6]+d*litter.uniform(.035,.22)
   if any(np.linalg.norm(mid-q)<.058 for q in occupied):continue
   if any(np.linalg.norm(mid[:2]-np.array(spec[0][0][:2]))<.066 for spec in forms):continue
   break
  occupied.append(mid)
  pinna(mid-direction*length*.5,direction,np.cross(Z,direction),length,litter.uniform(.013,.034),
        rgb(litter.choice([0x896235,0xad8242,0x8c5930,0x67512c])),litter.uniform(-.39,.44),litter.uniform(-.023,.036),j,3,'Litter')
def arrange():
 import tempfile,subprocess
 rows,cols=[(17,7),(8,3),(6,2)][lod]
 def combine(names):
  verts=[];faces=[];offset=0
  for key in names:
   for p,f,_,_ in groups.get(key,[]):
    verts.append(p);faces.append(f+offset);offset+=len(p)
  return np.vstack(verts),np.vstack(faces)
 wood,wf=combine(['Cane','Sheaths','Spear','Spines','Whips','Litter'])
 axes,af=combine(['Rachis'])
 parts=groups['Leaves']
 leaves=np.array([p for p,*_ in parts])
 if lod:
  # Resample the detailed model so the fitted silhouettes survive LOD switches.
  raw=(target/(stem+'.glb')).read_bytes()
  n=struct.unpack_from('<I',raw,12)[0]
  model=json.loads(raw[20:20+n])
  assert model['asset']['generator'].endswith('V2')
  ix=next(m for m in model['meshes'] if m['name']=='Leaves')['primitives'][0]['attributes']['POSITION']
  attr=model['accessors'][ix];buf=model['bufferViews'][attr['bufferView']]
  detail=np.frombuffer(raw,'<f4',attr['count']*3,28+n+buf['byteOffset']).reshape(len(leaves),17,7,3)[:,:,:,[0,2,1]]
  detail[:,:,:,1]*=-1
  sample=CubicSpline(np.linspace(0,1,17),detail,axis=1)(np.linspace(0,1,rows))
  sample=sample[:,:,[0,3,6] if cols==3 else [0,6]]
  sample+= (leaves[:,:cols].mean(1)-sample[:,0].mean(1))[:,None,None,:]
  leaves=sample.reshape(leaves.shape)
 with tempfile.TemporaryDirectory() as folder:
  path=str(Path(folder)/'leaf.npz')
  np.savez(path,leaves=leaves,shape=(rows,cols),faces=parts[0][1],wood=wood,wood_f=wf,axes=axes,axes_f=af)
  subprocess.run(['blender','-b','-t','1','--factory-startup','--python-exit-code','1','-P',str(Path(__file__).with_name('arrange.py')),'--',path],check=True)
  fitted=np.load(path+'.npy')
 groups['Leaves']=[]
 for points,(_,faces,col,_) in zip(fitted,parts):
  emit('Leaves',points,faces,col)
arrange()

g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / May rung V2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
g['images']=[dict(bufferView=len(g['bufferViews']),mimeType='image/png',name='Gan la may')]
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
 if name in ('Leaves','Spear','Litter'):
  col*=np.clip(1+nor[:,1:2]*.045,.92,1.08)

 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if name in ('Leaves','Spear','Litter'):
  g['materials'][-1].update(alphaMode='MASK',alphaCutoff=.32)
 if name in uvs:
  attrs['TEXCOORD_0']=acc(np.vstack(uvs[name]),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
 g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=index,material=i)]))
 triangles+=len(f)//3
 print(name,len(f)//3,np.round(pos.min(0),1),np.round(pos.max(0),1))
while len(data)%4:data.append(0)
g['extras']=dict(species='Calamus sp.',form=stem,hookGroups=hookGroups,frondsPerShoot=[spec[2] for spec in forms],level=lod,counts=dict(counts),focus={k:[x,z,-y,w] for k,(x,y,z,w) in focus.items()})
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
