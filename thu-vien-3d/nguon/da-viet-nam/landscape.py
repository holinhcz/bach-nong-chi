from shape import *
def terrain(s):
 if s.k>=119:return heritage(s)
 if s.k in (67,80,81,82,83,84,85,86,87,95,104,107,108,109,110,111,113):return fieldwork(s)
 if s.k in (64,65,66,68,69,70,71,72,73,74,75,76,78,79,88,89,90,91,92,93,94,101,102,103,105,106,115,116,117,118):return masonry(s)
 k,j=s.k,s.j
 R=s.r;U=R.uniform;stone=s.stone
 if 49<=k<=63 or k==112:
  length={49:1.2,50:1.05,51:.68,52:.85,53:1.68,54:2.45,55:1.37,56:.92,57:.94,58:1.24,59:.72,60:.49,61:.93,62:1.13,63:.43,112:1.12}[k]*[1,1.18,.87,1.08,.96][j]
  style=['wild','rock','chisel','shard','cliff'][j]
  if k in (51,56,112):style='porous'
  if k in (53,54):style='karst'
  if k in (57,58,63):style='slate'
  if k==61:style='vein'
  if k==51 and j==2:
   s.block([0,0,0],[.58,.29,.214],28,.071);return
  if k in (53,54) and j==4:
   for t in range(3):
    stone([(t-1)*.376*length,U(-.15,.15),0],length*np.array([.37,U(.36,.62),[.68,1.3,.83][t]]),17,style,tilt=.16*(1-t))
   return
  H=[.79,.31,.67,.88,.64][j]*(1.49 if k in (53,54) else .65 if k in (57,63) else 1)
  depth=[.81,.63,.71,.57,.88][j]
  count=[2,3,2,3,4][j] if k in (57,63) else 1
  for t in range(count):
   if k in (57,63):
    q=s.block([.021*t*length,0,t*H*length/count],[length*(1-.045*t),length*depth,H*length/count],14,.118,ang=.025*t)
    x,y,z=(q/length).T
    q[:,2]+=length*(.038*sin(5*x+j)+.023*sin(7*y)+.16*(j==3)*x)
    q[:,0]+=length*(.035*sin(6*y+j)+.012*cos(13*y+7*z)+.005*sin(27*z))
    q[:,1]+=length*(.032*sin(7*x+3*z)+.008*sin(22*x+5*z))
    continue
   a=length*(1-t*.084)
   q=stone([.039*t*length,0,t*H*length/count],[a,depth*a,H*length/count],round(31/sqrt(count)),style,.021*t,tilt=[-.13,.06,.12,.49,-.28][j])
   if k in (51,56,112):
    # Pitting with varying pore radii concentrated on the exposed faces.
    x,y,z=(q/length).T
    pits=(np.maximum(0,sin(32*x+sin(17*z))*cos(27*y+6*x)*sin(31*z+4*y)))**3
    q*=1-.043*pits[:,None]
  return
 if k in (77,96,97,98,99,100,114):
  diameter={77:.061,96:.019,97:.039,98:.059,99:.049,100:.009,114:.048}[k]
  count=[62,74,61,104,77,42,112,68][j]
  sites=[];r=diameter
  for t in range(3600):
   a=U(.52,1)*r if k in (96,97,98) else U(.23,1)*r
   if k in (99,100) and t>90:a*=.56
   x=U(-6,6);y=U(-3,3)
   if j==0:y*=.51
   if j==1:y=y*.32+1.64*R.choice([-1,1])
   if j==2:x*=.56
   if j==4:y*=.71+.41*sin(.53*x)
   if j==5:x*=1.29
   if j==7:y=y*.37+1.49*sin(.62*x)
   x*=r;y*=r
   if k in (99,100,114) and (abs(x)+a*.58>5.87*r or abs(y)+a*.58>2.87*r):continue
   if any((x-u)**2+(y-v)**2<(.512*(a+b))**2 for u,v,b in sites):continue
   sites.append((x,y,a))
   shade=R.choice(['887b6a','aba39a','685c4d','82654e','beb09b','535350']) if k in (77,114) else None
   stone([x,y,0],[a,U(.58,.96)*a,U(.34,.75)*a],3 if a>.67*r else 2,'smooth' if k==114 else 'shard',U(-1.6,1.6),shade)
   if len(sites)==count:break
  if k in (99,100,114):
   q=s.block([0,0,-.23*r],[12.5*r,6.3*r,.318*r],10,.024,tone='8e7659' if k==114 else '988670',tag=1)
   q[:,0]+=.21*r*sin(q[:,1]*1.4/r+j)*(q[:,0]/(6.3*r))**4
   q[:,1]+=.13*r*cos(q[:,0]*1.8/r)*(q[:,1]/(3.15*r))**4
  return
 raise ValueError(k)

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
  if k==79:levels=[1,2,3,2,4][j]
  if k in (94,117):levels=[1,2,3,3,4][j]
  if k==93:height=[.103,.13,.162,.073,.23][j]
  width=height*[11,14,10,16,17][j]
  z=0
  for t in range(levels):
   h=height*U(.87,1.12)
   length=width*(1-.014*t)
   n=max(3,round(width/(height*(U(1.77,2.71) if k!=93 else [4.6,3.1,1.9,5.4,3.3][j]))))
   sizes=U(.72,1.36,n)
   if t%2:sizes[0]*=.65;sizes[-1]*=.68
   sizes*=length/sum(sizes)
   x=-length/2
   for u,w in enumerate(sizes):
    a=x+w/2;x+=w
    bend=.105*a*a if j==3 else 0
    y=bend+t*setback+U(-1,1)*depth*wear*.64
    lift=U(.83,1.22) if t==levels-1 and k in (64,65,66,73,78,79,105,106) else 1
    dd=depth*U(1-wear,1+wear)*(1.17 if j==2 and t==0 else 1)
    if k in (64,65) and j==1 and u==n-1:y+=.24*dd
    rough=k in (64,65,66,73,78,79,105,106)
    tone=R.choice(['6d6b60','a59b88','8f8e89','656966','99927d']) if k==78 else None
    q=block([a,y,z],[w-.002,dd,h*lift],max(4,round(32/sqrt(n*levels))),wear=wear,tone=tone)
    if rough:
     # Sloped joints vary in height but meet on both sides.
     q[:,2]+=.12*h*sin(5*q[:,0]/height*.34+t*.0)*np.clip(q[:,2]/height,0,1)
    if j==3:q[:,1]+=.105*(q[:,0]**2-a*a)
   z+=h
  return
 if k in (72,89,90,91,92,102,116):
  u,v,h,wear={72:(.51,.35,.072,.054),89:(.59,.39,.064,.014),90:(.274,.177,.114,.077),91:(.88,.57,.032,.006),92:(.49,.315,.06,.019),102:(.61,.44,.079,.025),116:(.71,.54,.122,.059)}[k]
  nx,ny=[(4,4),(3,4),(4,3),(2,5),(5,5)][j]
  if j==2:u=v
  if k==91:nx,ny=[(1,1),(2,1),(1,1),(1,3),(2,2)][j]
  if k==90:nx+=2;ny+=2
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
    if k==102 and (row+col)%4==0:tone='796a5e'
    if k==116 and col in (0,nx-1) and j==3:tone='706b60'
    block([x,y,0],[w,d,h*U(1-wear,1+wear)],max(5,round(28/sqrt(nx*ny))),wear,tone=tone)
  return
 if k in (70,103,118):
  n=3 if k==103 else [3,5,4,4,5][j]
  w=[1.45,2.13,1.59,.86,2.53][j]*(1.23 if k==118 else .81 if k==70 else 1)
  h=.153 if k==103 else .18
  d=.53 if k==103 and j==1 else .334
  for i in range(n):
   off=i*.083 if j==2 else 0
   # Full bearing depth under the steps above.
   size=d*(n-i)
   cols=2 if k==70 and i%2 else 1
   for t in range(cols):
    x=off+w*((t+.5)/cols-.5)
    q=block([x,(i+(n-i-1)*.5)*d,i*h],[w/cols-.004,size,h],12 if cols==1 else 8,.016 if k==103 else .05)
    if k==118:
     q[:,2]-=.019*exp(-((q[:,0]-off)/(.25*w))**2)*exp(-((q[:,1]-i*d+.083)/.11)**2)*np.clip((q[:,2]-i*h)/h,0,1)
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
   q=block([x,y,0],[L-.01,.205,h],11,.017,angle)
   if j==3:q[:,2]*=.26+.74*np.clip(abs(q[:,0]/L-2)-.42,0,1)
   if not angle:q[:,1]+=.055*np.clip((q[:,2]-.158)/.14,0,1)*np.clip(-10*q[:,1],0,1)*(1.55 if j==4 else 1)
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
   turn([0,0,n*h+t*.112],[(r-.013,0),(r,.014),(r,.089),(r-.019,.112),(b+.017,.112),(b,.093),(b,.01),(b+.01,0)],96,loop=True)
  return
 if k in (68,115):
  a=[.51,.46,.56,.49,.54][j]*(1.22 if k==115 else .83)
  block([0,0,0],[a,a,.103],12,.048)
  z=.103
  if j in (2,4):block([0,0,z],[a*.89,a*.89,.072],10,.044);z+=.072
  r=a*.43;h=[.145,.183,.126,.231,.105][j]
  if k==68 and j in (0,4):
   q=block([0,0,z],[a*.83,a*.83,h],14,.035)
   q[:,:2]*=1-.27*(q[:,2:]-z)/h
  else:
   profile=[(.94,0),(1,.08),(.98,.21),(.84,.29),(.72,.51),(.68,.69),(.73,.78),(.75,.9),(.68,1),(.55,1)]
   turn([0,0,z],[(u*r,v*h) for u,v in profile],8 if j==3 else 88,ang=pi/8,flutes=12 if k==115 else 0)
  if k==115:
   # Raised petals around the foot of the column.
   count=[16,12,18,8,16][j]
   for a0 in np.arange(count)*2*pi/count:
    q=stone([.865*r*cos(a0),.865*r*sin(a0),z+.018],[.27*r,4.5*r/count,.112],5,'smooth',a0,tone='a2a08d')
    q[:,:2]-=(q[:,2:]-z)*np.array([cos(a0),sin(a0)])*.59
  return
 if k==75:
  r=[.25,.22,.31,.276,.339][j];h=[.29,.352,.27,.317,.209][j]
  curve=[(.68,0),(.76,.03),(.8,.09),(.8,.17),(.91,.31),(1.015 if j==3 else .957,.54),(.925 if j==2 else .987,.84),(1,.942),(.983,.977),(.922,1),(.792,.998),(.737,.967),(.71,.888),(.68,.68),(.61,.51),(.53,.37),(.43,.277),(.3,.226),(.18,.209),(.07,.2)]
  q=turn([0,0,0],[(x*r,y*h) for x,y in curve],96,wear=.011)
  q[:,2]-=.012*exp(-((q[:,0]+.37*r)/.054)**2-((q[:,1]+.82*r)/.05)**2)
  return
 if k==74:
  a=[.31,.225,.32,.25,.36][j];b=[.079,.119,.094,.076,.168][j]
  q=block([0,0,0],[a,b,.047],25,[.018,.115,.039,.054,.027][j])
  q[:,2]-=[.002,.003,.013,.004,.003][j]*exp(-(q[:,0]/(.32*a))**2)*np.clip(q[:,2]/.047,0,1)
  if j==3:q[:,1]*=1-.5*q[:,2]/.047
  return
 if k==69:
  for a in range(2 if j==4 else 1):
   for t in range(3):
    phi=pi*2*t/3+pi*.5
    stone([.166*cos(phi)+a*.66,.173*sin(phi),0],[.197,.284 if j==1 else .217,[.18,.2,.265,.13,.152][j]],15,'rock',phi)
  return
 if k==76:
  if j<2:
   for t in range(1+j):stone([t*.76,0,0],[.41,.364,.365],19,'rock')
  elif j==3:turn([0,0,0],[(.16,0),(.17,.03),(.162,.21),(.14,.252),(.076,.293),(.033,.301)],69)
  else:block([0,0,0],[.26,.235,.47 if j==2 else .23],18,.076)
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
 if k in (67,87,111):
  w=[1.05,1.51,1.27,1.87,1.46][j]*(.51 if k==111 else 1)
  d=w*[.71,.61,.83,.43,.67][j]
  tone={67:'755a43',87:'994728',111:'c7b399'}[k]
  bed=stone([0,0,0],[w,d,.103*w],23,'smooth',tone=tone,tag=1)
  bed[:,2]=np.minimum(bed[:,2],.062*w+.003*w*sin(23*bed[:,0]/w))+.09*bed[:,2]
  sites=[]
  for t in range(260):
   r=U(.05,.125)*w if t<15 else U(.012,.058)*w
   x=U(-.39,.39)*w;y=U(-.38,.38)*d
   if (x/w)**2+(y/d)**2>.138 or any((x-a)**2+(y-b)**2<(r+v)**2 for a,b,v in sites):continue
   sites.append((x,y,r))
   if k==111 and t>3:
    # Ribbed convex bivalve shells, tapered to a small hinge.
    q=stone([0,0,0],[r*1.87,r*1.96,r*.64],5,'smooth',tone=R.choice(['f7e1bd','ede1ce','dca576','b8805a']),tag=2)
    q[:,0]*=.81+.34*q[:,1]/r
    q[:,2]*=1+.054*cos(26*np.arctan2(q[:,0],q[:,1]+r*1.18))
    rotate(q,U(-pi,pi));q+=[x,y,.062*w]
   else:
    stone([x,y,.042*w],[r*1.94,r*1.65,r*U(.79,1.6)],10 if t<13 else 4,'smooth' if k==67 else 'rock',U(-1,1),tone=R.choice(['796c55','908474','544b42']) if k==67 else None)
   if len(sites)>29:break
  return
 if k==85:
  height=radial_mesh(s,[0,0,0],[1.53,1.17,.64+.066*j],23,'wild',.09)
  trunk=turn([0,.31,0],[(.29,0),(.28,.42),(.26,.61),(.19,.719+.058*j),(.152,.857+.058*j),(.135,.934+.058*j),(.075,.928+.058*j)],52,tone='654731',tag=3,flutes=9,wear=.038)
  trunk[:,2]+=.045*sin(31*trunk[:,0]+j)*trunk[:,2]**6
  for branch in range(3+j):
   u=-.42+.85*branch/(2+j)
   path=[]
   for t in np.linspace(0,1,32):
    x=.051*(j-2)*t+u*(.13+1.19*t)+.052*sin(8*t+2*branch)
    y=.292-.821*t
    z=height(x,y)
    if z is None:break
    z=max(z,(.74+.058*j)*(1-.98*t))
    path.append([x,y,z])
   if len(path)<4:continue
   # Use an elliptical swept cross section along the exposed rock.
   r=U(.079,.123);a=np.arange(12)*pi/6;ids=np.arange(12);ne=(ids+1)%12
   p=[];f=[]
   for i,(x,y,z) in enumerate(path):
    t=i/(len(path)-1);radius=r*(1-.94*t)**1.43*(.94+.09*cos(i*1.4))
    p.append(np.stack([x+radius*cos(a),np.full(12,y),z+radius*.92*sin(a)-radius*.21],1))
    if i:
     v=i*12
     f.extend([np.stack(t,1) for t in [(v-12+ids,v-12+ne,v+ne),(v-12+ids,v+ne,v+ids)]])
   v=len(p)*12
   p.append(np.array([p[0].mean(0),p[-1].mean(0)]))
   f.extend([np.stack([ne,ids,np.full(12,v)],1),np.stack([ids+v-12,ne+v-12,np.full(12,v+1)],1)])
   s.put(np.vstack(p),np.vstack(f),[0,0,0],'795131',tag=3)
  return
 if k==110:
  height=radial_mesh(s,[0,0,0],[.76,.59,.349],22,'smooth',-.11)
  sites=[]
  for t in range(350):
   x,y=U(-.28,.28),U(-.24,.159)
   if [x*x+y*y>.036, y>.03, abs(x+.8*y)>.116,abs(y+.073)>.082,False][j]:continue
   r=U(.009,.028)*(.69 if j==1 else 1.)
   if any((x-u)**2+(y-v)**2<(r+a)**2 for u,v,a in sites):continue
   z=height(x,y)
   if z is None:continue
   sites.append((x,y,r))
   h=r*U(1.34,2.4)
   turn([x,y,z-h*.49],[(r,0),(r*.97,h*.43),(r*.56,h),(r*.325,h*.93),(r*.22,h*.54)],10,U(0,1),'e6d5ae',flutes=5,wear=.04,tag=2)
   if len(sites)>[42,62,47,37,76][j]:break
  return
 if k==107:
  length=[1.41,2.53,1.82,1.96,2.55][j]
  for i in range(2 if j==2 else 1):
   x=i*2.72
   block([x,0,0],[length,.96,.26],9,.046)
   for t in range(3):
    n=2+t%2
    for u in range(n):
     q=block([x+length*.84*((u+.5)/n-.5),0,.26+.218*t],[length*.84/n-.007,.79,.218],6,.034)
     if j==3:q[:,0]=x+(q[:,0]-x)*(1-.73*(abs(q[:,1])/.4)**2)
   block([x,0,.914],[length*.95,.90,.21],9,.027)
  return
 if k in (80,84,86,95,104,108,109,113,81,82,83):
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
   if k==84 and j==3 and t%2:y+=2.35*size
   positions.append((x,y,a))
   kind='wild' if k in (83,108,109) and (j+t)%3 else style
   q=stone([x,y,0],[a,b,h],max(7,int(31/sqrt(count))),kind,U(-.68,.68),tilt=U(-.15,.15))
   if k==81:q[:,0]+=(.21+.046*j)*q[:,2]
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
  block([x,y,z+a],[w*.87,w*.87,h-2*a],7,.015)
  # Recessed panel bounded by two mouldings on the face.
  for side in [-1,1]:
   block([x+side*.306*w,y-.449*w,z+a*1.41],[.06*w,.056*w,h-2.82*a],3,.006)
  plinth(x,y,z+h-a,w*1.23,w*1.23,a)
  if bud:finial(x,y,z+h,.337*w)
 def railing(x,y,z,length,h):
  block([x,y,z],[length,.223,h*.155],6,.031)
  block([x,y,z+.758*h],[length,.211,h*.143],6,.038)
  num=max(3,round(length/.262))
  for t in range(num):
   X=x+length*((t+.5)/num-.5)
   turn([X,y,z+.155*h],[(a*.069,b*h*.603) for a,b in [(1,0),(1,.07),(.62,.19),(.59,.31),(.91,.56),(.93,.68),(.57,.82),(.84,.94),(.84,1)]],10,wear=.003)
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
  panel(.877*w,.044,-.129,z+.057,h-.122,.014)
  block([0,-.15,z+.105],[w*.724,.024,h*.705],10,.008,tone='6b6b5d')
  # Unlettered memorial panel. A stone rosette instead of invented inscriptions.
  for t in range(10):
   a=t*pi/5
   q=stone([0,0,0],[.058,.027,.106],4,'smooth',tone='a9a692')
   rotate(q,a,1);q+=[0,-.168,z+.927*h]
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
  for i in range(n+1):
   block([L*i,0,0],[.537,d+.21,.24],5,.059)
   block([L*i,0,.24],[.393,d,.64],6,.043)
   block([L*i,0,.88],[.521,d+.16,.151],6,.045)
   if i<n:
    num=4 if j==2 else 2
    for u in range(num):block([L*(i+.5),d*((u+.5)/num-.5),1.031],[L-.006,d/num-.005,.21],6,.021)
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
   block([x,0,z],[.82*w-.12,.82*l-.135,h*.69],8,.032,tone='6b6953')
   block([x,.41*l,z+h],[.728,.16,.56],7,.036)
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
    r=w/2;Y=top-r-.395
    for side in [-1,1]:
     block([mid+side*(r+.119),0,Y-.174],[.36,.82,.174],5,.018)
    for m in range(13):
     q=block([0,0,0],[pi/13-.002,.608,.245 if m!=6 else .321],5,.022)
     radius=r+q[:,2];a=(m+.5)*pi/13-q[:,0]
     q[:,0]=mid+radius*cos(a);q[:,2]=Y+radius*sin(a)
   else:
    block([mid,0,top-.414],[w+.086,.684,.267],8,.021)
   block([mid,0,top-.149],[w+.112,.783,.149],7,.018)
   x=right
  return
 raise ValueError(k)
