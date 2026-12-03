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
# Each culm begins inside the same compact ground footprint.
# Height, thickness, lean and foliage vary, rather than arraying the same tree.
H=4.5
base=Vector((0,0,0))
lean=Vector((0,0,0))
twist=0.
thick=.041
tint=1.
def stem(z):
 h=max(0,z/H)
 return base+lean*(.33*h+.67*h**2.13)+Vector((.037*sin(h*4.6+twist)*h,.054*sin(h*3.7+twist)*h,z))
def radius(z):
 h=max(0,min(1,z/H))
 return thick*(1-.59*h**1.28)-thick*.34*max(0,(h-.875)/.125)**1.45
def build_culm(offsets):
 ring=[(0,1.038,'main'),(.022,1.02,'main')]
 for i,z in enumerate(offsets):
  a=.012*(1.-.39*z/H)
  for offset,sc,tag in [(-2.0,1,'main'),(-.67,1.013,'lip'),(-.25,1.083,'ring'),(.24,1.078,'ring'),(.45,1.02,'line'),(1.43,1,'main')]:
   ring.append((z+a*offset,sc,tag))
  if i+1<len(offsets):ring.append(((z+offsets[i+1])*.5,.978,'main'))
 ring += [(H*.985,.91,'main'),(H,.38,'main')]
 ring.sort()
 rows=[];sides=14
 for z,amp,k in ring:
  c=stem(z);row=[]
  axis=(stem(z+.002)-stem(z-.002)).normalized()
  bx=Vector((1,0,0));bx=(bx-axis*bx.dot(axis)).normalized();by=axis.cross(bx)
  for i in range(sides):
   a=A*i/sides;rr=max(.002,radius(z))*amp*(1+.017*sin(a*3+z*2))
   t=.42+.25*cos(a+.6+twist)+.09*sin(a*4+z*.8)+.105*sin(z*2.8)
   col=mix(dark,thanh,min(1,max(.24,t+.34)));col=mix(col,yellow,max(0,t-.38)*.57)
   if k=='ring':col=mix(col,joint,.61)
   if k=='line':col=mix(col,dark,.59)
   if k=='lip':col=mix(col,scar,.23)
   row.append(trunk.vertex(c+rr*(bx*cos(a)+by*sin(a)),mult(col,tint)))
  rows.append(row)
 for j in range(len(rows)-1):
  for k in range(sides):
   l=(k+1)%sides;trunk.face(rows[j][k],rows[j][l],rows[j+1][l],rows[j+1][k])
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
 for t in [.17,.29,.45,.62,.79,.94]:
  f=((t-t0)/(1-t0))**.75*(1-(t-t0)/(1-t0))**1.27*3.87
  w=width*.54*f
  twist=.35*(t-.25)*sin(phase)
  sx=side*cos(twist)+up*sin(twist);uz=along.cross(sx)
  centerp=center(t)
  c=mix(start,end,.33+.46*t+.07*sin(t*7+phase))
  row=[]
  for j,g in enumerate([-1,0,1]):
   h=(-.14*abs(g)**1.4+fold*max(0,1-abs(g))*.08)*w
   shade=(.86,1.09,.96)[j]
   row.append(leafbatch.vertex(centerp+sx*(w*g*(1+(.105 if g>0 else 0)*sin(phase+t*4)))+uz*h,mult(c,shade)))
  sections.append(row);vpoints.append(centerp+uz*(fold*.08*w+.00038))
 tip=leafbatch.vertex(center(1),mix(end,color('98a450'),.24))
 for j in range(2):
  leafbatch.face(begin,sections[0][j],sections[0][j+1])
  for k in range(len(sections)-1):leafbatch.face(sections[k][j],sections[k+1][j],sections[k+1][j+1],sections[k][j+1])
  leafbatch.face(sections[-1][j],tip,sections[-1][j+1])
 if length>.17 and R.random()<.22:
  tube(veins,vpoints,[.00066*(1-.87*i/(len(vpoints)-1)) for i in range(len(vpoints))],mix(start,end,.70),mult(end,.9),4)
def branch(z,a,L,r,extra=False):
 rad=Vector((cos(a),sin(a),0));side=Vector((-sin(a),cos(a),0))
 root=stem(z)+rad*(radius(z)*.58)
 bend=R.uniform(-.18,.19)
 pch=R.uniform(.28,.65)
 def path(t):return root+rad*(L*(t+.035*sin(pi*t)))+side*(bend*L*t*t)+Vector((0,0,L*(pch*t+.13*sin(pi*t)-.13*t*t)))
 ts=[0,.14,.28,.43,.57,.71,.82,.91,1]
 tube(wood,[path(t) for t in ts],[r*(1-t)**.84+.00064 for t in ts],color('647b38'),color('879c49'),7)
 for k,t0 in enumerate([.32,.50,.67,.843]):
  P=path(t0)
  flip=1 if k%2==0 else -1
  twigangle=a+flip*R.uniform(.49,1.07)+bend*.6
  fl=R.uniform(.14,.32)*(L/.78)**.53*(1-.27*t0)
  tv=Vector((cos(twigangle),sin(twigangle),0))
  vz=R.uniform(.16,.54)
  def twig(s):return P+tv*(fl*s)+Vector((0,0,fl*(vz*s-.21*s*s)))
  tube(wood,[twig(q) for q in [0,.27,.5,.77,1]],[.0026,.0021,.00145,.001,.00045],color('6a863b'),color('819747'),6)
  for ll,q in enumerate([.27,.51,.74,.96]):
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
culms=[
 # xy in metres, height, full lean, mature diameter bias, colour brightness
 ((-.062,.035),4.57,(-.19,.26),.042,.91),
 ((.101,-.105),4.18,(.57,-.27),.044,1.06),
 ((-.160,-.086),3.93,(-.54,-.19),.037,1.00),
 ((.138,.128),4.02,(.38,.44),.036,.84),
 ((-.128,.162),3.48,(-.34,.52),.032,.96),
 ((.023,-.218),3.15,(.05,-.56),.034,1.21),
 ((.240,.003),2.48,(.47,-.02),.028,1.16),
]
segment_counts=[]
for i,(xy,H,le,d,tint) in enumerate(culms):
 base=Vector((*xy,0));lean=Vector((*le,0));twist=R.uniform(0,A);thick=d
 fwd=atan2(le[1],le[0]);m=14 if H>3.7 else 12 if H>3 else 10
 spacing=[.63+.41*sin(pi*(k+.6)/(m+.1))+R.uniform(-.082,.082) for k in range(m)]
 offs=[.064]
 for r in spacing:offs.append(offs[-1]+(H*.952-.064)*r/sum(spacing))
 build_culm(offs);segment_counts.append(len(offs))
 # Spread the outer foliage direction with a few interior sprays to remove
 # large holes. Lower young shoots add a second canopy height.
 jj=[int(m*u+.5) for u in ([.52,.65,.76,.88,.98] if i!=6 else [.48,.64,.8,.95])]
 for j,k in enumerate(jj):
  z=offs[k]+R.uniform(.002,.019)
  angle=fwd+[.08,1.12,-.99,.69,-.41][j]+R.uniform(-.47,.47)
  l=(.49+.23*sin(pi*(j+.36)/len(jj)))*(H/4.4)**.39*R.uniform(.79,1.21)
  if j==0 and i in (0,2):l*=.73
  if j==len(jj)-1:l*=.49
  branch(z,angle,l,(.0044+.0013*(H/4.5))*(1-j*.099),extra=False)
  if j in (1,3) and i in (0,2,5):
   branch(z+.012,angle+R.choice([-1,1])*R.uniform(1.58,2.56),l*.61,.0037,extra=True)
 if i in (0,1,2,3,4):
  # Small upper fans overlap across culms so the crown reads as one clump.
  branch(offs[-2]+.014,fwd+R.choice([-1,1])*R.uniform(.76,1.82),R.uniform(.31,.46),.0035,True)
  branch(offs[-4]+.012,fwd+R.choice([-1,1])*R.uniform(1.53,2.38),R.uniform(.47,.64),.0044,True)
 if i in (1,2,4,5):
  branch(offs[int(m*.66)]+.018,fwd+R.choice([-1,1])*R.uniform(1.70,2.61),R.uniform(.41,.60),.0045,True)
 for k in range(4):
  z=H*(.954+.014*k)
  blade(stem(z),fwd+k*1.84,R.uniform(.57,1.13),R.uniform(.078,.139),R.uniform(.014,.021),.81,R.uniform(0,A))
out=[trunk.build('01 • Thân tre và mắt đốt',mat('Tre xanh · thân','77984a',.58)),
     wood.build('02 • Cành, nhánh và cuống',mat('Tre xanh · cành','788a44',.80)),
     leafbatch.build('03 • Phiến lá tre',mat('Tre xanh · lá','729249',.80,True)),
     veins.build('04 • Gân chính của lá',mat('Tre xanh · gân lá','829e4e',.83,True))]
assert count>550
for o in out:o.select_set(True)
bpy.context.view_layer.objects.active=out[0]
s=bpy.context.scene;s.unit_settings.system='METRIC'
for sc in bpy.data.screens:
 for area in sc.areas:
  if area.type=='VIEW_3D':
   r=area.spaces.active.region_3d;r.view_distance=7.5;r.view_location=(.02,0,2.24);r.view_rotation=Quaternion((.716,.696,.04,.04)).normalized();r.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(D/'bui-tre.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(D/'bui-tre.glb'),export_format='GLB',use_selection=True,export_apply=True)
pts=[v.co for o in out for v in o.data.vertices]
guide={'culms':len(culms),'segments':sum(segment_counts),'leaves':count,'triangles':sum(len(f.vertices)-2 for o in out for f in o.data.polygons),'height':round(max(p.z for p in pts),3),'width':round(max(p.x for p in pts)-min(p.x for p in pts),3)}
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
 for j,(loc,tar,scale) in enumerate([((4.3,-10,3.9),(.02,0,2.34),5.14),((10,2,4),(.01,0,2.34),5.14),((3,-10,3.3),(.02,0,1.13),2.67)]):
  bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=scale;aim(c,tar);s.camera=c;s.render.filepath=str(D/f'bui-tre-goc-{j+1}.png');bpy.ops.render.render(write_still=True)
