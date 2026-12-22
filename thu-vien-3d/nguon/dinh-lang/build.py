"""Blender 4.3. Unpack the supplied Blend's textures to //textures or set TEX."""
import bpy,bmesh,os,random
from math import *
from mathutils import Vector
from pathlib import Path
out=Path(__file__).resolve().parents[2]/'tep'
tex=Path(os.environ.get('TEX',out/'textures'))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
random.seed(31)
M={}
def mat(key,file,color,rough=.75,metal=0):
 m=M[key]=bpy.data.materials.new(key);m.use_nodes=True
 n=m.node_tree.nodes;link=m.node_tree.links.new;p=n.get('Principled BSDF')
 p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 p.inputs['Base Color'].default_value=(*color,1)
 if file:
  for i in range(2):
   t=n.new('ShaderNodeTexImage');t.location=(-760,300-430*i)
   t.image=bpy.data.images.load(str(tex/(file+('-n' if i else '')+'.jpg')),check_existing=True)
   if i:
    t.image.colorspace_settings.name='Non-Color'
    a=n.new('ShaderNodeNormalMap');a.inputs['Strength'].default_value=.42;a.location=(-390,-130)
    link(t.outputs[0],a.inputs['Color']);link(a.outputs[0],p.inputs['Normal'])
   else:
    a=n.new('ShaderNodeMixRGB');a.blend_type='MULTIPLY';a.inputs[0].default_value=1;a.inputs[2].default_value=(*color,1);a.location=(-390,300)
    link(t.outputs[0],a.inputs[1]);link(a.outputs[0],p.inputs['Base Color'])
mat('Lim','wood',(.49,.39,.33),.58);mat('Nau','wood',(.8,.67,.51))
mat('Da','grit',(.95,.95,.93));mat('Voi','lime',(.88,.86,.8))
mat('Son','wood',(.78,.119,.068),.46);mat('Dong','iron',(1,.67,.25),.35,.48)
mat('Da_trong','close-fired',(.68,.46,.24));mat('Chieu','reedmat',(.88,.78,.59))
mat('Gom','close-fired',(.78,.83,.78),.29);mat('Den',None,(.045,.025,.014))
mat('Vang',None,(.86,.48,.12),.33,.55)
for j,k in enumerate([.85,.95,1,.78,1.06]):
 mat('G'+str(j),'terracotta',(.39*k,.12*k,.058*k))
 mat('N'+str(j),'terracotta',(.27*k,.074*k,.04*k))
cache={}
def group(s):
 global col
 col=bpy.data.collections.new(s);sc.collection.children.link(col)
def put(name,pos,key,make,rot=(0,0,0)):
 if key not in cache:cache[key]=make()
 ob=bpy.data.objects.new(name,cache[key]);col.objects.link(ob);ob.location=pos;ob.rotation_euler=rot
 return ob
def mesh(v,f,m,bev=0,uv=None,idx=None):
 me=bpy.data.meshes.new(m[0] if isinstance(m,list) else m)
 me.from_pydata(v,[],f);me.update()
 for a in (m if isinstance(m,list) else [m]):me.materials.append(M[a])
 if bev:
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.bevel(bm,geom=list(bm.edges),offset=bev,segments=2,affect='EDGES')
  bm.to_mesh(me);bm.free()
 layer=me.uv_layers.new()
 size=[max(p[i] for p in v)-min(p[i] for p in v) for i in range(3)]
 for face in me.polygons:
  if idx:face.material_index=idx[face.index]
  axes=sorted(range(3),key=lambda i:abs(face.normal[i]))[:2];u,w=sorted(axes,key=lambda i:size[i])
  for li in face.loop_indices:
   j=me.loops[li].vertex_index;p=me.vertices[j].co
   layer.data[li].uv=uv(face,j) if uv else (p[u]/1.32+.32,p[w]/2.5+.17)
 return me
cube=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
def box(name,x,y,z,a,b,c,m='Lim',bev=.009,r=(0,0,0)):
 v=[(i*a/2,j*b/2,h*c/2) for h in (-1,1) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
 return put(name,(x,y,z),('B',a,b,c,m,bev),lambda:mesh(v,cube,m,bev),r)
def rod(name,A,B,w,h,m='Lim',bev=.007):
 a,b=Vector(A),Vector(B);p=(a+b)/2
 return box(name,*p,w,h,(b-a).length,m,bev,(b-a).to_track_quat('Z','Y').to_euler())
def turn(name,x,y,z,profile,m='Lim',r=(0,0,0),n=48):
 def build():
  v=[(rad*cos(tau*i/n),rad*sin(tau*i/n),h) for rad,h in profile for i in range(n)]
  f=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
  l=len(f);f.extend([list(reversed(range(n))),list(range(len(v)-n,len(v)))])
  def uv(face,j):
   if face.index>=l:return v[j][:2]
   return (1 if j%n==0 and face.index%n==n-1 else j%n/n,v[j][2]/2.1)
  me=mesh(v,f,m,uv=uv)
  for p in me.polygons:p.use_smooth=p.index<l and abs(p.normal.z)<.91
  return me
 return put(name,(x,y,z),('T',tuple(profile),m,n),build,r)
def cyl(name,x,y,z,rad,h,m='Lim',r=(0,0,0),n=40):
 return turn(name,x,y,z,[(rad,0),(rad,h)],m,r,n)
X=(0,pi/2,0);Y=(-pi/2,0,0)
group('01 · Tam cap va nen')
box('Nen',0,0,.211,12,9,.422,'Da')
for i in range(24):
 for s in [-1,1]:box('Ke da',-5.75+i*.5,4.49*s,.2,.498,.06,.40,'Da')
for i in range(18):
 for s in [-1,1]:box('Ke hoi',5.99*s,-4.25+i*.5,.2,.06,.498,.4,'Da')
for i in range(3):
 for j in range(6):box('Tam cap',-.0+(j-2.5)*.68,-5.375+.35*i,.075*(i+1),.678,.35,.15*(i+1),'Da',.014)
# Single linked row, with irregular UV offsets and five firing tones
def paving():
 v=[];f=[];idx=[]
 for i in range(40):
  f.extend([tuple(len(v)+a for a in face) for face in cube]);idx.extend([random.choices(range(5),[3,6,6,1,2])[0]]*6)
  v.extend([(i*.3-5.85+x*.148,y*.148,h) for h in [0,.03] for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
 return mesh(v,f,['G'+str(i) for i in range(5)],uv=lambda _,j:(v[j][0]*.88,v[j][1]+.23*(j//8)),idx=idx)
for j in range(30):put('Gach tau',(0,-4.35+j*.3,.42),('floor',j%6),paving,(0,0,pi*(j%2)))
group('02 · Tuong va cua thong gio')
box('Tuong hau',0,4.405,2.16,12,.19,3.42,'Voi')
for s in [-1,1]:
 x=s*5.91
 for z,h in [(1.0,1.1),(3.03,1.34)]:box('Hoi',x,1,z,.18,7,h,'Voi',0)
 for y,w in [(-2.075,.85),(1.0,3.7),(4.075,.85)]:box('Hoi',x,y,1.955,.18,w,.81,'Voi',0)
 for y in [-1.25,3.25]:
  for z in (1.55,2.36):box('Bau cua',x,y,z,.265,.96,.09)
  for a in [-1,1]:box('Khuon',x,y+a*.405,1.95,.22,.08,.80)
  for i in range(5):cyl('Song',x,y+.124*(i-2),1.57,.023,.77,'Nau',n=16)
 for y in [-2.45,4.35]:box('Tru hoi',x,y,2.05,.205,.15,3.2)
 box('Chan tuong',x,1,.63,.21,7,.35,'Da')
 box('Dau hoi',x,1,3.77,.245,7,.17)
 # triangle infill up to underside of roof
 v=[(a,y,z) for a in [-.083,.083] for y,z in [(-2.5,3.82),(4.5,3.82),(4.5,3.92),(0,6.52),(-2.5,5.07)]]
 put('Bit doc',(x,0,0),'gable',lambda:mesh(v,[(4,3,2,1,0),(5,6,7,8,9)]+[(i,(i+1)%5,(i+1)%5+5,i+5) for i in range(5)],'Voi'))
 for i in range(-3,7):
  y=i*.61;top=6.52-.58*abs(y)
  box('Do hoi',x,y,(top+3.83)/2,.204,.095,top-3.83)
 box('Chan doc',x,0,4.53,.235,4.92,.12)
 box('Nẹp hồi',x,-2.48,4.43,.232,.135,1.31)
 for side in [-1,1]:
  a,b=(-2.52,0) if side<0 else (0,4.48)
  rod('Vien hoi',(x,a,6.53-.58*abs(a)),(x,b,6.53-.58*abs(b)),.234,.135)
# Eave fascia and a restrained moulding cover the ends of the rafters.
for s in [-1,1]:
 box('Mai_Diem',0,s*5.13,3.57,12.93,.082,.167,'Lim')
 box('Mai_Chi go',0,s*5.165,3.507,12.97,.042,.039,'Nau')

group('03 · Bon vi go')
for x in [-5.56,-2.1,2.1,5.56]:
 for s in [-1,1]:
  for y,rad,H in [(4.09,.15,3.96),(1.58,.196,5.40)]:
   y*=s
   box('Tang vuong',x,y,.516,.55,.55,.132,'Da',.021)
   turn('Co tang',x,y,.58,[(.257,0),(.257,.035),(.23,.055),(.22,.106),(.215,.114)],'Da')
   turn('Cot cai' if rad>.16 else 'Cot quan',x,y,.694,[(rad*.94,0),(rad,.052),(rad*1.03,.52),(rad*.96,H-.694)])
   box('Dau cot',x,y,H-.12,.43,.42,.24)
   for a in [-1,1]:
    if abs(x+a*.85)<5.8:
     rod('Nach',(x,y,H-.79),(x+a*.82,y,H-.17),.128,.16,'Nau')
     cyl('Chot',x+a*.28,y-.085,H-.58,.018,.17,'Den',Y,16)
  rod('Ke',(x,s*1.45,5.52),(x,s*5.09,3.41),.215,.21)
  box('Cau dau',x,s*1.58,5.42,.32,.62,.21)
  rod('Chong',(x,s*1.56,5.49),(x,s*.45,6.10),.17,.18)
 box('Qua giang',x,0,4.08,.235,8.62,.25)
 box('Xa thuong',x,0,5.57,.25,3.77,.21)
 box('Ruong',x,0,6.01,.23,1.9,.18)
 for s in [-1,1]:box('Tru tron',x,s*.68,5.8,.18,.19,.3)
 box('Tru noc',x,0,6.23,.21,.22,.3)
for s in [-1,1]:
 for y,z in [(4.09,3.91),(1.58,5.35)]:
  box('Xa doc',0,s*y,z,11.7,.21,.23)
for i in range(-6,7):
 y=i*.79
 cyl('Mai_Hoanh',-6.4,y,6.416-.58*abs(y),.106,12.8,'Nau',X,24)
group('04 · Mai ngoi')
for s in [-1,1]:
 for i in range(43):rod('Mai_Rui',(-6.3+.3*i,0,6.59),(-6.3+.3*i,s*5.16,3.597),.076,.105,'Nau',.004)
 for i in range(31):
  y=.07+i*.164
  box('Mai_Me',0,s*y,6.67-.58*y,12.94,.046,.043,'Lim',.003,(-s*atan(.58),0,0))
def tiles():
 v=[];f=[];idx=[]
 for i in range(72):
  base=len(v);c=random.randrange(5)
  poly=[(-.089,-.04),(.089,-.04),(.089,.149),(.074,.18),(.04,.207),(0,.219),(-.04,.207),(-.074,.18),(-.089,.149)]
  for h in [0,.029]:
   for u,y in poly:v.append(((i-35.5)*.18+u,y,h-.47*y+.006*(u/.089)**2))
  f.extend([tuple(base+j for j in range(8,-1,-1)),tuple(base+j for j in range(9,18))]+[(base+j,base+(j+1)%9,base+9+(j+1)%9,base+9+j) for j in range(9)])
  idx.extend([c]*11)
 return mesh(v,f,['N'+str(i) for i in range(5)],uv=lambda _,j:(v[j][0]*1.6,v[j][1]+.31*(j//18)),idx=idx)
for s in [-1,1]:
 box('Mai_Lot',0,2.55*s,5.239,12.95,5.91,.035,'N1',.001,(-s*atan(.58),0,0))
 for j in range(31):
  y=.165*j
  put('Mai_Ngoi',(0,s*y,6.766-.58*y),('row',random.randrange(9)),tiles,(0,0,0 if s==1 else pi))
 for x in [-6.48,6.48]:
  rod('Mai_Bo dai',(x,0,6.83),(x,s*5.18,3.83),.17,.18,'Da')
  rod('Mai_Nep',(x,0,6.94),(x,s*5.18,3.94),.185,.055,'Voi')
box('Mai_Bo noc',0,0,6.85,13.16,.29,.28,'Da',.026)
box('Mai_Chi',0,0,6.984,13.25,.32,.065,'Voi')
for i in range(44):cyl('Mai_Up noc',-6.6+.3*i,0,7,.105,.299,'N1',X,24)
for s in [-1,1]:
 box('Mai_Khoa',6.48*s,0,7.04,.29,.36,.28,'Da',.022)
 box('Mai_Mu',6.48*s,0,7.19,.34,.42,.067,'Voi')
group('05 · Do tho')
def altar(y,w,b,h):
 for s in [-1,1]:
  for t in [-1,1]:
   x=s*(w/2-.13);a=y+t*(b/2-.12)
   box('Chan',x,a,.45+h/2,.124,.124,h,'Son')
   for z in [.51,.45+h-.32]:box('De',x,a,z,.157,.157,.1,'Lim')
  box('Giong',s*(w/2-.13),y,.71,.068,b-.23,.083,'Son')
  box('Xuyen',0,y+s*(b/2-.12),.71,w-.25,.068,.083,'Son')
  box('Yem',0,y+s*(b/2-.12),.45+h-.15,w-.26,.085,.21,'Son')
  for z in [-.23,-.065]:box('Vien',0,y+s*(b/2-.165),.45+h+z,w-.37,.017,.014,'Vang',.003)
 box('Mat an',0,y,.45+h,w,b,.095,'Lim',.017)
 box('Chi',0,y,.45+h-.045,w-.05,b-.04,.024,'Dong',.004)
altar(3.64,2.72,1.05,1.26);altar(2.29,1.94,.82,.88)
box('Bai vi',0,3.91,2.24,.48,.1,.94,'Son',.04)
for x in [-.2,.2]:box('Nep',x,3.85,2.24,.017,.018,.8,'Vang',.003)
for w,z in [(.68,1.82),(.54,1.91),(.59,2.72),(.45,2.797)]:box('De bai',0,3.91,z,w,.25,.105,'Lim')
for s in [-1,1]:
 turn('Chom',s*.95,3.55,1.757,[(.11,0),(.105,.035),(.14,.11),(.13,.22),(.05,.31),(.045,.4),(.077,.414),(.07,.43),(.06,.43),(.035,.38)],'Gom')
 x=s*.69
 turn('Chan nen',x,2.29,1.377,[(.10,0),(.11,.025),(.085,.05),(.036,.10),(.022,.24),(.05,.27),(.045,.3),(.09,.33),(.09,.349)],'Dong')
 cyl('Nen',x,2.29,1.725,.022,.18,'Son')
 cyl('Bac',x,2.29,1.905,.002,.014,'Den',n=10)
turn('Bat huong',0,2.29,1.377,[(.14,0),(.14,.04),(.173,.065),(.166,.18),(.18,.193),(.18,.209),(.15,.21),(.145,.18)],'Dong')
cyl('Tro',0,2.29,1.551,.149,.01,'Da')
for i in range(15):
 x=random.uniform(-.085,.085)
 rod('Huong',(x,2.29+sin(i)*.047,1.56),(x*1.31,2.29+sin(i)*.06,random.uniform(1.65,1.83)),.004,.004,'Son',0)
for x in [-.22,0,.22]:
 turn('Chen',x,3.33,1.757,[(.035,0),(.035,.013),(.056,.039),(.062,.082),(.056,.082),(.03,.025)],'Gom')
group('06 · Chieu va trong')
for x,y in [(-3.83,0),(-3.83,2.43),(3.83,2.43),(0,.15)]:
 box('Chieu',x,y,.458,2.51,1.72,.016,'Chieu',.005)
 for s in [-1,1]:
  box('Bien',x+s*1.244,y,.464,.029,1.73,.012,'Son',.003)
  box('Bien',x,y+s*.85,.464,2.51,.023,.012,'Son',.003)
x=3.8;y=-.55
for s in [-1,1]:
 for t in [-1,1]:rod('Gia',(x+.48*t,y+s*.34,.477),(x-.43*t,y+s*.34,1.13),.088,.094,'Lim')
 box('Thanh',x+s*.368,y,.55,.1,.89,.086)
turn('Trong',x,y,1.445,[(.465,-.515),(.481,-.43),(.535,-.20),(.55,0),(.535,.2),(.481,.43),(.465,.515)],'Son',Y,80)
for s in [-1,1]:
 cyl('Mat da',x,y+s*.515,1.445,.464,.024,'Da_trong',(-s*pi/2,0,0),80)
 cyl('Dai',x,y+s*.395,1.445,.502,.046,'Lim',(-s*pi/2,0,0),80)
 for i in range(32):
  t=i*tau/32
  cyl('Dinh',x+.433*cos(t),y+s*.538,1.445+.433*sin(t),.013,.009,'Dong',(-s*pi/2,0,0),12)
for i in range(2):cyl('Dui',x-.64+i*.075,y,.47,.019,.58,'Nau',Y)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/'dinh-lang.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(out/'dinh-lang.glb'),export_format='GLB',export_image_format='AUTO',export_yup=True)
# Blender 4.3 drops the constant tint of MixRGB on glTF export.
import json,struct
path=out/'dinh-lang.glb'
raw=path.read_bytes();end=20+struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:end])
for m in g['materials']:
 for node in M[m['name']].node_tree.nodes:
  if node.type=='MIX_RGB':
   m['pbrMetallicRoughness']['baseColorFactor']=[round(x,5) for x in node.inputs[2].default_value]
data=json.dumps(g,separators=(',',':')).encode();data+=b' '*(-len(data)%4)
path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(data)+len(raw)-end,len(data),b'JSON')+data+raw[end:])
