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

# Independent colour layers keep repeated runs from degrading the input JPEGs.
def base_rgb(name):
    return np.asarray(Image.open(folder/(name+'.jpg')).convert('RGB').resize((n,n)),float)
def layer(a):
    return a[:,:,None]
# UVs follow the member length. Sun-bleached latewood and short splits
# follow the same annual bands in the colour and microrelief.
v=value('wood')
cracks=np.clip((noise(342,8,drift)-2.1)*1.3,0,1)
silver=np.clip(.21*noise(17,4,drift)+.12*noise(82,7,drift),0,.58)
lumber=base_rgb('wood')
save('timber',lumber*(1-layer(silver*.45))+layer(silver*.45)*[189,166,132]-layer(47*cracks),(1024,1024),87)
maps('timber',.47*unit(gaussian_filter(v,(2,.6),mode='wrap'))-.4*grooves-.56*cracks,
     .65+.075*grooves+.08*silver+.09*cracks-.045*unit(v))
# Faded, fibrous outer skin with sparse wear through the waxy surface.
wear=np.clip(noise(91,8,drift)-1.6,0,1)
blotch=np.clip(age*.51+.27*streak,-1,1)
save('culm',layer(tone)*[169,133,81]+layer(blotch)*[22,21,22]+layer(wear)*[32,34,35],(768,512),88)
maps('culm',.19*fibres+.11*streak-.34*flecks-.25*wear,.54+.047*age+.045*streak+.13*wear,(512,384))
for key,base in [('lime','daub'),('soil','earth')]:
    wall=key=='lime'
    # Short irregular inclusions under clay slip, curved broom tracks on soil.
    inclusions=np.zeros_like(x)
    for _ in range(1240 if wall else 230):
        angle=rng.uniform(0,2*np.pi)
        t=np.arange(rng.integers(5,28) if wall else rng.integers(38,137))
        a,b=rng.integers(n,size=2)
        for k in range(1 if wall else 7):
            r=t*t*.0013+k*3.5
            ix=(a+t*np.cos(angle)-r*np.sin(angle)).astype(int)%n
            iy=(b+t*np.sin(angle)+r*np.cos(angle)).astype(int)%n
            inclusions[iy,ix]=np.sin(np.pi*t/len(t))*rng.uniform(-.8,1.5)
    inc=gaussian_filter(inclusions,.63,mode='wrap')
    basecolor=base_rgb(base)
    v=basecolor.mean(2)
    relief=unit(v-gaussian_filter(v,6,mode='wrap'))
    pits=np.maximum(noise(345)-1.69,0)
    patch=noise(11)+.55*noise(51)
    save(key,basecolor+layer(5*patch+inc*(61 if wall else 26)-pits*26),
         (1024,1024) if wall else (768,768),86)
    maps(key,.21*relief+.114*patch-.48*pits+inc*(1.13 if wall else .63),
         (.86 if wall else .78)+.047*patch+.081*pits-.032*relief)
# Split dry ends and damp straw share a directional relief map.
v=value('straw')
stems=unit(gaussian_filter(v,(2,.65),mode='wrap'))
maps('reed',.38*stems+.09*noise(234,12,drift),.81-.051*stems+.033*noise(27,6))

# A single, padded field for the entire 6.51 x 6.62 m floor. Reuse only the
# fine soil detail. Its original broad colour patches made a grid at distance.
def packed_floor():
    size=1536
    gen=np.random.default_rng(8613)
    yy,xx=np.indices((size,size),dtype=np.float32)/size
    def field(k):
        return unit(map_coordinates(gen.standard_normal((k+3,k+3),dtype=np.float32),
                                    [1+yy*k,1+xx*k],order=3))
    original=np.asarray(Image.open(folder/'soil.jpg').convert('L'),np.float32)
    detail=unit(original-gaussian_filter(original,10,mode='wrap'))
    # Bend and blend two differently oriented samples. Only small-scale
    # scratches and grains survive this step, without tile boundaries.
    u=xx+.012*field(5)+.0017*field(19)
    v=yy+.012*field(5)+.0017*field(19)
    def sample(angle,scale):
        c,s=np.cos(angle)*scale,np.sin(angle)*scale
        return map_coordinates(detail,[(v*c-u*s)*len(detail),(u*c+v*s)*len(detail)],
                               mode='grid-wrap',order=1)
    mix=np.clip(.52+.27*field(6),0,1)
    grains=unit(mix*sample(.27,2.74)+(1-mix)*sample(-.83,2.39))
    clouds=field(4)+.55*field(10)+.32*field(24)
    mottling=field(52)+.69*field(124)+.4*field(285)
    dust=gen.standard_normal(xx.shape,dtype=np.float32)
    # Slight polishing along the path through the door.
    track=np.exp(-((xx-.55-.028*np.sin(yy*9))/.12)**2)*(1-yy)
    pigment=3.9*clouds+3.6*mottling+8.6*grains+3*dust+3*track
    colour=np.asarray(Image.open(folder/'soil.jpg'),np.float32).mean(axis=(0,1))
    save('packed',colour+layer(pigment)+layer(clouds)*[1.,.35,-.65],(size,size),82)
    height=.24*grains+.085*mottling+.066*dust
    maps('packed',height*(1-.16*track),.805+.037*clouds+.042*grains-.065*track,(1024,1024))
packed_floor()
