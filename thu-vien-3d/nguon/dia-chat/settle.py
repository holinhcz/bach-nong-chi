"""Rebuild the three cached piles with Python 3.11, PyBullet 3.2.7,
NumPy 1.26.4 and SciPy 1.17.1. Static transforms avoid a simulator dependency
during normal exports. Dimensions are in local simulation units."""
import pybullet as pb
import numpy as np
from scipy.spatial import ConvexHull
from pathlib import Path

def pile(j):
 rng=np.random.default_rng(4512+j)
 pb.resetSimulation()
 pb.setGravity(0,0,-10)
 pb.setPhysicsEngineParameter(numSolverIterations=70)
 pb.createMultiBody(0,pb.createCollisionShape(pb.GEOM_PLANE))
 objects=[]
 for i in range([42,58,48][j]):
  a=rng.uniform(.247,.42) if i<15 else rng.uniform(.125,.245) if i<30 else rng.uniform(.056,.13)
  nd=rng.normal(size=(85,3))
  q=nd/np.linalg.norm(nd,axis=1,keepdims=True)
  q*=rng.uniform(.89,1,(len(q),1))
  q=np.clip(q,-rng.uniform(.5,.9,3),rng.uniform(.52,.95,3))
  q+=(rng.random(q.shape)-.5)*.022
  q*=a*np.array([1,rng.uniform(.66,1),rng.uniform(.52,.84)])
  hull=ConvexHull(q)
  ids,idx=np.unique(hull.simplices,return_inverse=True)
  q=q[ids];tri=idx.reshape(-1,3)
  A,B,C=q[tri].transpose(1,0,2)
  flip=(np.cross(B-A,C-A)*hull.equations[:,:3]).sum(1)<0
  tri[flip]=tri[flip,::-1]
  shape=pb.createCollisionShape(pb.GEOM_MESH,vertices=q.tolist())
  if i<6:
   x,y=(i%3-1)*.8,(i//3-.5)*.72
   z=.4
  else:
   radius=[.99,.48,.73][j]*rng.uniform(.14,1.0)
   x,y=radius*np.cos(i*2.4),radius*np.sin(i*2.4)*.84
   if j==2:x+=.32
   z=max(1.24,max(pb.getAABB(b)[1][2] for b,_,_ in objects)+a+.14)
  b=pb.createMultiBody(a**3,shape,basePosition=[x,y,z],baseOrientation=pb.getQuaternionFromEuler(rng.uniform(-.6,.6,3)))
  pb.changeDynamics(b,-1,lateralFriction=1.12,rollingFriction=.06,angularDamping=.42,linearDamping=.39,collisionMargin=.001)
  objects.append((b,q,tri))
  for _ in range(8 if i<6 else 65):pb.stepSimulation()
 for _ in range(580):pb.stepSimulation()
 points=[];faces=[];group=[];n=0
 for b,q,t in objects:
  p,rot=pb.getBasePositionAndOrientation(b)
  q=q@np.array(pb.getMatrixFromQuaternion(rot)).reshape(3,3).T+p
  if np.hypot(*p[:2])>2.25:continue
  points.append(q);faces.append(t+n);group.extend([len(points)-1]*len(q));n+=len(q)
 p=np.vstack(points);p[:,2]-=p[:,2].min()
 np.savez_compressed(Path(__file__).with_name('pile%d.npz'%j),p=p,f=np.vstack(faces),group=np.array(group))
 print(j,len(points),np.ptp(p,axis=0),flush=True)
if __name__=='__main__':
 pb.connect(pb.DIRECT)
 for j in range(3):pile(j)
 pb.disconnect()
