"""Procedural colour, relief and roughness. Tile 0 blade, 1 culm, 2 weathering, 3 skin."""
import numpy as np
from numpy import sin,cos,exp,pi
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from io import BytesIO
def atlas(mode):
 rng=np.random.default_rng(2342+mode)
 H=768 if 4<=mode<=6 else 512
 y,x=np.mgrid[:H,:H].astype('f')
 def noise(a,b=None):
  b=b or a
  return map_coordinates(rng.normal(size=(int(H/b)+3,int(H/a)+3)).astype('f'),[y/b,x/a],order=3)
 def jpg(v,q):
  f=BytesIO();Image.fromarray(np.clip(v,0,255).astype('uint8')).save(f,format='JPEG',quality=q,subsampling=0);return f.getvalue()
 def lined(t,w):return exp(-(np.abs(t-np.round(t))/w)**2)
 large=noise(47); speck=noise(5); grit=noise(1);thin=noise(1.8,35)
 t=(y/H-.022)/.956;v=((x/H-.022)/.956-.5)*2;d=abs(v)
 mid=exp(-(v/.016)**2)
 if mode<=2:
  g=t*14-d*1.47-.17*d*d+.025*speck
  ribs=lined(g,.038)+.6*lined(g*2,.04)*d
 elif mode==3:
  ribs=lined(22*v+.37*sin(t*7),.094)
 elif mode in (4,5):
  g=t*(9 if mode==4 else 8)-d*1.72+.86*d*d+.09*sin(t*11)+.009*speck
  ribs=lined(g,.046)+.32*lined(g*8+large*.18,.1)
 else:
  g=t*54-6*d+1.2*d*d+.04*speck
  ribs=lined(g,.116)+.39*lined(3*g,.083)
 pores=np.maximum(0,(noise(2)+.5*large-1.85))
 veins=(ribs*25+mid*41)*(1-.35*d)
 blade=195+10*large+6*speck+5*grit+veins-32*pores
 blade=np.stack([blade+veins*.29,blade+4,blade-8],2)
 stalk=205+thin*15+9*noise(5,59)+6*speck+4*grit-28*pores
 rot=175+large*21+speck*14+grit*12+12*thin-34*np.maximum(0,-noise(10)-.95)
 skin=204+large*9+speck*5+grit*6+28*np.maximum(0,noise(1.2)-1.64)-32*pores
 if mode==9:skin+=25*large+17*speck+8*grit-53*pores
 grey=lambda a:a[:,:,None]*np.ones(3)
 def matrix(a,b,c,d):return np.vstack((np.hstack((a,b)),np.hstack((c,d))))
 base=matrix(blade,grey(stalk),grey(rot)*[1.046,.978,.915],grey(skin))
 heights=matrix(.014*veins+.053*grit+.062*speck,.12*thin+.05*grit,.022*rot,.009*skin)
 b,a=np.gradient(gaussian_filter(heights,.68))
 v=np.stack([-a,b,np.ones_like(a)],2)
 normals=127.5+127.5*v/np.linalg.norm(v,axis=2,keepdims=True)
 rough=np.zeros((H,H,3),'uint8');rough[:,:,0]=255
 rough[:,:,1]=np.clip(matrix(146+11*speck,172+9*thin,220+12*large,(104 if mode==8 else 142)+14*large+8*speck)[::2,::2],50,250)
 return [jpg(base,90),jpg(normals,88),jpg(rough,84)]
