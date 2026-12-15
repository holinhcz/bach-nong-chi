"""Original procedural plants. Run with blender -b -t 2 --python build-ground.py."""
import bpy,random,math,os
from mathutils import Vector as V
from math import pi,sin,cos,exp,sqrt
root=os.path.dirname(os.path.abspath(__file__))
R=random.Random(190218)
g=R.uniform
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def tone(a,f):return tuple(max(0,min(1,c*f)) for c in a)
Z=V((0,0,1))
class Mesh:
 def __init__(self,name):self.name=name;self.v=[];self.f=[];self.colors=[]
 def vert(self,p,col):self.v.append(tuple(p));self.colors.append(col);return len(self.v)-1
 def face(self,*idx):self.f.append(idx)
 def finish(self):
  if not self.f:return
  m=bpy.data.meshes.new(self.name);m.from_pydata(self.v,[],self.f);m.update()
  o=bpy.data.objects.new(self.name,m);bpy.context.collection.objects.link(o)
  col=m.color_attributes.new(name='Màu bề mặt',type='FLOAT_COLOR',domain='POINT')
  for i,c in enumerate(self.colors):col.data[i].color=(*c,1)
  for p in m.polygons:p.use_smooth=True
  m.materials.append(mat)
def tube(M,path,w,color,n=5):
 rings=[]
 for i,p in enumerate(path):
  a=(path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
  b=a.cross(Z)
  if b.length<.05:b=a.cross(V((1,0,0)))
  b.normalize();c=a.cross(b)
  rr=w if isinstance(w,float) else w[i]
  rings.append([M.vert(p+rr*(b*cos(j*2*pi/n)+c*sin(j*2*pi/n)),tone(color,.82+.27*cos(j*2*pi/n))) for j in range(n)])
 for a,b in zip(rings[:-1],rings[1:]):
  for j in range(n):M.face(a[j],a[(j+1)%n],b[(j+1)%n],b[j])
 M.face(*rings[-1]);M.face(*reversed(rings[0]))
def stem(M,p,n,w,c):
 mid=p.lerp(n,.52);mid.z-=.012
 tube(M,[p,p.lerp(mid,.55),mid,mid.lerp(n,.55),n],[w,w*.9,w*.8,w*.70,w*.62],c)
def blade(M,p,a,b,L,W,col,bend=.11,N=12,wide=.49,vein=True):
 a=a.normalized()
 b=(b-a*b.dot(a)).normalized()
 z=a.cross(b)
 if z.z<0:z=-z
 pts=[]
 for i in range(N+1):
  t=i/N
  wid=max(.004,sin(pi*t)**.63)*(1+(wide-.49)*(1-2*t)*2)
  line=p+a*(L*t)+z*(L*bend*sin(t*pi*.95)-L*bend*.58*t*t)
  ring=[]
  for j in range(7):
   q=-1+j/3
   v=line+b*(q*W*wid)+z*(W*wid*(.12*abs(q)**1.4-.28*q*q+.045*sin(16*t+q*2)*abs(q)))
   m=.83+.18*sin(pi*t)+.13*(1-abs(q))+.11*sin(t*12+q*3)
   if j==3 and vein:m+=.16
   if j in (2,4) and i%3==1 and vein:m+=.1
   ring.append(M.vert(v,tone(col,m)))
  pts.append(ring)
 for x,y in zip(pts[:-1],pts[1:]):
  for j in range(6):M.face(x[j],x[j+1],y[j+1],y[j])
def rad(M,p,a,b,r,kind,color):
 n=48 if kind=='rau' else 36; radials=6
 z=a.cross(b).normalized()
 def point(theta,f):
  if kind=='rau':
   rr=(1-.42*exp(-((theta-pi)/.27)**2))*(1+.036*cos(theta*19)+.021*sin(theta*27)+.035*cos(theta-1))
   q=a*(cos(theta)*r*rr)+b*(sin(theta)*r*rr*.94)
  else:
   # Indented tip, split into two lobes; the narrow basal tangent joins the petiolule.
   rr=1-.41*exp(-((theta)/.29)**2)-.41*exp(-((theta-2*pi)/.29)**2)-.17*exp(-((theta-pi)/.44)**2)
   q=a*(cos(theta)*r*rr)+b*(sin(theta)*r*rr*.91)
  return p+q*f+z*(r*(.13*(1-f*f)+.072*(cos(theta*3)*f*f)-.135*f*f*(.75+.25*sin(theta*2))))
 start=M.vert(point(0,0),tone(color,1.03))
 rings=[]
 for j in range(1,radials+1):
  f=j/radials
  ring=[]
  for i in range(n):
   t=2*pi*i/n
   # Elongated mottling, no uniform solid-colored leaves.
   shade=.91+.09*sin(t*3+f*2)+.073*cos(f*10-t*6)+.039*sin(t*13+f*18)
   if kind=='rau' and i%8==0:shade+=.13*(1-.45*f)
   if kind=='me' and (i in (0,1,n-1,n//2)):shade+=.16
   ring.append(M.vert(point(t,f),tone(color,shade)))
  rings.append(ring)
 for i in range(n):M.face(start,rings[0][i],rings[0][(i+1)%n])
 for aa,bb in zip(rings[:-1],rings[1:]):
  for i in range(n):M.face(aa[i],bb[i],bb[(i+1)%n],aa[(i+1)%n])
 if kind=='rau':
  for j in range(7):
   angle=(j+.3)*2*pi/7;path=[point(angle,f)+z*.00033 for f in (.06,.26,.49,.69,.88)]
   tube(M,path,[r*.017,r*.014,r*.010,r*.006,r*.0025],mix(color,(.43,.62,.17),.28),3)
   for f in (.38,.57):
    for q in [-1,1]:
     path=[point(angle,f)+z*.00019,point(angle+.14*q,f+.12)+z*.00019,point(angle+.24*q,f+.24)+z*.00019]
     tube(M,path,[r*.006,r*.004,r*.002],mix(color,(.43,.62,.17),.16),3)
def frame(theta,pitch):
 a=V((cos(theta)*cos(pitch),sin(theta)*cos(pitch),sin(pitch)))
 b=V((-sin(theta),cos(theta),0));return a,b
def rau():
 M=Mesh('Rau má · lá viền khía và gân tỏa'); S=Mesh('Rau má · cuống và thân bò')
 for k in range(6):
  theta=k*2.399+g(-.25,.25); a,_=frame(theta,0)
  last=V((g(-.06,.06),g(-.06,.06),.003))
  for i in range(4):
   d=(i+1)*g(.084,.111)
   q=V((a.x*d,a.y*d,.003+g(0,.006)))+V((g(-.048,.048),g(-.044,.044),0))
   tube(S,[last,last.lerp(q,.52)+Z*.004,q],.0021,(.15,.23,.077));last=q
   for j in range(1+(i%3==0)):
    t=theta+g(-1.8,1.8)+(j*2.5);aa,bb=frame(t,g(-.27,.32))
    rr=g(.037,.060) if i<3 else g(.026,.043)
    tip=q+Z*g(.038,.143)+aa*g(.018,.088)
    stem(S,q,tip+Z*rr*.13,g(.0017,.00265),mix((.16,.32,.067),(.30,.23,.065),g(0,.38)))
    col=mix((.035,.213,.041),(.129,.388,.071),g(.1,.9))
    rad(M,tip,aa,bb,rr,'rau',col)
 M.finish();S.finish()
def fern():
 S=Mesh('Dương xỉ · cuống cong');M=Mesh('Dương xỉ · phiến lá kép và gân')
 for i in range(12):
  theta=i*2.399+g(-.15,.15)
  aa,bb=frame(theta,0)
  r=g(.23,.42) if i<8 else g(.105,.21)
  h=g(.24,.39) if i<8 else g(.33,.52)
  orig=V((g(-.048,.048),g(-.042,.042),.002))
  def path(t):return orig+aa*r*t**1.36+bb*gcurv*t*t+Z*(h*sin(t*pi*.61)+.024*t)
  gcurv=g(-.075,.075)
  tube(S,[path(k/22) for k in range(23)],[.0048*(1-k/23)**.85+.00040 for k in range(23)],mix((.17,.31,.047),(.34,.28,.09),g(0,.5)))
  col=mix((.043,.242,.043),(.19,.387,.053),g(.05,.91))
  for k in range(16):
   for side in [-1,1]:
    t=.16+.81*k/16+(.010 if side==1 else 0)
    p=path(t); tangent=(path(t+.014)-path(t-.003)).normalized()
    shape=sin(pi*(t-.05)/.99)**.76
    reach=(.129 if i<8 else .085)*shape*g(.87,1.09)
    a=(bb*side*.92+tangent*(.28+.58*t)+Z*g(-.25,.22)).normalized()
    b=(tangent-a*tangent.dot(a)).normalized()
    blade(M,p,a,b,reach,reach*g(.155,.19),tone(col,g(.73,1.27)),g(-.08,.1),10,.46)
  blade(M,path(.94),(path(1)-path(.94)).normalized(),bb,.067 if i<8 else .047,.010,col,.07,10)
 M.finish();S.finish()
def me():
 M=Mesh('Me đất · cụm lá ba chét tim');S=Mesh('Me đất · cuống mảnh đỏ nâu');F=Mesh('Me đất · hoa vàng năm cánh')
 for i in range(31):
  th=i*2.399;rad0=sqrt(i/32)*g(.07,.29)
  p=V((rad0*cos(th),rad0*sin(th),.004))
  end=p+V((g(-.055,.056),g(-.041,.040),g(.045,.155)))
  stem(S,p,end,.0016,mix((.145,.27,.047),(.25,.087,.035),g(.25,.7)))
  for j in range(3):
   a,b=frame(th+2*pi*j/3,g(-.21,.34))
   r=g(.018,.032); q=end+a*r*.7
   col=mix((.029,.19,.038),(.119,.365,.062),g(.12,.86))
   rad(M,q,a,b,r,'me',col)
 for i in range(13):
  th=i*2.399;rr=g(.023,.248)
  p=V((rr*cos(th),rr*sin(th),.003));end=p+V((g(-.06,.06),g(-.035,.035),g(.116,.222)))
  stem(S,p,end,.00137,(.186,.299,.043))
  a,b=frame(th,g(-.39,.51));L=g(.020,.032)
  if i in (1,6,11):
   for j in range(5):
    aa=(a*cos(j*2*pi/5)+b*sin(j*2*pi/5)+Z*.52).normalized()
    blade(F,end,aa,aa.cross(Z),L*.48,L*.116,(.58,.48,.039),.18,8,vein=False)
   continue
  for j in range(5):
   t=j*2*pi/5
   u=(a*cos(t)+b*sin(t)+Z*g(.11,.42)).normalized()
   v=b*cos(t)-a*sin(t)
   blade(F,end+u*.0015,u,v,L,L*.263,mix((.92,.53,.018),(1,.81,.074),g(.42,.8)),.20,12,.67,vein=True)
  for j in range(10):
   t=j*2*pi/10
   q=end+(a*cos(t)+b*sin(t))*.0021+Z*.004
   tube(F,[q,q+Z*g(.003,.006)],[.00055,.00067],(.95,.52,.023),4)
 M.finish();S.finish();F.finish()
for slug,fn in [('rau-ma',rau),('duong-xi',fern),('me-dat',me)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 mat=bpy.data.materials.new('Thực vật · màu đỉnh hai mặt')
 mat.use_nodes=True;mat.use_backface_culling=False
 nt=mat.node_tree;attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Màu bề mặt'
 bs=nt.nodes.get('Principled BSDF')
 nt.links.new(attr.outputs['Color'],bs.inputs['Base Color'])
 bs.inputs['Roughness'].default_value=.72
 fn()
 scene=bpy.context.scene;scene.unit_settings.system='METRIC'
 if bpy.context.screen:
  for area in bpy.context.screen.areas:
   if area.type=='VIEW_3D':
    view=area.spaces.active;view.shading.color_type='VERTEX';view.shading.light='STUDIO'
    view.region_3d.view_location=(0,0,max(o.dimensions.z for o in bpy.context.scene.objects)*.42);view.region_3d.view_distance=1.64
 bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root,slug+'.blend'),compress=True)
 bpy.ops.export_scene.gltf(filepath=os.path.join(root,slug+'.glb'),export_format='GLB')
 print(slug,sum(len(o.data.polygons) for o in scene.objects if o.type=='MESH'),flush=True)
