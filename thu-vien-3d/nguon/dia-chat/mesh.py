import ctypes as ct
import numpy as np
from numpy import sin,cos
def ptr(a):return a.ctypes.data_as(ct.c_void_p)
## Volume extraction
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def surface(d,o,step):
 # Input is already isolated to ONE selected body. Remove internal residuals
 # only within that body, never rank the walls of a gorge against one another.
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
 if 3*k+j in (6,9,15,76,141):step=.019
 if 3*k+j in (40,69,70,71):step=.0225
 if k==15:step=.014
 if k==35:step=.016
 if k==39:step=.0165
 if k in (17,20,22,31):step=.0175
 if 3*k+j in (20,53):step=.0185
 if 3*k+j==62:step=.0165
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
   if style=='tip':
    # Prism oriented out of the geode towards -Y with a pyramidal termination.
    apex=np.clip(1.38+1.4*B,.025,1)
    section=np.maximum(abs(Z),.866*abs(A)+.5*abs(Z))
    f=np.maximum((section-apex)*min(a,c),(abs(B)-1)*b)
    np.minimum(box,f,out=box)
    return
   if style in ('pent','hept'):
    sides=5 if style=='pent' else 7
    F=np.maximum.reduce([A*cos(t)+B*sin(t) for t in np.arange(sides)*np.pi*2/sides])
   elif style=='hex':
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
  slot(.33,.97,.039,.42,.23,-.27+.17*j)
  R(-.82,-.5,.94,.31,.62,.39,angle=-.67,tilt=.58,cut=True)
  R(.73,-.51,.88,.58,.39,.39,angle=.54,tilt=-.46,cut=True)
 elif k==1:
  R(0,0,.1,1,.49,.36,tilt=A)
  for t in range([8,6,12][j]):
   x=U(-.88,.88);h1=U(.65,1.83)-.47*abs(x)
   R(x,U(-.34,.34),.45*h1,U(.096,.253),U(.19,.39),.55*h1,angle=U(-1,1),lean=.084 if j==2 else .12*v+.16,taper=.76 if j==2 else .84,tilt=U(-.34,.34))
 elif k==2:
  for t in range(j+1):
   a=1/(j+1);R((t*2-j)*a,0,1.13,a*.89,.51+U(-.17,.15),1.5-.36*t,angle=A,lean=.13*v,taper=.16,tilt=U(-.59,.56))
  R(-.24,.08,.17,.89,.57,.42,tilt=.23)
  R(.53,.1,.32,.38,.42,.64,lean=-.3,taper=.43)
  if j==2:R(.02,.38,.59,.87,.31,.88,tilt=-.32)
 elif k==3:
  R(0,0,.46,1,.78,.72,angle=A,tilt=A)
  slot(-.21,.93,.05,.67,.14+.13*j,-.08-.16*j)
  R(-.01,-.59,.74,.51,.39,.042,'block',-.24,tilt=.25-.31*j,cut=True)
  hole(.28,-.64,.87,.043,.35,.46,lean=.26,angle=.23)
  hole(-.33,-.48,1.09,.16,.25,.13)
 elif k==4:
  level=-.13
  for t in range([7,9,6][j]):
   thick=U(.29,.39) if t in (1,4) else U(.095,.217)
   a=1-.057*j*t+U(.01,.12)
   R(.069*sin(t*1.7)+A,.027*t,level+thick/2,a,.62+U(-.12,.076),thick/2+.021,'block',A+.047*sin(t),tilt=(.04,.29,-.14)[j],blend=.018)
   level+=thick
  slot(.31,1.83,.041,1.07,-.1,.28)
 elif k==25:
  R(-.04,.06,.59,.96,.7,[.88,1.33,1.09][j],taper=[.05,.14,.26][j],tilt=.06*v)
  for t in (.37,.83+.17*j):
   hole(.13,-.65,t,1.69,.24,.078,tilt=.14+.08*v)
  if j==0:R(-.26,-.11,.23,.92,.68,.27,tilt=.04)
  if j==1:slot(.31,1.77,.04,.48,.26,.28)
  amp=.47
 elif k==5:
  R(.04,.06,.89,1,.59,1.28,angle=.09*v,tilt=[-.17,.52,.13][j])
  R(-.4,-.27,.46,.43,.39,.81,taper=.13,angle=.39)
  if j==2:R(.33,-.19,1.23,.41,.41,1.59,taper=.65,tilt=.57)
  for x in [-.56,.16,.76]:
   hole(x,-.55,U(.67,1.88),.064,.36,1.07,lean=U(-.29,.25))
  R(.32,-.49,1.04,.61,.42,.045,'block',-.18,tilt=.41,cut=True)
  amp=.69
 elif k==6:
  R(-.21,.31,.39,.71,.41,.64,tilt=A)
  R(.06,0,1.06,1.1,.88,.29+.09*j,angle=A,tilt=.14*v)
  hole(.15,-.52,.67,.86,.5,.24,tilt=.06)
  if j==2:R(-.28,-.27,.45,.68,.62,.105,tilt=-.09)
  R(-.47,.18,.23,.5,.62,.31)
 elif k==7:
  R(-.09,.35,.48,.99,.39,.84*H,tilt=.3*v)
  R(.49*v,-.08,.26,.56,.34,.49,angle=.49,tilt=.29)
  hole(-.37,-.06,.81,.33,.3,.4,angle=-.4)
 elif k==8:
  O(0,0,.115,1,.58,.39*H,angle=.08*v,lean=.36)
  amp=.28
 elif k==9:
  O(-.12,0,.024,.92,.76,.23+.14*j,angle=A,tilt=-.085,lean=.21)
  if j==2:O(.86,-.24,.04,.56,.46,.32,tilt=.14)
  amp=.232
 elif k==10:
  R(0,.01,.52,1,.95,.8,taper=.08,angle=A*.41)
  amp=.63
 elif k==12:
  O(0,0,.08,1,.47,.24)
  for x in np.linspace(-.81,.84,7):
   R(x,.16*sin(x*4),.12,.26,.34,U(.19,.35)*H+.26*abs(x),angle=U(-.7,.7),lean=.31,blend=.088)
  if j==2:hole(-.23,-.34,.54,.2,.6,.43)
  amp=1.13
 elif k==13:
  R(0,0,.23,1,.63,.46,tilt=.28,lean=-.23)
  for x in [-.77,-.38,.14,.67]:
   R(x,U(-.14,.22),.27,U(.19,.37),U(.39,.61),U(.26,.66)+.21*x*v,angle=A,tilt=.55,lean=-.34,blend=.018)
  R(.21,-.46,.58,.87,.32,.047,'block',.29,cut=True,tilt=-.21)
  hole(-.38,-.57,.75,.1,.45,.63,lean=-.41)
  R(-.79,-.32,.18,.46,.48,.17,angle=-.48)
 elif k==14:
  R(0,.08,.6,.91,.63,.88,tilt=-.16*v,taper=.128,angle=.24)
  hole(.35*v,-.57,.46,1.47,.62,.27+.06*j,tilt=.03*v)
  if j==2:hole(-.93,.1,.49,.37,.96,.27)
  hole(.73,-.52,1.32,.38,.33,.49,lean=.3)
  hole(-.42,-.2,.44,.38,.19,.21)
 elif k==15:
  R(0,0,.11,.9,.68,.52*H,tilt=.21*v,angle=.17)
  spots=[]
  for t in range(480):
   cx,cy=[(-.36,-.23),(.28,-.19),(.12,.23)][t%[2,3,2][j]]
   x=cx+g.normal()*.213;y=cy+g.normal()*(.082 if j==2 else .194)
   r=U(.046,.101) if t<47 else U(.039,.062)
   if abs(x)>.68 or abs(y)>.5 or any(np.hypot(x-a,y-b)<(r+c)*.98 for a,b,c in spots):continue
   spots.append((x,y,r))
   z=.11+.52*H+.21*v*x
   rise=r*U(.72,1.42)
   R(x,y,z+rise*.21,r,r,rise*.78,'hex',t*.7,-.21*v,.31,.006,tilt=.21*v)
   hole(x-.18*v*rise,y,z+rise*.98,r*.42,r*.47,r*.61)
   if len(spots)>[41,59,33][j]:break
  amp=.196
 elif k==16:
  R(.04,0,.28,1,.73,.49,angle=A,tilt=.24*v,lean=.21)
  O(-.28,.1,.45,.69,.56,.44*H,tilt=A)
  hole(-.51,-.61,.69,.56,.25,.081,tilt=.24*v)
  hole(.22,-.82,.32,.92,.31,.17,tilt=.24*v)
 elif k==17:
  R(0,0,.35,.96,.66,.64*H,angle=.1*v,lean=.116*v,tilt=-A)
  # Honeycomb tafoni, clustered cells with eroded partitions.
  r=[.143,.086,.114][j]
  for t in range(int(.87/(r*1.62))+1):
   for u in range(int(1.49/(r*1.87))+1):
    x=-.79+1.87*r*(u+.5*(t%2))+U(-.021,.021);z=.16+1.62*r*t+U(-.02,.02)
    if (x+.13*v)**2+1.45*(z-.45)**2>.6 or (j==2 and abs(x)<.13):continue
    a=r*U(.68,.98)
    hole(x,-.629,z,a,U(.157,.298),a*.97,tilt=U(-.25,.31))
  amp=.44
 elif k==19:
  R(0,.05,.34,.85,.61,.54*H,tilt=.16*v,angle=A)
  rubble(19,0,0,.74,.41,.58)
  for t in range(34):
   x=U(-.77,.78);z=U(.11,.95);r=U(.052,.168)
   hole(x,U(-.7,-.46),z,r,r*1.44,r*.71)
  hole(.39*v,-.57,.41,.25,.37,.21+j*.084)
  if j==1:slot(.33,.94,.087,.57,.25,.28)
  amp=.99
 elif k==22:
  O(0,0,.17,.96,.7,[.69,.36,.55][j],tilt=A,lean=.23*v)
  if j==2:O(.37,-.08,.44,.49,.54,.51)
  for t in range(75):
   x=U(-.87,.87);r=U(.027,.077)
   hole(x,U(-.67,-.36),U(.1,.72),r*1.25,r,r*.71,tilt=A)
  amp=.61
 elif k==34:
  R(0,0,.35,.96,.64,.64*H,angle=A,lean=.16*v,tilt=-A)
  for t in range(94):
   r=U(.031,.12)
   hole(U(-.91,.92),U(-.74,-.51),U(.15,.96),r*.77,r*1.36,r*1.17)
  if j==2:hole(.66,-.28,.91,.46,.68,.42)
  amp=.79
 elif k==20:
  for row in range(-2,3):
   for col in range(-4,5):
    x=(col+.5*(row%2))*.311+U(-.012,.012);y=row*.27+U(-.009,.009)
    if (x*x*.58+abs(y)*1.7>1.17 if j==2 else x*x+y*y*1.55>U(.89,1.24)):continue
    z=U(.86,1.22)+[1.11*(1-abs(x)-abs(y)),.82*x+.47,.81*y+.44][j]
    r=U(.122,.154);style=g.choice(['pent','hex','hept'],p=[.18,.64,.18])
    R(x,y,z*.5-.05,r,r,z*.5+.05,style,angle=.46+U(-.17,.17),lean=A*.38,blend=.006,tilt=U(-.51,.37))
    if U()<.15:hole(x,y-.13,z*.68,.17,.094,.042,tilt=.16)
  R(0,0,.006,1.27 if j==2 else 1,.46 if j==2 else .66,.17)
  amp=.176
 elif k==21:
  O(.05,0,.036,1,.68,.32+.06*j,tilt=A*.28)
  O(-.34,.24,.23,.71,.46,.265,angle=-.35+.27*j,blend=.041)
  if j==2:O(.67,-.38,.16,.48,.34,.24)
 elif k==23:
  R(0,0,.31,.86,.65,.65*H,tilt=A)
  rubble(22,0,.02,.77,.36,.8)
  hole(.08,-.21,1.12,.06+.024*j,.98,.62,angle=.32,lean=.25*v);amp=1.21
 elif k==24:
  O(-.13,-.02,.04,.73,.57,.39,tilt=-.07,blend=.13)
  C(-.12*v,0,.64,.355,.37,.65,taper=.39,lean=.18*v,blend=.23)
  C(.02,0,1.12,.43,.41,.34,taper=-.54,lean=.14,blend=.17)
  R(.065,0,1.48,.99,.72,.29,tilt=-.11*v,angle=A,blend=.14)
  hole(.34,-.41,.67,.26,.29,.28)
  if j==2:R(-.1,0,1.01,.76,.6,.116,tilt=.05)
 elif k==45:
  # Separate cap, with a horizontal bearing plane. Trim after weathering.
  R(.01,.02,.31,.52,.48,.81,taper=.49,tilt=.07*v,lean=-.06*v)
  R(-.17,.04,.09,.53,.57,.36,angle=-.43)
  if j==1:O(.01,0,1.93,.88,.65,.8)
  else:R(.04,0,1.75,.88,.68,.59,angle=A,tilt=[.31,0,-.06][j],taper=.14*v)
  amp=.49
 elif k==26:
  R(0,0,.27,1,.63,.59+.11*j,tilt=.21*v,angle=.14,lean=.43,taper=.28)
  R(0,-.58,.94,1.4,.57,.45,'block',-.33,cut=True,tilt=-.21)
  if j==1:hole(.23,-.61,.36,1.22,.43,.23,angle=-.22)
  if j==2:hole(-.22,-.55,.42,1.39,.25,.085,angle=-.14,tilt=-.19)
  amp=.31
 elif k==27:
  for t,x in enumerate([[0],[-.48,.45],[-.77,-.19,.32,.82]][j]):
   height=[2.49,1.72,2.17,1.48][t]+U(-.25,.18)
   r=[.54,.34,.23][j];y=.24*sin(4*x)
   R(x,y,height*.45,r,r*1.18,height*.55,angle=U(-.38,.33),lean=.055*v,taper=.48,tilt=A)
   O(x,y,.09,r*1.52,r*1.43,.56*height*.64,lean=.12,blend=.16)
   if t!=2:R(x+.05*v*height,y,height,r*(1.06 if t!=1 else .67),r*1.02,.16,tilt=.18*v)
 elif k==46:
  for t,x in enumerate([[0],[-.54,-.03,.58],[-.49,.31]][j]):
   a=[.52,.31,.39][j];y=.21*cos(5*x)
   h1=([2.77],[2.1,2.64,1.38],[2.41,.87])[j][t]
   R(x,y,h1*.46,a,a*1.26,h1*.54,angle=.24*t,lean=-.066,taper=.22,tilt=.6*(-1)**t)
   R(x+.18,y-.25,.26,a,.33,h1*.37,taper=.53,tilt=-.5)
   hole(x-.12,y-a,1.41,.076,.15,1.27,lean=-.05)
  if j==2:R(.59,-.37,.21,.53,.28,.28,tilt=.36,angle=-.48)
  amp=.89
 elif k in (28,29):
  O(-.12,.08,.01,.88,.52,.26,blend=.15)
  for t in range([9,16,7][j]):
   x=U(-.72,.72);y=U(-.31,.31);r=U(.084,.2)
   length=U(.48,1.95)-.41*abs(x)
   if t==0:x=-.18;y=0;length=2.22;r=.21
   if j==2 and t==1:x=.41;y=.05;length=1.92;r=.174
   if k==28 and j==1:
    x=-.74+.094*t;y=.17*sin(7*x);length=1.48+.46*cos(4*x)+U(-.29,.23);r=.118
   O(x,y,.09,1.57*r,1.45*r,.23*length,blend=.12)
   C(x,y,length*.48,r,r,length*.5,taper=.88 if k==28 else .58,lean=.039*v,blend=.066)
   if k==29:
    O(x+.019*v*length,y,length*.925,r*.56,r*.54,r*.83,blend=.06)
    if j==2:O(x+.02,y,.26,r*1.21,r*1.16,.28)
  amp=.47
 elif k==30:
  O(0,.05,.04,.87,.5,.29);O(.12,0,2.64,.91,.51,.36)
  for x in [[-.08],[-.41,.37],list(np.linspace(-.68,.59,9))][j]:
   y=.14*sin(9*x);r=[.36,.195,.108][j]
   C(x,y,.61,r,r, .75,taper=.54,lean=.08,blend=.16)
   C(x+.09,y,1.91,r*1.17,r, .82,taper=-.62,lean=.043,blend=.135)
   for a in range(6):
    dx=r*.61*cos(a*1.05);dy=r*.67*sin(a*1.05)
    O(x+.06+dx,y+dy,U(.79,1.95),r*.25,r*.24,1.04,lean=.054,blend=.086)
  amp=.54
 elif k==31:
  # Offset basins with a down-slope spill point at each rim.
  R(0,.02,.15,.96,.91,.41,tilt=.045,angle=A)
  amp=.24
 elif k in (32,33):
  R(-.15,0,.11,.86,.71,.47,tilt=.22*v,angle=A)
  if j:O(.62,-.07,.11,.57,.53,.47*H,angle=-A)
  if j==1:hole(.29,-.12,.72,.11,.67,.34,angle=-.17)
  if k==33:
   floor=.35-.061*j;amp=.68
   if j==2:hole(.21,0,.64,.157,.93,.274,angle=.31)
  if k==32:slot(-.48,.76,.041,.34,.42,-.16)
 elif k==35:
  O(0,0,.09,.97,.74,.72,angle=.17*v)
  amp=.32
 elif k in (36,39):
  if k==36:
   R(-.06,.015,.02,.82,.49,.204,tilt=.13*v,angle=.21)
   for t in range(14):
    R(U(-.73,.74),U(-.41,.41),.05,U(.13,.32),.22,U(.09,.31),angle=U(-2,2))
  else:
   O(.09,.08,.12,.69,.49,.32)
  if k==39:
   O(0,.12,.63,.94-.14*v,.61,.92+.21*v,blend=.11,lean=.24*v)
   hole(.13*v,-.38,.86,.67-.146*v,.75,.62+.135*v,lean=.18*v)
  for t in range(18 if k==36 else 46):
   if k==36:
    x=U(-.72,.72);y=U(-.41,.41);z=.04;r=U(.084,.21)
    l=U(.48,1.21)*(1-.39*abs(x))
    if not t:x=.04;y=0;l=1.58+.18*v;r=.25
   else:
    th=t*2.4+U(-.35,.35);x=.13*v+(.65-.146*v)*cos(th);z=.8+(.56+.135*v)*sin(th);y=U(-.35,-.14)
    r=U(.058,.102);l=U(.11,.29)
   lean=.44*x if k==36 else -.87*x
   x+=l*.5*lean
   R(x,y,z+l*.5,r,r,l*.51,'hex',angle=t*.89,lean=lean,blend=.011)
   R(x+l*.5*lean,y,z+l+r*.49,r*.6,r*.6,r*U(.56,.87),'hex',angle=t*.89,lean=lean,taper=U(.68,.94),tilt=U(-.27,.26),blend=.01)
  if k==39:
   # Cluster terminations on the positive-Y half of the cavity.
   for t in range(181):
    theta=2.4*t;dist=np.sqrt(t/191)
    x=(.67-.146*v)*dist*cos(theta)+U(-.024,.024)
    z=(.62+.135*v)*dist*sin(theta)+U(-.024,.024)
    rad=1-(x/(.67-.146*v))**2-(z/(.62+.135*v))**2
    if rad<.05:continue
    y=-.38+.75*np.sqrt(rad)
    r=U(.047,.089)
    R(x+.13*v+.18*v*z,y-.052,z+.86,r,U(.126,.251),r,'tip',angle=-.54*x+U(-.18,.18),tilt=-z*.41)
  if k==36:rubble(15,0,-.23,.71,.194,.14)
  amp=.094
 elif k in (37,38):
  R(0,.08,.4,.88,.71,.71*H,tilt=A,angle=A,lean=.22*v)
  if k==38:
   slot(.04,1.09,.038,.62,.13,.31*v)
   for t in range(32):
    r=U(.04,.143);z=U(.17,.94)
    R(.31*v*(z-.48)+U(-.19,.19),U(-.72,-.57),z,r,r,r,'block' if j==2 else 'rock',angle=U(-.85,.73),tilt=U(-.52,.49),blend=.01)
  elif j==0:slot(.53,1.1,.035,.49,.12,.35)
  elif j==1:hole(-.73,-.48,.91,.47,.39,.44)
  else:R(-.49,-.11,.23,.5,.57,.39,angle=-.55)
  amp=.26 if k==37 else .68
 elif k==44:
  R(.02,.08,.86,.97,.46,1.12*H,tilt=.26*v,angle=.11*v,taper=.124)
  hole(.115*v,0,.36,[.58,.36,.49][j],1.45,.91*H,lean=-.12*v,angle=.13+.09*v)
  R(.115*v,0,.02,[.55,.32,.45][j],1.2,.43,'block',.13+.09*v,cut=True)
  R(-.84,.09,.16,.39,.5,.51,tilt=.27)
  if j==2:R(.87,.06,.16,.263,.41,.41,tilt=-.21,angle=.17)
  hole(.99,-.44,.29,.28,.31,.19)
  if j!=2:hole(-.26,-.34,1.17,.047,.26,.29,angle=.25,lean=.29)
  if j!=2:hole(.43,-.14,2.02*H,.28,.51,.18,tilt=-.16)
 elif k==47:
  # Excavate the pass from a continuous mass. Force the cut through BOTH ends.
  R(0,.03,.77,1.25,.97,1.05,tilt=.12*v,angle=.035,lean=.045)
  for t in (-1,1):
   R(t*.7,-.12*t,.89,.48,.84,1.21+.18*v*t,angle=.05*t,tilt=.21*t)
   hole(1.24*t,.32*t,.93,.29,.16,.86,lean=-.25*t)
  amp=.68
 else:raise ValueError(k)
 lib.erode(ptr(d),k,j,n,m,h,*map(ct.c_float,[step,amp,floor]))
 X=(np.arange(n,dtype='f')-n//2)[None,None,:]*step
 Y=(np.arange(m,dtype='f')-m//2)[None,:,None]*step
 Z=(np.arange(h,dtype='f')-5)[:,None,None]*step
 if k==31:
  curve=Y+.18*cos(X*3+.71*j)+.049*sin(11*X+.3*j)+.025*cos(24*X)
  level=.112+.026*Y
  for t in range(2+j):
   lip=-.6+t*1.33/(2+j)+.123*sin(4*X+2*t)+.04*cos(8*X-t)
   distance=curve-lip
   notch=np.exp(-((X-.38*sin(3*t+j))/.157)**2)
   level=level+.13*np.clip(distance/.067,0,1)+(.095-.092*notch)*np.exp(-((distance-.091)/.046)**2)
  edge=np.hypot(X/.98,Y/.91)-1+.045*sin(9*Y+3*X)+.028*sin(16*X-4*Y)
  level=level+(.092-.085*np.exp(-((X-.32*v)/.21)**2)*(Y<0))*np.exp(-((edge+.071)/.05)**2)
  d=np.maximum(np.maximum(edge,Z-level),-Z).astype('f')
  d+=.007*sin(26*X+16*Y)*cos(41*Z-9*X)*np.clip(12*Z,0,1)
 if k==35:
  # Curved sheets break away from the dome along incomplete arcs.
  radius=np.sqrt((X/.97)**2+(Y/.74)**2+((Z-.09)/.72)**2)
  # Spalled sheets detach along their thin leading edges and merge at the roots.
  for t in range(2):
   u=X*cos(1.46*j+.63*t)+Y*sin(1.46*j+.63*t)
   w=Y*cos(1.46*j+.63*t)-X*sin(1.46*j+.63*t)
   edge=u+.16*sin(w*7+.54*j)+.056*sin(15*w)+.036*sin(21*w-4*Z)
   bound=edge+.34*t-.11+.23*v
   lift=np.clip(1+bound/.64,0,1)
   layer=abs(radius-1-(.145+.118*t)*lift)-.064
   d=np.minimum(d,np.maximum(layer,bound))
  np.maximum(d,-Z,out=d)
 if k==8:
  # Open-ended channels follow the fall of the convex back.
  line=Y-.096*sin(3*X+.4*j)
  trough=np.exp(-(line/.126)**2)
  if j==2:trough=np.maximum(trough,np.exp(-((line-.215*(1-X))/.113)**2))
  d+=.115*trough*np.clip(Z*5,0,1)
 if k==9 and j==2:
  np.maximum(d,.025-abs(X-.48+.22*Y+.031*sin(6*Y)),out=d)
 if k==10:
  line=X-.23*v-.135*sin(3*Y+.7)
  stairs=sum(.245*np.clip((Y+.47-t*1.04/(j+1))*18,0,1) for t in range(j+1))
  level=.24+.14*Y+stairs-.162*np.exp(-(line/(.24+.045*j))**2)
  level+=.036*sin(13*X+6*Y)*np.clip(abs(line)*2,0,1)
  np.maximum(d,Z-level,out=d)
 if k==47:
  centre=[.075*sin(3.7*Y),.055*sin(4*Y),.255*sin(3.14*Y+.14)][j]
  width=[.12+.26*Z,.179+.024*Z,.203+.064*Z][j]
  np.maximum(d,width-abs(X-centre)+.023*sin(7*Y+6*Z+2*X)+.024*cos(12*Z+2*Y),out=d)
 if k==45:
  np.maximum(d,.10-abs(Z-1.11),out=d)
 assert all(np.take(d,[0,-1],axis=i).min()>0 for i in range(3)),('bounds',k,j)
 d=ndi.gaussian_filter(d.clip(-.06,.06),.85 if k in (17,19,22,23,34) else .66)
 d=ndi.grey_closing(ndi.grey_opening(d,(2,2,2)),(2,2,2))
 d[ndi.binary_fill_holes(d<0)&(d>=0)]=-.016
 # Select complete bodies by volume before processing their surface meshes.
 count=2 if k in (45,47) or (k,j)==(9,2) else 1
 labels,total=ndi.label(d<0)
 ids=np.argsort(np.bincount(labels.ravel())[1:])[::-1][:count]+1
 assert len(ids)==count
 bounds=ndi.find_objects(labels)
 parts=[]
 budget=34800 if k in (15,17,19,20,22,28,30,36,39,47) else 27200
 for i in ids:
  b=tuple(slice(max(s.start-2,0),s.stop+2) for s in bounds[i-1])
  values=d[b].copy()
  values[(labels[b]!=i)&(values<0)]=.03
  origin=(np.array([s.start for s in b[::-1]])-[n//2,m//2,5])*step
  p,f=simplify(surface(values,origin,step),budget//count)
  p=p.astype(float)
  if k==28:p[:,1:]*=-1
  p[:,2]-=p[:,2].min()
  parts.append((p,f[:,::-1].copy()))
 if k==45:
  parts.sort(key=lambda pair:np.ptp(pair[0][:,0]))
  base,top=[a for a,b in parts]
  top[:,2]+=base[:,2].max()+.0001
 if k==47:
  assert all(np.ptp(p[:,0])>.65 for p,f in parts)
 if k==7:
  # Keep detached talus editable and out of the wall.
  front=parts[0][0][:,1].min()
  spots=[]
  for t in range(650):
   r=U(.12,.31) if t<12 else U(.024,.098)
   x,y=U(-1,1),front-U(r+.02,.75)
   if j==2 and abs(x-.16)<.21+r:continue
   if any((x-u)**2+(y-w)**2<(r+s)**2 for u,w,s in spots):continue
   spots.append((x,y,r))
   q,tri=shard(g,38)
   q*=r*np.array([1,.87,U(.52,1.12)])
   q[:,2]-=q[:,2].min();q[:,:2]+=[x,y]
   parts.append((q,tri))
   if len(spots)>=48:break
 return combine(parts)

def shard(g,num):
 from scipy.spatial import ConvexHull
 q=g.normal(size=(num,3));q=q/np.linalg.norm(q,axis=1)[:,None]*g.uniform(.57,1,(len(q),1))
 hull=ConvexHull(q)
 ids,idx=np.unique(hull.simplices,return_inverse=True)
 q=q[ids];tri=idx.reshape(-1,3)
 A,B,C=q[tri].transpose(1,0,2)
 flip=(np.cross(B-A,C-A)*hull.equations[:,:3]).sum(1)<0
 tri[flip]=tri[flip,::-1]
 return q,tri

def combine(parts):
 p=[];f=[];ids=[];n=0
 for i,(a,b) in enumerate(parts):
  p.append(a);f.append(b+n);ids.append(np.full(len(a),i,int));n+=len(a)
 return np.vstack(p),np.vstack(f),np.concatenate(ids)

def gravel(k,j):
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
  if k==41:a=U(.016,[.064,.165,.103][j])/(1+i/259)**.32
  x=U(-1,1);y=U(-.56,.56)
  if x*x+(y*1.73)**2>U(.72,1.41):continue
  if k in (11,18) and i>65 and positions and U()<.25:
   u,w,d=positions[g.integers(min(12,len(positions)))]
   phi=U(-1.19,1.16)
   x=u+(a+d+.011)*cos(phi);y=w+(a+d+.011)*sin(phi)
   if abs(x)>.96 or abs(y)>.52:continue
  if (k,j) in [(11,0),(18,0)]:y=.268*sin(3*x)+y*.54
  if (k,j)==(40,1):y=.31*sin(3*x)+y*.43
  if (k,j)==(11,1):y=.29*np.sign(x)+y*.56
  if any((x-u)**2+(y-w)**2<(a+r)**2 for u,w,r in positions):continue
  positions.append((x,y,a))
  b=a*U(.51,.96);height=b*U(.42,.9)
  if k==18:height*=.54
  if k==42:b*=[.49,.71,.78][j];height*=[.78,.42,.86][j]
  if k==41 and j==2:height*=.43
  ang=U(-1.5,1.5) if k!=11 else U(-.45,.12)
  if k in (41,42):
   q,tri=shard(g,g.integers(19,48))
   if k==42:ang=.44*j+U(-.37,.31)
  else:
   q,tri=levels[3 if a>.171 else 2 if a>.066 else 1]
   q=q*(.902+.066*sin(q[:,0]*4+q[:,1]*2+i)+.022*cos(q[:,2]*7+i))[:,None]
  X,Y,Z=q.T
  r=np.stack([x+a*X*cos(ang)-b*Y*sin(ang),y+b*Y*cos(ang)+a*X*sin(ang),height*(Z+U(-.28,.28)*Y)],1)
  r[:,2]=np.maximum(0,r[:,2]-r[:,2].min())
  p.append(r);f.append(tri+start);start+=len(r);owners.extend([len(p)-1]*len(r))
  if len(p)>=([147,113,168] if k==41 else [74,56,103])[j]:break
 return np.vstack(p),np.vstack(f),np.array(owners)
def model(k,j,lib):
 if k==43:
  from pathlib import Path
  with np.load(Path(__file__).with_name('pile%d.npz'%j)) as settled:
   p,f,group=settled['p'],settled['f'],settled['group']
 elif k in (11,18,40,41,42):p,f,group=gravel(k,j)
 else:
  p,f,group=field(k,j,lib)
  p[:,2]-=p[:,2].min()
 p[:,:2]-=(p[:,:2].min(0)+p[:,:2].max(0))*.5
 p*=1000*rows[k][1]*[1,.86,1.14][j]/np.ptp(p[:,0])
 return p,f,group
