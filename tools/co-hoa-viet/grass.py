import bpy, random, pathlib, sys, math
from math import sin, cos, pi, sqrt
from mathutils import Vector as V
out=pathlib.Path(sys.argv[sys.argv.index('--')+1])
Z=V((0,0,1))
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def C(h):return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def palette(h):return tuple(map(C,h.split()))
def D(a):return V((cos(a),sin(a),0))
class Mesh:
 def __init__(self):self.v=[];self.f=[];self.c=[]
 def grid(self,rows,cols,closed=False):
  o=len(self.v);w=len(rows[0]); self.v.extend((p.x,p.y,max(0,p.z)) for row in rows for p in row);self.c.extend(c for row in cols for c in row)
  for i in range(len(rows)-1):
   for j in range(w if closed else w-1):
    k=(j+1)%w;a=o+i*w;b=a+w;self.f.append((a+j,a+k,b+k,b+j))
  if closed:self.f.extend((tuple(o+j for j in reversed(range(w))),tuple(o+(len(rows)-1)*w+j for j in range(w))))
 def emit(self,name,mat):
  m=bpy.data.meshes.new(name);m.from_pydata(self.v,[],self.f);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
  a=m.color_attributes.new(name='Surface',type='BYTE_COLOR',domain='POINT');m.color_attributes.active_color=a
  for i,c in enumerate(self.c):a.data[i].color_srgb=(*c,1)
  for p in m.polygons:p.use_smooth=True
def tube(g,P,R,colors,n=5):
 rows=[]; col=[]
 for i,q in enumerate(P):
  t=(P[min(i+1,len(P)-1)]-P[max(0,i-1)]).normalized();u=t.cross(Z)
  if u.length<.01:u=t.cross(V((1,0,0)))
  u.normalize();v=t.cross(u);rows.append([q+(u*cos(j*2*pi/n)+v*sin(j*2*pi/n))*R[i] for j in range(n)])
  col.append([mix(colors[i],(.25,.19,.08),.12*(1+sin(j*2*pi/n))) for j in range(n)])
 g.grid(rows,col,True)
def blade(g,base,a,L,W,H,drop,col,wide=5,N=14):
 rows=[]; colors=[];di=D(a);side=D(a+pi/2);twist=r.uniform(-.48,.48);phase=r.random()*6
 for i in range(N+1):
  t=i/N;x=base+di*(L*t**1.19)+Z*(H*sin(t*pi*.7)-drop*t**2.2)+side*(.04*L*sin(4*t+phase)*t);spread=W*(.15+.85*min(1,7*t))*max(.005,1-t)**.84;angle=twist*t
  row=[];cl=[];h=mix(mix(col[0],col[1],min(1,t*4)),col[2],t**3*.82)
  for j in range(wide):
   q=2*j/(wide-1)-1;edge=.026*sin(t*101+phase)*abs(q)**3;row.append(x+(side*cos(angle)+Z*sin(angle))*spread*(q+edge)+Z*spread*(.46*(1-abs(q))-.24*q*q));cl.append(mix(h,C('b4c182'),.045+.08*sin(q*13+t*52+phase)**2+(.22 if j==wide//2 else 0)))
  rows.append(row);colors.append(cl)
 g.grid(rows,colors)
def seed(g,p,q,w,c,hi,n=4):
 tube(g,[p,p.lerp(q,.29),p.lerp(q,.67),q],[w*.14,w,w*.68,w*.044],[c,hi,c,hi],n)
def build(slug,idx):
 global r
 r=random.Random(96735+idx*151);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.unit_settings.system='METRIC'
 mat=bpy.data.materials.new('Lá · bề mặt gân nổi');mat.use_nodes=True;nt=mat.node_tree;b=nt.nodes.get('Principled BSDF');b.inputs['Roughness'].default_value=.78;c=nt.nodes.new('ShaderNodeVertexColor');c.layer_name='Surface';nt.links.new(c.outputs['Color'],b.inputs['Base Color'])
 L,S,F=Mesh(),Mesh(),Mesh()
 if idx==0:
  pts=[]
  for i in range(16):
   a=i*2.399;rv=.018+.158*(i/16)**.67;p=D(a)*rv+Z*.006;pts.append(p)
   if i>1:
    p0=D(a)*rv*.3+Z*.008;tube(S,[p0,p0.lerp(p,.55)+Z*.004,p],[.0014,.0015,.0012],palette('625436 877746 5f6a39'))
   for j in range(r.randrange(5,9)):
    blade(L,p+Z*r.uniform(.005,.043),a+r.uniform(-2,2),r.uniform(.05,.132),r.uniform(.0012,.0034),r.uniform(.029,.102),r.uniform(.008,.042),palette('6b5434 a88d4b c2a56b' if r.random()<.15 else '445735 6c8b46 98ac5a'),N=13)
  for p in pts[::2]:
   a=r.uniform(0,2*pi);h=r.uniform(.129,.234);q=p+D(a)*r.uniform(.013,.048)+Z*h
   tube(S,[p,p+Z*h*.38,p.lerp(q,.63)+Z*h*.04,q],[.0015,.0013,.0011,.00058],palette('61783f 819446 99a248 93894a'))
   blade(L,p+Z*h*.49,a+.7,.071,.0027,.046,.014,palette('566c38 6d8b48 a3ac5d'))
   n=r.randrange(4,7)
   for j in range(n):
    e=D(a+j*2*pi/n+r.uniform(-.17,.17));tip=q+e*r.uniform(.022,.055)+Z*r.uniform(.006,.026);mid=q.lerp(tip,.5)+Z*.004
    tube(F,[q,mid,tip],[.00056,.00042,.00019],palette('756334 8d7650 a08251'),4)
    for k in range(1,11):
     t=k/11;x=q.lerp(tip,t)+Z*.016*t*(1-t);side=e.cross(Z);w=.0007*(1.13-.38*t);seed(F,x+side*w*(-1 if k%2 else 1),x+e*.0029+Z*.0013,w,C('6a5638'),C('9d8856'))
 elif idx==1:
  for i in range(44):
   a=i*2.399;p=D(a)*r.uniform(.018,.164)+Z*r.uniform(.01,.148)
   blade(L,p,a+r.uniform(-.42,.42),r.uniform(.133,.473),r.uniform(.004,.009),r.uniform(.29,.65),r.uniform(.052,.22),palette('745b35 9c814b c6a877' if r.random()<.22 else '516833 7e9347 a7b45e'),7,19)
  for i in range(9):
   a=i*2.399;di=D(a);p=di*r.uniform(.029,.156)+Z*.006;h=r.uniform(.51,.88);q=p+di*r.uniform(.041,.186)+Z*h;v=(di*.27+Z).normalized();u=di.cross(Z).normalized();w=v.cross(u).normalized()
   tube(S,[p,p+Z*h*.34,p.lerp(q,.7),q],[.0031,.0028,.0022,.00175],palette('847445 8f914c a7a764 aaa06a'),6)
   H=r.uniform(.132,.228);top=q+v*H
   tube(F,[q,q.lerp(top,.5),top],[.0019,.00142,.00031],palette('d5bb8e c6ae85 ddc59d'))
   for k in range(196):
    t=r.uniform(.025,.993);ang=k*2.399+r.uniform(-.2,.2);side=u*cos(ang)+w*sin(ang);spr=r.uniform(.010,.040)*sin(pi*t)**.56*(1-.41*t);z=q+v*H*t;tip=z+side*spr+v*r.uniform(.024,.064)*(1-.42*t);hue=mix(C('b6a183'),C('f7ecdc'),r.uniform(.60,1))
    seed(F,z,tip,r.uniform(.00046,.00096),hue,mix(hue,C('fff8e3'),.53))
 else:
  for i in range(52):
   a=i*2.399;p=D(a)*r.uniform(.004,.141)+Z*r.uniform(.006,.046)
   blade(L,p,a+r.uniform(-.4,.4),r.uniform(.148,.437),r.uniform(.003,.009),r.uniform(.24,.58),r.uniform(.029,.14),palette('716343 8f823f b2a45b' if r.random()<.15 else '3b5833 558146 85a25c'),N=16)
  for i in range(11):
   a=i*2.399;di=D(a);p=di*r.uniform(.023,.155)+Z*.007;h=r.uniform(.436,.825);q=p+di*r.uniform(.033,.144)+Z*h
   tube(S,[p,p.lerp(q,.37)-di*.033,p.lerp(q,.73)-di*.023,q],[.0043,.0036,.0029,.0023],palette('4f6434 557441 6f8747 849459'),3)
   for j in range(r.randrange(3,5)):
    blade(L,q,a+j*1.7,r.uniform(.081,.199),r.uniform(.0022,.004),r.uniform(.04,.105),r.uniform(.017,.045),palette('527642 778c45 9fa35c'))
   for j in range(r.randrange(5,9)):
    dr=D(a+j*2.399);en=q+dr*r.uniform(.035,.107)+Z*r.uniform(.026,.113);m=q.lerp(en,.62)-Z*.009
    tube(S,[q,m,en],[.00134,.00106,.0005],palette('90814c 968251 897447'),4)
    for k in range(r.randrange(3,7)):
     be=en+dr*r.uniform(-.009,.013)+D(a+k*2.399)*r.uniform(.004,.014)+Z*r.uniform(-.008,.012);e=be+(dr*.56+Z*.84)*r.uniform(.013,.031);si=dr.cross(Z)
     seed(F,be,e,.0015,C('81643e'),C('a17e4e'),5)
     for z in range(8):
      x=be.lerp(e,.08+z*.108);y=x+(e-be)*.195+si*(.002*(-1 if z%2 else 1));seed(F,x,y,r.uniform(.00043,.00091),C('805a37'),C('b89462'))
 for ob,name in ((L,'Phiến lá · gân giữa'),(S,'Gốc và thân'),(F,'Cụm bông và hạt')):ob.emit(name,mat)
 if bpy.context.screen:
  for a in bpy.context.screen.areas:
   if a.type=='VIEW_3D':
    a.spaces.active.shading.color_type='VERTEX';a.spaces.active.region_3d.view_distance=(.65,1.61,1.42)[idx];a.spaces.active.region_3d.view_location=(0,0,(.11,.48,.37)[idx])
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(out/(slug+'.blend')),compress=True)
 bpy.ops.export_scene.gltf(filepath=str(out/(slug+'.glb')),export_format='GLB')
for idx,slug in enumerate(('co-ga','co-tranh','co-lac')):build(slug,idx)
