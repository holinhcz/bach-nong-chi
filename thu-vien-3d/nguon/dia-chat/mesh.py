import ctypes as ct
import numpy as np
from numpy import sin,cos
def ptr(a):return a.ctypes.data_as(ct.c_void_p)
## Volume extraction
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def surface(d,o,step):
 g=vtk.vtkImageData();g.SetDimensions(*d.shape[::-1]);g.SetOrigin(*o);g.SetSpacing(step,step,step)
 g.GetPointData().SetScalars(numpy_to_vtk(d.ravel()))
 mc=vtk.vtkFlyingEdges3D();mc.SetInputData(g);mc.SetValue(0,0);mc.ComputeNormalsOff();mc.ComputeGradientsOff()
 main=vtk.vtkPolyDataConnectivityFilter();main.SetInputConnection(mc.GetOutputPort());main.SetExtractionModeToLargestRegion()
 clean=vtk.vtkCleanPolyData();clean.SetInputConnection(main.GetOutputPort());clean.PointMergingOff()
 sm=vtk.vtkSmoothPolyDataFilter();sm.SetInputConnection(clean.GetOutputPort());sm.SetRelaxationFactor(.29);sm.SetNumberOfIterations(3);sm.Update()
 return sm.GetOutput()
def simplify(model,count):
 dec=vtk.vtkQuadricDecimation();dec.SetInputData(model);dec.VolumePreservationOn()
 dec.SetTargetReduction(max(0,1-count/model.GetNumberOfPolys()));dec.Update()
 m=dec.GetOutput()
 p=vtk_to_numpy(m.GetPoints().GetData()).copy()
 f=vtk_to_numpy(m.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 return p,f

from scipy import ndimage as ndi
from catalog import rows
# All cutter operations share the same signed field. Values below zero
# are solid. The final pose and width are applied after simplification.
def field(k,j,lib,step=.021):
 if 3*k+j in (15,76,141):step=.019
 if 3*k+j in (40,69,70,71):step=.0225
 if k==15:step=.015
 g=np.random.default_rng(2105+91*k+j)
 U=g.uniform
 n=int(1.83/step)*2;m=int(1.49/step)*2;h=int(3.95/step)
 d=np.full((h,m,n),5,'f')
 def add(x,y,z,a,b,c,style='rock',angle=0,lean=0,taper=0,blend=.035,cut=False,tilt=0):
  # Compute only the local box of this volume.
  r=max(a,b)*(1+abs(taper))+abs(lean*c)+.26
  t=c+abs(tilt)*r+.25
  x0,x1=max(0,int(n//2+(x-r)/step)),min(n,int(n//2+(x+r)/step)+1)
  y0,y1=max(0,int(m//2+(y-r)/step)),min(m,int(m//2+(y+r)/step)+1)
  z0,z1=max(0,int(5+(z-t)/step)),min(h,int(5+(z+t)/step)+1)
  if x1<=x0 or y1<=y0 or z1<=z0:return
  box=d[z0:z1,y0:y1,x0:x1]
  W,Y,X=[(np.arange(p,q,dtype='f')-origin)*step-offset for p,q,origin,offset in [(z0,z1,5,z),(y0,y1,m//2,y),(x0,x1,n//2,x)]]
  X=X[None,None,:];Y=Y[None,:,None];W=W[:,None,None]
  Z=(W-tilt*X)/c;X=X-lean*W
  A=(cos(angle)*X+sin(angle)*Y)/a;B=(cos(angle)*Y-sin(angle)*X)/b
  radius=1-np.clip(Z,-1,1)*taper
  if style=='oval':
   f=(np.sqrt((A*A+B*B)/radius**2+Z*Z)-1)*min(a,b,c)
  else:
   if style=='hex':
    F=np.maximum(abs(B),abs(A)*.866+abs(B)*.5)
   elif style=='cone':F=np.sqrt(A*A+B*B)
   else:
    F=np.maximum(np.maximum(abs(A),abs(B)),np.maximum(abs(.81*A+.62*B)-.153,abs(.53*A-.79*B)-.14))
   f=np.maximum((F-radius)*min(a,b),(abs(Z)-1)*c)
   if style=='rock':
    f=np.maximum(f,(np.maximum(abs(.59*A-.72*Z+.37*B),abs(.34*A+.73*Z+.57*B))-1.055)*min(a,b,c))
    f=np.maximum(f,(abs(.68*A+.39*B+.57*Z)-1.16)*min(a,b,c))
  if cut:np.maximum(box,-f,out=box)
  else:
   s=np.maximum(0,blend-abs(f-box))
   np.minimum(box,f,out=box);box-=s*s*(.25/blend)
 R=add
 def O(*a,**kw):R(*a,style='oval',**kw)
 def C(*a,**kw):R(*a,style='cone',**kw)
 def hole(*a,**kw):O(*a,cut=True,**kw)
 def slot(x,z,rx,rz,ang=0,lean=0,tilt=0):R(x,0,z,rx,1.13,rz,'block',ang,lean,cut=True,tilt=tilt)
 v=j-1;A=.16*v;H=[1.,1.17,.87][j];amp=1.;floor=0.
 def rubble(num,x,y,r,scale,base=.02):
  for u in range(num):
   a=U(.085,scale);R(x+U(-r,r),y+U(-.22,.22),base+U(0,.085),a,a*U(.57,1),a*U(.47,1.02),angle=U(-2,2),tilt=U(-.5,.5),blend=.015)
 if k in (1,2,5,13,24,27,44,45,46):amp=.53
 if k==0:
  R(-.14,.05,.42,.86,.71,.68*H,angle=A,lean=.16*v,tilt=-.21+.14*j)
  R(.61,-.12,.22,.46,.57,[.36,.77,.26][j],angle=-.36,taper=.16)
  slot(.33,.97,.032,.42,.23,-.27+.17*j)
 elif k==1:
  R(0,0,.1,1,.49,.36,tilt=A)
  for t in range([8,6,13][j]):
   x=U(-.88,.88);h1=U(.65,1.83)-.47*abs(x)
   R(x,U(-.34,.34),.45*h1,U(.14,.31),U(.17,.34),.55*h1,angle=U(-1,1),lean=.12*v+.16,taper=.71,tilt=U(-.34,.34))
 elif k==2:
  for t in range(j+1):
   a=1/(j+1);R((t*2-j)*a,0,1.13,a*.89,.51+U(-.17,.15),1.5-.36*t,angle=A,lean=.13*v,taper=.16,tilt=U(-.59,.56))
  R(-.32,.08,.13,.72,.58,.35)
 elif k==3:
  R(0,0,.46,1,.78,.72,angle=A,tilt=A)
  slot(-.2,.77,.046,.61,.23,-.13*j)
  slot(.49,.96,.04,.67,-.33,.19)
  R(0,0,.54,1.23,1,.036,'block',.22,cut=True,tilt=-.15+.17*j)
  R(.1,.4,.5,.52,.32,.48)
 elif k==4 or k==25:
  count=[7,9,6][j];rise=(.196 if k==4 else .246)*H
  for t in range(count):
   a=(1-.39*(t/count)**2*(.4+j*.6))*(.93+U(-.07,.12))
   R(.09*sin(t*1.7)+A,.03*t,t*rise,a,.62+U(-.06,.06),rise*.64,'block',A+.03*sin(t),tilt=(.04,.29,-.14)[j])
  slot(.31,1.83,.034,1.07,-.1,.28)
 elif k==5:
  for t in range(6):
   x=t*.34-.88;R(x,U(-.11,.22),.88,.26,U(.36,.63),1.24+U(-.21,.18)+x*A,angle=U(-.24,.22),tilt=U(-.73,.82),lean=.07*v)
  R(.08,.21,.47,.86,.41,.79)
 elif k==6:
  R(-.21,.31,.39,.71,.41,.64,tilt=A)
  R(.06,0,1.06,1.1,.88,.29+.09*j,angle=A,tilt=.14*v)
  if j==2:R(-.28,-.14,.53,.65,.55,.12,tilt=.08)
  R(-.47,.18,.23,.5,.62,.31)
 elif k==7:
  R(-.09,.35,.48,.99,.39,.84*H,tilt=.3*v)
  R(.49*v,-.15,.34,.54,.47,.49,angle=.55,tilt=.28)
  rubble(30,0,-.53,1,.32)
 elif k==8:
  O(0,0,.09,1,.52,.42*H,angle=A)
  for t in range(1+j):hole(.21*v,.28*(t-1),.52,1.12,.097,.19,angle=A+.07,tilt=A*.4)
  amp=.39
 elif k==9:
  O(-.12,0,.024,.92,.76,.23+.14*j,angle=A,tilt=-.085,lean=.21)
  if j==2:O(.73,-.24,.04,.51,.38,.32)
  amp=.27
 elif k==10:
  for t in range(2+j):R(0,-.15+.79*t/(j+1),.12+.21*t,1-.08*t,.58,.245,angle=.03*t,tilt=A*.37,blend=.11)
  hole(.28*v,.06,.58+.17*j,.24,1.16,.35,angle=A,tilt=.1)
  amp=.62
 elif k==12:
  O(0,0,.08,.95,.64,.25)
  for _ in range(13):
   x=U(-.87,.87);R(x,U(-.4,.4),.14,.24,.22,U(.18,.51)*H,angle=U(-1,1),lean=.27,blend=.083)
  amp=1.32
 elif k==13:
  for t in range(7):
   x=.293*t-.9;R(x,0,.12,.19,.64,U(.29,.69)+.35*(x*v+.55),angle=A,tilt=.38,lean=-.37+.12*j,blend=.012)
  R(0,.06,.03,1,.52,.22)
 elif k==14:
  R(0,.08,.6,.91,.63,.88,tilt=-.16*v,taper=.08,angle=.24)
  hole(.35*v,-.57,.46,1.32,.59,.271+.076*j,tilt=.1*v)
  if j==2:hole(-.93,.1,.49,.37,.96,.27)
 elif k==15:
  R(0,0,.11,.9,.68,.52*H,tilt=.21*v,angle=.17)
  # Conical shells cemented to the upper shore surface.
  for t in range(46):
   x=U(-.67,.67);y=U(-.59,.09);z=.11+.52*H+.21*v*x
   r=U(.057,.102);C(x,y,z-.034,r,r,r*1.41,taper=.27,blend=.011)
   hole(x,y,z+r*1.04,r*.59,r*.59,r*.82)
  amp=.28
 elif k==16:
  R(.04,0,.28,1,.73,.49,angle=A,tilt=.24*v,lean=.21)
  O(-.28,.1,.45,.69,.56,.44*H,tilt=A)
  hole(.22,-.82,.32,.92,.31,.17,tilt=.24*v)
 elif k in (17,19,22,34):
  if k==22:O(0,0,.15,.94,.7,.62+[.08,-.19,.22][j],tilt=A)
  elif k==19:O(0,0,.29,1,.74,.68*H,angle=A);rubble(12,0,0,.74,.46,.43)
  else:R(0,0,.35,.96,.64,.64*H,angle=A,lean=.16*v,tilt=-A)
  for _ in range([36,78,46][j]):
   x=U(-.85,.85);z=U(.14,.96);r=U(.058,[.18,.109,.147][j])*(.72 if k==22 else 1)
   hole(x,U(-.74,-.52),z,r,r*1.4,r*.86)
  amp=1.0 if k!=22 else .76
 elif k==20:
  for row in range(-2,3):
   for col in range(-3,4):
    x=(col+.5*(row%2))*.308;y=row*.266
    if x*x+y*y*1.55>1.06:continue
    z=U(.81,1.13)+[1.11*(1-abs(x)-abs(y)),.82*x+.47,.81*y+.44][j]
    R(x,y,z*.5-.05,.145,.145,z*.5+.05,'hex',lean=A*.47,blend=.007,tilt=U(-.12,.13))
  R(0,0,.006,.96,.56,.12)
  amp=.19
 elif k==21:
  O(.05,0,.036,1,.68,.32+.06*j,tilt=A*.28)
  O(-.34,.24,.17,.58,.52,.26)
  if j==2:O(.67,-.38,.16,.48,.34,.24)
 elif k==23:
  R(0,0,.31,.86,.65,.65*H,tilt=A)
  rubble(22,0,.02,.77,.36,.8)
  slot(.08,.94,.06,.59,.32,.23*v);amp=1.31
 elif k==24 or k==45:
  R(0,0,.12,.59,.49,.32,tilt=A)
  C(-.09*v,0,.65,.36,.38,.73,taper=.19,lean=.11*v)
  if k==24:
   R(.052,0,1.44,.94,.62,.34,tilt=-.14*v,angle=A)
   if j==2:R(-.14,0,1.035,.57,.46,.117,tilt=.09)
  elif j==1:O(.05,0,1.94,.86,.65,.74)
  else:R(.06,0,1.79,.9,.67,.51,angle=A,tilt=[.28,0,-.08][j])
 elif k==26:
  O(0,0,.32,1,.68,.56+.1*j,tilt=.16*v,lean=.29)
  for t in range(2+j):hole(.17*v,-.57,.22+t*.24,1.5,.33,.12,angle=-.14,tilt=-A)
 elif k in (27,46):
  for t in range([1,2,4][j]):
   x=0 if not j else t*1.33/([1,1,3][j])-.66
   height=U(1.62,2.83)
   r=[.52,.31,.21][j]
   R(x,.23*sin(4*t),height*.45,r,r*1.1,height*.55,angle=U(-.3,.3),lean=.06*v,taper=.39,tilt=A)
   if k==27:R(x+.06*v*height,.23*sin(4*t),height,r*1.02,r*1.13,.18,tilt=.18*v)
  R(0,.03,.06,.92,.58,.31,taper=.28)
 elif k in (28,29,30):
  R(0,.06,.03,.96,.53,.19,blend=.098)
  count=[9,15,6][j]
  if k==30:O(0,.06,2.41,.85,.52,.31);C(.04,0,1.2,.285,.29,1.24,blend=.12)
  for t in range(count):
   x=U(-.79,.79);y=U(-.32,.33);r=U(.095,.21)
   length=U(.56,2.22)-.31*abs(x)
   if t==0:x=0;y=0;length=2.29;r=.22
   if k==30:
    x*=.47+.17*j
    C(x,y,1.23,r*.74,r*.8,1.23,taper=.22,lean=.07*v,blend=.083)
    C(x,y,2.07,r,r,.45,taper=-.51,blend=.11)
   else:
    C(x,y,length*.48,r,r,length*.5,taper=.87 if k==28 else .68,lean=.039*v,blend=.076)
    if k==29:O(x+.019*v*length,y,length*.925,r*.47,r*.47,r*.78,blend=.06)
  amp=.42
 elif k==31:
  for t in range(3+j):
   x=.29*sin(2*t+j);y=-.35+.254*t;a=1-.088*t;h1=.24+.183*t
   C(x,y,h1*.5-.02,a,.54,h1*.5+.025,taper=-.03,blend=.12)
   hole(x,y,h1+.018,a*.88,.45,.092)
  amp=.43
 elif k in (32,33,35):
  R(-.09,0,.11,.92,.72,.5,tilt=.21*v,angle=A)
  if j:O(.59,-.05,.11,.56,.53,.44*H,angle=-A)
  if k==33:floor=.45-.067*j;amp=.59
  if k==35:
   amp=.44
   for t in range(3):R(-.23+.12*t,.06,.57+t*.133,.83-.12*t,.62-.05*t,.086,tilt=.16*v,angle=.12*t,blend=.011)
   slot(-.21,.98,.026,.27,.35,.14)
 elif k in (36,39):
  O(0,0,.06,.99,.71,.28)
  if k==39:
   O(0,.12,.63,.96,.62,.91,blend=.11)
   hole(.13*v,-.38,.89,.7,.75,.63)
  for t in range(18 if k==36 else 37):
   if k==36:
    x=U(-.72,.72);y=U(-.41,.41);z=.04;r=U(.084,.21)
    l=U(.48,1.21)*(1-.39*abs(x))
    if not t:x=.04;y=0;l=1.58+.18*v;r=.25
   else:
    th=t*2.4;x=.13*v+.65*cos(th);z=.65+.54*sin(th);y=U(-.35,-.14)
    r=U(.079,.14);l=U(.18,.4)
   lean=.44*x if k==36 else -.87*x
   x+=l*.5*lean
   R(x,y,z+l*.5,r,r,l*.52,'hex',angle=t*.89,lean=lean,blend=.011)
   R(x+l*.5*lean,y,z+l+r*.49,r*.57,r*.57,r*.71,'hex',angle=t*.89,lean=lean,taper=.91,blend=.01)
  if k==39:
   # Small pyramidal crystals line the back wall and point toward the opening.
   for a1 in np.arange(-.52,.54,.104):
    for a2 in np.arange(-.51,.54,.106):
     x=a1+U(-.034,.034);z=a2+U(-.044,.044)
     rad=1-(x/.7)**2-(z/.63)**2
     if rad<.17:continue
     y=-.38+.75*np.sqrt(rad)
     r=U(.069,.127)
     # Approximate hexagonal terminations facing forward along -Y.
     O(x+.13*v,y-.026,z+.89,r,r*1.32,r,blend=.01)
     O(x+.13*v,y-.12,z+.89,r*.51,r*.92,r*.51,blend=.008)
  if k==36:rubble(15,0,-.23,.71,.194,.14)
  amp=.121
 elif k in (37,38):
  R(0,.08,.4,.88,.71,.71*H,tilt=A,angle=A,lean=.22*v)
  if k==38:rubble(23,.04,-.49,.73,.26,.53)
  else:slot(.53,1.1,.035,.49,.12,.35)
  amp=.31 if k==37 else .94
 elif k==43:
  O(0,0,.04,.84,.56,.25*H)
  for t in range(66):
   x=U(-1,1);y=U(-.64,.64);z=max(0,(1-np.hypot(x,1.4*y)))*[.58,1.06,.67][j]
   R(x,y,z,.21,.18,U(.12,.28),angle=U(-2,2),tilt=U(-.5,.5),blend=.012)
 elif k==44:
  R(.02,.08,.86,.95,.48,1.12*H,tilt=.17*v,angle=.11*v)
  hole(.13*v,0,.36,[.57,.36,.48][j],1,.89*H,lean=-.12*v)
  R(.13*v,0,.02,[.54,.31,.45][j],1,.42,'block',cut=True)
  R(-.82,.05,.12,.35,.52,.48,tilt=.2)
 elif k==47:
  for t in (-1,1):
   R(t*.72,0,.63,.56,.86,1.02+.26*v*t,lean=t*[.32,.045,.168][j],angle=A*t,tilt=.14)
  R(0,.05,.02,1,.85,.097)
  for t in range(4):hole(.101*sin(t*2+j),-.73+.48*t,.96,.172+.04*j,.44,1.16)
 else:raise ValueError(k)
 lib.erode(ptr(d),k,j,n,m,h,*map(ct.c_float,[step,amp,floor]))
 assert all(np.take(d,[0,-1],axis=i).min()>0 for i in range(3)),('bounds',k,j)
 d=ndi.gaussian_filter(d.clip(-.06,.06),1.02 if k in (17,19,22,23,34) else .61 if k==15 else .68)
 d=ndi.grey_closing(ndi.grey_opening(d,(2,2,2)),(2,2,2))
 d[ndi.binary_fill_holes(d<0)&(d>=0)]=-.016
 # Tighten the extraction bounds before meshing.
 b=ndi.find_objects((d<0).astype('u1'))[0]
 b=tuple(slice(s.start-2,s.stop+2) for s in b)
 origin=(np.array([s.start for s in b[::-1]])-[n//2,m//2,5])*step
 model=surface(d[b].copy(),origin,step)
 p,f=simplify(model,26200 if k not in (15,17,19,20,22,28,36,39) else 34800)
 p=p.astype(float)
 if k==28:p[:,1:]*=-1
 return p,f[:,::-1].copy()
def gravel(k,j):
 from scipy.spatial import ConvexHull
 g=np.random.default_rng(k*59+j+721)
 U=g.uniform
 v=vtk.vtkPlatonicSolidSource();v.SetSolidTypeToIcosahedron();v.Update()
 points=vtk_to_numpy(v.GetOutput().GetPoints().GetData()).astype(float)
 faces=vtk_to_numpy(v.GetOutput().GetPolys().GetData()).reshape(-1,4)[:,1:].astype(int)
 levels=[]
 for _ in range(4):
  levels.append((points,faces))
  pairs=np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]))
  edges,idx=np.unique(np.sort(pairs,axis=1),axis=0,return_inverse=True)
  ab,bc,ca=idx.reshape(3,-1)+len(points);a,b,c=faces.T
  faces=np.vstack([np.stack(cols,1) for cols in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))])
  mid=points[edges].mean(1)
  points=np.vstack((points,mid/np.linalg.norm(mid,axis=1)[:,None]))
 p=[];f=[];owners=[];positions=[];start=0
 for i in range(1800):
  a=max(.041,U(.14,.256)*(1+i/36)**(-.52))*(.72 if k in (40,41) else 1.)
  x=U(-1,1)
  y=U(-.56,.56)
  if (k,j) in [(11,0),(18,0),(40,1)]:y=.31*sin(3*x)+y*.43
  if (k,j)==(11,1):y=.29*np.sign(x)+y*.56
  if any((x-u)**2+(y-w)**2<(a+r)**2 for u,w,r in positions):continue
  positions.append((x,y,a))
  b=a*U(.51,.96);height=b*U(.42,.9)
  if k==18:height*=.57
  if k==42:b*=.6;height*=.64
  if k==41 and j==2:height*=.43
  ang=U(-1.5,1.5) if k!=11 else U(-.45,.12)
  if k in (41,42):
   q=g.normal(size=(U(20,45).__int__(),3));q=q/np.linalg.norm(q,axis=1)[:,None]*U(.48,.999,(len(q),1))
   hull=ConvexHull(q)
   ids,idx=np.unique(hull.simplices,return_inverse=True)
   q=q[ids];tri=idx.reshape(-1,3)
   A,B,C=q[tri].transpose(1,0,2)
   flip=(np.cross(B-A,C-A)*hull.equations[:,:3]).sum(1)<0
   tri[flip]=tri[flip,::-1]
  else:
   q,tri=levels[3 if a>.171 else 2 if a>.066 else 1]
   q=q*(.91+.066*sin(q[:,0]*4+q[:,1]*2+i)+.022*cos(q[:,2]*7+i))[:,None]
  X,Y,Z=q.T
  r=np.stack([x+a*X*cos(ang)-b*Y*sin(ang),y+b*Y*cos(ang)+a*X*sin(ang),height*(Z+.13*Y)],1)
  r[:,2]=np.maximum(0,r[:,2]-r[tri,2].max(1).min()-.001)
  p.append(r);f.append(tri+start);start+=len(r);owners.extend([len(p)-1]*len(r))
  if len(p)>=[65,49,97][j] and k!=41:break
 return np.vstack(p),np.vstack(f),np.array(owners)
def model(k,j,lib):
 if k in (11,18,40,41,42):p,f,group=gravel(k,j)
 else:
  p,f=field(k,j,lib)
  group=np.zeros(len(p),int)
  p[:,2]-=p[:,2].min()
 p[:,:2]-=(p[:,:2].min(0)+p[:,:2].max(0))*.5
 p*=1000*rows[k][1]*[1,.86,1.14][j]/np.ptp(p[:,0])
 return p,f,group
