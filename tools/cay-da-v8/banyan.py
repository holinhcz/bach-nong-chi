"""Original Ficus tree. Coordinates in metres, Z up, front toward -Y.
Build with Python 3, numpy, scipy. Output is a self-contained glTF binary."""
from math import *
import random, numpy as np, struct, json, pathlib, sys
var=int(sys.argv[1]) if len(sys.argv)>1 else 0
stem=['da-lang','da-ben','da-rung'][var]
lod=int(sys.argv[2]) if len(sys.argv)>2 else 0
from scipy.interpolate import CubicSpline
from scipy.spatial import Delaunay, cKDTree
from collections import defaultdict
rng=random.Random(6506+var*7919)
rand=rng.random; R=rng.uniform;pick=rng.choice
def seed(i):rng.seed(i)
def rgb(c):return np.array([c>>16,(c>>8)&255,c&255],float)
def unit(v):return v/(np.linalg.norm(v)+1e-10)
def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)
def vec(t):return np.array([cos(t),sin(t),0.])
def rt(x,y,z):return np.array([x,y,z],float)
Z=rt(0,0,1)
def sat(x):return max(0,min(x,1))
groups=defaultdict(list)
woodUV={}
leafUV={}
# Tileable fissures in a cylindrical chart, shared by the trunk and woody roots.
def bark_tile():
 from scipy.ndimage import map_coordinates
 import zlib
 n=512
 v,u=np.mgrid[:n,:n]/n
 rg=np.random.default_rng(6703)
 def noise(x,y,uv=u):
  return map_coordinates(rg.normal(size=(y,x)),[v*y,uv*x],order=3,mode='grid-wrap')
 drift=u+.021*noise(4,3)+.009*noise(9,7)+.002*noise(29,15)
 cracks=abs(noise(21,4,drift)+.22*noise(44,8,drift))
 height=np.clip(cracks*2.3,0,1)
 pore=noise(115,33,drift)
 lichen=np.clip(noise(7,6)+.56*noise(28,25)+.22*pore-1.19,0,1)
 light=.79+.18*height+.06*noise(16,6,drift)+.039*pore+.03*noise(256,201)+.19*(np.roll(height,2,1)-np.roll(height,-2,1))
 light-=.22*np.exp(-cracks*9)
 img=light[:,:,None]*np.array([1,1,.985])*(1-lichen[:,:,None]*np.array([.32,.01,.32]))
 img=np.round(np.clip(img*255,0,255)).astype('uint8')
 def chunk(t,d):
  return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 raw=b''.join(b'\0'+line.tobytes() for line in img)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,8))+chunk(b'IEND',b'')
def wood_chart(V,F,C,N):
 size=len(V);coords=woodUV.get(id(V))
 if coords is None:
  return V,F,C,N,V[:,[0,2]]*.28
 rows,cols,wrap,origin,dist=coords
 # Duplicated chart boundary gives correct filtering without splitting normal continuity.
 ids=np.arange(rows)*cols
 uv=np.empty((rows,cols,2))
 uv[:,:,0]=np.arange(cols)*wrap/cols+origin
 uv[:,:,1]=dist[:,None]
 edge=(F%cols==0)&np.any(F%cols==cols-1,axis=1)[:,None]
 F=np.where(edge,size+F//cols,F)
 uv=np.vstack((uv.reshape(-1,2),uv[:,0]+[wrap,0]))
 return np.vstack([V,V[ids]]),F,np.vstack([C,C[ids]]),np.vstack([N,N[ids]]),uv

def emit(name,vs,f,col,nor=None):
 vs=np.asarray(vs,float).reshape(-1,3);f=np.asarray(f,np.int32).reshape(-1,3)
 if nor is None:
  a,b,c=vs[f].transpose(1,0,2)
  n=np.cross(b-a,c-a)
  nor=np.zeros_like(vs)
  for i in range(3):np.add.at(nor,f[:,i],n)
  nor=norm(nor)
 col=np.broadcast_to(np.asarray(col).reshape(-1,3),vs.shape).copy()
 groups[name].append((vs,f,col,np.asarray(nor).reshape(-1,3)))
def tube(path,group='Wood',n=11,s=3,shade=1,texture=.08,color=None,close=False):
 if group=='Air':s=1
 if group=='Wood' and n<=6 and len(path)>8:path=np.array(path)[np.unique(np.r_[0:len(path):2,len(path)-1])]
 if n>10 and var:s=max(2,s-1)
 if n<=8 and s>1:s=2
 if n<=8:s=1
 elif n<=15:s=min(s,2)
 # Rotation-minimizing frames, with irregular flutes that flow around the bend.
 P=np.array(path,float);u=np.arange(len(P));t=np.linspace(0,len(P)-1,1+(len(P)-1)*s)
 curve=CubicSpline(u,P,bc_type='natural')
 a=curve(t);r=np.maximum(.001,a[:,3])
 p=a[:,:3];tangent=norm(curve(t,1)[:,:3])
 axis=rt(0,1,0) if abs(tangent[0,1])<.86 else rt(1,0,0)
 us=[]
 for w in tangent:
  axis=unit(axis-w*axis.dot(w));us.append(axis)
 us=np.array(us);vs=np.cross(tangent,us)
 q=np.arange(n)*tau/n;phi=R(0,tau);f=t[:,None]/t[-1]
 Q=q[None,:]+phi+f*.52
 groove=np.sin(5*Q+f)*.56+np.sin(Q*9-f)*.29+np.sin(Q*3+1.6)*.72+np.sin(Q*14+3)*.14
 radius=(1+texture*groove)*r[:,None]
 D=us[:,None,:]*np.cos(Q)[:,:,None]+vs[:,None,:]*np.sin(Q)[:,:,None]
 V=p[:,None,:]+radius[:,:,None]*D
 k=np.arange((len(p)-1)*n);l=k-k%n+(k+1)%n
 F=np.stack((k,l,l+n,k,l+n,k+n),1).reshape(-1,3)
 if close:
  base=np.arange(1,n-1);F=np.vstack([F,np.stack([0*base,base+1,base],1),np.stack([0*base,base,base+1],1)+(len(p)-1)*n])
 if color is None:
  v=V[:,:,2]
  value=(.85+groove*.197+.055*np.sin(Q*13+f*3)+.06*np.cos(Q*2.2+phi))*(.81+.19*np.clip(v*1.2,0,1))
  moss=np.clip((D[:,:,2]+.16+.38*np.sin(V[:,:,0]*6+v*4)+.25*np.sin(V[:,:,1]*5+v*8)-np.minimum(1,v*.78)*.52)*1.3,0,1)
  C=((1-moss[:,:,None])*rgb([0x946148,0x936345,0x806044][var])+moss[:,:,None]*rgb([0x768336,0x7e843a,0x538638][var]))*value[:,:,None]*shade
 else:C=rgb(color)*(shade*(.91+.085*np.sin(3*Q)))[:,:,None]
 if lod==0 and group=='Wood' and n<=6:
  if len(path)>3 and r.max()<.065:return p,r,us,vs
 if lod:
  if lod==2 and group=='Herbs':return p,r,us,vs
  if group=='Air' and lod==1 and r.max()<.046:return p,r,us,vs
  if group=='Wood' and lod==2 and n<13 and r.max()<.35:return p,r,us,vs
  if group=='Twigs' or (group=='Wood' and (n<=6 or lod==2 and n<=8)) or (group=='Air' and lod==2):return p,r,us,vs
  count=max(3,n//(2+lod)) if lod==1 else 3
  row=np.unique(np.r_[0:len(p):max(s,lod,4 if lod==2 else 1),len(p)-1])
  col=np.arange(count)*n//count
  V=V[row][:,col];C=C[row][:,col]
  k=np.arange((len(row)-1)*count);l=k-k%count+(k+1)%count
  F=np.stack((k,l,l+count,k,l+count,k+count),1).reshape(-1,3)
 emit(group,V,F,C)
 if not lod and group=='Wood':
  dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]/2.25
  woodUV[id(groups[group][-1][0])]=(len(p),n,max(1,round(np.mean(r)*3.9)),phi,dist+phi)
 return p,r,us,vs
def ridges(guide,count,dark=1):
 p,r,u,v=guide
 for i in range(count):
  phase=i*tau/count+R(-.18,.18)
  a=np.linspace(phase,phase+R(-.18,1.5),len(p))+np.sin(np.arange(len(p))*.42)*.05
  d=np.cos(a)[:,None]*u+np.sin(a)[:,None]*v
  k=R(.048,.17);w=r*(k*(.91+.27*np.sin(2.4*a)))
  w[0]*=.2;w[-1]*=.1
  pts=p+d*(r*(1-k*.17))[:,None]
  tube(np.column_stack((pts,w)),n=6,s=1,texture=.065,shade=R(.85,1.24)*dark)
def trunk(rows,n=20,count=8,shade=1):
 g=tube(rows,n=n,s=4,texture=.121,shade=shade)
 ridges(g,count)
 return g
# High shoulders, a dark split, and a twist to the left before the upper crown.
trunk([(.04,.11,-.24,1.42),(-.12,.03,.58,1.12),(-.11,.08,1.67,.83),(.18,.13,2.92,.92),(.22,.12,3.89,.88),(-.29,.08,5.1,.68),(-.83,.34,6.31,.49),(-.56,.15,7.44,.39),(-1.02,.12,9.41,.13)],38,17)
trunk([(-1.2,.21,-.21,.65),(-.89,.13,.79,.55),(-.77,-.25,1.99,.4),(-.37,-.52,2.74,.38),(.08,-.43,3.58,.4),(.67,-.19,4.29,.49),(1.25,-.09,5.74,.33),(1.67,-.36,7.24,.24),(2.68,-.65,8.4,.1)],23,7)
trunk([(.96,.09,-.15,.72),(.77,-.15,1.05,.49),(.78,-.49,2.03,.38),(.59,-.61,2.98,.34),(.02,-.56,4.22,.37),(-.4,-.47,5.08,.25),(-1.1,-.93,6.48,.08)],19,7)
# Flared, meandering buttress roots and branching toes.
for i in range(18):
 a=i*tau/18+R(-.15,.15);l=R(2.6,4.34);u=vec(a);v=vec(a+pi*.5);k=R(.79,1.33);b=R(-.64,.64)
 start=R(1.6,3.25)
 A=[(u*.44-v*b*.5,start,.18),(u*.86-v*b*.3,start*.56,.295),(u*1.22,.69,.32),(u*(l*.5)+v*b*.61,.32,.259),(u*(l*.72)+v*b,.17,.16),(u*(l*.9)+v*b*.75,.06,.103),(u*l+v*(b+.27),-.08,.02)]
 g=tube([(*p[:2],h,r*k) for p,h,r in A],n=13,s=3,texture=.15,shade=R(.84,1.19))
 ridges(g,2)
 for j in [-1,1]:
  x=A[4][0];w=vec(a+j*R(.23,1.34))
  tube([(*x[:2],.16,.12),(*(x+w*.56)[:2],.1,.103),(*(x+w+v*.13)[:2],.03,.065),(*(x+w*1.39)[:2],-.08,.017)],n=7,s=2)
# Each major bough is directed separately. Low shelves leave negative space over the arch roots.
limbs=[
 [(-.15,0,3.24,.57),(-1.01,-.25,3.99,.51),(-2.39,-.45,4.24,.38),(-3.85,-.37,4.47,.23),(-5.03,-.64,5.16,.15),(-6.61,-.25,5.58,.04)],
 [(.11,.04,2.83,.65),(1.17,.14,3.53,.55),(2.73,.05,3.7,.41),(3.88,-.02,4.27,.29),(4.82,.25,5.34,.2),(6.84,.13,6.03,.045)],
 [(-.2,0,4.26,.52),(-1.45,.18,5.29,.43),(-2.4,.37,6.53,.34),(-4.17,.23,7.12,.24),(-5.54,.66,7.41,.06)],
 [(.38,.1,3.5,.48),(1.67,.63,4.93,.37),(2.07,1.06,6.77,.34),(3.39,1.01,7.92,.24),(4.58,1.15,8.62,.06)],
 [(0,.2,2.9,.49),(-.45,1.5,3.68,.46),(-1.29,2.45,4.03,.3),(-2.04,3.61,5.43,.23),(-2.33,5.25,5.85,.04)],
 [(0,.55,3.02,.54),(.26,1.86,4.45,.4),(1.42,3.06,4.74,.29),(2.2,4.29,5.05,.21),(2.95,5.2,6.42,.045)],
 [(-.03,-.36,4,.44),(-.51,-1.32,4.77,.36),(-1.7,-2.15,5.36,.27),(-2.56,-3.16,6.34,.2),(-3.97,-4,6.45,.035)],
 [(.36,-.23,3.8,.49),(.98,-1.05,4.55,.33),(1.75,-2.15,4.6,.29),(2.9,-3.03,5.45,.19),(4.3,-3.8,5.57,.035)],
 [(-.38,.13,4.67,.42),(-.5,-.5,5.6,.4),(.21,-1.2,7,.275),(.47,-2.25,7.9,.21),(1.23,-3.17,8.84,.06)],
 [(-.46,.4,5.55,.4),(-1.35,1.5,6.99,.28),(-2.26,2.87,7.48,.22),(-3.75,3.51,7.97,.06)],
 [(-.49,.47,5.68,.41),(-.5,1.47,7.06,.31),(-.04,2.86,8.21,.2),(.3,3.3,8.69,.07)],
 [(-.42,0,6.24,.35),(-.51,.1,7.36,.34),(-1.2,.14,8.98,.27),(-.92,0,9.97,.21),(-1.66,-.41,10.56,.045)]]
crowns=[]
def prop(p,r,sgn):
 u=vec(R(0,tau));x=p+u*.24
 if var==0:
  x=x-rt(.54*p[0]/4,.38*p[1]/3,0)+u*.34
  r*=.86+.27*cos(p[0]*1.9)
  u=vec(atan2(x[1],x[0])+1.9)
  lean=.32*sin(p[0]*1.71+p[1]*.94)
  bend=p*.56+x*.44+u*(.21+lean*.53)-Z*p[2]*.53
  toe=x+u*(.42+.64*abs(lean))
  g=trunk([(*p,r*1.13),(*(p+u*.26-Z*.52),r*.78),(*bend,r*.49),(*(x+u*lean)[:2],1.16,r*.58),(*(x+u*(.24+lean*.3))[:2],.41,r*.86),(*toe[:2],-.1,r*.38)],13,5,.92)
 else:
  g=trunk([(*p,r),(*(p+u*.13-Z*.45),r*.81),(*(p*.71+x*.29*rt(1,1,0)-Z*p[2]*.19),r*.6),(*x[:2],1.06,r*.73),(*(x+u*.27)[:2],.34,r*.97),(*(x+u*.68)[:2],-.09,r*.29)],13,5,.92)
 for j in range(5):
  a=vec(j*1.257)
  tube([(*x[:2],.99,r*.47),(*(x+a*.32)[:2],.34,r*.62),(*(x+a*.64)[:2],.09,r*.29),(*(x+a*1.31)[:2],-.07,.01)],n=7)
def curtain(p,count,length):
 first=len(groups['Air'])
 # Advance the legacy stream independently of the new root shapes.
 main=rng.getstate()
 for i in range(count):
  R(0,tau);R(0,.17);R(.36,1.17);R(.008,.034)
  R(.72,1.12);pick([0xad7545,0x805130,0x815530]);R(0,tau)
 post=rng.getstate()
 rng.setstate(main)
 salt=int(abs(p[0]*923+p[1]*611+p[2]*1097)*91)+var*313
 sr=random.Random(salt); n=max(1,(count+1)//2)
 if var==2 and salt%11 in (0,3,7):n=max(1,n-1)
 d=vec(sr.uniform(0,tau));front=vec(atan2(d[1],d[0])+pi/2)
 center=p+d*sr.uniform(.04,.19)
 for i in range(n):
  x=center+d*sr.uniform(-.14,.22)+front*sr.uniform(-.24,.19)
  ratio=sr.uniform(.74,1.06) if i==0 else sr.uniform(.24,.76)
  l=max(.12,min(p[2]-(.14 if i==0 else .34),length*ratio))
  k=sr.uniform(.014,.030)*(1.44 if i==0 else .74)
  sway=d*sr.uniform(.10,.33)+front*sr.uniform(-.18,.21)
  root=p*.78+x*.22+Z*.095
  tube([(*root,k*1.72),(*(x+sway*.23-Z*l*.20),k),(*(x+sway*.63+front*.067-Z*l*.50),k*.73),
        (*(x+sway*.89-Z*l*.81),k*.44),(*(x+sway-Z*l),.0024)],
       'Air',5,2,sr.uniform(.81,1.05),color=sr.choice([0xa76d43,0x775033,0x825d3c]))
 rng.setstate(post)
 if var==1:
  for V,F,C,N in groups['Air'][first:]:
   # Compensate for trunk lean so aerial roots hang downward.
   shape=lambda h:np.clip(h/5,0,1)**2*(3-2*np.clip(h/5,0,1))
   sx=lambda h:shape(h)*-1.9+.8*np.clip(h-5,0,7)/7
   V[:,0]=(V[:,0]*(1+.1*shape(p[2]))+sx(p[2])-sx(V[:,2]))/(1+.1*shape(V[:,2]))
if var==0:
 limbs.extend([
  [(.37,-.07,3.75,.48),(1.26,-1.2,4.54,.365),(2.6,-2.58,4.85,.28),(4.09,-3.86,4.94,.205),(5.96,-5.02,5.8,.054)],
  [(-.41,.22,3.24,.46),(-1.69,1.09,4.27,.39),(-4.02,2.69,4.65,.28),(-6.23,3.99,5.12,.22),(-7.12,5.28,5.47,.054)]])
for i,path in enumerate(limbs):
 if var==1 and i in (2,8,7):continue
 if var==2 and i in (7,):continue
 if var==0:
  # Two sweeping arms supporting the lower tier. A gap on the front right.
  if i==7:continue
  if i in (0,1,4,6,5):
   path=[(x*(1.41 if i==0 else 1.24),y*(1.25 if i in (4,5) else 1.04),z+(.2 if i==0 else -.49)*j/(len(path)-1),r*1.12) for j,(x,y,z,r) in enumerate(path)]
  if i==0:path=[(-.15,.1,3.24,.68),(-1.41,-.18,4.34,.62),(-3.03,-.35,4.26,.5),(-4.54,-.36,4.61,.36),(-5.76,-.16,5.69,.28),(-7.09,-.64,5.67,.227),(-8.72,-.16,6.42,.068)]
  if i==1:path=[(.08,.21,2.98,.69),(1.54,.31,3.55,.56),(3.19,.18,3.46,.47),(4.11,-.16,4.21,.38),(5.88,.03,4.07,.29),(6.72,-.53,4.74,.19),(8.33,.32,4.92,.08)]
  if i==2:path=[(-.2,0,4.26,.53),(-1.45,.18,5.29,.48),(-2.23,.84,7.1,.32),(-4.8,.44,8.1,.26),(-6.43,.64,8.15,.06)]
  if i==11:path=[(-.42,0,6.24,.35),(-.51,.1,7.36,.34),(-.88,.12,9,.27),(.2,.1,10.23,.21),(2.78,.06,10.64,.045)]
 if var==1:
  if i==0:path=[(-.15,0,3.24,.73),(-1.32,-.18,3.84,.68),(-3.24,-.42,3.95,.48),(-5.33,-.71,3.53,.37),(-7.55,-.48,3.83,.195),(-9.01,-.13,4.69,.055)]
  if i==1:path=[(.35,.2,2.33,.66),(1.17,.14,3.64,.59),(2.73,.05,4,.5),(3.88,-.02,4.27,.31),(4.82,.25,5.34,.22),(5.46,.13,5.51,.045)]
  if i==6:path=[(-.03,-.36,4,.44),(-.51,-1.32,4.77,.36),(-2.7,-2.15,5.65,.35),(-3.76,-3.9,6.24,.23),(-6.35,-4,6.45,.045)]
  if i==3:path=[(.38,.1,3.5,.48),(1.67,.63,4.93,.37),(1.45,1.66,6.77,.34),(.25,1.61,7.67,.24),(-1.63,1.55,8.32,.06)]
  if i==11:path=[(-.42,0,6.24,.46),(-.51,.1,7.36,.34),(-1.6,.14,8.98,.27),(-3.1,0,9.27,.21),(-5.2,-.41,9.31,.051)]
 if var==2:
  if i==0:path=[(-.06,.1,3.24,.6),(-1.25,.1,3.6,.55),(-3.1,-.12,3.42,.39),(-5.2,-.8,3.76,.24),(-6.28,-1,4.98,.17),(-8,-.3,5.1,.065)]
  if i==1:path=[(.11,.04,3.12,.67),(1.37,.14,3.94,.59),(3.13,.05,4.18,.45),(3.88,-.02,5.55,.35),(5.62,.25,6.44,.25),(8.65,.13,6.41,.065)]
  if i==2:path=[(-.2,0,4.26,.52),(-1.45,.18,5.29,.43),(-2.1,1.48,7.12,.34),(-4.1,2.22,8.64,.24),(-6.54,2.34,8.77,.06)]
  if i==3:path=[(.38,.1,3.5,.54),(1.67,.63,4.93,.47),(2.07,1.06,6.77,.34),(3.39,1.01,9.53,.31),(5.49,1.15,10.06,.06)]
  if i==8:path=[(-.38,.13,4.67,.42),(-.5,-.5,5.6,.4),(.21,-1.2,6.1,.275),(.47,-3.62,6.4,.21),(1.23,-6.28,6.54,.06)]
  if i==11:path=[(-.42,0,6.24,.52),(-.51,.1,7.36,.49),(-1.2,.14,8.98,.4),(-.34,.3,10.85,.35),(-.82,-.64,11.57,.29),(-3.89,-1.23,12.23,.08)]
 g=trunk(path,16,4)
 pp=g[0]
 if i in ([(0,1,4,5,7),(1,4,5),(1,4,5,6,9)][var]):
  p=pp[int(len(pp)*(.51 if i in (0,1) else .55))]
  prop(p,[.32,.24,.17,.18,.26,.25,.18,.18,.17,.18][i],1)
 if i<10:
  for j in range([4,3,6][var]):curtain(pp[int(R(.35,.99)*(len(pp)-1))],rng.randint(4,10),R(.78,[3.55,2.75,5.72][var]))
 for j in range(5):
  t=(j/4)*.46+.54
  o=pp[int(t*(len(pp)-1))]
  f=atan2(path[-1][1],path[-1][0])
  w=vec(f+(-1 if j%2 else 1)*R(.99,1.71))
  if j==4:w=vec(f)*.58
  e=o+w*R(1.29,2.26)+Z*R(.76,1.61)
  if var==0:
   e[2]=o[2]+R(.59,1.24)
   if i in [2,11]:e[2]+=.31
   if i in [0,13]:e[2]+=.43
   if i==12:e[2]-=.29
  if var==1:e[0]-=R(.27,1.08);e[2]+=(.66 if i==11 else 0)
  if var==2:
   e[2]=o[2]+R(.54,1.32)
   if i==1 and j>=3:e[2]+=.41
   if i==3:e[2]-=.34
   if i==11:
    e[0]+=[1.21,.61,.9,.68,.83][j]
    e[2]+=[.85,.66,.55,-.2,-.57][j]
   if i==3:e[0]*=.81
  if i==11:e[2]-=.42
  mid=o+(e-o)*.41+Z*R(-.2,.31)
  tube([(*o,.16*(1.4-t)),(*mid,.105),(*(e-w*.44-Z*.46),.06),(*e,.022)],n=8,s=3)
  for k in [-1,1]:
   end=e+vec(f+k*1.44)*R(.69,1.12)+Z*R(-.19,.52)
   tube([(*mid,.076),(*(mid*.33+end*.67-Z*.22),.043),(*end,.011)],n=6,s=2)
  crowns.append([e,R(1.14,1.74),R(.95,1.64),R(.58,.99),i])
# Details near the forest floor.
def ground(x,y):
 r=hypot(x,y)
 return -.015+.048*sin(x*4+y*.8)+.034*cos(y*5-x*1.3)+.022*cos(x*9+y*11)-.34*max(0,r-4.07)**1.4
# Keep the isolated bank rocks only on the waterside tree.
# Curved folded ovate leaves, with gradients painted from the petiole to the tip.
leaves=defaultdict(list)
def leaf(group,p,a,tilt,l,w,c,n):
 if group=='Leaves':
  # Broader, longer blades without scaling woody geometry or the petiole.
  l*= [1.38,1.26,1.21][lod]
  w*= [1.45,1.30,1.25][lod]
 leaves[group].append((*p,a,tilt,l,w,*c,*n))
def ovate(data):
 a=np.array(data);p=a[:,:3];az=a[:,3:4];tilt=a[:,4:5];l=a[:,5:6];w=a[:,6:7];c=a[:,7:10]
 D=np.hstack([np.cos(az)*np.cos(tilt),np.sin(az)*np.cos(tilt),np.sin(tilt)])
 U=np.hstack([-np.sin(az),np.cos(az),np.zeros_like(az)])
 N=norm(np.cross(D,U));avg=norm(N*.78+a[:,10:13]*.22)
 # Blades are genuinely elliptic in plan. The blade first rounds, then
 # contracts smoothly towards a distinct acuminate tip.
 if lod==0:
  q=np.array([.031,.066,.116,.178,.249,.326,.407,.490,.575,.659,.737,.809,.873,.927,.966,.990])
 elif lod==1:q=np.array([.20,.45,.76])
 else:q=np.array([.41])
 def profile(q):
  return np.sin(pi*q)**.68*(1+.18*np.sin(2*pi*q))*(1-.20*q**4)
 points=[(0,0),*[ (i,-profile(i)) for i in q ],(1,0),*[(i,profile(i)) for i in q[::-1]]]
 if lod==0:points.extend((i,0) for i in [.16,.34,.52,.70,.87])
 elif lod==1:points.append((.46,0))
 b=np.array(points)
 fs=Delaunay(b).simplices
 uvx=b[:,1:2]; uvy=b[:,0:1]
 phase=np.sin(p[:,0:1]*38.29+p[:,2:3]*19.223)
 twist=.09*phase[:,None,:]*uvy
 asym=1+phase[:,None,:]*uvx*.12
 h=.062*np.sin(pi*uvy)*(1-uvx**2)-(.097+.032*phase[:,None,:])*uvy**2+twist*uvx
 V=p[:,None,:]+D[:,None,:]*l[:,None,:]*uvy+U[:,None,:]*w[:,None,:]*uvx*asym+N[:,None,:]*l[:,None,:]*h
 normals=norm(avg[:,None,:]+U[:,None,:]*(.19*uvx-twist)+D[:,None,:]*(.18*uvy-.06))
 hue=np.array([.981,1.015,.98])
 if lod==0:
  # Reduce electric yellow-green only toward bright leaf tones.
  g=np.clip((c[:,1:2]-99.)/78.,0,1)
  neutral=c.mean(1,keepdims=True)
  c=c*(1-.137*g)+neutral*.137*g
  c[:,1:2]*=1-.056*g
 C=c[:,None,:]*hue*(.91+.08*np.sin(pi*uvy)+.035*uvy+.034*phase[:,None,:])
 F=np.arange(len(p))[:,None,None]*len(b)+fs[None,:,:]
 emit('Leaves',V,F,C,normals)
 if lod==0:
  tile=((p[:,0]*791+p[:,2]*257).astype(int)%4)[:,None]
  chart=np.stack((np.broadcast_to((tile*128+4+(b[:,1]+1)*59.5)/512,(len(a),len(b))),
                  np.broadcast_to((4+247*b[:,0])/512,(len(a),len(b)))),axis=-1)
  leafUV[id(groups['Leaves'][-1][0])]=chart.reshape(-1,2)
def sheets(group,data):
 if group=="Leaves":return ovate(data)
 a=np.array(data);p=a[:,:3];t=a[:,3:4];s=a[:,4:5];l=a[:,5:6];w=a[:,6:7];c=a[:,7:10]
 D=np.hstack([np.cos(t)*np.cos(s),np.sin(t)*np.cos(s),np.sin(s)])
 U=np.hstack([-np.sin(t),np.cos(t),.22*np.cos(7*t)])
 N=norm(np.cross(D,U));avg=norm(N*.25+a[:,10:13]*.75)
 V=np.stack((p,p+D*l*.42-U*w,p+D*l*.82-U*w*.58-N*w*.21,p+D*l-N*w*.76,p+D*l*.7+U*w*.87-N*w*.15,p+D*l*.35+U*w,p+D*l*.46+N*w*.35),axis=1)
 F=(np.arange(len(p))[:,None,None]*7+np.array([(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)])[None,:,:])
 C=c[:,None,:]*np.array([.61,.83,.96,1.19,1.03,.9,1.06])[None,:,None]
 normals=norm(avg[:,None,:]+np.array([0,-.27,-.32,0,.38,.34,0])[None,:,None]*U[:,None,:])
 if group=='Leaves' and not lod:
  # Oval blade with a narrow petiole and softly rolled tip.
  b=np.array([[0,0,0],[.20,-.65,-.09],[.46,-1,-.16],[.72,-.83,-.26],[.90,-.42,-.48],
              [1,0,-.72],[.88,.44,-.39],[.68,.83,-.16],[.41,1,-.045],[.19,.64,-.04],
              [.47,0,.24],[.78,0,-.09]])
  V=p[:,None,:]+D[:,None,:]*l[:,None,:]*b[None,:,0:1]+U[:,None,:]*w[:,None,:]*b[None,:,1:2]+N[:,None,:]*w[:,None,:]*b[None,:,2:3]
  normals=norm(avg[:,None,:]+.22*U[:,None,:]*b[None,:,1:2]+.17*D[:,None,:]*b[None,:,0:1])
  C=c[:,None,:]*np.array([.73,.87,.92,1.00,1.055,1.095,1.07,1.01,.95,.89,1.035,1.076])[None,:,None]
  fs=np.array([(0,1,10),(1,2,10),(2,3,10),(3,5,10),(5,7,10),(7,8,10),(8,9,10),(9,0,10)])
  keep=[0,1,2,3,5,7,8,9,10]
  fs=np.searchsorted(keep,fs)
  V=V[:,keep];normals=normals[:,keep];C=C[:,keep];b=b[keep]
  F=np.arange(len(p))[:,None,None]*len(b)+fs[None,:,:]
 elif lod:
  V[:,1]=V[:,1]*.75+V[:,2]*.25;V[:,4]=V[:,4]*.61+V[:,5]*.39
  V=V[:,[0,1,3,4,6],:]
  C=C[:,[0,1,3,4,6],:]
  normals=normals[:,[0,1,3,4,6],:]
  if lod:
   V=V[:,:4];C=C[:,:4];normals=normals[:,:4]
   F=np.arange(len(p))[:,None,None]*4+np.array([(0,1,3),(1,2,3)])[None,:,:]
  else:
   F=np.arange(len(p))[:,None,None]*5+np.array([(0,1,4),(1,2,4),(2,3,4),(3,0,4)])[None,:,:]
 emit(group,V,F,C,normals)
 if group=='Leaves' and not lod:
  ti=((a[:,0]*791+a[:,2]*257).astype(int)%4)[:,None]
  uv=np.stack((np.broadcast_to((ti*128+4+(b[:,1]+1)*59.5)/512,(len(a),len(b))),
               np.broadcast_to((4+247*b[:,0])/512,(len(a),len(b)))),axis=-1)
  leafUV[id(groups[group][-1][0])]=uv.reshape(-1,2)
# No opaque crown fillers in any version. Foliage is made entirely of blades.
groups['Leaves']
centers=np.array([item[0] for item in crowns])
palettes=[[0x578632,0x719735,0x52803e,0x507f32,0x638d3c,0x839c39],
 [0x83923c,0x9b9535,0x6b873d,0x778837,0x8a9a36,0x659141],
 [0x407d50,0x398253,0x57873e,0x447844,0x528647,0x5f973d]]
for ci,(p,w,d,h,j) in enumerate(crowns):
 seed(7323+ci*79+var*399)
 # Sky exposure and leaf age vary at the bough scale, not per triangle.
 delta=centers-p
 occ=np.sum(np.exp(-np.sum(delta[:,:2]**2,axis=1)/5.2)*np.clip(delta[:,2]*.52,0,1))
 shade=.65+.35*exp(-.65*occ)
 angle=atan2(p[1],p[0])+R(-.52,.52)
 base=rgb(palettes[var][(j*5+var)%6])*.8+rgb(pick(palettes[var]))*.2
 base*=R(.93,1.05)
 if j==11:base=.66*base+.34*rgb([0x9ebd41,0xb6a641,0x8eb543][var])
 if j in [0,1,4,6]:base=base*.64+rgb([0x30774b,0x597938,0x266851][var])*.36
 if var==0:w*=1.17;h*=1.13
 if var==1:w*=1.23;h*=.94
 if var==2:w*=1.23;h*=1.32
 rad=rt(w,d*1.08,h)
 for k in range([33,19,14][lod]):
  seed(6701+ci*113+k*172+var*19001)
  t=k*2.39996+angle+R(-.28,.28)
  u=2*((k*.72864+.317*ci+.35)%1)-1
  u=u*.87+.11
  m=sqrt(max(0,1-u*u))
  gamma=vec(t)*m+Z*u
  rr=.825+.138*sin(3*t+angle)+R(-.15,.1)
  twigv=p+gamma*rad*rr
  if k%7 in (3,5):rr*=.57
  if lod==2:rr*=.96
  v=p+gamma*rad*rr
  droop=max(0.,.22-u)*[.28,.54,.3][var]
  if var==1 and j in (0,6):droop*=1.62
  v-=Z*droop*.57; twigv-=Z*droop*.57
  tint=base*R(.92,1.07)
  blend=sat((u+.57)*.83)
  color=rgb(0x174938)*(.86-.86*blend)+tint*(.24+.76*blend)
  if u>.52:color=color*.76+rgb([0xb0c944,0xc1b442,0x97bf39][var])*.24
  if rand()<.043 and u>0:color=rgb([0xb4ab43,0xd5902b,0xb6b244][var])*R(.82,1.08)
  intensity=(shade+.08*max(0.,u))*(.91+.09*cos(angle-t))
  # Alternating, drooping leaf pairs straddle a curved shoot.
  length=R(.39,.67)
  if not lod and k<32 and k%3==0:
   tube([(*p,.032),(*twigv,.021),(*(twigv+vec(t)*length*.91-Z*droop*.4),.004)],'Twigs',3,1,color=0x695a2c)
  for n in range([6,4,2][lod]):
   a=n/[5,3,1][lod]
   f=t+(-1 if n%2 else 1)*R(.43,1.42)
   root=v+vec(t)*(a-.25)*length+Z*(.14*sin(pi*a)-droop*a*.59)
   tilt=R(-.42,.37)+u*.46-droop*.73
   extent=R(.26,.49)*[1.09,1.77,2.42][lod]
   width=extent*R(.245,.325);leaf_col=color*intensity*R(.89,1.12)
   leaf('Leaves',root,f,tilt,extent,width,leaf_col,unit(gamma*.62+vec(f)*.28+Z*.59))
  if lod:
   # Add separately angled leaves between the existing positions on each shoot.
   # The extra leaves use their own seed: other assets remain byte-identical.
   er=random.Random(46171+var*4507+ci*1193+k*731+lod*131)
   for n in range(2 if lod==1 else 1+(k%3==0)):
    a=(.36,.76)[n]
    f=t+(-1 if (n+k)%2 else 1)*er.uniform(.58,1.36)
    root=v+vec(t)*(a-.25)*length+Z*(.14*sin(pi*a)-droop*a*.59+.035*er.uniform(-1,1))
    tilt=er.uniform(-.48,.32)+u*.40-droop*.72
    extent=er.uniform(.29,.47)*[1.,1.60,2.12][lod]
    width=extent*er.uniform(.25,.32)
    leaf('Leaves',root,f,tilt,extent,width,color*intensity*er.uniform(.83,1.08),unit(gamma*.62+vec(f)*.28+Z*.59))
seed(481+var)
if var==1:
 # Tip shoots hanging below the low bough. Forks stop short of the waterline.
 for i,origin in enumerate([(-7.55,-.48,3.83),(-9.01,-.13,4.69),(-5.33,-.71,3.53),(-6.35,-4,6.45)]):
  seed(878+i)
  for off in [-1,1]:
   a=rt(*origin)
   mid=a+rt(-.79,off*.46,.13)
   tip=mid+rt(-.74,off*.43,-[1.83,1.6,1.97,2.22][i]*R(.82,1.08))
   b=mid+rt(-.68,off*.28,-.66)
   tube([(*a,.094),(*mid,.066),(*b,.031),(*tip,.006)],'Wood',9,2)
   for j in range([41,13,0][lod]):
    t=R(.0,1)
    point=b*(1-t)+tip*t
    angle=R(0,tau);l=R(.26,.58)*[1.,1.38,1.89][lod]
    leaf('Leaves',point,angle,R(-1.29,-.16),l,l*.35,rgb(pick([0x587640,0x466234,0x73933a,0x98aa36]))*(1-.16*t),unit(vec(angle)+Z*.68))
# Surface growth, epiphytes and creeping figs on the roots.
for i in range(54):
 a=R(0,tau);r=R(1.29,2.77);x,y=cos(a)*r,sin(a)*r
 p=rt(x,y,ground(x,y)-.024)
 if i<24:
  a=R(0,tau);p=vec(a)*R(.67,.89)+Z*R(.43,2.7)
 for j in range(9):
  b=a+j*2.4
  l=R(.16,.58)
  leaf('Herbs',p,b,R(.13,1.38),l,l*R(.082,.23),rgb(pick([0x4c832e,0x80a435,0x879c32,0x286637,0x829d46])),unit(Z+vec(b)))
 if i%11==0 and i>24:
  q=p+Z*.175;rr=.047
  tube([(*p,.016),(*q,.011)],"Herbs",4,1,color=0x578541)
  for j in range(6):
   b=j*tau/6
   leaf('Herbs',q,b,.4,rr,rr*.46,rgb(0xffda75 if i%3 else 0xffeed1),Z)
for i in range(8):
 a=R(0,tau);r=R(1.44,2.64);x,y=cos(a)*r,sin(a)*r;p=rt(x,y,ground(x,y))
 for j in range(5):
  t=a+j*1.26;l=R(.38,.83)
  for k in range(1,10):
   u=k/10;v=p+(vec(t)*u+Z*(1.6*u-1.13*u*u))*l
   for sign in [-1,1]:leaf('Herbs',v,t+sign*.99,.54-u*.64,l*(1-u*.75)*.28,l*(1-u*.78)*.061,rgb(0x88ab41)*(.65+.5*u),Z)
for key,items in leaves.items():
 if key=='Herbs' and lod==2:continue
 sheets(key,items[::4] if key=='Herbs' and lod==1 else items)
# Tighten the root spread where the bank falls away.
for key in ['Wood','Herbs']:
 for V,F,C,N in groups[key]:
  rad=np.linalg.norm(V[:,:2],axis=1)
  a=np.clip(1.3-V[:,2],0,1)
  V[:,:2]*=(1-a*np.maximum(0,rad-4.15)/np.maximum(rad,.01)*.95)[:,None]
  V[:,2]-=a*np.maximum(0,rad-4.08)*.139
# Localised scars, burls and dark recessed heartwood. Work in the trunk tangent plane.
def scar(x,y,z,w,h,a=-pi/2,lean=0):
 d=vec(a);u=vec(a+pi/2)
 P=[];F=[];C=[]
 rings=[(1.32,-.27,0x59301c),(1.09,.04,0x936446),(.98,.107,0xb98250),(.84,.076,0x805136),(.68,.018,0x372017),(.54,.009,0x342015),(.02,.001,0x200f09)]
 count=[24,12,7][lod]
 for j,(r,depth,c) in enumerate(rings):
  for k in range(count):
   t=tau*k/count;q=r*(1+.12*sin(3*t)+.056*cos(8*t))
   P.append(rt(x,y,z)+d*(depth+.025*sin(t*5)*r)+u*(w*q*cos(t)+lean*q*sin(t))+Z*h*q*sin(t))
   C.append(rgb(c)*(.91+.17*cos(t*3.1)+.17*sin(t)))
   if j:
    i=len(P)-1;b=i+1 if k<count-1 else i+1-count
    F.extend([(i-count,b-count,b),(i-count,b,i)])
 emit('Wood',P,F,C)
def rock(x,y,z,w,d,h):
 # Weathered layered stone with an offset fracture at the shoulder.
 n=[13,9,4][lod]
 P=[];F=[];C=[]
 for k,(r,dz) in enumerate([(.12,-1.04),(.91,-.78),(1,.28),(.78,.81),(.49,.98),(.001,1.05)]):
  for i in range(n):
   a=tau*i/n
   m=r*(.99+.115*sin(a*3+x)+.07*cos(a*7-y)+R(-.043,.044))
   P.append((x+w*(cos(a)*m+.17*dz),y+d*m*sin(a),z+h*(dz+.1*sin(a*4)*r)))
   color=0x323e47 if k<3 else (0x6c8348 if i%4 and k>3 else 0x889597)
   C.append(rgb(color)*R(.68,1.1))
   if k:
    t=k*n+i;b=k*n+(i+1)%n;F.extend([(t-n,b-n,b),(t-n,b,t)])
 emit('Bank',P,F,C)
def vine(path,n=11,flutes=0):
 g=tube(path,n=n,s=3,texture=.141,shade=R(.83,1.26))
 if flutes:ridges(g,flutes)
seed(383+var)
if var==0:
 scar(-.08,-1,3.18,.285,.64,lean=.24)
 scar(.61,-.98,1.23,.16,.28,lean=-.062)
 # The western prop braids with a second root and spreads into the grass.
 vine([(-4.71,-.33,4.64,.25),(-4.16,-.68,3.68,.18),(-4.16,-.55,2.61,.115),(-4.01,-.58,1.65,.147),(-3.88,-.72,.64,.19),(-3.21,-1.34,.17,.15),(-2.81,-2.25,-.075,.028)],13,3)
 for i in range(6):
  x=R(-4.62,-4.02)
  curtain(rt(x,-.37,4.63),5,R(.88,3.94))
 for j in range(3):
  x=2.68+.18*j
  vine([(x,.05,3.85,.12),(x-.3,-.33,3.01,.083),(x-.38,-.42,1.79,.062),(2.52,-.66,.65,.15),(2.96,-1.26,.21,.105),(3.22,-2.19,-.04,.016)],9)
elif var==1:
 # Slip face of the bank below the oldest low limb.
 for key in ('Bank','Herbs','Wood'):
  for P,F,C,N in groups[key]:
   t=np.clip((-P[:,0]-1.5)/2.64,0,1)
   P[:,2]-=1.07*t*t*np.clip((2.8-P[:,2])*.74,0,1)
 rock(-2.93,.03,-.29,1.33,1.16,1)
 rock(-3.31,-1.16,-.57,1.01,.92,.77)
 rock(-2.77,-2.08,-.47,.64,.77,.58)
 rock(-3.93,.99,-.82,.87,1.31,.88)
 rock(-4.47,-.46,-1,.76,.8,.53)
 rock(-4.33,-1.68,-1.04,.67,.48,.54)
 rock(-4.86,.52,-1.14,.53,.71,.48)
 scar(.01,-.99,2.34,.22,.51,lean=-.14)
 # Old load-bearing brace with knuckled toes reaching below the ledge.
 vine([(-2.8,-.46,3.98,.49),(-2.36,-.45,3.03,.39),(-2.4,-.66,1.84,.31),(-2.7,-.87,.91,.35),(-3.56,-.98,.35,.24),(-4.22,-1.18,-.2,.18),(-4.69,-1.2,-.94,.128),(-4.76,-1.27,-1.61,.037)],17,5)
 vine([(-.49,-.48,2.92,.47),(-1.04,-.77,1.44,.41),(-1.99,-1.24,.77,.33),(-2.65,-1.66,.36,.25),(-3.61,-1.91,.1,.19),(-4.17,-2.09,-.46,.116),(-4.39,-2.32,-1.48,.02)],16,4)
 vine([(-.79,.19,1.74,.38),(-1.97,.22,.91,.33),(-3.08,.62,.65,.29),(-3.75,.72,.34,.233),(-4.52,.79,-.13,.105),(-4.91,.55,-.76,.06),(-5.18,.66,-1.47,.018)],12,3)
 for i in range(12):
  t=i/12;sgn=-1 if i%3 else 1
  vine([(-2.5,-.85+sgn*t,.65,.112),(-3.1,-1.05+sgn*t,.45,.095),(-3.75,-1+sgn*1.23*t,.17,.083),(-4.28,-.82+sgn*1.43*t,-.38,.071),(-4.75+R(-.37,.06),-.74+sgn*1.54*t,-.84,.047),(-4.74+R(-.53,.02),-.92+sgn*1.51*t,-R(1.19,1.65),.008)],7)
 for i in range(7):curtain(rt(-3.25-R(0,.45),-.39,3.88),5,R(1.2,3.06))
else:
 # Tilted secondary trunk, looped struts and a vaulted root arcade.
 vine([(-3.41,-.33,-.24,.87),(-3.38,-.4,.61,.77),(-3.11,-.42,1.86,.61),(-2.71,-.24,3.17,.67),(-2.17,-.07,4.14,.65),(-1.86,.49,5.68,.5),(-2.19,1.32,7.17,.34)],19,8)
 vine([(-3.95,-1.22,-.16,.07),(-3.3,-1,.33,.25),(-3.12,-.74,1.2,.16),(-3.26,-.55,2.4,.28),(-3.78,-.36,3.5,.23)],13,4)
 vine([(-3.14,-.52,1.31,.23),(-2.69,-.78,2.43,.215),(-1.8,-.76,3.23,.31),(-.6,-.85,3.32,.34),(.45,-.44,4.17,.32),(1.6,.29,4.8,.14)],14,4)
 vine([(-.67,-1.36,.07,.27),(-.81,-1.1,1.47,.33),(-.91,-.78,2.32,.26),(-.26,-.97,3.24,.27),(.82,-.67,3.91,.25),(1.41,-.21,4.24,.09)],16,4)
 vine([(1.05,-1.9,-.18,.21),(1.28,-1.32,.98,.33),(1.49,-.98,2.75,.24),(1.27,-.5,3.49,.26),(1.74,.47,4.56,.25),(2.03,1.08,6.43,.14)],16,5)
 for j in range(9):
  a=j*tau/9
  vine([(-3.16,-.49,R(1.5,2.46),.112),(-3.29+.21*cos(a),-.47+.27*sin(a),.78,.171),(-3.3+.58*cos(a),-.5+.72*sin(a),.18,.16),(-3.05+cos(a),-.45+1.48*sin(a),-.13,.04)],9)
 for i in range(13):
  p=rt(-3.35+R(-.45,.32),-.37,3.43)
  if i>6:p=rt(3.01+R(-.24,.14),.04,4.22)
  curtain(p,6,R(1,4.6))
 scar(.37,-1.06,1.98,.31,.79,lean=.1)
 scar(-3.09,-1.116,1.41,.185,.36,lean=.14)
 # Shelf fungi grow in tiers on the wet, older bark.
 for j in range(12):
  p=rt(-3.38+sin(j)*.12,-.72,.72+j*.115)
  r=R(.12,.32)
  tube([(*p,r*.54),(*(p+rt(-.17,-.1,.036)),r),(*(p+rt(-.26,-.21,.02)),r*.54)],'Herbs',10,2,color=0xd88333,close=True)
  if lod==2:continue
  V,F,C,N=groups['Herbs'][-1];V[:,2]=p[2]+(V[:,2]-p[2])*.21

if var==2:
 for x,y,z,w in [(-3.08,-.44,3.6,.32),(1.31,-.98,3.18,.25),(-.55,-.83,2.86,.36)]:
  for j in range(3):
   path=[]
   for t in np.linspace(0,1,12):
    a=6*t+j*2.094+sin(t*5)*.51
    path.append((x+w*cos(a),y+w*sin(a),t*z,.024+.049*sqrt(1-t)))
   vine(path,7)
if var==1:
 # Counterweight to the old bough, descending from the outer crook.
 vine([(-1.04,-.31,3.79,.41),(-1.37,-.73,3.12,.224),(-1.4,-.74,2.35,.164),(-1.56,-.92,1.44,.22),(-2.03,-1.18,.64,.28),(-2.44,-1.4,.32,.13)],13,4)
seed(4161+var)
# Radial buttresses, small off-shoots, twining roots and occasional deadwood.
if var==0:
 for j in range(8):
  a=j*tau/8+.12
  u=vec(a);t=vec(a+pi*.5)
  path=[(u*.66+t*.26,3.2,.21),(u*.97+t*.13,2.36,.29),(u*1.28-t*.07,1.42,.33),(u*1.71+t*.23,.63,.34),(u*2.46+t*.55,.27,.23),(u*3.19+t*.43,.16,.13),(u*4.23+t*.73,-.11,.025)]
  vine([(*xy[:2],z,r) for xy,z,r in path],14,2)
 vine([(4.3,.15,4.66,.28),(3.91,.02,3.95,.29),(3.71,.22,2.88,.23),(3.26,.08,2.01,.19),(2.96,-.55,1.44,.17),(2.6,-.73,.45,.28),(1.66,-1.24,.03,.135)],15,4)
 vine([(-1.7,-.38,4.18,.27),(-2.47,-.77,3.55,.29),(-3.26,-.51,3.29,.22),(-3.78,-.44,2.19,.166),(-3.71,-.67,1.13,.18),(-3.31,-.77,.31,.26),(-2.97,-1.51,-.085,.046)],14,3)
elif var==1:
 for x,y,z,sgn in [(-5.33,-.71,3.53,-1),(-7.55,-.48,3.83,1),(2.73,.05,4,-1)]:
  base=rt(x,y,z)
  elbow=base+rt(-.72,sgn*.37,-.36)
  fork=elbow+rt(-.64,sgn*1.13,.31)
  tip=fork+rt(-.67,sgn*.28,.49)
  vine([(*base,.158),(*elbow,.115),(*fork,.087),(*tip,.032),(*(tip+rt(-.3,sgn*.36,-.08)),.012)],10)
  vine([(*elbow,.074),(*(elbow+rt(-.61,sgn*.76,-.32)),.053),(*(elbow+rt(-1,sgn*.95,-.74)),.021)],9)
  vine([(*fork,.044),(*(fork+rt(.03,sgn*.33,.53)),.025),(*(fork+rt(-.14,sgn*.42,.76)),.012)],8)
 for j in range(17):
  y=R(-1.83,.19);x=R(-3.19,-2.79)
  vine([(x,y,.54,.064),(x-.56,y-.06,.33,.056),(x-.91,y+.14,.12,.033),(x-1.28,y+.18,-.55,.029),(x-1.67,y+.23,-1.32,.024),(x-1.91,y+.19,-R(1.44,1.81),.003)],7)
else:
 # Sinuous hanging lianas and small alternating climbing leaves.
 foliage=[]
 leaves['Herbs']=foliage
 for i,(start,end,depth) in enumerate([((-5.2,-.8,3.76),(-2.71,-.24,3.17),1.46),((5.62,.25,6.44),(3.13,.05,4.18),2.25),((-6.54,2.34,8.77),(-3.1,-.12,3.42),2.21),((1.23,-6.28,6.54),(.47,-3.62,6.4),3.24),((-3.89,-1.23,12.23),(-1.2,.14,8.98),1.77),((5.49,1.15,10.06),(3.88,-.02,5.55),1.83)]):
  for offset in [0,.19]:
   path=[]
   for t in np.linspace(0,1,19):
    pos=np.array(start)*(1-t)+np.array(end)*t-Z*(depth+offset)*sin(pi*t)+vec(t*16)*sin(pi*t)*(.12+offset)
    path.append((*pos,.043-offset*.12))
    if not lod and not offset:
     for sign in [-1,1]:
      a=R(-1.9,-1.19)+sign*R(.59,1.43)
      leaf('Herbs',pos,a,R(-1.24,-.17),R(.19,.45),R(.06,.112),rgb(pick([0x739634,0x50863a,0x89933c])),unit(Z+vec(a)))
   tube(path,'Air',6,1,color=0x515328)
 if foliage:sheets('Ivy',foliage)
# Fit the ceremonial sash to the fluted stem.
P=np.vstack([t[0] for t in groups['Wood']])
P=P[(P[:,2]>1.53)&(P[:,2]<2.28)&(np.linalg.norm(P[:,:2],axis=1)<1.62)]
Rho=np.linalg.norm(P[:,:2],axis=1)
Theta=np.arctan2(P[:,1],P[:,0])
def fit(t):
 return max(1.08,np.max(Rho-2.92*(1-np.cos(Theta-t))))+.054
# Vermilion brocade offering with brass borders, organised as an optional separate part.
def silk():
 if lod:
  count=14 if lod==2 else 31
  P=[];F=[];C=[]
  for i in range(count+1):
   t=tau*i/count;r=fit(t)+.091
   for k in range(2):
    P.append((r*cos(t),r*sin(t),1.75+k*.33+.15*cos(t+1)))
    C.append(rgb(0xb12112 if k==0 else 0xef4621))
   if i:F.extend([(2*i-2,2*i,2*i+1),(2*i-2,2*i+1,2*i-1)])
  emit('Silk',P,F,C)
  for i in (-1,1):
   tube([(.42,-1.51,1.94,.11),(.38+.26*i,-1.9,1.41,.103),(.41+.4*i,-2.52,.8,.084)],'Silk',5,1,color=0xd82a14)
  return
 for side in range(2):
  V=[];F=[];C=[]
  for j in range(101):
   t=tau*j/100
   for k in range(6):
    h=k/5
    r=fit(t)+.011*sin(h*12+t*5)+side*.035
    x,y=r*cos(t),r*sin(t)
    z=1.75+h*(.33-side*.19)+.164*cos(t+1)+side*.23*sin(t-.39)+.014*cos(t*5)
    V.append((x,y,z));C.append(rgb(0xfeae32 if k in [0,5] else 0xc42413)*(.86+.1*sin(t*8+h)))
    if j and k:
     i=j*6+k;F.extend([(i-7,i-1,i),(i-7,i,i-6)])
  emit('Silk',V,F,C)
 d=fit(-1.24)
 for i in range(3):
  V=[];F=[];C=[]
  for j in range(21):
   t=j/20
   for k in range(4):
    a=k/3-.5
    V.append((.324*d+(i-1)*t*.43+.164*a+.05*sin(6*t+.5*i),-.986*d-.35*t-.74*t*t+.043*cos(t*9+i)+a*.04,1.98-t*(1.03+.18*i)+.07*a))
    C.append(rgb(0xf3b344 if j in [17,19] else 0xc62614)*(.8+.19*cos(t*12+a+i)))
    if j and k:
     l=j*4+k;F.extend([(l-5,l-1,l),(l-5,l,l-4)])
  emit('Silk',V,F,C)
 x=.324*d;y=-.975*d
 tube([(x-.13,y,1.86,.083),(x,y-.083,1.9,.14),(x+.13,y,1.92,.078)],'Silk',12,4,color=0xb92117,close=True)
 tube([(x,y-.14,1.91,.117),(x,y-.21,1.91,.117),(x,y-.24,1.91,.086)],'Silk',18,1,color=0xffac32,close=True)
 tube([(x,y-.22,1.91,.065),(x,y-.255,1.91,.045)],'Silk',8,1,color=0x5e3016,close=True)
if not var:silk()
# A connected root flare, thickening the old village tree below the division.
if var==0:
 for key in groups:
  for v,f,c,n in groups[key]:
   x,y,z=v.T;rad=np.hypot(x,y)
   bump=np.clip((3.4-rad)/1.96,0,1)*np.clip((5.8-z)/2.32,0,1)
   v[:,:2]*=(1+bump*.295)[:,None]
   # Vary the inclination of secondary props near the ground.
   t=np.clip((rad-2.81)*.91,0,1)*np.clip((4.1-z)*.35,0,1)
   v[:,0]+=t*(.36*np.sin(y*1.4+z*.74)-x*.094)
# Bake ambient contact into vertex colours. No ornamental base is included.
for key in ('Wood','Herbs','Bank','Air'):
 for v,f,c,n in groups[key]:
  if key=='Wood' and np.min(v[:,2])<.2:
   s0=np.clip((.36-v[:,2])/.43,0,1)
   v[:,2]=v[:,2]*(1-s0)+np.maximum(v[:,2],-.075)*s0 if var!=1 else v[:,2]
  z=v[:,2]
  occ=np.clip(z*1.52+.1,0,1)
  c[:]=c*(.61+.39*occ[:,None])
  if key=='Wood':
   pat=np.sin(v[:,0]*5.2+np.sin(v[:,1]*4))+np.sin(z*6.2+v[:,1]*5.7)
   mask=np.clip((pat*.29+np.maximum(0,n[:,2])*.62+np.exp(-np.maximum(0,z)*.94)*.65-.39)*1.4,0,.8)
   c[:]=c*(1-mask[:,None])+rgb(0x657234)*mask[:,None]

# Pack glTF, keeping independent primitives for the inspection controls.
g=dict(asset=dict(version='2.0',generator='Lac Viet / Ficus V8' if not lod else 'Lac Viet / Ficus 06'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
def leaf_tile():
 from scipy.ndimage import gaussian_filter
 from PIL import Image
 import io
 # Four leaf charts at twice V7's resolution; the UV layout is unchanged.
 yy,xx=np.mgrid[0:512,0:256]/2.
 u=(xx-4)/59.5-1;v=(yy-4)/247
 rng2=np.random.default_rng(739)
 tex=np.full((1024,1024),247,np.uint8)
 for i in range(4):
  x=u+.013*np.sin(v*8+i)+.006*np.sin(v*20+i)
  edge=abs(x)
  t=np.clip(v,0,1)
  main=.014+.038*(1-t)**1.4
  fade=np.clip(t*25.,0,1)*np.clip((1.02-t)*9,0,1)
  centre=np.exp(-(x/main)**2)
  flanks=np.exp(-((edge-main*.93)/(.010+main*.28))**2)
  fields=gaussian_filter(rng2.standard_normal((512,256)),(14,6));fields/=max(.001,fields.std())
  fine=gaussian_filter(rng2.standard_normal((512,256)),(.43,.52))
  shade=237+fade*(centre*19-flanks*18)+fields*3.6+fine*2.2-3.7*edge*edge
  # Curved secondary veins originate on different sides of the midrib.
  for side in (-1,1):
   k=np.clip(x*side,0,1)
   for r in range(1,11):
    y=.055+r*.082+(.009 if side>0 else 0.)+.005*np.sin(i+r)
    z=y+(.148+.095*(1-y))*k+.045*k*k
    vdiff=v-z
    along=(1-.57*k)*np.clip(k*18,0,1)*np.clip((1-k)*18,0,1)
    shade+=along*(22*np.exp(-(vdiff/(.0055-.0019*k))**2)-18*np.exp(-((vdiff+.0062)/.0034)**2))
    for offset,tilt in ((.018,.012),(-.020,-.014)):
     branch=v-z-offset-tilt*k
     shade+=along*4.5*np.exp(-(branch/.0025)**2)
  tex[:512,i*256:(i+1)*256]=np.rint(np.clip(shade,0,255)).astype('u1')
 out=io.BytesIO();Image.fromarray(tex).save(out,format='PNG',optimize=True);return out.getvalue()
def attach_tile(name,tile):
 while len(data)%4:data.append(0)
 view=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(tile)));data.extend(tile)
 i=len(g.setdefault('images',[]));g['images'].append(dict(name=name,bufferView=view,mimeType='image/png'))
 t=len(g.setdefault('textures',[]));g['textures'].append(dict(source=i));return t
triangles=0
for name,pieces in groups.items():
 if not pieces:continue
 textured=not lod and name=='Wood'
 if textured:
  P,F,C,N,UV=zip(*(wood_chart(*item) for item in pieces))
 else:P,F,C,N=zip(*pieces)
 i=len(g['nodes']);g['scenes'][0]['nodes'].append(i)
 g['nodes'].append(dict(mesh=i,name=name))
 offsets=np.cumsum([0]+list(map(len,P)))
 f=np.concatenate([x+o for x,o in zip(F,offsets)]).ravel()
 pos=np.vstack(P)[:,[0,2,1]];pos[:,2]*=-1
 # All layers of a variant use the same smooth, height-dependent deformation.
 sy=np.clip(pos[:,1]/5,0,1);bend=sy*sy*(3-2*sy)
 if var==1:
  pos[:,0]=pos[:,0]*(1+.1*bend)-bend*1.9+.8*np.clip(pos[:,1]-5,0,7)/7
  pos[:,1]*=.85
  pos[:,2]*=1-.13*bend
 if var==2:
  pos[:,0]*=1-.10*bend;pos[:,2]*=1-.10*bend;pos[:,1]*=1.11
 col=np.vstack(C)
 nor=np.vstack(N)[:,[0,2,1]];nor[:,2]*=-1
 if var:
  sy=np.clip(np.vstack(P)[:,2]/5,0,1)
  slope=6*sy*(1-sy)/5
  if var==1:
   nor[:,0]/=1+.1*bend;nor[:,2]/=1-.13*bend
   nor[:,1]=(nor[:,1]-nor[:,0]*slope*(np.vstack(P)[:,0]*.1-1.9)+nor[:,2]*slope*.13*np.vstack(P)[:,1])/.85
  else:
   nor[:,0]/=1-.10*bend;nor[:,2]/=1-.10*bend
   nor[:,1]=(nor[:,1]+.10*slope*(np.vstack(P)[:,0]*nor[:,0]-np.vstack(P)[:,1]*nor[:,2]))/1.11
 nor[np.linalg.norm(nor,axis=1)<.01]=[0,1,0]
 if name=='Leaves':
  col*=np.clip(.86+pos[:,1:2]*.017,.72,1.1)
 colors=np.clip(np.rint((np.clip(col/255,0,1)**2.2)*255),0,255)
 attrs=dict(POSITION=acc(pos,'<f4','VEC3',5126,bounds=True),NORMAL=acc(norm(nor),'<f4','VEC3',5126),COLOR_0=acc(np.column_stack((colors,np.full(len(colors),255))),'u1','VEC4',5121,True))
 index=acc(f,'<u4','SCALAR',5125) if len(pos)>65535 else acc(f,'<u2','SCALAR',5123)
 g['materials'].append(dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.89)))
 if textured:
  attrs['TEXCOORD_0']=acc(np.vstack(UV),'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']=dict(index=attach_tile('Ficus bark',bark_tile()))
 if name=='Leaves' and not lod:
  texuv=np.vstack([leafUV.get(id(v),np.tile([.5,.75],(len(v),1))) for v in P])
  attrs['TEXCOORD_0']=acc(texuv,'<f4','VEC2',5126)
  g['materials'][-1]['pbrMetallicRoughness']['baseColorTexture']=dict(index=attach_tile('Gân và mặt lá đa V8',leaf_tile()))
  g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.81
 if name=='Bank':
  g['materials'][-1]['pbrMetallicRoughness']['roughnessFactor']=.81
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
