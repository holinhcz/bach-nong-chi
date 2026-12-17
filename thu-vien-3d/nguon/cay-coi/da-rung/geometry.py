import ctypes as ct
import numpy as np
from numpy import sin,cos
def ptr(a):return a.ctypes.data_as(ct.c_void_p)
## Volume extraction
import vtk
from vtk.util.numpy_support import numpy_to_vtk,vtk_to_numpy
def grid(k,step,lib):
 lo,hi=[((-982,-698,-44),(935,692,875)),((-988,-740,-45),(979,738,671)),((-796,-640,-44),(841,623,1260))][k]
 o=np.array(lo,'f');nx,ny,nz=map(int,np.ceil((hi-o)/step)+1)
 d=np.empty((nz,ny,nx),'f')
 lib.volume(k,nx,ny,nz,ptr(o),ct.c_float(step),ptr(d))
 assert all(np.take(d,[0,-1],axis=i).min()>0 for i in range(3)),'Clipped volume'
 from scipy.ndimage import gaussian_filter
 d=gaussian_filter(d.clip(-18,18),1.08,truncate=3)
 # Fill sub-grid pores without sealing the larger channels.
 from scipy.ndimage import grey_closing,grey_opening,binary_fill_holes
 d=grey_closing(grey_opening(d,(2,2,2)),(3,3,3))
 d[binary_fill_holes(d<.027)&(d>=.027)]=-6
 # Resolve diagonal contacts across voxel faces before extracting the shell.
 for _ in range(10):
  changed=0
  for axis in range(3):
   v=np.moveaxis(d,axis,0)
   a,b,c,e=v[:,:-1,:-1],v[:,:-1,1:],v[:,1:,:-1],v[:,1:,1:]
   aa,bb,cc,ee=[arr<.027 for arr in (a,b,c,e)]
   idx=(aa==ee)&(bb==cc)&(aa!=bb)
   n=idx.sum()
   if not n:continue
   changed+=n
   vals=np.stack([arr[idx] for arr in (a,b,c,e)])
   least=np.argmin(np.where(vals>.027,vals,1e4),axis=0)
   for j,arr in enumerate((a,b,c,e)):
    arr[idx]=np.where(j==least,-.55,vals[j])
  if not changed:break
 return d,o
def surface(d,o,step):
 g=vtk.vtkImageData();g.SetDimensions(*d.shape[::-1]);g.SetOrigin(*o);g.SetSpacing(step,step,step)
 g.GetPointData().SetScalars(numpy_to_vtk(d.ravel()))
 mc=vtk.vtkFlyingEdges3D();mc.SetInputData(g);mc.SetValue(0,.027);mc.ComputeNormalsOff();mc.ComputeGradientsOff()
 main=vtk.vtkPolyDataConnectivityFilter();main.SetInputConnection(mc.GetOutputPort());main.SetExtractionModeToLargestRegion()
 clean=vtk.vtkCleanPolyData();clean.SetInputConnection(main.GetOutputPort());clean.PointMergingOff()
 sm=vtk.vtkSmoothPolyDataFilter();sm.SetInputConnection(clean.GetOutputPort());sm.SetRelaxationFactor(.29);sm.SetNumberOfIterations(4);sm.Update()
 return sm.GetOutput()
def simplify(model,count):
 dec=vtk.vtkDecimatePro();dec.SetInputData(model);dec.PreserveTopologyOn();dec.SplittingOff()
 dec.SetFeatureAngle(95);dec.SetMaximumError(1.0)
 dec.SetTargetReduction(max(0,1-count/model.GetNumberOfPolys()));dec.Update()
 m=dec.GetOutput()
 p=vtk_to_numpy(m.GetPoints().GetData()).copy()
 f=vtk_to_numpy(m.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 return p,f

# All positions and radii in mm. Each pebble is a separate closed shell.
pebbles=[
 (-179,43,172,134,98,-.21),(117,116,134,103,88,.34),
 (88,-119,117,97,68,-.37),(313,-30,93,99,99,.52),
 (-101,-181,73,62,42,.34),(-282,-153,90,49,66,-.42),
 (-381,169,57,69,53,-.1),(271,202,39,46,35,.32),
 (274,-183,63,33,40,-.42),(16,256,67,38,33,.31),
 (-403,-48,49,32,32,-.66),(405,100,34,29,25,.12),
 (-198,-227,26,23,18,.23),(-35,-260,28,23,22,-.3)]
def stones(lod):
 src=vtk.vtkPlatonicSolidSource();src.SetSolidTypeToIcosahedron();src.Update()
 v=vtk_to_numpy(src.GetOutput().GetPoints().GetData()).astype(float)
 f=vtk_to_numpy(src.GetOutput().GetPolys().GetData()).reshape(-1,4)[:,1:].astype(int)
 levels=[]
 for _ in range(6):
  levels.append((v.copy(),f.copy()))
  pairs=np.vstack((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]))
  edges,idx=np.unique(np.sort(pairs,axis=1),axis=0,return_inverse=True)
  ab,bc,ca=idx.reshape(3,-1)+len(v);a,b,c=f.T
  f=np.vstack([np.stack(cols,1) for cols in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))])
  mid=v[edges].mean(1)
  v=np.vstack((v,mid/np.linalg.norm(mid,axis=1)[:,None]))
 pp=[];ff=[];group=[];start=0
 for i,(cx,cy,A,B,C,ang) in enumerate(pebbles):
  depth=([5,4,3] if i<2 else [4,3,3] if i<6 else [3,3,2])[lod]
  v,f=levels[depth]
  u,w,h=v.T
  folds=.058*sin(3*u+2*w+i)*cos(2*h-i)+.029*sin(4*w-3*h+i)+.012*cos(9*u-4*w+2*h+i)
  r=1+folds
  x=u*A*r+.103*B*w*h+.055*A*h
  y=w*B*r+.11*C*(1-u*u)*h
  z=(h*r+.139*sin(i+1.3)*u-.07*w)*C
  p=np.stack((cx+cos(ang)*x-sin(ang)*y,cy+sin(ang)*x+cos(ang)*y,np.maximum(z-z.min()-.066*C,0)),1)
  pp.append(p);ff.append(f+start);group.extend([i]*len(p));start+=len(p)
 return np.vstack(pp),np.vstack(ff),np.array(group)
def geometry(k,l,lib):
 if k==3:return stones(l)
 step=[[7.3,10.5,17],[6.95,10.3,15.5],[5.9,9.6,14.4]][k][l]
 d,o=grid(k,step,lib)
 p,f=simplify(surface(d,o,step),[81000,32800,10800][l])
 p=p.astype(float)
 p[:,2]=np.maximum(0,p[:,2]-p[:,2].min()-1.72)
 return p,f[:,::-1].copy(),np.zeros(len(p),int)
