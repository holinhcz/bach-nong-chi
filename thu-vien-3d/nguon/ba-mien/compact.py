"""Compact the maps embedded repeatedly in the downloadable individual GLBs."""
import os
from pathlib import Path
from PIL import Image
base=Path(os.environ['STUDIO'])
dest=base/'tex'
dest.mkdir(exist_ok=True)
for f in (base.parent/'tex').glob('*.jpg'):
    a=Image.open(f)
    a.thumbnail((768,768))
    a.save(dest/f.name,quality=79,optimize=True)
for f in (base.parent/'tex').glob('*.png'):
    a=Image.open(f)
    a.thumbnail((800,800))
    a.save(dest/f.name,optimize=True)
