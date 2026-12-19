"""Generate tileable bamboo joints, checking and normal detail over CC0 surface maps."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
src,dst=map(Path,sys.argv[1:])
dst.mkdir(exist_ok=True,parents=True)
def save(name,arr,quality=86):
    Image.fromarray(np.uint8(np.clip(arr,0,255))).save(dst/(name+'.jpg'),quality=quality,optimize=True)
for m,size in [('wood',640),('wood-n',384),('straw',1024),('straw-n',512),('split',768),('weave',512),('weave-n',256),('rings',128)]:
    a=Image.open(src/(m+'.jpg')).convert('RGB')
    a.thumbnail((size,size),Image.Resampling.LANCZOS)
    if m!='split':
        a.save(dst/(m+'.jpg'),quality=84,optimize=True)
        continue
    rng=np.random.default_rng(719)
    y,x=np.indices((a.height,a.width))
    def noise(h,w):
        field=gaussian_filter(rng.normal(size=x.shape),(h,w),mode='wrap')
        return field/field.std()
    fibers=noise(22,.55)
    fleck=noise(4,1.8)
    # Four nodes per texture repeat, at roughly 32 cm intervals.
    d=(y+2.5*noise(70,39)+.58*fleck+96)%192-96
    band=np.exp(-(d/5)**2)
    groove=np.exp(-((d+3)/1.6)**2)
    cracks=np.zeros_like(d)
    for _ in range(155):
        col=rng.integers(a.width)
        start=rng.integers(a.height)
        length=rng.integers(18,112)
        for j in range(length):
            col+=rng.choice([-1,0,1],p=[.045,.91,.045])
            cracks[(start+j)%a.height,col%a.width]=np.sin(np.pi*j/length)**.55
    tone=1+.034*fibers+.025*fleck-.18*band-.34*groove+.16*np.exp(-((d-4)/2.2)**2)-.48*cracks
    save('split',np.asarray(a)*tone[:,:,None],89)
    relief=1.5*band-.85*groove+.052*fibers+.043*fleck-.33*cracks
    dy,dx=np.gradient(relief)
    normals=np.stack((-dx,dy,np.ones_like(dx)),axis=-1)
    save('split-n',127.5+127.5*normals/np.linalg.norm(normals,axis=-1,keepdims=True),85)
