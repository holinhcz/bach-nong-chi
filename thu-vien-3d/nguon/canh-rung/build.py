"""Fallen forest branches. Construct in cm, place on a support plane and export in metres."""
import numpy as np
from numpy import sin,cos,pi,exp,stack
from pathlib import Path
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter as smooth
from scipy.spatial import ConvexHull,cKDTree
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation
from atlas import bake
import sys,struct,json
ROOT=Path(__file__).resolve().parents[2]
keys=['moi-gay','kho-cong','chac-nhanh','muc-reu','cum-vun']
names=['Cành mới gãy','Cành khô cong','Cành chạc nhiều nhánh','Cành mục bám rêu','Cụm cành vụn']
def unit(v):
 return v/np.maximum(1e-12,np.linalg.norm(v,axis=-1,keepdims=True))
def lin(code):return (np.array(list(bytes.fromhex(code)))/255.)**2.2
def grid(n,m):
 k=np.arange(n*m).reshape(n,m)[:-1,:-1].ravel()
 return np.concatenate([stack([k,k+m,k+1],1),stack([k+1,k+m,k+m+1],1)])
def uv(tile,a,b):
 a,b=np.broadcast_arrays(a,b)
 return np.stack([(tile%2+.022+.956*a)/2,(tile//2+.022+.956*b)/2],-1)
def frames(t):
 a=unit(np.cross([0,0,1.],t[0]))
 if np.linalg.norm(a)<.95:a=unit(np.cross(t[0],[1.,0,0]))
 aa=[]
 for v in t:
  a=unit(a-np.dot(a,v)*v);aa.append(a)
 return np.array(aa),np.cross(t,aa)
def scene(mode):
 rng=np.random.default_rng(5174+mode*37);u=rng.uniform;pick=rng.choice
 parts={};pile=[];pieces=[]
 fresh=mode==0;rot=mode==3
 bark=['9b7653','ba9a79','a3927d','95684d','a78567'][mode]
 wood=['f5d496','c7a478','bc9766','9a5931','e0bf92'][mode]
 def add(name,p,st,c,f=None):
  if f is None:f=grid(*p.shape[:2])[:,::-1]
  c=np.clip(np.broadcast_to(c,p.shape).reshape(-1,3),.002,1)
  pieces.append((name,p.reshape(-1,3),st.reshape(-1,2),c,f))
 def thin(p,r,c,name='Dam',sides=6,tile=2):
  t=unit(np.gradient(p,axis=0));a,b=frames(t)
  ang=np.linspace(0,2*pi,sides+1)
  q=p[:,None,:]+r[:,None,None]*(a[:,None,:]*cos(ang)[None,:,None]+b[:,None,:]*sin(ang)[None,:,None])
  uvw=uv(tile,np.linspace(.17,.31,len(ang))[None,:],np.linspace(.1,.7,len(p))[:,None])
  cap=np.array([[0,i+1,i] for i in range(1,sides-1)])
  f=np.concatenate([grid(*q.shape[:2])[:,::-1],cap,cap[:,::-1]+(len(p)-1)*(sides+1)])
  add(name,q,uvw,c,f)
 def disk(at,n,w,h,col,name):
  a,b=frames(n[None,:]);a=a[0];b=b[0]
  v,t=np.meshgrid(np.linspace(0,2*pi,13),np.linspace(.01,pi-.01,7))
  q=at+w*sin(t)[:,:,None]*(cos(v)[:,:,None]*a+.79*sin(v)[:,:,None]*b)-n*h*cos(t)[:,:,None]
  add(name,q,uv(2,.17+.21*v/pi,.11+.6*t/pi),col)
 def growth(q,pos,axis,r):
  # Tiny tufts follow the actual surface. The bases sink into the bark.
  for _ in range(69):
   i=rng.integers(3,len(q)-3);j=rng.integers(1,q.shape[1]//2)
   if sin(i*.16+j*.27)<-.35:continue
   for _ in range(rng.integers(9,26)):
    x=int(np.clip(i+rng.normal(0,2.2),1,len(q)-2));z=int(np.clip(j+rng.normal(0,2.5),0,q.shape[1]-2))
    n=unit(q[x,z]-pos[x]);a=unit(np.cross(n,axis[x]));v=axis[x];p=q[x,z]-.038*n
    size=u(.11,.46);c=lin(pick(['566426','818b34','5c721f','85832f','364f15','989641']))
    disk(p,n,size,size*.6,c*.71,'Reu')
    for th in u(0,2*pi,5):
     d=v*cos(th)+a*sin(th);w=np.cross(n,d)*size*.21
     tip=p+size*(n*u(.9,1.97)+d*u(.52,1.34));mid=p*.54+tip*.46+.16*size*n
     leaf=stack([p,mid+w,mid-w,tip])
     add('Reu',leaf,uv(2,np.array([.4,.43,.38,.41]),np.array([.4,.45,.45,.51])),c*np.array([.41,.83,.93,1.47])[:,None],np.array([[0,2,1],[1,2,3]]))
  for ix,jx,scale in [(.27,.40,.98),(.32,.405,.69),(.66,.47,1.11),(.72,.47,.83),(.7,.43,.56)]:
   i=int(ix*(len(q)-1));j=int(jx*(q.shape[1]-1));p=q[i,j]
   side=unit(np.cross(axis[i],[0,0,1.]))
   v,t=np.meshgrid(np.linspace(-1.35,1.35,31),np.linspace(.07,1,12))
   w=1.39*t*scale*(1+.059*sin(v*8)+.027*sin(v*19))
   shell=p-.35*side+w[:,:,None]*(1.55*sin(v)[:,:,None]*axis[i]+1.7*cos(v)[:,:,None]*side)+np.array([0,0,1])*(.24*sin(t*pi)+.08*cos(v*2.4)+t*.39)[:,:,None]
   color=(.65+.32*sin(29*t)+.14*cos(t*43+v))[:,:,None]*lin('d48c4c')
   color[-1]=lin('ffe2af')
   add('Nam',shell,uv(2,.5+.35*v,t*.61),color)
   back=shell.copy();back[:,:,2]-=.11*(1.02-t)
   add('Nam',back,uv(2,.5+.35*v,t*.61),lin('e4be89'),grid(*w.shape))
 def limb(points,r0,r1,*,tier=0,fracture=False,tip=False,peel=0,joints=(),moss=False,style=None):
  pts=np.array(points,'d');span=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
  L=span[-1];count=[108,46,26,14][tier];sides=[54,25,14,9][tier]
  if mode==4:count=int(count*.66);sides=max(7,int(sides*.68))
  t=np.linspace(0,1,count);p=CubicSpline(span/L,pts,bc_type='natural')(t)
  p+=smooth(rng.normal(size=p.shape),(1.8,0))*r0*.063*sin(pi*t)[:,None]
  T=unit(np.gradient(p,axis=0));A,B=frames(T)
  angle=np.linspace(0,2*pi,sides+1)[None,:]
  v=angle+.12*sin(6*t[:,None]+u(0,6))+.035*sin(17*t[:,None]+angle*3)
  dirs=cos(v)[:,:,None]*A[:,None,:]+sin(v)[:,:,None]*B[:,None,:]
  r=r1+(r0-r1)*(1-t)**1.06
  r*=1+.04*sin(12*t+u(0,6))+.018*sin(34*t)+.063*exp(-(t/.08)**2)
  local=np.random.default_rng(7214+int(abs(pts[0,0])*71+L*184))
  # Slight changes of direction and diameter at internodes, tapering towards buds.
  for loc in np.arange(.13,.96,.145 if tier<2 else .254):
   r*=1+local.uniform(.046,.116)*exp(-((t-loc)/.018)**2)
  if tier>=1:
   deviation=local.normal(0,1,(6,3));deviation[[0,-1]]=0
   p+=CubicSpline(np.linspace(0,1,6),deviation,bc_type='natural')(t)*min(.54,L*.019)
   T=unit(np.gradient(p,axis=0));A,B=frames(T)
   dirs=cos(v)[:,:,None]*A[:,None,:]+sin(v)[:,:,None]*B[:,None,:]
  if tier:r*=1+.105*exp(-(t/.115)**2)-.27*exp(-(t/.05)**2)
  for a in joints:r*=1+.13*exp(-((t-a)/.045)**2)
  ridges=smooth(rng.normal(size=(count,sides)),(3,.52),mode=('reflect','wrap'))
  ridges=np.c_[ridges,ridges[:,0]]
  k=(.16 if rot else .082 if not fresh else .054)
  shape=1+.038*sin(3*v+2*t[:,None])+.031*cos(v*7+.7*sin(t*17)[:,None])+k*(ridges*2+.22*sin(17*v+4*t[:,None]))
  if rot:shape-=.16*np.maximum(0,sin(t[:,None]*17+2*v))**4
  q=p[:,None,:]+dirs*(shape*r[:,None])[:,:,None]
  torn=[]
  for end,sgn in [(0,-1),(-1,1)]:
   jitter=smooth(rng.normal(size=sides),.71,mode='wrap')
   jitter=np.r_[jitter,jitter[0]]
   sharp=fracture and end==0
   offset=(.48 if sharp else .24 if rot else .14)*(jitter+sin(angle[0]+.64))
   if sharp:offset+=.59*exp(-((angle[0]-1.86)/.47)**2)
   if tip and end:offset*=.11
   fade=np.clip(1-(t if not end else 1-t)*L/(3*r[end]),0,1)**2
   q+=sgn*T[end]*r[end]*offset[None,:,None]*fade[:,None,None]
   torn.append(offset)
  q[:,-1]=q[:,0]
  s=t[:,None]
  stripe=(.83+.18*sin(angle*3+1.1)+.11*cos(17*t[:,None]-angle*2)+.23*ridges)
  col=lin(style or bark)*stripe[:,:,None]*u(.88,1.22)
  if fresh:col*=1.32
  if rot:col*=.96
  tile=1 if fresh or tier>1 else 0
  extent=min(.95,2*pi*r0/L*u(.81,1.28));off=u(.01,1-extent)
  st=uv(tile,off+extent*angle/(2*pi)+.013*sin(s*6),s*.966+.015)
  add('Vo',q,st,col)
  for ind,(end,sgn) in enumerate([(0,-1),(-1,1)]):
   axis=T[end]*sgn;rad=r[end];sharp=fracture and not end
   levels=np.array([1,.90,.84,.75,.62,.51,.39,.25,.13,.045])
   if tier>1:levels=np.array([1,.79,.48,.14])
   base=q[end];origin=p[end]
   a=levels[:,None]
   P=origin+a[:,:,None]*(base-origin)
   split=(.42 if sharp else .21 if rot else .093)
   P+=axis*(rad*split*(rng.normal(size=P.shape[:2])*.38-.31)*sin(pi*a))[:,:,None]
   P[:,-1]=P[:,0]
   c=(.85+.14*sin(a*20)+.11*cos(angle*7)+.09*rng.normal(size=P.shape[:2]))[:,:,None]*lin(wood)
   c[0]=lin('5b3723');c[1]*=.8
   f=grid(*P.shape[:2]);f=f if not end else f[:,::-1]
   first=(len(levels)-1)*(sides+1);ix=np.arange(first,first+sides)
   cap=stack([ix,ix+1,np.full(sides,P.size//3)],1)
   if not end:cap=cap[:,::-1]
   add('Loi',np.vstack([P.reshape(-1,3),origin]),np.vstack([uv(3,.5+.48*a*cos(angle),.5+.48*a*sin(angle)).reshape(-1,2),uv(3,.5,.5)]),np.vstack([c.reshape(-1,3),lin(wood)*.6]),np.vstack([f,cap]))
   if not tier or sharp or (tier==1 and not tip):
    for _ in range((39 if sharp else 14 if rot else 8) if tier==0 else 5):
     j=rng.integers(sides);d=dirs[end,j]
     b=origin+(base[j]-origin)*u(.3,.97)
     h=rad*u(.1,1.03)* (.84 if sharp else .65)
     run=np.array([-.64,-.02,.28,.74,1.])
     path=b+np.outer(run,axis*h)+np.outer(run**2,d*h*u(-.15,.23))
     thick=rad*u(.028,.129)
     thin(path,thick*np.array([.86,1,.89,.64,local.uniform(.07,.51)]),lin(wood)*u(.64,1.22))
     if sharp and _%4==0:
      # A split along the grain leaves broad, irregular shards at the break.
      w=unit(np.cross(axis,d))*thick*1.56
      W=np.array([-1,-.5,0,.5,1])
      shard=path[:,None,:]+W[None,:,None]*w+W[None,:,None]**2*thick*d*.45
      shard[-1]+=np.outer(local.uniform(-.55,.12,5),h*axis)
      add('Dam',shard,uv(2,.5+.14*W,.41+.29*run[:,None]),lin(wood)*local.uniform(.56,1))
  # Lift narrow curled strips, leaving wood visible in adjacent wounds.
  for _ in range(peel):
   k0=rng.integers(1,max(2,int(count*.74)));m=rng.integers(7,24)
   j=rng.integers(1,max(3,int(.52*sides)));w=rng.integers(2,6)
   patch=q[k0:k0+m,j:j+w].copy();base=patch.copy()
   x,y=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,len(patch)))
   patch+=dirs[k0:k0+m,j:j+w]*r[k0]*(.37*y**2+.074*sin(8*y)*y+.052*x-.056)[:,:,None]
   patch[-1]+=T[k0]*u(-.22,.21,(w,1))*r[k0]
   add('Vay',patch,uv(tile,off+.3*x*extent,.32+.43*y),lin(style or bark)*u(.89,1.26))
   base+=dirs[k0:k0+m,j:j+w]*.012
   add('Vay',base,uv(2,.73+.12*x,.02+.82*y),lin(wood)*u(.42,.78))
  # Bud scars, stubs and raised lenticels. Use a separate stream per branch.
  if tier<3 and L>7:
   for loc in np.arange(.13,.96,.145 if tier<2 else .254):
    i=round(loc*(count-1));j=local.integers(0,sides);out=dirs[i,j]
    start=q[i,j]-.13*r[i]*out
    end=unit(T[i]*.8+out)
    rad=r[i]*local.uniform(.19,.41)
    if tier<2:
     disk(start+.11*r[i]*out,out,rad*1.34,rad*.56,lin(bark)*.81,'Mat')
     disk(start+.11*r[i]*out+out*rad*.36,out,rad*.84,rad*.34,lin(wood)*.46,'Mat')
    else:
     thin(start+np.outer([0,.62,1.],end*r[i]*1.62),np.array([.93,.79,.09])*r[i]*.53,lin('896242'),'Mat',6)
   if tier==0 and not rot:
    for _ in range(115 if fresh else 46):
     i=local.integers(3,count-4);j=local.integers(0,sides)
     out=dirs[i,j];w=local.uniform(.039,.122)
     disk(q[i,j]-.18*w*out,out,w,.42*w,lin('e7d4ac')*local.uniform(.34,.82),'Mat')
  if moss:growth(q,p,T,r)
  return p,r,T,A,B
 def shoot(parent,at,deltas,width,end=.12,tier=1,**kwargs):
  p,r,T,A,B=parent;i=int(at*(len(p)-1))
  origin=p[i];data=[origin]+[origin+v for v in np.array(deltas)]
  # Begin the child a little behind the junction so the cut face stays inside the parent.
  data[0]=origin-.46*width*T[i]
  return limb(data,min(width,.83*r[i]),end,tier=tier,**kwargs)
 def seat(xy=(0,0),az=0):
  # Select a support plane underneath the approximate centre of mass.
  trunk=np.vstack([p for k,p,*_ in pieces if k=='Vo'])
  body=np.vstack([p for _,p,*_ in pieces]);centre=(trunk.min(0)+trunk.max(0))*.5
  centre=.5*centre+.5*trunk[:min(3000,len(trunk))].mean(0)
  hull=ConvexHull(body);planes=hull.equations
  planes=planes[planes[:,2]<-.56]
  depth=-(planes[:,:3]@centre+planes[:,3])/(-planes[:,2])
  eq=planes[np.argmin(depth+.05*(planes[:,2]+1))]
  n=-eq[:3]
  R=Rotation.from_rotvec(unit(np.cross(n,[0,0,1]))*np.arccos(np.clip(n[2],-1,1)))
  R=Rotation.from_rotvec([0,0,az])*R
  points=R.apply(body);lo,hi=points.min(0),points.max(0)
  shift=np.r_[np.array(xy)-(lo[:2]+hi[:2])*.5,-lo[2]]
  # Sample triangle interiors as well as vertices before stacking loose twigs.
  if mode==4:
   cloud=[]
   for _,p,st,c,f in pieces:
    if len(f)<25:continue
    v=p[f];ab=v[:,1]-v[:,0];ac=v[:,2]-v[:,0]
    for i in range(5):
     for j in range(5-i):cloud.append(v[:,0]+(i*ab+j*ac)*.2)
   sampled=R.apply(np.vstack(cloud))+shift
   work=points+shift
   pivot=R.apply(centre)+shift
   if pile:
    old=np.vstack(pile)
    near=old[(old[:,0]>=sampled[:,0].min()-.13)&(old[:,0]<=sampled[:,0].max()+.13)&(old[:,1]>=sampled[:,1].min()-.13)&(old[:,1]<=sampled[:,1].max()+.13)]
    if len(near):
     dist,idx=cKDTree(near[:,:2]).query(sampled[:,:2],k=6,distance_upper_bound=.105)
     gap=np.max(np.r_[near[:,2],-999.][idx]-.43*dist,axis=1)
     support=np.maximum(gap,0)-sampled[:,2]
     q=sampled[:,:2]-pivot[:2]
     # Minimise height at the centre, with small slopes across both axes.
     ok=linprog([0,0,1],A_ub=-np.c_[q,np.ones(len(q))],b_ub=-support,bounds=[(-.32,.32),(-.32,.32),(None,None)],method='highs')
     assert ok.success
     slopes=ok.x[:2];lift=max(ok.x[2],np.max(-work[:,2]-(work[:,:2]-pivot[:2])@slopes))
     for arr in (sampled,work):arr[:,2]+=lift+(arr[:,:2]-pivot[:2])@slopes
   pile.append(sampled)
  else:
   work=points+shift
   pile.append(work)
  begin=0
  for name,p,st,c,f in pieces:
   p=work[begin:begin+len(p)];begin+=len(p)
   c=c*(.69+.31*np.clip(p[:,2:]/2,0,1))
   parts.setdefault(name,[]).append((p*.01,st,c,f))
  pieces.clear()
 if mode==0:
  trunk=limb([[-33,-4,0],[-23,-3,.6],[-17,-2,1.6],[-3,2,1.1],[7,0,.1],[19,3,1],[26,5,1.4]],3.38,1.21,fracture=True,peel=4,joints=(.3,.56,.82))
  a=shoot(trunk,.55,[(3,-5,2.5),(8,-10,3),(13,-14,2),(17,-19,2.3)],1.64,.72,peel=1)
  shoot(a,.53,[(3,-.7,1.8),(6,-.9,2.3)],.54,.31,2)
  shoot(trunk,.28,[(.6,3.6,3.5),(2,5,4.8)],1.14,.69)
  shoot(trunk,.82,[(3,4,2),(6,6,3.2),(9,10,3.1)],.95,.26)
  shoot(trunk,.94,[(3,-.7,1),(6,-2,.4),(10,-4,.3)],.47,.15,2)
  seat()
 if mode==1:
  trunk=limb([[-40,4,.8],[-33,1,1],[-21,-6,1.2],[-8,-7,.41],[1,-5,1],[10,2,1.9],[19,8,2.5],[27,10,2],[35,15,3],[40,16,1.4]],1.97,.31,peel=8,joints=(.18,.37,.73))
  shoot(trunk,.19,[(1,1.1,2.7),(3,2.5,4)],.83,.44)
  a=shoot(trunk,.38,[(4,-3,1),(9,-5,.44),(18,-6,.7),(24,-4,1)],1.03,.27,peel=2)
  shoot(a,.48,[(4,-4,1),(7,-9,1.3)],.41,.09,2)
  shoot(trunk,.67,[(2,-1,3),(6,-2,5),(13,-.1,5.6)],.61,.23)
  shoot(trunk,.85,[(3,-3,1.2),(6,-4.2,1.1),(10,-5.7,2.2)],.35,.08,2,tip=True)
  seat()
 if mode==2:
  trunk=limb([[-35,1,0],[-25,0,1.2],[-14,1,2],[-3,6,3],[3,11,4],[14,15,4],[25,21,4.5]],1.93,.44,joints=(.28,.43,.64,.83),peel=2)
  a=shoot(trunk,.31,[(5,-5,.7),(10,-8,.2),(22,-11,-.8),(32,-16,-.9),(39,-21,.5),(47,-23,1.7)],1.52,.32,joints=(.34,.63))
  b=shoot(trunk,.49,[(9,-2,3),(16,-1,4),(27,-2,4.2),(38,1,6)],1.05,.26)
  c=shoot(trunk,.7,[(1,6,1),(4,11,2),(7,17,1.7)],.71,.19)
  d=shoot(a,.4,[(2,-6,1),(4,-13,1),(10,-19,2)],.72,.19)
  for parent,sgn in [(a,1),(b,-1),(trunk,1),(c,-1),(d,-1)]:
   for j in range(3):
    at=.48+.213*j+u(-.076,.061)
    side=sgn*(-1)**j
    h=u(.3,4.1);l=u(4,14);side*=u(.45,1.43)
    sub=shoot(parent,at,[(l*.34,side*3,h*.7),(l*.67,side*u(4,7),h),(l,side*8,h*1.26)],u(.23,.41),.066,2,tip=True)
    if j!=1 and u()>.31:shoot(sub,.51,[(2,-side*1.2,.3),(5,-side*1.6,1.4)],.146,.039,3,tip=True)
  seat()
 if mode==3:
  trunk=limb([[-25,-4,.2],[-18,-1,.8],[-13,1,.8],[-4,2,1.1],[6,1,0],[14,4,.1],[22,7,1.5],[27,7,1.3]],4.29,2.25,fracture=True,peel=15,joints=(.28,.71),moss=True)
  shoot(trunk,.28,[(1,6,2.4),(.4,10,3),(2,14,3.7)],1.86,.86,peel=4)
  shoot(trunk,.7,[(3,-4,1),(7,-9,.1),(10,-11,.6)],1.87,.9,peel=3)
  shoot(trunk,.51,[(2,1,4),(2,2.2,6)],1.25,.67)
  seat()
 if mode==4:
  for j,(x,y,L,ang,r) in enumerate([(-4,-9,46,.2,1.17),(-5,8,42,-.29,.8),(17,4,35,.95,.59),(-9,-1,37,-.98,.69),(2,-1,51,.41,1.04),(7,-1,33,-.5,.49),(-19,5,22,.94,.51)]):
   trunk=limb([[t*L,1.67*sin(t*5+j)+u(-1,1),u(-.6,1)] for t in np.linspace(0,1,7)],r,r*u(.22,.72),tier=1,fracture=j in [0,1,4],peel=2,style=pick(['967252','977f6a','bc9678','af8457','90795e']))
   for k in range(1+j%2):
    sign=1 if j%2 else -1
    shoot(trunk,.36+k*.34,[(2,sign*2,.74),(5,sign*5,1.1),(9,sign*u(6,10),1.3)],r*.45,.14,2)
   seat((x,y),ang)
  for j in range(14):
   a=u(0,2*pi);r=u(.14,.36);L=u(4,12)
   limb([[0,0,.1],[L*.5,u(-.74,.74),.24],[L,.6,.1]],r,.11,tier=2)
   seat((cos(a)*u(19,29),sin(a)*u(14,22)),u(-2,2))
 P=np.vstack([q[0]*100 for group in parts.values() for q in group]);centre=(P.max(0)+P.min(0))*.005;centre[2]=0
 for chunks in parts.values():
  for p,*_ in chunks:p-=centre
 return parts,len(pile)
def export(mode):
 parts,n=scene(mode)
 key='canh-rung-'+keys[mode]
 g=dict(asset=dict(version='2.0',generator='Bách Nông Chí • Cành rụng 1'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],images=[],textures=[],materials=[],extras=dict(form=key,title=names[mode],assemblies=n))
 data=bytearray()
 def block(blob):
  while len(data)%4:data.extend(b'\0')
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(blob)))
  data.extend(blob);return len(g['bufferViews'])-1
 def arr(x,d='f',normalized=False):
  x=np.ascontiguousarray(x,dtype={'f':'<f4','i':'<u4','b':'u1','s':'<u2'}[d])
  assert np.isfinite(x).all()
  a=dict(bufferView=block(x.tobytes()),componentType=dict(f=5126,i=5125,b=5121,s=5123)[d],count=len(x),type='SCALAR' if x.ndim==1 else 'VEC'+str(x.shape[1]))
  if normalized:a['normalized']=True
  if x.ndim>1 and x.shape[1]==3:a.update(min=x.min(0).tolist(),max=x.max(0).tolist())
  g['accessors'].append(a);return len(g['accessors'])-1
 for i,name in enumerate(['base.jpg','normal.jpg','rough.jpg']):
  g['images'].append(dict(bufferView=block(Path(name).read_bytes()),mimeType='image/jpeg' ,name=name.split('.')[0]))
  g['textures'].append(dict(source=i))
 allp=[]
 for i,(name,pieces) in enumerate(parts.items()):
  a,b,c,f=zip(*pieces)
  p=np.concatenate(a);uv=np.concatenate(b);colors=np.concatenate(c)
  F=np.concatenate([tri+o for tri,o in zip(f,np.cumsum([0]+list(map(len,a)))[:-1])])
  p=p[:,[0,2,1]]*[1,1,-1]
  allp.append(p)
  normals=np.zeros_like(p);tang=np.zeros_like(p)
  a,b,c=F.T;ab=p[b]-p[a];ac=p[c]-p[a];m=uv[b]-uv[a];r=uv[c]-uv[a]
  normal=np.cross(ab,ac);det=m[:,0]*r[:,1]-m[:,1]*r[:,0]
  tangent=unit(ab*r[:,1:]-ac*m[:,1:])*np.sign(det)[:,None]
  for j in (a,b,c):
   np.add.at(normals,j,normal);np.add.at(tang,j,tangent)
  N=unit(normals);N[np.linalg.norm(N,axis=1)<.9]=[0,1,0]
  T=unit(tang-(tang*N).sum(1)[:,None]*N)
  bad=np.linalg.norm(T,axis=1)<.9
  T[bad]=unit(np.cross(N[bad],np.eye(3)[np.argmin(abs(N[bad]),axis=1)]))
  hand=np.zeros(len(p));np.add.at(hand,F.ravel(),np.repeat(np.sign(det),3));handed=np.where(hand>=0.,1.,-1.)
  attrs=dict(POSITION=arr(p),NORMAL=arr(N),TANGENT=arr(np.column_stack([T,handed])),TEXCOORD_0=arr(uv),COLOR_0=arr(np.round(255*np.c_[colors,np.ones(len(colors))]),'b',True))
  g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=arr(F.ravel(),'s' if len(p)<65536 else 'i'),material=i)]))
  g['nodes'].append(dict(mesh=i,name=name));g['scenes'][0]['nodes'].append(i)
  mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1,baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1,scale=.86))
  g['materials'].append(mat)
 while len(data)%4:data.extend(b'\0')
 g['buffers']=[dict(byteLength=len(data))]
 P=np.concatenate(allp)
 g['extras']['dimensions']=np.ptp(P,axis=0)[[0,2,1]].tolist()
 js=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
 js+=b' '*(-len(js)%4)
 with (ROOT/'tep'/(key+'.glb')).open('wb') as out:
  out.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print(key,n,len(P),np.round(P.min(0),5),np.round(P.max(0),5),len(data),flush=True)
if __name__=='__main__':
 if not Path('base.jpg').exists():bake()
 for mode in list(map(int,sys.argv[1:])) or range(5):export(mode)
