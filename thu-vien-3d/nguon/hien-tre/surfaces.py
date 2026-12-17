"""Prepare surface maps for Hiên tre. Source photographs © their authors, Poly Haven (CC0 1.0)."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image,ImageDraw
import json,urllib.request,hashlib,os
out=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))
raw=out/'maps'
raw.mkdir(exist_ok=True,parents=True)
maps=out/'tex';maps.mkdir(exist_ok=True)
rng=np.random.default_rng(3008)
def read(slug):
    p=raw/(slug+'.jpg')
    if not p.is_file():
        def get(url):
            return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NongBachChi-house/2 (personal 3D library)'}),timeout=45).read()
        rec=json.loads(get('https://api.polyhaven.com/files/'+slug))['Diffuse']['1k']['jpg']
        assert rec['url'].startswith('https://dl.polyhaven.org/')
        data=get(rec['url'])
        assert hashlib.md5(data).hexdigest()==rec['md5']
        p.write_bytes(data)
    return np.asarray(Image.open(p).convert('RGB').resize((1024,1024)),float)
def norm(v):
    return (v-v.mean())/v.std()
def field(w,h):
    return norm(map_coordinates(rng.normal(size=(h,w)),[y*h,x*w],mode='grid-wrap'))
def tone(v,col,k=1):
    f=v.mean(2)
    return (1+norm(f)*k)[:,:,None]*np.array(col)+.48*(v-f[:,:,None]-(v-f[:,:,None]).mean((0,1)))
def mapout(name,p,size=768,relief=0,q=81):
    im=Image.fromarray(np.uint8(p.clip(0,255))).resize((size,size),Image.Resampling.LANCZOS)
    im.save(maps/(name+'.jpg'),quality=q)
    if relief:
        h=gaussian_filter(np.array(im.convert('L'),float),.81,mode='wrap')
        dy,dx=np.gradient(h)
        n=np.stack([-dx*relief,dy*relief,np.ones_like(dx)],2)
        n/=np.linalg.norm(n,axis=2,keepdims=True)
        Image.fromarray(np.uint8((n+1)*127.5)).resize((512,512)).save(maps/(name+'-n.jpg'),quality=76,subsampling=0)
y,x=np.mgrid[:1024,:1024]/1024
lumber=read('rough_wood')
mapout('wood',tone(lumber,[157,109,76],.212),1024,.018,89)
mapout('split',tone(read('bamboo_wall_03'),[183,143,92],.16),768)
clay=read('clay_plaster')
dirt=read('brown_mud_dry')
cracks=read('worn_cracked_plaster')
mud=read('clay_floor_001')
fracture=np.maximum(0,-norm(cracks.mean(2))-.15)
smear=field(14,12)+.49*field(59,68)
fine=field(375,366)
p=tone(clay,[223,199,158],.068)
p+=((smear*.043+fine*.035+.032*norm(dirt.mean(2))-.14*fracture*np.clip(field(6,7)+.05,0,1))[:,:,None])*[186,173,136]
im=Image.fromarray(np.uint8(p.clip(0,255)))
dr=ImageDraw.Draw(im,'RGBA')
for i in range(5300):
    a,b=rng.uniform(0,1024,2)
    dr.line((a,b,a+rng.normal(0,5),b+rng.normal(0,4)),(254,229,161,117) if i%3 else (89,54,19,96),1)
mapout('daub',np.asarray(im),1024,.031,86)
mapout('earth',tone(mud,[154,119,88],.081)+(.035*norm(dirt.mean(2))+.053*smear+.044*fine)[:,:,None]*149,768,.023)
mapout('grit',tone(dirt,[134,126,112],.21),512)
straw=read('thatch_roof_angled')
warp=.012*field(8,4)+.001*field(27,7)
rawstrips=np.stack([map_coordinates(c,[y*1024,(x+warp)*1024],mode='grid-wrap') for c in straw.transpose(2,0,1)],-1)
p=tone(rawstrips,[154,124,83],.247)+field(227,3)[:,:,None]*10
mapout('straw',p,1024,.029,88)
# Background fields shared by natural fibres and fired clay.
fabric=tone(read('rough_linen'),[219,211,188],.113)
# Cobalt underglaze, unrolled around the circumference of the rice bowls.
# UV height 0..1 follows the outline from the foot to the rim and back.
def porcelain():
    rng=np.random.default_rng(823701)
    pot=Image.new("RGB",(2048,512),(237,233,212))
    d=ImageDraw.Draw(pot,'RGBA')
    def ink(a=220):return (20,53,87,a)
    def brush(pts,r=4,color=None):
        d.line([(int(i),int(j)) for i,j in pts],fill=color or ink(),width=r,joint='curve')
    def petal(x,y,theta,l,w,col):
        t=np.linspace(0,np.pi,17)
        dx=np.concatenate([l*(1-np.cos(t))*.5,l*(1+np.cos(t))*.5])
        dy=np.concatenate([np.sin(t)*w,-np.sin(t)*w])
        c,s=np.cos(theta),np.sin(theta)
        pts=list(zip(x+dx*c-dy*s,y+dy*c+dx*s))
        d.polygon(pts,fill=col)
        brush(pts,2,ink(160))
        brush([pts[0],pts[13]],2,(234,227,188,126))
    for y0,w in [(453,4),(435,7),(408,4),(307,5),(293,9),(272,5),(76,4)]:
        brush([(j,y0+1.2*np.sin(j/37)) for j in range(0,2050,2)],w)
    for i in range(8):
        cx=126+i*256;cy=360
        ts=np.arange(-118,119,2)
        brush([(cx+j,cy+12*np.sin(j*.027)+11) for j in ts],4,ink(185))
        for k in [-1,1]:
            for j in range(3):
                petal(cx+k*(28+j*24),cy+7+k*6,k*.84-1.57,38-j*3,7,ink(174))
                petal(cx+k*(57+j*19),cy+11,k*.94+1.57,26,5,ink(192))
        for j in range(7):
            petal(cx,cy,np.pi*2*j/7+.22,28+rng.uniform(-2,2),8,ink(178))
        d.ellipse([cx-7,cy-7,cx+7,cy+7],(137,64,23,224))
    a0=np.array(pot.resize((1024,1024)),float)
    mapout('su',a0*(1+.016*field(34,134)+.019*fine)[:,:,None],1024,0,95)
porcelain()
# Pale palm leaf with a fibre running down each panel. The long edge wraps the hat.
grain=field(109,6)*.08+fine*.049
mapout('palm',(1+grain)[:,:,None]*[215,180,120],512,.014)

# Underglaze sprigs on the teapot, laid out in cylindrical coordinates.
def tea_glaze():
    image=Image.new('RGB',(3072,768),(117,167,151))
    brush=ImageDraw.Draw(image,'RGBA')
    r=np.random.default_rng(7330)
    def stroke(pts,tone,width):
        brush.line([(round(x),round(y)) for x,y in pts],tone,width,joint='curve')
    def daub(x,y,a,L,W,ink):
        t=np.arange(25)*np.pi/12
        v=L*(.5-.5*np.cos(t))
        w=W*np.sin(t)*(.86-.31*np.cos(t))
        c=np.cos(a);s=np.sin(a)
        xy=list(zip(x+c*v-s*w,y+c*w+s*v))
        brush.polygon(xy,ink)
        stroke([xy[0],(x+v[9]*c,y+v[9]*s)],(94,78,23,113),2)
    bark=(49,69,48,224)
    for center in (768,2304):
        points=[(-403,480),(-326,444),(-285,449),(-205,404),(-129,418),(-32,396),(80,338),(142,344),(225,291),(320,309)]
        for j,pt in enumerate(points[1:]):
            ax,ay=points[j];bx,by=pt
            stroke([(center+ax,ay),(center+bx,by)],bark,14-j)
            if j%2==1:
                stroke([(center+bx,by),(center+bx+9,by+41),(center+bx+104,by+87)],bark,5)
                for i in range(4):
                    daub(center+bx+44+i*15,by+60+i*7,.94-1.45*(i%2),r.uniform(55,83),11,(27,84,61,196))
        for x0,y0 in [(-246,302),(-86,357),(56,256),(174,389),(318,274),(-132,502),(70,473)]:
            x0+=center
            ax,ay=min(points,key=lambda pt:(pt[0]+center-x0)**2+(pt[1]-y0)**2)
            stroke([(center+ax,ay),(x0-14,y0+19),(x0,y0)],bark,6)
            daub(x0-25,y0,3.75,78,12,(37,75,45,200))
            for k in range(5):
                daub(x0,y0,k*np.pi*.4+.19,r.uniform(39,61),r.uniform(19,27),(255,242,198,239))
            for k in range(11):
                xx=x0+17*np.cos(k*2.4);yy=y0+17*np.sin(k*2.4)
                stroke([(x0,y0),(xx,yy)],(201,94,21,222),2)
                brush.ellipse((xx-3,yy-3,xx+3,yy+3),(146,58,26,247))
            brush.ellipse((x0-7,y0-7,x0+7,y0+7),(222,134,57,251))
    for j in (123,143,616,631):
        stroke([(0,j),(3071,j)],(31,80,65,176),6 if j%2 else 3)
    a=np.array(image.resize((1024,1024)),float)
    mapout('celadon',a*(1+.033*field(21,24)+.019*field(91,82)+.018*fine)[:,:,None],1024,0,95)
tea_glaze()

# V6. Height and roughness come from the surface structure, independently of
# the pigment. All normal maps use the OpenGL (+Y) convention.
rng=np.random.default_rng(6027)
pi=np.pi
tau=2*pi
def clamp(a):return a.clip(0,1)
def rgb(a):return a[:,:,None]
def physical(name,height,rough,size=384,metal=None,depth=1):
    # Downsample once before measuring slopes to minimise aliasing on mobile.
    a=np.asarray(Image.fromarray(height.astype('float32')).resize((size,size),Image.Resampling.LANCZOS))
    du=(np.roll(a,-1,axis=1)-np.roll(a,1,axis=1))*depth
    dv=(np.roll(a,-1,axis=0)-np.roll(a,1,axis=0))*depth
    normal=np.stack([-du,dv,np.ones_like(du)],2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    Image.fromarray(np.uint8((normal+1)*127.5)).save(maps/(name+'-n.jpg'),quality=87,subsampling=0)
    if rough is None:return
    shade=clamp(rough)
    if metal is not None:shade=np.stack([np.ones_like(x),shade,clamp(metal)],2)
    Image.fromarray(np.uint8(shade*255)).resize((256,256),Image.Resampling.LANCZOS).save(maps/(name+'-r.jpg'),quality=87,subsampling=0)
def fibrous(name,base,cross,warp,dyed):
    # Alternate warp/weft at each crossing, shade the compressed edges.
    a=x*cross+.083*field(12,13);b=y*warp+.071*field(8,19)
    top=(np.floor(a)+np.floor(b))%2==0
    f=np.where(top,a,b)
    crown=np.sin(pi*(f%1))**.46
    thread=np.where(top,field(cross*2,17),field(16,warp*2))
    h=crown+.072*thread+.034*fine
    tint=.788+.245*crown+.039*thread+.014*fine
    if dyed:
        i,j=(x*8)%1,(y*8)%1
        color=np.where(i<.5,.448,1)*np.where(j<.5,.59,1)
        tint=rgb(tint)*(rgb(color)*[.872,.886,.89]+rgb(1-color)*[.026,.169,.32])
        tint[(i<.028)|(j<.023)]*=[1,.661,.433]
        tint[(abs(i-.43)<.012)|(abs(j-.43)<.012)]*=[.72,.88,.92]
    else:tint=rgb(tint)
    mapout(name,base*tint,1024 if dyed else 768,0,88)
    physical(name,h,.837-.049*thread+.03*smear,512,depth=.43)
fibrous('cloth',fabric,89,76,False)
fibrous('khan',fabric,100,100,True)
# Thin mosquito netting. The viewer reads the openings as a separate alpha mask.
gauze=np.minimum(np.sin(pi*((x*32)%1))**2,np.sin(pi*((y*32)%1))**2)
mesh=clamp(1.28-3.6*gauze)
rgba=np.dstack([np.clip(216+30*mesh,0,255),205+24*mesh,177+26*mesh,16+204*mesh])
Image.fromarray(np.uint8(rgba)).resize((256,256),Image.Resampling.LANCZOS).save(maps/'muslin.png')
def plaits(name,a,b,base,twilled=False):
    a=a+.037*field(8,17);b=b+.024*field(13,10)
    pick=np.floor(a)+np.floor(b)
    over=pick%4<2 if twilled else pick%2<1
    f=np.where(over,a,b)
    # Serrations in the fibre and a dark recess at either side of each splint.
    m=f%1;u=clamp(np.minimum(m,1-m)*15)
    height=(.52+.19*np.sin(pi*m)+.037*np.cos(18*pi*f)+.07*fine)*u
    lift=np.where(over,np.sin(pi*(b%1)),np.sin(pi*(a%1)))
    height+=lift*.16*u
    band=.51+.44*u+.039*smear+.043*fine+.116*(lift-.5)+.033*np.cos(tau*f*5)
    band+=np.where(over,.018,-.034)
    # Random colour follows a whole reed, independent of the one crossing it.
    band+=np.where(over,.074*np.sin(np.floor(a)*42.3),.07*np.cos(np.floor(b)*35.9))
    mapout(name,rgb(band)*base,768,0,85)
    physical(name,height,.73-.084*lift+.037*smear,512,depth=.53)
plaits('weave',(x+y)*27,(x-y)*27,[218,175,110],True)
plaits('reedmat',x*47,y*52,[204,166,104])
# Parallel sedge and thread that loops around every other stalk.
sedge=y*122+.17*field(4,14)
tie=np.minimum((x*12)%1,1-(x*12)%1)
stem=np.sin(pi*(sedge%1))**.59
twist=clamp(1-37*tie)*(.74+.22*np.cos(pi*sedge))
strength=.74+.215*stem+.058*field(3,148)+.038*fine+.012*smear
reed=rgb(strength)*[194,157,98]
mapout('rattan',reed*(1-rgb(twist))+rgb(twist)*[93,65,44],1024,0,85)
physical('rattan',stem*.36+twist*.78,.71+.067*field(7,83),512,depth=.53)

# Timber fibres, bark and radial end grain. A cut board has small knife
# scores with recessed centres and polished lips, distinct from cracked fuel.
annual=norm(lumber.mean(2))
physical('wood',.093*annual+.037*field(448,31),.647-.069*annual+.046*smear,512,depth=.86)
rad=np.hypot(x-.43+.013*field(4,5),y-.54+.015*field(4,4))
angle=np.arctan2(y-.54,x-.43)
k=rad*44+field(8,9)*.096+.13*np.sin(angle*5)
growth=(1-np.cos(tau*k))**3/8
ray=np.cos(angle*193+rad*12)
cut=.977-.142*growth+.031*ray+.048*fine+.026*smear+.032*np.sin(64*rad)
crack=np.zeros_like(x)
for a0,d in [(-1.2,.16),(.738,.28),(2.68,.211),(-2.577,.35)]:
    crack+=clamp(1-abs(angle-a0+.014*field(28,27))/.019)*clamp((rad-d)*42)
mapout('rings',rgb(cut-.67*crack)*[166,113,68],512,0,88)
physical('rings',-.088*growth-.27*crack+.035*fine,.745+.092*crack-.046*smear,256)
knife=Image.new('L',(1024,1024),0)
brush=ImageDraw.Draw(knife)
for _ in range(257):
    theta=rng.normal(1.13,.39) if rng.random()<.62 else rng.normal(-.63,.37)
    px,py=rng.normal(512,117,2)
    v=np.array([np.cos(theta),np.sin(theta)])*rng.uniform(20,172)
    a=np.array([px,py])-v;b=a+v*2
    brush.line([tuple(a),tuple(b)],int(rng.integers(57,233)),int(rng.integers(1,4)))
groove=gaussian_filter(np.array(knife,float)/255,.57)
worn=np.exp(-((x-.5)**2+(y-.54)**2)*12)
mapout('cut',rgb(cut-.15*worn-.326*groove+.03*field(18,24))*[173,119,72],1024,0,91)
physical('cut',-.064*growth-.39*groove+.021*fine,.65-.107*worn+.06*smear,512)
stripe=field(96,5)+field(29,4)*.71
bark=.9+.117*stripe+.11*annual+.05*fine
mapout('bark',rgb(bark)*[135,95,63],512,0,89)
physical('bark',stripe*.14+annual*.096+.049*fine,.79+stripe*.06,384)


# Salt speckle and pooled glaze on ceramic, matte earthenware and heat-stained iron.
grain=field(258,248)
grains=clamp((grain-1.65)*1.51)
potter=np.sin(y*tau*68+.14*field(8,15))
pinholes=clamp((fine-2.28)*1.41)
pool=.044*smear+.031*grain+.016*potter-.27*pinholes-.163*grains
mapout('pottery',rgb(.951+pool)*[248,242,235],768,0,89)
physical('pottery',.034*potter+.014*grain-.26*pinholes,.291+.044*smear+.027*potter+.119*grains,384)
mapout('clay',rgb(.913+.094*smear+.052*potter+.076*grain-.21*grains)*[244,228,214],512,0,86)
physical('clay',.044*potter+.062*grain-.16*grains,.754+.065*smear,384)
for key in ('su','celadon'):
    # Underglaze decoration is beneath the glass. Fine throwing lines vary
    # the highlights without raising the painted design.
    physical(key,.016*potter+.012*fine-.11*pinholes,.218+.028*smear+.017*grain,256)
metalcloud=field(15,17)+.44*field(72,62)
patina=clamp((metalcloud-.88)*.61)
hammer=field(79,74)
scratch=field(7,425)
mapout('metal',rgb(.974-.16*patina+.038*hammer+.029*fine)*[249,242,230]+rgb(patina)*[-39,5,24],512,0,87)
physical('metal',.038*hammer+.026*scratch+.01*fine,.356+.196*patina+.045*hammer,384,.92-.53*patina)
powder=field(166,136)
mapout('iron',rgb(.984+.092*metalcloud+.077*powder+.066*fine)*[76,70,65]+rgb(patina)*[13,4,-1],512,0,89)
physical('iron',.079*powder+.049*fine+.012*metalcloud,.586+powder*.06+.13*patina,384,.59-.26*patina)
scrub=field(420,6)
stain=clamp((smear+.57*field(39,38)-.8)*.54)
mapout('steel',rgb(.892+.053*scrub+.03*grain+.021*scratch-.215*stain)*[219,224,223]+rgb(stain)*[10,-8,-17],512,0,91)
physical('steel',.026*scrub+.016*fine-.013*scratch,.314-.063*scrub+.239*stain,256,.94-.36*stain)
physical('grit',norm(dirt.mean(2))*.101+.037*fine,.82-.046*smear,384)
for key,hmap,r0 in [('straw',norm(rawstrips.mean(2))*.105,.807),('daub',norm(clay.mean(2))*.046-.145*fracture,.884),('earth',norm(mud.mean(2))*.071,.827)]:
    physical(key,hmap+fine*.024,r0+.051*field(23,29),512)
# Natural skins. Seed dots and ribs follow the form, with variation from the vertex tint.
freckle=clamp((field(152,146)-1.93)*2.5)
fruit=.961+.037*smear+.053*grain-.27*freckle
mapout('fruit',rgb(fruit)*[251,246,234]+rgb(freckle)*[14,-23,-35],512,0,88)
physical('fruit',.031*field(49,66)+.037*grain-.082*freckle,.493+.069*smear+.068*freckle,256)
fibre=field(91,4)
ridges=x*31+.1*field(9,5)
striations=np.sin(tau*ridges)
mapout('skin',rgb(.927+.042*grain+.041*fibre+.078*striations-.054*smear)*[255,239,219],512,0,89)
physical('skin',.059*striations+.037*fibre+.017*fine,.376+.069*smear,256)
# Map each side vein into the same parameter space that shapes the blade.
w=abs(x-.5)*2
v=y+.13*w+.067*w*w+.018*field(5,9)
mid=clamp(1-w/.023)
lateral=clamp(1-abs((v*6+.5)%1-.5)/.055)*(1-.59*w)
minor=clamp(1-abs(((v+.07*np.sin(w*13))*34+.5)%1-.5)/.093)
veins=np.maximum(mid,lateral*.79)+minor*.18
leaf=.881+.045*smear+.032*grain+.16*veins+.052*np.cos(v*6*tau)
mapout('leaf',rgb(leaf)*[227,244,217]+rgb(veins)*[70,38,25],512,0,93)
physical('leaf',veins*.24+.028*grain+.061*np.cos(tau*6*v),.473+.061*smear,384)
petal=.846+.123*(1-y)+.071*fibre+.027*fine+.064*np.sin(x*tau*7+.34*smear)
mapout('petal',rgb(petal)*[255,249,225]+rgb(y)*[16,-21,-38],256,0,88)
physical('petal',.046*fibre+.019*fine,.595+.052*fibre,192)
mapout('leather',rgb(.896+.048*smear+.053*grain+.034*fine)*[252,235,209],384,0,86)
physical('leather',grain*.058+.038*fine,.523+.056*smear,256)
mapout('coir',rgb(.94+.055*fibre+.046*grain+.048*smear)*[242,223,194],384,0,85)
physical('coir',.068*fibre+.034*grain,.732+.074*smear,256)

