"""Prepare a separate set of textures for the standalone prop exports.
Preserve UV resolution, normal and roughness data, avoid re-embedding
the largest high quality JPEGs uncompressed in dozens of files.
"""
from pathlib import Path
import os, shutil
from PIL import Image
base=Path(os.environ['STUDIO'])
folder=base/'pieces'/'tex'
folder.mkdir(exist_ok=True,parents=True)
for f in (base/'tex').iterdir():
    if f.suffix not in ['.jpg','.png']:continue
    if f.suffix=='.jpg' and f.stat().st_size>100000 and '-' not in f.name:
        Image.open(f).save(folder/f.name,quality=80,optimize=True)
        if (folder/f.name).stat().st_size<f.stat().st_size:continue
    shutil.copyfile(f,folder/f.name)
