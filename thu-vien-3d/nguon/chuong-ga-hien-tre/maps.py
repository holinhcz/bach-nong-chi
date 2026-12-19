"""Prepare small, self-contained JPEG maps from the library's CC0 surface set."""
import sys
from pathlib import Path
from PIL import Image
src,dst=map(Path,sys.argv[1:])
dst.mkdir(exist_ok=True,parents=True)
for m,size in [('wood',384),('straw',640),('straw-n',256),('split',384),('weave',256),('rings',96)]:
    a=Image.open(src/(m+'.jpg')).convert('RGB')
    a.thumbnail((size,size),Image.Resampling.LANCZOS)
    a.save(dst/(m+'.jpg'),quality=84,optimize=True)
