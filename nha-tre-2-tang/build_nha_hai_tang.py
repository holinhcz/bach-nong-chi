import bpy,math,random,sys,json
from math import sin,cos,pi,atan2,sqrt
from mathutils import Vector, Quaternion
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
R=random.Random(904)
bpy.ops.wm.read_factory_settings(use_empty=True)
A=math.tau
def lin(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
def color(s):return tuple(lin(int(s[i:i+2],16)/255) for i in (0,2,4))
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def mult(a,t):return tuple(min(1,max(0,x*t)) for x in a)
def mat(name,base,rough,leaf=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color(base),1);m.use_nodes=True
 d=m.node_tree.nodes.get('Principled BSDF');d.inputs['Roughness'].default_value=rough
 d.inputs['Specular IOR Level'].default_value=.10
 c=m.node_tree.nodes.new('ShaderNodeVertexColor');c.layer_name='TreColor';m.node_tree.links.new(c.outputs['Color'],d.inputs['Base Color'])
 return m
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def vertex(self,p,c):
  self.v.append(tuple(p));self.c.append((*c,1));return len(self.v)-1
 def face(self,*ids):self.f.append(ids)
 def build(self,name,m):
  data=bpy.data.meshes.new(name);data.from_pydata(self.v,[],self.f);data.update()
  ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);data.materials.append(m)
  for p in data.polygons:p.use_smooth=True
  a=data.color_attributes.new(name='TreColor',type='BYTE_COLOR',domain='POINT')
  a.data.foreach_set('color',[x for c in self.c for x in c]);return ob
def tube(batch,coords,radii,c0,c1,sides=7):
 rings=[]
 for i,p in enumerate(coords):
  delta=(coords[min(i+1,len(coords)-1)]-coords[max(0,i-1)]).normalized()
  side=delta.cross(Vector((0,0,1) if abs(delta.z)<.92 else (0,1,0))).normalized();up=delta.cross(side)
  row=[]
  for j in range(sides):
   a=A*j/sides
   col=mult(mix(c0,c1,i/(len(coords)-1)),.82+.19*(1+sin(a+.3))*.5)
   row.append(batch.vertex(p+radii[i]*(side*cos(a)+up*sin(a)),col))
  rings.append(row)
 for k in range(len(coords)-1):
  for j in range(sides):
   l=(j+1)%sides;batch.face(rings[k][j],rings[k][l],rings[k+1][l],rings[k+1][j])
 batch.face(*rings[0][::-1]);batch.face(*rings[-1])
R=random.Random(56931)
B=Batch();F=Batch();W=Batch();H=Batch();ROOF=Batch();FIB=Batch();TIE=Batch();DETAIL=Batch();flatfaces={}
Z=Vector((0,0,1))
def vec(p):return Vector(p)
def pal(*x):return [color(a) for a in x]
bam=pal('998265','a18b6a','8b775b','b19a76','bcab8b','a09270','8f8265')
wood=pal('705c48','886c50','91795d','9b8262','6f5a48','8f7256')
woven=pal('a98f6e','ae9777','ad9471','a38b6c','b5a383','9d8667','ae9576')
straw=pal('887760','9b8c75','8c7c64','a5947a','918169','9c8d74','b1a087','97856b','8b7960')
tanNode=color('6d624d');rope=color('51463a');ropeLite=color('82705a')
def box(b,p,s,cols):
 x,y,z=p;a,c,d=(v/2 for v in s)
 pts=[(x-a,y-c,z-d),(x+a,y-c,z-d),(x+a,y+c,z-d),(x-a,y+c,z-d),
      (x-a,y-c,z+d),(x+a,y-c,z+d),(x+a,y+c,z+d),(x-a,y+c,z+d)]
 ix=[b.vertex(q,mult(cols,t)) for q,t in zip(pts,[.87,.88,.87,.86,1.02,1.06,1.08,1.03])]
 flatfaces.setdefault(b,set()).update(range(len(b.f),len(b.f)+6))
 for seq in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:b.face(*(ix[i] for i in seq))
def plank(a,b,w,h,col,mesh=F):
 a,b=vec(a),vec(b);t=(b-a).normalized();side=t.cross(Z)
 if side.length<.01:side=Vector((1,0,0))
 else:side.normalize()
 u=side.cross(t).normalized()
 rings=[]
 for p in [a,b]:
  rings.append([mesh.vertex(p+side*x+u*y,mult(col,1.06 if y>0 else .81)) for x,y in [(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]])
 l,r=rings
 for i in range(4):j=(i+1)%4;mesh.face(l[i],l[j],r[j],r[i])
 mesh.face(*l[::-1]);mesh.face(*r)
def bamboo(a,b,r,batch=B,nodes=True,taper=.93,tint=None):
 a,b=vec(a),vec(b);D=b-a;L=D.length
 if L<.01:return
 t=D.normalized();v=t.cross(Z if abs(t.z)<.94 else Vector((1,0,0))).normalized();u=t.cross(v)
 n=12 if r>.046 else 9
 tint=tint or R.choice(bam)
 off=R.uniform(.03,.20);length=R.uniform(.27,.42) if r>.054 else R.uniform(.21,.34)
 stamps=[(0,1,0),(L,1,0)]
 if nodes:
  while off<L-.023:
   h=min(.008,r*.26)
   for q,amp,c in [(-h*1.7,1,0),(-h*.47,1.073,.46),(.30*h,1.076,.52),(1.13*h,1,.23)]:
    if 0<off+q<L:stamps.append((off+q,amp,c))
   off+=length*R.uniform(.93,1.16)
 stamps.sort();rows=[]
 for p,amp,c in stamps:
  pos=a+t*p+u*sin(p/L*pi)*r*.20;rr=r*amp*(1-(1-taper)*p/L)*(1+.021*sin(p*20.4)+.015*cos(p*48))
  row=[]
  for j in range(n):
   k=A*j/n
   color0=mult(mix(tint,tanNode,c),.96+.073*cos(k-.8)+.045*sin(k*5+.34)+.027*sin(k*12+p*1.9))
   row.append(batch.vertex(pos+(v*cos(k)+u*sin(k))*rr,color0))
  rows.append(row)
 for k in range(len(rows)-1):
  for j in range(n):l=(j+1)%n;batch.face(rows[k][j],rows[k][l],rows[k+1][l],rows[k+1][j])
 batch.face(*rows[0][::-1]);batch.face(*rows[-1])
def wrap(p,r,turns=4,vert=True):
 p=vec(p);n=turns*12
 pts=[]
 for k in range(n+1):
  a=A*k/12;off=(k/n-.5)*.059
  pts.append(p+Vector((r*cos(a),r*sin(a),off)) if vert else p+Vector((off,r*cos(a),r*sin(a))))
 tube(TIE,pts,[.0052]*(n+1),rope,ropeLite,5)
# Ground floor lines and balcony deck. Main frame is reinforced at the band joists.
LX=2.71;LY=2.12;deck0=.26;deck1=2.78;wallTop=5.05
baseCols=[(-LX,-LY),(LX,-LY),(-LX,LY),(LX,LY),(-LX,0),(LX,0),(0,LY)]
for x,y in baseCols:
 box(DETAIL,(x,y,.078),(.38,.36,.156),color('80796a'))
 bamboo((x,y,.14),(x,y,5.45 if abs(y)<=2.13 else wallTop),R.uniform(.103,.121),taper=.83)
 for z in [deck0+.085,2.64,2.87,5.01]:wrap((x,y,z),.111,3+(z==2.64))
def joist(z,x0,x1,y0,y1):
 for y in [y0,(y0+y1)/2,y1]:
  bamboo((x0,y,z),(x1,y,z),.111,taper=.95)
 for x in [x0,x1]:bamboo((x,y0,z),(x,y1,z),.10)
 for x in [x0+.45+i*.52 for i in range(int((x1-x0-.6)/.52)+1)]:
  bamboo((x,y0,z+.035),(x,y1,z+.035),.049)
def boards(x0,x1,y0,y1,z):
 n=math.ceil((x1-x0)/.145)
 dx=(x1-x0)/n
 for j in range(n):
  x=x0+dx*(j+.5)
  box(F,(x,(y0+y1)/2,z-.034),(dx-R.uniform(.006,.010),y1-y0+R.uniform(-.030,.014),.068),R.choice(wood))
joist(.105,-2.74,2.75,-3.15,2.13);boards(-2.82,2.83,-3.24,2.22,deck0)
joist(2.603,-2.78,3.64,-3.19,2.14);boards(-2.86,3.69,-3.26,2.18,deck1)
boards(3.69,4.82,1.12,1.98,deck1)
# Posts continue the visible load path. The front ones carry the outer
# balcony beam and eave; landing posts carry two cross-headers on pads.
def pier(x,y,w=.31,h=.14):
 c=R.choice(pal('78766d','888379','817b6a','777466'))
 box(DETAIL,(x,y,h*.48),(w*R.uniform(.94,1.08),w*.94,h),c)
for x,y,top in [(-2.72,-3.12,4.78),(2.68,-3.12,4.78),(3.55,-3.08,2.69),(3.55,-.92,2.69),(3.55,1.90,2.69),(4.72,1.92,2.69),(4.72,1.18,2.66)]:
 pier(x,y,.32,.119)
 bamboo((x,y,.115),(x,y,top),.092)
 for z in [2.52,2.63]:wrap((x,y,z),.096,3)
 if top>4.0:wrap((x,y,4.69),.097,4)
bamboo((-2.91,-3.10,4.76),(2.92,-3.10,4.76),.080,F)
for y in [1.145,1.906]:
 bamboo((2.64,y,2.610),(4.86,y,2.610),.107,F)
 for x in [3.57,4.72]:wrap((x,y,2.60),.105,3)
for x in [3.63,4.73]:bamboo((x,1.08,2.637),(x,2.02,2.637),.071,F)
# Knee braces brace the beam/post junction instead of blocking the stair path.
for xx in [-2.72,2.68]:
  i=1 if xx<0 else -1
  bamboo((xx,-3.12,2.03),(xx+i*.58,-3.12,2.615),.048)
for y,d in [(-3.08,1),(-.92,-1),(1.90,-1)]:
 bamboo((3.55,y,1.83),(3.55,y+d*.61,2.625),.049)
for x in [3.55,4.72]:
 bamboo((x,1.90,1.82),(x,1.27,2.61),.049)
for y in [1.18,1.91]:
 bamboo((4.72,y,1.96),(4.11,y,2.61),.051)
# Threshold and two broad entry steps.
for i,(yy,z) in enumerate([(-3.55,.065),(-3.35,.151)]):
 box(F,(-.13,yy,z),(1.79,.47,.124),wood[1]);bamboo((-1.02,yy-.222,z+.055),(.76,yy-.222,z+.055),.036)
# Wall facets use actual alternating over/under bamboo strips with warm variation.
def pane(o,U,V,N,w,h,pattern=True):
 if min(w,h)<.007:return
 o,U,V,N=map(vec,(o,U,V,N))
 q=[W.vertex(o+U*x+V*z+N*-.013,color('8e733f')) for x,z in [(0,0),(w,0),(w,h),(0,h)]]
 W.face(*q)
 if not pattern:return
 dx=w/max(1,round(w/.094)); dz=h/max(1,round(h/.092))
 nx=max(1,round(w/dx));nz=max(1,round(h/dz))
 for direction in [0,1]:
  cnt=nx if direction==0 else nz;num=nz if direction==0 else nx
  minor=dx if direction==0 else dz;major=dz if direction==0 else dx
  for i in range(cnt):
   co=R.choice(woven)
   rows=[]
   u=(i+.5)*minor;hw=minor*.475
   for j in range(num+1):
    vv=j*major;wave=.009 if (j+i+direction)%2 else -.0045
    zz=.010+wave+(direction*.0005)
    p=[(u-hw,vv),(u+hw,vv)] if direction==0 else [(vv,u-hw),(vv,u+hw)]
    rows.append([W.vertex(o+U*a+V*b+N*zz,mult(co,.99+.045*sin(j*1.7+i)+(k-.5)*.06)) for k,(a,b) in enumerate(p)])
   for j in range(num):W.face(rows[j][0],rows[j+1][0],rows[j+1][1],rows[j][1])
def wall(origin,ux,normal,w,low,high,openings):
 o=vec(origin);u=vec(ux);normal=vec(normal)
 breaks=sorted({0,w,*[a for op in openings for a in (op[0],op[1])]})
 for j in range(len(breaks)-1):
  l,r=breaks[j:j+2];m=(l+r)*.5
  intervals=[(low,high)]
  for a,b,z0,z1 in openings:
   if a<m<b:intervals=[(low,z0),(z1,high)];break
  for z1,z2 in intervals:
   if z2-z1>.035:pane(o+u*l+Z*z1,u,Z,normal,r-l,z2-z1)
 for z in [low+.025,high-.022]:
  bamboo(o+Z*z,o+u*w+Z*z,.048,H)
 for a,b,z0,z1 in openings:
  for k in [a,b]:
   bamboo(o+u*k+Z*z0+normal*.018,o+u*k+Z*z1+normal*.018,.054,H)
  for z in [z0,z1]:bamboo(o+u*a+Z*z+normal*.010,o+u*b+Z*z+normal*.010,.046,H)
 for l in breaks[1:-1]:
  # Uprights outside window apertures continue the rhythm of the woven coaming.
  for a,b,z0,z1 in openings:
   if abs(l-a)<1e-5 or abs(l-b)<1e-5:
    for zz,yy in [(low,z0),(z1,high)]:
     if yy-zz>.05:bamboo(o+u*l+Z*zz,o+u*l+Z*yy,.035,H)
    break
def shutter(a,U,n,ww,hh,opening):
 a=vec(a);U=vec(U);n=vec(n)
 d=(U*cos(opening)+n*sin(opening)).normalized();s=d.cross(Z)
 p=a+d*ww
 for j in range(8):
  z=hh*(j+.5)/8
  plank(a+Z*z,p+Z*z,hh*.104,.043,R.choice(bam),H)
 for k in (a,p):bamboo(k,k+Z*hh,.032,H)
 for z in (.021,hh-.018):bamboo(a+Z*z,p+Z*z,.030,H)
# Front windows and open half-leaf doors.
def front(z0,z1,upper):
 y=-2.08
 door=(2.12,3.30,z0+.045,z0+1.93)
 winL=(.56,1.53,z0+.80,z0+1.73)
 winR=(3.83,4.84,z0+.81,z0+1.74)
 wall((-2.71,y,0),(1,0,0),(0,-1,0),5.42,z0,z1,[winL,door,winR])
 for a,b,lo,hi in [winL,winR]:
  pane(Vector((-2.71+a,y+.021,lo)),Vector((1,0,0)),Z,Vector((0,-1,0)),b-a,.196)
  shutter((-2.71+a,y-.041,lo+.21),(1,0,0),(0,-1,0),(b-a)*.44,hi-lo-.22,R.uniform(.56,.82))
  shutter((-2.71+b,y-.041,lo+.21),(-1,0,0),(0,-1,0),(b-a)*.44,hi-lo-.22,R.uniform(.56,1.05))
 a,b,lo,hi=door
 shutter((-2.71+a,y-.045,lo+.018),(1,0,0),(0,-1,0),.53,hi-lo-.052,1.21 if upper else 1.05)
 if not upper:shutter((-2.71+b,y-.041,lo+.018),(-1,0,0),(0,-1,0),.52,hi-lo-.048,1.20)
front(.281,2.64,False);front(2.80,5.07,True)
for z0,z1 in [(.281,2.64),(2.80,5.07)]:
 for side in [-1,1]:
  wall((side*2.67,-2.08,0),(0,1,0),(side,0,0),4.16,z0,z1,[(1.30,2.39,z0+.91,z0+1.82)])
  shutter((side*2.69,-.78,z0+.918),(0,1,0),(side,0,0),.47,.88,.8 if side<0 else .68)
  shutter((side*2.69,.31,z0+.918),(0,-1,0),(side,0,0),.49,.88,1.08)
 wall((-2.68,2.08,0),(1,0,0),(0,1,0),5.36,z0,z1,[(1.10,2.09,z0+.85,z0+1.76),(3.31,4.29,z0+.85,z0+1.76)])
 for x in [-1.58,.64]:
  shutter((x,2.1,z0+.86),(1,0,0),(0,1,0),.91,.87,.18)
# Front balcony railing, right gallery and the landing with an open stair mouth.
def rail(a,b,z,step=.25):
 a=vec((*a,z));b=vec((*b,z));l=(b-a).length
 for h,r in [(.900,.041),(.204,.034)]:bamboo(a+Z*h,b+Z*h,r,H)
 num=max(1,math.ceil(l/step))
 for i in range(num+1):
  t=i/num;p=a.lerp(b,t);r=.052 if i in (0,num) else .026
  bamboo(p,p+Z*(.935 if i in (0,num) else .914),r,H)
  if i in (0,num):wrap(p+Z*.886,r+.005,2)
rail((-2.81,-3.19),(3.64,-3.19),deck1,.275)
rail((-2.81,-3.19),(-2.81,-2.12),deck1)
rail((3.63,-3.19),(3.63,1.11),deck1,.26)
rail((3.64,2.11),(4.81,1.92),deck1)
rail((4.80,1.13),(4.80,1.92),deck1)
# Set the bottom of the stair on stone blocks, then carry both stringers
# onto the cross-header of the landing. The gallery opens into the landing.
box(DETAIL,(4.265,-2.91,.047),(1.32,.61,.094),color('827b6c'))
for x in [3.81,4.73]:pier(x,-2.71,.33,.165)
# Side staircase: continuous inclined stringers, separate treads, rails and posts.
stX=(3.78,4.76);sy=-2.81;ey=1.14;sz=.102;ez=deck1
for x in stX:
 bamboo((x,sy,sz),(x,ey,ez-.13),.105,F,taper=.98)
 bamboo((x,sy,sz+.88),(x,ey,ez+.843),.047,H)
 for i in [0,3,6,9,12,14]:
  t=i/14;y=sy+(ey-sy)*t;z=sz+(ez-sz)*t
  bamboo((x,y,z-.087),(x,y,z+.90),.054,H);wrap((x,y,z+.838),.059,3)
for i in range(14):
 t=(i+1)/14;y=sy+(ey-sy)*t;z=sz+(ez-sz)*t
 box(F,(4.27,y,z-.046),(1.12,.315,.092),R.choice(wood))
 bamboo((3.726,y-.148,z-.013),(4.814,y-.148,z-.013),.039,H)
 for xi in stX:
  if i%2==0:wrap((xi,y,z-.067),.100,2,False)
# Main gable. Upper gable ends remain woven, cross rails reinforce the roof line.
xend=3.22;yend=3.07
def roofz(y,x):
 s=abs(y)/yend
 return 6.87-.634*abs(y)-.10*s*s+.072*cos(x*.57)
for y in [-2.12,2.12]:bamboo((-2.78,y,5.124),(2.78,y,5.124),.116)
for x in [-2.73,-1.37,0,1.37,2.73]:
 for side in [-1,1]:
  bamboo((x,0,6.865+.072*cos(x*.57)),(x,side*3.02,roofz(side*3.02,x)-.10),.075,F)
  bamboo((x,0,5.13),(x,0,6.78),.056,F)
  bamboo((x,side*2.19,5.10),(x,side*.88,6.21),.055,F)
 bamboo((x,-2.12,5.12),(x,2.12,5.12),.077,F)
for y in [-2.89,-2.15,-1.46,-.77,0,.77,1.46,2.15,2.89]:
 z=roofz(y,0)-.107
 bamboo((-3.25,y,z),(3.25,y,z),.069,F)
# Vent ribbon and horizontal woven gable strips follow the triangular roof.
for x in [-2.67,2.67]:
 for j in range(15):
  la=-2.08+j*.277;ra=la+.277
  top=min(roofz(la,x),roofz(ra,x))-.174
  z0=5.055
  if top>z0:pane((x,la,z0),(0,1,0),(0,0,1),(-1 if x<0 else 1,0,0),ra-la,top-z0)
for side in [-1,1]:
 for i in range(28):
  xx=-2.65+i*.194
  bamboo((xx,side*2.102,5.09),(xx,side*2.102,roofz(side*2.102,xx)-.12),.025,H)
# Thatch is a continuous, thick rough mat; the exposed straw goes along the
# roof slope with a broken hem. Broad bright plank-like strips are avoided.
def topz(y,x):
 return roofz(y,x)+.028*sin(x*3.2+abs(y)*4.4)+.012*sin(x*11+abs(y)*5.3)+.008*cos(18*x-3*y)
def fringe(x,i):
 return yend+.096+.032*sin(x*9+i)+.043*sin(x*19+.68*i)+.020*cos(x*41)
for sg in (-1,1):
 layers=[]
 for j in range(22):
  s0=j/21;row=[]
  for k in range(36):
   x=-xend+2*xend*k/35
   y=s0*fringe(x,0 if sg==1 else 3)
   z=topz(y,x)-.037
   co=mix(color('786851'),color('9b896d'),.42+.17*sin(x*5+y*5)+.12*cos(x*11-y*4))
   row.append(ROOF.vertex((x,sg*y,z),co))
  layers.append(row)
 for j in range(len(layers)-1):
  for k in range(35):ROOF.face(layers[j][k],layers[j+1][k],layers[j+1][k+1],layers[j][k+1])
 for k in range(35):
  j0=layers[-1][k];j1=layers[-1][k+1];left,right=map(vec,(ROOF.v[j0],ROOF.v[j1]))
  a=ROOF.vertex(left-Z*.094,color('635441'));b=ROOF.vertex(right-Z*.094,color('665946'))
  ROOF.face(j0,j1,b,a)
 for j in range(21):
  for k in [0,35]:
   a,b=layers[j][k],layers[j+1][k]
   c=ROOF.vertex(vec(ROOF.v[b])-Z*.105,color('62523e'));d=ROOF.vertex(vec(ROOF.v[a])-Z*.105,color('62523e'))
   ROOF.face(a,b,c,d)
for sg in (-1,1):
 for row in range(7):
  start=.016+row*.433
  for i in range(139):
   x=-xend+(2*xend/138)*i+R.uniform(-.015,.015)
   y0=start+R.uniform(-.103,.078);y1=min(fringe(x,sg)+.18,y0+R.uniform(.562,.875))
   if row==6:y1=fringe(x,sg)+R.uniform(.008,.15)
   if y1<=y0+.04:continue
   sw=R.uniform(-.069,.057);width=R.uniform(.023,.078)
   co=R.choice(straw);co=mix(co,color('87735e'),.38*(1-abs(x)/3.7)+.10*sin(x*3+y0))
   Q=[]
   for t in [0,.17,.42,.68,.88,1]:
    yy=max(0,y0+(y1-y0)*t)
    xx=x+sw*t*t+.008*sin(t*7+i)*t
    rr=width*(.66+.37*sin(pi*t))*(1-.77*t**5)
    zz=topz(yy,xx)+.0035+.010*sin(pi*t)+.012*(1-t)
    if yy>yend-.075:zz-=max(0,yy-yend+.07)**1.56*.29
    shade=(.85+.09*t,1.04+.032*t,.92+.060*t)
    Q.append([FIB.vertex((xx+rr*k,sg*yy,zz+(.004 if k==0 else -.006)),mult(co,x)) for k,x in zip([-.5,0,.5],shade)])
   for j in range(len(Q)-1):
    for k in range(2):FIB.face(Q[j][k],Q[j+1][k],Q[j+1][k+1],Q[j][k+1])
# The ridge is packed and stitched, with more weathering than the eave.
for j in range(112):
 x=-3.30+j*.060
 rr=R.uniform(.077,.124);co=mix(R.choice(straw),color('78624d'),.53)
 Q=[]
 for k in range(8):
  a=-1.44+k*2.88/7
  yy=.275*sin(a)+.014*sin(5*x)
  zz=topz(0,x)+rr*cos(a)-.065*abs(sin(a))
  Q.append([ROOF.vertex((x+dx,yy,zz-R.uniform(0,.010)),mult(co,m)) for dx,m in [(-.032,.84),(0,1.01),(.043,.91)]])
 for k in range(7):
  for j0 in range(2):ROOF.face(Q[k][j0],Q[k+1][j0],Q[k+1][j0+1],Q[k][j0+1])
for x in [-2.72,-1.84,-.89,0,.91,1.85,2.74]:
 for sg in [-1,1]:
  bamboo((x,sg*.11,topz(.11,x)+.05),(x+.015,sg*.245,topz(.245,x)+.022),.015,TIE,False,tint=rope)
# Earthen jars under the porch add scale, tucked away from the walk.
def jar(x,y,L,r,col):
 profile=[(0,.57),(.07,.67),(.19,.83),(.34,.97),(.53,1),(.69,.94),(.82,.77),(.91,.51),(.96,.50),(1,.53)]
 rings=[]
 for tt,rr in profile:
  row=[]
  for j in range(19):
   a=A*j/19
   row.append(DETAIL.vertex((x+r*rr*cos(a),y+r*rr*sin(a),.259+L*tt),mult(col,.83+.24*cos(a-.4)+.06*tt)))
  rings.append(row)
 for i in range(len(rings)-1):
  for j in range(19):
   k=(j+1)%19;DETAIL.face(rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j])
 DETAIL.face(*rings[-1])
jar(-2.10,-2.62,.55,.273,color('755942'));jar(-1.70,-2.91,.28,.18,color('997051'))
groups=[(B,'01 • Cột và dầm tre','b29a68',.76),(F,'02 • Sàn, thang và xà mái','9c8158',.86),(W,'03 • Vách phên tre đan','b19a67',.92),(H,'04 • Cửa và lan can tre','b19868',.78),(ROOF,'05 • Lớp nền và đỉnh mái','a28c65',.89),(FIB,'06 • Bó tranh lợp gối lớp','aa9469',.94),(TIE,'07 • Dây buộc mây','775937',.86),(DETAIL,'08 • Chân cột và chum đất','968674',.88)]
objs=[q.build(name,mat(name,c,r)) for q,name,c,r in groups]
for o,(q,*_) in zip(objs,groups):
 o.select_set(True)
 for i in flatfaces.get(q,()):o.data.polygons[i].use_smooth=False
bpy.context.view_layer.objects.active=objs[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=14;r.view_location=(.6,0,3.42);r.view_rotation=Quaternion((.787,.51,.187,.295)).normalized();r.view_perspective='ORTHO'
# Packed, shadow-free material grain. The GLB multiplies the image map by
# the color per vertex, exactly as the Blender material does.
tex_bind=[]
def tile(name,seed,kind):
 n=384;rng=np.random.default_rng(seed)
 def noise(xs,ys):
  g=rng.random((ys,xs))
  x=np.arange(n)*xs/n;y=np.arange(n)*ys/n
  ix=x.astype(int);iy=y.astype(int);tx=x-ix;ty=y-iy
  tx=tx*tx*(3-2*tx);ty=ty*ty*(3-2*ty)
  ab=g[iy[:,None],ix[None,:]]*(1-tx)+g[iy[:,None],(ix+1)[None,:]%xs]*tx
  cd=g[(iy+1)[:,None]%ys,ix[None,:]]*(1-tx)+g[(iy+1)[:,None]%ys,(ix+1)[None,:]%xs]*tx
  return ab*(1-ty[:,None])+cd*ty[:,None]
 X,Y=np.meshgrid(np.arange(n)/n,np.arange(n)/n)
 grit=noise(170,140);dust=noise(10,9);streak=noise(81,7);thin=noise(170,19);fleck=noise(58,49)
 if kind=='roof':
  ph=X*126+.23*np.sin(2*np.pi*(Y*5+X*7))
  fiber=(.5+.5*np.cos(2*np.pi*ph))**7
  q=.77+.19*streak+.13*dust+.068*thin-.075*fiber*fleck+.058*(grit-.5)
 elif kind=='wood':
  grain=(.5+.5*np.sin(2*np.pi*(X*38+.31*np.sin(2*np.pi*(Y*2+X*6)))))**7
  q=.83+.16*streak+.094*dust-.086*grain*fleck+.072*(grit-.5)
 elif kind=='mat':
  q=.87+.105*streak+.10*dust+.074*(fleck-.5)-.045*(streak<.24)
 else:q=.82+.18*dust+.09*streak+.073*(grit-.5)
 q=np.clip(q,.60,1.12)
 img=bpy.data.images.new(name,width=n,height=n,alpha=False)
 rgba=np.ones((n,n,4),dtype=np.float32);rgba[:,:,:3]=q[:,:,None]
 img.pixels.foreach_set(rgba.ravel());img.update();img.pack()
 return img
maps={k:tile(n,seed,k) for k,n,seed in [('roof','Thớ rơm khô · không bóng',841),('wood','Thớ tre và gỗ',844),('mat','Vệt xơ trên phên',847),('clay','Lấm bụi chân cột',850)]}
def applygrain(o,kind):
 data=o.data;uv=data.uv_layers.new(name='Grain')
 ps=[v.co for v in data.vertices]
 for f in data.polygons:
  n=f.normal
  for l in f.loop_indices:
   x,y,z=ps[data.loops[l].vertex_index]
   if kind=='roof':a,b=x*.90-y*.032,y*.35
   elif abs(n.z)>.68:a,b=x*.95,y*.37
   elif abs(n.x)>abs(n.y):a,b=y*.99,z*.42
   else:a,b=x*.99,z*.42
   uv.data[l].uv=(a,b)
 data.color_attributes.active_color=data.color_attributes['TreColor']
 m=data.materials[0];ns=m.node_tree.nodes;ls=m.node_tree.links
 image=ns.new('ShaderNodeTexImage');image.image=maps[kind];image.extension='REPEAT'
 uvmap=ns.new('ShaderNodeUVMap');uvmap.uv_map='Grain'
 ls.new(uvmap.outputs[0],image.inputs['Vector'])
 c=next(x for x in ns if x.type=='VERTEX_COLOR')
 mult0=ns.new('ShaderNodeMixRGB');mult0.blend_type='MULTIPLY';mult0.inputs[0].default_value=1
 ls.new(c.outputs['Color'],mult0.inputs[1]);ls.new(image.outputs['Color'],mult0.inputs[2])
 bsdf=ns.get('Principled BSDF')
 bsdf.inputs['Roughness'].default_value=.96 if kind!='wood' else .91
 bsdf.inputs['Specular IOR Level'].default_value=.11
 ls.new(mult0.outputs[0],bsdf.inputs['Base Color'])
 tex_bind.append((ls,bsdf,image,mult0))
for ob,kind in zip(objs,['wood','wood','mat','wood','roof','roof','wood','clay']):applygrain(ob,kind)
bpy.ops.wm.save_as_mainfile(filepath=str(D/'nha-tre-hai-tang-v2.blend'),compress=True)
for ll,bs,im,mul in tex_bind:ll.new(im.outputs['Color'],bs.inputs['Base Color'])
bpy.ops.export_scene.gltf(filepath=str(D/'nha-tre-hai-tang-v2-full.glb'),export_format='GLB',use_selection=True,export_apply=True,export_vertex_color='ACTIVE')
for ll,bs,im,mul in tex_bind:ll.new(mul.outputs[0],bs.inputs['Base Color'])
pts=[v.co for o in objs for v in o.data.vertices]
meta={'floors':2,'steps':14,'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in objs for f in o.data.polygons)}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False));print('NHA',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1350;s.render.resolution_y=1160;s.render.resolution_percentage=100;s.view_settings.exposure=-.22
 s.world=bpy.data.worlds.new('Ánh sáng ban ngày dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.60
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-6,-8,12),1700,8,(1,.94,.80)),((8,-5,7),950,7,(.85,.91,1)),((2,7,10),1080,6,(1,.95,.83))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,3.25))
 for tag,loc,tar,scale in [('chinh',(10,-15,9.7),(.55,-.05,3.28),12.65),('sau',(-10,13,8.5),(.53,0,3.30),12.15),('can',(9,-13,5.65),(.7,-2.2,2.29),8.60)]:
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c
  s.render.filepath=str(D/f'nha-{tag}.png');bpy.ops.render.render(write_still=True)
