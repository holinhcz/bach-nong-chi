"""Generate tileable surface maps for the earthen houses. Python + Pillow + scipy."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image, ImageDraw
rng=np.random.default_rng(671)
out=Path(__file__).parent
def field(w,h,dx=0,dy=0):
    v=map_coordinates(rng.standard_normal((h,w)),[(y+dy)*h,(x+dx)*w],order=3,mode='grid-wrap')
    return (v-v.mean())/v.std()
def pigment(col,light):
    return np.array(col)*light[:,:,None]
def save(name,p):
    Image.fromarray(np.uint8(np.clip(p,0,255))).save(out/(name+'.jpg'),quality=86,subsampling=0)
n=768
y,x=np.mgrid[:n,:n]/n
# Earthen wall with splash marks at the footing, inclusions and shrinkage cracks.
grain=field(205,190)
crust=field(38,40)+.45*grain
stain=np.clip((y+.05*field(17,4)+.02*crust-.76)*4,0,1)
p=pigment([205,163,108],1+.055*field(4,4)+.046*field(13,14)+.037*crust+.047*grain+.05*field(560,580)-stain*.31)
p+=stain[:,:,None]*np.array([-13,1,12])
p[grain<-2.1]*=.71
im=Image.fromarray(np.uint8(p.clip(0,255)))
dr=ImageDraw.Draw(im,'RGBA')
for i in range(2400):
    a,b=rng.integers(0,n,2)
    dr.line((a,b,a+rng.integers(-8,9),b+rng.integers(-5,6)),(255,223,156,90) if i%2 else (95,60,30,66))
def crack(a,b,length,t):
    for i in range(length):
        t+=rng.uniform(-.54,.54)
        c,d=a+np.cos(t)*6,b+np.sin(t)*6
        dr.line((a+1,b,c+1,d),(254,226,185,55))
        dr.line((a,b,c,d),(86,47,20,105))
        if i==7 and length>15:crack(a,b,8,t+1.25)
        a,b=c,d
for i in range(11):
    crack(rng.uniform(40,n-40),rng.uniform(20,n-20),rng.integers(7,25),rng.uniform(.4,2.7))
save('dat',np.asarray(im))
# Sawn timber, long grain with occasional knots.
warp=.011*field(5,3)+.002*field(20,6)
q=0
for a,b in [(.2,.22),(.78,.66),(.5,.84)]:
    r=np.sqrt(((x-a)*2.8)**2+((y-b)*1.3)**2)
    warp+=.022*np.sin(17*(y-b))*np.exp(-10*r)
    q+=np.exp(-16*r)*(.49+.2*np.cos(158*r))
p=1+.105*field(20,4,warp)+.12*field(83,7,warp)+.078*field(345,13,warp)+.043*grain-q
p[field(120,8,warp)>2]*=.61
save('go',pigment([137,86,48],p))
# Dried leaf strips, a thin shadow under each overlapping course.
warp=.003*field(10,4)+.001*field(20,6)
k=field(145,3,warp)
p=1+.16*k+.135*field(355,6,warp)+.082*field(31,3,warp)+.055*grain
p[k< -1.1]*=.65
p*=.7+.34*np.sqrt(y)
save('tranh',pigment([181,140,81],p))
# Plaited bamboo, alternating over/under pattern.
u=(x+y)*18;v=(x-y)*18
f=np.where((np.floor(u)+np.floor(v))%2==0,u,v)
p=.91+.12*np.sin(np.pi*(f%1))+.06*field(170,170)
p[f%1<.07]*=.58
save('phen',pigment([186,145,88],p))
