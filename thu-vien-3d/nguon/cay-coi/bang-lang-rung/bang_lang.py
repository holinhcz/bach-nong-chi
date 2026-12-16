"""Bằng lăng rừng V1. Z up, metres. python bang_lang.py SHAPE LOD (both 0..2)."""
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
 if name=='Trunk':
  w*=1+.16*np.exp(-t*2.8)*np.cos(a*8-.6*t)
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
 [[(0,0,-.12,.38),(.01,0,.12,.31),(.046,.03,.54,.232),(.10,.05,1.34,.206),
   (.034,.01,2.35,.188),(-.085,.05,3.02,.17),(.03,.15,3.72,.143),(.21,.09,4.47,.119),
   (.17,-.02,5.16,.091),(-.03,.07,5.95,.057),(.09,.1,6.7,.031)]],
 [[(0,0,-.14,.43),(-.03,0,.14,.35),(-.08,-.015,.62,.285),(-.05,.02,1.18,.26),
   (-.20,.07,1.63,.20),(-.49,.14,2.15,.167),(-.79,.1,2.97,.143),(-1.04,.22,3.7,.112),
   (-1.52,.18,4.49,.083),(-1.6,.19,5.22,.041)],
  [(-.06,.02,1.09,.216),(.26,-.1,1.57,.176),(.63,-.23,1.98,.155),(1.04,-.38,2.71,.128),
   (1.21,-.38,3.40,.108),(1.54,-.27,4.07,.081),(1.63,-.08,4.95,.045)]],
 [[(0,0,-.12,.41),(.03,0,.14,.32),(.16,.015,.61,.249),(.45,.09,1.27,.229),
   (1.02,.12,1.99,.202),(1.41,.06,2.37,.186),(1.54,.03,2.97,.16),(1.92,.16,3.44,.129),
   (2.43,.24,4.06,.108),(2.55,.24,4.8,.071),(2.9,.18,5.43,.037)],
  [(1.36,.06,2.32,.141),(1.14,-.06,2.87,.12),(.76,-.17,3.35,.102),
   (.28,-.17,3.68,.078),(-.13,-.04,4.29,.055),(-.36,.12,4.89,.029)]]
][var]
# (leader, node, x, y, z, spread) – hand-placed volumes, with light wells between them.
crowns=[
 [(0,4,-1.96,-.46,3.78,.83),(0,5,1.77,.38,4.13,1),(0,5,-.48,1.86,4.64,.95),
  (0,6,.71,-1.62,4.82,.93),(0,6,-1.72,.72,5.05,1.01),(0,7,-1.47,-1.16,5.45,1.06),
  (0,7,1.78,-.69,5.75,.84),(0,7,1.11,1.45,5.65,.97),(0,8,-.75,1.42,6.18,.9),
  (0,8,.08,-1.19,6.35,.99),(0,9,1.04,.51,6.92,.94),(0,9,-1.17,-.24,6.82,.86),
  (0,10,.04,.05,7.62,.81)],
 [(0,5,-2.77,-.89,3.28,1.02),(0,6,-1.05,2.07,3.87,1.05),(0,6,-2.86,1.03,4.21,.97),
  (0,7,-1.32,-1.82,4.34,1.08),(0,7,-.37,.42,5.06,1.04),(0,8,-2.67,-.28,5.12,.88),
  (0,8,-1.57,1.21,5.61,.96),(0,9,-1.21,-.45,6.15,1),
  (1,2,2.68,.73,3.31,.94),(1,3,1.8,-1.87,3.96,1.04),(1,3,.34,1.81,4.41,1.06),
  (1,4,2.98,-.49,4.61,.98),(1,4,.24,-1.38,4.93,.87),(1,5,1.98,1.13,5.17,1.02),
  (1,6,1.48,-.19,5.84,1.05),(1,5,.44,.29,5.72,.8)],
 [(0,5,3.55,-.76,3.03,.88),(0,6,2.53,1.8,3.72,.98),(0,6,1.06,-1.63,3.85,.88),
  (0,7,3.92,.67,4.25,1.04),(0,7,2.66,-1.37,4.55,.97),(0,8,1.31,1.38,4.84,.91),
  (0,8,1.58,-.66,5.16,.88),(0,9,3.88,-.39,5.41,.81),(0,9,2.86,1.07,5.8,.98),
  (0,10,2.49,-.21,6.32,.89),(1,2,-1.41,-.51,3.99,.94),(1,3,-.68,1.47,4.62,.91),
  (1,4,-.38,-1.22,4.83,.9),(1,5,.07,.16,5.57,.89)]
][var]

def frame():
 for leader in trunks:
  p=np.array(leader)
  limb('Trunk',p[:,:3],p[:,3],25,0xcbb193)
 for i in range(8):
  a=i*tau/8+R(-.18,.18)
  d=vec(a);s=vec(a+pi/2)
  l=R(.78,1.4)*(1.24 if var==2 and d[0]<0 else 1)
  k=R(-.21,.21)
  P=[pt(.05,0,.43),d*.23+Z*.23,d*.41+s*k*.35+Z*.121,d*.61*l+s*k+Z*.044,d*l+s*k*1.2-Z*.068]
  limb('Roots',P,[.135,.143,.094,.054,.012],12)
  if lod<2:
   limb('Roots',[P[2],P[2]+vec(a+.56)*.2-Z*.082,P[2]+vec(a+.69)*.49-Z*.155],[.068,.046,.009],8)
 for j,(leader,idx,x,y,z,size) in enumerate(crowns):
  A=np.array(trunks[leader][idx][:3]);B=pt(x,y,z)
  a=np.arctan2(y-A[1],x-A[0])
  side=vec(a+pi/2);bend=R(-.36,.36)
  path=[A]
  for f in [.16,.31,.52,.69,.83,1]:
   path.append(A+(B-A)*f+side*(bend*sin(f*pi)+R(-.07,.07))+Z*R(-.125,.09))
  w=min(trunks[leader][idx][3]*.77,np.linalg.norm(B-A)*.036+.022)
  limb('Boughs',path,w*np.array([1.26,.99,.85,.72,.58,.4,.26]),13)
  for k in range(8):
   angle=a+k*2.39996+R(-.32,.32)
   length=(.29 if k==7 else R(.58,1.04))*size
   b=path[3+k%4]
   p=B+vec(angle)*length+Z*(.56 if k==7 else R(-.36,.39))*size
   m=b+(p-b)*.43+Z*R(-.22,.02)+vec(angle+.96)*.104
   h=(m+p)/2+vec(angle-.7)*.095
   limb('Boughs',[b,m,h,p],[.026,.018,.013,.007],7,0xae8965)
   tuft([m,h,p],angle,size,10000*var+100*j+k)

def basis(d):
 u=unit(np.cross(d,Z if abs(d[2])<.94 else pt(0,1,0)))
 return u,np.cross(d,u)

def blade(p,a,tilt,L,c,twist):
 d=vec(a)*cos(tilt)+Z*sin(tilt)
 side=vec(a+pi/2)
 up=np.cross(d,side)
 side=side*cos(twist)+up*sin(twist)
 up=np.cross(d,side)
 if lod==1:
  V=[p,p+.44*L*d+.218*L*side,p+L*d,p+.44*L*d-.218*L*side]
  emit('Leaves',V,[[0,3,2],[0,2,1]],c,np.tile(up,(4,1)),[[.75,.01],[.987,.21],[.75,.49],[.513,.21]])
  return
 v=[];uv=[];colors=[]
 for t,f in [(0,.038),(.18,.75),(.43,1),(.72,.83),(.95,.23),(1,.011)]:
  for j in [-1,0,1]:
   v.append(p+L*(d*t+side*(.204*f*j)+up*(.30*t*(.86-t)+.038*f*abs(j)+.034*t*j)))
   uv.append([.75+.231*j*f,.012+.477*t])
   colors.append(c*(.88+.19*t+.066*(j==0)))
 emit('Leaves',v,grid(6,3)[:,[0,2,1]],colors,UV=uv)

def card(name,p,d,side,c,rect):
 x,y,w,h=rect
 emit(name,[p-side,p+side,p+d-side,p+d+side],[[0,1,2],[2,1,3]],c,
      np.tile(unit(Z*.85+unit(d)),(4,1)),[[x,y+h],[x+w,y+h],[x,y],[x+w,y]])

def bud(p,d,r,c):
 u,v=basis(d)
 eq=[p+r*(u*cos(t)+v*sin(t)) for t in np.arange(6)*pi/3]
 f=[[i,(i+1)%6,6] for i in range(6)]+[[(i+1)%6,i,7] for i in range(6)]
 emit('Blossoms',eq+[p+d*r*1.38,p-d*r],f,[c]*6+[c*1.21,c*.65])

def flower(p,d,r,col,phase):
 u,v=basis(d)
 if lod:
  card('Blossoms',p-r*v,2*r*v,r*u,col,(.513,.762,.224,.223))
  return
 # Six fan-shaped petals with folded rims, pale edges and a darker throat.
 V=[];C=[];F=[]
 for j in range(6):
  a=j*pi/3+phase
  e=u*cos(a)+v*sin(a)
  s=v*cos(a)-u*sin(a)
  m=len(V)
  for row,t,w in [(0,.035,.035),(1,.62,.366),(2,1,.47)]:
   for k in range(6):
    x=k*.4-1
    curl=.103*sin(4.2*k+j)+.082*x*x
    V.append(p+r*(e*t*(1-.235*x*x+.044*cos(k*5+j))+s*x*w+d*t*(.07+.21*t+curl+.161*sin(j*4))))
    C.append(col*([.54,.96,1.09][row]+.058*cos(k*3+j))+row*rgb(0x090700))
  F.extend(grid(3,6)[:,[0,2,1]]+m)
 emit('Blossoms',V,F,C)
 bud(p+d*r*.19,d,r*.235,rgb(0xffc437))
 for j in range(4):
  a=j*pi/2+phase
  bud(p+d*r*.4+(u*cos(a)+v*sin(a))*r*.151,d,r*.078,rgb(0xffe777))

def panicle(p,a,rand,tone):
 d=unit(Z+vec(a)*rand(.14,.84))
 L=rand(.34,.51)
 u,v=basis(d)
 tint=rgb(tone)*rand(.90,1.075)
 if lod==2:
  for side in [u,v]:
   card('Blossoms',p,d*L,.167*side,tint,(.763,.765,.224,.217))
  return
 stemcol=0x8b7345
 limb('Blossoms',[p,p+.54*L*d,p+L*d],[.0045,.003,.0015],3,stemcol)
 for j in range(16):
  t=.11+j*.056
  b=p+d*(t*L)
  ang=2.4*j+a
  e=u*cos(ang)+v*sin(ang)
  axis=unit(e+d*(.3+t))
  centre=b+axis*rand(.8,1.19)*(.135-.101*t)
  limb('Blossoms',[b,centre],[.0026,.0019],3,stemcol)
  if j<12:
   flower(centre,axis,rand(.045,.062),tint*rand(.90,1.1),ang)
  elif not lod:
   bud(centre,axis,.014-.004*t,rgb(0xb45a92 if j<14 else 0x899644))
 if not lod:bud(p+L*d,d,.012,rgb(0x889c47))

def tuft(path,a,size,key):
 # Sample all growth sites before generating level-specific geometry.
 rand=random.Random(key+337).uniform
 tone=[0xb572e8,0xcc85ef,0x9b5edc,0xe2a4fa,0xc571d9][int(rand(0,5))]
 green=[0x579237,0x599835,0x497a2b,0x759d34,0x408344,0x88aa35][int(rand(0,6))]
 tint=rgb(green)*rand(.92,1.18)
 bloom=rand(0,1)<[.74,.82,.76][var]
 for j in range(5):
  b=path[min(2,(j+1)//2)]
  ang=a+2.4*j+rand(-.35,.35)
  mid=b+vec(ang)*rand(.14,.32)*size+Z*rand(-.16,.25)
  tip=mid+vec(ang+rand(-.68,.68))*rand(.13,.26)+Z*rand(.054,.31)
  if lod<2:limb('Twigs',[b,mid,tip],[.009,.006,.003],4,0x86643a)
  if lod==2:
   d=unit(tip-b)*.85
   side=vec(ang+pi/2)*.36
   card('Leaves',b-.069*Z,d,side,tint,(.51,.51,.48,.226))
   if j%2==0:card('Leaves',b-.069*Z,d,unit(np.cross(d,side))*.33,tint,(.51,.51,.48,.226))
  for k in range(3):
   q=mid if k==0 else tip
   theta=ang+rand(-1.3,1.3)+k*2.26
   end=q+vec(theta)*rand(.165,.355)+Z*rand(-.044,.31)
   leafy=random.Random(key*117+37*j+k+489).uniform
   if lod<2:
    limb('Twigs',[q,end],[.004,.0018],3,0x8e8b40)
    c=tint*leafy(.83,1.22)
    for i in range(5):
     az=theta+1.61*i+leafy(-.35,.35)
     start=q+(end-q)*(.14+.211*i)
     for side in [0,pi]:
      blade(start,az+side,leafy(-.83,.57)+i*.064,leafy(.164,.278),c*leafy(.87,1.11),leafy(-.92,.92))
   if bloom and k==2 and j in [1,3,4]:
    if lod==2:
     # Keep the inflorescence connected even when the finer wood is culled.
     axis=unit(end-tip)
     limb('Twigs',[b,tip,end],[.011,.008,.005],3,0x86643a)
     for side in basis(axis):
      card('Leaves',tip-axis*.09,axis*(np.linalg.norm(end-tip)+.16),side*.244,tint,(.51,.51,.48,.226))
    panicle(end,theta,random.Random(key*23+j).uniform,tone)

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
 skin*=1+(.027*grain+.028*noise(44,7)+.019*noise(315,153)-.11*(abs(base-.74)<.063))[:,:,None]
 x=abs(u-.75)*4
 t=v*2
 f=8.1*(t-.095*x-.091*x*x)
 rib=np.exp(-((f-np.rint(f))/.061)**2)
 vein=np.exp(-(x/.021)**2)
 blade=.887+.12*rib+.134*vein+.03*np.sin(tau*f)+.019*grain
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
   g=int(rnd(192,255))
   disk(x+r*cos(a)*.56,y+r*sin(a)*.56,r*.401,(g,g,g))
  disk(x,y,r*.203,(255,239,68))
 florets(.625,.875,.118)
 draw.line([(.875*n,.82*n),(.875*n,.981*n)],fill=(184,171,138),width=3)
 for i in range(14):
  t=i/14
  florets(.875+.064*(1-t)*cos(i*2.4),.958-t*.176,rnd(.024,.035))
 for j in range(7):
  x=.75+(j-3)*.053
  y=.548+abs(j-3)*.021+rnd(0,.033)
  draw.line([(.75*n,.74*n),(x*n,y*n)],fill=(121,112,93),width=2)
  for k in range(12):
   t=k/11
   a=rnd(-.83,.86)+(k%2)*pi-.37
   g=int(rnd(163,255))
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
g=dict(asset=dict(version='2.0',generator='Bach Nong Chi / Bang lang rung V1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],bufferViews=[],accessors=[])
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
g['buffers']=[dict(byteLength=len(data))]
head=json.dumps(g,separators=(',',':')).encode()
head+=b' '*(-len(head)%4)
glb=struct.pack('<4s4I',b'glTF',2,len(head)+len(data)+28,len(head),0x4e4f534a)+head+struct.pack('<2I',len(data),0x004e4942)+data
(target/(stem+('' if lod==0 else '-lod'+str(lod))+'.glb')).write_bytes(glb)
print('triangles',triangles,'size',len(glb))
