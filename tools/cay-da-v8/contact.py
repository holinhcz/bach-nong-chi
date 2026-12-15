import pathlib,sys
from PIL import Image,ImageDraw,ImageFont
a=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
for v,tag in [(0,'Đa làng'),(1,'Đa bến nước'),(2,'Đa rừng')]:
 id=['da-lang','da-ben','da-rung'][v]
 for rev in ['v7','v8']:
  f=a/(id+'-'+rev+'-la.jpg')
  if rev=='v8':(out/f.name).write_bytes(f.read_bytes())
img=Image.new('RGB',(1440,885),'#d7ddd1');d=ImageDraw.Draw(img)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',21)
for j,id in enumerate(['da-lang','da-ben','da-rung']):
 for i,rev in enumerate(['v7','v8']):
  im=Image.open(a/(id+'-'+rev+'-la.jpg')).convert('RGB');im.thumbnail((458,396),Image.Resampling.LANCZOS)
  x=15+j*480;y=40+i*434
  img.paste(im,(x+(458-im.width)//2,y));d.text((x+7,y-31),['Đa làng','Đa bến nước','Đa rừng'][j]+' · '+rev.upper(),font=font,fill='#32463a')
img.save(out/'phien-la-v8.jpg',quality=91,optimize=True)
