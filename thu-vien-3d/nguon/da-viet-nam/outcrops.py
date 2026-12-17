"""Geological forms, bedding, erosion and fracture surfaces, in metres."""
from shape import *

def plate(s,at,L,n,rough=.05,cut=.23,ang=0,tone=None,tag=0):
 # Convex half-space cuts preserve a flat bearing surface on both sides.
 p,f=cube(n)
 U=s.r.uniform
 v=p.copy()
 for a in range(4):
  theta=a*pi/2+U(.43,1.12)
  t=np.array([cos(theta),sin(theta),U(-.19,.19)])
  v/=np.maximum(1,(v@t)/(1.39-U(.35,1)*cut))[:,None]
 for z in (-1,1):
  for i in range(4):
   theta=pi*.5*i+U(-.36,.36)
   t=np.array([cos(theta),sin(theta),z*U(.51,1.09)])
   v/=np.maximum(1,v@t/(abs(t[2])+U(.59,.99)))[:,None]
 v*=1+rough*turbulence(v,U(0,10))[:,None]
 q=fit(v,L)
 seat=(abs(p[:,2])==1)&(np.max(abs(p[:,:2]),1)<.57)
 q[seat,2]=np.where(p[seat,2]>0,L[2],0)
 return s.put(q,f,at,tone,ang,tag)

def spires(s,L,H):
 U=s.r.uniform;k,j=s.k,s.j
 num=([2,3,2,2,2] if k==53 else [2,2,3,2,4] if k==54 else [3,4,6,5,9])[j]
 foot=.19 if k==54 else .14
 base=s.stone([0,0,0],[L*1.04,L*.714,H*foot*1.29],15,"wild")
 for i in range(num):
  if k==82:
   x,y=[(0,.04),(-.32,-.09),(.36,.05),(-.14,-.23),(.19,-.19),(-.2,.21),(.25,.25),(.47,-.15),(-.49,.12)][i]
   w=U(.291,.43);d=w*U(.79,1.32)
  else:
   x=(i-(num-1)/2)*.92/num;y=U(-.1,.12)
   w=U(1.02,1.33)/num;d=U(.44,.67)
  h=H*(1 if i==(0 if k==82 else (num-1)//2) else U(.32,.89))
  n=max(12,round(38/sqrt(num)))
  if k==82:
   h*=.78+.134*cos(i+j)
   levels=np.linspace(0,1,17)
   q=s.turn([0,0,0],[(.49*(1-.35*t-.31*t**8),h*t) for t in levels],rays=32,wear=0)
   a=np.arctan2(q[:,1],q[:,0])
   t=q[:,2]/h
   radial=1+.11*sin(3*a+j)+.074*cos(5*a+4*t)+.045*sin(11*a-5*t+i)
   for path in U(-pi,pi,7):
    radial*=1-.265*exp(-(1-cos(a-path+.17*sin(5*t+path)))/.013)
   q[:,0]=L*(x+w*q[:,0]*radial+U(-.061,.105)*t)
   q[:,2]+=h*t**3*(.063*sin(2*a+.94*i)+.036*cos(5*a+j)+.039*sin(3*a+i))*np.clip(np.hypot(q[:,1],q[:,0]/L-x)*9,0,1)
   q[:,1]=L*(y+d*q[:,1]*radial)
   q[:,2]+=H*.04
   continue
  q=s.stone([0,0,0],[w*L,d*L,h],n,'rock',tone=None)
  # Sloping caps, channels that change size and direction along the cliff.
  u,v,t=(q/[w*L,d*L,h]).T.copy()
  phi=np.arctan2(v,u+.0001);channel=np.zeros(len(q))
  for r in range(12):
   path=r*pi/6+U(-.19,.19)+U(.08,.28)*sin(t*U(2,6)+U(0,6))
   channel+=exp(-(1-cos(phi-path))/U(.0018,.015))*np.clip(1.55-abs(t-U(.2,.87))*2.3,0,1)
  if k==54:
   a=1-.11*channel-.36*exp(-((t*h/H-.125+.037*u)/.082)**2)*np.clip(.51-1.15*v,.04,1)
  else:
   a=1-(.225 if k==82 else .16)*np.minimum(1,channel)*np.clip((u*u+v*v)*8,0,1)-(.32 if k==82 else .23)*t
  q[:,:2]*=a[:,None]
  q[:,0]+=L*(x+U(-.14,.14)*t)
  q[:,1]+=L*y
  q[:,2]+=H*foot*.33+h*np.clip(t-.55,0,1)*(.52*u+.27*v)

def natural(s):
 k,j=s.k,s.j;U=s.r.uniform
 L={49:1.2,50:1.05,51:.68,52:.85,53:1.68,54:2.45,55:1.37,56:.92,57:.94,58:1.24,59:.72,60:.49,61:.93,62:1.13,63:.43,82:2.13,112:1.12}[k]*[1,1.18,.87,1.08,.96][j]
 H=L*[.79,.31,.67,.88,.64][j];D=L*[.81,.63,.71,.57,.88][j]
 if k in (53,54,82):
  spires(s,L,H*(1.45 if k!=82 else 1.65));return
 if k==57:
  # A solid base continues into thin delaminated leaves.
  n=[5,7,6,4,8][j];weights=U(.02,.14,n);weights[0]=[.48,.17,.36,.31,.28][j];weights*=H*.68/weights.sum()
  z=0
  for i,h in enumerate(weights):
   v=1-i*U(.015,.069)
   q=plate(s,[(1-v)*L*.23,0,z],[L*v,D*v,h],max(9,round(29/sqrt(n))),.033,.31,U(-.1,.1))
   x,y=q[:,0]/L,q[:,1]/L
   q[:,2]+=L*(.024*sin(5*x+.3*j)+.02*cos(5*y)+(.28 if j==3 else .044)*x)
   z+=h*.97
  return
 if k==63:
  n=[3,2,4,3,5][j];h=.52*H
  for i in range(n):
   a=(i+.5)/n-.5
   q=plate(s,[L*a,0,0],[L*1.015/n,D*U(.62,1),h*U(.54,1.21)],14,.061,.318,U(-.12,.12),s.r.choice(['221f21','34343b','282a30','39393a']))
   q[:,0]+=q[:,2]*(.53 if j==3 else -.17)
   q[:,2]+=q[:,2]*.25*sin(4*q[:,1]/D+j)
  for i in range(10):
   d=U(.02,.147)*L
   plate(s,[U(-.47,.51)*L,-D*U(.51,.68),0],[d,d*.53,d*U(.28,.69)],4,.062,.39,U(-1,1))
  return
 if k==51 and j==2:q=s.block([0,0,0],[.58,.29,.214],31,.043)
 elif k in (49,50,52,55,58,60,61,62) and j in (1,2,3):
  q=plate(s,[0,0,0],[L,D,H],34,.029 if k in (50,60) else .066,.419)
  q[:,0]+=(q[:,2]-.5*H)*(.34 if j==3 else -.099)
 else:
  q=s.stone([0,0,0],[L,D,H],36 if k!=59 else 24,'rock' if k not in (51,56,112) else 'porous')
 x,y,z=(q/np.ptp(q,axis=0)).T.copy()
 if k==59:
  # Distinct partially exposed inclusions with different aspect ratios.
  candidates=q[(z>.06)&(z<.98)]
  s.r.shuffle(candidates);sites=[]
  for point in candidates:
   d=U(.023,.151)*L
   if any(np.linalg.norm(point-o)<.45*(d+r) for o,r in sites):continue
   sites.append((point,d))
   color=s.r.choice(['624838','bc9d7b','64625b','88715d','baac92','574e44','aa8573'])
   rock=s.stone([0,0,0],[d,d*U(.56,.88),d*U(.42,.88)],4 if d>.117*L else 3,'smooth',U(-1.5,1.5),tone=color,tag=5)
   radial=point-[0,0,H*.49]
   rock+=point-radial*(.172*d/np.linalg.norm(radial))-[0,0,.318*d]
   if len(sites)>=123:break
 if k in (51,56,112):
  centre=np.array([0,0,.48*np.ptp(q[:,2])])
  a=q-centre
  b=a/np.linalg.norm(a,axis=1)[:,None]
  p=np.zeros(len(q))
  for i in range({51:85,56:58,112:24}[k]):
   n=b[s.r.integers(len(q))]
   r=U(.043,.13)*(1.48 if k==112 else 1)
   p=np.maximum(p,U(.04,.246)*exp(-(2*(1-np.minimum(b@n,1))/r**2)**2))
  q-=a*(p*np.clip(2.8*z,0,1))[:,None]
 if k in (49,52,55,60,61):
  # Radial clipping produces a broken face with an identifiable fresh core.
  c=[0,0,.48*H];a=q-c
  v=(a@np.array([.33,-.85,.61]))/L
  q[:]=c+a/np.maximum(1,v/(.305+.024*x+.0025*sin(36*y+22*x)))[:,None]
  if j==4 or (k==49 and j==0):
   q[:,1]+=(.102 if j==4 else .054)*D*exp(-((x-.11+.22*z+.027*sin(13*z))/.032)**2)*np.clip(-3*y,0,1)
 if k==62:
  q[:,1]*=1+.085*sin(16*z+2*x+j)+.027*sin(48*z+4*x)
  q[:,2]+=H*(.041*sin(5*x+j)+(.256 if j==3 else .034)*x)
 if k==58:q[:,0]+=.084*L*sin(z*4+y*2+j)
