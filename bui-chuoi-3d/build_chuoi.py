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
R=random.Random(6713)
stems=Batch();sheaths=Batch();petioles=Batch();leaves=Batch();ribs=Batch();bunch=Batch();flower=Batch()
Z=Vector((0,0,1))
count=0;fruits=0
def xy(a):return Vector((cos(a),sin(a),0))
def clamp(x):return max(0,min(1,x))
def smooth(a,b,t):
 u=clamp((t-a)/(b-a));return u*u*(3-2*u)
# Layered pseudostem and shallow longitudinal marks, not a wooden trunk.
def pst(base,h,r,lean,seed):
 local=random.Random(seed)
 def axis(t):return base+lean*t**1.76+Z*h*t
 def rad(t):return r*(.44+.55*(1-t)**.77+.14*math.exp(-((t-.055)/.107)**2))
 sides=24;rows=[]
 for i,t in enumerate([0,.018,.041,.082,.126,.193,.256,.318,.38,.449,.517,.592,.666,.728,.801,.868,.931,.982,1]):
  row=[]
  for j in range(sides):
   a=A*j/sides;rr=rad(t)*(1+.039*sin(a*3+t*3)+.029*sin(a*7+t*3.5))
   rr*=1+.011*sin(68*t+3*a)
   tone=.5+.25*sin(a+seed*.23)+.07*sin(a*9+.7)+.04*cos(t*18+a)
   green=mix(color('4e6330'),color('a2ab65'),clamp(tone))
   green=mix(green,color('827154'),.55*(1-smooth(.03,.38,t)))
   row.append(stems.vertex(axis(t)+xy(a)*rr,green))
  rows.append(row)
 for i in range(len(rows)-1):
  for j in range(sides):
   k=(j+1)%sides;stems.face(rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j])
 stems.face(*rows[0][::-1]);stems.face(*rows[-1])
 for nu in range(12):
  t0=local.uniform(.015,.76);t1=min(.995,t0+local.uniform(.15,.47))
  a0=nu*2.34+seed*.8;wd=local.uniform(.29,.62)
  c1=color(local.choice(['766345','857853','a28b5a','677b48','8e8b58']))
  c2=color(local.choice(['958264','697245','62613e','b49867']))
  Q=[]
  for i in range(10):
   t=t0+(t1-t0)*i/9;mid=a0+(t-t0)*local.uniform(.17,.24)
   w=wd*(sin(pi*(i+.17)/9.34)**.75)
   row=[]
   for j,k in enumerate([-1,-.58,0,.66,1]):
    a=mid+k*w
    rr=rad(t)*(1+.039*sin(a*3+t*3)+.029*sin(a*7+t*3.5))+.0015+.0027*(1-abs(k))
    q=axis(t)+xy(a)*rr
    q.z+=.023*sin(a*5+t*7)*(abs(k)**2)*sin(pi*i/9)
    row.append(sheaths.vertex(q,mult(mix(c1,c2,i/9),(.76,.9,1.07,1.05,.78)[j])))
   Q.append(row)
  for i in range(len(Q)-1):
   for j in range(4):sheaths.face(Q[i][j],Q[i][j+1],Q[i+1][j+1],Q[i+1][j])
 return axis,rad
palette=[('3e6b2b','799a41'),('4e792c','8aab49'),('28582d','679343'),('34682f','89a840'),('486f31','95a956'),('5e7d2c','a9b45d')]
def leaf(root,a,length,width,pet,pitch,down,sweep,variant,wind=True):
 global count
 count+=1
 u=xy(a);v=xy(a+pi/2);scol,ecol=map(color,palette[variant%len(palette)])
 skew=R.uniform(-.12,.12)
 twist=R.uniform(-.43,.43)
 def center(t):
  return root+u*(t*length*cos(pitch))+v*(sweep*t*t*length)+Z*(length*(sin(pitch)*t-down*t**2.37)+.073*length*sin(pi*t))
 pp=pet/length
 knots=[0,pp*.32,pp*.63,pp,.32,.46,.59,.73,.84,.93,1]
 knots=sorted(set(x for x in knots if 0<=x<=1))
 tube(petioles,[center(t) for t in knots],[max(.0015,(width*.067)*(1-t)**1.1) for t in knots],
  mix(color('92a851'),scol,.25),ecol,9)
 cuts={}
 for k in (-1,1):
  cuts[k]=[(R.uniform(.18,.88),R.uniform(.085,.50)) for _ in range(R.randint(1,5) if wind else 0)]
 ts=[i/27 for i in range(28)]
 for cut in [p for L in cuts.values() for p,_ in L]:
  ts.extend([cut-.010,cut,cut+.009])
 ts=sorted(set(t for t in ts if 0<=t<=1))
 def bladepoint(t,k,split=True):
  f=sin(pi*t**.73)**.81 if 0<t<1 else .001
  if t>.84:f*=1-.21*smooth(.84,1,t)
  scale=1
  if split and t>.12 and t<.97 and abs(k)>.42:
   cuts0=cuts[-1 if k<0 else 1]
   for c,deep in cuts0:
    scale*=1-deep*max(0,1-abs(t-c)/.015)*smooth(.45,1,abs(k))
  cross=.5*width*f*(1+.11*k*sin(9*t+skew))*(1+skew*k)*scale
  rr=pp+(1-pp)*t; C=center(rr)
  side=v*cos(twist+.29*sin(3.7*t))+Z*sin(twist+.29*sin(3.7*t))
  ridge=.10*width*f*(1-k*k)
  sag=-.14*width*f*(abs(k)**1.74)*(1+.23*sin(17*t))
  flut=.022*width*f*sin(51*t+2*k)*(abs(k)**1.64)
  return C+side*(cross*k)+Z*(ridge+sag+flut if abs(k)>.001 else .0)
 G=[]
 for t in ts:
  row=[]
  for k in [-1,-.75,-.44,-.19,0,.19,.44,.75,1]:
   p=bladepoint(t,k)
   c=mix(scol,ecol,.30+.46*t+.11*sin(4*t+variant))
   c=mult(c,.76+.21*(1-abs(k))+.13*(1+sin(65*t+5*abs(k)))*.5)
   if abs(k)<.01:c=mix(c,color('a2b75d'),.57)
   if abs(k)>.69:
    gold=.52*smooth(.87,1,t)+.20*smooth(.78,1,abs(k))
    c=mix(c,color('b8ae63'),gold if wind else gold*.26)
   row.append(leaves.vertex(p,c))
  G.append(row)
 for i in range(len(G)-1):
  for j in range(8):leaves.face(G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1])
 # Fine angled ribs from midline into the blade; flattened ribbons in geometry.
 for i in range(1,17):
  t=i/19
  for side in (-1,1):
   Q=[]
   for f in [.06,.25,.47,.67,.82,.94]:
    p=bladepoint(t+.059*f,side*f)+Z*.0015
    w=.0018*(1-f)+.00023
    col=mult(mix(scol,ecol,.66),.95)
    Q.append([ribs.vertex(p-u*w,col),ribs.vertex(p+u*w,col)])
   for j in range(len(Q)-1):ribs.face(Q[j][0],Q[j+1][0],Q[j+1][1],Q[j][1])
plants=[
 (Vector((.075,.078,0)),2.60,.153,Vector((.049,.075,0)),1),
 (Vector((-.40,.035,0)),1.49,.099,Vector((-.24,.037,0)),2),
 (Vector((.37,.29,0)),1.16,.081,Vector((.19,.21,0)),3),
 (Vector((.15,-.31,0)),.67,.044,Vector((.024,-.145,0)),4)]
axes=[]
for base,h,r,l,i in plants:axes.append(pst(base,h,r,l,i))
specs=[
 [(12,2.36,.59,.59,.24,.34,.04),(64,2.19,.55,.54,.50,.33,-.06),(118,2.30,.60,.57,.30,.41,.12),(165,2.12,.59,.53,.19,.40,-.11),(213,2.26,.62,.59,.43,.36,.10),(266,2.38,.64,.56,.25,.38,-.065),(316,1.92,.49,.48,.60,.31,.10),(30,1.72,.39,.45,.86,.21,-.045),(180,1.43,.32,.36,.96,.09,.08)],
 [(20,1.38,.43,.33,.36,.30,-.19),(78,1.56,.44,.40,.55,.36,.035),(140,1.62,.47,.42,.32,.44,.06),(191,1.25,.37,.31,.57,.34,.06),(244,1.57,.49,.37,.35,.40,-.085),(293,1.38,.39,.38,.72,.35,.04),(224,1.09,.26,.28,.96,.22,.03)],
 [(29,1.39,.40,.38,.55,.29,.06),(84,1.28,.39,.32,.32,.35,.03),(155,1.08,.34,.29,.46,.33,-.14),(253,1.27,.40,.31,.48,.31,.10),(330,1.10,.33,.29,.64,.29,.04),(23,.89,.23,.24,1.05,.10,.035)],
 [(1,.76,.23,.20,.70,.29,.08),(94,.67,.21,.17,.59,.31,-.045),(184,.69,.22,.17,.45,.28,.07),(249,.85,.27,.20,.46,.36,-.064),(326,.74,.24,.22,.57,.31,.018)]]
for n,arr in enumerate(specs):
 axis,rad=axes[n]
 for i,(deg,L,w,p,pitch,down,sw) in enumerate(arr):
  a=math.radians(deg+R.uniform(-4,4));t=.885+.112*i/(len(arr)-1)
  leaf(axis(t)+xy(a)*rad(t)*.61,a,L,w,p,pitch,down,sw,i+n*2,i<len(arr)-1)
# The inflorescence leaves the crown, arches outward, and hangs under a leaf.
parent=axes[0][0](.976)
dir=xy(-1.20)
C=parent+dir*.80+Z*.025
stalk=[parent,parent+dir*.21+Z*.238,parent+dir*.55+Z*.225,C+Z*.14,C,C+Z*-.23,C+dir*.040+Z*-.57,C+dir*.101+Z*-.855]
tube(bunch,stalk,[.041,.032,.025,.022,.021,.016,.011,.0075],color('6e873d'),color('879843'),12)
top=C+Z*.015
green0=color('6b9130');green1=color('b1be4e');green2=color('537129')
for level in range(6):
 root=top+dir*(.004+.006*level)+Z*(-level*.092)
 for it in range(7 if level<4 else 6):
  ang=2*pi*it/(7 if level<4 else 6)+.47*(level%2)+.16;v=xy(ang);w=xy(ang+pi/2)
  length=R.uniform(.215,.285)*(1-.047*level)
  a=root+v*.028+Z*R.uniform(-.008,.009)
  def fruit(t):return a+v*(length*(.1*t+.9*sin(t*1.45)))+w*(length*.125*t*t)+Z*(length*(-.49*t+.88*t*t)+.018*t)
  tt=[0,.08,.17,.28,.42,.57,.72,.86,.94,1]
  rr=[.013,.019,.027,.030,.031,.027,.024,.020,.014,.007]
  tube(bunch,[fruit(t) for t in tt],[1.17*k*(1-.057*level) for k in rr],
   mix(green0,green2,R.random()*.29),mix(green1,green0,R.random()*.65),10)
  p=fruit(1);q=p+(p-fruit(.94)).normalized()*.013
  tube(bunch,[p,q],[.0061,.0032],color('555332'),color('3f3e29'),7)
  fruits+=1
# Purple banana blossom under the green fingers.
origin=C+dir*.10+Z*-.847
B=[]
n=24;m=21
for i in range(m):
 t=i/(m-1);shape=(sin(pi*(t**.73))**.78 if i not in (0,m-1) else .018)
 rr=.083*shape
 row=[]
 for j in range(n):
  a=2*pi*j/n;mid=origin+Z*(-t*.265)+dir*(.051*t*t)
  hue=mix(color('683044'),color('a44b67'),.32+.31*cos(a-.34)+.14*sin(7.2*t))
  hue=mult(hue,.91+.13*sin(a*4+t*9))
  row.append(flower.vertex(mid+xy(a)*rr,hue))
 B.append(row)
for i in range(m-1):
 for j in range(n):flower.face(B[i][j],B[i+1][j],B[i+1][(j+1)%n],B[i][(j+1)%n])
flower.face(*B[0]);flower.face(*B[-1][::-1])
parts=[
 (stems,'01 • Thân giả chuối','899851',.73),(sheaths,'02 • Lớp bẹ ngoài','91865a',.87),(petioles,'03 • Cuống và sống lá','9aab51',.60),
 (leaves,'04 • Phiến lá xé nhẹ','6c9341',.69),(ribs,'05 • Gân lá hai bên','849e53',.76),(bunch,'06 • Cuống buồng và nải chuối xanh','93a842',.57),(flower,'07 • Bắp chuối','8c4260',.70)]
out=[q.build(name,mat(name,b,r,i in (3,4))) for i,(q,name,b,r) in enumerate(parts)]
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=7.5;r.view_location=(0,0,1.85);r.view_rotation=Quaternion((.715,.688,.095,.074)).normalized();r.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'bui-chuoi.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'bui-chuoi.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in out for v in o.data.vertices]
meta={'plants':len(plants),'leaves':count,'fruit':fruits,'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3),'triangles':sum(len(f.vertices)-2 for o in out for f in o.data.polygons),'fruit_view':[round(C.x,3),round(C.z-.30,3),round(-C.y,3)]}
(D/'asset.json').write_text(json.dumps(meta,ensure_ascii=False))
print('CHUOI',meta)
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=21;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1100;s.render.resolution_y=1160;s.render.resolution_percentage=100
 s.view_settings.exposure=-.12;s.world=bpy.data.worlds.new('Ánh sáng dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.85,.93,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.58
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-4,-5,7),700,5,(1,.94,.78)),((4,-2,4),335,4,(.80,.91,1)),((2,4,6),410,3,(1,.96,.79))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,2.0))
 for j,(loc,tar,scale) in enumerate([((3,-10,3.5),(0,0,1.82),4.82),((-10,-3,3.6),(0,0,1.82),4.82),((2,-10,2.7),(C.x,C.y,2.25),1.85)]):
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c;s.render.filepath=str(D/f'chuoi-goc-{j+1}.png');bpy.ops.render.render(write_still=True)
