"""Blender BVH regression checks for each model and six wind positions."""
from pathlib import Path
import sys
import numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check import read

def smooth(a,b,x):
 u=np.clip((x-a)/(b-a),0,1)
 return u*u*(3-2*u)

def sway(p,t):
 if t==0:return p
 x,y,z=p.T
 phase=2.53*x-.69*y+1.82*z
 lift=-1.43*x+1.17*y+3.81*z
 lean=.016*np.sin(1.24*t)+.0028*np.sin(3.26*t)
 wave=np.sin(2.47*t-phase)
 gust=np.sin(1.74*t+lift)
 r=np.hypot(x,z)
 outer=smooth(.19,1.24,r)*smooth(.04,.38,y)
 tip=smooth(1.18,2.,r)+.42*smooth(2.65,3.24,y)
 flick=smooth(.08,.65,y)*tip*np.sin(3.63*t-1.41*phase+.37*lift)
 delta=smooth(.045,1.5,y)[:,None]*np.stack([(y+.25)*lean,-.6*x*lean,.007*y*np.sin(1.41*t)],axis=1)
 delta+=outer[:,None]*np.stack([.013*wave,.021*gust+.005*wave,.009*gust],axis=1)
 delta+=flick[:,None]*np.array([.012,.027,-.016])
 return p+delta

def tree(p,f,t):
 return BVHTree.FromPolygons(sway(p,t).tolist(),f.tolist(),all_triangles=True)

def audit(stem,lod):
 data,meta=read(Path(__file__).resolve().parents[3]/'tep'/('may-rung-'+stem+['','-lod1','-lod2'][lod]+'.glb'))
 p,f=data['Leaves']
 nf=[192,28,10][lod]
 assert len(f)==nf*meta['counts']['Leaves']
 if lod!=2:
  dry=data['Litter'][0].reshape(35,-1,3)[:,:,1].min(1)
  assert np.abs(dry).max()<1e-6
 errors=[]
 for t in (0,.68,1.41,2.5,3.72,5.24,6.83):
  assert sway(p,t)[:,1].min()>0
  surface=tree(p,f,t)
  pairs={(i//nf,j//nf) for i,j in surface.overlap(surface) if i//nf<j//nf}
  if pairs:errors.append((t,'pair',sorted(pairs)))
  for key in ['Cane','Sheaths','Spines','Whips','Litter','Spear','Rachis']:
   if key not in data:continue
   cut=[24,4,2][lod] if key=='Rachis' else 0
   hits={i//nf for i,j in surface.overlap(tree(*data[key],t)) if i%nf>=cut}
   if hits:errors.append((t,key,sorted(hits)))
 print(stem,lod,errors or 'clean',flush=True)
 return not errors

if __name__=='__main__':
 results=[audit(stem,lod) for stem in ['bui-non','bui-xoe','vuon-moc'] for lod in range(3)]
 assert all(results)
