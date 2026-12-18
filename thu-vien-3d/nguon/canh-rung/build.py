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
from scipy.ndimage import map_coordinates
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
 bark=['9a7150','b49b82','a99478','966750','af977f'][mode]
 wood=['f5d496','c7a478','bc9766','995e39','e0bf92'][mode]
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
 def growth(q,pos,axis,r):
  # Moss crust in contiguous patches, tapering into scattered leaflets.
  rows,cols=q.shape[:2]
  for loc,th,dx,dy in [(.09,.24,10,5),(.16,.29,11,5),(.33,.13,9,5),(.49,.32,14,8),(.57,.31,7,6),(.74,.225,11,7),(.92,.34,7,4)]:
   center=int(loc*rows);edge=int(th*cols);a,b=np.mgrid[-dx:dx+1,-dy:dy+1]
   i=np.clip(center+a,1,rows-2);j=edge+b
   n=unit(q[i,j]-pos[i])
   d=np.hypot(a/dx,b/dy)
   H=.269*(1.05-d)+rng.normal(0,.046,d.shape)
   H[d>=1]=-.064
   mat=q[i,j]+n*H[:,:,None]
   col=lin('86943c')*(.94+H*2.3+rng.normal(0,.23,d.shape))[:,:,None]
   add('Reu',mat,uv(0,.45+.009*b,.16+.012*a),col)
   for _ in range(dx*dy*4):
    x=rng.integers(1,dx*2);y=rng.integers(1,dy*2)
    if d[x,y]>1.05:continue
    N=n[x,y];v=axis[center];side=unit(np.cross(N,v))
    scale=u(.084,.267);c=lin(pick(['657635','92a345','9e9b43','616d2f','828f30']))
    p=mat[x,y]-(.042+min(0,H[x,y]))*N
    for th in u(0,6.28,4):
     D=(v*cos(th)+side*sin(th))
     w=np.cross(N,D)*scale*.14
     tip=p+scale*(N*u(.6,1.74)+D*u(.43,1.12))
     mid=p*.52+tip*.48+.2*scale*N
     leaf=stack([p,mid+w,mid-w,tip])
     add('Reu',leaf,uv(2,np.array([.4,.43,.38,.41]),np.array([.4,.45,.45,.51])),c*np.array([.24,.77,.93,1.25])[:,None],np.array([[0,2,1],[1,2,3]]))
  # Shelves taper to a joined, rippled cream-coloured margin.
  for ix,jx,scale in [(.265,.397,1.09),(.309,.417,.64),(.336,.4,.48),(.66,.405,1.29),(.7,.466,.92),(.714,.411,.58)]:
   i=int(ix*(len(q)-1));j=int(jx*(q.shape[1]-1));p=q[i,j]
   side=unit(np.cross(axis[i],[0,0,1.]))
   v,t=np.meshgrid(np.linspace(-1.58,1.58,33),np.linspace(.025,1,12))
   ripple=.064*sin(v*8+ix*21)+.031*sin(v*19)+.014*sin(v*32)
   w=t*scale*(1+ripple)
   shell=p-.54*side+w[:,:,None]*(1.54*sin(v)[:,:,None]*axis[i]+2.06*cos(v)[:,:,None]*side)
   shell[:,:,2]+=scale*(.29*sin(t*pi)+.115*cos(v*2.4)+t*.17+.076*sin(9*v)*t)
   bands=.59+.19*sin(29*t+v)+.11*cos(t*43+v)+.065*sin(108*t+v)+.16*t
   color=bands[:,:,None]*lin('cb793c')
   color[-1]=lin('f1deb1');color[-2]=lin('dbad67')
   back=shell.copy();back[:,:,2]-=scale*(.04+.48*(1-t)**1.24)
   cap=np.concatenate((shell,back[::-1]))
   add('Nam',cap,uv(2,.5+.19*np.r_[v,v[::-1]],.19+.56*np.r_[t,t[::-1]]),np.concatenate((color,lin('d4b990')*(.55+.39*t[::-1,:,None]))))
 def limb(points,r0,r1,*,tier=0,fracture=False,tip=False,peel=0,joints=(),moss=False,style=None,parent=None):
  pts=np.array(points,'d');span=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
  L=span[-1];count=[181,86,27,14][tier];sides=[86,36,15,9][tier]
  if mode==4:count=int(count*.58);sides=max(8,int(sides*.6))
  if tier==1 and L<10:count=31
  local=np.random.default_rng(7214+int(abs(pts[0,0])*71+L*184))
  t=np.linspace(0,1,count);p=CubicSpline(span/L,pts,bc_type='natural')(t)
  # Unequal internodes. Short deviations are strongest at an old bud or scar.
  buds=np.sort(local.uniform(.12,.92,max(1,min(7,int(L/8)))))
  for a in buds:
   p+=local.normal(size=3)*min(r0*.125,.19)*np.exp(-abs(t-a)*22)[:,None]
  p+=smooth(local.normal(size=p.shape),(1.7,0))*r0*.071*sin(pi*t)[:,None]
  if tier:
   steps=local.normal(0,1,(6,3));steps[[0,-1]]=0
   p+=CubicSpline(np.linspace(0,1,6),steps,bc_type='natural')(t)*min(.49,L*.022)*np.minimum(1,t[:,None]*5)
  T=unit(np.gradient(p,axis=0));A,B=frames(T)
  s=t[:,None];angle=np.linspace(0,2*pi,sides+1)[None,:]
  v=angle+.14*sin(5*s+u(0,6))+.043*sin(17*s+angle*3)
  dirs=cos(v)[:,:,None]*A[:,None,:]+sin(v)[:,:,None]*B[:,None,:]
  r=r1+(r0-r1)*(1-t)**.93
  r*=1+.048*sin(12*t+u(0,6))+.02*sin(34*t)
  for loc in buds:r*=1+local.uniform(.025,.086)*exp(-((t-loc)/.026)**2)
  for loc in joints:r*=1+.12*exp(-((t-loc)/.043)**2)-.059*np.tanh((t-loc)/.032)
  ridges=smooth(rng.normal(size=(count,sides)),(3,.58),mode=('reflect','wrap'))
  ridges=np.c_[ridges,ridges[:,0]]
  k=(.149 if rot else .087 if not fresh else .065)
  shape=1+.05*sin(3*v+2*s)+.038*cos(v*7+.7*sin(s*17))+k*(ridges*1.55+.24*sin(17*v+4*s))
  shape+=.068*cos(2*v+s*4)
  if rot:shape-=.24*np.maximum(0,sin(s*16+2*v))**4
  shade=np.ones_like(shape)
  flow=np.zeros_like(shape)
  # Recessed scars with asymmetric callus lips; the grain bends around each scar.
  for a in buds:
   th=local.uniform(-.8,3.85)
   z=(s-a)*L/r0
   delta=np.arctan2(sin(v-th),cos(v-th))
   d=np.hypot((z+.13*delta)/local.uniform(.38,.68),delta/local.uniform(.28,.52))
   scar=exp(-d*d*3);lip=exp(-((d-.87)/.26)**2)
   shape+=.105*lip-.094*scar
   shade*=1-.7*scar+.09*lip
   flow+=.28*delta*exp(-.49*d*d)
  # Cut tapered channels into the skin; deepen two large patches of decay.
  for j in range([24,7,1,0][tier]):
   a=local.uniform(-.02,.99);width=local.uniform(.044,.124)
   phase=local.uniform(-pi,pi)+.055*sin(28*s+j)+.012*sin(91*s)
   cut=exp(-(2-2*cos(v-phase))/width**2-((s-a)/local.uniform(.044,.186))**4)
   shade*=1-.63*cut
   shape-=(.107 if not rot else .19)*cut
  if moss:
   for a,h,w in [(.18,1.75,.109),(.565,.32,.071),(.84,2.38,.061),(.415,1.22,.034)]:
    d=((s-a)/w)**2+(2-2*cos(v-h+sin(25*s)*.16))/.16+.61*ridges
    pocket=exp(-np.maximum(0,d)**2*1.4)
    shade*=1-.9*pocket
    shape*=1-.61*pocket
  q=p[:,None,:]+dirs*(shape*r[:,None])[:,:,None]
  if parent is not None:
   # Soft collar. Measure the signed depth of each child vertex against
   # the nearest section of the parent, building up wood along the saddle.
   path,rad,axis,skin,at=parent
   ids=cKDTree(path).query(q)[1]
   delta=q-path[ids]
   normal=unit(delta-axis[ids]*np.sum(delta*axis[ids],2,keepdims=True))
   edge=skin[ids]-path[ids][:,:,None,:]
   depth=(delta*normal).sum(2)-np.max((edge*normal[:,:,None,:]).sum(3),2)
   z=depth/r0
   shoulder=exp(-(np.maximum(z,0)/.84)**1.4)*np.clip(1+z*1.75,0,1)*np.clip(2.5-s*6,0,1)
   flare=(.54+.19*(dirs*axis[at]).sum(2)**2)*shoulder
   q+=r0*flare[:,:,None]*unit(dirs-.56*normal)
   # Lift the parent surface around the emerging branch as well. Its
   # perimeter rolls up into the wider base of the new shoot.
   near=cKDTree(p).query(skin)[1]
   diff=skin-p[near]
   diff-=T[near]*np.sum(diff*T[near],2,keepdims=True)
   bearing=unit(skin-path[:,None,:])
   dist=np.linalg.norm(diff,axis=2)/r0
   outward=unit(T[0]-np.dot(T[0],axis[at])*axis[at])
   mask=np.clip(2*(bearing@outward)-.32,0,1)*np.clip(1.38-near/count*4,0,1)
   gain=mask*exp(-((dist-1.17)/.82)**2)
   skin+=gain[:,:,None]*r0*.32*unit(.69*T[near]+bearing)
   shade*=1-.21*shoulder+.16*exp(-((z-.44)/.25)**2)
  for end,sgn in [(0,-1),(-1,1)]:
   if parent is not None and end==0:continue
   jag=rng.normal(size=sides)
   jitter=smooth(jag,.94,mode='wrap')+.18*jag
   jitter=np.r_[jitter,jitter[0]]
   sharp=fracture and end==0
   th=angle[0]
   if sharp and rot:
    off=.235*jitter-1.12*exp(-((th-1.42)/.83)**2)+.21*sin(th*3)
   elif sharp:
    off=.28*jitter+.47*sin(th-.36)+.91*exp(-((th-2.35)/.37)**2)-.52*exp(-((th-1.21)/.46)**2)
   else:
    off=(.42 if not tip else .14)*(jitter+sin(th+u(0,6)))
   fade=np.clip(1-(t if not end else 1-t)*L/(3.4*r[end]),0,1)**2
   q+=sgn*T[end]*r[end]*off[None,:,None]*fade[:,None,None]
  q[:,-1]=q[:,0]
  stripe=.89+.142*sin(angle*3+1.1)+.105*cos(17*s-angle*2)+.25*ridges
  col=lin(style or bark)*(stripe*shade)[:,:,None]*u(.91,1.12)
  if fresh:col*=1.19
  if mode in (1,2,4):
   col*=1+(.22*dirs[:,:,2:]+.09*sin(18*s[:,:,None]+.2))
  tile=1 if fresh else 0
  extent=min(.81,max(.064,2*pi*r0/L))
  off=u(.055,.935-extent)
  # Reflect long UV strips at the edges to maintain bark texel density.
  # Each reflection falls on a shared ring, with an uninterrupted colour map.
  reps=3 if not tier else 2 if L>17 else 1
  longitudinal=np.interp(t,np.rint(np.linspace(0,count-1,reps+1))/(count-1),np.arange(reps+1)%2)
  st=uv(tile,off+extent*((angle+flow)/(2*pi))+.012*sin(s*6),.019+.962*longitudinal[:,None])
  if parent is not None and tier<3:
   # Inherit parent UVs over the root. Use a smooth local projection so
   # that the grain is continuous across the broadest part of the collar.
   patch=next(obj for obj in pieces if obj[0]=='Vo' and np.shares_memory(obj[1],skin))
   parent_uv=patch[2]
   near,ix=cKDTree(patch[1]).query(q,k=4)
   weights=1/(1e-6+near**2);weights/=weights.sum(2,keepdims=True)
   inherited=(parent_uv[ix]*weights[:,:,:,None]).sum(2)
   row=int(np.clip(np.argmax(np.median(z,axis=1)>.32),1,count//3))
   # Continue in the parent tile, easing into the nearest part of
   # the child strip. Avoid interpolation across the cylindrical seam.
   target=np.median(inherited[row],axis=0)
   change=target-st[row,sides//2]
   shift=(1-np.clip((s-t[row])/.56,0,1))**2
   low=np.array([.512 if tile else .012,.012])
   moved=st+change*shift[:,:,None]
   # Reflect across map boundaries; clamping would stretch a single texel.
   st=low+.475-np.abs((moved-low)%.95-.475)
   fade=np.clip(1-z/.98,0,1)*np.clip(1.73-s*4,0,1)
   inherit=np.where(abs(inherited-st)<.085,inherited,st)
   st+=fade[:,:,None]*(inherit-st)
   col=col*(1-.64*fade[:,:,None])+.64*fade[:,:,None]*(patch[3][ix]*weights[:,:,:,None]).sum(2)
  add('Vo',q,st,col)
  for end,sgn in [(0,-1),(-1,1)]:
   if end==0 and parent is not None:continue
   axis=T[end]*sgn;rad=r[end];sharp=fracture and end==0
   base=q[end];origin=p[end];hollow=rot and not tier
   levels=np.array([1,.963,.93,.894,.858,.82,.78,.73,.68,.61,.55,.47,.38,.3,.23,.17,.08,.02])
   if tier:levels=np.array([1,.9,.81,.66,.43,.2,.045])
   a=levels[:,None];m=a[:,:,None]*(base-origin)
   # Keep the rim continuous. Make the tension side long and fibrous,
   # the compressed face steep and short, with an off-centre pith.
   X=a*cos(angle);Y=a*sin(angle)
   P=origin+m+rad*(1-a[:,:,None])*(.084*A[end]-.109*B[end])
   grain=smooth(rng.normal(size=X.shape),(.76,1),mode=('reflect','wrap'))
   grit=rng.normal(size=X.shape)*.049
   if hollow:
    d=np.hypot((X+.14)*1.08,Y-.14)+.068*grain+.064*sin(angle*5)
    hole=np.clip((.76-d)*4.6,0,1)
    relief=-1.31*hole+.32*grain+grit*2.3-.19
    value=(.76+.36*grain)*(1-.91*hole)
   else:
    relief=.12*grain+grit-.093
    if sharp:relief+=.21*sin(9*X+2*Y)+.23*grain-.48*exp(-((X-.29+.19*Y)/.08)**2)
    value=.89+grain*.22+.14*cos(31*a)
   relief*=np.clip((1-a)*12,0,1)*np.minimum(1,a*13)
   P+=axis*(rad*relief)[:,:,None]
   P[:,-1]=P[:,0]
   c=value[:,:,None]*lin(wood)
   c[0]=lin(bark)*.48;c[1]=lin(bark)*.74
   if not tier:c[2]=lin(wood)*(.48 if rot else 1.21)
   first=(len(levels)-1)*(sides+1);ix=np.arange(first,first+sides)
   f=np.vstack((grid(*P.shape[:2]),np.stack([ix,ix+1,np.full(sides,P.shape[0]*P.shape[1])],1)))
   if end:f=f[:,::-1]
   add('Loi',np.vstack([P.reshape(-1,3),P[-1].mean(0)]),np.vstack([uv(3,.5+.48*X,.5+.48*Y).reshape(-1,2),uv(3,.5,.5)]),np.vstack([c.reshape(-1,3),c[-1].mean(0)]),f)
   # Groups of flat split fibres rooted in the displaced end, some still attached.
   for _ in range((18 if sharp and not rot else 9 if rot else 5) if tier==0 else (2 if tier==1 else 0)):
    j=int(rng.integers(0,sides))
    if sharp and not rot and _<10:j=int((u(1.7,2.78)/(2*pi))*sides)
    row=rng.integers(3,6 if tier else 9)
    anchor=P[row,j];side=unit(np.cross(axis,dirs[end,j]))
    n=dirs[end,j]
    h=rad*u(.07,.32)*(.58 if rot else 1)
    if sharp and not rot and _<4:h*=3.3
    w=rad*u(.028,.17);bend=u(-.25,.29)
    for sub in range(1 if tier or rot else 4):
     f=np.linspace(-.11,1,6)[:,None];v=np.linspace(-1,1,5)[None,:]
     W=w*(1 if not sub else u(.035,.17))
     length=h*u(.42,1.27)
     x=f*length+length*f**4*rng.uniform(-.35,.06,size=(1,5))
     y=W*(v*(1-.49*f)+sin(f*4)*.09)
     z=W*.19*v*v+length*(bend*f*f+sub*.032*f)
     strip=anchor+axis*x[:,:,None]+side*y[:,:,None]+n*z[:,:,None]
     add('Dam',strip,uv(2,.43+v*.044,.31+.36*f),lin(wood)*(.53+.56*f[:,:,None])*u(.7,1.21))
   # Cohesive tufts of broken fibres curl away from the exposed lip.
   if sharp and not tier:
    strand_rng=np.random.default_rng(845+mode)
    for th in ([.24,.68,1.19,2.39,2.64,3.82,4.78] if rot else [.17,.42,1.73,2.12,2.24,3.05]):
     j=round(th*sides/(2*pi))
     side=unit(np.cross(axis,dirs[end,j]))
     length=rad*strand_rng.uniform(.11,.36 if rot else .72)
     for strand in range(8):
      base_j=(j+strand_rng.integers(-2,3))%sides
      out=dirs[end,base_j]
      anchor=P[2+strand%4,base_j]
      f=np.array([-.09,.14,.48,.84,1.])
      trail=anchor+length*(np.outer(f,axis*strand_rng.uniform(.46,1.16))+np.outer(f*f,out*strand_rng.uniform(-.16,.22)+side*strand_rng.uniform(-.14,.12)))
      size=rad*strand_rng.uniform(.006,.021)
      thin(trail,size*np.array([1.06,1,.84,.51,.084]),lin(wood)*strand_rng.uniform(.45,1.05),'Dam',5)
  # Follow the actual bark mesh with irregular, curling, half-attached flakes.
  for _ in range(peel):
   start=local.uniform(.17 if parent else .022,.82);length=min(.976-start,local.uniform(.075,.28))
   mid=local.uniform(.33,2.79)
   a=np.linspace(0,1,18)[:,None];b=np.linspace(-1,1,7)[None,:]
   width=local.uniform(.072,.285)
   span=width*(.25+sin(pi*a)**.55)*(.88+local.normal(0,.093,(18,1)))
   theta=mid+span*b+.117*sin(a*4+mid)
   v0=start+length*(a*(.97-.14*b*b)+(.12*b+local.normal(0,.068,(1,7)))*a**4)
   v0=np.clip(v0,.001,.997)
   ii=v0*(count-1);jj=theta%(2*pi)/(2*pi)*sides
   def sample(arr):
    return stack([map_coordinates(arr[:,:,d],[ii,jj],order=1) for d in range(3)],-1)
   under=sample(q);out=unit(sample(dirs));rad=np.interp(v0,t,r)[:,:,None]
   hide=.026-.063*b*b-.05*np.maximum(0,1-18*a)
   wound=under+out*rad*hide[:,:,None]
   tint=(.33+.5*sin(pi*a)**.5)*(.93-.5*b*b)
   add('Vay',wound,uv(2,.43+.036*b,.28+.46*a),lin(wood)*tint[:,:,None])
   bent=(.038+.13*b*b)*a+local.uniform(.12,.54)*a**3
   flake=under+out*rad*(bent-.013)[:,:,None]
   flake-=T[int(start*count)]*rad*(.26*a**5)[:,:,None]
   add('Vay',flake,uv(tile,.63+.049*b,.19+.44*a),lin(style or bark)*(.81+.37*a[:,:,None]))
   add('Vay',flake-out*rad*.017,uv(2,.3+.023*b,.07+.64*a),lin(wood)*.48)
  if tier<=1:
   for _ in range([18,6][tier]):
    first=local.integers(1,count-6)
    last=min(count,first+local.integers(5,max(7,count//4)))
    j=local.integers(1,sides-1);sl=slice(first,last)
    a=np.linspace(0,1,last-first)[:,None]
    width=local.uniform(.013,.052)*r[sl,None]*(.03+sin(pi*a))**.6
    d=dirs[sl,j];v=unit(np.cross(T[sl],d))
    path=q[sl,j]+d*width*.083
    notch=stack([path-width*v,path+d*width*.09,path+width*v],1)
    add('Khe',notch,uv(0,np.array([[.1,.11,.12]]),.2+.51*a),lin('432e1f')*np.array([.69,.32,1.75])[None,:,None])
  if tier>=2 and L>5:
   for a in buds[:2]:
    i=round(a*(count-1));j=local.integers(0,sides)
    n=dirs[i,j];D=unit(T[i]*1.6+n)
    thin(q[i,j]+np.outer([-.3,.4,1],D*r[i]*1.29),np.array([.44,.39,.07])*r[i],lin('735237'),'Mat',5)
  if moss:growth(q,p,T,r)
  return p,r,T,q
 def shoot(parent,at,deltas,width,end=.12,tier=1,**kwargs):
  p,r,T,q=parent;i=int(at*(len(p)-1))
  origin=p[i];data=[origin]+[origin+v for v in deltas]
  data[0]=origin-.42*width*T[i]
  return limb(data,min(width,.79*r[i]),end,tier=tier,parent=(*parent,i),**kwargs)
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
    if len(f)<6:continue
    v=p[f];ab=v[:,1]-v[:,0];ac=v[:,2]-v[:,0]
    for i in range(5):
     for j in range(5-i):cloud.append(v[:,0]+(i*ab+j*ac)*.2)
   sampled=R.apply(np.vstack(cloud))+shift
   work=points+shift
   pivot=R.apply(centre)+shift
   if pile:
    old=np.vstack(pile)
    # Loose pieces settle into adjacent low pockets instead of balancing
    # on the highest stick. Prefer the shortest unobstructed displacement.
    if len(pile)>=7:
     trial=np.zeros(2);best=np.inf
     local_cloud=old[abs(old[:,0]-pivot[0])<14]
     if len(local_cloud):
      tree=cKDTree(local_cloud[:,:2])
      probe=sampled[::8]
      for k in range(56):
       d=.92*np.sqrt(k)*np.array([cos(k*2.4),sin(k*2.4)])
       dist,index=tree.query(probe[:,:2]+d,distance_upper_bound=.18)
       score=np.max(np.maximum(0,np.r_[local_cloud[:,2],0][index]-probe[:,2]))+.049*np.linalg.norm(d)
       if score<best:trial=d;best=score
       if best<.065:break
      sampled[:,:2]+=trial;work[:,:2]+=trial;pivot[:2]+=trial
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
   c=c*(.49+.51*np.clip(p[:,2:]/(3.5 if rot else 1.66),0,1))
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
  trunk=limb([[-40,4,.8],[-33,1,1],[-21,-6,1.2],[-8,-7,.41],[-3,-6,.46],[1,-4,1],[6,-2.8,1],[10,2,1.9],[19,8,2.5],[27,10,2],[35,15,3],[40,16,1.4]],1.97,.31,peel=8,joints=(.18,.37,.73))
  shoot(trunk,.19,[(1.95,1.15,1.75),(3.54,2.74,3.21)],1.05,.45)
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
  for parent,sgn,positions in [(a,1,[.32,.72]),(b,-1,[.26,.46,.84]),(trunk,1,[.87]),(c,-1,[.31,.62]),(d,-1,[.56])]:
   for j,at in enumerate(positions):
    side=sgn*(-1)**j
    h=u(.3,4.1);l=u(3,15);side*=u(.45,1.43)
    sub=shoot(parent,at,[(l*.34,side*3,h*.7),(l*.67,side*u(4,7),h),(l,side*7,h*1.26)],u(.22,.42),u(.052,.14),2,tip=j!=1)
    if j!=1 and u()>.28:shoot(sub,u(.38,.73),[(2,-side*1.2,.3),(5,-side*1.6,1.4)],.146,.039,3,tip=True)
  seat()
 if mode==3:
  trunk=limb([[-25,-4,.2],[-18,-1,.8],[-13,1,.8],[-4,2,1.1],[6,1,0],[14,4,.1],[22,7,1.5],[27,7,1.3]],4.29,2.25,fracture=True,peel=15,joints=(.28,.71),moss=True)
  shoot(trunk,.28,[(1,6,2.4),(.4,10,3),(2,14,3.7)],1.86,.86,peel=4)
  shoot(trunk,.7,[(3,-4,1),(7,-9,.1),(10,-11,.6)],1.87,.9,peel=3)
  shoot(trunk,.51,[(2,1,4),(2,2.2,6)],1.25,.67)
  seat()
 if mode==4:
  # Place the lower course first. The two upper boughs bridge the buried ends.
  pose=[(-3,-6,43,.21,1.06),(-4,4,38,.33,.85),(10,5,27,1.04,.53),(-11,1,35,-.84,.73),(2,-1,49,.074,1.12),(8,-1,31,-.36,.44),(-15,2,20,.8,.43)]
  for j,(x,y,L,ang,r) in enumerate(pose):
   trunk=limb([[t*L,1.41*sin(t*5+j)+u(-.89,.89),u(-.48,.48)] for t in np.linspace(0,1,7)],r,r*u(.25,.76),tier=1,fracture=j in [0,1,4],peel=j%3,style=pick(['967252','977f6a','bc9678','af8457','90795e']))
   if j in (0,2,3,4,6):
    sign=1 if j%2 else -1
    shoot(trunk,u(.32,.63),[(2,sign*2,.74),(5,sign*5,1.1),(u(6,11),sign*u(6,9),1.3)],r*.52,.14,2)
   seat((x,y),ang)
  for j,(x,y,a) in enumerate([(-13,-2,-.4),(-17,5,1.5),(18,7,.6),(13,-9,-.9),(-6,-11,-.62),(-14,-9,-.22),(-23,1,.55),(-19,-6,.13),(-20,-7,.42),(-18,3,-.22),(5,-7,1.1),(11,5,.2),(15,7,-.7),(-3,-10,.35)]):
   if j<5:
    L=u(5,11);r=u(.19,.44)
    limb([[0,0,.1],[L*.5,u(-.74,.74),u(.1,.58)],[L,.6,.1]],r,.12,tier=2)
   else:
    # Closed bark shell / split wedge with a ragged perimeter and broken ends.
    t,v=np.meshgrid(np.linspace(0,1,15),np.linspace(-1,1,9),indexing='ij')
    L=u(2.8,6.4);W=u(.38,.95);flake=j%2
    w=W*(.85+.14*sin(8*t)+rng.normal(0,.088,t.shape))*(1-t*.71 if not flake else 1-.48*t)
    q=stack([L*t+u(-.33,.33,t.shape)*abs(2*t-1)**5,w*v+.19*sin(t*5),w*(v*v*.48 if flake else v*.13)+.18*cos(t*5)+u(-.05,.05,t.shape)],-1)
    back=q.copy();back[:,:,2]-=.066+w*(.13 if flake else .51*(1-.9*v*v))
    I=np.arange(t.size).reshape(t.shape);N=t.size
    edge=np.r_[I[0,:-1],I[:-1,-1],I[-1,:0:-1],I[:0:-1,0]]
    nxt=np.roll(edge,-1)
    f=grid(*t.shape)
    faces=np.vstack((f,f[:,::-1]+N,stack([edge,nxt,edge+N],1),stack([nxt,nxt+N,edge+N],1)))
    add('Vo',np.vstack((q,back)),np.vstack((uv(0 if flake else 2,.46+v*.069,.28+.38*t),uv(2,.4+.085*v,.25+.38*t))),np.vstack((np.broadcast_to(lin('ab845c' if flake else 'c19a66'),q.shape),np.broadcast_to(lin('987657'),q.shape))),faces)
   seat((x,y),a)
 P=np.vstack([q[0]*100 for group in parts.values() for q in group]);centre=(P.max(0)+P.min(0))*.005;centre[2]=0
 for chunks in parts.values():
  for p,*_ in chunks:p-=centre
 return parts,len(pile)
def export(mode):
 parts,n=scene(mode)
 key='canh-rung-'+keys[mode]
 g=dict(asset=dict(version='2.0',generator='Bách Nông Chí • Cành rụng 2'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],bufferViews=[],accessors=[],images=[],textures=[],materials=[],extras=dict(form=key,title=names[mode],assemblies=n))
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
  if name=='Vo':
   # Smooth split UV seams and soften collar contact normals at a local,
   # edge-length-dependent scale, preserving deep fissures.
   d,idx=cKDTree(p).query(p,k=11)
   width=np.maximum(.00021,np.minimum(.00255,np.median(d,axis=1)*.85))
   w=exp(-(d/width[:,None])**2)*np.clip(np.sum(N[idx]*N[:,None,:],axis=2)+.24,0,1)
   N=unit(.63*N+(w[:,:,None]*N[idx]).sum(1))
  T=unit(tang-(tang*N).sum(1)[:,None]*N)
  bad=np.linalg.norm(T,axis=1)<.9
  T[bad]=unit(np.cross(N[bad],np.eye(3)[np.argmin(abs(N[bad]),axis=1)]))
  hand=np.zeros(len(p));np.add.at(hand,F.ravel(),np.repeat(np.sign(det),3));handed=np.where(hand>=0.,1.,-1.)
  attrs=dict(POSITION=arr(p),NORMAL=arr(N),TANGENT=arr(np.column_stack([T,handed])),TEXCOORD_0=arr(uv),COLOR_0=arr(np.round(255*np.c_[colors,np.ones(len(colors))]),'b',True))
  g['meshes'].append(dict(name=name,primitives=[dict(attributes=attrs,indices=arr(F.ravel(),'s' if len(p)<65536 else 'i'),material=i)]))
  g['nodes'].append(dict(mesh=i,name=name));g['scenes'][0]['nodes'].append(i)
  mat=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.77 if mode==3 and name in ("Vo","Nam","Reu") else 1,baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1,scale=.94))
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
