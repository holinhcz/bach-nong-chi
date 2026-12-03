"""Blender batch generator. Input asset provenance: MakeHuman core CC0. See README."""
import sys, math as M, random, json, os
from pathlib import Path
from collections import Counter, defaultdict
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
from source import load, np
import bpy
D=Path(__file__).resolve().parent
out=D/'out';out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
R=random.Random(740)
def clamp(x,a=0,b=1):return min(b,max(a,x))
def mix(a,b,t):return a*(1-t)+b*t
def smooth(a,b,x):
 t=clamp((x-a)/(b-a));return t*t*(3-2*t)
def linear(c):
 vals=[int(c[i:i+2],16)/255 for i in range(0,6,2)]
 return tuple(q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4 for q in vals)
def ccol(colors, x):
 return tuple(float(mix(a,b,clamp(x))) for a,b in zip(*map(linear,colors)))
def mat(name,color='ffffff',rough=.87,attr=False,double=False):
 m=bpy.data.materials.new(name);m.diffuse_color=(*linear(color),1);m.use_nodes=True
 bsdf=m.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=m.diffuse_color
 bsdf.inputs['Roughness'].default_value=rough;bsdf.inputs['Specular IOR Level'].default_value=.25
 if attr:
  a=m.node_tree.nodes.new('ShaderNodeVertexColor');a.layer_name='Tint';m.node_tree.links.new(a.outputs['Color'],bsdf.inputs['Base Color'])
 m.use_backface_culling=not double
 return m
skin=mat('Da nâu ấm',rough=.73,attr=True)
shirt=mat('Áo bà ba • chàm bạc',rough=.94,attr=True,double=True)
seal=mat('Viền vải chàm',rough=.96,attr=True,double=True)
pant=mat('Vải quần than',rough=.92,attr=True,double=True)
roll=mat('Gấu quần cuộn',rough=.95,attr=True,double=True)
hair=mat('Tóc đen nâu',rough=.74,attr=True,double=True)
trim=mat('Chỉ chàm','62716a',.93)
brow=mat('Lông mày','3c2a20',.95)
lips=mat('Khe môi','653a2c',.96)
eyeS=mat('Củng mạc','cebea8',.39)
iris=mat('Mống mắt nâu',rough=.42,attr=True)
button=mat('Nút áo sừng nâu','75634a',.82)
buttonDark=mat('Lỗ nút','2b2419',.96)
scarf=mat('Khăn rằn dệt',rough=.96,attr=True,double=True)
sandal=mat('Da dép nâu','574635',.94)
strap=mat('Viền quần','34383b',.95)
# GLTF convention X right, Y up, Z front -> Blender X right, Z up, -Y front.
def bl(p): return (float(p[0]),-float(p[2]),float(p[1]))
def obj(name,v,faces,material,cols=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([bl(k) for k in v],[],faces);mesh.update()
 o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(material)
 for p in mesh.polygons:p.use_smooth=True
 if cols is not None:
  a=mesh.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='POINT')
  a.data.foreach_set('color',np.column_stack((np.asarray(cols,float),np.ones(len(v)))).ravel())
 return o
def patch(name, rings, material, colors=None,cap=False,rev=False):
 N=len(rings[0]); P=sum([list(q) for q in rings],[]);F=[]
 for j in range(len(rings)-1):
  for i in range(N-1):
   a=j*N+i;f=(a,a+1,a+N+1,a+N);F.append(f[::-1] if rev else f)
 if cap:
  F.append(tuple(range(N-1,-1,-1)));F.append(tuple(range(len(P)-N,len(P))))
 return obj(name,P,F,material,colors)
def tube(name,pts,radius,ma,steps=8):
 pts=[Vector(p) for p in pts]
 ring=[]
 for i,p in enumerate(pts):
  ax=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  q=ax.cross(Vector((0,0,1)) if abs(ax.z)<.86 else Vector((0,1,0))).normalized();w=ax.cross(q)
  r=radius[i] if isinstance(radius,(list,tuple)) else radius
  ring.append([p+r*(M.cos(k*2*M.pi/steps)*q+M.sin(k*2*M.pi/steps)*w) for k in range(steps+1)])
 return patch(name,ring,ma,rev=True)
def ball(name,c,s,ma,seg=32,rings=16):
 # Direct spheroid with poles closed; helper transform handles coordinate convention.
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=bl(c))
 o=bpy.context.object;o.name=name;o.scale=(s[0],s[2],s[1]);o.data.materials.append(ma)
 for f in o.data.polygons:f.use_smooth=True
 return o
V,UV,G=load()
F=[[i for i,_ in f] for f in G['body']]
F=[f for f in F if len(f)>=3]
def joint(key):
 ids=np.unique([i for f in G[key] for i,j in f]);return V[ids].mean(axis=0)
FINGERS=np.array([[joint('joint-l-finger-%d-%d'%(i,j)) for j in range(1,5)] for i in range(1,6)])
V=V[:13380]
# Relax from the MakeHuman stock pose without separating the hands from the body.
A=np.array([.1770,1.2942,.0108]);E=np.array([.3345,1.1142,.0087]);W=np.array([.4605,.9952,.1860])
def rz(a):
 return np.array([[M.cos(a),-M.sin(a),0],[M.sin(a),M.cos(a),0],[0,0,1]])
def rx(a):
 return np.array([[1,0,0],[0,M.cos(a),-M.sin(a)],[0,M.sin(a),M.cos(a)]])
def unit(v):return v/max(1e-8,np.linalg.norm(v))
def rod_rot(v, axis, a):
 # Rodrigues rotation, used locally on each phalanx.
 axis=unit(axis);return v*M.cos(a)+np.cross(axis,v)*M.sin(a)+axis*np.dot(axis,v)*(1-M.cos(a))
palm_normal=-unit(np.cross(FINGERS[2,3]-FINGERS[2,0],FINGERS[4,0]-FINGERS[1,0]))
fseg=FINGERS[:,1:]-FINGERS[:,:-1]
flen2=np.sum(fseg*fseg,axis=2)
def relax_hand(q,side):
 if q[0]<.379 or q[1]>1.030 or q[2]<.205:return q
 d=q[None,None,:]-FINGERS[:,:-1]
 t=np.clip(np.sum(d*fseg,axis=2)/flen2,0,1)
 ds=np.sum((d-t[:,:,None]*fseg)**2,axis=2)
 idx=int(np.argmin(ds));f,j=divmod(idx,3)
 J=FINGERS[f]
 along=np.dot(q-J[0],unit(J[1]-J[0]))
 if along<-.016:return q
 dst=q.copy()
 # Distal joints first, so flexing the base also carries the straightened middle segments.
 factor=(.92 if side==1 else 1.06)
 angles=(4,8,3) if f==0 else [(6,11,6),(9,15,7),(10,18,8),(12,20,9)][f-1]
 for k in range(2,-1,-1):
  tangent=unit(J[k+1]-J[k]); local_ax=unit(np.cross(tangent,palm_normal))
  d0=float(np.dot(q-J[k],tangent))
  weight=smooth(-.004,.013 if k==0 else .009,d0)
  if k>j+1 or weight<.001:continue
  dst=J[k]+rod_rot(dst-J[k],local_ax,angles[k]*M.pi/180*weight*factor)
 if f==0:
  # Opposition closes the open thumb gap without breaking the thumb-tip topology.
  root=J[0];axis=unit(np.cross(J[3]-root,FINGERS[1,1]-J[3]))
  dst=root+rod_rot(dst-root,axis,.39*smooth(.007,.055,along))
 wrist=W
 # Shorten the inherited long MakeHuman fingers/palm slightly, not the forearm.
 t=smooth(.205,.272,q[2]);d=dst-wrist
 direction=unit(FINGERS[2,3]-wrist);along_dir=direction*np.dot(d,direction)
 dst=wrist+along_dir*(1-.104*t)+(d-along_dir)*(1-.076*t)
 return q+(dst-q)*smooth(.379,.410,q[0])*(1-smooth(1.019,1.030,q[1]))
def pose(p):
 x,y,z=p;s=1 if x>=0 else -1
 if y<.855:
  lower=1-smooth(.40,.855,y)
  foot=1-smooth(.105,.78,y)
  root=.012*smooth(.19,.74,y)*(1-smooth(.76,.854,y))
  # Offset the feet fore/aft while keeping both soles on the ground.
  xx=x-s*.046*lower
  zz=z+s*.030*foot
  if y<.16:
   # Toes turn out at the hip instead of pointing at each other.
   ft=1-smooth(.055,.18,y)
   xx+=s*(z-.010)*.076*ft
  return (xx+root,y,zz)
 if y>=1.416:return p
 a=abs(x)
 torso_shift=-.007*M.exp(-((y-1.20)/.167)**2)*(1-smooth(1.35,1.414,y))
 width=1-.085*smooth(1.03,1.26,y)*(1-smooth(1.36,1.41,y))
 if a<.152 or y>1.388:return (x*width+torso_shift,y,z)
 q=np.array([a,y,z])
 if y<1.075:
  q0=q.copy();q=relax_hand(q,s)
  axis=unit(W-E);project=float(np.dot(q0-W,axis))
  tw=smooth(-.123,.023,project)*(1-smooth(1.045,1.075,y))
  q=W+rod_rot(q-W,axis,(.23 if s>0 else -.34)*tw)
 # Shared pivot and blend at the elbow; same deformation applied to body and garment.
 f=smooth(.271,.397,a)
 q=E+rx(f*(.84 if s>0 else .62))@(q-E)
 f=smooth(.151,.255,a)
 q=A+rz((-.467 if s>0 else -.451)*f)@(q-A)
 # Neutral wrist: arm hangs outside the hip and turns the palm towards the seam.
 q[0]-=.017*smooth(1.02,1.27,y)
 q[0]=s*q[0]+torso_shift
 q[2]+=(-.010 if s>0 else .017)*smooth(.24,.45,a)
 return q
def meshpart(name,faces,points,ma,paint):
 ids=sorted(set(i for f in faces for i in f))
 index={n:i for i,n in enumerate(ids)}
 return obj(name,[points[i] for i in ids],[tuple(index[i] for i in f) for f in faces],ma,[paint(i) for i in ids])
arm_dir=(W-E)/np.linalg.norm(W-E)
def station(p):
 x,y,z=p
 return float(np.dot((abs(x),y,z)-W,arm_dir))
def cut_shirt(p):
 x,y,z=p
 neck=1.374-(.026+.021*M.exp(-(x/.024)**2))*smooth(.019,.090,z)
 return min(max(neck-y,(abs(x)-.082)*.97),max(.273-abs(x),-.032-station(p)),y-.854,1.405-y)
def cut_pants(p):
 x,y,z=p
 return min(y-.431,.910-y,.223-abs(x))
def cut_skin(p):
 x,y,z=p
 return max(min(y-1.308,.120-abs(x),.014-cut_shirt(p)),min(abs(x)-.337,station(p)+.068,y-.80),.450-y)
# Clip the actual faces. Sharing intersection vertices avoids ragged, stair-stepped neck and pant hems.
def clipped(faces,fun):
 P=[p.copy() for p in V]; cache={};fout=[]
 vals=np.asarray([fun(p) for p in V])
 for f in faces:
  ix=[]
  for a,b in zip(f,f[1:]+f[:1]):
   va,vb=vals[a],vals[b]
   if va>=0: ix.append(a)
   if (va>=0)!=(vb>=0):
    k=tuple(sorted((a,b)))
    if k not in cache:
     lo=0;hi=1; A0=P[a];B0=P[b]
     for step in range(14):
      t=(lo+hi)*.5
      if (fun(A0+(B0-A0)*t)>=0)==(va>=0):lo=t
      else:hi=t
     cache[k]=len(P);P.append(A0+(B0-A0)*((lo+hi)*.5))
    ix.append(cache[k])
  if len(ix)>=3:fout.append(ix)
 return np.asarray(P),fout
def skinpaint(i):
 x,y,z=SV[i];a=abs(x)
 if y>1.37:
  mouth=M.exp(-((y-(1.461+.003*M.cos(x*90)))/.0052)**2-(a/.023)**4)*smooth(.127,.149,z)
  beard=.49*M.exp(-((y-1.449)/.014)**2-(a/.036)**2)*smooth(.095,.141,z)
  socket=.20*M.exp(-((y-1.529)/.011)**2-((a-.034)/.018)**2)*smooth(.115,.146,z)
  cheek=.24*M.exp(-((y-1.49)/.022)**2-((a-.043)/.020)**2)*smooth(.085,.141,z)
  ear=.64*smooth(.064,.088,a)*M.exp(-((y-1.505)/.031)**2)
  dark=max(mouth*.75,beard,socket,ear*.4)
  c=ccol(('a8744f','874c37'),cheek+ear*.47+mouth*.38)
  c=tuple(v*(1-dark*.24) for v in c)
  # Light on dorsal plane and nose, not a baked hard highlight.
  g=.92+ .115*(.5+.5*M.sin(44*y+26*z+40*x)*M.cos(31*x-25*z))
  return tuple(k*g for k in c)
 return ccol(('b37d52','915d40'),.25+.20*(.5+.5*M.sin(24*y+30*x+17*z)))
def wear(i, which):
 x,y,z=(QV if which=='shirt' else PV)[i];q=.48+.24*M.sin(17*x+13*y)*M.cos(28*z-7*y)+.13*M.sin(81*x+36*y+30*z)+.09*M.cos(310*x+194*z)*M.cos(354*y)
 return ccol(('536c6d','354b4e') if which=='shirt' else ('454344','242a31'),q)
def inflate(p,which):
 x,y,z=p;s=1 if x>=0 else -1
 if which=='shirt':
  # Outer displacement is strongest over loose body panels, not at cuff and collar.
  a=abs(x); upper=smooth(1.22,1.385,y)
  arm=smooth(.165,.274,a) if y>.84 else 0
  if arm>0:
   P=np.array((a,y,z))
   def near(p0,p1):
    d=p1-p0
    return p0+d*clamp(float(np.dot(P-p0,d)/np.dot(d,d)))
   lo=near(A,E);hi=near(E,W)
   ac=lo if np.linalg.norm(P-lo)<np.linalg.norm(P-hi) else hi
  else:ac=(0,y,.007)
  k=.009+.013*(1-upper)+.0013*M.sin(y*78+x*104)
  if arm>.1:k=mix(k,.0125+.002*M.sin(y*94+z*66),arm)
  torso=Vector((x,0,z-.002)); ar=Vector((a-ac[0],y-ac[1],z-ac[2]))
  torso.normalize();ar.normalize()
  vx=mix(torso.x,s*ar.x,arm);vy=arm*ar.y;vz=mix(torso.z,ar.z,arm)
  chest=.0085*M.exp(-((y-1.25)/.059)**2)*(1-smooth(.125,.234,a))*smooth(.061,.102,z)
  flank=.011*M.exp(-((y-1.04)/.116)**2)*smooth(.073,.139,a)*(1-arm)
  g=arm*.0017*M.exp(-((a-.330)/.069)**2)*(M.sin(142*a+7*z)+.38*M.sin(229*a+50*z))
  shrink=arm*.10*M.exp(-((a-.282)/.107)**2)
  radial=np.array((s*(a-ac[0]),y-ac[1],z-ac[2]))
  return np.asarray((x+(k+g)*vx+s*flank,y+(k+g)*vy,z+(k+g)*vz-chest))-shrink*radial
 ys=[.431,.46,.49,.52,.55,.58,.61,.64,.67,.70,.73,.76,.79,.82,.85]
 midx=[.153,.140,.135,.132,.128,.124,.121,.116,.107,.105,.100,.093,.086,.084,.079]
 midz=[.000,.010,.020,.023,.024,.024,.021,.024,.025,.023,.021,.016,.007,.006,.006]
 rx0=[.051,.054,.054,.057,.060,.063,.070,.076,.080,.082,.082,.086,.085,.081,.076]
 rz0=[.060,.058,.060,.060,.063,.068,.074,.077,.081,.083,.085,.088,.095,.104,.106]
 x0=float(np.interp(y,ys,midx));z0=float(np.interp(y,ys,midz))
 u=(abs(x)-x0)/float(np.interp(y,ys,rx0));v=(z-z0)/float(np.interp(y,ys,rz0))
 th=M.atan2(v,u)
 # Increase ease below the thigh instead of reproducing calf/knee muscles.
 ur=float(np.interp(y,ys,[.068,.068,.069,.070,.073,.076,.080,.084,.085,.086,.086,.088,.089,.089,.087]))
 vr=float(np.interp(y,ys,[.067,.069,.069,.073,.077,.080,.082,.085,.088,.090,.092,.095,.103,.111,.112]))
 folds=(.0025*M.sin(105*y+2*th)+.002*M.sin(137*y-3*th))*M.exp(-((y-.488)/.086)**2)
 folds+=.0015*M.cos(th*4+y*7)
 xx=s*(x0+(ur+folds)*M.cos(th));zz=z0+(vr+folds)*M.sin(th)
 k=.0075+.0016*M.sin(y*67+x*29)
 baseX=x+s*k*clamp((abs(x)-x0)/.059,-1,1);baseZ=z+k*clamp((z-z0)/.065,-1,1)
 ease=.88*(1-smooth(.704,.815,y))
 tuck=smooth(.835,.870,y)*.14
 return np.asarray((mix(baseX,xx,ease)*(1-tuck),y,mix(baseZ,zz,ease)*(1-tuck)))
SV,SF=clipped(F,cut_skin); QV,QF=clipped(F,cut_shirt); PV,PF=clipped(F,cut_pants)
SP=np.array([inflate(v,'shirt') for v in QV]); PP=np.array([inflate(v,'pants') for v in PV])
sortedbody=np.array([pose(v) for v in SV]); sortedshirt=np.array([pose(v) for v in SP]); sortedpants=np.array([pose(v) for v in PP])
b=meshpart('Mặt, tay và chân',SF,sortedbody,skin,skinpaint)
q=meshpart('Áo bà ba',QF,sortedshirt,shirt,lambda i:wear(i,'shirt'))
w=meshpart('Quần xắn gối',PF,sortedpants,pant,lambda i:wear(i,'pants'))
# Smoothed borders follow garment topology and catch light like stitched cloth.
def borders(fs):
 ed=Counter(tuple(sorted((a,f[(i+1)%len(f)]))) for f in fs for i,a in enumerate(f))
 adj=defaultdict(set)
 for (a,b),n in ed.items():
  if n==1:adj[a].add(b);adj[b].add(a)
 seen=set()
 for p in adj:
  if p in seen:continue
  seq=[];k=p
  while k not in seen:
   seq.append(k);seen.add(k)
   cand=[j for j in adj[k] if j not in seen]
   if not cand:break
   k=cand[0]
  if len(seq)>5:
   if p in adj[seq[-1]]:seq.append(p)
   yield seq
for j,seq in enumerate(borders(QF)):
 a=SP[seq].mean(axis=0)
 tube('Viền áo %d'%j,sortedshirt[seq],.0017 if a[1]>1.11 else .0031,trim,6)
for j,seq in enumerate(borders(PF)):
 if PP[seq,1].mean()<.6:
  pts=sortedpants[seq]
  tube('Nếp cuộn gấu %d'%j,pts,.007,strap,10)
  tube('Mép gấu %d'%j,[(x,y+.011,z) for x,y,z in pts],.005,strap,8)
front=BVHTree.FromPolygons([Vector(p) for p in sortedshirt],QF)
head=BVHTree.FromPolygons([Vector(p) for p in sortedbody],SF)
def project(x,y,tr=front,offset=.001):
 p,*_=tr.ray_cast(Vector((x,y,.6)),Vector((0,0,-1)),1)
 return (x,y,(p.z if p else .07)+offset)
# Central seam, buttonhole impressions, two patch pockets.
tube('Nẹp cài khuy',[project(.007,y,offset=.0028) for y in np.linspace(.884,1.315,34)],.0039,trim,8)
for j,y in enumerate([.947,1.024,1.101,1.178,1.255,1.311]):
 p=project(.008,y,offset=.006)
 ball('Nút áo %d'%j,p,(.0065,.0065,.0024),button,16,8)
 for d in [-.0016,.0016]:
  ball('Lỗ khuy',(p[0]+d,p[1],p[2]+.0021),(.00086,.00086,.0006),buttonDark,8,5)
for s in [-1,1]:
 rings=[]; cols=[]
 for j in range(10):
  t=j/9; row=[]
  for i in range(14):
   u=i/13;x=s*(.057+u*.081)
   y=.929+t*.099+.006*(u-.5)*s+.006*(1-t)**6*M.cos(2*M.pi*u)
   row.append(project(x,y,offset=.004+.004*M.sin(t*M.pi)*M.sin(u*M.pi)))
   cols.append(ccol(('597276','354d51'),.4+.2*M.sin(8*u+3*t)+.1*M.cos(13*t)))
  rings.append(row)
 patch('Túi áo trước',rings,shirt,cols,rev=s<0)
 for edge in [rings[0],rings[-1],[r[0] for r in rings],[r[-1] for r in rings]]:
  tube('Đường chỉ túi',edge,.00125,trim,6)
# Dark-brown eyeball centers and embedded eyes; localized eyebrow strokes.
for s in [-1,1]:
 c=(s*.0309,1.5297,.1184)
 ball('Mắt',c,(.0145,.0141,.0145),eyeS,32,17)
 gr=[]; ci=[]
 for j in range(8):
  t=j/7*.00505
  row=[]
  for i in range(49):
   a=i/48*M.tau;x=t*M.cos(a);y=t*M.sin(a)
   z=c[2]+.01455*M.sqrt(max(.01,1-(x/.0145)**2-(y/.0141)**2))
   row.append((c[0]+x,c[1]+y+.0001,z+.0003))
   ci.append(linear('1f1511') if j<=2 else ccol(('523a21','2c2016'),.7+.22*M.cos(a*17+j*.54)))
  gr.append(row)
 patch('Mống mắt và đồng tử',gr,iris,ci,rev=True)
 browpts=[project(s*(.012+.041*t),1.548+.0033*M.sin(t*M.pi)-.0045*t,head,.0006) for t in np.linspace(0,1,15)]
 tube('Chân mày',browpts,[.0014*max(.22,M.sin((j+.9)/16*M.pi)**.8) for j in range(15)],brow,6)
# Hair follows the actual forehead and skull outline, with a subtly uneven side part.
rings=[];cols=[]
hc=Vector((0,1.553,.042))
for j in range(38):
 t=.001+.999*j/37;row=[]
 for i in range(129):
  a=i/128*M.tau;g=M.cos(a);sx=M.sin(a)
  edge=1.28+.58*(1-g)/2-.071*abs(sx)**6+.096*M.sin(a-.27)*max(0,g)**1.1+.028*M.sin(a*5)-.010*M.sin(a*17)
  phi=t*edge
  sweep=a+.68*(1-t)+.11*M.cos(t*2+1)
  direction=Vector((.72*M.sin(phi)*sx,.91*M.cos(phi),M.sin(phi)*g)).normalized()
  hit,*_=head.ray_cast(hc+direction*.20,-direction,.22)
  hit=hit or hc+direction*.080
  wave=(.00083*M.sin(29*sweep)+.00050*M.sin(52*sweep+5*t))*M.sin(phi)**.60
  ins=hit+direction*(.0021+.0070*(1-t)**.71+wave)
  row.append(tuple(ins))
  tint=.48+.17*M.sin(31*sweep+2*t)+.107*M.cos(79*sweep)+.045*M.sin(131*sweep)
  cols.append(ccol(('241e19','13151a'),tint))
 rings.append(row)
patch('Tóc ngắn rẽ ngôi',rings,hair,cols)
# Shoulder scarf: one draped cloth strip, fine checkered variation and fringe.
guide=[(-.127,1.108,.131),(-.124,1.178,.137),(-.125,1.244,.120),(-.130,1.309,.080),(-.134,1.355,.046),(-.137,1.381,.004),(-.143,1.353,-.047),(-.147,1.290,-.093),(-.150,1.202,-.112),(-.153,1.108,-.099),(-.154,1.090,-.109)]
# Catmull-Rom interpolation for soft drape; checker pattern follows woven cloth.
def cr(points,t):
 t=clamp(t)*float(len(points)-1);i=min(int(t),len(points)-2);f=t-i
 a,b,c,d=map(np.asarray,[points[max(i-1,0)],points[i],points[i+1],points[min(i+2,len(points)-1)]])
 return .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f*f*f)
rs=[]; cs=[]
for j in range(130):
 t=j/129;p=cr(guide,t);rs.append([])
 for i in range(32):
  u=i/31;xx=(u-.5)*(.067+.012*M.sin(11*t))
  offset=.006*M.sin(u*3*M.pi)+.003*M.sin(u*8*M.pi+4*t)
  x,y,z=(p[0]+xx,p[1]+offset*.42-.007*(u-.5)*M.cos(5*t),p[2]+offset*(1 if t<.55 else -1))
  if t<.48 and y<1.376:
   hit,*_=front.ray_cast(Vector((x,y,.40)),Vector((0,0,-1)),.60)
   if hit:z=max(z,hit.z+.0061+abs(offset)*.36)
  if t>.56 and y<1.376:
   hit,*_=front.ray_cast(Vector((x,y,-.40)),Vector((0,0,1)),.61)
   if hit:z=min(z,hit.z-.0061-abs(offset)*.36)
  coord=(x,y,z)
  rs[-1].append(coord)
  check=(.5 if M.floor(t*27)%2 else 0)+(.5 if M.floor(u*8)%2 else 0)
  check=clamp(check+.08*M.sin(i*7.13+j*2.3))
  if i<2 or i>29: check=.17 if i in (0,31) else .68
  cs.append(ccol(('393d39','c1ad8b'),check))
patch('Khăn rằn vắt vai',rs,scarf,cs)
for sign,edge in [(1,rs[0]),(-1,rs[-1])]:
 for j in range(1,len(edge)-1,2):
  x,y,z=edge[j];l=R.uniform(.006,.015)
  tube('Tua khăn',[(x,y,z),(x+R.uniform(-.003,.003),y-l*.57,z+sign*.001),(x+R.uniform(-.004,.004),y-l,z+sign*.003)],.00049,trim,5)
# A continuous pose pass in model coordinates. All seams, skin, hair and scarf follow
# the same deformation rather than translating independently from the skeleton.
def tracks(y, keys):
 for (ly,lv),(hy,hv) in zip(keys,keys[1:]):
  if y<=hy:return mix(lv,hv,smooth(ly,hy,y))
 return keys[-1][1]
def upper_pose(x,y,z):
 # The hips lean over the planted left foot; the shoulders counter-rotate.
 shift=tracks(y,[(.82,.053),(.96,.056),(1.12,.067),(1.275,.074),(1.43,.063),(1.70,.067)])
 phi=tracks(y,[(.82,.105),(.96,.080),(1.17,-.065),(1.30,-.136),(1.45,-.110),(1.68,-.110)])
 pivot=.024
 twistx=x*M.cos(phi)+(z-pivot)*M.sin(phi)
 twistz=-x*M.sin(phi)+(z-pivot)*M.cos(phi)+pivot
 tilt=tracks(y,[(.82,.118),(.98,.055),(1.16,-.054),(1.28,-.152),(1.43,-.080),(1.68,-.046)])
 return np.array((twistx+shift, y+tilt*x, twistz+.013))
def leg_pose(x,y,z):
 # One knee is soft. The planted foot stays flat; the other is set back with
 # a small heel raise about the forefoot, not moved up as a rigid block.
 side=smooth(-.108,.108,x)
 ax=tracks(y,[(0,-.027),(.12,-.028),(.43,-.008),(.63,.021),(.79,.044),(.88,.052)])
 bx=tracks(y,[(0,-.034),(.13,-.033),(.45,.012),(.63,.025),(.79,.043),(.88,.052)])
 az=float(np.interp(y,[0,.12,.45,.64,.87],[.026,.026,.012,.008,.012]))
 bz=float(np.interp(y,[0,.12,.45,.60,.78,.87],[-.048,-.044,.020,.025,.010,.012]))
 ay=tracks(y,[(0,0),(.17,0),(.50,.005),(.72,.010),(.88,.014)])
 by=tracks(y,[(0,0),(.15,0),(.39,-.014),(.59,-.020),(.76,-.014),(.88,-.010)])
 foot=1-smooth(.045,.145,y)
 # Rotate the staggered foot farther out, retaining toe and heel shape.
 toefoot=foot*(z-.012)*.11
 freeLift=foot*.089*max(0,.119-z)
 return np.array((x+mix(bx,ax,side)+mix(-toefoot,.36*toefoot,side),y+mix(by+freeLift,ay,side),z+mix(bz,az,side)))
def whole(x,y,z,part):
 if part=='entire_skin':
  if y<.52:return leg_pose(x,y,z)
  if y<1.11:part='sleeve'
 if part=='trousers':
  x-=M.copysign(.009*smooth(.109,.180,abs(x))*M.exp(-((y-.754)/.087)**2),x)
  b=smooth(.770,.910,y)
  return (1-b)*leg_pose(x,y,z)+b*upper_pose(x,y,z)
 if part=='sleeve' or (y<.95 and abs(x)>.177):
  base=upper_pose(x,max(.92,y),z);base[1]-=max(0,.92-y)
  return base
 return upper_pose(x,y,z)
for ob in [o for o in bpy.context.scene.objects if o.type=='MESH']:
 mw=ob.matrix_world.copy();inv=mw.inverted_safe()
 kind='entire_skin' if ob==b else 'trousers' if (ob==w or ob.name.startswith(('Mép gấu','Nếp cuộn gấu'))) else 'other'
 for vert in ob.data.vertices:
  world=mw@vert.co
  pos=whole(world.x,world.z,-world.y,kind)
  vert.co=inv@Vector(bl(pos))
 ob.data.update()
# Put the supporting sole exactly on the floor, leaving the free heel up.
footz=[(o.matrix_world@v.co).z for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('Mặt, tay và chân') for v in o.data.vertices if (o.matrix_world@v.co).x>0 and (o.matrix_world@v.co).z<.13]
base=min(footz) if footz else 0
for o in list(bpy.context.scene.objects):o.location.z-=base
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(out/'nam-nong-dan-v3.glb'),export_format='GLB',use_selection=True,export_apply=True,export_vertex_color='ACTIVE')
if '--preview' in sys.argv:
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=26;sc.cycles.use_denoising=False
 sc.render.resolution_x=940;sc.render.resolution_y=960;sc.render.resolution_percentage=100
 sc.world=bpy.data.worlds.new('Môi trường');sc.world.use_nodes=True
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.67,.74,.80,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.52
 ground=mat('Nền xem','c3bfae')
 bpy.ops.mesh.primitive_plane_add(size=30);bpy.context.object.data.materials.append(ground)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for pos,power,size,color in [((-2.6,-3.8,4),470,3.4,(1,.91,.82)),((2.8,-2,2.7),145,2.7,(.78,.88,1)),((1.4,1,3.6),200,1.8,(1,.96,.87))]:
  bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,.86))
 def render(p,target,r,path):
  bpy.ops.object.camera_add(location=p);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=r;aim(c,target);sc.camera=c
  sc.render.filepath=str(out/path);bpy.ops.render.render(write_still=True)
 render((1.50,-6.6,1.82),(.043,0,.825),1.92,'front-v3.png')
 render((-.045,-6.0,1.09),(.043,0,.825),1.92,'ortho-v3.png')
 render((6.0,-.07,1.58),(0,0,.825),1.91,'side-v3.png')
 sc.render.resolution_x=780;sc.render.resolution_y=780
 render((.39,-3.5,1.69),(.065,-.035,1.50),.36,'portrait-v3.png')
 render((1.7,5.2,1.7),(0,0,.85),1.94,'back-v3.png')

 render((1.8,-1.8,.95),(.249,-.035,.80),.39,'hand-v3.png')
 render((-1.8,-1.8,.95),(-.125,-.08,.825),.39,'other-hand-v3.png')
