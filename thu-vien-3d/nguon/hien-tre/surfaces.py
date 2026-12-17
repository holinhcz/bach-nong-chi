"""Prepare surface maps for Hiên tre. Source photographs © their authors, Poly Haven (CC0 1.0)."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image,ImageDraw
import json,urllib.request,hashlib,os
out=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))
raw=out/'maps'
raw.mkdir(exist_ok=True,parents=True)
maps=out/'tex';maps.mkdir(exist_ok=True)
rng=np.random.default_rng(3008)
def read(slug):
    p=raw/(slug+'.jpg')
    if not p.is_file():
        def get(url):
            return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NongBachChi-house/2 (personal 3D library)'}),timeout=45).read()
        rec=json.loads(get('https://api.polyhaven.com/files/'+slug))['Diffuse']['1k']['jpg']
        assert rec['url'].startswith('https://dl.polyhaven.org/')
        data=get(rec['url'])
        assert hashlib.md5(data).hexdigest()==rec['md5']
        p.write_bytes(data)
    return np.asarray(Image.open(p).convert('RGB').resize((1024,1024)),float)
def norm(v):
    return (v-v.mean())/v.std()
def field(w,h):
    return norm(map_coordinates(rng.normal(size=(h,w)),[y*h,x*w],mode='grid-wrap'))
def tone(v,col,k=1):
    f=v.mean(2)
    return (1+norm(f)*k)[:,:,None]*np.array(col)+.48*(v-f[:,:,None]-(v-f[:,:,None]).mean((0,1)))
def mapout(name,p,size=768,relief=0,q=81):
    im=Image.fromarray(np.uint8(p.clip(0,255))).resize((size,size),Image.Resampling.LANCZOS)
    im.save(maps/(name+'.jpg'),quality=q)
    if relief:
        h=gaussian_filter(np.array(im.convert('L'),float),.81,mode='wrap')
        dy,dx=np.gradient(h)
        n=np.stack([-dx*relief,dy*relief,np.ones_like(dx)],2)
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        Image.fromarray(np.uint8((n+1)*127.5)).resize((512,512)).save(maps/(name+'-n.jpg'),quality=76,subsampling=0)
y,x=np.mgrid[:1024,:1024]/1024
mapout('wood',tone(read('rough_wood'),[162,118,85],.239),1024,.035,86)
mapout('split',tone(read('bamboo_wall_03'),[183,143,92],.16),768)
clay=read('clay_plaster')
dirt=read('brown_mud_dry')
cracks=read('worn_cracked_plaster')
mud=read('clay_floor_001')
fracture=np.maximum(0,-norm(cracks.mean(2))-.15)
smear=field(14,12)+.49*field(59,68)
fine=field(375,366)
p=tone(clay,[223,199,158],.068)
p+=((smear*.043+fine*.035+.032*norm(dirt.mean(2))-.14*fracture*np.clip(field(6,7)+.05,0,1))[:,:,None])*[186,173,136]
im=Image.fromarray(np.uint8(p.clip(0,255)))
dr=ImageDraw.Draw(im,'RGBA')
for i in range(5300):
    a,b=rng.uniform(0,1024,2)
    dr.line((a,b,a+rng.normal(0,5),b+rng.normal(0,4)),(254,229,161,117) if i%3 else (89,54,19,96),1)
mapout('daub',np.asarray(im),1024,.031,86)
mapout('earth',tone(mud,[154,119,88],.081)+(.035*norm(dirt.mean(2))+.053*smear+.044*fine)[:,:,None]*149,768,.023)
mapout('grit',tone(dirt,[134,126,112],.21),512)
straw=read('thatch_roof_angled')
warp=.012*field(8,4)+.001*field(27,7)
rawstrips=np.stack([map_coordinates(c,[y*1024,(x+warp)*1024],mode='grid-wrap') for c in straw.transpose(2,0,1)],-1)
p=tone(rawstrips,[154,124,83],.247)+field(227,3)[:,:,None]*10
mapout('straw',p,1024,.029,88)
# A very close, repeating weave for the smaller objects.
u=(x+y)*24;v=(x-y)*24
a=np.where((np.floor(u)+np.floor(v))%2==0,u,v)
s=.79+.236*np.sin(np.pi*(a%1))+.049*fine+.027*field(17,21)
s[a%1<.065]*=.43
mapout('weave',s[:,:,None]*[224,177,105],512,0,90)
fabric=tone(read('rough_linen'),[213,207,181],.093)
mapout('cloth',fabric,512)
check=np.where(((x*8)%1<.5),.52,1)*np.where(((y*8)%1<.5),.61,1)
p=fabric*(check[:,:,None]*[.78,.80,.78]+(1-check)[:,:,None]*[.035,.157,.302])
p[(x*8)%1<.036]*=[1,.71,.53];p[(y*8)%1<.027]*=[1,.62,.38]
mapout('khan',p,512,0,89)

# End grain, soot on blued iron, woven mat and pitted green-grey fired clay.
r=np.hypot(x-.43+.014*field(6,6),y-.54+.017*field(7,5))
a=np.arctan2(y-.54,x-.43)
s=.94+.079*np.cos(r*224)+.061*fine+.039*field(65,79)
for t,h in [(-1.2,.18),(.738,.29),(2.68,.211),(-2.577,.35)]:
    s-=.49*((abs(a-t+.01*field(35,31))<.018)&(r>h))
mapout('rings',s[:,:,None]*[166,113,68],256)
s=.87+.126*smear+.128*fine+.07*field(123,117)
mapout('iron',s[:,:,None]*[73,67,62],384,.026)
mapout('reedmat',tone(read('bamboo_wall_03'),[190,153,91],.18),768,.029)
s=.93+.043*smear+.079*fine+.014*np.sin(195*y+.14*smear)
mapout('pottery',s[:,:,None]*[240,234,222],384,.009)
s=.82+.046*field(13,19)+.045*fine+.028*np.sin(x*279+field(8,8))
s[np.minimum((y*9)%1,1-(y*9)%1)<.023]*=.39
mapout('rattan',s[:,:,None]*[189,155,102],512,.021)

# Cobalt underglaze, unrolled around the circumference of the rice bowls.
# UV height 0..1 follows the outline from the foot to the rim and back.
def porcelain():
    rng=np.random.default_rng(823701)
    pot=Image.new("RGB",(2048,512),(237,233,212))
    d=ImageDraw.Draw(pot,'RGBA')
    def ink(a=220):return (20,53,87,a)
    def brush(pts,r=4,color=None):
        d.line([(int(i),int(j)) for i,j in pts],fill=color or ink(),width=r,joint='curve')
    def petal(x,y,theta,l,w,col):
        t=np.linspace(0,np.pi,17)
        dx=np.concatenate([l*(1-np.cos(t))*.5,l*(1+np.cos(t))*.5])
        dy=np.concatenate([np.sin(t)*w,-np.sin(t)*w])
        c,s=np.cos(theta),np.sin(theta)
        pts=list(zip(x+dx*c-dy*s,y+dy*c+dx*s))
        d.polygon(pts,fill=col)
        brush(pts,2,ink(160))
        brush([pts[0],pts[13]],2,(234,227,188,126))
    for y0,w in [(453,4),(435,7),(408,4),(307,5),(293,9),(272,5),(76,4)]:
        brush([(j,y0+1.2*np.sin(j/37)) for j in range(0,2050,2)],w)
    for i in range(8):
        cx=126+i*256;cy=360
        ts=np.arange(-118,119,2)
        brush([(cx+j,cy+12*np.sin(j*.027)+11) for j in ts],4,ink(185))
        for k in [-1,1]:
            for j in range(3):
                petal(cx+k*(28+j*24),cy+7+k*6,k*.84-1.57,38-j*3,7,ink(174))
                petal(cx+k*(57+j*19),cy+11,k*.94+1.57,26,5,ink(192))
        for j in range(7):
            petal(cx,cy,np.pi*2*j/7+.22,28+rng.uniform(-2,2),8,ink(178))
        d.ellipse([cx-7,cy-7,cx+7,cy+7],(137,64,23,224))
    a0=np.array(pot.resize((1024,1024)),float)
    mapout('su',a0*(1+.016*field(34,134)+.019*fine)[:,:,None],768,.004,94)
porcelain()
# Pale palm leaf with a fibre running down each panel. The long edge wraps the hat.
grain=field(109,6)*.08+fine*.049
mapout('palm',(1+grain)[:,:,None]*[215,180,120],512,.014)
