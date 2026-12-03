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
R=random.Random(819)
trunk=Batch();scars=Batch();pet=Batch();blades=Batch();veins=Batch();fruit=Batch();pedicels=Batch()
Z=Vector((0,0,1))
def xy(a):return Vector((cos(a),sin(a),0))
def clamp(x):return max(0,min(1,x))
def sm(a,b,t):
 u=clamp((t-a)/(b-a));return u*u*(3-2*u)
h=2.53
def axis(z):
 t=z/h
 return Vector((.09*t**2+.018*sin(t*4.1),-.05*t**1.6,z))
def rad(z):
 t=clamp(z/h)
 return .099*(1-.43*t**1.65)+.025*math.exp(-z/.095)-.031*sm(2.43,h,z)
rows=[];N=30
for i in range(53):
 z=h*i/52; row=[]
 for j in range(N):
  a=2*pi*j/N
  rr=rad(z)*(1+.030*sin(a*5+.73*z)+.015*cos(49*z+2*a))
  q=.47+.19*sin(a+.4)+.1*sin(a*10+z*.44)+.09*cos(z*15+a*.4)
  col=mix(color('7e8060'),color('aeb589'),clamp(q))
  col=mix(col,color('718f4a'),sm(1.27,2.47,z)*.72)
  col=mix(col,color('7e6c4d'),.50*(1-sm(.015,.19,z)))
  row.append(trunk.vertex(axis(z)+xy(a)*rr,col))
 rows.append(row)
for i in range(len(rows)-1):
 for j in range(N):trunk.face(rows[i][j],rows[i][(j+1)%N],rows[i+1][(j+1)%N],rows[i+1][j])
trunk.face(*rows[0][::-1]);trunk.face(*rows[-1])
# Staggered petiole scars: shallow rounded ovals, varying in age down the trunk.
for i in range(50):
 z=.17+i*.0455+R.uniform(-.013,.013)
 a=i*2.399+R.uniform(-.38,.38)
 wd=R.uniform(.29,.51);ht=R.uniform(.010,.019)
 tone=color(R.choice(['8d9070','a6a382','929a75','b1ab86','879473','89856a']))
 for l in range(2):
  Q=[]
  for j in range(13):
   t=j/12;beta=a+wd*(t*2-1)
   p=axis(z)+xy(beta)*(rad(z)+.0034+.007*sin(pi*t)**.75)
   p+=Z*(ht*sin(pi*t)*((-1 if l==0 else 1))+.008*(t-.5))
   Q.append(scars.vertex(p,mult(tone,.86+l*.14)))
  if l==0:R0=Q
  else:
   for j in range(12):scars.face(R0[j],R0[j+1],Q[j+1],Q[j])
colors=[('33682e','80a64b'),('346e35','83a94d'),('2c632c','7a9d44'),('3f7730','91ac51'),('42732f','96af51'),('376935','829d4a')]
LOB=[-2.46,-1.59,-.82,0,.75,1.59,2.42]
def angle(a,b):return math.atan2(sin(a-b),cos(a-b))
def leaf(n,z,a,arm,up,sz,pitch,bank):
 u=xy(a);v=xy(a+pi/2)
 root=axis(z)+u*rad(z)*.65
 sideb=R.uniform(-.12,.1)
 def path(t):return root+u*(arm*t)+v*(sideb*t*t)+Z*(up*t+.14*arm*sin(pi*t))
 samples=[i/12 for i in range(13)]
 tube(pet,[path(t) for t in samples],[.017*(1-t)**.78+.004 for t in samples],
  color(R.choice(['88a957','8eb265','9cb764'])),color('778e43'),10)
 hub=path(1)
 full=(u*cos(pitch)+Z*sin(pitch)).normalized()
 flat=(v*cos(bank)+full.cross(v)*sin(bank)).normalized()
 normal=full.cross(flat).normalized()
 low,hi=map(color,colors[n%len(colors)])
 phase=R.uniform(0,2*pi);rads=[.54,.73,.88,1.03,.88,.72,.53]
 rads=[x*R.uniform(.96,1.05) for x in rads]
 def lobe(theta):
  # Seven primary lobes. Small subdivisions split their edges, not the centre hub.
  A=[]
  for j,psi in enumerate(LOB):
   d=angle(theta,psi);width=(.42 if j in (0,6) else .45)
   t=abs(d)/width
   if t>=1: continue
   shape=cos(t*pi/2)**.73
   tooth=.053*sin(d*34+phase+j)*sin(pi*t)**1.31
   A.append((rads[j]*shape+tooth,d,j))
  return max(A,default=(0.,0.,0))
 def point(a,t,r=None):
  d,delta,i=lobe(a)
  length=sz*(.185+.82*d) if r is None else r
  ft=cos(a)*length*t;side=sin(a)*length*t
  lift=sz*(.19*t-.185*t**2.7+(.024*sin(a*7+phase)+.024*sin(a*11))*t**2)
  lift+=.045*sz*math.exp(-(delta/.084)**2)*sin(pi*t)
  return hub+full*ft+flat*side+normal*lift
 center=blades.vertex(hub,mix(hi,color('a9ba6c'),.47))
 NN=150
 rr=[]
 for j,t in enumerate([.14,.32,.53,.72,.88,1.]):
  row=[]
  for k in range(NN):
   aa=2*pi*k/NN;d,dd,i=lobe(aa)
   col=mix(low,hi,.30+.27*t+.15*cos(aa+phase)+.07*sin(aa*9+t*4))
   col=mult(col,.92+.1*sin(aa*11+8*t)+.06*sin(aa*7+phase))
   if t==1: col=mix(col,color('95a45d'),.22+.13*sin(aa*13+phase))
   q=point(aa,t)
   row.append(blades.vertex(q,col))
  rr.append(row)
 for k in range(NN):blades.face(center,rr[0][k],rr[0][(k+1)%NN])
 for j in range(len(rr)-1):
  for k in range(NN):
   l=(k+1)%NN;blades.face(rr[j][k],rr[j+1][k],rr[j+1][l],rr[j][l])
 # Each petiole's seven veins actually radiate from the common blade hub.
 for j,p in enumerate(LOB):
  ts=[.08,.19,.31,.48,.63,.77,.91,.98]
  col=mix(hi,color('aebd71'),.49)
  tube(veins,[point(p,t)+normal*.0013 for t in ts],[sz*(.009*(1-t)**1.46+.0005) for t in ts],
   col,mix(col,hi,.54),5)
  for t in [.39,.55,.69,.82]:
   for b in [-1,1]:
    pts=[]
    for q in [0,.35,.73,1]:
     tt=t+(1-t)*.66*q
     pts.append(point(p+b*.238*q,tt)+normal*.0010)
    tube(veins,pts,[sz*.0019,sz*.0013,sz*.0009,sz*.00029],mix(col,hi,.59),mix(col,hi,.85),4)
# Mature petioles form a low umbrella. A smaller upright tuft tops the stem.
spec=[
 (2.00,260,.99,.03,.545,-.16,.07),(2.04,34,1.05,.09,.565,-.17,-.16),
 (2.10,166,1.07,.12,.557,-.20,.21),(2.14,311,.98,.19,.545,-.12,-.19),
 (2.18,83,1.13,.22,.59,.12,.23),(2.22,220,.94,.18,.57,-.11,.12),
 (2.26,12,.91,.29,.566,-.03,-.23),(2.31,129,1.03,.28,.576,.18,.27),
 (2.34,277,.80,.30,.49,-.08,.25),(2.38,51,.77,.37,.49,.18,-.25),
 (2.40,186,.81,.35,.508,.11,.38),(2.44,335,.72,.42,.464,.24,-.18),
 (2.46,95,.59,.43,.41,.29,.22),(2.49,242,.49,.47,.335,.40,.19),
 (2.51,31,.42,.46,.29,.54,-.24)]
for n,(z,a,arm,up,sz,pitch,bank) in enumerate(spec):
 leaf(n,z,math.radians(a),arm,up,sz,pitch,bank)
# Fruit packed on short individual stalks directly against the trunk.
ripe_colors=[];num=0
def papaya(z,a,L,rr,tilt,i):
 global num
 num+=1
 v=xy(a);side=xy(a+pi/2)
 p=axis(z)+v*(rad(z)+.036)
 q=p+v*(.032+rr*.50)+Z*(-.032)
 tube(pedicels,[axis(z)+v*(rad(z)*.64),p,q],[.016,.013,.0084],color('7d9c57'),color('7b9146'),8)
 root=q
 def center(t):return root+v*(rr*.56+tilt*t+.012*sin(pi*t))+side*(.022*sin(i)*t)+Z*(-L*t)
 knots=[0,.035,.075,.135,.22,.32,.43,.56,.67,.77,.85,.92,.965,1]
 core=color(R.choice(['658444','587f39','5b873e','709446','6c9144']))
 bright=color(R.choice(['9bad62','a6b167','92a75a','aeb46a']))
 yellow=color(R.choice(['d89341','da8e3a','e4a741','db922f','e8a44e']))
 orange=color(R.choice(['efa943','f1b049','e7a13e','f2bc51']))
 NN=19;rows=[]
 for j,t in enumerate(knots):
  f=sin(pi*t**.69)**.72 if 0<t<1 else .040
  f*=1-.17*sm(.52,1,t)
  row=[]
  for k in range(NN):
   th=2*pi*k/NN
   groove=1+.022*sin(th*5+i)+.008*sin(th*8-t*13)
   coord=center(t)+(v*cos(th)+side*sin(th))*(rr*f*groove)
   lit=.88+.16*cos(th-.43)+.06*sin(14*t+th*3)
   col=mult(mix(core,bright,.35+.48*t+.05*sin(17*t+th)),lit)
   gold=mult(mix(yellow,orange,.31+.49*t+.08*sin(13*t+th)),lit)
   gold=mix(gold,col,.60*(1-sm(.033,.23,t)))
   row.append(fruit.vertex(coord,col));ripe_colors.append((*gold,1))
  rows.append(row)
 for j in range(len(rows)-1):
  for k in range(NN):fruit.face(rows[j][k],rows[j+1][k],rows[j+1][(k+1)%NN],rows[j][(k+1)%NN])
 fruit.face(*rows[0]);fruit.face(*rows[-1][::-1])
 # Dried blossom scar on the tip.
 c=center(1);tube(pedicels,[c,c-Z*.007],[.0048,.0021],color('877a45'),color('655138'),7)
for i in range(13):
 a=i*2.399+1.24
 z=2.26-i*.044+R.uniform(-.025,.023)
 L=R.uniform(.271,.407)-(.035 if i<2 else 0)
 papaya(z,a,L,R.uniform(.071,.095),R.uniform(-.023,.038),i)
parts=[(trunk,'01 • Thân đu đủ','989e78',.84),(scars,'02 • Sẹo cuống lá','969373',.89),(pet,'03 • Cuống lá dài','91a953',.66),
 (blades,'04 • Lá đu đủ xẻ thùy','75974a',.77),(veins,'05 • Gân lá chân vịt','9ca962',.81),(pedicels,'06 • Cuống trái','8a9b55',.74),(fruit,'07 • Trái đu đủ','83a153',.63)]
out=[q.build(name,mat(name,b,r,i in (3,4))) for i,(q,name,b,r) in enumerate(parts)]
fruitobj=out[-1]
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=6.2;r.view_location=(0,0,1.51);r.view_rotation=Quaternion((.715,.686,.091,.071)).normalized();r.view_perspective='ORTHO'
attr=fruitobj.data.color_attributes['TreColor']
attr2=fruitobj.data.color_attributes.new(name='TraiChin',type='BYTE_COLOR',domain='POINT')
attr2.data.foreach_set('color',[x for c in ripe_colors for x in c])
bpy.ops.wm.save_as_mainfile(filepath=str(D/'cay-du-du.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'du-du-xanh.glb'),export_format='GLB',use_selection=True,export_apply=True)
attr.data.foreach_set('color',[x for c in ripe_colors for x in c])
bpy.ops.export_scene.gltf(filepath=str(D/'du-du-chin.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in out for v in o.data.vertices]
meta={'trees':1,'leaves':len(spec),'fruit':num,'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in out for f in o.data.polygons)}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False))
print('DU_DU',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=19;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1100;s.render.resolution_y=1160;s.render.resolution_percentage=100
 s.view_settings.exposure=-.16;s.world=bpy.data.worlds.new('Ánh sáng dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.57
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-4,-5,6),690,5,(1,.94,.78)),((4,-2,4),350,4,(.80,.91,1)),((2,4,6),395,3,(1,.96,.79))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,1.96))
 bpy.ops.object.camera_add(location=(3,-8,3.6));c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=3.78;aim(c,(0,0,1.54));s.camera=c
 s.render.filepath=str(D/'Cay-du-du-chin-3D.png');bpy.ops.render.render(write_still=True)
 attr.data.foreach_set('color',[x for c in fruit.c for x in c])
 s.render.filepath=str(D/'Cay-du-du-xanh-3D.png');bpy.ops.render.render(write_still=True)
 c.location=(1.5,-8,2.8);c.data.ortho_scale=1.52;aim(c,(.07,0,2.26))
 s.render.filepath=str(D/'Du-du-can-trai.png');bpy.ops.render.render(write_still=True)
