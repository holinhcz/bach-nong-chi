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
 d=gaussian_filter(d.clip(-18,18),.89,truncate=3)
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
 dec=vtk.vtkQuadricDecimation();dec.SetInputData(model);dec.VolumePreservationOn()
 dec.SetTargetReduction(max(0,1-count/model.GetNumberOfPolys()));dec.Update()
 m=dec.GetOutput()
 p=vtk_to_numpy(m.GetPoints().GetData()).copy()
 f=vtk_to_numpy(m.GetPolys().GetData()).reshape(-1,4)[:,1:].copy()
 return p,f

# All positions and radii in mm. Each pebble is a separate closed shell.
pebbles=[
 (-174,42,177,117,68,-0.27),
 (125,154,139,91,54,-0.56),
 (93.69,-95.59,128,84,51,-0.28),
 (293.85,-19.44,108,62,32,-0.86),
 (-66.54,-165.46,75,49,28,-0.38),
 (-274.61,-114.84,86,52,56,-0.46),
 (-401.38,155.08,77,51,32,-0.61),
 (262.28,127.21,44,33,23,-0.92),
 (257.86,-179.44,66,36,24,-0.39),
 (65.35,287.53,76,43,25,-0.18),
 (-388.83,-29.25,51,38,24,-0.51),
 (374.33,68.68,41,33,29,0.12),
 (-42.86,-253.66,31,23,14,0.23),
 (28.33,-259.62,36,22,18,-0.3)]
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
  # Rounded remnants of shear planes. The varying exponents control wear.
  power=[2.7,2.11,2.5,3.42,2.4,2.85,2.15,2.5,3.1,2.75,2.25,2.6,2.8,2.1][i]
  r=(abs(u)**power+abs(w)**power+abs(h)**power)**(-1/power)
  turn=[0,2.63,0,.94,3.8,1.53,0,.55,-.68,0,1.9,0,2.2,-1.7][i]
  U=u*cos(turn)-w*sin(turn);W=u*sin(turn)+w*cos(turn)
  for d in (U*.86+W*.57+.23*h,-U*.65+W*.59+.62*h,.49*U-.71*W-.57*h):
   limit=(.91+.09*cos(i*3.2))/np.maximum(.35,d)
   r=np.minimum(r,limit)-np.maximum(0,.31-abs(r-limit))**2/.31*.25
  r+=.071*sin(3*u+2*w+i)*cos(2*h-i)+.039*sin(4*w-3*h+i)+.011*cos(9*u-4*w+2*h+i)
  x=u*A*r+.18*B*w*h+.09*A*h
  y=w*B*r+.19*C*(1-u*u)*h
  z=(h*r+.129*sin(i+1.3)*u-.09*w)*C
  dip=[-.091,.18,-.11,.123,.09,-.22,.12,.28,.07,-.075,.17,-.24,.13,.2][i]
  y,z=cos(dip)*y-sin(dip)*z,sin(dip)*y+cos(dip)*z
  floor=max(z.min()+.066*C,z[f].max(1).min()+.001)
  p=np.stack((cx+cos(ang)*x-sin(ang)*y,cy+sin(ang)*x+cos(ang)*y,np.maximum(z-floor,0)),1)
  pp.append(p);ff.append(f+start);group.extend([i]*len(p));start+=len(p)
 return np.vstack(pp),np.vstack(ff),np.array(group)
from functools import lru_cache
@lru_cache(maxsize=1)
def master(k,lib):
 step=[5.7,5.6,5.35][k]
 return surface(*grid(k,step,lib),step)
def geometry(k,l,lib):
 if k==3:return stones(l)
 p,f=simplify(master(k,lib),[106000,41000,20500 if k==2 else 15500][l])
 p=p.astype(float)
 p[:,2]=np.maximum(0,p[:,2]-p[:,2].min()-1.72)
 return p,f[:,::-1].copy(),np.zeros(len(p),int)
