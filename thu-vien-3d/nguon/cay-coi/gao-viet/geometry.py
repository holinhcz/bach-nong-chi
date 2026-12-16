"""Blender BVH checks. Near leaves are solids or blades. At mid distance sample
opaque portions of crossing faces. Far fans overlap by design. Verify anchors
and UVs at both game levels, including five wind poses."""
from mathutils.bvhtree import BVHTree
from pathlib import Path
import numpy as np,struct,json
files=sorted(Path('patch/thu-vien-3d/tep').glob('gao-*.glb'))
assert len(files)==15
def smooth(a,b,v):
 t=np.clip((v-a)/(b-a),0.,1.)
 return t*t*(3-2*t)
def sway(v):
 x,y,z=v.T
 if not t:return v
 h=y-1.
 flex=smooth(.45,1.85,y)
 a=.0061*np.sin(1.53*t)+.0024*np.sin(3.28*t)
 b=.0034*np.sin(1.11*t)+.0015*np.sin(2.62*t)
 roll=.0027*np.sin(2.03*t)
 return v+flex[:,None]*np.stack([a*h-z*roll,-.7*(x*a+z*b),b*h+x*roll],axis=1)
def pixels():
 import zlib
 view=g['bufferViews'][g['images'][1]['bufferView']]
 image=data[view['byteOffset']:view['byteOffset']+view['byteLength']]
 width,height=struct.unpack_from('>II',image,16)
 buf=np.frombuffer(zlib.decompress(image[41:-16]),'u1').reshape(height,-1)
 assert (buf[:,0]==0).all()
 return buf[:,4::4]
def clashes(key,other,inds):
 if not inds:return []
 # Intersect edges with triangles. Both UVs must land on opaque texels.
 v,f=geo(key);vv,ff=geo(other)
 a,b=np.array(inds).T
 x=v[f[a]].astype(float);y=vv[ff[b]].astype(float)
 def bary(p,xyz):
  origin=xyz[:,0:1,:];u=xyz[:,1]-xyz[:,0];v=xyz[:,2]-xyz[:,0]
  m=np.linalg.inv(np.stack((u,v,np.cross(u,v)),axis=1))
  uv=((p-origin)@m)
  return np.stack((1-uv[:,:,0]-uv[:,:,1],uv[:,:,0],uv[:,:,1]),axis=2),uv[:,:,2]
 def cuts(p,q):
  w,h=bary(p,q);d=np.roll(h,-1,axis=1)-h
  t=-h/np.where(abs(d)>1e-12,d,1)
  u=w+(np.roll(w,-1,axis=1)-w)*t[:,:,None]
  good=(abs(d)>1e-12)&(t>=0)&(t<=1)&(u.min(2)>=-1e-5)
  return p+(np.roll(p,-1,axis=1)-p)*t[:,:,None],good
 c,d=cuts(x,y);e,h=cuts(y,x)
 points=np.concatenate((c,e),axis=1);mask=np.concatenate((d,h),axis=1)
 ii=np.arange(len(points))
 start=points[ii,mask.argmax(1)]
 end=points[ii,np.argmax(np.linalg.norm(points-start[:,None,:],axis=2)*mask,axis=1)]
 samples=start[:,None,:]+(end-start)[:,None,:]*np.linspace(0,1,41)[None,:,None]
 ok=np.broadcast_to(mask.any(1)[:,None],samples.shape[:2]).copy()
 def visible(tri,face,kind):
  uv=bary(samples,tri)[0]@read(M[kind]['attributes']['TEXCOORD_0'])[face]
  i,j=np.floor(uv*np.array(alpha.shape[::-1])).astype(int).transpose(2,0,1)
  return alpha[j.clip(0,len(alpha)-1),i.clip(0,alpha.shape[1]-1)]>=82
 ok &= visible(x,f[a],key)
 if key==other:ok &= visible(y,ff[b],other)
 return list(zip(a[ok.any(1)].tolist(),b[ok.any(1)].tolist()))

reference={}
for t,file in [(t,f) for t in (0.,.5,2.1,3.9,5.3,8.7) for f in files]:
 print("wind",t,flush=True)
 raw=file.read_bytes();size=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+size]);data=raw[28+size:]
 def read(i):
  a=g['accessors'][i];b=g['bufferViews'][a['bufferView']]
  return np.frombuffer(data[b['byteOffset']:b['byteOffset']+b['byteLength']],{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 M={m['name']:m['primitives'][0] for m in g['meshes']}
 def geo(k):
  p=M[k];return sway(read(p['attributes']['POSITION'])),read(p['indices']).reshape(-1,3)
 def BV(v,f):return BVHTree.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
 ex=g['extras'];lod=ex['lod']
 print(file.name,ex,flush=True)
 stem=file.stem.split('-lod')[0]
 stats=tuple(ex[c] for c in ('compound','flowers','buds'))
 assert reference.setdefault(stem,stats)==stats
 for k in M:
  v,f=geo(k)
  assert np.isfinite(v).all() and f.max()<len(v)
  u,w,x=v[f].transpose(1,0,2)
  assert np.min(np.linalg.norm(np.cross(w-u,x-u),axis=1))>1.e-12,(file,k)
 if lod:
  alpha=pixels()
  assert alpha.max()==255 and alpha.min()==0
  for name in ['Leaves','Petals']:
   if name not in M:continue
   mat=g['materials'][M[name]['material']]
   assert mat['alphaMode']=='MASK' and mat['alphaCutoff']==.32 and mat['doubleSided']
   uv=read(M[name]['attributes']['TEXCOORD_0'])
   assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
   v,f=geo(name)
   assert len(v)==len(uv)
  if 'Leaves' in M:
   p,_=geo('Petioles');v,f=geo('Leaves')
   if lod==1:
    q=p.reshape(-1,4,3)[:,2:].mean(1)
    leaf=v.reshape(-1,5,6,3)[:,:,:2].mean(2)
    assert np.max(abs(leaf-q[:,None,:]))<1e-5
    if lod==1:
     bvh=BV(v,f)
     check=[(a,b) for a,b in bvh.overlap(bvh) if a<b and a//20!=b//20]
     hits=clashes('Leaves','Leaves',check)
     assert not hits,(file,hits[:4])
   else:
    q=p.reshape(-1,3,3)[:,2]
    assert np.max(abs(q-v.reshape(-1,4,3)[:,1:3].mean(1)))<1e-5
   assert len(q)==ex['compound']
  if 'Petals' in M:
   v,f=geo('Petals')
   nf=len(f)//ex['flowers']
   bvh=BV(v,f)
   check=[(a,b) for a,b in bvh.overlap(bvh) if a<b and a//nf!=b//nf]
   hits=clashes('Petals','Petals',check)
   assert not hits,(file,hits[:3])
   for name in ('Boughs','Twigs','Trunk'):
    check=bvh.overlap(BV(*geo(name)))
    hits=clashes('Petals',name,check)
    assert not hits,(file,name,hits[:2])
 if not lod and 'Leaves' in M:
  v,f=geo('Leaves')
  stride=len(v)//(ex['compound']*5)
  nf=len(f)//(ex['compound']*5)
  s=BV(v,f)
  pairs=[(a,b) for a,b in s.overlap(s) if a<b and a//nf!=b//nf and not (a//(5*nf)==b//(5*nf) and a%nf<([2,1,1][lod]) and b%nf<([2,1,1][lod]))]
  assert not pairs,(file,len(pairs))
  print('leaf hits',len(pairs),'different clusters',sum(a//(5*nf)!=b//(5*nf) for a,b in pairs),flush=True)
 if not lod and 'Petals' in M:
  v,f=geo('Petals')
  nf=len(f)//ex['flowers']
  s=BV(v,f)
  petals=nf//5
  hits=[(a,b) for a,b in s.overlap(s) if a<b and a//petals!=b//petals]
  print("intersecting petals",len(hits),flush=True)
  assert not hits
  for name in ('Boughs','Twigs','Trunk'):
   hits=s.overlap(BV(*geo(name)))
   assert not hits,(file,name,len(hits))
 # Branch and root groups should contact the trunk.
 trunk=BV(*geo('Trunk'))
 for name in ['Roots','Boughs']:
  assert trunk.overlap(BV(*geo(name))),name
