"""Unwrap the rock surfaces, compute tangent frames and embed the three maps."""
import ctypes as ct
import io
from pathlib import Path
import numpy as np
from PIL import Image
import xatlas

def unwrap(p,f,res):
 atlas=xatlas.Atlas()
 atlas.add_mesh(p,f)
 pack=xatlas.PackOptions()
 pack.resolution=res
 pack.padding=round(res/530)+1
 pack.bilinear=True
 atlas.generate(xatlas.ChartOptions(),pack)
 source,tri,uv=atlas[0]
 assert np.array_equal(source[tri],f)
 return source,tri,uv

def unit(v):
 return v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-15)

def frame(p,f,n,uv):
 a,b,c=p[f].transpose(1,0,2)
 u,v,w=uv[f].astype(float).transpose(1,0,2)
 s,t=v-u,w-u
 det=s[:,0]*t[:,1]-s[:,1]*t[:,0]
 flip=np.where(det<0,-1.,1.)[:,None]
 T=unit(((b-a)*t[:,1:2]-(c-a)*s[:,1:2])*flip)
 B=unit(((c-a)*s[:,:1]-(b-a)*t[:,:1])*flip)
 x,y=np.zeros_like(p),np.zeros_like(p)
 for j in range(3):
  np.add.at(x,f[:,j],T)
  np.add.at(y,f[:,j],B)
 x=unit(x-n*(n*x).sum(1,keepdims=True))
 sign=np.where((np.cross(n,x)*y).sum(1)<0,-1,1)
 assert np.allclose(np.linalg.norm(x,axis=1),1)
 return np.column_stack((x,sign))

def bake(model,lib):
 k,lod=model.k,model.lod
 v,f,uv=unwrap(model.p.astype('f'),model.f,[2048,1024,512][lod])
 tangent=frame(model.p[v],f,model.N[v],uv)
 vertices=np.ascontiguousarray(np.column_stack((model.p[v],model.N[v],model.mask[v],tangent,uv)),dtype='f')
 maps=Path(__file__).with_name('surfaces')
 images=np.stack([np.asarray(Image.open(maps/(name+suffix+'.jpg')).convert('RGB'))
                  for name in ('rock_05','dark_rock_02','mossy_rock') for suffix in ('','-n')])
 assert images.shape==(6,1024,1024,3)
 size=[2048,1024,512][lod]
 color=np.full((size,size,3),174,'u1')
 relief=np.full_like(color,128);relief[:,:,2]=255
 finish=np.full_like(color,0);finish[:,:,1]=203
 mask=np.zeros((size,size),'u1')
 lib.raster.restype=None
 assert vertices.shape[1]==15 and f.dtype==np.uint32 and f.flags.c_contiguous
 lib.raster(k,size,len(f),*(a.ctypes.data_as(ct.c_void_p) for a in (vertices,f,images,color,relief,finish,mask)))
 assert (mask==1).mean()>.28
 def jpg(data,width,quality):
  im=Image.fromarray(data)
  if width!=size:im=im.resize((width,width),Image.Resampling.LANCZOS)
  stream=io.BytesIO()
  im.save(stream,'JPEG',quality=quality,subsampling=(2 if width==size else 0),optimize=True)
  return stream.getvalue()
 return v,f,uv,tangent,[jpg(color,size,89),jpg(relief,[1536,768,384][lod],86),jpg(finish,size//2,81)]
