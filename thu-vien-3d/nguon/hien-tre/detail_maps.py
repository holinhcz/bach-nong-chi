"""Generate tileable material relief for small furnishings, after surfaces.py."""
import os
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates

dst=Path(os.getenv('STUDIO',Path(__file__).parent/'studio'))/'tex'
dst.mkdir(parents=True,exist_ok=True)
rng=np.random.default_rng(50219)

def grid(size):
    global y,x
    y,x=np.mgrid[0:size,0:size]/size

def noise(w,h):
    a=map_coordinates(rng.standard_normal((h,w)),[h*y,w*x],mode='grid-wrap')
    return (a-a.mean())/a.std()

def save(name,a,q):
    image=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    image.save(dst/('close-'+name+'.jpg'),quality=q,subsampling=0,optimize=True)

def relief(name,h,q=88):
    u,v=[np.roll(h,-1,k)-np.roll(h,1,k) for k in (1,0)]
    n=np.stack([-u,v,np.ones_like(h)],2)
    save(name+'-n',127.5*(1+n/np.linalg.norm(n,axis=2,keepdims=True)),q)

# A honed face has a strong direction of grind, with sparse transverse scratches.
grid(768)
buff=noise(7,508)
scratch=np.maximum(noise(32,611)-1.64,0)
patina=np.maximum(noise(21,23)+.4*noise(97,103)-1.22,0)
steel=1+.042*buff+.026*noise(6,168)+.045*scratch+.014*noise(440,394)
save('steel',steel[:,:,None]*[196,201,202]-patina[:,:,None]*[23,32,39],91)
relief('steel',.027*buff+.016*scratch+.006*noise(410,342))
grid(512)
# Cast iron has irregular pits, while fired clay has mineral grains and drag lines.
grit=noise(204,218)
pits=np.maximum(grit-1.48,0)
relief('iron',.043*noise(134,163)+.031*grit-.129*pits)
sand=noise(197,189)
relief('clay',.046*sand+.019*noise(39,206)-.14*np.maximum(sand-1.64,0))
# Fine relief under glossy porcelain. Keep it independent of painted decoration.
for name in ('celadon','su'):
    relief(name,.019*np.sin(y*np.pi*324+.36*noise(11,18))+.014*noise(151,168)
           -.059*np.maximum(noise(206,233)-1.91,0),91)
# A small repeat of thread crossings is independent of the large checked dye pattern.
for name in ('cloth','khan'):
    a=x*68+.05*noise(9,8)
    b=y*64+.04*noise(7,10)
    face=(np.floor(a)+np.floor(b))%2==0
    h=np.sin(np.pi*(np.where(face,a,b)%1))**.62
    pile=np.where(face,noise(182,16),noise(17,183))
    relief(name,.227*h+.018*pile,86)

# Cast iron and steel each need matching colour and roughness fields.
grid(768)
oil=.52*noise(5,6)+.41*noise(17,21)+.18*noise(62,74)
pepper=noise(374,364)
carbon=1+.077*oil+.048*pepper+.041*noise(132,137)
save('iron',carbon[:,:,None]*[68,67,65]+np.maximum(oil-.45,0)[:,:,None]*[12,5,1],89)
def metallic(name,rough,metal):
    save(name+'-r',np.stack([np.ones_like(x),rough,metal],2)*255,80)
metallic('iron',.535+.042*oil+.035*pepper,.64-.051*oil)
metallic('steel',.366-.037*buff+.046*scratch+.056*patina,.938-.062*patina)
# Cotton ticking. The plain weave is much finer than the printed stripes.
grid(1024)
a=x*188+.055*noise(13,14)
b=y*184+.052*noise(17,11)
over=(np.floor(a)+np.floor(b))%2==0
thread=np.where(over,a,b)
crown=np.sin(np.pi*(thread%1))**.58
strand=np.where(over,noise(305,14),noise(15,344))
bleach=.796+.242*crown+.035*strand+.019*noise(20,19)+.023*noise(394,417)
save('cloth',bleach[:,:,None]*[207,200,177],90)

# Native cylindrical artwork. Paint leaves, veins, brush tips and key borders
# at twice output resolution before antialiasing. No bitmap enlargement.
from PIL import ImageDraw
def painted(name,count,w,h):
    canvas=Image.new('RGB',(w*2,h*2),(208,219,222))
    draw=ImageDraw.Draw(canvas,'RGBA')
    def line(points,tone=(27,60,98,222),stroke=3):
        draw.line([(round(s*w*2),round(t*h*2)) for s,t in points],tone,stroke,joint='curve')
    for t,width in [( .073,5),(.087,11),(.903,4),(.92,10)]:
        line([(i/512,t+.0007*np.sin(i*.17)) for i in range(513)],stroke=width)
    if count==8:
        for t in (.721,.774):line([(0,t),(1,t)],stroke=5)
        for i in range(64):
            line([((i+s)/64,.73+t*.036) for s,t in [(0,1),(0,0),(.76,0),(.76,.7),(.31,.7),(.31,.38),(.48,.38)]],stroke=4)
    def leaf(x0,y0,angle,L,r,alpha):
        u=np.linspace(0,1,49)
        def curve(side):
            dy=(np.sin(np.pi*u)**.86*side*r+.057*L*np.sin(np.pi*u))
            return list(zip(x0+(u*L*np.cos(angle)-dy*np.sin(angle))*.315/count,
                            y0+(u*L*np.sin(angle)+dy*np.cos(angle))*.155))
        edge=curve(1)+curve(-1)[::-1]
        draw.polygon([(round(s*w*2),round(t*h*2)) for s,t in edge],(43,78,125,alpha))
        line(edge,stroke=3)
        line(curve(0)[:42],(17,51,99,188),3)
        line(curve(.45)[7:38],(219,235,238,159),2)
    for i in range(count):
        cx=(i+.5)/count
        cy=.516+.002*np.sin(i*13)
        for a in (.38,2.67):
            leaf(cx,cy,a,1.24,.19,142)
        for k in range(9):
            a=-.14-k*np.pi/8.5
            leaf(cx,cy,a,.73+.10*np.cos(k*3.12),.105,115+k%3*25)
        for k in range(5):
            leaf(cx,cy,.36+k*.64,.52,.09,167)
        for k in range(16):
            xx=2*w*(cx+.043/count*np.cos(k*2.4)*np.sqrt(k/16))
            yy=2*h*(cy+.017*np.sin(k*2.4)*np.sqrt(k/16))
            draw.ellipse((xx-4,yy-4,xx+4,yy+4),(16,45,93,201))
    im=canvas.resize((w,h),Image.Resampling.LANCZOS)
    im.save(dst/('close-'+name+'.jpg'),quality=94,optimize=True,subsampling=0)
painted('su',8,4096,1024)
painted('celadon',4,3072,1024)

# Radial end grain with knife scoring cut into the board, including the
# corresponding changes to the normals. Keep the edge of the board intact.
grid(1536)
r=np.hypot(x-.51,y-.48)
a=np.arctan2(y-.48,x-.51)
rings=r*51+.13*noise(8,8)+.28*np.sin(4*a)+.15*np.sin(9*a+r*14)
latewood=((1-np.cos(2*np.pi*rings))*.5)**4
fibres=np.cos(291*a+r*27)*np.sin(a*62+r*15)
scratches=Image.new('L',(1536,1536))
brush=ImageDraw.Draw(scratches)
for _ in range(181):
    angle=rng.normal(rng.choice([.9,-.62]),.46)
    center=rng.normal(768,179,2)
    delta=np.array([np.cos(angle),np.sin(angle)])*rng.uniform(37,207)
    brush.line([tuple(center-delta),tuple(center+delta)],int(rng.uniform(51,186)),int(rng.integers(1,4)))
groove=np.asarray(scratches)/255
pit=noise(546,593)
block=.99-.131*latewood+.026*fibres+.049*pit+.031*noise(16,17)-groove*.44
save('cut',block[:,:,None]*[178,126,78],90)
height=Image.fromarray((-.12*latewood-.48*groove+.031*pit).astype(np.float32))
relief('cut',np.asarray(height.resize((768,768),Image.Resampling.LANCZOS)),83)
