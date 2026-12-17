"""Veins in blade coordinates. 1st–3rd orders, areoles, flecks and lamina loss."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates
from scipy.spatial import cKDTree
from pathlib import Path
W,H=384,640
def tile(i,trace=False):
 R=np.random.default_rng(2836+i);u=R.uniform
 Y,X=np.mgrid[0:H,0:W].astype('f')
 x=(X-W*.5)/(W*.47);y=(Y-H*.03)/(H*.94)
 def fog(size,stretch=1):
  m=R.normal(size=(max(3,int(H/size/stretch)),max(3,int(W/size)))).astype('f')
  a=map_coordinates(m,[Y*(len(m)-1)/H,X*(m.shape[1]-1)/W],mode='reflect',order=3)
  return (a-a.mean())/a.std()
 n=R.normal(size=x.shape).astype('f')
 grain=fog(2);med=fog(9);big=fog(37);large=fog(125)
 shade=.72*big+.58*med+.31*grain+.88*large+.13*n
 if i>=13:
  if i==13:
   fibres=fog(3,14);bark=fog(9,6)
   crack=np.exp(-((bark+.18*med+.08*grain)*6)**2)
   h=.3*fibres+.48*bark-.85*crack+.2*grain+.14*n
   base=169+26*h+15*shade+27*(med+.31*grain>1.57)
   c=np.stack([base*1.11,base,base*.86],2)
  else:
   lumps=med+.52*grain+.15*n
   h=.81*lumps+.32*big+.21*n
   base=125+14*h+9*shade+22*n+18*np.maximum(0,grain-1.2)
   c=np.stack([base*1.07,base,.89*base],2)
  alpha=np.ones_like(n);rough=.92+.03*grain
 else:
  # Curved lateral veins with slightly asymmetric insertion and cross-connections.
  routes=[]
  ax=abs(x)
  warp=.0027*med+.001*grain+.006*big
  v=0*x;ridge=0*x;fold=0*x
  for side in (-1,1):
   count=int(R.integers(7,14));q=np.linspace(-.065,.936,count+1)+u(-.024,.024,count+1)
   for j,t in enumerate(q):
    slope=u(.09,.17)*(1-.45*t)
    target=t+slope*(ax+.35*ax**3)+warp*(.32+.58*ax)+.011*np.sin(ax*4+j)
    routes.append((side,t,slope,j))
    dist=(y-target)*H
    thick=(1.6-.64*ax)*(.95-.32*t)
    fade=np.clip((1-ax+.019*big)*5,0,1)*(side*x>=0)
    v=np.maximum(v,np.exp(-(dist/thick)**2)*fade)
    fold+=np.exp(-(dist/9)**2)*fade
    ridge+=np.exp(-(dist/3.5)**2)*fade
  if trace:return routes
  # Reticulum made from two warped vein networks.
  def cells(r):
   pts=R.uniform([-25,-25],[W+25,H+25],(int(H*W*1.2/r**2),2))
   xy=np.stack([X+3*big+.9*med,Y+4*big+1.45*med],2)
   d=cKDTree(pts).query(xy,k=2)[0]
   return np.exp(-((d[:,:,1]-d[:,:,0])/(1.02 if r>10 else .72))**2).astype('f')
  fine=cells(15);small=cells(5.9)
  mid=np.exp(-(x/(.016-.009*np.clip(y,0,1)))**2)
  veins=np.maximum(mid,v)
  network=.47*fine+.18*small
  # Decomposition starts around the edge, punctures and local discoloration.
  decay=[.06,.19,.28,.16,.36,.15,.28,.45,.62,.82,1.,.94,.58][i]
  edge=np.clip((ax+.045*med+.035*big-.84)*6,0,1)
  score=.66*big+.64*med+.43*grain+.25*n+.42*large+edge*.86
  pits=np.zeros_like(x)
  for _ in range(int(u(6,17)+decay*20)):
   tx=R.choice([-1,1])*u(.09,1.12);ty=u(.06,.97);r=u(2,15)*(1+decay)
   pits=np.maximum(pits,1-np.hypot((x-tx)*W*.47,(y-ty)*H*u(.55,1.6))/r)
  eat=score+3.1*pits+1.1*edge
  limit=np.interp(decay,[0,.3,.6,.82,.94,1],[4.9,3.8,2.5,1.37,.57,.03])
  gap=eat>limit
  keep=(veins>.095)|(fine>(.36+.16*np.clip(big+.31,0,1)))
  alpha=((~gap)|(keep if decay>.5 else mid>.11)).astype('f')
  burnt=np.clip((eat-limit+1.32)*.89,0,1)
  freckles=np.clip((fog(4)+.63*grain+.49*med+.16*n-1.72)*3,0,1)
  veinTone=veins*.96+network*(.41+decay*.52)
  val=187+18*shade+7*n+10*fold-42*edge-67*burnt-56*freckles-9*decay
  val=val*(1-.47*veinTone)+veinTone*144
  c=np.stack([val+9+7*large,val-3*big-6*edge,val-14-11*med-12*edge],2)
  h=.74*ridge+.42*veins+.97*mid+.23*fold+.32*network+.065*n+.07*grain+.15*med+.4*big-.18*burnt
  rough=.76+.047*shade+.06*grain-.13*veinTone
 gy,gx=np.gradient(blur(h,.54))
 norm=np.stack([-gx*1.52,gy*1.52,np.ones_like(gx)],2)
 norm=norm/np.linalg.norm(norm,axis=2,keepdims=True)
 rgba=np.dstack([np.clip(c,15,255),255*alpha]).astype('uint8')
 return rgba,((norm+1)*127.5).astype('uint8'),np.uint8(np.clip(rough*255,60,255))
def bake(target):
 tiles=[tile(i) for i in range(15)]
 for j,name in enumerate(('base.png','normal.jpg','rough.jpg')):
  a=np.vstack([np.hstack([t[j] for t in tiles[r:r+5]]) for r in (0,5,10)])
  if j==2:a=np.stack([np.full_like(a,255),a,np.zeros_like(a)],2)
  if j==0:
   image=Image.fromarray(a)
   rgb=image.convert('RGB').quantize(127,dither=Image.Dither.NONE)
   ar=np.array(rgb)+(a[:,:,3]==0).astype('uint8')*128
   out=Image.fromarray(ar)
   pal=rgb.getpalette()[:381]+[0]*3
   out.putpalette(pal*2)
   out.save(target/name,transparency=bytes([255]*128+[0]*128))
   continue
  Image.fromarray(a).save(target/name,quality=81,subsampling=0,compress_level=2)
if __name__=='__main__':bake(Path.cwd())
