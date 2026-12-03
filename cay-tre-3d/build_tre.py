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
trunk=Batch();wood=Batch();leafbatch=Batch();veins=Batch()
thanh=color('6d8c3c');yellow=color('aeb65a');dark=color('435d2d');joint=color('9eaa58');scar=color('8e8550')
def stem(z):
 h=z/4.21
 return Vector((.023*sin(h*5.8)+.172*h**3,-.022*sin(h*4.2)+.064*h**3,z))
def radius(z):
 h=z/4.21
 return .046*(1-.57*h**1.28)-.017*max(0,(h-.88)/.12)**1.5
nodes=[.075,.270,.505,.786,1.085,1.403,1.731,2.06,2.396,2.731,3.047,3.337,3.597,3.819,4.011]
ring=[(0,1.035,'main'),(.027,1.02,'main')]
for i,z in enumerate(nodes):
 span=min(1.2,1-.37*(z/4.21))
 a= .016*span
 for offset,sc,tag in [(-2.3,1,'main'),(-.90,1.005,'lip'),(-.51,1.074,'ring'),(-.18,1.092,'edge'),(.15,1.081,'ring'),(.45,1.021,'line'),(.65,1.005,'lip'),(1.85,.997,'main')]:
  ring.append((z+a*offset,sc,tag))
 if i+1<len(nodes):ring.append(((z+nodes[i+1])*.5,.974,'main'))
ring += [(4.10,.96,'main'),(4.17,.83,'main'),(4.209,.48,'main'),(4.21,.12,'main')]
ring.sort()
rows=[]
for z,amp,k in ring:
 c=stem(z);row=[]
 axis=(stem(z+.002)-stem(z-.002)).normalized();bx=Vector((1,0,0));bx=(bx-axis*bx.dot(axis)).normalized();by=axis.cross(bx)
 for i in range(24):
  a=A*i/24; rr=radius(z)*amp*(1+.014*sin(a*3+z*2))
  t=.42+.27*cos(a+.6)+.08*sin(a*6+z*.8)+.11*sin(z*2.8)
  col=mix(dark,thanh,min(1,max(.2,t+.34)));col=mix(col,yellow,max(0,t-.38)*.52)
  if k=='ring':col=mix(col,joint,.56)
  if k=='edge':col=mix(col,joint,.75)
  if k=='line':col=mix(col,dark,.63)
  if k=='lip':col=mix(col,scar,.24)
  row.append(trunk.vertex(c+rr*(bx*cos(a)+by*sin(a)),col))
 rows.append(row)
for j in range(len(rows)-1):
 for k in range(24):
  l=(k+1)%24;trunk.face(rows[j][k],rows[j][l],rows[j+1][l],rows[j+1][k])
trunk.face(*rows[0][::-1]);trunk.face(*rows[-1])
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
greens=[('3e662b','779b41'),('456d2d','84a747'),('53782d','92aa49'),('3e6230','73984b'),('4e7133','87a34e'),('557934','a3b45b')]
count=0
def blade(root,ang,pitch,length,width,fold,phase):
 global count
 count+=1;along=Vector((cos(ang)*cos(pitch),sin(ang)*cos(pitch),sin(pitch)))
 flat=Vector((-sin(ang),cos(ang),0));norm=along.cross(flat).normalized()
 roll=R.uniform(-1.03,1.04)
 length*=1.14;width*=1.33
 side=flat*cos(roll)+norm*sin(roll);up=along.cross(side)
 swing=R.uniform(-.12,.12)*length;droop=R.uniform(.11,.36)*length
 start,end=map(color,R.choices(greens,weights=[2,3,2,2,3,1])[0])
 t0=.095
 def center(t):
  return root+along*(length*t)+side*(swing*t*t)+Vector((0,0,-droop*t*t))+up*(.055*length*sin(pi*t))
 # Fine petiole joins into the blade rather than leaving a floating edge.
 tube(wood,[root,center(t0),center(.16)],[.0017,.00135,.00065],color('607d37'),color('779445'),5)
 begin=leafbatch.vertex(center(t0),mult(start,.82));sections=[];vpoints=[]
 for t in [.15,.24,.36,.50,.64,.77,.89,.96]:
  f=((t-t0)/(1-t0))**.75*(1-(t-t0)/(1-t0))**1.27*3.87
  w=width*.54*f
  twist=.35*(t-.25)*sin(phase)
  sx=side*cos(twist)+up*sin(twist);uz=along.cross(sx)
  centerp=center(t)
  c=mix(start,end,.33+.46*t+.07*sin(t*7+phase))
  row=[]
  for j,g in enumerate([-1,-.57,0,.55,1]):
   h=(-.14*abs(g)**1.4+fold*max(0,1-abs(g))*.08)*w
   shade=(.85,.94,1.06,1.06,.92)[j]
   row.append(leafbatch.vertex(centerp+sx*(w*g*(1+(.105 if g>0 else 0)*sin(phase+t*4)))+uz*h,mult(c,shade)))
  sections.append(row);vpoints.append(centerp+uz*(fold*.08*w+.00038))
 tip=leafbatch.vertex(center(1),mix(end,color('98a450'),.24))
 for j in range(4):
  leafbatch.face(begin,sections[0][j],sections[0][j+1])
  for k in range(len(sections)-1):leafbatch.face(sections[k][j],sections[k+1][j],sections[k+1][j+1],sections[k][j+1])
  leafbatch.face(sections[-1][j],tip,sections[-1][j+1])
 if length>.14 and R.random()<.74:
  tube(veins,vpoints,[.00066*(1-.87*i/(len(vpoints)-1)) for i in range(len(vpoints))],mix(start,end,.70),mult(end,.9),4)
def branch(z,a,L,r,extra=False):
 rad=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
 root=stem(z)+rad*(radius(z)*.58)
 bend=R.uniform(-.18,.19)
 pch=R.uniform(.28,.65)
 def path(t):return root+rad*(L*(t+.035*sin(pi*t)))+side*(bend*L*t*t)+Vector((0,0,L*(pch*t+.13*sin(pi*t)-.13*t*t)))
 ts=[0,.14,.28,.43,.57,.71,.82,.91,1]
 tube(wood,[path(t) for t in ts],[r*(1-t)**.84+.00064 for t in ts],color('647b38'),color('879c49'),7)
 for k,t0 in enumerate([.32,.47,.62,.77,.885]):
  P=path(t0)
  flip=1 if k%2==0 else -1
  twigangle=a+flip*R.uniform(.49,1.07)+bend*.6
  fl=R.uniform(.14,.32)*(L/.78)**.53*(1-.27*t0)
  tv=Vector((cos(twigangle),sin(twigangle),0))
  vz=R.uniform(.16,.54)
  def twig(s):return P+tv*(fl*s)+Vector((0,0,fl*(vz*s-.21*s*s)))
  tube(wood,[twig(q) for q in [0,.27,.5,.77,1]],[.0026,.0021,.00145,.001,.00045],color('6a863b'),color('819747'),6)
  for ll,q in enumerate([.23,.42,.61,.79,.96]):
   sg=(1 if ll%2==0 else -1)*flip
   la=twigangle+sg*R.uniform(.47,1.02) if q<.9 else twigangle+R.uniform(-.29,.29)
   length=R.uniform(.115,.204)*(L/.78)**.19*(.94 if q>.90 else 1)
   pitch=R.uniform(-.31,.53)+(.17 if t0>.8 else .04)
   blade(twig(q),la,pitch,length,length*R.uniform(.125,.196),R.uniform(.3,1),R.uniform(0,A))
  if not extra and k in (1,3):
   blade(P,a-flip*R.uniform(.44,.77),R.uniform(-.22,.21),R.uniform(.13,.20),R.uniform(.020,.031),.85,R.uniform(0,A))
 for i,t in enumerate([.92,.972,1]):
  ll=R.uniform(.103,.16)*(L/.78)**.18
  blade(path(t),a+(-1 if i==1 else 1)*R.uniform(.18,.83),R.uniform(-.04,.48),ll,ll*.17,.8,R.uniform(0,A))
for i,(z,L) in enumerate([(1.735,.44),(2.063,.66),(2.402,.83),(2.733,.94),(3.051,.82),(3.342,.68),(3.600,.52),(3.824,.40),(4.015,.28)]):
 ang=i*2.417+.68+R.uniform(-.28,.25)
 branch(z,ang,L,.0082-.00053*i)
 if i in (1,2,3,4,5,6,7):branch(z+.022,ang+R.uniform(1.30,1.93),L*.59,.0055-.0003*i,True)
# Two young apical shoots follow the thin stem, not a separate culm.
for i in range(7):
 z=3.94+.039*i
 blade(stem(z),(i*2.3)+.5,R.uniform(.69,1.16),R.uniform(.095,.157),R.uniform(.015,.023),.75,R.uniform(0,A))
out=[trunk.build('01 • Thân tre và mắt đốt',mat('Tre xanh · thân','77984a',.58)),
     wood.build('02 • Cành, nhánh và cuống',mat('Tre xanh · cành','788a44',.80)),
     leafbatch.build('03 • Phiến lá tre',mat('Tre xanh · lá','729249',.80,True)),
     veins.build('04 • Gân chính của lá',mat('Tre xanh · gân lá','829e4e',.83,True))]
assert count>200
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=6.8;r.view_location=(.02,0,2.08);r.view_rotation=Quaternion((.716,.696,.04,.04)).normalized();r.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'cay-tre.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'cay-tre.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in out for v in o.data.vertices]
guide={'segments':len(nodes),'leaves':count,'triangles':sum(len(f.vertices)-2 for o in out for f in o.data.polygons),'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3)}
(D/'asset.json').write_text(json.dumps(guide,ensure_ascii=False))
print('TRE:',guide)
# Neutral studio with transparent world and no ground shadow.
if '--preview' in sys.argv:
 s.render.engine='CYCLES';s.cycles.samples=20;s.view_settings.exposure=-.20;s.cycles.use_denoising=False;s.render.film_transparent=True
 s.render.resolution_x=1100;s.render.resolution_y=1330;s.render.resolution_percentage=100
 s.world=bpy.data.worlds.new('Ánh sáng dịu');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.78,.83,.9,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.63
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for loc,power,size,col in [((-4,-5,7),800,5,(1,.94,.78)),((4,-2,4),355,4,(.80,.91,1)),((2,4,6),410,3,(1,.96,.79))]:
  bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.data.energy=power;a.data.shape='DISK';a.data.size=size;a.data.color=col;aim(a,(0,0,2.30))
 for j,(loc,tar,scale) in enumerate([((3,-10,3.8),(.02,0,2.14),4.53),((10,2,4),(.01,0,2.14),4.74),((2,-9,3.3),(.02,0,2.98),2.86)]):
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c;s.render.filepath=str(D/f'tre-goc-{j+1}.png');bpy.ops.render.render(write_still=True)
