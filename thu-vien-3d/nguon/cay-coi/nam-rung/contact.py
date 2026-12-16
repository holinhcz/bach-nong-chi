import numpy as np, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fungi import *
from mathutils.bvhtree import BVHTree
def tree(parts):
 a=[];b=[];start=0
 for p,f,c in parts:
  a.append(p);b.append(f+start);start+=len(p)
 return BVHTree.FromPolygons(np.vstack(a).tolist(),np.vstack(b).tolist(),all_triangles=True)
for k in range(9):
 for lod in range(3):
  m=Model(k,lod);m.build()
  base=tree(m.parts['Humus' if k<5 else 'Bark'])
  hat=[tree([part]) for part in m.parts['Ears' if k==5 else 'Fans' if k==6 else 'Caps']]
  roots=[tree([part]) for part in m.parts['Stems']]
  sig=[]
  for i,q in enumerate(roots):
   if not q.overlap(base) and not hat[i].overlap(base):sig.append('base'+str(i))
   if not q.overlap(hat[i]):sig.append('neck'+str(i))
   for j in range(len(hat)):
    if j<i and hat[i].overlap(hat[j]):sig.append('hat%d-%d'%(i,j))
    if j!=i and q.overlap(hat[j]):sig.append('stem%d-%d'%(i,j))
  assert not sig,(k,lod,sig)
  print('Verified contacts',k,lod)
