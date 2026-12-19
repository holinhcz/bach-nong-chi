"""Tileable architectural PBR maps for the V6 timber frame and packed floor."""
from pathlib import Path
import os
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter

folder=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))/'tex'
rng=np.random.default_rng(128)
n=1024
y,x=np.mgrid[:n,:n]/n
def unit(a):
    return (a-a.mean())/max(a.std(),1e-8)
def noise(u,v=None,dx=0):
    v=v or u
    return unit(map_coordinates(rng.normal(size=(v,u)),[y*v,(x+dx)*u],mode='grid-wrap'))
def save(name,rgb,size,q=85):
    image=Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
    image.resize(size,Image.Resampling.LANCZOS).save(folder/(name+'.jpg'),quality=q,subsampling=0)
def maps(name,h,rough,size=(768,768)):
    dx,dy=[(np.roll(h,-1,a)-np.roll(h,1,a))*.5 for a in (1,0)]
    normal=np.stack([-dx,dy,np.ones_like(h)],2)
    save(name+'-n',127.5*(1+normal/np.linalg.norm(normal,axis=2,keepdims=True)),size,86)
    # Neutral metallic channel. The viewer reads roughness from green.
    save(name+'-r',np.repeat((255*rough.clip(.32,.98))[:,:,None],3,axis=2),(384,384),82)
def value(key):
    return np.asarray(Image.open(folder/(key+'.jpg')).convert('L').resize((n,n)),float)
# Follow the pores and longitudinal grain in the actual timber boards.
v=value('wood')
grooves=np.maximum(0,gaussian_filter(v,4,mode='wrap')-v)/42
grain=unit(gaussian_filter(v,(2,.6),mode='wrap'))
maps('timber',.47*grain-.4*grooves,.66-.056*grain+.07*grooves+.022*noise(44))
# Dense parallel fibres, gentle bends and diffuse mottling under the skin.
drift=.002*noise(5,3)+.0006*noise(17,9)
fibres=noise(244,5,drift)
streak=noise(42,4,drift)
flecks=np.maximum(0,noise(140,46)-1.83)
age=noise(9,5)
tone=1+.064*age+.055*streak+.078*fibres-.21*flecks
save('culm',tone[:,:,None]*[182,139,79],(768,512),90)
maps('culm',.12*fibres+.078*streak-.2*flecks,.49+.043*age+.04*streak+.11*flecks,(512,384))
# Lime-clay plaster with short chopped straw; soil with scattered grit and
# broad overlapping sweep marks. Wrap samples at texture boundaries.
for key,base in [('lime','daub'),('soil','earth')]:
    wall=key=='lime'
    v=value(base)
    grain=unit(v-gaussian_filter(v,7,mode='wrap'))
    speck=noise(360)
    pores=np.maximum(0,speck-1.43)
    pigment=noise(16)+.52*noise(67)
    relief=np.zeros_like(v)
    for i in range(1600 if wall else 2600):
        a=rng.uniform(0,2*np.pi)
        t=np.arange(rng.integers(4,25) if wall else rng.integers(1,5))
        ix=(rng.integers(n)+t*np.cos(a)).astype(int)%n
        iy=(rng.integers(n)+t*np.sin(a)+.002*t*t).astype(int)%n
        relief[iy,ix]=rng.uniform(-1,1.3)
    relief=gaussian_filter(relief,.65,mode='wrap')
    h=.19*grain+.065*speck-.28*pores+.14*pigment+relief*1.04
    if not wall:
        h+=.09*noise(10,152,.003*noise(4))
    maps(key,h,(.87 if wall else .79)+.038*pigment+.054*pores-.035*grain)
