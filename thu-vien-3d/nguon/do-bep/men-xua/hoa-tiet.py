# Original hand-drawn vector brush shapes for the underglaze, not a photograph.
import math, subprocess, pathlib
import numpy as np
from PIL import Image, ImageFilter
ga="""
<g fill="#313c32">
<path d="M162 128C137 92 115 75 70 68 47 65 31 75 19 93 48 76 86 99 121 132 147 157 173 160 178 144Z"/>
<path d="M162 132C147 86 94 51 44 57 36 57 28 61 21 67 71 62 110 91 142 136Z"/>
<path d="M147 141C108 106 60 103 40 136 77 113 108 136 128 151Z"/>
<path d="M153 144C117 122 91 136 76 161 106 146 121 150 147 159Z"/>
<path d="M119 140C146 150 154 114 179 108 198 103 207 91 214 61 217 46 231 39 246 50 254 58 247 68 242 77 243 95 250 109 244 135 233 169 193 180 161 168 144 162 128 151 119 140Z"/>
</g>
<path fill="#9c4935" d="M213 64C222 58 229 53 240 56 231 68 233 83 233 93 229 118 213 135 189 146 204 124 208 89 213 64Z"/>
<path fill="#b05843" d="M217 50Q211 42 219 39L218 28Q230 27 230 40L237 24Q245 23 244 40L255 34Q263 38 250 52Z M251 67Q258 76 249 88 240 86 245 72Z"/>
<path fill="#8d693f" d="M249 58l19 7-19 5z"/>
<ellipse cx="242" cy="58" rx="3.4" ry="3" fill="#ebe0bd"/><circle cx="243" cy="58" r="1.8" fill="#28352c"/>
<path fill="#526847" d="M150 140Q170 116 193 124 183 149 150 149 156 144 166 140Z"/>
<path fill="none" stroke="#826247" stroke-width="4" stroke-linecap="round" d="M169 164l-7 19 13 12m-13-12l-14 10m45-24-2 18 17 7m-17-7l-13 7"/>
<path d="M22 190Q29 167 43 153 34 179 31 185 51 174 57 174 47 188 33 192z M247 197Q263 183 266 168 247 177 243 194L240 177 232 199Z" fill="#61774d"/>
<path d="M68 196q17-9 28-2-20 7-28 2m143 5q7-7 16-4-5 6-16 4" fill="#9d7c59"/>
"""
hoa="""
<g fill="#305b7e">
<path d="M63 177C83 155 104 153 122 152 100 179 73 179 63 177ZM176 153Q215 139 248 170 207 175 176 153ZM100 130q-35 3-57-21 37-1 57 21m94-12q35-22 56-13-25 22-56 13"/>
<path fill="none" stroke="#416888" stroke-width="3" d="M29 192Q120 178 151 110 172 163 272 191M107 154q-11-21-41-35m117 40q12-27 39-42"/>
</g>
"""
for i in range(9):
 a=i*40
 hoa+=f'<path transform="rotate({a} 150 99)" d="M150 98C126 91 130 67 150 42 172 64 171 87 150 98Z" fill="{["#4b7494","#597f9e","#3a6589"][i%3]}" stroke="#315d84" stroke-width="1.2"/>'
for i in range(7):
 hoa+=f'<path transform="rotate({i*51.4+13} 150 99)" d="M150 99Q137 92 148 69 160 84 150 99Z" fill="#83a0b5" stroke="#476e93" stroke-width="1"/>'
hoa+='<circle cx="150" cy="99" r="10" fill="#355e80"/><path d="M143 100q6-11 14-3m-10 8 7-1" fill="none" stroke="#b1bdba" stroke-width="2"/>'

def make(kind, form, dest):
 rng=np.random.default_rng(91+len(form)+(kind=='lam')*9)
 base=np.array((231,220,196) if kind=='ga' else (227,231,217))
 art=ga if kind=='ga' else hoa; edge='#527250' if kind=='ga' else '#416887'
 svg=lambda x:f'<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">{x}</svg>'
 path=pathlib.Path(dest)
 if form=='dia':
  marks=f'<circle cx="512" cy="512" r="476" fill="none" stroke="{edge}" stroke-width="13" opacity=".89"/><circle cx="512" cy="512" r="453" fill="none" stroke="{edge}" stroke-width="4" opacity=".62"/>'
  marks+=f'<g transform="translate(233 280) scale(1.87)">{art}</g>'
  if kind=='lam':
   for i in range(12):
    marks+=f'<path transform="rotate({30*i} 512 512)" d="M489 97q27-22 50 0-24-10-50 0m23-8q-8-12 0-23 8 12 0 23" fill="{edge}" opacity=".7"/>'
 else:
  def brush(y, width, color):
   knots=list(range(0,1025,8)); hi=[y+1.75*math.sin(t/47)+.65*math.sin(t/21)+rng.uniform(-.48,.48) for t in knots]
   pts=[(x,z-width*.5) for x,z in zip(knots,hi)]+[(x,z+width*.5) for x,z in reversed(list(zip(knots,hi)))]
   return '<polygon points="'+' '.join(f'{x},{z:.2f}' for x,z in pts)+f'" fill="{color}" opacity=".90"/>'
  marks=brush(600,14,edge)+brush(624,6,edge)+brush(930,11,edge)
  for x in (157,669):
   marks+=f'<g transform="translate({x} 640) scale(.67 1.23)">{art}</g>'
  marks+=f'<path d="M39 832q14-22 33-30-10 23-33 30m474 0q13-21 33-30-10 23-33 30" fill="{edge}" opacity=".65"/>'
 tmp=path.with_suffix('.svg')
 tmp.write_text(svg(marks))
 subprocess.run(['inkscape',str(tmp),'--export-filename='+str(path)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 im=Image.open(path).convert('RGBA'); tmp.unlink()
 yy,xx=np.mgrid[0:1024,0:1024]
 slow=1.16*np.sin(xx/83+yy/151)+1.35*np.cos(yy/125-xx/59)+.60*np.sin(yy/15+xx/27)
 fine=rng.normal(0,.60,(1024,1024))
 freckles=(rng.random((1024,1024))<.0023)*rng.uniform(2,11,(1024,1024))
 field=slow+fine-freckles
 layer=np.asarray(im).astype(float)
 alpha=np.asarray(im.getchannel('A').filter(ImageFilter.GaussianBlur(.80))).astype(float)/255
 strength=.90+.028*np.sin(xx/13+yy/36)+.034*np.sin(yy/4.7+xx/24)
 mix=alpha*strength
 paper=base[None,None,:]+field[:,:,None]
 pix=(paper*(1-mix[:,:,None])+mix[:,:,None]*(layer[:,:,:3]+.4*field[:,:,None]))
 Image.fromarray(np.rint(pix).clip(0,255).astype('uint8')).save(path.with_suffix('.jpg'),quality=94,subsampling=0,optimize=True); path.unlink()
if __name__=='__main__':
 import sys
 out=pathlib.Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
 for form in ('chen','dia','to'):
  for kind in ('ga','lam'):
   make(kind,form,out/(form+'-'+kind+'.png'))
