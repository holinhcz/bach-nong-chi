import bpy,sys,random,math,pathlib
from mathutils import Vector
from math import cos,sin,pi
out=pathlib.Path(sys.argv[sys.argv.index('--')+1])
R=random.Random(100532)
Z=Vector((0,0,1))
def v(x,y,z=0):return Vector((x,y,z))
def xy(a):return v(cos(a),sin(a))
def sr(c):return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def blend(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def tone(h,d,k):return blend(sr(h),sr(d),k)
class Mesh:
 def __init__(self):self.verts=[];self.faces=[];self.color=[]
 def grid(self,rows,col,closed=False):
  i=len(self.verts);n=len(rows[0]);self.verts.extend(p for row in rows for p in row);self.color.extend(c for row in col for c in row)
  for y in range(len(rows)-1):
   for x in range(n if closed else n-1):
    z=(x+1)%n;k=i+y*n;self.faces.append((k+x,k+z,k+n+z,k+n+x))
  if closed:self.faces.extend((tuple(i+j for j in reversed(range(n))),tuple(i+(len(rows)-1)*n+j for j in range(n))))
 def tube(self,ps,rs,cs,n=6):
  rows=[];colors=[]
  for i,p in enumerate(ps):
   d=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized();u=d.cross(v(.1,.2,.97))
   if u.length<.03:u=d.cross(v(1,0,0))
   u.normalize();a=d.cross(u)
   rows.append([p+(u*cos(k*2*pi/n)+a*sin(k*2*pi/n))*rs[i] for k in range(n)])
   colors.append([blend(cs[i],(.29,.19,.11),.10*(1+cos(k*2*pi/n))) for k in range(n)])
  self.grid(rows,colors,True)
 def emit(self,name,rough=.8):
  m=bpy.data.meshes.new(name);m.from_pydata(self.verts,[],self.faces);m.update()
  ob=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(ob)
  vc=m.color_attributes.new(name='Pigment',type='BYTE_COLOR',domain='POINT')
  for i,c in enumerate(self.color):vc.data[i].color_srgb=(*c,1)
  m.color_attributes.active_color=vc
  mat=bpy.data.materials.new(name);mat.use_nodes=True
  nodes=mat.node_tree.nodes;node=nodes.new('ShaderNodeVertexColor');node.layer_name='Pigment';p=nodes.get('Principled BSDF')
  p.inputs['Roughness'].default_value=rough;mat.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
  m.materials.append(mat)
  for f in m.polygons:f.use_smooth=True
stem,leaves,bloom=Mesh(),Mesh(),Mesh()
def rod(p,q,r,h='758c49',bend=0):
 m=p.lerp(q,.52)+Z*bend
 stem.tube([p,m,q],[r,r*.81,r*.47],[sr(h),tone(h,'aab66a',.12),tone(h,'b0a370',.29)],5)
def foil(p,a,length,w,tilt,hue):
 d=xy(a);side=xy(a+pi/2);rows=[];colors=[]
 for i,t in enumerate((0,.15,.34,.56,.76,.91,1)):
  spread=w*(sin(t*pi)**.60 if 0<t<1 else .014)
  center=p+d*length*t+Z*(tilt*t-.07*length*t*t)
  row=[];cl=[]
  for u in (-1,0,1):
   row.append(center+side*(u*spread)+Z*(.34*spread*(1-u*u)+u*.11*spread*t))
   base=tone('477344','7d9649',hue+.10*t)
   cl.append(blend(base,sr('a5b478'),(.13 if u==0 else .026)+.05*(i%3==0)*(1-abs(u)*.4)))
  rows.append(row);colors.append(cl)
 leaves.grid(rows,colors)
def leaf(p,a,L,phase):
 dr=xy(a);center=p+dr*L*.27+Z*.028
 rod(p,center,.0019,'728741',.007)
 for i,da in enumerate((-.57,-.22,.30,.65)):
  ro=xy(a+da+phase);ln=L*(.77 if i in (0,3) else 1.)*R.uniform(.90,1.08);tip=center+ro*ln+Z*R.uniform(-.016,.023)
  rod(center,tip,.00092,'739454',.005)
  pairs=R.randint(8,12)
  for k in range(pairs):
   t=.10+k*.83/pairs;q=center.lerp(tip,t)+Z*.005*sin(t*pi)
   for sign in (-1,1):
    ln2=L*R.uniform(.108,.143)*(1-.29*t)
    foil(q,a+da+phase+sign*(1.1-.19*t),ln2,ln2*R.uniform(.24,.29),R.uniform(-.002,.007),R.uniform(.12,.75))
def head(p,size,phase):
 c0=sr('bb639f');c1=sr('eeb4dc');c2=sr('f7deec')
 for j in range(116):
  z=1-1.77*((j+.5)/116);a=j*2.39996+phase
  d=v(cos(a)*math.sqrt(1-z*z),sin(a)*math.sqrt(1-z*z),z)
  q=p+d*size*.085;m=p+d*size*.65;r=p+d*size*R.uniform(.84,1.07)
  tint=blend(c1,c2,R.uniform(.19,.68))
  bloom.tube([q,m,r],[size*.048,size*.033,size*.026],[c0,blend(c0,c1,.59),tint],4)
  bloom.tube([r,r+d*size*.08],[size*.044,size*.024],[tint,blend(tint,sr('fff1e8'),.22)],4)
for i in range(10):
 a=i*2.39996+R.uniform(-.28,.28);d=xy(a);p=d*R.uniform(.0,.048)+Z*.009
 reach=R.uniform(.22,.40);h=R.uniform(.105,.23)
 points=[p+(d*reach*t**1.04)+Z*(h*t**1.36)+xy(a+pi/2)*(.03*t*t*sin(i+1)) for t in (0,.20,.40,.60,.80,1.)]
 stem.tube(points,[.0031,.0028,.00245,.0020,.00167,.0011],[tone('826845','617b3c',k/6) for k in range(6)])
 for j in range(2,6):
  p=points[j]
  leaf(p,a+(-1 if j%2 else 1)*R.uniform(.61,1.32),R.uniform(.080,.129),R.uniform(-.13,.13))
  if j!=5:
   q=p-xy(a-.75)*.006+Z*.004;rod(p,q,.00103,'9e7b50')
 if i in (0,1,2,4,5,7,9):
  p=points[4];q=p+xy(a+R.uniform(-.9,.9))*R.uniform(.024,.064)+Z*R.uniform(.054,.093)
  rod(p,q,.0018,'7d8446',.012);head(q,R.uniform(.020,.029),a)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.unit_settings.system='METRIC'
stem.emit('Thân bò và cuống');leaves.emit('Lá kép hai lần');bloom.emit('Cụm hoa hồng',.69)
bpy.context.preferences.filepaths.save_version=0
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  a.spaces.active.shading.color_type='VERTEX';a.spaces.active.region_3d.view_distance=1.6;a.spaces.active.region_3d.view_location=(0,0,.15)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'trinh-nu.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/'trinh-nu.glb'),export_format='GLB')
