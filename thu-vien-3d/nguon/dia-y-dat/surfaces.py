"""Combine the scanned micro-relief with larger relief and biological growth."""
import numpy as np
from numpy import sin,cos,pi,exp,stack
from scipy.ndimage import map_coordinates,gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image
from io import BytesIO
from functools import lru_cache
from catalog import scans
W=1536
def scan(mode,layer,n):
 pic=Image.open(scans[mode]+'-'+layer+'.jpg')
 if mode==2:pic=pic.transpose(Image.Transpose.ROTATE_90)
 pic=pic.convert('L' if layer in ('Displacement','Rough') else 'RGB')
 return np.asarray(pic.resize((n,n),Image.Resampling.LANCZOS),np.float32)
def noise(R,shape,sy,sx=None):
 y,x=np.mgrid[:shape[0],:shape[1]].astype('f')
 sx=sx or sy
 raw=R.normal(size=(int(y.max()/sy)+3,int(x.max()/sx)+3)).astype('f')
 return map_coordinates(raw,[y/sy,x/sx],order=3)
def cells(R,x,y,N):
 points=R.uniform(-.08,1.08,(N,2))
 tree=cKDTree(points)
 ds,idx=tree.query(np.stack([x,y],-1),k=2)
 values=R.random(N)[idx[:,:,0]]
 return (ds[:,:,1]-ds[:,:,0]).astype('f')*N**.5,values.astype('f')
def byte(v):return np.clip(v,0,255).astype('uint8')
def jpg(im,q):
 buf=BytesIO();Image.fromarray(byte(im)).save(buf,'JPEG',quality=q,subsampling=0)
 return buf.getvalue()
def norm(height):
 y,x=np.gradient(height)
 vec=stack([-x,y,np.ones_like(y)],-1)
 return 127.5+127.5*vec/np.linalg.norm(vec,axis=2,keepdims=True)
@lru_cache(1)
def maps(mode):
 R=np.random.default_rng(811+mode)
 y,x=np.mgrid[:W,:W].astype('f')/(W-1)
 def n(a,b=None):return noise(R,x.shape,a,b)
 base=scan(mode,'Diffuse',W);normal=scan(mode,'nor_gl',W)
 rough=scan(mode,'Rough',W)
 large=n(96);coarse=n(19);fine=n(2.7);grit=n(1)
 relief=np.zeros_like(x);mask=relief.copy()
 if mode==0:
  # Irregular map lichen colonies, outlined areoles and dark prothallus.
  X=x+.025*n(52)+.011*n(15)+.003*fine
  Y=y+.019*n(48)+.009*n(13)+.002*n(3)
  d=np.full_like(x,100.)
  for a,b,r,s in [(.34,.38,.174,.169),(.49,.48,.095,.121),(.58,.63,.147,.115),(.674,.29,.101,.084),(.81,.48,.039,.074),(.27,.79,.106,.071),(.29,.62,.068,.065),(.54,.17,.047,.06),(.735,.66,.052,.062)]:
   d=np.minimum(d,np.hypot((X-a)/r,(Y-b)/s))
  d+=.074*coarse+.054*fine
  gap,index=cells(R,x+.003*n(8)+.0012*fine,y+.004*n(10)+.001*n(2),4360)
  mask=np.clip((1.06-d)*14,0,1)
  islands=np.clip((gap-.053)*15,0,1)
  pale=np.clip((.46+.51*large+.12*coarse+.3*index),0,1)
  tone=np.array([177,164,64])+(np.array([198,204,144])-np.array([177,164,64]))*pale[:,:,None]
  tone+=((index-.5)*46+9*grit+11*fine)[:,:,None]
  base=base*[1.15,1.26,1.38]+6
  base*=1-.56*np.clip((1.105-d)*11,0,1)[:,:,None]
  visible=mask*islands
  base+=visible[:,:,None]*(tone-base)
  relief=visible*(.064+.076*index)
  normal=normal*.66+norm(gaussian_filter(relief*24+fine*.22,.84))*.34
  rough=197+22*fine
 elif mode==1:
  base=base*[.92,.82,.74]
  base+=(coarse*5+large*12+grit*5)[:,:,None]
 elif mode==2:
  split=n(5,85)+.43*n(1.6,24)
  base=base*[1.13,.79,.51]+(14*split-32*np.maximum(0,-split-.89)+8*large)[:,:,None]
  relief=.08*split
  normal=normal*.71+.29*norm(.62*split+.21*grit)
 elif mode==3:
  base=base*[1.31,1.36,1.53]+(7*coarse+6*grit)[:,:,None]
 elif mode==4:
  base=base*[1.12,.964,.81]
  rough=125+17*large+13*coarse
 elif mode==5:
  # Broad drying cracks run into narrower secondary fissures.
  gap,index=cells(R,x+.013*n(56)+.004*n(9)+.0012*fine,y+.01*n(41)+.004*n(14)+.001*n(2),235)
  active=np.clip(.74+.38*large+.11*coarse,0,1)
  split=exp(-(gap/.058)**2)*active
  relief=-.92*split+.27*exp(-((gap-.098)/.059)**2)*active
  base=base*[1.32,1.17,1.03]+(large*9+coarse*5+14*index)[:,:,None]
  base*=1-.82*split[:,:,None]
  normal=normal*.55+norm(gaussian_filter(relief*5,.91))*.45
 else:
  base=base*[.976,1.02,1.15]+(15*large+7*coarse+9*fine)[:,:,None]
  normal=normal*.64+norm(.47*fine+.25*grit+.31*coarse)*.36
 return byte(base),byte(normal),byte(rough),relief,mask
def atlas(mode):
 base,normal,rough,_,_=maps(mode)
 R=np.random.default_rng(897)
 N=2048
 rgb=np.empty((N,N,3),'uint8');nor=np.empty_like(rgb);orm=np.zeros_like(rgb)
 orm[:,:,0]=255;orm[:,:,1]=202
 # Top-left is the unique scan. Other UV islands hold soil profiles,
 # lichen cortex, fibrous matter, stone grains and water.
 rgb[:W,:W]=base;nor[:W,:W]=normal;orm[:W,:W,1]=rough
 def n(y,x=None):return noise(R,(512,512),y,x)
 for i in range(7):
  a,b=((0,3),(1,3),(2,3),(3,0),(3,1),(3,2),(3,3))[i]
  s=np.s_[a*512:(a+1)*512,b*512:(b+1)*512]
  p=n(2);g=n(1);h=n(16);l=n(52);fiber=n(25,2)
  r=202+g*6
  if i==0:
   val=211+8*h+8*p+6*g+6*l
   val-=43*np.maximum(0,-p-.7*h-1.19)
   z=.24*p+.22*g+.31*h
  elif i==1:
   val=192+22*fiber+11*p+12*l+8*g
   z=.51*fiber+.21*g
  elif i==2:
   val=196+19*l+12*h+16*g+18*p
   z=.53*p+.31*g+.73*h
  elif i==3:
   y,x=np.mgrid[:512,:512]/512;d=abs(x-.5)
   fn=y*13-d*2.6+.081*h
   mid=exp(-(d/.013)**2)
   val=183+mid*51+27*exp(-(sin(pi*fn)/.17)**2)+16*h+9*g+13*l
   z=val*.013
  elif i==4:
   y,x=np.mgrid[:512,:512]/512
   rings=sin(np.hypot(x-.53,y-.48)*112+.84*l+.14*h)
   val=190+19*rings+7*p+5*g
   z=.41*rings+.1*g
  elif i==5:
   val=221+.82*h;z=n(13)*.024;r=62+3*h
  else:
   val=201+16*g+17*h+9*l+21*p
   z=.59*p+.32*g+.28*l
  rgb[s]=byte(val)[:,:,None];nor[s]=byte(norm(z));orm[s][:,:,1]=byte(r)
 return [jpg(rgb,90),jpg(nor,84),jpg(orm[::2,::2],82)]
