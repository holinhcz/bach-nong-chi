"""Generate a material atlas from the existing CC0 bark and wood scans."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter as smooth,map_coordinates
from PIL import Image
def bake():
 folder=Path(__file__).resolve().parents[1]/'cay-coi/go-muc/surfaces'
 R=np.random.default_rng(172)
 def read(s):return np.array(Image.open(folder/(s+'.jpg')).convert('RGB'),dtype='f')
 H=1024
 y,x=np.mgrid[:H,:H].astype('f')
 def noise(a,b=None):
  return map_coordinates(R.normal(size=(int(H/(b or a))+2,int(H/a)+2)).astype('f'),[y/(b or a),x/a],order=3)
 raw=read('bark_brown_02')
 n=read('bark_brown_02-n')
 grain=read('rough_wood')
 fine=noise(1);large=noise(75);speck=noise(6)
 # The young and old bark tiles have different depths of cracking.
 cr=noise(5,65)+.32*noise(2,19)
 dark=np.maximum(0,-cr-1.13)
 pale=np.clip((large+.54*speck+.4*noise(18)+.34*fine-1.19)*2.2,0,1)
 # Broad lichen stains, broken drying checks and narrow longitudinal seams.
 fibre=noise(1.68,18)+.35*noise(1,4)
 fissure=np.clip((-fibre-.6*cr-1.64)*1.87,0,1)
 raw=raw+.55*(raw-smooth(raw,(1.85,1.85,0)))
 aged=raw*1.09+[14,10,7]+(11*cr-28*dark+7*fibre-32*fissure)[:,:,None]
 aged=aged*(1-.64*pale[:,:,None])+pale[:,:,None]*[147,153,141]
 d=raw.mean(2)
 young=(d*.69+73+9*cr+6*fine-31*dark+10*fibre-42*fissure)[:,:,None]*[1.03,.99,.91]
 young+=((noise(9,1.2)+.57*speck>2.1)*(27+11*fine))[:,:,None]
 bright=(grain.mean(2)*.66+120+8*noise(3,35)+7*cr+10*fine+12*fibre-26*fissure)[:,:,None]*np.array([1.06,1.02,.96])
 X=(x-503)/490;Y=(y-504)/490
 radius=np.hypot(X,Y);theta=np.arctan2(Y,X)
 r=radius*(1+.028*np.sin(theta*3)+.016*np.sin(theta*7))+.015*noise(94)+.0022*speck
 arc=np.cos(r*105+1.68*np.sin(31*r))
 ring=218-34*np.maximum(arc,0)**4-11*np.cos(44*r)+11*fine-55*np.exp(-radius**2*200)
 for t in (.21,2.2,4.2,4.6,5.2):
  ring-=130*np.exp(-((np.sin(theta-t)+.008*speck+.013*np.sin(r*21))*(radius+.1)/.007)**2)*np.clip((radius-R.uniform(.2,.91))*5,0,1)*(np.cos(theta-t)>0)
 cross=ring[:,:,None]*np.array([1.05,1,.91])
 def norm(v):
  a,b=np.gradient(smooth(v,.86))
  p=np.stack([-b,a,np.ones_like(a)],2)
  return 127.5+127.5*p/np.linalg.norm(p,axis=-1,keepdims=True)
 def out(fname,a,b,c,d):
  pic=np.clip(np.vstack((np.hstack((a,b)),np.hstack((c,d)))),0,255).astype('uint8')
  Image.fromarray(pic).save(fname,quality=85,subsampling=0)
 out('base.jpg',aged,young,bright,cross)
 out('normal.jpg',n*.84+norm(.41*fibre-.96*fissure+.31*cr)*.16,n*.39+norm(.69*cr+.23*fibre-.83*fissure+.18*fine)*.61,read('rough_wood-n')*.67+norm(.36*cr+.18*fine)*.33,norm(ring*.018))
 rough=np.zeros((512,512,3),'uint8');rough[:,:,0]=255;rough[:,:,1]=np.clip(211+15*noise(16)[::2,::2],150,250)
 rough[:256,256:,1]-=19
 rough[256:,:,1]-=26
 Image.fromarray(rough).save('rough.jpg',quality=81)
if __name__=='__main__':bake()
