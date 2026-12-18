"""Understorey geometry. Grow in cm with Z up, then centre and export in metres."""
from catalog import *
import numpy as np
from numpy import sin,cos,pi,exp,stack
from scipy.ndimage import gaussian_filter as smooth
from scipy.interpolate import CubicSpline
Z=np.array([0.,0.,1.])
def vec(a):return np.array([cos(a),sin(a),0.])
def col(h):return (np.array(list(bytes.fromhex(h)))/255)**2.2
def unit(p):return p/np.maximum(1e-12,np.linalg.norm(p,axis=-1,keepdims=True))
def grid(n,m):
 k=np.arange(n*m).reshape(n,m)[:-1,:-1].ravel()
 return np.vstack([np.stack([k,k+m,k+1],1),np.stack([k+1,k+m,k+m+1],1)])
def uv(tile,x,y):
 x,y=np.broadcast_arrays(x,y)
 return stack([(.022+.956*x+tile%2)/2,(.022+.956*y+tile//2)/2],-1)
def row(v):return v[...,None]
def scene(mode):
 R=np.random.default_rng(8265+mode*374);u=R.uniform;pick=R.choice
 parts={};pieces=[];count=0
 def put(name,p,c,tile=0,st=None,faces=None):
  n,m=p.shape[:2]
  if faces is None:faces=grid(n,m)
  if st is None:st=uv(tile,np.linspace(0,1,m)[None,:],np.linspace(0,1,n)[:,None])
  if isinstance(c,str):c=col(c)
  c=np.broadcast_to(c,p.shape).copy()
  pieces.append((name,p.reshape(-1,3),st.reshape(-1,2),c.reshape(-1,3),faces))
 def finish(x=0,y=0,flat=False):
  nonlocal count
  count+=1
  floor=min(p[:,2].min() for _,p,*_ in pieces)
  for name,p,st,c,f in pieces:
   p=p+[x,y,-floor if flat else 0]
   parts.setdefault(name,[]).append((p*.01,st,c,f))
  pieces.clear()
 def tube(name,p,r,c,sides=8,tile=1,grain=0):
  p=np.asarray(p);n=len(p);r=np.broadcast_to(r,(n,))
  t=unit(np.gradient(p,axis=0));a=np.eye(3)[np.argmin(abs(t[0]))];A=[]
  for v in t:
   a=unit(a-v*np.dot(a,v));A.append(a)
  A=np.array(A);B=np.cross(t,A)
  th=np.linspace(0,2*pi,sides+1)[None,:]
  d=row(cos(th))*A[:,None]+row(sin(th))*B[:,None]
  k=1+grain*sin(th*5+np.linspace(0,4,n)[:,None])
  q=p[:,None]+d*row(r[:,None]*k)
  f=grid(n,sides+1)[:,::-1]
  end=np.array([[0,i+1,i] for i in range(1,sides-1)])
  f=np.vstack((f,end,end[:,::-1]+(n-1)*(sides+1)))
  if isinstance(c,str):c=col(c)
  if c.ndim==2:c=c[:,None,:]
  put(name,q,c*row(.92+.085*cos(th*3)),tile,faces=f)
 def oval(name,p,scale,c,n=10,m=6,tile=3,basis=None):
  v,t=np.meshgrid(np.linspace(0,2*pi,n+1),np.linspace(-pi/2+.002,pi/2-.002,m))
  q=stack([cos(t)*cos(v),cos(t)*sin(v),sin(t)],-1)*scale
  if basis is not None:q=q@basis
  put(name,q+p,c,tile,faces=grid(m,n+1)[:,::-1])
 def foot(n,r,h):
  for j in range(n):
   a=j*2.4;D=vec(a);v=np.cross(Z,D)
   t=np.linspace(0,1,9)
   p=row((.15+t**2)*r*u(.62,1.17))*D+row(h*(1-t)**2+.06)*Z+row(sin(t*5)*r*.13)*v
   tube('Re',p,np.linspace(.16*r,.022,9),pick(['795036','8f6238','5b3824']),6,2)
 def roll(a,r,h,offset=0):
  D=vec(a);V=vec(a+pi/2);base=D*offset
  t=np.linspace(0,1,40)
  p=base+row(t*h)*Z+row((1-cos(pi*t))*.114*h)*D+row(.47*sin(pi*t))*V
  k=np.linspace(0,pi*3.55,99)
  radius=r*(1-.917*k/k[-1])
  p=np.vstack((p,p[-1]+row((radius*cos(k)-r))*D+row(radius*sin(k))*Z))[np.r_[0:40,41:139]]
  n=len(p)
  rad=np.r_[np.linspace(r*.134,r*.099,40),np.linspace(r*.108,r*.036,n-40)]
  colors=np.linspace(col('986232'),col('b1d853'),n)
  colors[18:]=np.linspace(col('73aa36'),col('bedc51'),n-18)
  tube('Dot',p,rad,colors,13,1,.048)
  # Folded leaflets clasp both sides of the spiral.
  for j in range(25,n-3,2):
   T=unit(p[j+1]-p[j-1]);N=unit(np.cross(V,T))
   for sign in [-1,1]:
    v,t=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,9))
    L=r*u(.52,.85)*(1-.71*j/n)
    s=sign*V
    q=p[j]+L*(row(t*.74+v*.17*sin(pi*t))*T+row(.19*sin(pi*t)+.56*t)*s+row(.21*t+.17*sin(pi*t)+.08*v)*N)
    put('LaCuon',q,col('a6cf3c')*row(.51+.62*t+.09*cos(v*pi)))
  for j in range(int(105*h/37)):
   i=R.integers(1,n-2);T=unit(p[i+1]-p[i-1]);th=u(0,2*pi)
   d=V*cos(th)+unit(np.cross(V,T))*sin(th)
   start=p[i]+d*rad[i]*.72;L=u(.22,.89)*r/3
   tube('Vay',[start,start+L*(d*.31+T*.31),start+L*(d*.33+T*.76)],np.array([.042,.082,.005])*r/3,pick(['b98947','eac37b','a67239']),4,2)
 def frond(a,length,reach,rise,drop,age,start=0):
  D=vec(a);V=vec(a+pi/2);n=78;t=np.linspace(0,1,n)
  k=u(-.18,.18)
  p=row(reach*(.37*t+.63*t**1.54)+start)*D+row(rise*sin(t*1.59)-drop*t**2.77)*Z+row(length*k*t*t+.49*sin(t*6))*V
  p[:,2]+=.43
  axis=unit(np.gradient(p,axis=0))
  veins=col(['9ab343','93a540','a28638','9a6331'][age])
  rad=.025+length*.005*(1-t)**.91
  tube('Cuong',p,rad,np.linspace(col('76532b'),veins*1.26,n),9,1,.06)
  b=col(pick([['93c936','a4d144'],['539833','548e38','609734','437e2f'],['899432','bba637','a49739'],['9e6130','b8813a','8b4c28']][age]))
  for sign in (-1,1):
   pairs=int(np.clip(length*.47,13,29))
   for j in range(pairs):
    l=(j+.32*(sign==1)+u(-.085,.085))/pairs
    q=.178+.809*l
    ix=q*(n-1);i=int(ix);C=p[i]+(p[i+1]-p[i])*(ix-i)
    if age==3 and u()<.16:continue
    T=axis[i];N=unit(np.cross(T,V))
    tilt=.28*sin(l*5+a)+.15*sign+.4*l*l
    lateral=unit(np.cross(N,T))*cos(tilt)+N*sin(tilt)
    N=unit(np.cross(T,lateral))
    size=length*.138*(.45+.72*sin(pi*(.19+l*.81))**.7)*(1-.78*l**5)*u(.93,1.06)
    width=length/pairs*.255*(.86+.26*sin(pi*l))*(1-.53*l**6)
    v,t0=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,21))
    margin=(.63*(1-t0)**1.22+.61*sin(pi*t0)**.78+.009)
    margin+=.29*exp(-((t0-.13)/.078)**2)*np.maximum(v,0)
    margin*=1+(.064*cos(t0*pi*19)+u(-.04,.04,t0.shape))*abs(v)**2
    if age>1 and u()<.49:margin*=1-u(.34,.83)*exp(-((t0-u(.26,.83))/.069)**2)*np.maximum(v*pick([-1,1]),0)
    x=margin*v*width
    twist=u(-.23,.29)
    y=size*(t0*(.92-.21*l)+.034*sin(pi*t0))
    out=(.31+.57*l)*size*t0**1.42+.25*x
    z=size*(.15*sin(t0*2.66)-(.135+.21*(age==3))*t0**2)+width*(.22*abs(v)+twist*v*sin(t0*4)+.063*sin(18*t0+sign)*v*v)
    surf=C+row(out+x)*T+row(sign*(y-.38*x))*lateral+row(z)*N
    c=b*row((.65+.48*t0+.16*abs(v))*u(.79,1.16))
    if age>1:
     damage=np.clip((t0+R.normal(0,.085,v.shape)+.24*abs(v)-u(.68,1.3))*3.8,0,1)
     c=c*row(1-damage)+row(damage)*col('9a5525')
    c[:,3]=veins*(.91 if age<2 else 1.)
    put('Phien',surf,c,faces=grid(*v.shape)[:,::sign])
    if age==2 and j%2==0:
     for m in [5,8,11,14]:
      for side in [2,4]:
       oval('BaoTu',surf[m,side]-.036*N,[.081,.068,.053],'98501d',6,4,2)
  # Tapered terminal pinna.
  v,t=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,16))
  q=p[-2]+row(axis[-1]@axis[-1]*t*length*.069)*axis[-1]+row(v*width*sin(pi*t)**.76)*lateral+row(.14*abs(v))*N
  put('Phien',q,b)
 if mode<3:
  foot(17,2.15,3.3)
  oval('ThanRe',[0,0,.93],[1.86,1.79,1.31],'6c4525',24,10,2)
  for j in range(23):
   A=vec(j*2.4);W=vec(j*2.4+pi/2)
   v,t=np.meshgrid(np.linspace(-1,1,6),np.linspace(0,1,10))
   sheath=row((1.32+.24*sin(pi*t)+.41*t))*A+row(.36*(1-t**3)*v)*W+row(.41+u(1.14,3.12)*t)*Z
   put('Vay',sheath,['895326','a3642d','704120'][j%3],2)
  if mode==0:
   for a,r,h in [(.2,3.26,33),(2.98,2.48,23),(1.53,1.48,14)]:roll(a,r,h,1.1)
   for a in [3.44,5.65]:frond(a,21,15,16,11,0,1)
  else:
   for j in range(13 if mode==1 else 10):
    a=2.398*j+.45+u(-.19,.19);f=j/12
    reach=u(41,51)*(1-.69*f**1.8);rise=u(19,27)+f*29
    age=(0 if j>10 else 1) if mode==1 else (3 if j<3 else 2 if j<8 else 1)
    if mode==2:rise*=.83
    end=rise*(.15+.73*f)*u(.73,1.07) if age<3 else 3.2
    frond(a,(reach+.69*rise)*.96,reach,rise,rise-end,age,1.12)
   roll(.12,2.73,41 if mode==1 else 26)
  finish()
 if mode==3:
  foot(17,2.88,3.1)
  for j in range(13):
   a=j*2.4;D=vec(a);O=D*u(.55,5)
   height=u(4,10);base=O+D*u(1,3)+Z*height
   tube('Be',[O,O+Z*height*.43,base],[.38,.27,.13],'929341',7)
   for k in range(8):
    f=k/8;A=a+k*2.4+u(-.46,.46);D=vec(A);V=vec(A+pi/2)
    L=u(22,49)*(1-.42*f)
    old=k>=6
    s=np.linspace(0,1,38);ang=u(.06,.43)+s**1.32*(u(.81,2.87) if not old else u(2.42,3.24))
    q=O+(base-O)*(1-f*.92)+L*row(1+s*.04)*(row(np.cumsum(sin(ang)))*D+row(np.cumsum(cos(ang)))*Z)/len(s)
    q+=row(u(-.13,.16)*s*s*L)*V
    q[:,2]=np.maximum(.18+.23*s,q[:,2])
    v,t=np.meshgrid(np.linspace(-1,1,7),s)
    w=u(.37,.94)*(.79+.46*sin(t*pi))*(1-t**1.36)**.86+.003
    N=unit(np.cross(np.gradient(q,axis=0),V))[:,None,:]
    twist=t*u(-1.25,1.4)+u(-.39,.39)
    leaf=q[:,None]+V*row(v*w*cos(twist))+N*row(w*(abs(v)*.26+v*sin(twist)+.07*sin(18*t)*v**2))
    c=col(pick(['54902e','6e9e31','8bb639','769327','478638']) if not old else pick(['ad8737','978245','beab53']))
    fade=np.clip((t-u(.63,1.02))*5,0,1)
    put('Phien',leaf,c*row((1-fade)*(.71+.41*t+.17*abs(v)))+col('b58a42')*row(fade))
   if j in (0,3,5,9):
    D=vec(a+.35);h=u(46,61);t=np.linspace(0,1,23)
    p=O+row(t*h)*Z+row(14*t*t)*D
    tube('Bong',p,.124-.093*t,'a3a441')
    for k in range(8):
     b=p[-9+k];E=vec(k*2.4+a);V=vec(k*2.4+a+pi/2);L=(10-k*.79)*u(.67,1.09)
     t=np.linspace(0,1,9)
     path=b+L*(row(t*.65)*E+row(t-.23*t*t)*Z)
     tube('Bong',path,np.linspace(.036,.009,9),'b1ac5a',5)
     for i in range(3,9):
      d=unit(E*.62+Z+V*(-1)**i*.46)
      oval('HatCo',path[i]+d*.31,[.094,.078,.39],pick(['b09c51','c8bc70','a37c3a']),6,5,1,[unit(np.cross(V,d)),unit(np.cross(d,np.cross(V,d))),d])
      tube('Rau',[path[i]+d*.51,path[i]+d*1.38],[.014,.003],'c2a355',4)
  finish()
 if mode in (4,5,6):
  from scipy.ndimage import map_coordinates
  ray=mode==4;mon=mode==5;dong=mode==6
  foot(23,4.6,4.7)
  oval('ThanRe',[0,0,1.4],[3.38,3.29,2.24],'63512a',24,12,2)
  # Alocasia has an open basal sinus. Colocasia is peltate and has a
  # basal apron behind the petiole. Phrynium has long folded flanks.
  for j in range(9 if dong else 7):
   a=j*2.4+(.69 if ray else .03)+u(-.21,.21);D=vec(a);V=vec(a+pi/2)
   f=j/8;old=j<2
   size=u(.87,1.07)*(.91+.19*sin(f*pi))
   L=(43 if dong else 39 if ray else 31)*size
   H=(31+43*f if dong else 29+44*f if ray else 26+35*f)*size
   reach=(28-24*f)*size+(1 if j%2 else -1)*2.05
   t=np.linspace(0,1,37)
   P=row(2+reach*t**1.67)*D+row(H*t)*Z+row(sin(t*pi)*u(-3,3))*V
   stem=col(pick(['708537','7c9b46','96aa4c'] if not mon else ['809044','84624a','6c8c49']))
   tube('Cuong',P,(1.28-.73*t)*size*(.68 if dong else 1),np.linspace(col('62472a'),stem*1.26,len(t)),13,1,.031)
   # Sheath enfolds the lower part of each petiole.
   d,t=np.meshgrid(np.linspace(-1,1,16),np.linspace(0,1,14))
   arc=d*(2.35-1.34*t)
   sheath=P[:14,None]+row(size*(1.71-.97*t))*(row(cos(arc))*D+row(sin(arc))*V)
   put('Be',sheath,stem*row(.78+.41*t+.34*d**4),1)
   v,t=np.meshgrid(np.linspace(-1,1,45),np.linspace(0,1,109))
   if ray:
    x=t-.342*sin(abs(v)*pi*.54)**1.75*(1-t)**4
    w=.38*(.665*(1-t)+.64*sin(pi*t)**.76)*(1-t**3)**.38
    w+=.042*exp(-((t-.06)/.14)**2)
    x+=.043*abs(v)**.68*sin(pi*t)
   elif mon:
    x=(t-.25)*4/3
    w=.485*sin(pi*t**.82)**.68*(1-.34*t)
    x+=.069*(1-abs(v))**2*exp(-(t/.092)**2)
   else:
    x=t+.061*sin(pi*t)*abs(v)
    w=.24*sin(pi*t**.87)**.74*(1-.27*t)
   w+=.001
   w*=1+.064*v+.036*sin(22*t+a+v)+.021*sin(58*t+v*3+a)*v*v
   folds=sin(13*t+v*2+a)*.024+sin(35*t+v*3+a)*.008
   cup=(.098 if ray else -.114 if mon else .065)
   z=cup*v**2+.052*v*sin(5*t+a)+folds*abs(v)**2
   if ray:z*=1-.88*t**3
   else:z*=sin(pi*t)**.64
   # Split a few dry margins along veins instead of stamping a cutout.
   shade=np.ones_like(t)
   for _ in range(5 if old else 1):
    side=pick([-1,1]);edge=side*v
    slit=t-u(.19,.86)-.128*(edge-.89)
    split=np.clip((edge-u(.48,.79))*4,0,1)
    z+=split*.023*np.sign(slit)*exp(-(slit/.029)**2)
    shade-=.42*split*exp(-(slit/.012)**2)
    w*=1-split*exp(-(slit/.009)**2)*u(.14,.33)
   angle=(.19+1.21*f if dong else -.26+1.01*f if ray else -.48+.66*f)+u(-.11,.12)
   # Integrate an arched midrib, curving down under the apical weight.
   bend=u(.75,1.11) if not mon else u(.6,.98)
   A=(sin(angle)-sin(angle-bend*x))/bend
   B=(cos(angle-bend*x)-cos(angle))/bend
   blade=P[-1]+L*(row(A)*D+row(B)*Z+row(v*w+.047*sin(4*x)*x)*V+row(z)*(row(cos(angle-bend*x))*Z-row(sin(angle-bend*x))*D))
   if blade[:,:,2].min()<1:
    blade[:,:,2]+=(1-blade[:,:,2].min())*np.clip(x,0,1)**2
   base=col(pick(['3d7a32','438440','548933','579542'] if not mon else ['4a8c52','408344','5d9c53','579653']))
   if j>=6:base*=np.array([1.48,1.25,.85])
   c=base*row((.88+.1*v+.091*sin(7*t+a)+.068*cos(v*23+t*11)+.12*t)*shade)
   border=np.clip((abs(v)-.91)*9,0,1)
   c+=row(border)*col('7f932c')*.34
   if old:
    rust=smooth(R.normal(size=t.shape),(3.4,2.2))
    damage=np.clip((.51*border+t**19+2.27*rust-.42)*2.4,0,1)
    c=c*row(1-damage)+row(damage)*col('b08b32')
    c*=row(1-.55*np.clip((rust-.145)*9,0,1))
   # With structural splits, remove triangles crossing the fissure.
   faces=grid(*v.shape)
   if old or dong:
    flat=blade.reshape(-1,3)
    sides=np.linalg.norm(flat[faces]-flat[faces[:,[1,2,0]]],axis=-1)
    faces=faces[sides.max(1)<L*.058]
   put('Phien',blade,c,faces=faces)
   mid=col('a5be50' if not mon else 'acc868')
   radii=np.linspace(.316 if not dong else .232,.026,len(t))*size
   if mon:radii*=np.clip(np.arange(len(t))/26+.038,.038,1)
   tube('Gan',blade[:,22],radii,mid,8)
   for sgn in [-1,1]:
    starts=np.linspace(.035,.866,26 if dong else 8)
    for index,start in enumerate(starts):
     v1=np.linspace(0,.982,19)
     end=min(.989,start+(.135 if dong else .212)*(1-.6*start))
     if mon and index<3:start,end=.25,[.032,.154,.29][index]
     if ray and index==0:start,end=.001,.02
     tx=start+(end-start)*v1**1.26
     lookup=[tx*108,(1+sgn*v1)*22]
     path=stack([map_coordinates(blade[:,:,d],lookup,order=1) for d in range(3)],-1)
     thick=(.064 if dong else .19 if index<4 else .128)*size
     tube('Gan',path,thick*(1-.93*v1),np.linspace(mid*.86,base*1.39,len(path)),5)
  t=np.linspace(0,1,30);P=row(t*(34 if mon else 49))*Z+row(t**2*6.71)*V
  tube('Dot',P,1.06-.53*t,'88a436',10)
  v,t=np.meshgrid(np.linspace(0,1,25),np.linspace(0,1,46))
  th=v*8.72+t*2.26
  q=P[-1]+row((25 if mon else 31)*t-3.3*v*t)*Z+row(8.42*t*t)*D
  q+=row((.41+1.35*sin(pi*t)**.81)*(1-.53*v))*(row(cos(th))*V+row(sin(th))*D)
  put('Dot',q,col('97bc42')*row(.66+.41*t+.23*v),1)
  finish()
 def drupe(x,y,a,L,B,H,tone,kind):
  D=vec(a);V=vec(a+pi/2)
  th,t=np.meshgrid(np.linspace(0,2*pi,101),np.linspace(-pi/2+.001,pi/2-.001,79))
  irregular=smooth(R.normal(size=t.shape),(2.3,1.35),mode=('reflect','wrap'))
  fine=smooth(R.normal(size=t.shape),(.61,.58))
  h=sin(t);w=cos(t);scale=1+.042*cos(th*3+.28*h)+.041*irregular
  c=col(tone)*row(1+.16*irregular+.047*fine+.093*sin(th*2))
  if kind in ('pit','tram'):
   scale*=1-.225*h**2
   if kind=='pit':
    phase=3*th+.096*sin(8*t)+.041*fine
    depth=exp(-(cos(phase*.5)/.091)**2)
    scale*=1+.106*cos(phase)-.115*depth+.084*irregular+.032*fine+.042*cos(22*th+sin(14*t))
    c*=row(.91+.37*cos(phase)-.73*depth+.35*fine)
   else:
    wax=np.clip(smooth(R.normal(size=t.shape),(5,7))*6.3+.39+fine*.13,0,1)
    c+=col('3e405d')*row(wax*.62)
    c*=row(1-.5*exp(-((h+.97)/.041)**2))
    c+=row(np.maximum(0,fine-1.11))*col('cf9a63')
  if kind=='lim':
   w=w**.69
   h=np.sign(h)*abs(h)**.93
   scale*=1-.072*cos(2*th)
   scale*=1+.038*sin(5*t+th)
   groove=np.hypot(h*.94,cos(th)*w)
   c*=row(.89+.28*abs(h)+.19*sin(4*th+3*t)+.25*fine)
   c+=col('af6431')*row(.33*exp(-((groove-.82)/.051)**2))
   scale*=1-.052*exp(-((groove-.82)/.039)**2)
  if kind=='rot':
   dist=np.hypot((h-.22)*1.46,(th-1.95)*.87)+.31*irregular+.038*fine+.048*sin(12*th+t*7)
   wound=np.clip((.79-dist)*3.3,0,1)
   bruise=np.clip((1.21-dist)*2.17+irregular,0,1)
   scale*=1+.24*irregular+.043*fine-.63*wound+.052*cos(10*th+sin(t*7))
   c*=row((1-.77*bruise)*(1-.44*wound)*(.91+.38*fine))
   c+=col('c58739')*row(.47*exp(-((dist-.69)/.08)**2))
   for _ in range(15):
    dz=(h-u(-1,1))**2+(th-u(0,pi))**2
    dent=exp(-dz/u(.004,.13))
    scale-=.083*dent;c*=row(1-.83*dent)
  q=row(h*L)*D+row(B*w*scale*cos(th))*V+row(H*w*scale*sin(th))*Z
  if kind=='lim':q+=row(.11*h**2)*V+row(.09*h)*Z
  if kind=='rot':q[:,:,2]=np.maximum(q[:,:,2],-H*.61+.042*fine)
  for values in (q,c):
   delta=values[:,-1]-values[:,0]
   for edge in range(5):
    blend=(5-edge)/10
    values[:,edge]+=blend*delta;values[:,-1-edge]-=blend*delta
  q[:,-1]=q[:,0]
  # Close both polar rings.
  f=grid(*t.shape)[:,::-1]
  ends=np.array([[0,i+1,i] for i in range(1,99)])
  f=np.vstack((f,ends,ends[:,::-1]+(len(t)-1)*101))
  put({'pit':'Hach','lim':'Hat','tram':'VoQua','rot':'QuaMuc'}[kind],q,c,st=uv(2 if kind=='pit' else 3,.5+.477*np.sin(th+.64),.5+.952*t/pi),faces=f)
  if kind=='lim':
   h0=q[12,31]-.022*Z
   oval('Ron',h0,[.181,.092,.057],'8e5528',16,9,1,[V,D,Z])
   oval('Ron',h0+.036*Z,[.107,.043,.027],'e5b875',12,7,1,[V,D,Z])
  elif kind=='rot':
   for i in range(19):
    I=R.integers(34,56);J=R.integers(22,40)
    p=q[I,J];N=unit(p)
    if dist[I,J]>.61:continue
    oval('Thit',p,[u(.17,.32),u(.14,.29),u(.098,.23)],pick(['7e3613','b05b1c','995220']),10,7,2)
    if i%3==0:oval('Hat',p+.18*N,[.29,.17,.14],'472216',14,8)
   for i in range(28):
    k=R.integers(25,60);j=R.integers(18,45)
    if abs(dist[k,j]-.76)>.18:continue
    v,z=np.meshgrid(np.linspace(-1,1,6),np.linspace(0,1,9))
    C=q[k,j];N=unit(C)
    edge=C+row(v*.13*(1-.81*z))*V+row(.23*z-.076)*D+row(.24*z**2+.037*sin(v*4)-.09)*N
    put('Vay',edge,pick(['a45920','82330f','c77323']),2)
  if kind=='rot':
   for i in range(61):
    k=R.integers(19,63);j=R.integers(5,46)
    if not .54<dist[k,j]<1.09:continue
    C=q[k,j];N=unit(C)
    P=C+row(np.linspace(-.05,.063,6))*N+row(np.linspace(0,u(-.21,.23),6))*D
    tube('Xo',P,np.linspace(.024,.003,6),pick(['d39750','895122','ddac67']),4,2)
   for k in [15,28,51]:
    for j in range(21):
     x0=R.integers(k-5,k+5);y0=R.integers(8,17)
     p=q[x0,y0];N=unit(p)
     oval('Dom',p,np.array([.047,.043,.051])*np.float64(u(.3,1.37)),pick(['544c2a','817a47','7f5922']),6,4,2)
  if kind in ('rot','tram'):
   start=-D*L
   oval('Dai',start,[.135,.245,.238],'70532d',14,9,2,[D,V,Z])
   for i in range(6):
    N=V*sin(i*pi/3)+Z*cos(i*pi/3)
    E=np.cross(N,D)
    b,t0=np.meshgrid(np.linspace(-1,1,6),np.linspace(0,1,8))
    put('Dai',start+row(.39*t0+.084)*N+row(.156*t0*t0-.031)*D+row(b*.14*sin(pi*t0))*E,'82602c',2)
   T=np.linspace(0,1,15)
   p=start-row(T*.54)*D+row(.19*T**2)*Z+row(.091*sin(pi*T))*V
   tube('Cuong',p,.088+.041*T**4,'84613a',9,2,.1)
  finish(x,y,True)
 if mode==7:
  drupe(-1.9,.77,-.59,2.41,1.32,1.27,'382343','tram')
  drupe(2.19,1.82,2.93,2.22,1.26,1.24,'382e46','tram')
  drupe(.89,-1.73,.46,1.92,.821,.86,'bc884e','pit')
 if mode==8:
  # A broken valve from a woody legume, containing shallow seed impressions.
  D=vec(.18);V=vec(.18+pi/2)
  v,t=np.meshgrid(np.linspace(-1,1,42),np.linspace(0,1,138))
  width=(1.48+.46*sin(pi*t)-1.41*t**6)*(.96+.032*sin(19*t+v)+u(-.018,.018,t.shape))
  x=(t-.5)*13+.27*sin(v*14)*exp(-t*17)+u(-.23,.23,v.shape)*exp(-t*19)
  y=width*v+.61*sin(pi*t)
  depress=sum(exp(-((t-i)/.093)**2-(v/.6)**2) for i in [.16,.395,.646,.863])
  ridge=abs(v)**8
  z=.56*v*v+.88*(t-.63)**2+.22*ridge+.095*cos(15*t+v)-.385*depress
  q=row(x)*D+row(y)*V+row(z)*Z
  back=q-row(.32+.23*(1-ridge))*Z
  put('VoDau',q,col('bd884e')*row((1-.62*ridge-.49*depress+.077*cos(t*76))*(1+.102*cos(v*33+t*2))),2)
  put('VoDau',back,'613921',2,faces=grid(*v.shape)[:,::-1])
  for cuts in [np.s_[:,0],np.s_[:,-1],np.s_[0,:],np.s_[-1,:]]:
   put('VoDau',stack([q[cuts],back[cuts]],1),'6f4526',2)
  for side in [0,-1]:tube('Mep',q[:,side],.093,'784523',7,2)
  finish(0,2.51,True)
  for x,y,a,c in [(-4.83,-1.7,.66,'602c1d'),(-1.05,-.5,-.89,'763a22'),(1.93,-2.08,1.74,'49251b'),(4.22,.014,-.41,'804120')]:
   drupe(x,y,a,u(1.14,1.35),u(.83,.992),u(.37,.47),c,'lim')
 if mode==9:
  drupe(0,.45,.19,2.63,2.36,2.16,'d08024','rot')
  for i,(x,y) in enumerate([(-2.4,-1.11),(-1.93,-2.14),(.23,-2.96),(2.9,-2.24),(3.13,-.54),(3.98,-.69),(-2.35,2.15)]):
   a=u(0,6.28);D=vec(a);V=vec(a+pi/2)
   if i%3:
    v,t=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,16))
    p=row(1.1*t+.085*sin(v*12)*t+u(-.036,.036,t.shape))*D+row(.51*v*(.37+.59*sin(pi*t)))*V+row(.21*v*v+.216*sin(5*t)+u(-.051,.051,t.shape))*Z
    put('Vay',p,'9d4c12',2);put('Vay',p-.064*Z,'602915',2)
    for cuts in [np.s_[:,0],np.s_[:,-1],np.s_[0,:],np.s_[-1,:]]:
     put('Vay',stack([p[cuts],p[cuts]-.064*Z],1),'794218',2)
   else:oval('Hat',np.zeros(3),[.39,.24,.15],'522917',18,9,3,[D,V,Z])
   finish(x,y,True)
 allp=np.vstack([p for group in parts.values() for p,*_ in group]);lo=allp.min(0);hi=allp.max(0)
 center=(lo+hi)*.5;center[2]=lo[2]
 for group in parts.values():
  for p,st,c,f in group:
   p-=center
   c*=.52+.48*np.clip(p[:,2:]/(.28*(hi[2]-lo[2])),0,1)
   np.clip(c,.001,1,out=c)
   assert np.isfinite(p).all() and f.max()<len(p)
 return parts,count
