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
R=random.Random(82574)
bark=Batch();twig=Batch();blade=Batch();vine=Batch();fruits=Batch();moss=Batch()
Z=Vector((0,0,1))
def xy(a):return Vector((cos(a),sin(a),0))
def clamp(x):return max(0,min(1,x))
def sm(a,b,t):
 u=clamp((t-a)/(b-a));return u*u*(3-2*u)
def bz(a,b,c,d,t):
 return a*((1-t)**3)+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3
def center(z):
 return Vector((.11*sin(z*1.50)-.045*z,-.07*sin(z*1.10)+.074*(z/3.76)**2,z))
def trunkradius(z):
 return .245*(1-.74*(z/4.19)**.89)+.105*math.exp(-z/.19)
def trunkpt(z,a,extra=0):
 t=z/4.19
 rr=trunkradius(z)*(1+.14*sin(4*a+.65*z)+.053*sin(9*a-1.13*z)+.027*sin(18*a+z*3)+.019*sin(27*a+z*12))
 return center(z)+xy(a)*(rr+extra)
n=48;rows=[]
for i,z in enumerate([0,.037,.086,.141,.226]+[.326+.101*j for j in range(39)]):
 row=[]
 for j in range(n):
  a=A*j/n
  noise=.32+.15*sin(a*7+z*.6)+.14*sin(a*19+z*3.1)+.085*sin(a*27+z*6)+.10*sin(a+2*z)
  c=mix(color('514837'),color('8e795e'),clamp(noise))
  c=mix(c,color('747452'),.24*(1-sm(.03,.75,z))*(.53+.47*sin(a*3+.6)))
  row.append(bark.vertex(trunkpt(z,a),c))
 rows.append(row)
for i in range(len(rows)-1):
 for j in range(n):
  k=(j+1)%n;bark.face(rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j])
bark.face(*rows[0][::-1]);bark.face(*rows[-1])
def root(a,L,w):
 # Flared buttress has a flat buried edge, not protruding loose geometry.
 O=center(0);D=xy(a);P=xy(a+pi/2)
 rows=[]
 for i in range(10):
  t=i/9;z=.022+.19*(1-t)**2.05
  c=O+D*(.182+L*t)+Z*z+P*(.061*sin(pi*t))
  row=[]
  for j in range(12):
   k=A*j/12
   q=c+P*(cos(k)*w*(1-t)**.73)+Z*(sin(k)*w*.76*(1-t)**.88)
   q.z=max(.001,q.z)
   tone=mix(color('65523a'),color('867659'),.39+.2*sin(k)+.06*sin(t*17+k))
   row.append(bark.vertex(q,tone))
  rows.append(row)
 for i in range(len(rows)-1):
  for j in range(12):
   k=(j+1)%12;bark.face(rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j])
 bark.face(*rows[0][::-1]);bark.face(*rows[-1])
for i in range(5):root(i*1.256+R.uniform(-.26,.26),R.uniform(.37,.65),R.uniform(.105,.153))
# Narrow relief streaks lie against the irregular bark, not on flat decals.
for i in range(130):
 z=R.uniform(.06,2.54);a=R.uniform(0,A);L=R.uniform(.084,.289)
 wid=R.uniform(.008,.024)
 c=color(R.choice(['766450','7a6d57','655847','8c795c','717057','66553f']))
 rows=[]
 for t in [0,.13,.31,.53,.77,.94,1]:
  zz=z+L*t;aa=a+.038*sin(5*t+i)
  w=wid*(.085+.915*sin(pi*t)**.9)
  q=[moss.vertex(trunkpt(zz,aa+j*w,.0014+.0028*sin(pi*t)*(1-abs(j))),mult(c,.82+.18*(1-abs(j)))) for j in (-1,0,1)]
  rows.append(q)
 for k in range(6):
  for j in range(2):moss.face(rows[k][j],rows[k][j+1],rows[k+1][j+1],rows[k+1][j])
def branchpath(a,b,c,d,thick,thin,large=False):
 Q=lambda t:bz(a,b,c,d,t)
 ts=[i/(16 if large else 7) for i in range(17 if large else 8)]
 tube(bark if large else twig,[Q(t) for t in ts],[thin+(thick-thin)*(1-t)**1.28 for t in ts],
  color('655541') if large else color('777449'),color('806d52') if large else color('738943'),12 if large else 7)
 return Q
palette=[('254e2a','5f8238'),('285d31','6c903d'),('2e5929','61883a'),('376935','7c9c45'),('315e31','668741'),('416b32','84a24a')]
leafn=0
def leaf(p,a,pitch,L,W,young=False):
 global leafn
 leafn+=1
 U=(xy(a)*cos(pitch)+Z*sin(pitch)).normalized();V=xy(a+pi/2);N=U.cross(V)
 twist=R.uniform(-1.06,1.04)
 S=V*cos(twist)+N*sin(twist);T=U.cross(S)
 sw=R.uniform(-.16,.16);fall=R.uniform(.12,.31)
 c1,c2=map(color,R.choice([('6f6632','9ba94d'),('7a5737','ab8a46')] if young else palette))
 def curve(t):return p+U*(L*t)+S*(L*sw*t*t)+Z*(-L*fall*t*t)+T*(L*.044*sin(pi*t))
 root=blade.vertex(curve(.065),mult(c1,.92));rows=[]
 for t in [.145,.28,.45,.63,.80,.94]:
  f=(sin(pi*(t-.065)/.935)**.82)*(1.02-.20*t)
  cn=curve(t);w=.5*W*f
  color0=mix(c1,c2,.24+.51*t+.04*sin(t*11+a))
  row=[]
  for j,k in enumerate([-1,0,1]):
   q=cn+S*(w*k*(1+(.08 if k<0 else -.08)*sin(a+t*8)))+T*(-abs(k)*w*.14+W*.024*sin(t*14+a)*abs(k))
   row.append(blade.vertex(q,mult(color0,(.86,1.10,.95)[j])))
  rows.append(row)
 tip=blade.vertex(curve(1),mult(c2,.98))
 for j in range(2):
  blade.face(root,rows[0][j],rows[0][j+1])
  for k in range(len(rows)-1):blade.face(rows[k][j],rows[k+1][j],rows[k+1][j+1],rows[k][j+1])
  blade.face(rows[-1][j],tip,rows[-1][j+1])
def spray(p,a,L,ztilt,width,rich):
 v=xy(a);s=xy(a+pi/2)
 def stem(t):return p+v*(L*t)+s*(.21*L*sin(pi*t)*width)+Z*(ztilt*L*t-.19*L*t*t)
 tube(twig,[stem(t) for t in [0,.28,.5,.74,1]],[.0063,.0044,.0028,.0017,.00065],color('6c7045'),color('7b934e'),6)
 for j,t in enumerate([.24,.39,.56,.69,.84,1]):
  sgn=1 if j%2==0 else -1
  ang=a+sgn*R.uniform(.47,1.40)
  ln=R.uniform(.22,.38)*rich
  leaf(stem(t),ang,R.uniform(-.73,.44),ln,ln*R.uniform(.249,.323),j>=7 and R.random()<.10)
  if j in (2,5):
   leaf(stem(t),a-sgn*R.uniform(.44,1.13),R.uniform(-.63,.45),ln*.85,ln*.218,R.random()<.045)
def crown_cluster(p,a,scale,dense=True):
 for k in range(4 if dense else 2):
  w=a+k*1.91+R.uniform(-.24,.24)
  v=xy(w)
  L=R.uniform(.39,.71)*scale
  rise=R.uniform(-.12,.72)
  c=p+v*L+Z*(L*rise)
  q=branchpath(p,p+v*(L*.27)+Z*(L*.18),c-v*(L*.29),c,.010*scale,.0021)
  for j,t in enumerate([.57,1]):
   turn=w+(-1 if j%2 else 1)*R.uniform(.32,.93)
   spray(q(t),turn,R.uniform(.22,.42)*scale,R.uniform(-.21,.56),R.choice([-1,1]),R.uniform(.82,1.13)*scale)
# Branches form a broad, irregular umbrella instead of a perfect sphere.
tips=[]
ledger=[(14,1.53,2.29,3.28,.133),(59,1.83,2.32,3.72,.148),(113,1.58,2.14,3.48,.126),(167,1.90,2.21,3.76,.130),(225,1.63,2.34,3.45,.146),(278,1.94,2.26,3.84,.141),(323,1.80,2.31,3.27,.128)]
anchors=[]
for i,(deg,z,L,zend,width) in enumerate(ledger):
 a=deg*pi/180;v=xy(a);s=xy(a+pi/2);r=center(z)+v*.062
 a0=r+v*(L*.18)+Z*(.72 if i%2 else .58)
 b0=v*(L*.74)+s*R.uniform(-.39,.29)+Z*(zend-.20)
 c=v*L+s*R.uniform(-.29,.21)+Z*zend
 path=branchpath(r,a0,b0,c,width,.021,True)
 for j,t in enumerate([.49,.68,.86,1.]):
  p=path(t);turn=a+(-1 if j%2 else 1)*R.uniform(.62,1.23)
  r2=xy(turn);reach=R.uniform(.42,.73)*(1-.48*sm(.78,1,t))
  dst=p+r2*reach+Z*(R.uniform(.27,.71)*(1-.38*t))
  Q=branchpath(p,p+r2*.20+Z*.28,dst-r2*.19,dst,.038*(1-.44*t),.0056,j<2)
  crown_cluster(dst,turn,R.uniform(.78,1.00),True)
  if j in (1,2):anchors.append((Q(.65),turn))
  if j>0 and i%2==0:crown_cluster(Q(.42),a-.77,.72,False)
 crown_cluster(path(.82)+Z*.035,a+.28,.90,True)
 anchors.append((path(.93),a))
for i,deg in enumerate([15,99,183,269,322]):
 a=deg*pi/180;v=xy(a);start=center(2.20+.19*i)
 L=R.uniform(.54,1.25);h=R.uniform(4.46,4.79)
 end=v*L+Z*h
 q=branchpath(start,start+v*.26+Z*.61,end-v*.29-Z*.32,end,.076-i*.006,.009,True)
 crown_cluster(end,a,R.uniform(.78,.94),True)
 crown_cluster(q(.69),a-.70,.72,False)
# Fruits hang on small branched stalks below the crown and have a mango beak.
ripe=[];frn=0
def mango(top,L,W,a,seed):
 global frn
 frn+=1
 d=xy(a);s=xy(a+pi/2)
 g1=color(R.choice(['5e852e','668e34','708b32','689237']));g2=color(R.choice(['a2af49','9cae4b','aeb64d']))
 o1=color(R.choice(['dc9939','df932f','dc9632','e1a03a']));o2=color(R.choice(['f0ba4e','e8ad44','f2c15e','f4bf51']))
 blush=color(R.choice(['d17d41','db9044','d28d3a']))
 NN=18;G=[]
 for t in [0,.025,.065,.12,.19,.27,.37,.48,.58,.67,.75,.82,.885,.944,.98,1]:
  f=(sin(pi*t**.72)**.65) if 0<t<1 else .036
  f*=1-.28*sm(.58,1,t)
  C=top-Z*L*t+d*(L*(.18*sin(pi*t)**1.8-.095*t**2))
  row=[]
  for j in range(NN):
   q=A*j/NN
   r=f*W*(1+.029*sin(q*4+seed)+.015*sin(q*8+t*9))
   p=C+d*(r*cos(q))+s*(r*.74*sin(q))
   c=mult(mix(g1,g2,.20+.59*t+.10*sin(q-.3)+.03*cos(15*t+q*4)),.93+.14*cos(q-.3))
   c2=mult(mix(o1,o2,.27+.56*t+.08*sin(q-.27)),.90+.16*cos(q-.3))
   c2=mix(c2,blush,.32*(1-sm(.19,.68,t))*max(0,sin(q+.3)))
   c2=mix(c2,c,.38*(1-sm(.02,.26,t)))
   ripe.append((*c2,1));row.append(fruits.vertex(p,c))
  G.append(row)
 for i in range(len(G)-1):
  for j in range(NN):fruits.face(G[i][j],G[i+1][j],G[i+1][(j+1)%NN],G[i][(j+1)%NN])
 fruits.face(*G[0]);fruits.face(*G[-1][::-1])
for i,(p,a) in enumerate(anchors):
 if i%3==2 and i not in [2,17]:continue
 d=xy(a);s=xy(a+pi/2)
 mid=p+d*R.uniform(.10,.23)+Z*-.16
 tip=mid+d*.084+Z*(-R.uniform(.17,.36))
 tube(vine,[p,mid,tip],[.010,.0066,.0039],color('7c8c46'),color('889447'),7)
 for k in range(2 if i%4==0 else 1):
  top=tip+s*((k-.45)*.15)+Z*R.uniform(-.025,.02)
  tube(vine,[mid,mid.lerp(top,.62)+d*.035,top],[.0055,.0046,.0038],color('83944a'),color('7d8a43'),6)
  mango(top,R.uniform(.242,.371),R.uniform(.076,.105),a+R.uniform(-.5,.56),i+k*.3)
parts=[(bark,'01 • Thân rễ và cành xoài','74654f',.82),(moss,'02 • Thớ vỏ xù nhẹ','827359',.91),(twig,'03 • Nhánh và cuống lá','778447',.81),(blade,'04 • Phiến lá xoài','5d8542',.74),(vine,'05 • Cuống chùm trái','819352',.75),(fruits,'06 • Trái xoài','85a14b',.57)]
out=[q.build(name,mat(name,b,r,i==3)) for i,(q,name,b,r) in enumerate(parts)]
fruitobj=out[-1]
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=10;r.view_location=(0,0,2.61);r.view_rotation=Quaternion((.715,.686,.091,.071)).normalized();r.view_perspective='ORTHO'
attr=fruitobj.data.color_attributes['TreColor'];attr2=fruitobj.data.color_attributes.new(name='TraiChin',type='BYTE_COLOR',domain='POINT')
attr2.data.foreach_set('color',[x for c in ripe for x in c])
bpy.ops.wm.save_as_mainfile(filepath=str(D/'cay-xoai.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'xoai-xanh.glb'),export_format='GLB',use_selection=True,export_apply=True)
attr.data.foreach_set('color',[x for c in ripe for x in c])
bpy.ops.export_scene.gltf(filepath=str(D/'xoai-chin.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in out for v in o.data.vertices]
meta={'trees':1,'leaves':leafn,'fruit':frn,'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in out for f in o.data.polygons)}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False));print('XOAI',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=18;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1100;s.render.resolution_y=1130;s.render.resolution_percentage=100
 s.view_settings.exposure=-.13;s.world=bpy.data.worlds.new('Ánh sáng dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.63
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-4,-5,8),890,5,(1,.94,.78)),((6,-3,4),510,4,(.80,.91,1)),((2,5,7),510,3,(1,.96,.79))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,2.95))
 bpy.ops.object.camera_add(location=(4,-12,5.4));c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=7.85;aim(c,(0,0,2.63));s.camera=c
 s.render.filepath=str(D/'Cay-xoai-chin-3D.png');bpy.ops.render.render(write_still=True)
 attr.data.foreach_set('color',[x for c in fruits.c for x in c])
 s.render.filepath=str(D/'Cay-xoai-xanh-3D.png');bpy.ops.render.render(write_still=True)
