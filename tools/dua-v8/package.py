from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
root=Path.cwd()
stage=root/'.build/dua'
asset=root/'thu-vien-3d/nguon/cay-coi/dua-viet'
slugs=['dua-non','dua-truong-thanh','dua-sai-qua','dua-gia','dua-moc-cum']
names=['Dừa non','Dừa trưởng thành','Dừa sai quả','Dừa già','Dừa mọc cụm']
jpgdir=root/'dua-viet-360/stills';jpgdir.mkdir(exist_ok=True)
im=Image.new('RGB',(1600,505),'#e3e0cf');d=ImageDraw.Draw(im)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',18)
for i,slug in enumerate(slugs):
 for typ in ('full','detail','leaf'):
  p=stage/'stills'/f'{slug}-{typ}.jpg'
  q=Image.open(p).convert('RGB')
  shutil.copy2(p,jpgdir/p.name)
  if typ=='leaf':continue
  if typ=='full':
   q.thumbnail((275,256))
   if slug=='dua-sai-qua':q.save(root/'thu-vien-3d/anh'/f'{slug}.webp',quality=89)
  q.thumbnail((310,250 if typ=='full' else 204))
  im.paste(q,(i*320+(320-q.width)//2,42 if typ=='full' else 295))
 d.text((i*320+160,22),names[i],anchor='mm',font=f,fill='#23422b')
im.save(asset/'Dua-Viet-V8.jpg',quality=91,optimize=True)
p=asset.parent/'_goi/Dua-Viet-V8.zip'
with ZipFile(p,'w',compression=ZIP_DEFLATED,compresslevel=6) as out:
 for n in ('coconut.py','bank.py','separate.py','verify_fruit.py','README.txt','Dua-Viet-V8.jpg','Ben-dua-V8.glb'):
  out.write(asset/n,n)
 for path in sorted((stage/'patch/thu-vien-3d/tep').glob('dua-*')):
  out.write(path,'patch/thu-vien-3d/tep/'+path.name)
 for f in ('index.html','studio.js','viewer.js'):
  out.write(root/'dua-viet-360'/f,'patch/dua-viet-360/'+f)
 for slug in slugs:
  out.write(root/'thu-vien-3d/anh'/f'{slug}.webp','patch/thu-vien-3d/anh/'+slug+'.webp')
  for name in ('full','detail','leaf'):
   file=f'{slug}-{name}.jpg'
   out.write(jpgdir/file,'patch/dua-viet-360/stills/'+file)
with ZipFile(p) as archive:
 assert archive.testzip() is None and sum(k.endswith('.blend') for k in archive.namelist())==5
print(p,p.stat().st_size)
