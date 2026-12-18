"""Separate nonadjacent bark faces locally without changing connectivity or branch tips.
Run once after generation, ahead of focus and contact checks.
"""
from pathlib import Path
import json,struct,sys
import numpy as np
from mathutils.bvhtree import BVHTree as BV
def refine(file):
 buf=bytearray(file.read_bytes())
 size=struct.unpack_from('<I',buf,12)[0]
 g=json.loads(buf[20:size+20])
 def read(i):
  a=g['accessors'][i];offset=size+28+g['bufferViews'][a['bufferView']]['byteOffset']
  return np.frombuffer(buf,dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*(3 if a['type']=='VEC3' else 1),offset=offset).reshape(-1,3)
 p=next(m['primitives'][0] for m in g['meshes'] if m['name']=='Trunk')
 P=read(p['attributes']['POSITION']);N=read(p['attributes']['NORMAL'])
 f=read(p['indices']).astype(int)
 V=P.astype(float)
 nb=[set() for _ in V]
 for i,j in zip(f.ravel(),np.roll(f,1,axis=1).ravel()):nb[i].add(j)
 fixed=set()
 for start,num,k in g['extras'].get('shoots',[]):
  fixed.update(range(start+(num-1)*k,start+num*k))
 def pairs(v):
  b=BV.FromPolygons(v.tolist(),f.tolist(),all_triangles=True)
  return [(i,j) for i,j in b.overlap(b) if i<j and set(f[i]).isdisjoint(f[j])]
 hits=pairs(V)
 if not hits:return
 original=len(hits)
 # Solve each spatially independent patch separately. Retain only passes
 # that improve the actual number of pairs inside that patch.
 for it in range(16):
  if not hits:break
  involved=np.unique(f[np.array(hits)])
  leader={i:i for i in involved}
  def find(i):
   while leader[i]!=i:
    leader[i]=leader[leader[i]];i=leader[i]
   return i
  def union(i,j):leader[find(i)]=find(j)
  for a,b in hits:
   for h in [a,b]:
    x,y,z=f[h];union(x,y);union(y,z)
   union(f[a,0],f[b,0])
  for i in involved:
   for j in nb[i]:
    if j in leader:union(i,j)
  groups={}
  for i in involved:groups.setdefault(find(i),set()).add(i)
  group={i:find(i) for i in involved}
  active=set(involved)
  for _ in range(3):
   for i in list(active):
    for j in nb[i]:
     if j not in active:group[j]=group[i];active.add(j)
     else:union(group[i],group[j])
  group={i:find(j) for i,j in group.items()}
  old={}
  for i,j in hits:
   z=group[f[i,0]];old[z]=old.get(z,0)+1
  candidate=V.copy()
  # Contract local folds along the short edges. Use a progressively
  # wider stencil on the long smooth side of a crossing.
  index=np.array(sorted(active-fixed))
  if not len(index):break
  row=np.array([i for i in index for j in nb[i]])
  col=np.array([j for i in index for j in nb[i]])
  t=np.zeros(len(V));t[involved]=1.
  for _ in range(2):
   t[index]=np.maximum(t[index],.52*np.bincount(row,t[col],len(V))[index]/np.bincount(row,minlength=len(V))[index])
  nsteps=[2,4,3,6][it%4]
  for _ in range(nsteps):
   diff=candidate[col]-candidate[row]
   w=np.maximum(np.linalg.norm(diff,axis=1),1.e-6)**[-.74,-.22,-1.,-.55][it%4]
   disp=np.stack([np.bincount(row,x*w,len(V))[index] for x in diff.T],1)/np.bincount(row,w,len(V))[index,None]
   candidate[index]+=t[index,None]*disp*(.415 if it%2 else .59)
  # Avoid moving the limb wholesale or shifting its attachments.
  offset=candidate[index]-P[index]
  candidate[index]=P[index]+offset*np.minimum(1.,.012/np.maximum(np.linalg.norm(offset,axis=1),1.e-9))[:,None]
  if it>=4:
   for a,b in hits:
    A=set(f[a]);B=set(f[b])
    for _ in range(2):
     A.update(set().union(*(nb[j] for j in A)));B.update(set().union(*(nb[j] for j in B)))
    if A&B:continue
    def side(ids):
     q=V[list(ids)];c=q.mean(axis=0)
     return c,np.linalg.eigh((q-c).T@(q-c))[1][:,-1]
    x,u=side(A);y,v=side(B);d=np.cross(u,v)
    d=d/max(1e-8,np.linalg.norm(d))
    if (x-y)@d<0:d=-d
    for C,sgn in [(A,1),(B,-1)]:
     q=list((C&active)-fixed)
     candidate[q]+=sgn*d*.00048
  # Revert local changes if they introduce new contacts or collapse a triangle.
  candidate=candidate.astype('f').astype(float)
  changed=pairs(candidate);loss={}
  for a,b in changed:
   for z in set(group[j] for j in [*f[a],*f[b]] if j in group):loss[z]=loss.get(z,0)+1
  a,b,c=candidate[f].transpose(1,0,2)
  for face in f[np.linalg.norm(np.cross(b-a,c-a),axis=1)<1e-11]:
   for i in face:
    if i in group:loss[group[i]]=1e9
  accept=[i for i in index if loss.get(group[i],0)<old[group[i]]]
  if accept:
   trial=V.copy();trial[accept]=candidate[accept]
   test=pairs(trial)
   if len(test)<len(hits):V=trial;hits=test
  elif it>8:break
 print(file.stem,original,'->',len(hits),flush=True)
 if len(hits)==original:return
 a,b,c=V[f].transpose(1,0,2)
 nf=np.cross(b-a,c-a)
 def unit(d):return d/np.maximum(np.linalg.norm(d,axis=1)[:,None],1.e-20)
 nn=np.zeros_like(V)
 for j in range(3):np.add.at(nn,f[:,j],unit(nf))
 idx=(np.linalg.norm(P-V,axis=1)>0)&(np.linalg.norm(nn,axis=1)>.01)
 N[idx]=unit(nn[idx]);P[:]=V
 acc=g['accessors'][p['attributes']['POSITION']]
 acc.update(min=P.min(axis=0).tolist(),max=P.max(axis=0).tolist())
 head=json.dumps(g,separators=(',',':')).encode()
 head+=b' '*(-len(head)%4)
 body=buf[20+size:]
 file.write_bytes(struct.pack('<4s4I',b'glTF',2,len(head)+len(body)+20,len(head),0x4e4f534a)+head+body)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for name,_,_ in json.loads(Path(__file__).with_name('variants.json').read_text()):
 if '-con' not in name and (not args or name in args):refine(Path('patch/thu-vien-3d/tep')/(name+'.glb'))
