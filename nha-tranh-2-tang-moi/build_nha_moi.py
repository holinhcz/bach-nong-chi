import bpy, math, random, os
from mathutils import Vector
from pathlib import Path
RNG=random.Random(20261204)
OUT=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
# V6-inspired pipeline: batched meshes, vertex colour variation, rough packed textures.
def material(name, rough=.94):
 m=bpy.data.materials.new(name);m.diffuse_color=(.48,.35,.20,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.12
 a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='SurfaceColor';m.node_tree.links.new(a.outputs['Color'],p.inputs['Base Color'])
 return m
class Batch:
 def __init__(self): self.v=[];self.f=[];self.c=[]
 def vert(self,p,c): self.v.append(tuple(p));self.c.append((*c,1));return len(self.v)-1
 def face(self,*q): self.f.append(q)
 def build(self,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata(self.v,[],self.f);me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
  ca=me.color_attributes.new(name='SurfaceColor',type='BYTE_COLOR',domain='POINT');ca.data.foreach_set('color',[v for c in self.c for v in c])
  for p in me.polygons:p.use_smooth=True
  return ob
def C(h):
 return tuple((int(h[i:i+2],16)/255/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in (0,2,4))
def shade(c,k):return tuple(max(0,min(1,x*k)) for x in c)
bam=[C(x) for x in ['987b52','b18f60','9d8056','c09c68','8c704b','ad8c5d']]
wood=[C(x) for x in ['79583b','916c48','a17b52','866343','aa855c']]
straw=[C(x) for x in ['92764a','a98a57','b39461','806844','c09b62','9c8050']]
woven=[C(x) for x in ['a58a63','b49a70','9a805d','bda47c','8d7555']]
M={k:material(k) for k in ['Bamboo','Timber','Woven','Thatch','Stone']}
B=Batch();W=Batch();T=Batch();Roof=Batch();D=Batch()
def box(b,center,size,col):
 x,y,z=center; sx,sy,sz=[q/2 for q in size]
 pts=[(x-sx,y-sy,z-sz),(x+sx,y-sy,z-sz),(x+sx,y+sy,z-sz),(x-sx,y+sy,z-sz),(x-sx,y-sy,z+sz),(x+sx,y-sy,z+sz),(x+sx,y+sy,z+sz),(x-sx,y+sy,z+sz)]
 ids=[b.vert(p,shade(col,k)) for p,k in zip(pts,[.86,.9,.88,.84,1.03,1.06,1.04,1])]
 for f in [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]:b.face(*(ids[i] for i in f))
def rod(b,a,z,r,col=None,nodes=True):
 a=Vector(a);z=Vector(z);d=z-a;L=d.length
 if L<.001:return
 axis=d.normalized();u=axis.cross(Vector((0,0,1)) if abs(axis.z)<.9 else Vector((1,0,0))).normalized();v=axis.cross(u)
 col=col or RNG.choice(bam);rows=[]
 marks=[0,L]
 if nodes:
  x=RNG.uniform(.2,.4)
  while x<L-.08:marks.extend([x-.012,x,x+.014]);x+=RNG.uniform(.32,.48)
 marks=sorted(set(max(0,min(L,x)) for x in marks))
 for i,t in enumerate(marks):
  bulge=1.07 if i%3==1 else 1
  row=[]
  for j in range(10):
   q=math.tau*j/10;cc=shade(col,.91+.10*math.cos(q*3+.5)+.035*math.sin(q*7))
   row.append(b.vert(a+axis*t+(u*math.cos(q)+v*math.sin(q))*r*bulge,cc))
  rows.append(row)
 for i in range(len(rows)-1):
  for j in range(10):k=(j+1)%10;b.face(rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j])
 b.face(*rows[0][::-1]);b.face(*rows[-1])
def plank(a,z,w,h,col):
 a=Vector(a);z=Vector(z);d=(z-a).normalized();u=d.cross(Vector((0,0,1)))
 if u.length<.01:u=Vector((1,0,0))
 u.normalize();v=d.cross(u).normalized()
 rows=[]
 for p in [a,z]:rows.append([T.vert(p+u*x+v*y,shade(col,k)) for x,y,k in [(-w/2,-h/2,.82),(w/2,-h/2,.9),(w/2,h/2,1.07),(-w/2,h/2,1)]])
 for i in range(4):j=(i+1)%4;T.face(rows[0][i],rows[0][j],rows[1][j],rows[1][i])
 T.face(*rows[0][::-1]);T.face(*rows[1])
# Raised masonry footings and ground-storey bamboo frame.
for x in [-2.7,0,2.7]:
 for y in [-2.05,2.05]:
  box(D,(x,y,.12),(.48,.46,.24),C('817766'))
  rod(B,(x,y,.22),(x,y,3.02),RNG.uniform(.105,.13))
  rod(B,(x,y,3.02),(x,y,5.35),.105)
  for h in [.42,2.84,3.12,5.18]:rod(B,(x,y,h-.025),(x,y,h+.025),.125,nodes=False,col=C('725638'))
# Floor joists, deck boards and continuous upper floor fascia.
for z in [.32,3.02]:
 for y in [-2.15,2.15]:rod(B,(-2.85,y,z),(2.85,y,z),.10)
 for x in [-2.8,2.8]:rod(B,(x,-2.15,z),(x,2.15,z),.10)
 for x in [-2.45+i*.38 for i in range(14)]:rod(B,(x,-2.12,z),(x,2.12,z),.047,nodes=False)
 for i in range(38):
  x=-2.8+i*.15
  box(T,(x,0,z+.015),(.135,4.26,.075),RNG.choice(wood))
# Upper storey walls set back, with a broad open front gallery.
# Woven wall panels are made from individual over-under strips.
def woven_panel(origin,axis,width,height,zbase):
 o=Vector(origin);u=Vector(axis);normal=Vector((u.y,-u.x,0))
 box(W,o+u*width/2+Vector((0,0,zbase+height/2)),(width,.055,height),C('90734d'))
 count=max(8,int(width/.095))
 for i in range(count):
  x=(i+.5)*width/count;col=RNG.choice(woven)
  for j in range(max(5,int(height/.09))):
   z=zbase+(j+.5)*height/max(5,int(height/.09))
   off=.018 if (i+j)%2 else -.018
   p=o+u*x+Vector((0,0,z))+normal*off
   rod(W,p-normal*.012,p+normal*.012,.018,nodes=False,col=col)
 for j in range(max(5,int(height/.09))):
  z=zbase+(j+.5)*height/max(5,int(height/.09))
  rod(W,o+Vector((0,0,z)),o+u*width+Vector((0,0,z)),.014,nodes=False,col=RNG.choice(woven))
# Rear and side woven panels on both floors, split facade around large doors.
for z,h in [(.45,2.35),(3.18,2.0)]:
 woven_panel((-2.62,2.02,0),(1,0,0),5.24,h,z)
 woven_panel((-2.62,-2.02,0),(0,1,0),4.04,h,z)
 woven_panel((2.62,-2.02,0),(0,1,0),4.04,h,z)
# front lower wall, central doorway, windows either side
woven_panel((-2.62,-2.02,0),(1,0,0),1.45,2.35,.45)
woven_panel((1.17,-2.02,0),(1,0,0),1.45,2.35,.45)
woven_panel((-1.17,-2.02,0),(1,0,0),2.34,1.28,.45)
# Upper facade: two enclosed wings and an airy central balcony.
woven_panel((-2.62,-2.02,0),(1,0,0),1.38,2.0,3.18)
woven_panel((1.24,-2.02,0),(1,0,0),1.38,2.0,3.18)
# Door frames and hand-built plank leaves.
for x in [-.60,.60]:
 rod(B,(x,-2.13, .48),(x,-2.13,2.68),.055,nodes=False)
 for z in [.50,2.65]:rod(B,(x-.58,-2.13,z),(x+.58,-2.13,z),.055,nodes=False)
 box(T,(x*.5,-2.16,1.57),(.55,.055,1.95),RNG.choice(wood))
 for k in range(8):box(T,(x*.5-.23+k*.066,-2.20,1.57),(.042,.035,1.82),RNG.choice(wood))
# Upper room doors, shutters and gallery balustrade.
for x in [-2.62,2.62]:
 rod(B,(x,-2.08,3.17),(x,-2.08,5.18),.067)
for z in [3.35,4.98]:
 rod(B,(-2.62,-2.08,z),(2.62,-2.08,z),.065)
# open gallery railing with turned bamboo balusters
for y in [-2.05,-.95,.15]:
 rod(B,(-2.70,y,3.18),(2.70,y,3.18),.075)
for z in [3.68,4.20]:
 rod(B,(-2.70,-2.06,z),(2.70,-2.06,z),.045)
for i in range(23):
 x=-2.65+i*.24
 rod(B,(x,-2.06,3.20),(x,-2.06,4.18),.027)
# side railings and bamboo stair on right side.
for y in [-1.9,1.95]:
 rod(B,(2.78,y,3.2),(2.78,y,4.12),.045)
for i in range(16):
 y=-1.85+i*.24
 rod(B,(2.78,y,3.2),(2.78,y,4.12),.025)
# external stair climbs along right wall to a small side landing
for x in [2.92,4.12]:
 plank((x,-1.85,.30),(x,1.78,3.17),.105,.11,RNG.choice(wood))
for i in range(15):
 t=(i+1)/15;y=-1.85+3.63*t;z=.38+2.68*t
 box(T,(3.52,y,z),(1.22,.28,.10),RNG.choice(wood))
# roof gable frame, two broad pitched planes with hand-laid thatch.
ridge=5.82; eave=5.05; half=3.55; front=-2.48; back=2.48
for x in [-2.9,-1.45,0,1.45,2.9]:
 rod(B,(x,0,ridge),(x,front,eave),.065)
 rod(B,(x,0,ridge),(x,back,eave),.065)
for y in [front,back]:
 rod(B,(-3.05,y,eave),(3.05,y,eave),.08)
# roof substrate as two triangulated planes with subtly uneven edges
for side in [-1,1]:
 rows=[]
 for j in range(22):
  t=j/21;row=[]
  for i in range(42):
   x=-3.12+6.24*i/41
   y=side*(.04+t*half)
   z=ridge-(ridge-eave)*t+.025*math.sin(x*4+t*13)+.012*math.sin(x*17+t*8)
   row.append(Roof.vert((x,y,z),shade(C('9b815a'),.88+.12*math.sin(x*3+t*7))))
  rows.append(row)
 for j in range(21):
  for i in range(41):Roof.face(rows[j][i],rows[j+1][i],rows[j+1][i+1],rows[j][i+1])
 # thousands of tapered, overlapping straw locks follow the slope
 for row in range(8):
  t0=row/8
  for i in range(145):
   x=-3.12+6.24*i/144+RNG.uniform(-.025,.025)
   t=min(.99,t0+RNG.uniform(-.018,.025));length=RNG.uniform(.20,.43)
   pts=[]
   for k in range(5):
    q=k/4;tt=min(1,t+length*q/half)
    xx=x+RNG.uniform(-.008,.008)*q
    yy=side*(.04+tt*half)
    zz=ridge-(ridge-eave)*tt+.035+.035*math.sin(math.pi*q)+.018*math.sin(x*9+q*5)
    pts.append((xx,yy,zz))
   col=RNG.choice(straw);wid=RNG.uniform(.018,.045);ids=[]
   for px,py,pz in pts:
    ids.append([Roof.vert((px-wid,py,pz),shade(col,.92)),Roof.vert((px,py,pz+.012),shade(col,1.08)),Roof.vert((px+wid,py,pz),shade(col,.88))])
   for k in range(4):
    for j in range(2):Roof.face(ids[k][j],ids[k+1][j],ids[k+1][j+1],ids[k][j+1])
# Thick ridge cap bundles and woven tie cords.
for i in range(100):
 x=-3.15+i*6.3/99
 for side in [-1,1]:
  rod(D,(x,side*.02,5.86),(x,side*.19,5.81),.022,nodes=False,col=RNG.choice(straw))
# Decorative bamboo ties at every major post and roof beam intersection.
for x in [-2.7,0,2.7]:
 for y in [-2.05,2.05]:
  for z in [2.8,5.12]:
   rod(D,(x-.12,y,z-.035),(x+.12,y,z+.035),.018,nodes=False,col=C('59442e'))
# Merge all component batches into exportable meshes.
objects=[]
for batch,name,matname in [(B,'Khung tre V6 style','Bamboo'),(W,'Phên tre đan thủ công','Woven'),(T,'Sàn cửa và cầu thang gỗ','Timber'),(R,'Mái tranh nhiều lớp','Thatch'),(D,'Nút buộc và chi tiết','Bamboo')]:
 if batch.v: objects.append(batch.build(name,M[matname]))
# Texture images packed into the GLB material, with subtle non-repeating grain.
for ob in objects:
 me=ob.data;uv=me.uv_layers.new(name='SurfaceGrain')
 for poly in me.polygons:
  for li in poly.loop_indices:
   p=me.vertices[me.loops[li].vertex_index].co;uv.data[li].uv=(p.x*.31+p.y*.08,p.z*.29+p.y*.04)
 tex=bpy.data.images.new('Sợi tre và xơ rơm · '+ob.name,width=256,height=256,alpha=False)
 pixels=[]
 for y in range(256):
  for x in range(256):
   n=.84+.08*math.sin(x*.27+math.sin(y*.09)*3)+.045*math.sin(x*.83+y*.17)+RNG.random()*.045
   pixels.extend([n,n,n,1])
 tex.pixels.foreach_set(pixels);tex.pack()
 mat=ob.data.materials[0];nodes=mat.node_tree.nodes;links=mat.node_tree.links
 img=nodes.new('ShaderNodeTexImage');img.image=tex;img.extension='REPEAT'
 uvn=nodes.new('ShaderNodeUVMap');uvn.uv_map='SurfaceGrain';links.new(uvn.outputs[0],img.inputs['Vector'])
 vc=next(n for n in nodes if n.type=='VERTEX_COLOR')
 mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1
 links.new(vc.outputs['Color'],mix.inputs[1]);links.new(img.outputs['Color'],mix.inputs[2])
 links.new(mix.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
bpy.ops.object.select_all(action='DESELECT')
for ob in objects:ob.select_set(True)
bpy.context.view_layer.objects.active=objects[0]
bpy.ops.export_scene.gltf(filepath=str(OUT/'nha-tranh-hai-tang-moi.glb'),export_format='GLB',use_selection=True,export_apply=True,export_vertex_color='ACTIVE')
print('EXPORTED',OUT/'nha-tranh-hai-tang-moi.glb','objects',len(objects))

# Rebuild trigger: generate the independent new V6-quality model.
