import bpy,math,random,sys,json
from math import sin,cos,pi,atan2,sqrt
from mathutils import Vector, Quaternion
from pathlib import Path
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
 d.inputs['Specular IOR Level'].default_value=.24 if leaf else .30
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
bam=pal('aa8954','c3a36a','a58752','bc9f66','cfb686','ad9461','958349')
wood=pal('826842','9d7a4b','a38354','a98b5f','785d3c','b18a59')
woven=pal('ba995d','c3a570','bd9e64','aa8c55','c8ad78','a38553','bf9e69')
straw=pal('947758','b29a6b','ac8d57','bda578','9e825b','a1855a','c2ae7f','aa945f','9a7951')
tanNode=color('887044');rope=color('674e30');ropeLite=color('92744b')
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
  pos=a+t*p+u*sin(p/L*pi)*r*.20;rr=r*amp*(1-(1-taper)*p/L)
  row=[]
  for j in range(n):
   k=A*j/n
   color0=mult(mix(tint,tanNode,c),.89+.12*cos(k-.8)+.028*sin(k*4+.34))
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
  box(F,(x,(y0+y1)/2,z-.034),(dx-.006,y1-y0,.068),R.choice(wood))
joist(.105,-2.74,2.75,-3.15,2.13);boards(-2.82,2.83,-3.24,2.22,deck0)
joist(2.603,-2.78,3.64,-3.19,2.14);boards(-2.86,3.69,-3.26,2.18,deck1)
boards(3.69,4.82,1.12,1.98,deck1)
# Lower porch columns; the balcony above doubles as the porch roof.
for x,y in [(-2.72,-3.12),(2.68,-3.12),(3.58,-3.10),(3.58,-.84),(3.58,1.92),(4.73,1.86)]:
 bamboo((x,y,.06),(x,y,2.70),.087)
 for z in [2.53,2.64]:wrap((x,y,z),.09,3)
for xx in [-2.72,2.68]:
 for off in [-.53,.53]:
  if abs(xx+off)<2.9:bamboo((xx,-3.12,2.06),(xx+off,-3.12,2.61),.046)
for y in [-2.54,-.36,1.33]:
 a=(3.57,y-.38,.47);b=(3.57,y+.38,2.58)
 bamboo(a,b,.048);bamboo((3.57,y+.38,.47),(3.57,y-.38,2.58),.048)
# Threshold and two broad entry steps.
for i,(yy,z) in enumerate([(-3.52,.068),(-3.33,.155)]):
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
 for xi in stX:wrap((xi,y,z-.058),.105,2,False)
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
# Dark backing under the thatch is exposed only under the overhang.
for sg in (-1,1):
 a=ROOF.vertex((-xend,0,roofz(0,-xend)-.082),straw[0]);b=ROOF.vertex((xend,0,roofz(0,xend)-.082),straw[0])
 c=ROOF.vertex((xend,sg*yend,roofz(yend,xend)-.090),color('665035'));d=ROOF.vertex((-xend,sg*yend,roofz(yend,-xend)-.090),color('665035'));ROOF.face(a,b,c,d)
# Overlapping bundles of dry leaf blade, interrupted highlights and a ragged fringe.
for sg in (-1,1):
 for row in range(10):
  start=.035+row*.303
  for i in range(91):
   x=-xend+(2*xend/90)*i+R.uniform(-.029,.023)
   y0=start+R.uniform(-.05,.051);y1=min(yend+.21,y0+R.uniform(.381,.633))
   if row==9:y1=yend+R.uniform(.027,.22)
   width=R.uniform(.063,.117);sw=R.uniform(-.054,.054);co=R.choice(straw)
   rows=[]
   for t in [0,.16,.37,.64,.86,1]:
    y=y0+(y1-y0)*t;xm=x+sw*t*t
    wid=width*(.76+.27*sin(pi*t))*(1-.53*t**3)
    z=roofz(y,xm)+.018+.021*max(0,1-t)+.013*sin(pi*t*1.27+row*.17)
    if y>yend-.16:z-=max(0,y-yend+.15)**1.62*.27
    cols=[mult(co,q) for q in (.82+.14*t,1.11-.14*t,.96-.08*t)]
    rows.append([FIB.vertex((xm+wid*k,sg*y,z+(.006 if k==0 else -.003)),cc) for k,cc in zip([-.5,0,.5],cols)])
   for j in range(len(rows)-1):
    for k in range(2):FIB.face(rows[j][k],rows[j+1][k],rows[j+1][k+1],rows[j][k+1])
# Rounded cap on the ridge, wrapped bundles and fine roof edge bindings.
for j in range(78):
 x=-3.29+j*.085
 rr=R.uniform(.096,.151);co=R.choice(straw)
 rows=[]
 for k in range(7):
  a=-1.45+k*2.9/6
  y=.31*sin(a);z=roofz(0,x)+rr*cos(a)-.07*abs(sin(a))
  rows.append([ROOF.vertex((x+dx,y,z-R.uniform(0,.007)),mult(co,m)) for dx,m in [(-.055,.82),(0,1.1),(.066,.89)]])
 for k in range(6):
  for j0 in range(2):ROOF.face(rows[k][j0],rows[k+1][j0],rows[k+1][j0+1],rows[k][j0+1])
for y in [-2.965,2.965]:
 bamboo((-3.23,y,roofz(y,-3.23)-.065),(3.23,y,roofz(y,3.23)-.065),.025,F)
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
bpy.ops.wm.save_as_mainfile(filepath=str(D/'nha-tre-hai-tang.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'nha-tre-hai-tang.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in objs for v in o.data.vertices]
meta={'floors':2,'steps':14,'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in objs for f in o.data.polygons)}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False));print('NHA',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=26;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1350;s.render.resolution_y=1160;s.render.resolution_percentage=100;s.view_settings.exposure=-.13
 s.world=bpy.data.worlds.new('Ánh sáng ban ngày dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.60
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-6,-8,12),1700,8,(1,.94,.80)),((8,-5,7),950,7,(.85,.91,1)),((2,7,10),1080,6,(1,.95,.83))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,3.25))
 for tag,loc,tar,scale in [('chinh',(10,-15,9.7),(.55,-.05,3.28),12.65),('sau',(-10,13,8.5),(.53,0,3.30),12.15),('can',(9,-13,5.65),(.7,-2.2,2.29),8.60)]:
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c
  s.render.filepath=str(D/f'nha-{tag}.png');bpy.ops.render.render(write_still=True)
