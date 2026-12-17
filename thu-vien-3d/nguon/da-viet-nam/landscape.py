from walls import sea
from deposits import deposit
from outcrops import natural,plate
from shape import *
def terrain(s):
 if s.k==106:return sea(s)
 if s.k in (67,77,87,96,97,98,99,100,111,114):return deposit(s)
 if s.k in (82,112) or s.k<=63:return natural(s)
 if s.k>=119:return heritage(s)
 if s.k in (67,80,81,82,83,84,85,86,87,95,104,107,108,109,110,111,113):return fieldwork(s)
 if s.k in (64,65,66,68,69,70,71,72,73,74,75,76,78,79,88,89,90,91,92,93,94,101,102,103,105,106,115,116,117,118):return masonry(s)
 raise ValueError(s.k)

def masonry(s):
 k,j=s.k,s.j
 R=s.r;U=R.uniform;block=s.block;stone=s.stone;turn=s.turn
 if k in (64,65,66,73,78,79,93,94,101,105,106,117):
  # Courses overlap in plan, with separate blocks and staggered head joints.
  count,height,depth,setback,wear={
    64:(1,.178,.34,.05,.13),65:(2,.225,.41,.11,.148),66:(3,.21,.51,.28,.11),
    73:(3,.192,.37,.012,.082),78:(5,.168,.43,.023,.156),79:(3,.235,.49,.236,.123),
    93:(5,.105,.083,0,.019),94:(2,.248,.5,.03,.049),101:(4,.24,.6,.218,.047),
    105:(3,.288,.54,.183,.085),106:(3,.486,.86,.27,.15),117:(3,.392,.77,.04,.029)
  }[k]
  levels=max(1,count+[-1,0,1,0,1][j])
  if k==64 and j==4:levels=1;height=.148
  if k==65 and j==4:setback=.32;height=.157
  if k==66:setback=.357;height=.178
  if k==105 and j==2:setback=.162
  if k==79:levels=[1,2,3,2,4][j]
  if k in (94,117):levels=[1,2,3,3,4][j]
  if k==93:height=[.103,.13,.162,.073,.23][j]
  width=height*[11,14,10,16,17][j]
  z=0
  for t in range(levels):
   h=height*U(.87,1.12)
   length=width*(1-.014*t)
   offset=t*setback+(.31 if k==105 and j==2 and t>=2 else 0)
   if k in (64,65,105) and j==1:
    for i in range(3):
     yy=offset+(i+1)*depth
     plate(s,[-width*.5+depth*.5,yy,z],[depth*1.02,depth*1.04,h*1.015],6,.056,.29,U(-.047,.047))
   if k==93 and j==2:
    for i in range(3):block([-width/2+.04,.147+.209*i,z],[depth,.208,h],6,.018)
   if k==117 and j==4 and t==levels-1:length*=.72
   n=max(3,round(width/(height*(U(1.77,2.71) if k!=93 else [4.6,3.1,1.9,5.4,3.3][j]))))
   if k==78:n=max(4,round(width/(height*U(1.1,2.08))))
   sizes=U(.49,1.57,n) if k in (78,73,64,79,105) else U(.72,1.36,n)
   if t%2:sizes[0]*=.65;sizes[-1]*=.68
   sizes*=length/sum(sizes)
   x=-width/2 if (k==117 and j==4) else -length/2
   for u,w in enumerate(sizes):
    a=x+w/2;x+=w
    bend=.105*a*a if j==3 else 0
    y=bend+offset+U(-1,1)*depth*wear*.64
    lift=U(.83,1.22) if t==levels-1 and k in (64,65,66,73,78,79,105,106) else 1
    dd=depth*U(1-wear,1+wear)*(1.17 if j==2 and t==0 else 1)
    chock=None
    rough=k in (64,65,66,73,78,79,105)
    small=max(4,round(26/sqrt(n*levels)))
    if k in (78,73,94,117,105,65):
     tone=R.choice(['6d6b60','9d9686','898982','686967','888576','737267']) if k==78 else None
     if k==117 and j!=4:q=block([a,y,z],[w-.003,dd,h],small,.028)
     else:
      if k==78 and t==levels-1 and j==4:lift*=1+.96*(1-abs(2*a/width))
      q=plate(s,[a,y,z],[w*(1.058 if k==78 else 1.01),dd,h*lift*1.035],max(5,small),.105 if k==78 else .057,.453 if k==78 else .26,U(-.09,.09),tone)
      if k==78 and u>0 and t>0 and (u+t)%3:
       d=min(w*.37,h*.91)
       chock=plate(s,[a-.5*w,y-dd*.314,z-.33*d],[1.72*d,.93*d,.55*d],4,.103,.43,U(-.39,.39),R.choice(['696757','858375','585954']))
    elif k in (64,66,79):
     q=plate(s,[a,y,z],[w*1.025,dd,h*lift*1.029],max(6,small),.071,.319,U(-.087,.087))
    elif k==101 and t==1 and u%3==1 and w>.33:
     # A through opening and a short stone lintel above it.
     gap=.098
     for side in [-1,1]:block([a+side*(w+gap)/4,y,z],[(w-gap)/2-.001,dd,h],small,.029)
     block([a,y,z],[gap+.022,dd*.93,h*.24],5,.012)
     q=block([a,y,z+h*.69],[gap+.022,dd*.96,h*.31],5,.012)
    else:q=block([a,y,z],[w-.002,dd,h*lift],small,wear=wear)
    if rough:
     px=q[:,0]/height
     q[:,2]+=h*(.164*sin(1.7*px)+.088*cos(3.13*px))*np.clip(q[:,2]/height,0,1)
     if k==78:
      q[:,0]+=.054*sin(q[:,2]*7.3+j)
      q[:,2]*=1+.07*sin(q[:,0]*5)
     if k==66:q[:,2]+=.31*(q[:,1]-offset-bend)*np.clip(q[:,2]/.142,0,1)
     if k==64:q[:,2]*=.872+.19*cos(a*3)
    if j==3:q[:,1]+=.105*(q[:,0]**2-a*a)
    if chock is not None:
     centre=chock.mean(0)
     near=q[np.argmin(np.linalg.norm(q-centre,axis=1))]
     chock+=near-centre+[0,-.14*d,-.049*d]
   z+=h
  if k in (64,65,66,73,78,79,105):
   # Tapered earth or rubble core closes light leaks behind dry joints.
   face=.54 if k in (64,79) else .79 if k in (78,73) else 1.03
   q=block([0,depth*.108,0],[width*.94,depth*face,z*.81],10,.055,tone='645643' if k in (79,64,65,66) else '4e4c46',tag=6)
   q[:,1]+=setback*q[:,2]/height
   if k==105 and j==2:q[:,1]+=.31*np.clip(q[:,2]/height-1.6,0,1)
   if j==3:q[:,1]+=.105*q[:,0]**2
   if k in (64,79):
    lip=plate(s,[0,offset+depth*.52,0],[width*.977,depth*.89,z*.86],10,.048,.16,tone='816345',tag=1)
    if j==3:lip[:,1]+=.105*lip[:,0]**2
  return
 if k in (72,89,90,91,92,102,116):
  u,v,h,wear={72:(.51,.35,.072,.054),89:(.59,.39,.064,.014),90:(.274,.177,.114,.077),91:(.88,.57,.032,.006),92:(.49,.315,.06,.019),102:(.61,.44,.079,.025),116:(.71,.54,.122,.059)}[k]
  nx,ny=[(4,4),(3,4),(4,3),(2,5),(5,5)][j]
  if j==2:u=v
  if k==91:nx,ny=[(1,1),(2,1),(1,1),(1,3),(2,2)][j]
  if k==90:nx+=2;ny+=2;wear=.044
  if k==92 and j==4:u=.26;v=.18
  if k==91:wear=.004
  if k in (72,90,116):
   # A shallow sand bed fills the open joints below the worn crowns.
   X=(nx-1)*u/2+u*.5;Y=(ny-1)*v*.5
   if j==1:X,Y=Y,X
   block([X,Y,0],[nx*u-.014 if j!=1 else ny*v-.014,ny*v-.014 if j!=1 else nx*u-.014,h*.697],7,.023,tone='605543',tag=6)
  for row in range(ny):
   odd=j in (0,4) and row%2 and k!=91
   for col in range(nx+odd):
    a=u*.5 if odd and col in (0,nx) else u
    x=col*u-(u*.5 if odd else 0)+a/2
    if odd and col==0:x=.25*u
    if odd and col==nx:x=nx*u-.25*u
    w=a-min(.007,a*.018);d=v-.004
    x,y=(x,row*v) if j!=1 or k==91 else (row*v,x)
    if j==1 and k!=91:w,d=d,w
    tone=None
    if k==102 and ((j==3 and col==0) or (j!=3 and ((row//2+col*3+j)%5==0))):tone='776555'
    if k==116 and col in (0,nx-1) and j==3:tone='706b60'
    if k in (72,90,89,116) and (row+col*2+j)%9==2:tone={72:'977d61',90:'70695f',89:'99988d',116:'a29c89'}[k]
    h0=h*U(1-wear,1+wear)
    if k in (72,90,116):h0*=U(.91,1.084)
    if k==72 and j==4:h0*=1-.21*exp(-((x-.51)/.29)**2)
    q=block([x,y,0],[w,d,h0],max(5,round(29/sqrt(nx*ny))),wear,tone=tone)
    if k in (90,116):
     lane=(q[:,0]-(nx*u*.54 if j!=1 else ny*v*.44))
     q[:,2]*=1-.131*exp(-((lane-(.36 if k==90 else 0))/.164)**2)
    if k==89 and j==4:q[:,2]*=1-.095*exp(-((q[:,1]-.41)/.46)**2)
  return
 if k in (70,103,118):
  n=3 if k==103 else [3,5,4,4,5][j]
  w=[1.45,2.13,1.59,.86,2.53][j]*(1.23 if k==118 else .81 if k==70 else 1)
  h=.153 if k==103 else .18
  d=.334;landing=.65 if k==103 and j==1 else 0
  for i in range(n):
   off=i*.083 if j==2 else 0
   # Full bearing depth under the steps above.
   size=d*(n-i)+landing
   cols=2 if k==70 and i%2 else 1
   for t in range(cols):
    x=off+w*((t+.5)/cols-.5)
    q=block([x,(i+(n-i-1)*.5)*d+.5*landing,i*h],[w/cols-.004,size,h],12 if cols==1 else 8,.016 if k==103 else .05)
    if k in (70,118,103):
     path=off+.13*w*sin(1.77*i+j)
     q[:,2]-=(.004 if k==103 else .024)*exp(-((q[:,0]-path)/(.21*w))**2)*exp(-((q[:,1]-i*d+.083)/.11)**2)*np.clip((q[:,2]-i*h)/h,0,1)
   if k==118 or (k==103 and j==4):
    for a in [-1,1]:
     block([off+a*(w*.5+.083),i*d,0],[.16,d-.002,(i+1)*h+.076],6,.029)
  return
 if k==88:
  for t in range([4,5,6,5,3][j]):
   L=.81;h=.296
   if j==1 and t>=3:x=2*L+L/2-.107;y=(t-2)*L-.29;angle=pi/2
   else:x=t*L;y=0;angle=0
   if j==2:x=2.43*sin(t*.347);y=2.43*(1-cos(t*.347));angle=t*.347
   q=block([0,0,0],[L-.01,.205,h],14,.012)
   q[:,1]+=.045*np.clip((q[:,2]-.174)/.122,0,1)*np.clip(-9*q[:,1],0,1)*(1.51 if j==4 else 1)
   if j==2:
    phi=angle+q[:,0]*.347/L;r=2.43-q[:,1]
    q[:,0]=r*sin(phi);q[:,1]=2.43-r*cos(phi)
   else:
    rotate(q,angle);q+=[x,y,0]
   if j==3:q[:,2]*=.26+.74*np.clip(abs(q[:,0]/L-2)-.42,0,1)
  return
 if k==71:
  radius=[.72,.94,.65,.84,.75][j]
  n=[3,3,5,2,4][j];h=.188
  for row in range(n):
   num=[11,14,10,12,9][j]
   for t in range(num):
    mid=(t+.5*(row%2))*2*pi/num
    q=block([0,0,row*h],[2*pi/num-.006,.221,h],5,.034)
    phi=mid-q[:,0];r=radius+q[:,1]
    q[:,0]=r*cos(phi);q[:,1]=r*sin(phi)
  turn([0,0,0],[(radius+.064,0),(radius+.064,n*h),(radius-.064,n*h),(radius-.064,0)],80,loop=True,wear=0,tone="655e50")
  for t in range(2 if j==4 else 1):
   r=radius+.151-.03*t;b=radius-.146
   rim=turn([0,0,n*h+t*.112],[(r-.013,0),(r,.014),(r,.089),(r-.019,.112),(b+.017,.112),(b,.093),(b,.01),(b+.01,0)],176,loop=True)
   a=np.arctan2(rim[:,1],rim[:,0])
   notch=.028*exp(-((a+1.36-.17*j)/.046)**2)+.008*exp(-((a+1.46-.17*j)/.23)**2)
   rim[:,2]-=notch*np.clip((rim[:,2]-n*h-t*.112)/.102,0,1)
  return
 if k in (68,115):
  a=[.51,.46,.56,.49,.54][j]*(1.22 if k==115 else .83)
  block([0,0,0],[a,a,.103],12,.048)
  z=.103
  if j in (2,4):block([0,0,z],[a*.89,a*.89,.072],10,.044);z+=.072
  r=a*.43;h=[.145,.183,.126,.231,.105][j]
  if k==68 and j==4:h=.058
  if k==68 and j in (0,4):
   q=block([0,0,z],[a*.83,a*.83,h],14,.035)
   q[:,:2]*=1-.27*(q[:,2:]-z)/h
  else:
   profile=[(.94,0),(1,.08),(.98,.21),(.84,.29),(.72,.51),(.68,.69),(.73,.78),(.75,.9),(.68,1),(.55,1)]
   turn([0,0,z],[(u*r,v*h) for u,v in profile],8 if j==3 else 88,ang=pi/8,flutes=12 if k==115 else 0)
  if k==115:
   # Tapered lotus reliefs grow from the torus into the collar.
   count=[16,12,18,8,16][j]
   for row in range(2 if j==2 else 1):
    for a0 in (np.arange(count)+.5*row)*2*pi/count:
     d=h*(.71 if row==0 else .46)
     q=stone([0,0,0],[.32*r,6.72*r/count,d],5,'smooth',tone='9b9986')
     f=q[:,2]/d
     q[:,1]*=1.05-.81*f**2
     q[:,0]+=r*(.849+.073*row-.237*f+.106*sin(pi*f)+.048*exp(-(q[:,1]*count/(r*1.1))**2))
     rotate(q,a0);q[:,2]+=z+.05*h
  return
 if k==75:
  r=[.25,.22,.31,.276,.339][j];h=[.29,.352,.27,.317,.209][j]
  curve=[(.68,0),(.76,.03),(.8,.09),(.8,.17),(.91,.31),(1.015 if j==3 else .957,.54),(.925 if j==2 else .987,.84),(1,.942),(.983,.977),(.922,1),(.792,.998),(.737,.967),(.71,.888),(.68,.68),(.61,.51),(.53,.37),(.43,.277),(.3,.226),(.18,.209),(.07,.2)]
  q=turn([0,0,0],[(x*r,y*h) for x,y in curve],96,wear=.011)
  q[:,2]-=.019*exp(-((q[:,0]+.37*r)/.054)**2-((q[:,1]+.82*r)/.05)**2)
  return
 if k==74:
  a=[.31,.225,.32,.25,.36][j];b=[.079,.119,.094,.076,.168][j]
  q=block([0,0,0],[a,b,.047],22,[.018,.067,.039,.054,.027][j])
  q[:,2]-=[.002,.003,.013,.004,.003][j]*exp(-(q[:,0]/(.32*a))**2)*np.clip(q[:,2]/.047,0,1)
  q[:,2]-=.006*exp(-((q[:,0]-.42*a)/(.063*a))**2-((q[:,1]+.48*b)/(.23*b))**2)*q[:,2]/.047
  if j==3:q[:,1]*=1-.5*q[:,2]/.047
  return
 if k==69:
  for a in range(2 if j==4 else 1):
   for t in range(3):
    phi=pi*2*t/3+pi*.5
    q=stone([.166*cos(phi)+a*.66,.173*sin(phi),0],[.197,.284 if j==1 else .217,[.18,.2,.265,.13,.152][j]],15,'rock',phi)
    h=q[:,2].max()
    q[:,2]=np.where(q[:,2]>.81*h,.81*h+.12*(q[:,2]-.81*h),q[:,2])
  return
 if k==76:
  if j<2:
   for t in range(1+j):
    q=plate(s,[t*.76,.027*t,0],[.41,.364,.365-.036*t],17,.084,.448,.16*t)
  elif j==3:turn([0,0,0],[(.16,0),(.17,.03),(.162,.21),(.14,.252),(.076,.293),(.033,.301)],69,wear=.038)
  else:plate(s,[0,0,0],[.26,.235,.47 if j==2 else .23],18,.046,.176)
  for q,_,_,_ in s.added:q[:,1]+=.023*exp(-((q[:,2]-.16)/.035)**2)*np.clip(-8*q[:,1],0,1)
  return
 raise ValueError(k)

def radial_mesh(s,at,L,n,style,angle,color=None):
 # Body in local coordinates. Project attached growth onto the true upper envelope.
 p=s.stone(at,L,n,style,angle,color)
 f=s.added[-1][1]
 a,b,c=p[f].transpose(1,0,2)
 normal=np.cross(b-a,c-a)
 def height(x,y):
  d=normal[:,2];good=d>1e-11
  dx=x-a[:,0];dy=y-a[:,1]
  u=dx*(c[:,1]-a[:,1])-dy*(c[:,0]-a[:,0])
  v=dy*(b[:,0]-a[:,0])-dx*(b[:,1]-a[:,1])
  ids=np.where(good&(u>=-1e-10)&(v>=-1e-10)&(u+v<=d+1e-10))[0]
  if len(ids)==0:return None
  return (a[ids,2]+(u[ids]*(b[ids,2]-a[ids,2])+v[ids]*(c[ids,2]-a[ids,2]))/d[ids]).max()
 return height

def fieldwork(s):
 k,j=s.k,s.j;R=s.r;U=R.uniform;stone=s.stone;turn=s.turn;block=s.block
 if k==85:
  height=radial_mesh(s,[0,0,0],[1.53,1.17,.64+.066*j],23,'wild',.09)
  top=.942+.066*j
  trunk=turn([-.09,.257,0],[(.245,0),(.31,.42),(.293,top-.32),(.208,top-.18),(.192,top-.08),(.19,top),(.149,top-.007),(.09,top-.011)],72,tone='6a4b31',tag=3,flutes=7,wear=.068)
  x,y,h=trunk.T
  angle=np.arctan2(y-.257,x+.09)
  h+=np.clip((h-top+.1)*10,0,1)*(.041*sin(3*angle+j)+.019*sin(17*angle)+.012*cos(8*angle))*np.clip(np.hypot(x+.09,y-.257)*7,0,1)
  trunk[:,0]+=.08*(h/top)**2
  def sweep(path,r):
   if len(path)<4:return
   # Use an elliptical swept cross section along the exposed rock.
   a=np.arange(12)*pi/6;ids=np.arange(12);ne=(ids+1)%12
   p=[];f=[]
   for i,(x,y,z) in enumerate(path):
    t=i/(len(path)-1);radius=r*(1-.94*t)**1.43*(.94+.09*cos(i*1.4))
    p.append(np.stack([x+radius*cos(a),np.full(12,y),z+radius*.72*sin(a)-radius*.092],1))
    if i:
     v=i*12
     f.extend([np.stack(t,1) for t in [(v-12+ids,v-12+ne,v+ne),(v-12+ids,v+ne,v+ids)]])
   v=len(p)*12
   p.append(np.array([p[0].mean(0),p[-1].mean(0)]))
   f.extend([np.stack([ne,ids,np.full(12,v)],1),np.stack([ids+v-12,ne+v-12,np.full(12,v+1)],1)])
   s.put(np.vstack(p),np.vstack(f),[0,0,0],'795131',tag=3)
  for branch in range(3+j%3):
   angle=branch*1.94+j
   u=(-.69+1.39*branch/(2+j%3))*U(.83,1.14)
   path=[]
   for t in np.linspace(0,1,44):
    x=-.066+u*t+.043*sin(7*t+angle)+.018*sin(17*t+angle)
    y=.263-(.72+.16*cos(angle))*t
    z=height(x,y)
    if z is None:
     if path:path[-1][2]*=.987
     break
    path.append([x,y,max(1.009*z,(top-.126)*(1-1.41*t))])
   sweep(path,U(.14,.194))
   for side,idx in [(-1,10),(1,18),(-1,25)]:
    if len(path)<idx+4:continue
    section=[]
    for l,(x,y,z) in enumerate(path[idx:]):
     x+=side*(.014*l+.028*sin(.45*l))
     a=height(x,y)
     if a is None:break
     section.append([x,y,z if l==0 else a])
    sweep(section,U(.026,.055))
  return
 if k==110:
  height=radial_mesh(s,[0,0,0],[.76,.59,.349],27,'rock',-.11)
  sites=[]
  for t in range(350):
   x,y=U(-.325,.325),U(-.268,.176) if t%2 else U(-.277,-.164)
   if [x*x+(y+.14)**2>.046, y>.03, abs(x+.8*y)>.116,abs(y+.073)>.082,False][j]:continue
   r=U(.009,.028)*(.69 if j==1 else 1.)
   if any((x-u)**2+(y-v)**2<(r+a)**2 for u,v,a in sites):continue
   z=height(x,y)
   if z is None:continue
   sites.append((x,y,r))
   h=r*U(1.34,2.4)
   q=turn([0,0,-h*.34],[(r,0),(r*.97,h*.43),(r*.56,h),(r*.325,h*.93),(r*.22,h*.54)],12,U(0,1),R.choice(['dbcea9','c7b390','efdab0','e5d7c2']),flutes=5,wear=.064,tag=2)
   # Use local derivatives to align shell axes with the substrate.
   xx=height(x+.005,y);yy=height(x,y+.005)
   normal=np.array([z-(z if xx is None else xx),z-(z if yy is None else yy),.005])
   normal/=np.linalg.norm(normal)
   q[:,2]+=.079*h*sin(5*np.arctan2(q[:,1],q[:,0]))
   rotate(q,np.arccos(normal[2]),1);rotate(q,np.arctan2(normal[1],normal[0]))
   q+=[x,y,z]
   if len(sites)>[42,62,47,37,76][j]:break
  return
 if k==107:
  length=[1.41,2.53,1.82,1.96,2.55][j]
  for i in range(2 if j==2 else 1):
   x=i*2.72
   base=block([x,0,0],[length*(1.21 if j==4 else 1),1.31 if j==4 else .96,.26],12,.046)
   if j==3:base[:,0]*=1-.64*(abs(base[:,1])/.48)**2
   for t in range(3):
    n=2+t%2
    for u in range(n):
     q=block([x+length*.84*((u+.5)/n-.5),0,.26+.218*t],[length*.84/n-.007,.79,.218],6,.034)
     if j==3:q[:,0]=x+(q[:,0]-x)*(1-.73*(abs(q[:,1])/.4)**2)
   cap=block([x,0,.914],[length*(.82 if j==4 else .95),.90,.21],12,.027)
   if j==3:cap[:,0]*=1-.61*(abs(cap[:,1])/.45)**2
  return
 if k==81:
  # Dip the adjacent cleavage planes into a common outcrop.
  count=[3,4,6,7,9][j]
  length=[1.09,1.42,1.72,2.12,2.77][j]
  plate(s,[0,0,0],[length,.93,.31],12,.106,.397)
  for i in range(count):
   x=(i/(count-1)-.5)*.79*length
   h=U(.61,1.47)*(1-.81*abs(x)/length)
   q=plate(s,[x,U(-.14,.18),.075],[length/count*1.045,U(.51,.82),h],max(9,round(24/sqrt(count))),.068,.357,U(-.17,.17))
   q[:,0]+=(.22+.067*j)*q[:,2]
   q[:,2]*=1+.18*q[:,1]
  for i in range(13):
   d=U(.09,.32)
   plate(s,[U(-.44,.48)*length,U(-.51,-.28),0],[d,d*.68,d*.45],4,.08,.374,U(-1,1))
  return
 if k==86:
  # Adjacent fragments use the same undulating fracture plane.
  n=[2,2,3,3,4][j];w=1.01/n;H=[.72,.51,.64,.79,.46][j]
  for i in range(n):
   p,f=cube(16)
   x,y,z=p.T
   a=(i+.5-n*.5)*w
   q=np.stack([a+.5*x*w,.36*y,.5*(z+1)*H],1)
   q[:,1]*=1-.29*(abs(q[:,0])/.51)**4
   q[:,2]*=.93-.22*y**4-.29*(q[:,0]/.52)**4+.074*sin(6*q[:,0]+j)+.043*sin(8*y)
   q[:,0]+=.109*q[:,2]+.052*sin(7*q[:,1]+4*q[:,2]+j)+.017*cos(19*q[:,2]-9*q[:,1])
   q[:,0]+=a*[.09,.332,.196,.256,.375][j]
   q[:,2]*=U(.78,1.13)*(1+.15*x*U(-1,1)+.029*sin(4*y+j+i)+.024*sin(4*x+3*y+i))
   q[:,1]+=.039*sin(8*q[:,0]+3*q[:,2]+i)
   q[:,0]+=.077*(i-(n-1)*.5)*q[:,2]
   q[:,1]+=a*.19*sin(j)
   s.put(q,f,[0,0,0],None)
  for i in range(27):
   d=U(.027,.162)
   plate(s,[U(-.72,.69),U(-.63,-.36),0],[d,d*.7,d*.61],4,.092,.47,U(-2,2))
  return
 if k in (80,84,95,104,108,109,113,83):
  count=j+1
  if k in (80,84):count=[7,11,6,5,10][j]
  if k in (86,95,104,108,109,113,81,82,83):count=[1,2,3,4,5][j]
  positions=[]
  size={80:.71,84:.35,86:.96,95:.52,104:1.31,108:1.05,109:.75,113:1.1,81:1.32,82:1.73,83:.97}[k]
  style='smooth' if k in (83,108,109) else 'shard' if k in (80,86,95) else 'karst' if k==82 else 'slate' if k==81 else 'wild'
  def place(a):
   if not positions:return 0.,0.
   # Sample annuli around existing stones, preferring tight clusters or trail margins.
   options=[]
   for i in range(78):
    x,y,d=positions[R.integers(len(positions))]
    angle=U(-pi,pi);dist=(a+d)*U(.522,.66)
    x+=dist*cos(angle);y+=dist*sin(angle)
    if any((x-u)**2+(y-v)**2<(.521*(a+m))**2 for u,v,m in positions):continue
    score=x*x+(y*.97)**2
    if k==84:score=x*x+21*(y-.15*x)**2
    if k==81:score=x*x+7*(y+.22*x)**2
    if k==80 and j in (1,3):score=x*x+6*(y-.44*x)**2
    if k==104:score+=.68*max(y,0)*size
    options.append((score*U(.57,1.3),x,y))
   if options:return min(options)[1:]
   return max(x+d*.56 for x,y,d in positions)+.56*a,0.
  for t in range(count):
   a=size*(U(.94,1.21) if t==0 else U(.32,.94))
   if k in (81,82):a*=.56
   b=a*U(.61,.96);h=a*U(.52,.86)
   if k==81:h=a*U(1.38,2.12);b*=.64
   if k==82:h=a*U(1.38,2.27)
   if k==104:h=a*(1.61 if t==0 else .69)
   if k==113:h*=.46
   if k in (84,108,109,83):h*=.69
   x,y=place(a)
   if k==84 and j==3:
    x=(t//2-1)*size*1.19;y=(-1)**t*.65
   if k==95 and j==3:x=t*size*.97;y=U(-.057,.057)
   if k==80:x*=.805;y*=.82
   if k==83 and j==2:x=t*.52;y=.23*t;h=.67/(1+.73*t)
   if k==113 and j==3:x=(t//2)*.95;y=(-1)**t*.51
   if k==104 and t==0:b*=1.07
   positions.append((x,y,a))
   kind='wild' if k in (83,108,109) and (j+t)%3 else style
   if k in (80,95,104,113,83,84):
    q=plate(s,[x,y,0],[a,b,h],max(7,int(26/sqrt(count))),.113 if k in (80,104,83) else .067,.52,U(-.57,.57))
    q[:,0]+=(q[:,2]-.22*h)*U(-.37,.37)
    if k==83:q[:,2]*=1-.238*exp(-((q[:,0]-x+.088*y)/(.129*a))**2)
    if k==104:
     q[:,1]+=.11*b*sin(q[:,2]*3+j)
     q[:,:2]+=((q[:,:2]-[x,y])*(.34*exp(-q[:,2]/(.24*h)))[:,None])
   else:
    q=stone([x,y,0],[a,b,h],max(7,int(31/sqrt(count))),kind if t else 'rock',U(-.68,.68),tilt=U(-.28,.28))
    q[:,2]*=1+.22*(q[:,0]-x)/a

  if k in (80,84,86,113):
   for u in range(26):
    v=size*U(.043,.236)*(1-.57*u/26)
    if k in (86,113):
     # Directional debris fans with a few isolated chips beyond the fracture.
     for attempt in range(64):
      a=U(-2.73,-.47)+.45*j
      u,w,d=positions[R.integers(count)]
      r=U(.54,1.24)*d+.53*v
      x=u+r*cos(a);y=w+r*sin(a)
      if all((x-t)**2+(y-z)**2>(.52*(m+v))**2 for t,z,m in positions):break
     else:continue
    else:x,y=place(v)
    if k==80:
     x,y,d=positions[R.integers(count)]
     x+=U(-.41,.44)*d
     y-=U(.28,.88)*d+.016*u
    if k==84 and j==3:y=np.sign(y)*max(abs(y),.56)
    positions.append((x,y,v))
    stone([x,y,0],[v,v*U(.59,.92),v*U(.35,.81)],4,'shard',ang=U(-1,1))
  return
 raise ValueError(k)

def heritage(s):
 k,j=s.k,s.j;block=s.block;turn=s.turn;stone=s.stone
 def plinth(x,y,z,w,d,h):
  for row,(ratio,th) in enumerate([(1,.28),(.92,.15),(.81,.38),(.94,.19)]):
   block([x,y,z],[w*ratio,d*ratio,h*th],6,.024)
   z+=h*th
  return z
 def finial(x,y,z,r):
  turn([x,y,z],[(r*a,r*b) for a,b in [(.92,0),(1,.21),(.78,.37),(.62,.49),(.96,.91),(.98,1.27),(.78,1.69),(.46,2.02),(.09,2.48)]],32,flutes=8,wear=.004)
 def post(x,y,z,h,w,bud=True):
  a=.139*h
  plinth(x,y,z,w*1.29,w*1.29,a)
  q=block([x,y,z+a],[w*.87,w*.87,h-2*a],12 if k==121 else 7,.015)
  # Carve into the post itself rather than using two separate strips.
  u,v,t=((q-[x,y,z+a])/[w,w,h-2*a]).T.copy()
  panel=np.clip((.32-abs(u))*14,0,1)*np.clip((.438-abs(t-.5))*18,0,1)
  q[:,1]-=.044*w*v*panel
  if k==121 and j==2:q[:,:2]*=1-.1*t[:,None]
  plinth(x,y,z+h-a,w*1.23,w*1.23,a)
  if bud:finial(x,y,z+h,.337*w)
 def railing(x,y,z,length,h):
  block([x,y,z],[length,.223,h*.155],6,.031)
  block([x,y,z+.758*h],[length,.211,h*.143],6,.038)
  if j==3:
   q=block([x,y,z+h*.148],[length-.022,.121,h*.626],12,.021)
   q[:,1]*=1-.32*np.clip((.42-abs((q[:,0]-x)/length))*21,0,1)*np.clip((.206-abs((q[:,2]-z)/h-.46))*27,0,1)
   return
  num=max(3,round(length/(.217 if j==2 else .283)))
  for t in range(num):
   X=x+length*((t+.5)/num-.5)
   turn([X,y,z+.15*h],[(a*(.078 if j==2 else .067),b*h*.613) for a,b in [(1,0),(1,.07),(.62,.19),(.59,.31),(.91,.56),(.93,.68),(.57,.82),(.84,.94),(.84,1)]],10,wear=.003)
 if k==119:
  w=[.86,.76,1.01,1.12,.97][j];h=[1.11,1.45,1.3,.95,1.24][j]
  z=plinth(0,0,0,w*1.36,.68,.274)
  if j==4:z=plinth(0,0,z,w*1.19,.54,.146)
  def panel(wid,depth,front,base,height,wear):
   q=block([0,front,base],[wid,depth,height],12,wear*.63)
   t=(q[:,2]-base)/height
   u=np.clip(abs(q[:,0])*2/wid,0,1)
   arch=[.247,.18,.289,.138,.214][j]*height
   q[:,2]+=arch*(sqrt(1-.888*u**2)-.71)*np.clip(t*2-1,0,1)
   return q
  panel(w,.239,0,z,h,.021)
  # Both the flower and its backing share a single closed grid. Sample densely
  # around the crown while keeping a coarse boundary below the inscription.
  width=.877*w
  center=z+.891*h
  radius=min(.107,.092*h)
  xs=np.r_[np.linspace(-width*.5,-radius,7)[:-1],np.linspace(-radius,radius,43),np.linspace(radius,width*.5,7)[1:]]
  peak=z+h*(1+[.247,.18,.289,.138,.214][j]*.29)-.032
  zs=np.r_[np.linspace(z+.057,center-radius,9)[:-1],np.linspace(center-radius,center+radius,43),np.linspace(center+radius,peak,5)[1:]]
  X,Z=np.meshgrid(xs,zs)
  u=abs(X)*2/width
  arch=[.247,.18,.289,.138,.214][j]*h
  Z+=arch*(sqrt(1-.888*u**2)-1)*np.clip((Z-z)/h*2-1,0,1)
  r=np.hypot(X,Z-center)/radius
  a=np.arctan2(Z-center,X)
  relief=.028*exp(-(r/.196)**4)+.024*exp(-((r-.54)/.303)**4)*(.56+.44*cos(a*[8,10,12,8,10][j]))*np.clip((1-r)*8,0,1)
  Y=-.151-relief+.007*np.clip((u-.91)*12,0,1)
  pts=np.stack([X,Y,Z],-1).reshape(-1,3)
  back=pts.copy();back[:,1]=-.105
  N=len(pts);grid=np.arange(N).reshape(X.shape)
  A,B,C,D=[x.ravel() for x in [grid[:-1,:-1],grid[:-1,1:],grid[1:,1:],grid[1:,:-1]]]
  front=np.vstack([np.stack(t,1) for t in [(A,B,C),(A,C,D)]])
  edge=np.r_[grid[0,:-1],grid[:-1,-1],grid[-1,:0:-1],grid[:0:-1,0]]
  ne=np.roll(edge,-1)
  sides=np.vstack([np.stack(t,1) for t in [(edge,edge+N,ne+N),(edge,ne+N,ne)]])
  s.put(np.vstack([pts,back]),np.vstack([front,front[:,::-1]+N,sides]),[0,0,0],None,tag=7)
  block([0,-.15,z+.105],[w*.724,.024,h*.649],10,.008,tone='6b6b5d')
  return
 if k==120:
  n=[1,2,2,2,3][j];w=[1.22,1.18,.96,1.38,1.16][j];h=[.81,.76,1.03,.63,.83][j]
  for t in range(n+1):
   post(t*w,0,0,h,.192)
   if t<n:railing((t+.5)*w,0,0,w-.17,h)
  return
 if k==121:
  h=[2.01,2.15,2.92,1.88,2.22][j];r=[.223,.23,.217,.24,.25][j]
  if j in (0,2):post(0,0,0,h,r*2,False)
  else:
   plinth(0,0,0,r*2.84,r*2.84,.35)
   profile=[(1.15,.35),(1.17,.41),(1,.44),(.91,.57),(.93,.59),(.84,.64),(.77,h-.42),(.88,h-.38),(.86,h-.33),(1.09,h-.26),(1.21,h-.19),(1.16,h-.14)]
   turn([0,0,0],[(x*r,y) for x,y in profile],8 if j==3 else 64,ang=pi/8,wear=.005)
   block([0,0,h-.14],[r*2.66,r*2.66,.14],10,.029)
  if j==4:finial(0,0,h,r*.81)
  return
 if k==122:
  n=[1,2,1,1,3][j];L=[2.33,1.77,2.65,2.08,1.71][j];d=[1.29,1.37,1.52,.91,1.42][j]
  for side in (-1,1):
   x=0 if side<0 else n*L
   q=block([x+side*.31,0,1.031],[.61,d,.21],8,.035)
   q[:,2]-=.177*np.clip((q[:,0]-x)*side-.24,0,1)
  for i in range(n+1):
   block([L*i,0,0],[.537,d+.21,.24],5,.059)
   block([L*i,0,.24],[.393,d,.64],6,.043)
   block([L*i,0,.88],[.521,d+.16,.151],6,.045)
   if i<n:
    num=4 if j==2 else 2
    for u in range(num):
     q=block([L*(i+.5),d*((u+.5)/num-.5),1.03],[L-.006,d/num-.005,.211],10,.018)
     q[:,2]-=.016*exp(-((q[:,1]-.035*sin(q[:,0]*4))/.25)**2)*np.clip((q[:,2]-1.03)/.21,0,1)
   if j!=3:
    for side in (-1,1):
     post(L*i,side*(d/2-.1),1.241,.64,.143)
     if i<n:block([L*(i+.5),side*(d/2-.1),1.65],[L-.12,.121,.12],4,.014)
  return
 if k==123:
  for t in range(2 if j==2 else 1):
   x=t*1.51;w=1.246;l=[2.32,2.36,2.31,2.12,2.56][j]
   z=plinth(x,0,0,w,l,.29 if j!=3 else .171)
   h=[.182,.39,.23,.169,.271][j]
   for side in (-1,1):
    block([x+.41*side*w,0,z],[.118,l*.91,h],6,.025)
    block([x,.41*side*l,z],[.82*w-.12,.135,h],6,.025)
   if j!=4:
    q=block([x,0,z],[.82*w-.12,.82*l-.135,h*.727],14,.047,tone='795d43',tag=1)
    q[:,2]+=.053*exp(-((q[:,0]-x)/.31)**2-(q[:,1]/.68)**2)*(q[:,2]-z)/h
   block([x,.41*l,z+h-.029],[.869,.238,.087],7,.023)
   q=block([x,.41*l,z+h+.043],[.728,.16,.56],13,.024)
   q[:,2]+=.083*(1-((q[:,0]-x)/.364)**2)*np.clip((q[:,2]-z-h-.043)/.56,0,1)
   if j==4:block([x,0,z+h],[w*.85,l*.683,.136],8,.033)
  return
 if k==124:
  openings=[2.72] if j!=2 else [1.41,2.58,1.41]
  if j==4:openings=[3.64]
  h=[3.06,3.96,3.67,3.11,3.3][j];p=.535
  x=0
  for idx,w in enumerate(openings):
   right=x+w+p
   if not idx:post(x,0,0,h,p)
   post(right,0,0,h,p)
   top=h if j!=2 or idx==1 else h*.766
   mid=(x+right)/2
   if j!=3:
    # Wedge-shaped stones between concentric intrados and extrados.
    r=w/2;Y=top-r-.481
    for side in [-1,1]:
     block([mid+side*(r+.119),0,Y-.174],[.36,.82,.174],5,.018)
    for m in range(13):
     q=block([0,0,0],[pi/13-.001,.608 if m!=6 else .694,.245],5,.022)
     radius=r+q[:,2];a=(m+.5)*pi/13-q[:,0]
     q[:,0]=mid+radius*cos(a);q[:,2]=Y+radius*sin(a)
    # Curved spandrel follows the extrados up to the underside of the lintel.
    q=block([mid,0,0],[w+.095,.455,1],19,.007)
    u=q[:,0]-mid
    low=Y+sqrt((r+.244)**2-u*u)
    q[:,2]=low+q[:,2]*(top-.148-low)
   else:
    block([mid,0,top-.414],[w+.086,.684,.267],8,.021)
   block([mid,0,top-.149],[w+.112,.783,.149],7,.018)
   if j in (1,2,4):
    q=block([mid,0,top],[w+.33,.961,.157],11,.023)
    q[:,2]-=.106*abs(q[:,1])/.481*np.clip((q[:,2]-top)/.157,0,1)
   x=right
  return
 raise ValueError(k)
