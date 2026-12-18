"""Procedural kiln decoration and woven cloth. Run after surfaces.py for each studio."""
from pathlib import Path
import numpy as np, os, math
from PIL import Image, ImageDraw
from math import sin,cos,pi
k=os.environ['HOUSE']
dst=Path(os.environ['STUDIO'])/'tex'
n=k=='ngoi-bac'
h=k=='ruong-hue'
rng=np.random.default_rng(4621)
size=1024
def tile(name,a,grain):
    y,x=np.mgrid[:size,:size]
    m=1+grain*(.42*rng.normal(size=x.shape)+.22*np.sin(x*1.6)+.25*np.sin(y*1.6)+.17*np.sin(.031*x+.018*y))
    a=np.clip(np.asarray(a)*m[...,None],0,255).astype('uint8')
    Image.fromarray(a).save(dst/(name+'.jpg'),quality=93,subsampling=0)
if not n:
    if h:
        cloth=Image.new('RGB',(size,size),'#73263d')
        d=ImageDraw.Draw(cloth)
        for i in range(-1,10):
            for j in range(-1,10):
                x,y=i*128,j*128
                for r,col in [(64,'#bc7653'),(57,'#a45547'),(35,'#d4a65f')]:
                    d.line([(x-r,y),(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=col,width=3)
                for t in range(8):
                    a=pi*t/4
                    def p(s,v):return x+s*cos(a)-v*sin(a),y+s*sin(a)+v*cos(a)
                    d.polygon([p(4,0),p(19,6),p(28,0),p(19,-6)],fill='#ebb875' if t%2 else '#f4d097')
                    d.line([p(8,0),p(21,0)],'#aa6942',2)
                d.ellipse((x-4,y-4,x+4,y+4),'#fcd992')
                d.ellipse((x+56,y+56,x+72,y+72),'#deab64')
        tile('khan',cloth,.129)
    else:
        # Yarn-dyed checks with contrasting fine selvedge threads.
        y,x=np.mgrid[:size,:size]
        def yarn(x):
            x=x%128
            return np.select([x<55,x<61,x<66,x<116,x<122],[0,1,2,1,2],0)
        lut=np.array([[244,226,188],[54,42,36],[151,48,29]],float)
        tile('khan',.5*(lut[yarn(x)]+lut[yarn(y)]),.154)
if n or h:
    # Curved sprays on a wheel-thrown body. Keep the join in clear glaze.
    for name in ('celadon','su'):
        paper=Image.new('RGB',(2048,2048),'#f4efda' if h else '#d4dce0')
        d=ImageDraw.Draw(paper)
        blue='#183466' if h else '#345077'
        mist='#56779c' if h else '#6f8ba2'
        for v,w in [(143,6),(164,13),(197,4),(1808,6),(1842,16),(1873,5)]:
            d.line([(0,v),(2048,v)],blue,w)
        if name=='su':
            for i in range(32):
                x=i*64
                d.line([(x,1570),(x,1474),(x+45,1474),(x+45,1532),(x+24,1532),(x+24,1504)],blue,7)
            for y in [1451,1572,1614]:d.line([(0,y),(2048,y)],blue,6)
        def leaf(x,y,a,l,w,fill):
            pts=[]
            for s in (-1,1):
                for f in np.linspace(0,1,14)[::s]:
                    u=l*f;v=s*w*sin(pi*f)**.73+f*f*w*.42
                    pts.append((x+u*cos(a)-v*sin(a),y+v*cos(a)+u*sin(a)))
            d.polygon(pts,fill,blue,width=4)
            d.line([pts[0],pts[13]],blue,4)
        for i in range(4 if name=='celadon' else 8):
            x=(i+.5)*(512 if name=='celadon' else 256);y=1050
            scale=1 if name=='celadon' else .51
            for j in (-1,1):
                for b in range(2):
                    leaf(x,y+.5*b*100,j*(.16+.54*b)-pi/2+pi/2*j,194*scale,33*scale,mist)
            if h:
                for j in [-2,2,-1,1,0]:
                    leaf(x,y,-pi/2+j*.54,scale*(178-abs(j)*11),scale*46,'#adc0ce')
                d.arc((x-100*scale,y-38*scale,x+100*scale,y+38*scale),0,180,blue,8)
            else:
                for j in range(12):leaf(x,y,j*pi/6,scale*112,scale*21,'#92acc2')
                r=scale*25;d.ellipse((x-r,y-r,x+r,y+r),blue)
            d.line([(x,y),(x+22*scale,y+81*scale),(x-3*scale,y+166*scale)],blue,7)
        tile(name,paper.resize((1024,1024),Image.Resampling.LANCZOS),.047)
