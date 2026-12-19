from PIL import Image
from pathlib import Path
import sys
src,dst=map(Path,sys.argv[1:3])
dst.mkdir(exist_ok=True,parents=True)
for name,mid,far in [('straw',512,256),('straw-n',256,0),('wood',256,128),('weave',256,128),('rings',64,64),('split',384,128)]:
    size=far if sys.argv[3]=='2' else mid
    if not size:continue
    img=Image.open(src/(name+'.jpg'))
    img.thumbnail((size,size),Image.Resampling.LANCZOS)
    img.save(dst/(name+'.jpg'),quality=82,optimize=True)
