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
 bamboo((x,y,.14),(x,y,2.725),R.uniform(.103,.121),taper=.83)
 for z in [deck0+.085,2.64]:wrap((x,y,z),.111,3+(z==2.64))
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
joist(.105,-2.74,2.75,-3.15,2.13)
boards(-2.82,2.83,-3.24,2.22,deck0)
# The upper room is narrower and sits behind the open front balcony.
# Its posts bear on transfer beams running to the lower main frame.
joist(2.597,-2.76,2.91,-2.27,2.14)
boards(-2.790,2.95,-2.34,2.18,deck1)
# The left wall at x=-2.67 must terminate under the floor, not outside it.
# A continuous subfloor covers the gaps between individual plank meshes.
box(F,(.08,-.080,2.704),(5.746,4.520,.027),color('827158'))
# Close the floor band between lower wall head and upper deck. The exposed
# left edge now has a rim joist below it and a continuous fascia in front.
box(F,(-2.700,-.021,2.697),(.150,4.207,.113),color('8f7c5e'))
box(F,(.090,2.075,2.697),(5.415,.079,.113),color('8c795a'))
bamboo((-2.75,-2.271,2.577),(-2.75,2.136,2.577),.086,F)
for y in [-2.10,-.05,2.07]:
 bamboo((-2.72,y,2.470),(-2.72,y,2.635),.093)
 wrap((-2.72,y,2.596),.097,3)
boards(2.96,4.09,1.10,1.84,deck1)
for y in [-1.20,2.06]:
 bamboo((-2.76,y,2.62),(2.94,y,2.62),.116,F)
for x,y in [(-2.25,-1.19),(2.25,-1.19),(-2.25,2.05),(2.25,2.05),(-2.25,.48),(2.25,.48),(0,2.05)]:
 bamboo((x,y,deck1-.085),(x,y,5.15),.088,taper=.89)
 for z in [2.85,4.99]:wrap((x,y,z),.088,3)
# Porches are separate: a low front awning rests on short posts; the
# upper gallery is carried above the lower side wall, not the stairs.
def pier(x,y,w=.30,h=.12):
 col=R.choice(pal('797469','81786a','878075','797467'))
 box(DETAIL,(x,y,h*.5),(w,w*.93,h),col)
for x,y,top in [(-2.70,-3.10,2.304),(2.72,-3.10,2.304),(2.84,-2.19,2.65),(2.84,.10,2.65),(2.84,1.79,2.65),(3.99,1.77,2.66),(3.99,1.15,2.63)]:
 pier(x,y,.291,.124);bamboo((x,y,.12),(x,y,top),.084)
 wrap((x,y,top-.10),.088,3)
for y in [1.125,1.789]:
 bamboo((2.58,y,2.599),(4.09,y,2.599),.088,F)
 for x in [2.84,3.99]:wrap((x,y,2.597),.09,3)
for x in [2.91,3.96]:
 bamboo((x,1.07,2.627),(x,1.91,2.627),.062,F)
for x in [-2.70,2.72]:
 side=1 if x<0 else -1
 bamboo((x,-3.10,1.84),(x+side*.43,-3.10,2.248),.045)
for y,b in [(-2.19,.52),(.10,-.54),(1.79,-.51)]:
 bamboo((2.84,y,1.99),(2.84,y+b,2.606),.045)
bamboo((3.99,1.79,2.10),(3.99,1.18,2.61),.045)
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
# Door and window leaves are cut from the actual clear frame dimensions
# rather than using independent guessed dimensions for the openings.
door_checks=[];win_checks=[]
def obox(batch,c,axes,size,co):
 X,Y,U=map(vec,axes);p=vec(c);x,y,z=[t*.5 for t in size]
 corners=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 ids=[batch.vertex(p+X*a+Y*b+U*d,mult(co,1.04 if d>0 else .93)) for a,b,d in corners]
 flatfaces.setdefault(batch,set()).update(range(len(batch.f),len(batch.f)+6))
 for inds in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:
  batch.face(*(ids[i] for i in inds))
jambColor=color('816f54');hingeColor=color('534e44');peg=color('685a48')
warmBoards=pal('9d896a','a39272','8a785d','a18d72','978063','a38f72')
def fitted_opening(o,U,N,r,kind,left_deg,right_deg,story):
 o,U,N=map(vec,(o,U,N))
 a,b,z0,z1=r;w=b-a;hh=z1-z0;mid=(a+b)*.5
 J=.068 if kind=='door' else .057
 inset=.069 if kind=='door' else .059
 base=.037 if kind=='door' else .048
 clear_bottom=z0+base;clear_top=z1-.053
 leafh=clear_top-clear_bottom-.018
 leafw=(w-2*inset-.016)*.5
 assert leafw>0 and leafh>.45
 trim= color('66513c') if kind=='door' else jambColor
 if kind=='door':
  # An outer casing sits ON the woven wall, so making it visibly heavier
  # takes nothing away from the clear opening or the inward hinge swing.
  for l in [a-.038,b+.038]:
   obox(H,o+U*l+N*.031+Z*(z0+hh*.50),(U,N,Z),(.077,.082,hh+.033),trim)
  obox(H,o+U*mid+N*.037+Z*(z1+.035),(U,N,Z),(w+.161,.091,.085),trim)
  obox(H,o+U*mid+N*.094+Z*(z0+.014),(U,N,Z),(w+.118,.209,.028),color('ab9472'))

 assert 0<w-2*inset-2*leafw<.02
 assert 0<clear_top-(clear_bottom+leafh)<.025
 for x in [a+J*.49,b-J*.49]:
  obox(H,o+U*x+Z*(z0+hh*.50)+N*.009,(U,N,Z),(J,.104,hh),trim)
 obox(H,o+U*mid+Z*(z1-.031)+N*.008,(U,N,Z),(w,.108,.062),trim)
 if kind=='door':
  obox(H,o+U*mid+Z*(z0+.015)+N*.008,(U,N,Z),(w,.146,.030),jambColor)
 else:
  obox(H,o+U*mid+Z*(z0+.025)+N*.019,(U,N,Z),(w+.046,.156,.051),jambColor)
 for k,(sg,x,degs) in enumerate(((1,a+inset,left_deg),(-1,b-inset,right_deg))):
  A=math.radians(degs)
  # Positive angles open out in window frames; doors open in so they
  # don't obstruct the front landing. Both leaf ends start at their hinges.
  d=U*(sg*cos(A))+N*sin(A)*(1 if kind=='window' else -1)
  n=-U*(sg*sin(A))*(1 if kind=='window' else -1)+N*cos(A)
  P=o+U*x+Z*(clear_bottom+.008)+N*(.019 if kind=='window' else -.025)
  def part(l,v,z,w,h,thick,co):
   obox(H,P+d*l+n*v+Z*z,(d,n,Z),(w,thick,h),co)
  w0=.041 if kind=='door' else .031
  for lx in [w0*.5,leafw-w0*.5]:part(lx,0,leafh*.5,w0,leafh,.045,jambColor)
  for z in [w0*.5,leafh-w0*.5]:part(leafw*.5,0,z,leafw,w0,.044,jambColor)
  for q in [.20,.79]:
   pos=P+Z*(leafh*q)+n*.026
   tube(TIE,[pos-Z*.038,pos+Z*.038],[.012,.012],hingeColor,peg,8)
   obox(TIE,pos+n*.004+d*.033,(d,n,Z),(.058,.015,.043),hingeColor)
  if kind=='door':
   span=leafw-2*w0;ncol=8
   for j in range(ncol):
    l=w0+span*(j+.5)/ncol
    part(l,.001,leafh*.5,span/ncol-.0028,leafh-2*w0,.025,warmBoards[(j+k+story)%len(warmBoards)])
   # Horizontal ledges on panel backs and a small wooden handle at the edge.
   for zz in [leafh*.25,leafh*.70]:
    part(leafw*.5,-.026,zz,leafw-.03,.052,.030,jambColor)
   part(leafw-.074,.031,leafh*.51,.028,.087,.028,peg)
   base=P+d*(leafw-.074)+Z*(leafh*.51)+n*.052
   tube(TIE,[base-Z*.043,base,base+Z*.043],[.010,.013,.010],hingeColor,peg,7)
   expected=n.dot(N);assert expected>0
   assert (d.dot(N)<-.23)
   door_checks.append((story,round(leafw,3),round(leafh,3),degs))
  else:
   clear=leafh-2*w0;count=max(5,int(round(clear/.071)))
   step=clear/count
   # Overlapping pitched slats, fitted within the four frame rails.
   ang=.379;vis=n*cos(ang)+Z*sin(ang);vert=Z*cos(ang)-n*sin(ang)
   for j in range(count):
    pos=P+d*(leafw*.50)+Z*(w0+step*(j+.5))
    obox(H,pos,(d,vis,vert),(leafw-2*w0+.009,.048,step*.98),warmBoards[(j//3+k)%len(warmBoards)])
   win_checks.append((story,round(leafw,3),count,degs))
def fitted_wall(origin,U,N,w,low,high,ops,story):
 wall(origin,U,N,w,low,high,[x[1] for x in ops])
 for kind,r,angleL,angleR in ops:fitted_opening(origin,U,N,r,kind,angleL,angleR,story)
# A solid split entrance door is not made from the same louvers as a window.
fitted_wall((-2.71,-2.082,0),(1,0,0),(0,-1,0),5.42,.281,2.64,[
 ('door',(2.12,3.40,.325,2.261),58,74),
 ('window',(.51,1.50,1.091,2.011),49,34),
 ('window',(4.10,4.88,1.231,1.931),25,49)],1)
fitted_wall((-2.25,-1.188,0),(1,0,0),(0,-1,0),4.50,2.8,5.07,[
 ('door',(.98,2.10,2.838,4.70),57,72),
 ('window',(2.91,3.90,3.77,4.47),35,48)],2)
for s in [-1,1]:
 fitted_wall((s*2.67,-2.08,0),(0,1,0),(s,0,0),4.16,.281,2.64,[
  ('window',(1.42,2.43,1.18,2.10),36,52 if s<0 else 30)],1)
 fitted_wall((s*2.225,-1.187,0),(0,1,0),(s,0,0),3.241,2.80,5.07,[
  ('window',(1.20,2.20,3.67,4.61) if s<0 else (1.66,2.53,3.68,4.55),52 if s<0 else 27,37)],2)
fitted_wall((-2.68,2.08,0),(1,0,0),(0,1,0),5.36,.281,2.64,[
 ('window',(1.13,2.13,1.11,2.10),32,41),
 ('window',(3.36,4.31,1.16,2.11),24,36)],1)
fitted_wall((-2.22,2.051,0),(1,0,0),(0,1,0),4.44,2.80,5.07,[
 ('window',(1.56,2.71,3.83,4.66),41,30)],2)
assert len(door_checks)==4 and len(win_checks)==20
print('DOOR FIT',door_checks,'WINDOW LEAVES',len(win_checks))
# Front balcony railing, right gallery and the landing with an open stair mouth.
def rail(a,b,z,step=.25):
 a=vec((*a,z));b=vec((*b,z));l=(b-a).length
 for h,r in [(.900,.041),(.204,.034)]:bamboo(a+Z*h,b+Z*h,r,H)
 num=max(1,math.ceil(l/step))
 for i in range(num+1):
  t=i/num;p=a.lerp(b,t);r=.052 if i in (0,num) else .026
  bamboo(p,p+Z*(.935 if i in (0,num) else .914),r,H)
  if i in (0,num):wrap(p+Z*.886,r+.005,2)
rail((-2.72,-2.27),(2.89,-2.27),deck1,.288)
rail((-2.72,-2.27),(-2.72,-1.175),deck1,.245)
rail((-2.72,-1.175),(-2.244,-1.175),deck1,.23)
rail((2.90,-2.27),(2.90,1.075),deck1,.266)
rail((2.91,1.835),(4.04,1.835),deck1,.25)
rail((4.03,1.105),(4.03,1.835),deck1,.25)
rail((2.91,1.837),(2.91,2.13),deck1,.25)
rail((2.25,2.13),(2.91,2.13),deck1,.24)
# The stair and its landing have the same width; the landing turns into
# the gallery rather than projecting as a separate platform.
box(DETAIL,(3.58,-2.92,.047),(1.24,.60,.094),color('827b6c'))
for x in [3.09,4.04]:pier(x,-2.72,.28,.15)
stX=(3.075,4.015);sy=-2.84;ey=1.12;sz=.111;ez=deck1
for x in stX:
 bamboo((x,sy,sz),(x,ey,ez-.13),.103,F,taper=.98)
 bamboo((x,sy,sz+.87),(x,ey,ez+.84),.039,H)
 for i in [0,4,8,11,14]:
  t=i/14;y=sy+(ey-sy)*t;z=sz+(ez-sz)*t
  bamboo((x,y,z-.069),(x,y,z+.888),.041,H);wrap((x,y,z+.827),.047,2)
for i in range(14):
 t=(i+1)/14;y=sy+(ey-sy)*t;z=sz+(ez-sz)*t
 box(F,(3.548,y,z-.045),(1.079,.310,.09),R.choice(wood))
 bamboo((3.010,y-.145,z-.015),(4.085,y-.145,z-.015),.032,H)
 for x in stX:
  if i%2==0:wrap((x,y,z-.063),.099,2,False)
# Main roof is centred over the recessed room; upper front wall is left
# visible below its eave. Roof mesh coordinates use a local fore/aft axis.
xend=2.735;yend=2.49;ridgeY=.43
def roofz(y,x):
 s=abs(y)/yend
 return 6.535-.575*abs(y)-.092*s*s+.046*cos(x*.61)
for y in [-1.19,2.05]:bamboo((-2.29,y,5.13),(2.29,y,5.13),.096)
roof_frame_begin=len(F.v)
for x in [-2.25,-1.10,0,1.10,2.25]:
 for side in [-1,1]:
  q=side*2.45
  bamboo((x,ridgeY,roofz(0,x)-.087),(x,ridgeY+q,roofz(q,x)-.112),.064,F)
  bamboo((x,ridgeY,5.135),(x,ridgeY,roofz(0,x)-.11),.050,F)
  bamboo((x,ridgeY+side*1.70,5.08),(x,ridgeY+side*.72,roofz(side*.72,x)-.14),.050,F)
 bamboo((x,-1.20,5.12),(x,2.06,5.12),.063,F)
for y in [-2.34,-1.66,-1.16,-.55,0,.55,1.16,1.66,2.34]:
 z=roofz(y,0)-.108
 bamboo((-2.80,ridgeY+y,z),(2.80,ridgeY+y,z),.055,F)
for x in [-2.226,2.226]:
 for j in range(13):
  la=-1.19+j*(3.24/13);ra=la+3.24/13;top=min(roofz(la-ridgeY,x),roofz(ra-ridgeY,x))-.153
  if top>5.055:pane((x,la,5.055),(0,1,0),(0,0,1),(-1 if x<0 else 1,0,0),ra-la,top-5.055)
for y in [-1.197,2.056]:
 for i in range(23):
  x=-2.19+i*.193
  bamboo((x,y,5.09),(x,y,roofz(y-ridgeY,x)-.12),.020,H)
# Thatch is a continuous, thick rough mat; the exposed straw goes along the
# roof slope with a broken hem. Broad bright plank-like strips are avoided.
def topz(y,x):
 band=(abs(y)+.027*sin(2.8*x)+.011*sin(14*x))/ .390
 step=(band-int(band))
 layer=.054*(1-step)**3 + .023*sin((2.7*x+abs(y)*1.4))*(.44+.56*(1-step))
 return roofz(y,x)+layer+.025*sin(x*3.2+abs(y)*4.4)+.012*sin(x*11+abs(y)*5.3)+.008*cos(18*x-3*y)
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
  layer_start=[.030,.337,.714,1.102,1.467,1.867,2.193];start=layer_start[row]
  for i in range(139):
   x=-xend+(2*xend/138)*i+R.uniform(-.015,.015)
   y0=start+R.uniform(-.034,.044)+.044*sin(x*4+row)+.019*sin(x*11+row*5);y1=min(fringe(x,sg)+.18,y0+R.uniform(.392,.678))
   if row==6:y1=fringe(x,sg)+R.uniform(.008,.15)
   if y1<=y0+.04:continue
   sw=R.uniform(-.069,.057);width=R.uniform(.023,.078)
   co=R.choice(straw);co=mix(co,color('87735e'),.36*(1-abs(x)/3.3)+.10*sin(x*3+y0));co=mult(co,[.87,1.02,.92,1.08,.94,1.04,.98][row])
   Q=[]
   for t in [0,.17,.42,.68,.88,1]:
    yy=max(0,y0+(y1-y0)*t)
    xx=x+sw*t*t+.008*sin(t*7+i)*t
    rr=width*(.66+.37*sin(pi*t))*(1-.77*t**5)
    zz=topz(yy,xx)+.005+.010*sin(pi*t)+(.031+.013*sin(x*2+row))*(1-t)**2
    if yy>yend-.075:zz-=max(0,yy-yend+.07)**1.56*.29
    shade=(.85+.09*t,1.04+.032*t,.92+.060*t)
    Q.append([FIB.vertex((xx+rr*k,sg*yy,zz+(.004 if k==0 else -.006)),mult(co,x)) for k,x in zip([-.5,0,.5],shade)])
   for j in range(len(Q)-1):
    for k in range(2):FIB.face(Q[j][k],Q[j+1][k],Q[j+1][k+1],Q[j][k+1])
# The ridge is packed and stitched, with more weathering than the eave.
for j in range(112):
 x=-xend-.055+j*(2*xend+.110)/111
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
  bamboo((x,ridgeY+sg*.11,topz(.11,x)+.05),(x+.015,ridgeY+sg*.245,topz(.245,x)+.022),.015,TIE,False,tint=rope)
# Shorten only the top front eave by 31 cm at the drip edge. The rear
# and wall crown are untouched. Move the front rafters and purlins with it.
def trim_front(y):
 if y>=-1.60:return y
 t=min(1.,max(0.,(-y-1.60)/.95))
 return y+.31*t*t*(3-2*t)
def trimmed(x,y,z):
 yy=trim_front(y)
 return x,yy,z+roofz(yy,x)-roofz(y,x)
for q in (ROOF,FIB):
 q.v=[(x,y+ridgeY,z) for x,y,z in (trimmed(*v0) for v0 in q.v)]
for k in range(roof_frame_begin,len(F.v)):
 x,y,z=F.v[k]
 if z>4.82 and y-ridgeY<-1.60:
  xx,yy,zz=trimmed(x,y-ridgeY,z);F.v[k]=(xx,yy+ridgeY,zz)
# Finish the narrow strip outside the left upper wall as a sloping drip
# ledge. The sealed floor remains below it, but it is no longer a walkway.
def sx(t):return -2.220-.642*t
def sz(t,y):return 3.060-.309*t+.011*sin(y*8.1)*t
S=[]
for j in range(11):
 t=j/10;row=[]
 for i in range(42):
  y=-1.15+3.31*i/41
  row.append(ROOF.vertex((sx(t),y,sz(t,y)-.023),mult(color('8b7c63'),.85+.14*sin(y*4+t*3))))
 S.append(row)
for j in range(10):
 for i in range(41):ROOF.face(S[j][i],S[j][i+1],S[j+1][i+1],S[j+1][i])
for k in range(69):
 y=-1.15+3.31*k/68+R.uniform(-.018,.018)
 a0=R.uniform(-.035,.052);a1=R.uniform(.944,1.074);w=R.uniform(.033,.064)
 co=mix(R.choice(straw),color('8d7e65'),.49)
 Q=[]
 for q in [0,.22,.48,.73,1]:
  t=max(0,a0+(a1-a0)*q); yy=y+.021*sin(3*q+.91*k)*q
  Q.append([FIB.vertex((sx(t),yy+w*b*(1-.48*q**3),sz(t,yy)+.014*sin(pi*q)+.007*(1-abs(b))),mult(co,m)) for b,m in [(-.5,.90),(0,1.04),(.5,.95)]])
 for j in range(4):
  for i in range(2):FIB.face(Q[j][i],Q[j][i+1],Q[j+1][i+1],Q[j+1][i])
for y in [-.97,-.18,.70,1.65]:
 bamboo((-2.23,y,3.022),(-2.81,y,2.774),.026,F)
# Lower porch gets its own lower, lean-to roof between the door and the
# post beam. The wide awning does not consume the upper balcony floor.
def awnz(t,x):return 2.689-.475*t+.018*sin(x*4.3)+.014*cos(x*9+2*t)
def awny(t,x):return -2.088-1.295*t-.036*sin(x*8)*t*t
for x in [-2.70,-1.57,-.42,.66,1.71,2.72]:
 bamboo((x,-2.10,2.622),(x,-3.17,2.245),.050,F)
bamboo((-2.89,-3.105,2.270),(2.91,-3.105,2.270),.061,F)
bamboo((-2.85,-2.102,2.638),(2.87,-2.102,2.638),.052,F)
Q=[]
for j in range(13):
 t=j/12;q=[]
 for k in range(46):
  x=-2.99+6.02*k/45
  q.append(ROOF.vertex((x,awny(t,x),awnz(t,x)-.044),mult(color('8c7b61'),.82+.16*sin(4*x+3*t))))
 Q.append(q)
for j in range(12):
 for k in range(45):ROOF.face(Q[j][k],Q[j+1][k],Q[j+1][k+1],Q[j][k+1])
for j in range(4):
 for i in range(113):
  x=-2.99+6.02*i/112+R.uniform(-.014,.014)
  a0=j*.249+.034*sin(6*x+j)+R.uniform(-.035,.032)
  b0=min(1.09,a0+R.uniform(.316,.47)) if j<3 else R.uniform(1.015,1.105)
  co=mult(R.choice(straw),[.91,1.02,.94,.99][j]);width=R.uniform(.028,.076)
  q=[]
  for tt in [0,.21,.47,.72,1]:
   t=max(0,a0+(b0-a0)*tt);xx=x+.014*sin(i*.34+tt*3)*tt
   y=awny(t,xx);z=awnz(t,xx)+.030*(1-tt)**2+.009*sin(pi*tt)
   q.append([FIB.vertex((xx+width*k*(1-.64*tt**4),y,z+.003*(1-abs(k))),mult(co,c)) for k,c in [(-.5,.91),(0,1.04),(.5,.94)]])
  for k in range(4):
   for l in range(2):FIB.face(q[k][l],q[k+1][l],q[k+1][l+1],q[k][l+1])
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
bpy.ops.wm.save_as_mainfile(filepath=str(D/'nha-tre-hai-tang-v5.blend'),compress=True)
for ll,bs,im,mul in tex_bind:ll.new(im.outputs['Color'],bs.inputs['Base Color'])
bpy.ops.export_scene.gltf(filepath=str(D/'nha-tre-hai-tang-v5-full.glb'),export_format='GLB',use_selection=True,export_apply=True,export_vertex_color='ACTIVE')
for ll,bs,im,mul in tex_bind:ll.new(mul.outputs[0],bs.inputs['Base Color'])
pts=[v.co for o in objs for v in o.data.vertices]
meta={'floors':2,'steps':14,'doors':len(door_checks)//2,'windows':len(win_checks)//2,'left_deck_sealed':True,'front_eave_trimed_m':.31,'left_gallery':'front return only','height':round(max(p.z for p in pts),3),'upper_setback_m':.894,'upper_width_m':4.50,'lower_width_m':5.42,'landing_width_m':1.13,'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in objs for f in o.data.polygons)}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False));print('NHA',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1350;s.render.resolution_y=1160;s.render.resolution_percentage=100;s.view_settings.exposure=-.22
 s.world=bpy.data.worlds.new('Ánh sáng ban ngày dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.79,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.60
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-6,-8,12),1700,8,(1,.94,.80)),((8,-5,7),950,7,(.85,.91,1)),((2,7,10),1080,6,(1,.95,.83))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,3.25))
 for tag,loc,tar,scale in [('chinh',(-8.4,-14,7.72),(.45,-.12,3.15),11.15),('sau',(-11.5,9.4,7.2),(.23,.11,3.11),10.9),('can',(-1.53,-12,5.61),(-.28,-1.19,3.20),6.55)]:
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c
  s.render.filepath=str(D/f'nha-{tag}.png');bpy.ops.render.render(write_still=True)
