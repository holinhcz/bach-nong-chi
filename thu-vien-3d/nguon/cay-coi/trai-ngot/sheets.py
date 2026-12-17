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
 d.text((width/2,36),'TRÁI NGỌT   /   '+title+'   ·   V2',anchor='mm',font=font(26),fill='#fff3d9')
 for c,label in enumerate(['Cây con','Trưởng thành','Dáng nghiêng']):
  x=8+c*n
  d.text((x+n/2,101),label,anchor='mm',font=font(22),fill='#183f35')
  for r in range(3):
   i=[3,0,6][c]+r
   path=('leaf' if c==0 and tag=='pick0' else tag)+f'{i}-{lod}.jpg'
   y=125+r*(n+33)
   pic.paste(Image.open(path).resize((n-4,n-4),Image.Resampling.LANCZOS),(x,y))
   d.text((x+n/2,y+n+12),v[r][1],anchor='mm',font=font(19),fill='#37523a')
 pic.save('Trai-ngot-V2'+suffix+'.jpg',quality=92)
n=550
out=Image.new('RGB',(n*3+24,n+134),'#f4eedc')
d=ImageDraw.Draw(out)
d.rectangle((0,0,out.width,68),fill='#183f35')
d.text((out.width/2,34),'TRÁI NGỌT    /    CẬN CẢNH    ·    V2',anchor='mm',font=font(25),fill='#fff3d9')
for j,(fname,title) in enumerate([('pick00','Râu chôm chôm'),('under1','Hoa thị măng cụt'),('pick02','Chùm nhãn')]):
 x=12+n*j
 out.paste(Image.open(fname+'-0.jpg').resize((n-4,n-4),Image.Resampling.LANCZOS),(x,78))
 d.text((x+n/2,n+103),title,anchor='mm',font=font(22),fill='#183f35')
out.save('Trai-ngot-V2-soi.jpg',quality=94)
