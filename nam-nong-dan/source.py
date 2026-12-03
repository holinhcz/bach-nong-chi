import numpy as np
from pathlib import Path
D=Path(__file__).resolve().parent
def load():
 v=[]; uv=[]; groups={}; group=''; ts=[]
 for ln in (D/'base.obj').open():
  a=ln.split()
  if not a: continue
  if a[0]=='v': v.append(list(map(float,a[1:])))
  if a[0]=='vt': uv.append(list(map(float,a[1:3])))
  if a[0]=='g': group=a[1];groups[group]=[]
  if a[0]=='f':
   groups[group].append([tuple(int(i)-1 for i in c.split('/')[:2]) for c in a[1:]])
 v=np.array(v)
 for name,weight in [('asian',.93),('african',.02),('west',.05)]:
  for ln in (D/(name+'.target')).open():
   a=ln.split()
   if len(a)==4 and a[0].isdigit(): v[int(a[0])]+=np.asarray(a[1:],float)*weight
 v[:,1]-=min(v[i,1] for face in groups['body'] for i,_ in face)
 v*=.1
 return v,uv,groups
if __name__=='__main__':
 v,u,g=load()
 for k,faces in g.items():
  if k=='body' or any(k.endswith(x) for x in ('eye','wrist','knee','ankle','elbow','shoulder','neck','upper-leg','head','spine-1','spine-2','spine-3','spine-4','hand','clavicle')) or 'upperarm' in k:
   p=v[np.unique([i for f in faces for i,j in f])]
   print(k,len(p),p.mean(axis=0).round(4),p.min(axis=0).round(4),p.max(axis=0).round(4))
 for y in [1.7,1.67,1.63,1.60,1.57,1.54,1.51,1.48,1.45,1.4,1.35,1.25,1.15,1.05,.98,.9,.8,.68,.55,.4,.28,.15,.1,.03]:
  p=v[:13380];p=p[(abs(p[:,1]-y)<.02)]
  if len(p):
   pf=p[(abs(p[:,0])<.15)]
   print(y,p.min(axis=0).round(3),p.max(axis=0).round(3),"front",pf.max(axis=0).round(3) if len(pf) else [])
