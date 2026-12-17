from vietnam import *
import sys
sys.path.insert(0,str(ROOT/'nguon/dia-chat'))
from check import read,sealed,np
def validate(k,j):
 stem=slug(k,j)
 data,meta=read(ROOT/'tep'/(stem+'.glb'))
 assert meta['form']==stem
 assert meta['title']==types[k][0]+' · '+types[k][2][j]
 assert meta['zone']==types[k][3]
 pos=np.vstack([p for p,f in data.values()])
 assert np.allclose(meta['dimensions'],np.ptp(pos,axis=0)[[0,2,1]])
 assert abs(pos[:,1].min())<1.e-6
 for key,(p,f) in data.items():
  sealed(data,[key])
  a,b,c=p.astype(float)[f].transpose(1,0,2)
  assert np.sum(np.cross(b-a,c-a)*a)>0,(stem,key)
 if k==119:
  # Relief and arched backing are a single shell, with the carved side in front.
  assert len(data)==(11 if j==4 else 7)
  relief,faces=list(data.values())[-2]
  assert relief[:,2].max()>.17 and relief[:,2].min()<.11
  assert np.count_nonzero(relief[:,2]>.16)>100
 if k==71:
  assert min(np.hypot(pos[:,0],pos[:,2]))>.4,stem
 if k in (96,97,98):
  mx=[.019,.039,.059][k-96]
  assert all(.51*mx<np.linalg.norm(np.ptp(p,0))<1.96*mx for p,f in data.values())
 print(stem,len(data),sum(len(f) for p,f in data.values()),flush=True)
if __name__=='__main__':
 fails=[]
 for k,j in selections():
  if len(sys.argv)==1 or str(k) in sys.argv[1:]:
   try:validate(k,j)
   except Exception as e:fails.append((k,j,str(e)));print('FAIL',k,j,e,flush=True)
 assert not fails,fails
