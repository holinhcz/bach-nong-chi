"""Generate the four seasons shell plaques and pressed cement tile materials."""
from pathlib import Path
import os, subprocess, random, math
from PIL import Image
import numpy as np
from scipy.ndimage import gaussian_filter
dst=Path(os.environ['STUDIO'])/'tex'
rng=np.random.default_rng(1921)
r=random.Random(1921)
def raster(name,art,w,h,n):
    svg=dst/(name+'.svg')
    svg.write_text(f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{art}</svg>')
    png=svg.with_suffix('.png')
    subprocess.run(['inkscape',str(svg),'-o',str(png),'-w',str(n)],check=True)
    return np.array(Image.open(png).convert('RGB'),float)
def write(name,c,h,rough):
    dy,dx=np.gradient(gaussian_filter(h,.88))
    normals=np.dstack([-dx,dy,np.ones_like(h)])
    normals/=np.linalg.norm(normals,axis=2,keepdims=True)
    def save(a,s,q):
        im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
        if s:im=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
        im.save(dst/(name+s+'.jpg'),quality=q,subsampling=0,optimize=True)
    save(c,'',93);save(normals*127+128,'-n',85);save(rough,'-r',80)
def ring(x,y,a,fill,edge='none',w=.5):
    return f'<circle cx="{x}" cy="{y}" r="{a}" fill="{fill}" stroke="{edge}" stroke-width="{w}"/>'
def path(d,c='white',w=1,f='none'):
    return f'<path d="{d}" stroke="{c}" stroke-linejoin="round" stroke-linecap="round" stroke-width="{w}" fill="{f}"/>'
def at(a,x=0,y=0,t=0,s=1):
    return f'<g transform="translate({x} {y}) rotate({t}) scale({s})">{a}</g>'
def repeat(a,n):
    return ''.join(at(a,t=i*360/n) for i in range(n))
def flower(x,y,size,n):
    petal='M0 -1 Q-3 -3 -2.6 -6 Q-2.4 -9 0 -7.9 Q3 -9 2.8 -5 Q2 -2 0 -1' if n==5 else 'M0 0 Q-1.6 -6 0 -9 Q1.5 -7 0 0'
    a=repeat(path(petal,'black',.24,'white')+path('M0 -1 L.2 -4','black',.22),n)
    if n>6:a+=at(repeat(path(petal,'black',.22,'white'),n),t=11,s=.64)
    a+=ring(0,0,1.62,'black')+repeat(ring(0,-1.12,.39,'white'),7)+ring(0,0,.54,'white')
    return at(a,x,y,r.randint(0,90),size)
def leaf(x,y,t,s=1):
    a=path('M0 0 Q-6 -6 1 -16 Q5 -6 0 0','black',.17,'white')+path('M0 0 Q-1 -6 1 -14','black',.32)
    return at(a,x,y,t,s)
def bird(x,y,angle):
    a=path('M-2 4 L-19 13 L-8 3 Q-4 -3 1 -3 C5 -11 11 -7 10 -4 L14 -3 L10 -2 Q9 8 -2 4','black',.55,'white')
    a+=path('M6 0 Q1 -5 -11 4 Q2 5 6 0 M-7 3 L2 0 M3 4 L1 8 M6 4 L5 8','black',.53,'white')+ring(7,-4,1,'black')
    return at(a,x,y,angle,.78)
def scene(i):
    b='<rect width="100" height="100" fill="black"/>'
    for d,k in [(3.2,.36),(5,.76)]:
        b+=path(f'M{d} {d} H{100-d} V{100-d} H{d} Z','white',k)
    b+=at(repeat(at(path('M0 16 H7 V5 H3 V10 H15 V0','white',.88),-45,-45),4),50,50)
    b+=path('M17 87 Q31 79 43 85 T83 86 M29 90 Q55 87 68 90','white',.67)
    if i==0: # pine
        b+=path('M34 85 Q45 79 34 64 T41 44 Q56 43 58 23 L68 19 L60 26 Q62 43 45 47 T40 65 Q51 77 49 85Z','white',.5,'white')
        b+=path('M41 83 C51 67 16 58 46 45 M42 78 Q43 76 39 70','black',.58)
        for x,y,a,c in [(59,27,49,22),(57,37,70,32),(43,45,31,37),(36,59,22,51),(39,67,67,54)]:
            b+=path(f'M{x} {y} Q{a} {y} {a} {c}','white',1.47)
            for k in (-1,0,1):
                crown=''.join(at(path(f'M0 0 Q1 -6 0 -{r.uniform(6,10):.2f}','white',.59),t=j*8) for j in range(-9,10))
                b+=at(crown,a+7*k,c-4+abs(k)*3,s=.95)
        b+=bird(61,77,7)
    if i==1: # chrysanthemum
        b+=path('M40 85 Q65 59 39 29 M48 74 Q54 54 72 44 M44 81 Q35 68 25 56 M48 53 Q59 31 67 23','white',1.08)
        for x,y,t in [(48,61,-64),(43,80,62),(37,71,-13),(53,66,70),(47,44,6),(34,66,-84),(53,52,15),(57,41,-11),(36,64,-22)]:
            b+=leaf(x,y,t,.86)
        for x,y,s in [(37,31,1.78),(71,44,1.47),(24,54,1.31),(67,21,.85)]:b+=flower(x,y,s,16)
    if i==2: # bamboo
        for a,d,h in [(36,-9,27),(44,7,14),(54,15,30)]:
            for j in range(4):
                x=a+d*j/4;y=85-(85-h)*j/4
                b+=path(f'M{x} {y} l{d/4} {-(85-h)/4+1}','white',1.81)+path(f'M{x-1.7} {y}h3.2','white',.56)
                if j:
                    s=(-1)**(a+j+(a==44))
                    b+=path(f'M{x} {y} q{6*s} -9 {12*s} -9','white',.61)
                    for k in range(4):b+=leaf(x+s*11,y-9,s*(25+41*k),r.uniform(.57,1))
        b+=bird(26,77,-9)
    if i==3: # flowering apricot
        b+=path('M20 85 Q44 65 35 58 L35 37 L28 24 L38 36 L39 52 L57 40 L63 20 L60 41 L39 56 Q48 68 28 85Z','white',.68,'white')
        b+=path('M36 49 L23 38 M37 59 L20 54 M36 75 Q51 64 68 67 L79 53 M39 68 L56 51 M50 47 L45 28 M60 37 L76 23 M62 67 L76 79','white',1.12)
        b+=bird(58,61,7)
        for x,y in [(28,26),(40,35),(22,39),(18,54),(45,48),(51,26),(64,19),(75,26),(68,38),(79,52),(68,68),(76,80),(46,72)]:
            b+=flower(x,y,r.uniform(.53,.99),5)+ring(x-5,y+5,1.25,'white')
    return b
a=raster('kham',''.join(at(scene(i),100*(i%2),100*(i//2)) for i in range(4)),200,200,1152)[:,:,0]/255
y,x=np.indices(a.shape)
wood=np.array(Image.open(dst/'wood.jpg').resize(a.shape),float)*[.42,.29,.25]
v=x*.032+y*.039+1.7*np.sin(y*.075)+np.sin(x*.042)+rng.normal(0,.2,a.shape)
pearl=np.stack([211+36*np.sin(v),221+29*np.sin(v+2),202+49*np.sin(v+1)],axis=2)
write('kham',wood+(pearl-wood)*a[:,:,None],.83*a+wood[:,:,0]*.005,111-57*a+wood[:,:,0]*.21)
# Period inspired encaustic cement tiles, continuous quarter motifs at each junction.
ink,green,cream,rust,ochre='#273e40','#50837b','#e3d4b2','#984f38','#d29652'
def tile(kind):
    b='<rect width="100" height="100" fill="'+cream+'"/>'
    if kind==0:
        b+=at(repeat(at(ring(0,0,30,green,ink,2)+ring(0,0,23,cream,cream)+ring(0,0,19,rust,ink,2)+ring(0,0,10,ochre,cream,2),-50,-50),4),50,50)
        p=path('M0 0 C-34 -20 -6 -28 0 -50 C6 -28 34 -20 0 0',ink,1.3,green)
        p+=path('M0 -7 Q-12 -18 0 -33 Q12 -18 0 -7',cream,1,cream)+path('M0 -8 L-4 -16 L0 -26 L4 -16 Z',ink,1,ink)
        b+=at(repeat(p+at(path('M0 -11 Q-11 -22 0 -32 Q11 -22 0 -11',ink,1.3,ochre),t=45),4)+ring(0,0,11,rust,cream,2)+ring(0,0,4,ochre),50,50)
    if kind==1:
        for y,w,c in [(50,100,ink),(50,87,ochre),(50,76,ink),(50,69,green)]:
            b+=path(f'M0 {y} H100',c,w)
        b+=path('M0 50 Q25 97 50 50 T100 50',cream,4)
        b+=at(repeat(path('M0 0 Q-17 -16 0 -27 Q17 -16 0 0',ink,1.6,cream),4)+ring(0,0,10,rust,ink,2),50,50)
    if kind==2:
        for j,c in [(0,ink),(5,ochre),(10,ink),(14,green)]:
            b+=f'<rect x="{j}" y="{j}" width="{100-2*j}" height="{100-2*j}" fill="{c}"/>'
        b+=at(repeat(path('M0 0 Q-10 -21 0 -31 Q10 -21 0 0',ink,1.1,cream),8)+ring(0,0,10,rust,ink,2),50,50)
    if kind==3:b+=at(repeat(at(ring(0,0,27,green,ink,3)+ring(0,0,15,cream,ochre,4),-50,-50),4),50,50)
    return b
c=raster('bong','<defs><clipPath id="cell"><rect width="100" height="100"/></clipPath></defs>'+''.join(at('<g clip-path="url(#cell)">'+tile(i)+'</g>',100*(i%2),100*(i//2)) for i in range(4)),200,200,768)
y,x=np.indices(c.shape[:2]);edge=np.minimum(191.5-abs(x%384-191.5),191.5-abs(y%384-191.5))
noise=rng.normal(0,1,x.shape)
v=5*noise+gaussian_filter(noise,3)*53+gaussian_filter(noise,17)*242
c=gaussian_filter(c,(.97,.97,0))
c[edge<2]=[118,101,83]
write('bong',c+v[:,:,None],np.minimum(edge,6)*.47+v*.027,142+v*1.8+51*(edge<3))
