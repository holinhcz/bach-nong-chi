"""Patch geometry with a sampled upper surface. All clasts are seated on it."""
from outcrops import *

def patch(s,L,D,H,tone,n=22):
 k,j=s.k,s.j
 p,f=cube(n)
 x,y,t=p.T
 # A curved longitudinal axis with irregular edges and tapered ends.
 narrow={67:.57,87:.39,111:.65,114:.47,99:.28,100:.38}.get(k,.4)
 phase=j+k*.71
 b=1-narrow*abs(x)**3+.123*sin(5*x+phase)+.07*sin(13*x+.71*phase)+.045*sin(27*x+j)
 u=.5*L*x
 v=.5*D*(y*b+(.176 if k in (67,111,114) else .082)*sin(3*x+j)+.08*cos(8*x))
 # A shear along the transverse coordinate preserves the grid orientation.
 u+=L*(.032*sin(8*v/D+phase)+.007*cos(21*v/D+phase))
 z=(1-abs(x)**5)*(1-abs(y)**4)
 z*=np.maximum(.31,1+.19*sin(7*x+3*y+j)+.101*sin(13*y-11*x)+.09*cos(17*x+19*y))
 if k==67:z*=1-.57*exp(-((x+.22)**2+(y-.09)**2)*8)
 if k==87:z*=1-.72*exp(-((y-.23*sin(5*x+j))/.155)**2)
 if k==111:z*=.86+.24*sin(11*y+3*x)
 if k in (99,100):z*=1-.37*exp(-((y-.27)/.29)**2)
 if k==100:z*=.48+1.21*exp(-((x-.19)**2+(y+.19)**2)*4)
 if k==114:z*=.89-.41*exp(-((x-.16)**2+(y+.27)**2)*8)
 q=np.stack([u,v,H*(.085+z)*(.5+.5*t)],1)
 # Remove the unnecessary vertical subdivisions of the four side walls.
 take=(abs(t)==1)
 pts=q[take];idx=np.full(len(t),-1,int);idx[take]=np.arange(len(pts))
 fs=list(idx[f[take[f].all(1)]])
 for cond,order in [(y==-1,x),(x==1,y),(y==1,-x),(x==-1,-y)]:
  a,c=[idx[cond&(t==side)][np.argsort(order[cond&(t==side)])] for side in (-1,1)]
  for i in range(n):fs.extend([(a[i],a[i+1],c[i+1]),(a[i],c[i+1],c[i])])
 s.put(pts,np.array(fs),[0,0,0],tone,tag=1)
 # Interpolate points directly in triangles, including deformed boundaries.
 top=idx[f[(t[f]==1).all(1)]]
 top=pts[top]
 def surface(a,b):
  A,B=np.clip((np.array([a,b])+1)*n/2,0,n-.00001)
  i=int(A);h=int(B);A-=i;B-=h
  u,v,w=top[h*n+i+(0 if A>=B else n*n)]
  return u+(v-u)*max(A,B)+(w-v)*min(A,B) if A>=B else u+(v-u)*A+(w-u)*(B-A)
 return surface

def shell(s,loc,d,idx):
 # Fan-shaped, ribbed valve. Alternating valves expose their concave interiors.
 n=10;p,f=cube(n)
 x,y,z=p.T
 l=.5+.5*y
 a=x*1.12
 rho=(.16+.84*l)*(1+.048*cos(a*10))
 u=.57*rho*sin(a);v=.95*rho*cos(a)-.42
 w=.25*(1-((rho-.46)/.55)**2)*(1-.69*x*x)+.024*cos(a*10)*l+.038*z
 q=np.stack([u,v,w],1)*d
 if idx%3==1:rotate(q,pi,0)
 rotate(q,s.r.uniform(-.45,.45),1);rotate(q,s.r.uniform(0,pi*2))
 q[:,2]-=np.quantile(q[:,2],.29)
 s.put(q,f,loc,s.r.choice(['efdbc0','cf9e73','f7e6ca','b67956']),tag=2)

def deposit(s):
 k,j=s.k,s.j;R=s.r;U=R.uniform
 rocky=k in (67,87,111)
 plain=k in (77,96,97,98)
 r={77:.061,96:.019,97:.039,98:.059,99:.049,100:.009,114:.048}.get(k,.06)
 if rocky:
  L=[1.05,1.51,1.27,1.87,1.46][j]*{67:1,87:1.13,111:.61}[k]
  D=L*([.71,.61,.83,.43,.67][j] if k!=87 else [.59,.48,.64,.55,.81][j])
  r=.211*L
  height=patch(s,L,D,L*{67:.052,87:.105,111:.041}[k],{67:'755a43',87:'994728',111:'cfbf9e'}[k],32)
 elif not plain:
  L=13*r;D=r*[4.8,6.3,7.1,8.2,5.8,4.6,6.7,6.3][j]
  height=patch(s,L,D,r*{99:.42,100:.78,114:.39}[k],{99:'92877a',100:'96918b',114:'9e8364'}[k],23)
 count=([26,34,27,24,36][j] if rocky else [62,74,61,104,77,42,112,68][j])
 if k==100:count+=26
 sites=[]
 for it in range(5200):
  if len(sites)>=count:break
  d=r*U(.6 if k==96 else .76 if k==98 else .57,.998) if k in (96,97,98) else r*U(.28,1)
  if rocky and it>12:d*=.54
  if k in (99,100,114) and it>82:d*=.56
  if k==100:d*=.61
  a,b=U(-1,1,2)
  if not rocky:
   if j==0:b*=.61
   if j==1:b=b*.32+.54*R.choice([-1,1])
   if j==2:a*=.59
   if j==4:b=b*.53+.31*sin(3*a)
   if j==7:b=b*.37+.46*sin(4*a)
  if plain:
   x=a*(7.55 if j==5 else 6)*r;y=b*r*(3 if j!=6 else 3.6);z=0
   if k==77:y+=.58*r*sin(4*a+.45)+.13*x
  else:x,y,z=height(a*.89,b*.86)
  if any((x-u)**2+(y-v)**2<(.47*(d+w))**2 for u,v,w in sites):continue
  sites.append((x,y,d));idx=len(sites)
  if k==111 and idx%4!=0:
   shell(s,[x,y,z],d,idx);continue
  if k==87 and abs(b-.23*sin(5*a+j))<.16:d*=.46
  shade=None
  if k in (67,77,111,114):shade=R.choice(['887b6a','aba39a','685c4d','82654e','beb09b','535350'])
  if k==87:shade=R.choice(['56382a','703e2b','944526','783927','8e5a40'])
  if k in (99,100):shade=R.choice(['766f65','afa9a1','908b83','605e59'])
  h=d*U(.41,.79)
  if not plain:z-=min(z*.64,h*U(.22,.54))
  n=(8 if rocky else 4) if d>.6*r else (5 if rocky else 3)
  if k in (67,111,114,87):
   s.stone([x,y,z],[d,d*U(.58,.89),h],n,'smooth' if k!=87 else 'rock',U(-pi,pi),shade)
  else:
   plate(s,[x,y,z],[d,d*U(.49,.93),h],n,.096,.49,U(-pi,pi),shade)
 if plain and j in (3,6):
  # Heap additional full-size grains in stable contact with high shoulders.
  for q,f,_,_ in list(s.added)[::(4 if j==3 else 3)]:
   centre=q[q[:,2].argmax()].copy()
   d=U(.68,.86)*r
   centre[2]-=.14*d
   plate(s,centre,[d,d*.61,d*U(.48,.73)],3,.082,.421,U(-pi,pi))
 if k==77 and j in (3,6):
  # Broken chips on the exposed top surface of larger clasts.
  for q,f,_,_ in list(s.added)[::5]:
   centre=q[q[:,2].argmax()].copy()
   d=(q[:,2].max())*U(.77,1.09);centre[2]-=.12*d
   plate(s,centre,[d,d*.73,d*.43],3,.08,.37,U(-pi,pi))
