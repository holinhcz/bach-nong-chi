"""Original long, lân, quy and phụng designs fired in a chipped ceramic palette."""
from pathlib import Path
import os,subprocess,math
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
dst=Path(os.environ['STUDIO'])/'tex'
blue='#244463';dark='#132f40';green='#388780';red='#a94932';gold='#edb85f';milk='#f9efd2';sea='#a1ccc0'
def line(d,c,w=2,f='none'):
    return f'<path d="{d}" fill="{f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def dot(x,y,r,f,c=dark,w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{c}" stroke-width="{w}"/>'
def at(a,x,y,t=0,k=1):
    return f'<g transform="translate({x} {y}) rotate({t}) scale({k})">{a}</g>'
def plume(c):
    return line('M0 0 Q-12 -14 0 -36 Q13 -18 0 0Z',dark,1,c)+line('M0 -2 L0 -26',milk,1.2)
def head():
    a=''.join(at(plume(c),8,5,t,.95) for t,c in [(25,red),(46,gold),(66,red),(89,gold),(110,red)])
    a+=line('M1 -8 L17 -29 L16 -22 L32 -29 M15 -21 L27 -18',gold,3)
    a+=line('M-8 8 Q-17 7 -25 12 L-20 17 Q-6 19 2 12 L7 1Z',dark,1,red)
    a+=line('M-9 1 Q-6 -17 9 -10 Q25 1 8 13 L2 8 L-2 5 L-22 7 Q-33 -4 -21 -5Z',blue,1,green)
    a+=dot(-5,-4,5,milk)+dot(-7,-4,2,dark)+dot(-22,-2,2,red)
    a+=line('M-14 -10 Q-5 -7 9 -16 M-18 6 L-15 12 L-12 6',milk,1.5,milk)
    a+=line('M-17 3 Q-35 1 -32 -15 T-40 -24 M-17 3 Q-38 5 -31 19 T-36 34',gold,1.5)
    a+=line('M4 10 Q-8 26 2 32 Q3 22 12 17',gold,1.5,red)
    return a
def swirl(x,y,k):
    return at(line('M-17 4 Q-25 0 -19 -5 Q-15 -10 -11 -7 Q0 -23 11 -8 Q23 -9 21 1 Q15 12 4 6 Q-3 2 3 -4 Q10 -7 10 0 Q7 3 5 0 M-24 6 Q-19 1 -9 3 T8 10 H25',sea,2),x,y,0,k)
def beast(i):
    a=dot(100,100,99,blue,gold,1.8)+dot(100,100,94,milk,green,2)+dot(100,100,88,blue,gold,1.8)
    for t in range(0,360,10):a+=at(dot(0,-91,1.6,red,red,0),100,100,t)
    a+=swirl(55,113,.67)+swirl(138,64,.67)+swirl(96,39,.5)
    for y in range(141,167,8):
        for x in range(58+(y-141),152-(y-141),18):
            a+=at(line('M-9 2 Q0 -10 9 2 M-6 4 Q0 -3 6 4',sea,1.5),x,y)
    if i==0:
        d='M73 71 C123 10 147 130 85 111 C52 101 71 73 99 105 Q140 176 166 87'
        for c,w in [(dark,23),(gold,20),(red,16),(green,11)]:a+=line(d,c,w)
        for j in range(12):
            t=j*.24
            a+=at(line('M-4 0 L0 -9 L4 0',gold,1,red),95+34*math.cos(t-2.1),87+37*math.sin(t-2.1),math.degrees(t)-30)
        for x,y,t in [(106,62,-20),(122,102,145),(91,111,35)]:
            a+=at(line('M0 0 l-10 18 -17 4 M-27 22l-6 -5 M-27 22l-7 3 M-27 22l1 6',gold,3),x,y,t)
        a+=at(head(),66,74,-20,.96)+dot(40,109,7,red,gold,2)
    if i==1:
        a+=line('M131 94 Q165 100 146 67 Q144 43 173 76 Q168 48 155 49 Q167 34 135 46 Q122 53 136 73 T127 83Z',gold,2,red)
        for x,y,s in [(134,101,1),(103,102,1),(86,103,-1),(69,97,-1)]:
            a+=at(line('M6 0 L-6 21 L2 38 H-14 Q-17 33 -10 30 L-20 16 L-12 0Z',gold,1.8,green),x,y,-19*s)
        a+=line('M62 84 Q78 63 105 78 Q152 62 140 108 Q130 123 115 107 L79 119 Q53 107 62 84Z',gold,2,green)
        for x,y in [(86,92),(104,93),(121,89),(130,102),(96,104)]:a+=dot(x,y,6,red,gold,1)
        a+=at(head(),66,70,8,.94)
        a+=dot(49,137,13,red,gold,2)+at(''.join(at(line('M0 -12 L0 12',gold,1.1),0,0,t) for t in [0,60,120]),49,137)
    if i==2:
        a+=line('M67 107 Q46 100 53 84 Q43 58 28 83 Q40 86 40 94 Q51 126 77 122 L64 137 L82 132 L95 115 L120 116 L132 135 L146 130 L135 110 Q155 122 171 99 L151 102',gold,2,green)
        a+=dot(41,79,3,milk)+dot(40,79,1.4,dark)
        a+=line('M57 111 Q60 72 104 69 Q140 71 157 111 Q109 132 57 111Z',gold,3,red)
        for x,y in [(76,102),(103,100),(130,102),(89,84),(116,84)]:
            a+=at(line('M-12 0 L-6 -10 H6 L12 0 L6 10 H-6Z',gold,1.5,green),x,y)+dot(x,y,4,blue,milk,1)
        a+=line('M56 109 Q114 120 157 109',milk,3)
        a+=at(line('M-26 0 Q-15 -12 0 -1 Q14 -13 26 0 L26 14 Q13 6 0 14 Q-13 6 -26 14Z',gold,2,milk)+line('M0 -1 L0 14',red,1.5),105,52)
    if i==3:
        for j in range(5):
            c=[red,gold,green,milk,red][j]
            x=101+j*13;y=158-j*14
            a+=line(f'M91 105 Q136 {123+j*4} {x} {y}',c,5)
            a+=at(plume(c)+dot(0,-24,3.2,blue,gold,1),x,y-5,149-j*30,.76)
        for j in range(8):a+=at(plume([gold,red,sea][j%3]),91,89,6+j*9,1.62)
        a+=line('M100 108 Q70 111 65 81 Q61 65 46 77 L35 73 L46 67 Q62 44 78 79 Q87 91 107 86Z',gold,2,red)
        a+=dot(54,66,3,milk)+dot(53,66,1,dark)
        a+=line('M53 59 Q58 43 76 42 Q56 56 70 60 M80 104 L78 121 L66 129 M96 105 L98 121 L87 129',gold,2)
        a+=at(plume(green),95,102,96,.93)
    return a
svg=dst/'linh.svg'
svg.write_text('<svg width="400" height="400" xmlns="http://www.w3.org/2000/svg"><rect width="400" height="400" fill="#f1d49b"/>'+''.join(at(beast(i),200*(i%2),200*(i//2)) for i in range(4))+'</svg>')
subprocess.run(['inkscape',str(svg),'-w','1024','-o',str(dst/'linh.png')],check=True)
rgb=np.asarray(Image.open(dst/'linh.png').convert('RGB'),float)
rng=np.random.default_rng(1888)
def material(name,c,h,r):
    y,x=np.gradient(gaussian_filter(h,.65))
    n=np.dstack((-x,y,np.ones_like(y)))
    n/=np.linalg.norm(n,axis=2,keepdims=True)
    for suffix,m in [('',c),('-n',128+n*127),('-r',r)]:
        im=Image.fromarray(np.clip(m,0,255).astype(np.uint8))
        if suffix: im=im.resize((512,512),Image.Resampling.LANCZOS)
        im.save(dst/(name+suffix+'.jpg'),quality=90 if not suffix else 81,subsampling=0,optimize=True)
y,x=np.indices((1024,1024))
cells=cKDTree(rng.random((9000,2))*1024)
d,idx=cells.query(np.stack([x,y],axis=2),2)
rim=np.clip(d[:,:,1]-d[:,:,0],0,1)
noise=rng.normal(0,1,x.shape)
v=rng.normal(1,.078,len(cells.data))[idx[:,:,0]]
material('linh',rgb*(v*(.8+.2*rim))[:,:,None]+noise[:,:,None]*4,1.83*rim+.009*rgb[:,:,1]+.04*noise,92*v+101*(1-rim))
# Flat ngoi liet in individual lapped courses. Vary the kiln colour and moss at seams.
t=np.array(Image.open(dst/'clay.jpg').convert('RGB').resize(x.shape),float)
base=gaussian_filter(noise,12,mode='wrap')*29
a=(x%128);b=y%256
l=np.minimum(a,128-a)
k=np.clip((l-.7)/2.3,0,1)
bake=rng.uniform(.81,1.09,(4,8))[y//256,x//128]
moss=np.clip((base-.72+np.exp(-l/12))*.69,0,.65)
c=t*[.67,.42,.326]*bake[:,:,None]
c=c*(1-moss[:,:,None])+np.array([100,103,67])*moss[:,:,None]
material('liet',c*(.38+k*.62)[:,:,None],k*3.4+.01*t[:,:,1]+.052*noise,169+noise*6+40*moss)
