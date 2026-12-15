# Rebuild: blender -b -t 3 --python-exit-code 1 -P bloom_build.py -- OUTPUT
import bpy,sys,os,random as L
from math import sin,cos,pi,exp,sqrt
from mathutils import Vector as V
Z=V((0,0,1));TAU=2*pi
U=L.uniform
def e(a,z=0):return V((cos(a),sin(a),z))
def frame(n):
 n=V(n).normalized();x=n.cross(V((0,1,0))).normalized();return x,n.cross(x),n
def color(c,k=1):
 def f(x):
  x=min(max(x*k,0),1)
  return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,c),1.)

class Plant:
 def __init__(self):self.P=[];self.C=[];self.F=[];self.M=[]
 def grid(self,R,C,cb,m,loop=False,flip=False):
  o=len(self.P)
  for i in range(R):
   for j in range(C):
    p,k=cb(i/(R-1),j/(C if loop else C-1));self.P.append(tuple(p));self.C.extend(k)
  for i in range(R-1):
   for j in range(C if loop else C-1):
    a=o+i*C+j;b=o+i*C+(j+1)%C;f=(a,b,b+C,a+C);self.F.append(f[::-1] if flip else f);self.M.append(m)
 def stem(self,Q,r0,r1,c,m=0):
  def g(t,v):
   i=round(t*(len(Q)-1));x,y,z=frame(Q[min(i+1,len(Q)-1)]-Q[max(0,i-1)]);a=v*TAU
   return Q[i]+(x*cos(a)+y*sin(a))*(r0*(1-t)+r1*t),color(c,.96+.18*cos(a-.7)+.12*t)
  self.grid(len(Q),7,g,m,True)
 def ball(self,p,R,c,m):
  def g(t,v):
   a=v*TAU;b=pi*(.003+.994*t);return p+V((R[0]*cos(a)*sin(b),R[1]*sin(a)*sin(b),R[2]*cos(b))),color(c,.91+.18*(1-t)+.06*sin(a))
  self.grid(6,7,g,m,True,True)
 def leaf(self,p,a,l,w,r,c,thick=False):
  d=e(a);h=e(a+pi/2)
  if not thick:
   q=p+d*l*.09+Z*r*.17;self.stem((p,q),w*.08,w*.047,c);p=q
  def g(t,v):
   b=max(.011,sin(pi*t))**.77;z=Z*(r*t+.14*l*sin(pi*t))
   if thick:
    v*=TAU;return p+d*(l*t)+z+b*w*(h*cos(v)+Z*sin(v)*.69),color(c,.89+.21*sin(v)+.15*t)
   q=2*v-1;hump=(1-abs(q)**1.45)*w*.16*b;vein=(1 if abs(q)<.04 else 0);fib=max(0,cos(TAU*(5.6*t-abs(q)*.51)))**12
   return p+d*(l*t)+z+h*(b*w*q)+Z*hump,color(c,.91+.14*t+.18*vein+.055*fib-.08*q)
  self.grid(10,8 if thick else 9,g,1,thick,not thick)
 def petal(self,p,n,a,l,w,c,inner,cup):
  x,y,z=frame(n);d=x*cos(a)+y*sin(a);h=x*-sin(a)+y*cos(a);ph=U(0,TAU)
  def g(t,v):
   q=2*v-1;w2=max(.012,sin(pi*(.035+.95*t)))**.43*(.56+.67*t)
   zz=l*((.15*t+.40*t*t) if cup else (.11*sin(pi*t)-.2*t*t));zz+=l*(.074*q*q*sin(pi*t)+.034*t*t*sin(q*13+ph))
   m=min(1,t*2.73);c2=[a*(1-m)+b*m for a,b in zip(inner,c)]
   return p+d*l*(t-.147*t**4*q*q)+h*w*w2*q+z*zz,color(c2,.91+.135*t+.041*cos(q*28)*sin(pi*t)+.033*cos(t*46+q*11))
  self.grid(10,7,g,2,False,True)
 def save(self,title,slug,path):
  g=bpy.data.meshes.new(title);g.from_pydata(self.P,[],self.F);g.update();o=bpy.data.objects.new(title,g);bpy.context.collection.objects.link(o)
  col=g.color_attributes.new(name='Pigment',type='FLOAT_COLOR',domain='POINT');col.data.foreach_set('color',self.C)
  for name,r in [('Thân',.73),('Mặt lá',.61),('Cánh hoa',.65),('Nhị hoa',.75)]:
   m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=False
   p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=r
   n=m.node_tree.nodes.new('ShaderNodeVertexColor');n.layer_name='Pigment';m.node_tree.links.new(n.outputs['Color'],p.inputs['Base Color']);g.materials.append(m)
  for f,m in zip(g.polygons,self.M):f.material_index=m;f.use_smooth=True
  z=min(v.co.z for v in g.vertices)
  for v in g.vertices:v.co.z-=z
  bpy.context.view_layer.objects.active=o;o.select_set(True)
  for screen in bpy.data.screens:
   for area in screen.areas:
    if area.type=='VIEW_3D':
     sp=area.spaces.active;sp.shading.color_type='VERTEX';sp.region_3d.view_distance=max(o.dimensions)*2.85;sp.region_3d.view_location=(0,0,o.dimensions.z*.44)
  bpy.ops.wm.save_as_mainfile(filepath=os.path.join(path,slug+'.blend'),compress=True)
  bpy.ops.export_scene.gltf(filepath=os.path.join(path,slug+'.glb'),export_format='GLB',export_attributes=True)
  print('MODEL',slug,len(g.vertices),len(g.polygons),list(o.dimensions))

def port(s):
 for i in range(18):
  a=i*2.39996;r=U(.075,.225);bend=U(-.024,.024);rise=U(.033,.049)
  Q=[e(a)*(.009+r*t)+e(a+pi/2)*bend*sin(pi*t)+Z*(.009+.011*sin(pi*t)+rise*t**3) for t in [0,.20,.40,.60,.80,1]]
  s.stem(Q,.0026,.0013,(.49,.29,.26))
  for k in range(1,6):
   for j in range(2 if k<5 else 3):s.leaf(Q[k],a+(j-.5)*1.43+U(-.39,.37),U(.022,.046),U(.0026,.0045),U(.006,.024),L.choice([(.30,.48,.24),(.32,.49,.26),(.39,.56,.27)]),True)
  if i in [1,4,6,9,12,15]:
   p=Q[-1]+Z*.010;s.stem((Q[-1],p),.0017,.0014,(.32,.43,.23));s.ball(p+Z*.005,(.0048,.0048,.009),(.56,.39,.42),2);continue
  p=Q[-1]+Z*U(.015,.043);s.stem((Q[-1],p),.0021,.0018,(.32,.43,.23));n=V((U(-.31,.34),U(-.35,.34),1)).normalized();R=U(.017,.027)
  for k,N in enumerate([9,7,5]):
   for j in range(N):s.petal(p+n*.001*k,n,TAU*j/N+k*.36+U(-.11,.11),R*(1-.19*k)*U(.91,1.10),R*(.48-.087*k),L.choice([(.91,.25,.49),(.93,.32,.54),(.88,.23,.44),(.95,.40,.59)]),(.66,.10,.32),True)
  for j in range(16):
   q=p+e(j*2.39996)*(.0058*sqrt(j/16))+n*U(.005,.008);s.ball(q,(.00105,.001,.0016),(.99,.72,.27),3)

def daisy(s):
 for i in range(13):
  a=i*2.39996;r=U(.021,.14);b=e(a)*(r*.48)+Z*.008;top=e(a)*r+Z*U(.132,.293)
  Q=[b.lerp(top,t)+e(a+pi/2)*.014*sin(pi*t) for t in [0,.22,.44,.65,.83,1]];s.stem(Q,.00265,.0014,(.30,.44,.24))
  for k in range(1,5):s.leaf(Q[k],a+2.45*k,U(.029,.061)*(1-.10*(k-1)),U(.0035,.0068),U(.009,.019),(.33+.024*k,.48,.26))
  n=V((U(-.42,.43),U(-.39,.38),1)).normalized();x,y,z=frame(n);R=U(.022,.034);s.ball(top,(R*.25,R*.25,R*.12),(.73,.49,.10),3)
  N=L.randint(12,17)
  for j in range(N):
   a2=TAU*j/N+U(-.045,.042);s.petal(top+(x*cos(a2)+y*sin(a2))*R*.17,n,a2,R*U(.72,.91),R*U(.098,.145),(.973,.945,.879),(.815,.846,.68),False)
  for j in range(39):
   d=R*.232*sqrt(j/39);a2=j*2.39996;p=top+d*(x*cos(a2)+y*sin(a2))+n*R*(.12-.08*(j/39)**1.2);z=R*.036
   s.ball(p,(z,z,z*1.2),L.choice([(.98,.71,.21),(.99,.78,.26),(.95,.65,.14)]),3)

def ruellia(s):
 for i in range(9):
  a=i*2.39996;d=e(a);r=U(.036,.19);b=d*r*.45+Z*.008;top=d*r+Z*U(.325,.54)
  Q=[b.lerp(top,t)+e(a+pi/2)*.021*sin(pi*t) for t in [0,.12,.27,.43,.56,.69,.81,.92,1]];s.stem(Q,.0036,.00185,(.28,.406,.235))
  for k in range(1,8):
   for j in range(2):s.leaf(Q[k],a+1.55*k+j*pi,U(.079,.135)*(1-.068*k),U(.010,.015)*(1-.062*k),U(.014,.045),L.choice([(.26,.41,.265),(.31,.47,.29),(.33,.50,.27)]))
  for j in range(1+(i%3==0)):
   orig=Q[-1-j];n=e(a+1.75*j,U(.43,1.13)).normalized();x,y,z=frame(n);p=orig+n*U(.014,.028);s.stem((orig,orig+n*.009,p),.002,.00145,(.33,.46,.25));s.ball(p,(.004,.004,.007),(.325,.42,.25),1)
   l=U(.032,.046);R=U(.024,.036);ph=U(0,TAU)
   for side in [0,1]:
    def g(t,v):
     a2=TAU*v;b=cos(5*a2+ph);fl=max(0,(t-.33)/.67)**1.68;r=(.0035+R*fl*(.865+.154*b)+t*.00125)*(1-.012*side);z=l*(t-.23*t**5)+R*.091*b*t**5+.00043*side
     th=exp(-t*4.25);vein=max(0,cos(5*a2+ph))**16*sin(pi*t)**1.17;edge=max(0,t-.80)*.48
     c=(.70-.27*th-.13*vein+edge,.538-.24*th-.14*vein+edge,.835-.26*th-.105*vein+edge)
     return p+n*z+(x*cos(a2)+y*sin(a2))*r,color(c,.97+.036*sin(15*a2+19*t))
    s.grid(12,50,g,2,True,bool(side))
   for k in range(4):
    r=p+x*.0014*(k-1.5);q=r+n*l*.58+y*.0019;s.stem((r,q),.00052,.00037,(.75,.66,.79),3);s.ball(q,(.00096,.001,.00078),(.94,.82,.51),3)

out=sys.argv[sys.argv.index('--')+1]
os.makedirs(out,exist_ok=True)
for seed,slug,title,fn in [(1831,'muoi-gio','Hoa mười giờ',port),(27871,'cuc-dai','Cúc dại',daisy),(547,'chieu-tim','Chiều tím',ruellia)]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.unit_settings.system='METRIC';L.seed(seed);o=Plant();fn(o);o.save(title,slug,out)
