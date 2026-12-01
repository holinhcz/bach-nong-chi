import numpy as np, trimesh as tm, math, io, base64
from PIL import Image, ImageEnhance, ImageFilter
from trimesh.visual.texture import TextureVisuals
from trimesh.visual.material import PBRMaterial
from pathlib import Path
p=Path('/mnt/data'); rng=np.random.default_rng(40)
ref=Image.open(p/'weathered_bamboo_hut_in_the_tropics.png').convert('RGB'); print(ref.size)
# Reference-image swatches; generated illustration, not photographic source.
# normalized crop coordinates, chosen from visible roof and side wall.
def swatch(bounds,size=2048):
 w,h=ref.size; a=ref.crop(tuple(int(v*(w if i%2==0 else h)) for i,v in enumerate(bounds)))
 a=a.resize((size//2,size//2),Image.Resampling.LANCZOS); out=Image.new('RGB',(size,size));out.paste(a,(0,0));out.paste(a.transpose(Image.Transpose.FLIP_LEFT_RIGHT),(size//2,0));out.paste(a.transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,size//2));out.paste(a.transpose(Image.Transpose.ROTATE_180),(size//2,size//2));return out
rooftex=swatch((.35,.19,.51,.30),4096);walltex=swatch((.23,.46,.34,.59),2048);woodtex=swatch((.49,.54,.53,.68),2048)
# use subdued procedural wood if crop contains opening
woodtex=ImageEnhance.Color(woodtex).enhance(.55)
materials={}
for name,img in [('thatch',rooftex),('woven',walltex),('wood',woodtex)]:
 materials[name]=PBRMaterial(name=name,baseColorTexture=img,roughnessFactor=1.,metallicFactor=0.,doubleSided=True)
for name,col in [('earth',[115,91,61,255]),('dark',[37,30,22,255]),('clay',[126,77,48,255]),('rope',[139,117,77,255])]:materials[name]=PBRMaterial(name=name,baseColorFactor=col,roughnessFactor=1.,metallicFactor=0.)
# Mesh positions use Y up (GLTF). Collect primitives by material.
parts={k:[] for k in materials}
def add(v,f,key,uv=None):
 v=np.asarray(v,float); f=np.asarray(f,int)
 if uv is None:uv=np.column_stack((v[:,0]*.7+v[:,2]*.3,v[:,1]*.6+v[:,2]*.1))
 parts[key].append((v,f,np.asarray(uv,float)))
def box(x,y,z,w,h,d,key):
 # separate faces for local UVs
 v=np.array([[-w/2,-h/2,-d/2],[w/2,-h/2,-d/2],[w/2,h/2,-d/2],[-w/2,h/2,-d/2],[-w/2,-h/2,d/2],[w/2,-h/2,d/2],[w/2,h/2,d/2],[-w/2,h/2,d/2]])+[x,y,z]
 for q in [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[3,7,6,2],[0,1,5,4]]:add(v[q],[[0,1,2],[0,2,3]],key,[[0,0],[0,1],[1,1],[1,0]])
def rod(a,b,r1,r2,key,n=10):
 a,b=np.array(a),np.array(b);d=b-a;u=d/np.linalg.norm(d);q=np.cross(u,[1,0,0] if abs(u[0])<.8 else [0,0,1]);q/=np.linalg.norm(q);t=np.cross(u,q);v=[];uv=[];f=[]
 for j,(c,rad) in enumerate([(a,r1),(b,r2)]):
  for i in range(n+1):
   ang=i*2*np.pi/n;v.append(c+rad*(q*np.cos(ang)+t*np.sin(ang)));uv.append([i/n,j])
 for i in range(n):f.extend([[i,i+1,i+n+1],[i+1,i+n+2,i+n+1]])
 add(v,f,key,uv)
# earthen base, structural framing, open door
box(0,.075,0,6.1,.15,4.9,'earth');w=5.6;d=4;h=2.55
for x in [-2.72,2.72]:
 for z in [-1.97,0,1.97]:
  rod([x,.14,z],[x+rng.uniform(-.025,.025),h,z],.085,.067,'wood',14)
 for y in [.30,1.18,2.43]:rod([x,y,-2],[x,y,2],.037,.037,'wood')
for z in [-1.99,1.99]:
 for y in [.25,2.43]:rod([-2.8,y,z],[2.8,y,z],.045,.045,'wood')
box(0,1.34,1.98,5.55,2.37,.07,'woven')
for x in [-2.76,2.76]:box(x,1.34,0,.07,2.37,3.98,'woven')
for x in [-1.73,1.73]:box(x,1.34,-1.98,2.06,2.37,.08,'woven')
box(0,2.39,-1.98,1.4,.29,.08,'woven');box(0,1.28,.45,1.45,2.2,.07,'dark')
for x in [-.7,.7]:rod([x,.16,-2.04],[x,2.48,-2.04],.06,.055,'wood')
for x in [-1.72,1.72]:
 box(x,1.48,-2.032,.89,.73,.025,'dark')
 for j in range(5):rod([x+(j-2)*.17,1.11,-2.08],[x+(j-2)*.17,1.85,-2.08],.022,.021,'wood')
 for y in [1.08,1.88]:box(x,y,-2.09,1.01,.072,.08,'wood')
# open plank door with rotated planar geometry
for i in range(5):
 x=-.67+i*.122;z=-2.03+i*.082;box(x,1.25,z,.12,2.12,.065,'wood')
# roof substrate curved and individual overlapping strips
span=2.67; width=6.55
def Y(x,t):return 2.52+1.72*(1-t)+.11*np.sin(np.pi*t)+.032*np.sin(x*2.5+t*3)
for side in [-1,1]:
 v=[];uv=[];f=[]
 for j in range(21):
  t=j/20
  for i in range(51):
   x=(i/50-.5)*width;v.append([x,Y(x,t),side*t*span]);uv.append([i/50,t])
   if i<50 and j<20:k=j*51+i;f.extend([[k,k+1,k+51],[k+1,k+52,k+51]])
 add(v,f,'thatch',uv)
 for x in np.linspace(-3.15,3.15,21):rod([x,Y(x,0)-.06,0],[x,Y(x,1)-.06,side*span],.038,.028,'wood')
 for row in range(10):
  for i in range(126):
   x=(i/125-.5)*width+rng.uniform(-.018,.018);t0=max(0,row/10-.05);t1=t0+rng.uniform(.19,.25);wid=rng.uniform(.033,.052);v=[];uv=[];f=[];shift=rng.uniform(-.04,.04);u0=rng.uniform(0,.89);v0=rng.uniform(0,.5)
   for j in range(7):
    q=j/6;t=t0+(t1-t0)*q;xx=x+shift*q;ww=wid*(1-.89*q**5)
    for k in [-1,0,1]:v.append([xx+k*ww,Y(xx,t)+.055+.024*(1-abs(k))*np.sin(np.pi*q)-.10*max(0,t-1),side*t*span]);uv.append([u0+(k+1)*.045,v0+q*.45])
    if j<6:a=j*3;f.extend([[a,a+1,a+3],[a+1,a+4,a+3],[a+1,a+2,a+4],[a+2,a+5,a+4]])
   add(v,f,'thatch',uv)
for x in [-2.77,2.77]:add([[x,2.52,-2],[x,4.15,0],[x,2.52,2]],[[0,1,2]],'woven',[[0,0],[.5,1],[1,0]])
# porch posts and roof, strips
for x in [-2.62,2.62]:rod([x,.13,-3.02],[x,2.09,-3.02],.09,.065,'wood')
for x in np.linspace(-2.95,2.95,25):rod([x,2.48,-1.93],[x,2.05,-3.18],.032,.022,'wood')
for i in range(120):
 x=(i/119-.5)*6.1;v=[];uv=[];f=[]
 for j in range(7):
  t=j/6;z=-1.92-t*(1.35+rng.uniform(-.02,.02));y=2.5-.45*t;wid=.041*(1-.7*t**5)
  for k in [-1,0,1]:v.append([x+k*wid,y+.018*(1-abs(k)),z]);uv.append([i/120+(k+1)*.003,t])
  if j<6:a=j*3;f.extend([[a,a+1,a+3],[a+1,a+4,a+3],[a+1,a+2,a+4],[a+2,a+5,a+4]])
 add(v,f,'thatch',uv)
# jar profiles and bench
for x,z,scale in [(2.05,-2.67,1),(1.43,-2.8,.67)]:
 profile=[(.13,0),(.31,.12),(.38,.39),(.32,.65),(.19,.76),(.22,.79),(.17,.79),(.16,.7)];v=[];f=[]
 for j,(rad,y) in enumerate(profile):
  for i in range(33):a=i*np.pi/16;v.append([x+rad*scale*np.cos(a),.15+y*scale,z+rad*scale*np.sin(a)]);
  if j<len(profile)-1:
   for i in range(32):k=j*33+i;f.extend([[k,k+1,k+33],[k+1,k+34,k+33]])
 add(v,f,'clay')
box(-1.65,.59,-2.68,1.4,.09,.38,'wood')
for x in [-2.2,-1.1]:
 for z in [-2.8,-2.56]:rod([x,.15,z],[x,.55,z],.035,.035,'wood')
scene=tm.Scene();faces=0
for key,items in parts.items():
 if not items:continue
 v=[];f=[];uv=[];offset=0
 for a,b,c in items:v.append(a);f.append(b+offset);uv.append(c);offset+=len(a)
 m=tm.Trimesh(vertices=np.vstack(v),faces=np.vstack(f),process=False);m.visual=TextureVisuals(uv=np.vstack(uv),material=materials[key]);scene.add_geometry(m,node_name=key,geom_name=key);faces+=len(m.faces)
blob=scene.export(file_type='glb');(p/'nha_tranh_python.glb').write_bytes(blob);print('triangles',faces,'bytes',len(blob))