"""Three lichen habitats and four forest soil patches. Model in centimetres."""
from catalog import *
from surfaces import scan,noise,maps
import numpy as np
from numpy import sin,cos,pi,exp,stack
from scipy.ndimage import map_coordinates,gaussian_filter as smooth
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
 if tile==-1:return stack([.003+.744*x,.003+.744*y],-1)
 a,b=((0,3),(1,3),(2,3),(3,0),(3,1),(3,2),(3,3))[tile]
 return stack([(b+.02+.96*x)/4,(a+.02+.96*y)/4],-1)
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
 n=[191,185,177,193,193,199,211][mode]
 U,V=np.meshgrid(np.linspace(-1,1,n),np.linspace(-1,1,n))
 def field(a,b=None):return noise(R,U.shape,a,b)
 def sample(m,x,y):
  x,y=np.broadcast_arrays(x,y)
  coords=stack([(y+1)*.5*(m.shape[0]-1),(x+1)*.5*(m.shape[1]-1)],0).reshape(2,-1)
  if m.ndim==2:return map_coordinates(m,coords,order=1,mode='nearest').reshape(x.shape)
  return stack([map_coordinates(t,coords,order=1,mode='nearest') for t in m.transpose(2,0,1)],1).reshape(x.shape+(3,))
 relief=sample(maps(mode)[3],U,V)
 scanZ=scan(mode,'Displacement',n)
 detail=(scanZ-np.mean(scanZ))/max(9,np.std(scanZ))
 broad=field(24);medium=field(6);fine=field(1.42)
 shell=np.maximum(abs(U),abs(V))
 edge=1-np.clip((shell-.73)/.27,0,1)**2
 noise3=.58*broad+.27*medium+.121*fine
 shade=1+.067*medium+.061*fine
 wid,dep=[(15,11),(31,15),(18,7),(39,30),(38,29),(41,31),(43,35)][mode]
 if mode==1:
  # A complete bark cylinder. Blend both edges of the relief at the hidden seam.
  th=pi*U+.098*sin(V*3+.35)+.025*sin(7*V+4*U)
  r=9.18+.35*sin(3*th+V)+.285*cos(7*th+.28*V)+.239*smooth(detail,.74)+.079*medium
  r+=.86*exp(-((V+.91)/.4)**2)-.28*V
  x=r*sin(th)+.91*V;y=-r*cos(th)+.27*sin(V*3.5)
  h=15.3*(1+V)+np.maximum(V,0)**5*(.47*sin(4*th)+1.04*sin(th)+.21*detail)
  h+=np.maximum(-V,0)**8*(.13*sin(th*8)+.082*medium)
  shade*=.84+.15*V+.081*detail
 elif mode==2:
  # Fractured cambium, deep long channels and a torn end in weathered timber.
  ridge=field(1.3,16)
  k=.66*field(2,18)+.71*ridge
  end=(1.41*ridge+.44*fine+1.03*field(6,16))*U**10
  x=U*wid+end; y=V*(dep+.55*sin(6*U)+.66*medium*V**8)+.68*sin(3.5*U)
  h=5.45+1.3*cos(2.4*V)+.58*noise3+.14*smooth(detail,.62)+.25*ridge
  loss=0
  for i in range(15):
   a=u(-1,1);b=u(-1,1);spread=u(.11,.59)
   loss+=u(.46,2.3)*exp(-((V-a-.03*sin(U*6+i))/.039)**2-((U-b)/spread)**4)
  h-=loss+1.17*abs(U)**5+.52*np.maximum(-k,0)
  h=np.maximum(h,1.74+.14*fine)
  shade*=np.clip(.94-.36*loss+.07*ridge,.21,1.14)
 else:
  # Map a square grid to a rough, rounded footprint without a pole in the middle.
  wave=.035*sin(5*U+6*V)+.04*sin(9*V-3*U)+.011*medium+.004*fine
  x=wid*U*(np.sqrt(1-.429*V*V)+wave*shell**5)
  y=dep*V*(np.sqrt(1-.429*U*U)+wave*shell**5)
  if mode==0:
   h=10.4-3.21*(U**2+.87*V**2)+.64*noise3-.91*U*V+.106*smooth(detail,.62)+relief
   h+=np.minimum(0,3.23+6*U-2*V)+np.minimum(0,3.21-5*V-1.41*U)
   h-=.68*exp(-((.51*U-V+.312+.009*medium)/.032)**2)
   h=np.maximum(2.94+.068*fine,h)
  else:
   rim=np.clip((shell-.72)/.28,0,1)**1.72
   h=6.43+1.24*noise3+.217*smooth(detail,.56)+relief-3.82*rim
   if mode==3:
    h+=.68*field(14)+.23*medium+.047*fine
   if mode==4:
    level=4.14
    bowls=exp(-((U-.16)/.436)**2-((V+.12+.13*sin(U*7))/.31)**2)
    bowls+=.88*exp(-((U+.34)/.241)**2-((V-.23)/.38)**2)
    h+=.21*medium-4.13*bowls+.29*cos(13*U)
    shade*=np.clip(.32+(h-level)*.226,.25,1.04)
   if mode==5:
    h+=.63*sin(3*U+2*V)+.15*medium
   if mode==6:
    # Incised tributaries coalesce downhill. The stream spreads at its toe.
    course=.101*sin(4.86*V+.31)-.061*V+.011*medium
    s=U-course
    width=.145+.098*np.maximum(-V,0)+.009*medium
    d=abs(s)/np.maximum(.082,width)
    d=np.minimum(d,abs(s+.69*np.maximum(0,V+.27)+.032*sin(V*13))/.084+np.maximum(0,-V-.21)*5)
    d=np.minimum(d,abs(s-.87*np.maximum(0,V-.16)+.026*sin(V*14))/.096+np.maximum(0,.14-V)*7)
    depth=np.clip(.36+V*.56,.12,1)
    h=5.1+8*(1+V)+1.33*noise3+.268*smooth(detail,.67)-2.68*rim
    h-=(4.67+7.1*depth)*np.exp(-d**2.41*.82)
    h-=1.16*exp(-((d-1.37)/.34)**2)*abs(medium)
    h+=.68*exp(-((V+.71)/.21)**2-(s/.348)**2)
    shade*=np.clip(.83+.31*np.tanh(1.74*d-1.42),.52,1.1)
   h=np.maximum(1.04+.17*fine,h)
   shade*=.95+.078*detail
   shade*=1-.26*rim
 surf=stack([x,y,h],2)
 if mode==1:surf[:,-1]=surf[:,0]
 def at(x,y):return sample(surf,x,y)
 normal=unit(np.cross(np.gradient(surf,axis=1),np.gradient(surf,axis=0)))
 def frame(x,y):
  N=unit(sample(normal,x,y));E=unit(at(x+.004,y)-at(x-.004,y))
  return E,unit(np.cross(N,E)),N
 # Geometry increases in U, then V. UV image Y follows V.
 shade*=np.clip(1+.22*(h-smooth(h,1.65)),.62,1.19)
 put(['Da','VoCay','GoMuc','DatMun','Bun','DatDo','RanhXoi'][mode],surf,row(np.clip(shade,.14,1)),tile=-1,faces=grid(n,n)[:,::-1])
 if mode==1:
  for j in [0,-1]:
   pts=surf[j];center=pts[:-1].mean(0);radius=np.linspace(1,.0001,26)[:,None]
   p=center+row(radius)*(pts-center)
   p[:,:,2]+=(sin(radius*pi)*(.062*sin(U[0]*11)+.068*R.normal(size=(26,n)))) if j else 0
   fade=np.clip((1-radius)*13,.42,1)
   put('LoiGo',p,col('ba8b58')*row(fade),st=uv(4,.5+.48*radius*sin(pi*U[0]),.5-.48*radius*cos(pi*U[0])),faces=grid(26,n)[:,::1 if j==0 else -1])
 else:
  ids=np.arange(n*n).reshape(n,n)
  perimeter=np.r_[ids[0,:-1],ids[:-1,-1],ids[-1,:0:-1],ids[:0:-1,0],0]
  ring=surf.reshape(-1,3)[perimeter]
  count_rim=len(ring)
  w,t=np.meshgrid(np.linspace(0,1,count_rim),np.linspace(0,1,15))
  irregular=noise(R,t.shape,3,7)*.028+noise(R,t.shape,1.5,1.6)*.013
  if mode in (0,2):
   scale=1-.33*t**2.12+.011*sin(t*5)+.044*sin(w*38)*t
  else:scale=1-.131*t+.026*sin(t*3)
  side=ring[None,:,:]*row(scale+irregular*sin(pi*t))
  side[:,:,2]=ring[:,2]*(1-t)**.89
  side[:,-1]=side[:,0]
  if mode==0:
   side[:,:,2]+=row(np.sin(np.pi*t))[:,:,0]*(noise(R,t.shape,2,16)*.41)
   side[:,-1]=side[:,0]
  tone=['82786d','745133','744120','674128','60452e','b95127','99552f'][mode]
  c=col(tone)*row((1.01-.61*t+.21*sin(t*10+w*24)+irregular*6).clip(.28,1.3))
  # Sample narrow sections along the rim. Keeping the UV scale close to
  # the top surface avoids stretched bands on the side of the specimen.
  topRGB=maps(mode)[0]
  topCol=sample(topRGB,U.ravel()[perimeter],V.ravel()[perimeter]).astype(float)
  topCol=(topCol/255.)**2.2
  fade=np.exp(-(t/.216)**2)
  c=c*(1-row(fade))+row(fade)*topCol[None]*1.46
  for j in range(8):
   m=(count_rim-1)//8
   sl=slice(j*m,(j+1)*m+1)
   section=side[:,sl]
   uvx=np.linspace(0,1,m+1)[None,:]
   uvy=np.linspace(0,1,15)[:,None]
   if mode==2:
    st=uv(-1,.06+.87*uvx,.06+.13*uvy+.08*j)
    cc=c[:,sl]*2.62
   else:
    st=uv(2,uvx,.11+.67*uvy)
    cc=c[:,sl]
   put('Canh',section,cc,st=st)
  lower=side[-1]
  f=np.array([[i+1,i,len(lower)] for i in range(len(lower)-1)])
  put('Day',np.vstack((lower,np.zeros((1,3)))),col(tone)*.58,st=np.vstack([uv(6,.5+.39*lower[:,0]/wid,.5+.39*lower[:,1]/dep),uv(6,.5,.5)]),faces=f)
 def cup(pos,N,r,tall,body,inside,flare=.21):
  # Outer wall, raised fruiting rim, then the darker interior bowl.
  E=unit(np.cross(N,[.7,.12,.04]));F=unit(np.cross(N,E))
  theta=np.linspace(0,2*pi,12 if tall<r else 17)[None,:]
  if tall<r:
   R0=[.54,.94,1,.92,.79,.51,.019]
   z0=[-.44,.45,.91,1,.78,.65,.59]
  else:
   R0=[.38,.245,.27,.36,.51,.82,1,.89,.66,.47,.21,.018]
   z0=[-.074,.14,.32,.58,.72,.9,1,.985,.897,.815,.71,.694]
  z=np.array(z0)[:,None];a=np.array(R0)[:,None]
  warp=1+u(.04,.13)*sin(theta*3+u(0,6))+.065*sin(theta*5+z*3)+.039*sin(theta*7)
  axis=E*cos(theta[...,None])+F*sin(theta[...,None])
  path=pos+N*row(z*tall)+E*row(flare*z*z*tall)
  q=path+axis*row(a*r*warp)+N*row(r*.092*a*sin(theta*5+.3))
  c=np.linspace(col(body)*.42,col(body)*1.21,len(z))[:,None,:]
  c[len(c)//2:]=col(inside)*np.linspace(1.31,.52,len(c)-len(c)//2)[:,None,None]
  c[len(c)//2-1]=col(body)*1.34
  if tall>r:c[6:8]=col(body)*1.33
  put('Chen' if tall>r else 'DiaQua',q,c,0)
  return q
 def lobe(a,b,angle,L,width,lift,tint,level=0):
  # Wavy margin with a forked, reflexed tip. Evaluate each vertex on the
  # host rather than projecting the colony to a tangent disc.
  v,t=np.meshgrid(np.linspace(-1,1,8),np.linspace(0,1,11))
  A=angle+sin(t*3)*u(-.34,.34)
  dent=u(-.6,.6)
  end=1-.225*v**6-.217*exp(-((v-dent)/.21)**2)+.074*cos(10*v+u(0,5))
  run=t*L*end
  lat=v*width*(.19+.96*sin(pi*t*.64)**.81)*(.95+.104*sin(t*14+v*4))
  x=a+(run*cos(A)-lat*sin(A))/wid
  y=b+(run*sin(A)+lat*cos(A))/dep
  N=unit(sample(normal,x,y))
  rise=level-.026+lift*(.56*sin(t*pi)+.74*t**3+.38*abs(v)**2+.34*t*sin(v*6.9+2*t))
  rise[:,0]-=.026;rise[:,-1]-=.026
  q=at(x,y)+row(rise)*N
  c=col(tint)*row(.39+.48*t+.21*abs(v)+.22*t**8+.19*v**8+u(-.064,.065,t.shape))
  put('Thuy',q,c,0,faces=grid(*t.shape))
  # Tuck a dark lower lip under the raised margin.
  m=q[-1];k=-(.026+lift*.22)*N[-1]
  put('Vien',stack([m,m+k],0),col(tint)*.52,0)
  return q
 if mode==0:
  mask=maps(mode)[4]
  for _ in range(196):
   a,b=u(-.78,.78,2)
   if sample(mask,a,b)<.82:continue
   E,F,N=frame(a,b)
   c=at(a,b)
   for j in range(R.integers(1,5)):
    r=u(.059,.146)
    dx,dy=u(-.016,.016,2)
    cup(at(a+dx,b+dy),N,r,r*.41,'b9a958',pick(['352c20','423121','4c321f']),.06)
  for a,b,r in [(-.57,.084,1.43),(.401,-.257,1.28),(-.025,.54,1.46),(.63,.27,.9)]:
   for j in range(23):
    z=j*2.4;D=r*u(.07,.71)
    lobe(a+D*cos(z)/wid,b+D*sin(z)/dep,z,r*u(.4,.79),r*u(.16,.26),u(.08,.18),pick(['b4b89d','a1ab96','c9cbad']))
 if mode==1:
  # Several colonies of different ages wrap around the fissured trunk.
  for a,b,r in [(-.098,.014,5.53),(.123,.315,3.25),(.18,-.36,3.47),(-.18,.52,2.74),(-.205,-.39,2.34),(.44,.123,3.82),(-.55,.33,3.16),(.057,-.648,1.82),(.73,-.17,4.8),(-.72,-.378,2.17)]:
   shade0=pick(['a5b294','a9baa0','b7c5a9','a1b19b'])
   n0=int(5*r+9)
   for j in range(n0):
    theta=j*2.4+u(-.074,.074);D=r*u(.28,.62)
    size=u(.37,.71)*r
    x0=a+D*cos(theta)/wid;y0=b+D*sin(theta)/dep
    lobe(x0,y0,theta,size,size*u(.29,.48),u(.16,.41),shade0)
    if j%3!=0:
     lobe(x0,y0,theta+u(.21,.57),size*u(.67,.97),size*.24,u(.124,.33),pick(['aebbab','bbcdb5','b2bfa4']),.052)
   for j in range(n0):
    th=j*2.398;D=r*u(.07,.49)
    x0=a+D*cos(th)/wid;y0=b+D*sin(th)/dep
    leaf=lobe(x0,y0,th+u(0,2.1),u(.48,1.16),u(.24,.415),u(.14,.32),pick(['8e9978','92ad80','9cab8b']),.093)
    if j%4==0:
     N=frame(x0,y0)[2];radius=u(.14,.39)
     cup(leaf[5,4],N,radius,radius*.72,'d1c19a',pick(['8a4422','582b1b','8f4a2a']))
   for j in range(23):
    th=u(0,6.28);D=r*u(.13,1.23)
    x0=a+D*cos(th)/wid;y0=b+D*sin(th)/dep
    oval('HatBot',at(x0,y0),[.091,.091,.12],'cdd2a3',6,4,0)
 if mode==2:
  for _ in range(51):
   a,b=u(-.86,.86,2)
   t=np.linspace(0,1,12)
   q=at(a+t*u(.04,.125),b+.005*sin(4*t))
   q[:,2]+=.32*t**2-.09
   tube('XoGo',q,u(.061,.146)*(.96-t*.93),pick(['a96535','ba8651','714027']),5,1)
  for a,b,r in [(-.46,-.2,3.46),(-.255,.07,2),(.06,.19,3.71),(.39,-.13,2.75),(.51,-.513,1.89),(-.157,-.483,2.48),(.594,.34,1.57),(-.54,.48,1.49)]:
   for j in range(int(14*r)):
    th=j*2.4;D=r*u(0,1)
    x0=a+D*cos(th)/wid;y0=b+D*sin(th)/dep
    lobe(x0,y0,th,u(.36,.91),u(.16,.34),u(.19,.42),pick(['7e944d','adb666','a4af72','8f9b62']))
   for j in range(int(3.26*r)):
    th=j*2.398;D=r*u(.12,.75)
    x0=a+D*cos(th)/wid;y0=b+D*sin(th)/dep
    N=unit(Z*.84+frame(x0,y0)[2]*.38+vec(th)*u(.09,.42))
    height=u(1.15,3.48)*(1.16-D/r*.44)
    radius=height*u(.137,.264)
    q=cup(at(x0,y0),N,radius,height,pick(['bcc487','a2b174','b2c18c']),'8c9f65',u(-.154,.154))
    if u()<.39:
     start=R.integers(1,11)
     for i in range(start,start+R.integers(2,6)):
      oval('TheQua',q[6,i],np.array([.16,.14,.154])*radius*1.42,pick(['96411f','b6381e','81391a']),7,5,0)
    for i in range(3):
     g=R.integers(11);path=q[2+i,g:g+3]
     flap=stack([path,path+.068*vec(th+i)+.09*Z,path+.14*vec(th+i)+.164*Z])
     put('Vay',flap,'adbe78',0)
 if mode>=3:
  # Soil aggregates sit partly buried in the surface. Distribute them in
  # clusters around weathered rock, roots and stream deposits.
  def stone(a,b,r,material):
   m=7 if r<.74 else 11
   v,t=np.meshgrid(np.linspace(0,2*pi,m+1),np.linspace(-pi*.499,pi*.499,5 if r<.74 else 8))
   phi=u(0,6.28);E=vec(phi);F=vec(phi+pi/2)
   axis=unit(Z+u(-.29,.29)*E)
   k=1+.122*sin(v*3+phi)*cos(t)+u(-.155,.155,v.shape)
   def power(x):return np.sign(x)*abs(x)**.79
   aspect=u(.49,.95)
   q=at(a,b)+r*(row(power(cos(t)*cos(v))*k)*E+row(power(cos(t)*sin(v))*k*aspect)*F+row(power(sin(t))*k*u(.39,.878))*axis)
   q[:,-1]=q[:,0]
   c=col(material)*row(np.clip(.82+.39*sin(t)+u(-.17,.21,t.shape),.18,1.3))
   put('Soi',q,c,2,faces=grid(*t.shape)[:,::-1])
  palettes=[['684225','72472e','422b1e','4e331e','82704d'],['77634b','564435','937c69','45382d','675444'],['a54826','96401d','c95f27','944527','81533c','d0824a'],['805238','635344','b18460','775033','885a36','aa6c3e']][mode-3]
  for j in range([97,88,152,179][mode-3]):
   a,b=u(-.876,.876,2)
   if mode==6 and j<97:
    b=u(-.84,.49);a=.105*sin(4.86*b+.31)-.061*b+R.normal(0,.121)
   if mode==4 and at(a,b)[2]<level-.38:continue
   baseSize=u(.28,.57)+u(0,1)**4*[.69,1.16,1.02,1.69][mode-3]
   for k in range(R.integers(1,5)):
    dx,dy=R.normal(0,.027,2)*baseSize if k else (0,0)
    stone(a+dx,b+dy,baseSize*(1 if k==0 else u(.17,.72)),pick(palettes))
  def leaf(a,b,angle,L,w,age):
   v,t=np.meshgrid(np.linspace(-1,1,11),np.linspace(0,1,26))
   margin=w*(.008+sin(pi*t**.84)**.79)*(.97+.084*v+.069*sin(t*37))
   for _ in range(age+1):
    margin*=1-u(.18,.79)*exp(-((t-u(.14,.94))/.054)**2)*np.maximum(v*pick([-1,1]),0)
   lat=margin*v+.072*L*sin(pi*t*1.28)
   x=a+(L*(t-.5)*cos(angle)-lat*sin(angle))/wid
   y=b+(L*(t-.5)*sin(angle)+lat*cos(angle))/dep
   p=at(x,y)
   base=smooth(p[:,:,2],(1.63,1))
   curl=w*(.27*abs(v)**2+.15*v*sin(t*8)+.2*t**6+.084*sin(24*t+v*4))
   p[:,:,2]=np.maximum(p[:,:,2]+.048,base+curl-.071)
   f=grid(*v.shape)
   if age>=2:
    ok=np.ones(v.shape,bool)
    for _ in range(age):
     ok&=(((v-u(-.65,.65))/.19)**2+((t-u(.16,.88))/.077)**2)>1
    f=f[np.all(ok.ravel()[f],axis=1)]
   tone=pick(['975b26','996235','b9833c','725333','88532b','7e441f','5c361c'])
   tint=col(tone)*row(.86+.16*sin(t*6)+.15*v+u(-.15,.12,t.shape))
   put('LaMuc',p,tint,3,faces=f)
   tube('Gan',p[:,5]+Z*.014,np.linspace(.064,.012,len(t)),col('c59357')*.74,5)
   for j in [3,6,10,14,18]:
    for sign in [-1,1]:
     path=p[np.arange(j,j+5),5+sign*np.arange(5)]
     tube('Gan',path+Z*.018,np.linspace(.026,.008,5),col('bd8445')*.83,4)
  for j in range([23,7,4,5][mode-3]):
   a,b=u(-.768,.768,2)
   if mode==4 and at(a,b)[2]<level+.62:continue
   if mode==6 and abs(a)<.38:continue
   L=u(5,13);leaf(a,b,u(-pi,pi),L,u(.138,.257)*L,R.integers(1,5))
  for j in range([118,44,37,52][mode-3]):
   a,b=u(-.86,.86,2)
   t=np.linspace(0,1,10);theta=u(-pi,pi)
   L=u(1.27,6.1) if j>9 else u(7,16)
   x=a+(L*(t-.5)*cos(theta)+.21*sin(t*7))/wid
   y=b+(L*(t-.5)*sin(theta)+.27*cos(t*5))/dep
   if max(abs(x).max(),abs(y).max())>.98:continue
   path=at(x,y)
   if mode==4 and path[:,2].min()<level:continue
   if mode==6 and np.ptp(path[:,2])>3.8:continue
   radius=u(.059,.17) if j>9 else u(.18,.34)
   path[:,2]=np.maximum(path[:,2],smooth(path[:,2],1.26))+radius*.36
   tube('Dam',path,radius*(1-.56*t),pick(['ba8946','886032','704426','9e7545','653b1d']),6,1,.15)
  if mode==4:
   # Intersect the two central depressions with one water level. Keep a
   # one-cell submerged lip under the bank and exclude open boundary pits.
   from scipy.ndimage import label,binary_dilation
   connected,num=label((h<level)&(shell<.738))
   ids=np.bincount(connected.ravel());ids[0]=0
   mask=binary_dilation(ids[connected]>135,iterations=1)
   f=grid(n,n)[:,::-1]
   f=f[np.any(mask.ravel()[f],axis=1)]
   q=surf.copy()
   q[:,:,2]=level+.008*sin(36*U+12*V)+.004*sin(72*V)
   for cx,cy,rad,amp in [(5,-4,4,.037),(-11,6,2,.024)]:
    r=np.hypot(q[:,:,0]-cx,q[:,:,1]-cy)
    q[:,:,2]+=amp*sin(3.84*r)*exp(-((r-rad)/2.16)**2)
   depth=np.clip((level-h)*.76,0,1)
   c=row(1-depth)*col('7b5e3b')+row(depth)*col('403d2d')
   put('Nuoc',q,c,5,faces=f)
  # Exposed roots. Smooth over small cavities while burying both ends.
  def root(start,path,width):
   knots=np.array([start]+path)
   t=np.linspace(0,1,51)
   x,y=CubicSpline(np.linspace(0,1,len(knots)),knots)(t).T
   p=at(x,y)
   profile=p[:,2]
   profile=np.maximum(profile-.19,smooth(profile,2.32))
   if mode==6:
    profile=np.maximum(profile,np.linspace(profile[0],profile[-1],len(t))-1.14*sin(pi*t))
   p[:,2]=profile+width*(.58-1.38*(2*t-1)**6)
   radius=width*(1-.87*t)*(1+.128*sin(t*31)+.077*cos(t*56))
   tone=pick(['8c572c','a87741','794628','724829'])
   tube('ReCay',p,radius,tone,10,1,.095)
   for i in [8,17,25,34,41]:
    side=(-1)**i
    v=np.linspace(0,1,18)
    U1=x[i]+v*u(-.132,.138)+.009*sin(v*8)
    V1=y[i]+side*v*u(.065,.18)
    q=at(U1,V1)
    end=q[-1].copy()
    q[:,2]=np.maximum(smooth(q[:,2],2),p[i,2]*(1-v)+end[2]*v)-.13*v**4
    q[0]=p[i]
    tube('ReTo',q,width*(1-.76*t[i])*.39*(1-.93*v),tone,6)
  if mode==6:
   root((-.76,.56),[(-.49,.47),(-.37,.22),(-.206,.164),(.086,.063),(.288,-.12)],.79)
   root((.68,.74),[(.46,.53),(.33,.58),(.14,.4),(.125,.19)],.65)
   root((-.79,.42),[(-.656,.12),(-.49,.04),(-.45,-.14),(-.487,-.45)],.49)
  if mode==3:
   root((-.75,.23),[(-.55,.18),(-.43,.246),(-.17,.091),(.03,-.22),(.3,-.31)],.51)
   root((.02,.83),[(.21,.58),(.48,.46),(.51,.26),(.664,.08)],.37)
  if mode==4:root((-.78,-.438),[(-.59,-.32),(-.46,-.37),(-.34,-.27)],.38)
  for a,b in [[(-.47,.38),(.28,-.28),(.52,.27)],[(.49,.31),(-.53,.18),(.37,-.517),(-.445,.47)],[(.676,.27)],[(-.641,.24),(.573,.608)]][mode-3]:
   for i in range(R.integers(6,14)):
    angle=u(0,2*pi);D=vec(angle);F=vec(angle+pi/2)
    p=at(a+u(-.025,.025),b+u(-.025,.025))
    v,t=np.meshgrid(np.linspace(-1,1,5),np.linspace(0,1,14))
    L=u(2.16,6.8)
    q=p+row(t**1.61*L*.74)*D+row(v*u(.09,.28)*(1-t**2+.008))*F+row(L*(sin(t*1.91)-u(.12,.76)*t**3)-.22+.056*abs(v))*Z
    put('Mam',q,col(pick(['819432','698630','a5a146','797430'] if mode!=5 else ['c9ac59','ac8632']))*row(.49+.74*t),3)
 finish()
 allp=np.vstack([p for group in parts.values() for p,*_ in group])
 lo=allp.min(0);hi=allp.max(0);center=(lo+hi)*.5;center[2]=lo[2]
 for group in parts.values():
  for p,st,c,f in group:
   p-=center
   np.clip(c,.001,1,out=c)
   assert np.isfinite(p).all() and f.max()<len(p)
 return parts,count
