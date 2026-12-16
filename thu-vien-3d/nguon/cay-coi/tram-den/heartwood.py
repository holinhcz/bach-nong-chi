"""Blend the feet, leaders and load-bearing forks in a signed distance field."""
from pathlib import Path
import subprocess
import tempfile
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkQuadricDecimation, vtkWindowedSincPolyDataFilter
from vtkmodules.util.numpy_support import numpy_to_vtk, vtk_to_numpy

def sculpt(axes, lod, scars, collars):
    step = .018
    points = np.vstack([p for p, _, _ in axes])
    origin = points.min(0) - .66
    shape = np.ceil((points.max(0) + .66 - origin) / step).astype(int)
    field = np.full(shape, .5, dtype=np.float32, order='F')
    for points, widths, collar in axes:
        points = np.array(points)
        lengths = np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        ticks = np.linspace(0,lengths[-1],3*len(lengths)+1)
        samples = CubicSpline(lengths,points,bc_type='natural')(ticks)
        radius = PchipInterpolator(lengths,widths)(ticks)
        # Union the capsules of each limb first to keep the blend off its shaft.
        margin = max(radius) + collar*1.5 + .06
        low = np.floor((samples.min(0)-margin-origin)/step).astype(int).clip(0)
        high = np.minimum(shape,np.ceil((samples.max(0)+margin-origin)/step).astype(int))
        bounds = tuple(map(slice,low,high))
        local = np.full(high-low,.5,np.float32)
        for a,b,r,s in zip(samples,samples[1:],radius,radius[1:]):
            ext=max(r,s)+collar+.044
            start=np.maximum(low,np.floor((np.minimum(a,b)-ext-origin)/step).astype(int))
            stop=np.minimum(high,np.ceil((np.maximum(a,b)+ext-origin)/step).astype(int))
            sl=tuple(map(slice,start-low,stop-low))
            coords=np.ogrid[tuple(map(slice,start,stop))]
            x,y,z=[(i*step+o-q).astype(np.float32) for i,o,q in zip(coords,origin,a)]
            d=b-a
            t=np.clip((x*d[0]+y*d[1]+z*d[2])/np.dot(d,d),0,1).astype(np.float32)
            v=np.sqrt((x-t*d[0])**2+(y-t*d[1])**2+(z-t*d[2])**2)-r-(s-r)*t
            np.minimum(local[sl],v,out=local[sl])
        old=field[bounds]
        band=np.maximum(collar-np.abs(old-local),0)
        old[:]=np.minimum(old,local)-band*band/(4*collar)

    volume=vtkImageData()
    volume.SetDimensions(*shape)
    volume.SetSpacing(step,step,step)
    volume.SetOrigin(*origin)
    volume.GetPointData().SetScalars(numpy_to_vtk(field.ravel(order='F')))
    contour=vtkFlyingEdges3D()
    contour.SetInputData(volume)
    contour.SetValue(0,0)
    contour.ComputeNormalsOff()
    smooth=vtkWindowedSincPolyDataFilter()
    smooth.SetInputConnection(contour.GetOutputPort())
    smooth.SetNumberOfIterations(18)
    smooth.SetPassBand(.045)
    smooth.NormalizeCoordinatesOn()
    smooth.Update()
    dec=vtkQuadricDecimation()
    dec.SetInputConnection(smooth.GetOutputPort())
    dec.VolumePreservationOn()
    dec.SetTargetReduction(1-27600/smooth.GetOutput().GetNumberOfPolys())
    dec.Update()
    mesh=dec.GetOutput()
    P=vtk_to_numpy(mesh.GetPoints().GetData()).astype(float)
    faces=vtk_to_numpy(mesh.GetPolys().GetConnectivityArray()).reshape(-1,3).copy()
    x,y,z=P.T.copy()
    # Low, weathered flutes wrap around the old foot and fade into the bole.
    theta = np.arctan2(y,x)
    wave = np.sin(11*theta+.7*z+np.sin(5*theta)) + .54*np.cos(26*theta-1.9*z)
    shift = .007*np.exp(-np.maximum(z,0)*.74)*np.clip(np.hypot(x,y)*4,0,1)*wave
    # Broad raised ridges and a finer set of broken flutes along the trunk.
    shift += .0027*np.sin(32*theta+2*z+.58*np.sin(7*z))*np.exp(-.47*z)*np.clip(np.hypot(x,y)*3,0,1)
    P[:,0] += shift*np.cos(theta)
    P[:,1] += shift*np.sin(theta)
    # Below the shoulder the lateral roots flatten, bend and disappear under soil.
    r = np.hypot(x,y)
    weight = np.clip((r-.21)/.46,0,1)*np.clip(1.2-z*2.25,0,1)
    P[:,2] = z*(1-weight*.34) + weight*(.014*np.sin(x*13+y*6)-.01)
    # Slight swelling and compressed bark folds on the lower scaffold limbs.
    for base,axis,width in collars:
        rel = P-base
        depth = rel@axis
        radial = rel-depth[:,None]*axis
        distance = np.linalg.norm(radial,axis=1)
        u = depth + .28*radial[:,2] - width*.08*np.sin(radial[:,0]*41+radial[:,1]*18)
        taper = np.exp(-((distance-width)/(.72*width))**2)
        shoulder = np.exp(-((u-.026)/.067)**2)
        wrinkle = np.exp(-((u-.05)/.104)**2)*np.cos(78*u)
        P += radial * (taper*(.105*shoulder+.033*wrinkle))[:,None]
    if lod:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'wood.npz'
            np.savez(path, points=P, faces=faces)
            subprocess.run(['blender', '-b', '-t', '1', '--factory-startup',
                            '--python-exit-code', '1', '-P', Path(__file__).with_name('simplify.py'),
                            '--', path, str(5900 if lod==1 else 1670)], check=True)
            with np.load(path) as result:
                P,faces = result['points'],result['faces']
    x,y,z=P.T.copy()
    # Continuous growth stripes and lichen across fork boundaries.
    grain=np.sin(16*x+2.6*z+2*np.sin(7*y))*.5+np.cos(11*y+2.4*z-.7*np.sin(13*x))*.4
    tint=np.clip(.98+.078*grain+.045*np.sin(34*x-25*y+3*z),.78,1.09)
    damp=.32+.23*np.sin(5*x+4*y-2*z)+.16*np.sin(15*y-4*x+9*z)
    moss=np.clip((damp-z+.14*grain)*1.16,0,.68)*(.67+.26*np.cos(6*x-3*y))
    tint*=1+.048*np.sin(44*x+15*y+1.7*z+grain)
    C=tint[:,None]*[165,156,142]*(1-moss[:,None]*[.54,.31,.53])
    flow= .62*z-.12*y+.04*np.sin(3*x)
    cross=1.29*x+.94*y+.067*np.sin(2.7*z+y)
    for base,axis,width in collars:
        rel=P-base
        along=rel@axis
        radial=rel-along[:,None]*axis
        distance=np.linalg.norm(radial,axis=1)
        mask=np.exp(-((distance-width)/(.73*width))**2 - ((along-.05)/.23)**2)
        line=along+.28*radial[:,2]+.011*np.sin(18*y+27*x)
        fine=np.cos(78*line)*np.exp(-(line/.134)**2)
        C *= (1+mask*(.179*fine-.132*np.exp(-((line+.06)/.025)**2)))[:,None]
        flow+=mask*(.08*along+.014*fine)
        cross+=mask*(.19*radial[:,2]-.066*along)
    for origin,axis in scars:
        rel = P-origin
        radial = np.linalg.norm(np.cross(rel,axis),axis=1)
        u = rel@axis
        band = np.clip((u+.02)*18,0,1)*np.clip((.153-u)*31,0,1)
        rim = np.exp(-((radial-.052-.006*np.sin(51*rel[:,2]+12*rel[:,1]))/.012)**2)
        core = np.exp(-(radial/.044)**2)
        C *= 1+band[:,None]*(rim[:,None]*[.29,.18,.09]-core[:,None]*[.51,.64,.72])
    # The left half of the atlas holds bark. Fold the horizontal projection at the margins.
    uv=np.stack([.018+.46*np.abs(cross%2-1),flow],1)
    return P,faces,C,uv
