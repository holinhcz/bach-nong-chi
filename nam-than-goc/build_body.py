"""Blender batch generator. Input asset provenance: MakeHuman core CC0. See README."""
import sys, math as M, random, json, os
from pathlib import Path
from collections import Counter, defaultdict
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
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
clay=mat('Đất nặn nâu ấm','a68e7c',.83)
eye=mat('Mắt cùng tông đất nặn','968271',.80)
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
 t=smooth(.208,.266,q[2]);d=dst-wrist; u=unit(FINGERS[2,3]-wrist);du=u*np.dot(d,u)
 dst=wrist+du*(1-.085*t)+(d-du)*(1-.070*t)
 return q+(dst-q)*smooth(.379,.410,q[0])*(1-smooth(1.019,1.030,q[1]))
# Anatomical targets in metres before the final height normalization. Upper arm and
# forearm use independent rigid frames, joined smoothly around the physical elbow.
SA=np.array([.153,1.313,.009])
SE=np.array([.213,1.055,.020])
SW=np.array([.249,.809,.043])
def frame(src0,src1,dst0,dst1):
 ds=src1-src0;dt=dst1-dst0
 q=Vector(ds).rotation_difference(Vector(dt))
 r=np.array(q.to_matrix());u=unit(ds);stretch=(np.linalg.norm(dt)/np.linalg.norm(ds)-1)
 return (dst0,src0,r,u,stretch)
FR1=frame(A,E,SA,SE);FR2=frame(E,W,SE,SW)
def place(q,f,width=1.):
 dest,src,r,u,st=f
 d=q-src; ax=np.dot(d,u)*u
 return dest+r@(ax*(1+st)+(d-ax)*width)
def centerline(x,y,z):
 chest=smooth(1.04,1.201,y)*(1-smooth(1.33,1.408,y))
 pelvis=M.exp(-((y-.887)/.120)**2)
 return np.array((x*(1-.039*chest-.043*pelvis),y+.006*chest,
  z-.014*chest*smooth(.035,.115,z)+.004*pelvis*smooth(.025,.085,z)))
def pose(p):
 x,y,z=p;s=1 if x>=0 else -1;a=abs(x)
 if y<.867 and a<.253:
  below=1-smooth(.40,.813,y)
  xx=x-s*.046*below
  # Calf tapers around its own long axis. The foot is not shortened or bent.
  calf=M.exp(-((y-.335)/.101)**2)*(1-smooth(.399,.459,y))*smooth(.094,.197,y)
  axis=s*(.145+(.182-.145)*clamp((.46-y)/.39)) -s*.046*below
  xx-=.095*calf*(xx-axis)
  zz=z-(z-.007)*.095*calf
  outward=.057*(1-smooth(.047,.14,y))
  shape=smooth(.090,.177,a)*M.exp(-((y-.788)/.120)**2)
  xx-=s*.0124*shape
  zz+=.0035*M.exp(-((y-.857)/.105)**2)*smooth(.053,.096,-z)
  leg=np.array((xx+s*outward*(z-.01),y,zz))
  return mix(leg,centerline(x,y,z),smooth(.780,.867,y))
 body=centerline(x,y,z)
 if a<.146 or y>1.390:return body
 q=np.array((a,y,z)); orig=q.copy()
 if y<1.055:q=relax_hand(q,s)
 blend=smooth(-.074,.071,np.dot(orig-E,unit(unit(E-A)+unit(W-E))))
 upper_t=smooth(.008,.061,q[0]-A[0])*(1-smooth(.148,.231,q[0]-A[0]))
 upper=place(q,FR1,.958+.033*upper_t)
 upper[0]+=.0112*upper_t
 # Keep width changes off the palm. Twist the forearm gradually toward a neutral wrist.
 f=smooth(-.158,.035,np.dot(orig-W,unit(W-E)))
 lower=place(q,FR2,mix(.93,1,f))
 axis=unit(SW-SE)
 twist=(.10 if s>0 else .065)*f
 lower=SW+rod_rot(lower-SW,axis,twist)
 arm=mix(upper,lower,blend)
 arm[0]*=s
 ax_window=M.exp(-((y-1.226)/.091)**2)
 k=smooth(.146+.015*ax_window,.263+.004*ax_window,a)*(1-smooth(1.345,1.391,y))
 res=mix(body,arm,k)
 # Raise the over-stretched axillary web without cutting the mesh or modifying the wrist.
 web=M.exp(-((a-.205)/.039)**2-((y-1.222)/.056)**2)
 web*=smooth(.144,.183,a)*(1-smooth(.237,.280,a))
 res[1]+=.020*web
 # Preserve natural front and back folds, not a single flat vertical sheet.
 zfold=M.exp(-((z-.013)/.041)**2)
 res[0]-=s*.0042*web*zfold
 return res
# Existing male head and proportions, sculpted as a single uncut resting body.
def form(p):
 x,y,z=pose(p)
 neck=(1-smooth(1.403,1.450,y))*smooth(1.345,1.386,y)*M.exp(-(x/.082)**6)
 head=smooth(1.413,1.466,y)
 # Muted anatomical detail at the pelvis for a clay study, beneath any future mesh.
 pubis=M.exp(-((abs(x)/.054)**4+((y-.822)/.037)**4))*smooth(.054,.098,z)
 z=mix(z,min(z,.091+.004*M.cos(x*42)),.91*pubis)
 # Restore a gentle side contour through the lower rib cage and shape the abdomen.
 rib=M.exp(-((y-1.13)/.10)**2)*smooth(.075,.142,abs(x))*(1-smooth(.154,.188,abs(x)))
 x+=M.copysign(.0048*rib,x)
 blade=M.exp(-((y-1.214)/.077)**2)*M.exp(-((abs(x)-.074)/.048)**2)*smooth(.031,.079,-z)
 z-=.0041*blade
 return np.array((x*(1-.112*neck+.025*head),y-.013*smooth(1.346,1.421,y),z-.004*neck-.011*smooth(1.350,1.463,y)))
points=np.array([form(v) for v in V])
# Local compensated smoothing over the shoulder/armpit topology only. The mask
# ends well above the wrist and leaves chest centre, head, and lower body intact.
adj0=[set() for _ in V]
for face0 in F:
 for idx,u in enumerate(face0):
  v=face0[(idx+1)%len(face0)];adj0[u].add(v);adj0[v].add(u)
lax=np.abs(V[:,0]);ly=V[:,1]
weights=np.array([smooth(.150,.190,x)*(1-smooth(.276,.333,x))*smooth(1.137,1.192,y)*(1-smooth(1.300,1.371,y))
 for x,y in zip(lax,ly)])
idx=np.flatnonzero(weights>.002)
for _ in range(7):
 for mul in (.48,-.24):
  updated=points.copy()
  for k in idx:
   ids=list(adj0[k])
   if ids:updated[k]+=(points[ids].mean(axis=0)-points[k])*(weights[k]*mul)
  points=updated
low=points[:,1].min(); scale=1.68/(points[:,1].max()-low)
def scaled(p):
 q=np.array(p)*scale;q[1]-=low*scale;return q
P=np.array([scaled(p) for p in points])
# The prior correction narrowed the upper arm in front view much more than in
# depth. Restore the lateral cross-section above the elbow, not the axillary web.
for i,(x,y,z) in enumerate(P.copy()):
 a=abs(x);sg=1 if x>=0 else -1
 wave=smooth(1.117,1.204,y)*(1-smooth(1.254,1.309,y))
 limit=float(np.interp(y,[1.13,1.19,1.24,1.28,1.31],[.155,.157,.160,.153,.151]))
 arm=smooth(limit+.006,limit+.017,a)*smooth(.174,.229,abs(V[i,0]))
 if wave*arm<.0001:continue
 xc=float(np.interp(y,[1.12,1.17,1.22,1.25,1.28,1.31],[.217,.213,.207,.202,.196,.191]))
 dx=(a-xc)*.25*arm*wave
 if dx<0:dx*=smooth(limit+.007,limit+.020,a)
 profile=float(np.interp(y,[1.10,1.13,1.16,1.19,1.22,1.25,1.28,1.315],
    [1,.96,.917,.973,1.068,1.085,1.038,1]))
 P[i,0]=sg*(a+dx+(a+dx-xc)*(profile-1)*arm)
 # The original deficit was in width, so avoid making the biceps too deep.
 depth=smooth(1.105,1.161,y)*(1-smooth(1.265,1.319,y))
 P[i,2]=z-(z-.019)*.066*depth*arm

# Rebuild the upper shoulder-to-arm transition, not just the middle biceps.
# The broad envelope fills the tapers around the deltoid insertion while the
# inner correction stays on the upper arm side of the axillary fold.
baseline=P.copy()
delta=np.zeros_like(P)
mask=np.zeros(len(P))
for i,(x,y,z) in enumerate(baseline):
 a=abs(x);sg=1 if x>=0 else -1
 raw=abs(V[i,0])
 start=smooth(1.082,1.161,y)
 end=1-smooth(1.325,1.384,y)
 envelope=M.exp(-((y-1.290)/(.066 if y>1.29 else .064))**2)*start*end
 if envelope<.00001:continue
 lateral=smooth(.174,.226,a)*smooth(.185,.225,raw)
 # Shift the lateral outline, distributing volume around the front and back of
 # the upper arm. Do not fill the rib cage-side center of the armpit.
 wall=smooth(.202,.239,a)
 inner=smooth(.209,.239,raw)*(1-smooth(.185,.222,a))
 fold=M.exp(-((y-1.245)/.050)**2)*smooth(1.117,1.194,y)*(1-smooth(1.259,1.310,y))
 delta[i,0]=sg*(envelope*lateral*(.0035+.0135*wall)-.0075*inner*fold)
 davg=.012+.031*clamp((1.27-y)/.19)
 polarization=M.tanh((z-davg)/.034)
 delta[i,2]=.0075*envelope*lateral*polarization
 mask[i]=start*end*smooth(.167,.22,raw)
# Smooth the displacement field, not the surface: avoid shrinking the axilla.
for _ in range(5):
 update=delta.copy()
 for i in np.flatnonzero(mask>.01):
  update[i]+=(delta[list(adj0[i])].mean(axis=0)-delta[i])*.38*mask[i]
 delta=update
P+=delta

# One-arm fit: separate the connected source patch at a closed shoulder ring,
# sculpt that patch on its own, then weld back to the body with the shared ring.
candidate=[i for i,f in enumerate(F) if V[f,0].mean()>.159]
touch=defaultdict(set)
for i in candidate:
 for k in F[i]:touch[k].add(i)
face_arm=set()
stack=[max(candidate,key=lambda i:V[F[i],0].mean())]
while stack:
 i=stack.pop()
 if i in face_arm:continue
 face_arm.add(i)
 for k in F[i]:stack.extend(touch[k]-face_arm)
patch_faces=[F[i] for i in sorted(face_arm)]
edge_use=Counter(tuple(sorted((a,b))) for f in patch_faces for a,b in zip(f,f[1:]+f[:1]))
border=defaultdict(list)
for (a,b),count in edge_use.items():
 if count==1:border[a].append(b);border[b].append(a)
assert len(border)>20 and all(len(adj)==2 for adj in border.values())
ring=[min(border)]
while len(ring)<len(border):
 ring.append(next(k for k in border[ring[-1]] if k not in ring))
assert ring[0] in border[ring[-1]]
ids=sorted({i for f in patch_faces for i in f})
arm_pts=P[ids].copy()
sub={j:i for i,j in enumerate(ids)}
arm_faces=[[sub[i] for i in f] for f in patch_faces]
# Build the medial half as a rounded oval: add volume below the fold and blend
# toward the front/back of the arm. Let the lateral half keep its V4 contour.
for n,i in enumerate(ids):
 x,y,z=arm_pts[n]
 cx=float(np.interp(y,[1.12,1.18,1.23,1.27,1.31],[.216,.212,.209,.208,.204]))
 cy=float(np.interp(y,[1.12,1.18,1.24,1.30],[.029,.022,.013,.009]))
 rho=(cx-x)/.046
 medial=smooth(.04,.92,rho)
 limb=smooth(.163,.198,V[i,0])
 fullness=smooth(1.094,1.205,y)*(1-smooth(1.260,1.306,y))
 # The inner cap is round across depth rather than a flat vertical sheet.
 dome=M.exp(-((z-cy)/.035)**2)
 arm_pts[n,0]-=.010*(.44+.56*dome)*medial*limb*fullness
 side=clamp((z-cy)/.044,-1,1)
 arm_pts[n,2]+=.0046*side*medial*fullness*limb
# Ease the matching armpit saddle into the body and arm seam. The torso-facing
# wall withdraws locally so that added medial volume does not close the gap.
base=P.copy()
P[ids]=arm_pts
for i,(x,y,z) in enumerate(base):
 if not (.125<x<.213 and 1.165<y<1.347):continue
 raw=V[i,0]
 yhead=M.exp(-((y-1.281)/.058)**2)
 open_fold=smooth(.120,.159,x)*(1-smooth(.168,.194,x))*(1-smooth(.159,.185,raw))
 deep=M.exp(-((z-.013)/.063)**4)
 P[i,0]-=.0135*yhead*open_fold*deep
 apex=M.exp(-((raw-.170)/.024)**2-((y-1.286)/.026)**2-((z-.008)/.057)**4)
 P[i,1]+=.016*apex
# Smooth the new fold field across the common border without re-sculpting the
# surrounding mesh. Writing one shared vertex per original ID welds the join.
ww=np.array([smooth(.127,.160,x)*(1-smooth(.184,.214,x))*smooth(1.166,1.232,y)*(1-smooth(1.294,1.351,y))
  for x,y,z in base])
for _ in range(5):
 nxt=P.copy()
 for i in np.flatnonzero(ww>.001):
  nxt[i]+=(P[list(adj0[i])].mean(axis=0)-P[i])*.31*ww[i]
 P=nxt
assert np.array_equal(P[base[:,0]<=0],base[base[:,0]<=0])
assert np.array_equal(P[base[:,0]>=.216],base[base[:,0]>=.216])
# Use the revised round medial section on both arms, independent of the pose.
# Match source topology mirrored across the body centerline; preserve the
# individual hand shape rather than replacing it.
ref=KDTree(len(V))
for i,v in enumerate(V):ref.insert(Vector(v),i)
ref.balance()
for i in np.flatnonzero((P!=base).any(axis=1)):
 x,y,z=V[i]; _,j,err=ref.find(Vector((-x,y,z)))
 assert err<.0003,(i,j,err)
 P[j]=base[j]+(P[i]-base[i])*np.array((-1,1,1))
# Repose the paired arms as one anatomical unit. The illustrated reference
# has a visible gap into the waist, not just a local bump at the armpit.
arm_source=V.copy()
def swing(y):
 # Shoulder stays in place; then a continuous outward trajectory to the wrist.
 return .018*smooth(1.303,1.112,y)+.026*smooth(1.178,.889,y)
for i,(x,y,z) in enumerate(P.copy()):
 a=abs(arm_source[i,0])
 if a<.135 or y<.63 or y>1.347:continue
 # Source-space arm isolation prevents any pulling of the rib cage/upper leg.
 branch=smooth(.165,.214,a)
 handclear=smooth(.216,.264,a) if y<.94 else 1.
 load=branch*handclear*(1-smooth(1.274,1.346,y))
 dx=swing(y)*load
 if dx<1e-8:continue
 P[i,0]+=M.copysign(dx,x)
 # Rotation around the shoulder raises the wrist slightly; keep the hand
 # together so the fingers and wrist do not stretch under the transform.
 P[i,1]+=.003*smooth(1.24,.90,y)*load
if '--inspect' in sys.argv:
 np.savez(out/'body-v6.npz',P=P,V=V,baseline=base)
 (out/'faces.json').write_text(json.dumps(F))

model=obj('NAM_BODY — lưới thân nguyên khối',P,F,clay)
# Keep the original topology editable and add no clothes, hair, hat, or accessories.
# Eyeballs are independent anatomy so they can be rigged later.
for side in (-1,1):
 p=scaled(form((side*.0309,1.5297,.1184)))
 ball('NAM_EYE_L' if side>0 else 'NAM_EYE_R',p,np.array((.0145,.0141,.0145))*scale,eye,28,14)
# Validate connectivity and look for any major open waist/hip rings (not expected).
m=model.data
adj=[set() for v in m.vertices]
for edge in m.edges:
 a,b=edge.vertices;adj[a].add(b);adj[b].add(a)
todo={i for i,j in enumerate(adj) if j};sizes=[]
while todo:
 stack=[todo.pop()];count=0
 while stack:
  a=stack.pop();count+=1
  for b in adj[a]:
   if b in todo:todo.remove(b);stack.append(b)
 sizes.append(count)
assert len(sizes)==1 and sizes[0]==len(m.vertices),(sizes,len(m.vertices))
counts=Counter()
for f in F:
 for i,a in enumerate(f):
  b=f[(i+1)%len(f)];counts[tuple(sorted((a,b)))]+=1
open_edge_ids=[(a,b) for (a,b),n in counts.items() if n==1]
open_under_neck=[(a,b) for a,b in open_edge_ids if max(P[a,1],P[b,1])<1.40]
assert not open_under_neck,len(open_under_neck)
print('BODY CHECK',len(m.vertices),len(F),'connected components',sizes,'open edges below neck',len(open_under_neck))
# Guide heights are construction landmarks for this model, not a universal template.
def H(q):return round(float(scaled(form(q))[1]),3)
# Use the actual remapped limb pivots rather than reapplying the arm transform.
def armH(y):return round(float(scaled((0,y,0))[1]),3)
jaw=V[(abs(V[:,0])<.020)&(V[:,2]>.131)&(V[:,1]>1.402)&(V[:,1]<1.46)]
chin=round(float(min(scaled(form(p))[1] for p in jaw)),3)
landmarks={'height':1.680,'chin':chin,'shoulder_joint':armH(float(SA[1])),
 'elbow':armH(float(SE[1])),'wrist':armH(float(SW[1])),
 'knee':H((.1444,.4616,.019)),'hip_joint':H((.1025,.8594,-.0143)),
 'head_count':round(1.680/(1.680-chin),2),'body_vertices':len(P),'body_components':len(sizes)}
(out/'moc-ty-le-v6.json').write_text(json.dumps(landmarks,ensure_ascii=False,indent=2),encoding='utf-8')
bpy.context.scene.unit_settings.system='METRIC'
bpy.context.scene.unit_settings.scale_length=1.0
model['Mẫu thử']='Hai tay nắn đối xứng và mở nhẹ theo dáng mẫu.'
model['Rig']='Chưa rig; đây là bản duyệt tỷ lệ.'
model['Topology']='Body nguyên khối; không loại vùng thân, hông hay chân dưới quần áo.'
bpy.ops.object.select_all(action='DESELECT');model.select_set(True);bpy.context.view_layer.objects.active=model
bpy.context.scene.world=bpy.data.worlds.new('Studio')
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active.region_3d;v.view_distance=2.8;v.view_location=(0,0,.84);v.view_rotation=Quaternion((.704,.704,.064,.064)).normalized();v.view_perspective='ORTHO'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'nam-than-goc-v6.blend'))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=str(out/'nam-than-goc-v6.glb'),export_format='GLB',use_selection=True,export_apply=True)
if '--preview' in sys.argv:
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=29;sc.cycles.use_denoising=False
 sc.render.resolution_x=860;sc.render.resolution_y=960;sc.render.resolution_percentage=100
 sc.world.use_nodes=True
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.69,.74,.78,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.58
 ground=mat('Nền xem','c7c0ac')
 bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.002));bpy.context.object.data.materials.append(ground)
 def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
 for pos,power,size,color in [((-2.6,-3.8,4.1),450,3.8,(1,.92,.84)),((2.8,-2,2.7),145,2.9,(.83,.91,1)),((1.4,1,3.6),155,2,(1,.95,.88))]:
  bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;aim(o,(0,0,.86))
 def render(p,target,r,path):
  bpy.ops.object.camera_add(location=p);c=bpy.context.object;c.data.type='ORTHO';c.data.ortho_scale=r;aim(c,target);sc.camera=c
  sc.render.filepath=str(out/path);bpy.ops.render.render(write_still=True)
 render((0,-5,.84),(0,0,.84),1.93,'front.png')
 render((5,0,.84),(0,0,.84),1.93,'side.png')
 render((0,5,.84),(0,0,.84),1.93,'back.png')
 render((2,-5,1.37),(0,0,.84),1.93,'three-quarter.png')
 render((1,-4,1.38),(.02,0,1.24),.59,'shoulder-front.png')
 render((0,-4,1.24),(0,0,1.24),.60,'shoulder-straight.png')
 render((1,4,1.38),(.02,0,1.24),.59,'shoulder-back.png')
