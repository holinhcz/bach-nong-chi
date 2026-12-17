from pathlib import Path as P
import shutil,os,json,zipfile
from PIL import Image,ImageDraw,ImageFont
v=json.loads(P('variants.json').read_text())
folder=P('patch/thu-vien-3d/anh')
folder.mkdir(parents=True,exist_ok=True)
for i,(key,title,d) in enumerate(v):
 Image.open(f'front{i}-0.jpg').resize((384,384),Image.Resampling.LANCZOS).save(folder/(key+'.webp'),quality=89)
font=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',n)
for suffix,title,tag,lod in [('','9 DÁNG','front',0),('-qua','ĐỌT VÀ QUẢ','pick0',0),('-canh','THÂN VÀ CÀNH','bare',0),('-LOD','GÓC DÀN TRẬN · LOD 2','rts',2)]:
 n=478
 width=n*3+14
 pic=Image.new('RGB',(width,3*n+228),'#f4eedc')
 d=ImageDraw.Draw(pic)
 d.rectangle((0,0,width,72),fill='#183f35')
 d.text((width/2,36),'QUẢ VIỆT   /   '+title+'   ·   V2',anchor='mm',font=font(26),fill='#fff3d9')
 for c,label in enumerate(['Cây con','Trưởng thành','Dáng nghiêng']):
  x=8+c*n
  d.text((x+n/2,101),label,anchor='mm',font=font(22),fill='#183f35')
  for r in range(3):
   i=[3,0,6][c]+r
   path=('leaf' if c==0 and tag=='pick0' else tag)+f'{i}-{lod}.jpg'
   y=125+r*(n+33)
   pic.paste(Image.open(path).resize((n-4,n-4),Image.Resampling.LANCZOS),(x,y))
   d.text((x+n/2,y+n+12),v[r][1],anchor='mm',font=font(19),fill='#37523a')
 pic.save('Qua-viet-V2'+suffix+'.jpg',quality=92)
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path as P
n=502
w=n*3+28
pic=Image.new('RGB',(w,3*n+248),'#f5f1e6')
d=ImageDraw.Draw(pic)
def write(x,y,size,t,c='#214039'):
 d.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',size),anchor='mm',fill=c)
d.rectangle((0,0,w,85),fill='#193b32')
write(w//2,41,31,'VẢI THIỀU    /    CẤU TRÚC CHÙM VÀ VỎ QUẢ    ·    V2','#fff0d7')
for row,(files,titles) in enumerate([
 (['cluster0','side0','stem0'],['Trên cây','Nhìn ngang','Nhánh và cuống']),
 (['zoom0','zoom1','zoom2'],['LOD 0  ·  Chi tiết','LOD 1  ·  Tầm trung','LOD 2  ·  Nhìn xa']),
 (['gray0','gray1','gray2'],['LOD 0  ·  Bỏ màu vỏ','LOD 1  ·  Bỏ màu vỏ','LOD 2  ·  Bỏ màu vỏ'])]):
 for i,(name,title) in enumerate(zip(files,titles)):
  x=14+i*n;y=86+(n+51)*row
  write(x+n//2,y+25,22,title)
  pic.paste(Image.open('diag/'+name+'.jpg').resize((n-4,n-4),Image.Resampling.LANCZOS),(x,y+52))
pic.save('Qua-viet-V2-vo-vai.jpg',quality=91)

repo=P(os.environ['GITHUB_WORKSPACE'])
root=repo/'thu-vien-3d'
src=root/'nguon/cay-coi'
dest=src/'qua-viet'
for f in P('.').glob('Qua-viet-V2*.jpg'):shutil.copyfile(f,dest/f.name)
for f in P('patch/thu-vien-3d').glob('*/*'):
 k=root/f.parent.name/f.name
 k.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(f,k)
for f in dest.glob('Qua-viet-V1*.jpg'):f.unlink()
old=dest/'Viec-can-lam-Qua-viet-V1.md'
old.with_name(old.name.replace('V1','V2')).write_text(old.read_text().replace('V1','V2'))
old.unlink()
p=root/'index.html'
s=p.read_text()
assert s.count('qua-1')==30
s=s.replace('qua-1','qua-2')
for k in ['vai-thieu','na-dai','sau-rieng']:
 a="'bo-"+k+"':'V1'"
 assert s.count(a)==1
 s=s.replace(a,a.replace('V1','V2'))
p.write_text(s)
p=src/'README.md'
row=next(r for r in p.read_text().splitlines() if r.startswith('| [Vải thiều, na dai, sầu riêng V1'))
p.write_text(p.read_text().replace(row,row.replace('V1','V2').replace('qua-1','qua-2').replace('[Cành](qua-viet/','[Vỏ vải](qua-viet/Qua-viet-V2-vo-vai.jpg) · [Cành](qua-viet/')))
p=src/'dong_goi.py'
s=p.read_text().replace('Qua-viet-V1.zip','Qua-viet-V2.zip')
a=s.index('def tropic_packages(')
b=s.index('def package(group, destination):')
s=s[:a]+s[a:b].replace('-V1.zip','-V2.zip').replace('compresslevel=3','compresslevel=8')+s[b:]
p.write_text(s)
import subprocess
subprocess.run(['python3',str(p),'qua-viet',str(src/'_goi')],check=True)
for i,label in enumerate(['Vai-thieu','Na-dai','Sau-rieng']):
 z=src/'_goi'/(label+'-V2.zip')
 assert z.stat().st_size<104857600
 with zipfile.ZipFile(z) as f:
  assert not f.testzip()
  assert len([k for k in f.namelist() if k.endswith('.glb')])==9
  assert len([k for k in f.namelist() if k.endswith('.blend')])==3
