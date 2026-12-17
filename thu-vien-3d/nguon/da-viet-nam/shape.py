"""Closed parametric meshes. Lengths are metres. Placement uses base elevation."""
import numpy as np
from numpy import pi,cos,sin,sqrt,exp
from functools import lru_cache

@lru_cache(None)
def cube(n):
 # Shared corner indices keep adjacent parametrisations sealed.
 u,v=np.meshgrid(np.arange(n+1),np.arange(n+1))
 points=[];faces=[]
 for axis in range(3):
  for side in (0,n):
   a=np.roll(np.stack([u,v,np.full_like(u,side)],-1),axis,axis=-1)
   points.append(a.reshape(-1,3))
   i=np.arange(u.size).reshape(u.shape)[:-1,:-1].ravel()+(len(points)-1)*u.size
   t=np.vstack([np.stack(f,1) for f in [(i,i+1,i+n+2),(i,i+n+2,i+n+1)]])
   faces.append(t if side else t[:,::-1])
 p,ix=np.unique(np.vstack(points),axis=0,return_inverse=True)
 return p*2./n-1,ix.reshape(-1)[np.vstack(faces)]
def fit(q,L):
 return ((q-q.min(0))/np.ptp(q,axis=0)-[.5,.5,0])*np.array(L)
def rotate(p,a,axis=2):
 i=(axis+1)%3;j=(axis+2)%3
 p[:,i],p[:,j]=cos(a)*p[:,i]-sin(a)*p[:,j],sin(a)*p[:,i]+cos(a)*p[:,j]
 return p
def turbulence(v,s):
 x,y,z=v.T
 return (.47*sin(3.1*x+1.7*y-1.4*z+s)*cos(2.6*z-1.9*x+s)+.33*cos(4.7*y+2*x+s)*sin(5*z-2*x)+
         .17*sin(10*x+7*y+s)*cos(9*z-4*y)+.12*sin(18*y-11*x)*cos(13*z+6*x+s)+.085*cos(23*z-21*y+s)*sin(25*x+7*y))
class Scene:
 def __init__(self,k,j):
  self.k=k;self.j=j;self.r=np.random.default_rng(350710+83*k+j);self.added=[]
 def put(self,q,f,at,tone,ang=0,tag=0):
  if ang:rotate(q,ang)
  q+=at
  self.added.append((q,f,tone,tag))
  return q
 def stone(self,at,L,n=8,style='wild',ang=0,tone=None,tilt=0,tag=0):
  p,f=cube(n);s=self.r.uniform(0,12);k=self.k;j=self.j
  d=p/np.linalg.norm(p,axis=1)[:,None]
  # Intersect rays with joint planes and round only the weathered edges.
  N=self.r.normal(size=(12,3));N/=np.linalg.norm(N,axis=1)[:,None]
  radii=self.r.uniform(.645,1.02,len(N))
  flat=style in ('shard','rock','slate')
  power=2.1 if style=='smooth' else 4.7 if flat else 3.14
  plane=(abs(d)**power).sum(1)**(1/power)
  a=(d@N.T/radii).max(1)
  q=d/np.maximum(plane,a*(.725 if style=='smooth' else .987))[:,None]
  x,y,z=q.T.copy()
  noise=turbulence(q,s)
  u={'smooth':.044,'shard':.04,'rock':.094,'slate':.054,'karst':.112}.get(style,.132)
  scale=1+noise*u
  if style=='karst' and k==54:
   scale+=.067*cos(9*x+5*y+z)*sin(8*y+z)
   scale-=.17*exp(-((z+.49+.08*sin(6*x))/.22)**2)
  elif style=='karst':
   scale-=.145*(.5+.5*sin(12*x+6*y+sin(6*y)+z))**3*(.7+.3*z)
   q[:,0]*=1-.25*z
   q[:,1]*=1-.19*z
  if style=='slate':
   scale+=.048*sin(18*z+2*x+noise)+.023*sin(37*z-1.4*y)
  if style=='porous':
   scale-=.102*exp(-((cos(14*x+sin(7*z))+sin(13*y+6*z)+.66*cos(15*z)-1.87)/.54)**2)
  if style=='cliff':
   scale-=.11*exp(-((x-.24*y+.31*z-.04)/.072)**2)*np.clip(.56+z,0,1)
  q*=scale[:,None]
  if style=='chisel':
   q/=np.maximum(1,(q[:,2]+.27*q[:,0]-.094*q[:,1])/(.59+.009*noise))[:,None] if k in (50,60) else 1
   if k not in (50,60):q[:,2]=np.minimum(q[:,2],.59-.27*x+.094*y+.009*noise)
  if style=='vein':
   q[:,2]*=1+.085*sin(7*x+z)
  if tilt:rotate(q,tilt,1)
  # Flatten a foot without a fan of collapsed faces.
  h=q[:,2];threshold=h.min()+.16*np.ptp(h)
  q[:,2]=np.where(h<threshold,threshold+(.53 if k in (50,54,60,81,82,87,111) else .036)*(h-threshold),h)
  return self.put(fit(q,L),f,at,tone,ang,tag)
 def block(self,at,L,n=5,wear=.021,ang=0,tone=None,tag=0):
  p,f=cube(n)
  # More samples near the bevel, including two support loops.
  q=np.sin(p*pi*.5)
  half=np.array(L)*.5;r=min(min(L)*.32,wear*max(L))
  a=q*half
  core=np.clip(a,r-half,half-r)
  vec=a-core
  q=core+vec*r/np.linalg.norm(vec,axis=1)[:,None]
  s=self.r.uniform(0,9)
  w=turbulence(p,s)
  edge=np.sort(abs(p),axis=1)[:,1]**4
  w=w*(.25+.58*edge)
  if wear>=.04:
   w-=.6*edge*np.maximum(0,sin(6*p[:,1]+s+2*p[:,2])*cos(5*p[:,0]))**3
  q*=1+np.minimum(.145,r/half)*w[:,None]
  q=fit(q,L)
  # The centre of each bed is the seating surface.
  support=(np.abs(p[:,2])==1)&(np.max(abs(p[:,:2]),1)<.61)
  q[support,2]=np.where(p[support,2]>0,L[2],0.)
  return self.put(q,f,at,tone,ang,tag)
 def turn(self,at,profile,rays=48,ang=0,tone=None,tag=0,loop=False,flutes=0,wear=.007):
  # Outside bottom-to-top, then across the rim and down into the cavity.
  pts=[];faces=[];a=np.arange(rays)*2*pi/rays
  phase=self.r.uniform(0,6);size=max(r for r,h in profile)
  for i,(r,h) in enumerate(profile):
   ripple=wear*(sin(5*a+phase)+.42*cos(11*a+3*h)+.25*sin(21*a+phase))
   if flutes:ripple+=.045*cos(flutes*a)*sin(pi*i/(len(profile)-1))**2
   pts.append(np.stack([r*(1+ripple)*cos(a),r*(1+ripple)*sin(a),np.full_like(a,h)],1))
  ids=np.arange(rays);ne=np.roll(ids,-1);m=len(profile)
  for t in range(m if loop else m-1):
   x=t*rays;y=((t+1)%m)*rays
   faces.extend([np.stack(t,1) for t in [(x+ids,x+ne,y+ne),(x+ids,y+ne,y+ids)]])
  if not loop:
   pts.append(np.array([[0,0,profile[0][1]],[0,0,profile[-1][1]]]))
   faces.extend([np.stack([ne,ids,np.full(rays,m*rays)],1),np.stack([ids+(m-1)*rays,ne+(m-1)*rays,np.full(rays,m*rays+1)],1)])
  return self.put(np.vstack(pts),np.vstack(faces),at,tone,ang,tag)
 def join(self):
  P=[];F=[];G=[];C=[];T=[];offset=0
  from vietnam import types
  for i,(q,t,tone,tag) in enumerate(self.added):
   color=tone or types[self.k][1]
   rgb=np.array(list(bytes.fromhex(color)))/255
   C.append((rgb**2.2)*self.r.uniform(.83,1.15))
   P.append(q);F.append(t+offset);G.append(np.full(len(q),i,int));T.append(tag);offset+=len(q)
  p=np.vstack(P);f=np.vstack(F);g=np.concatenate(G)
  p[:,:2]-=(p[:,:2].max(0)+p[:,:2].min(0))*.5
  p[:,2]-=p[:,2].min()
  assert np.isfinite(p).all()
  return p*1000,f,g,np.array(C),np.array(T)
