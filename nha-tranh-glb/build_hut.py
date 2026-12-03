"""Generate a deterministic glTF 2.0 Nam Bộ hut, metres, Y up. Python + NumPy + Pillow."""
import io, json, math as M, random, struct, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
R=random.Random(2426)
U=R.uniform
B=defaultdict(lambda:[[],[],[],[],[]])
def grid(group, a, nu, nv, color=(1,1,1), reverse=False, uv=None):
    p,n,t,c,i=B[group]; off=len(p)
    arr=np.array(a).reshape(nv,nu,3)
    du=np.gradient(arr,axis=1); dv=np.gradient(arr,axis=0)
    nn=np.cross(du,dv)
    nn/=np.maximum(np.linalg.norm(nn,axis=2,keepdims=True),1e-10)
    if reverse: nn=-nn
    p.extend(a); n.extend(nn.reshape(-1,3).tolist())
    t.extend(uv or [(x/(nu-1), y/(nv-1)) for y in range(nv) for x in range(nu)])
    c.extend([color]*len(a))
    for y in range(nv-1):
        for x in range(nu-1):
            k=off+y*nu+x
            i.extend((k,k+nu,k+1,k+1,k+nu,k+nu+1) if reverse else (k,k+1,k+nu,k+1,k+nu+1,k+nu))
def tube(group,a,b,r1,r2=None,s=9,color=(1,1,1),bend=0):
    a=np.array(a,float); b=np.array(b,float); d=b-a
    tangent=d/np.linalg.norm(d); v=np.cross(tangent,[0,0,1] if abs(tangent[2])<.9 else [0,1,0]); v/=np.linalg.norm(v); w=np.cross(tangent,v)
    r2=r1 if r2 is None else r2
    ts=[0,1] if not bend else [0,.33,.67,1]
    out=[]
    for t in ts:
        mid=a+t*d+M.sin(t*M.pi)*bend*v
        for j in range(s+1):
            ang=2*M.pi*j/s; q=v*M.cos(ang)+w*M.sin(ang)
            out.append(mid+q*((1-t)*r1+t*r2)*(1+.028*M.sin(ang*3+t)))
    grid(group,out,s+1,len(ts),color)
def shade(lo=.59,hi=1):
    t=U(lo,hi); return (t,t*U(.93,1.01),t*U(.87,1.04))
def box(g,x0,x1,y0,y1,z0,z1,col):
    for a in [[(x0,y0,z0),(x1,y0,z0),(x0,y1,z0),(x1,y1,z0)],[(x1,y0,z1),(x0,y0,z1),(x1,y1,z1),(x0,y1,z1)],[(x0,y0,z1),(x0,y0,z0),(x0,y1,z1),(x0,y1,z0)],[(x1,y0,z0),(x1,y0,z1),(x1,y1,z0),(x1,y1,z1)],[(x0,y1,z0),(x1,y1,z0),(x0,y1,z1),(x1,y1,z1)],[(x0,y0,z1),(x1,y0,z1),(x0,y0,z0),(x1,y0,z0)]]:
        grid(g,a,2,2,col,True)
# Bamboo skeleton: knock-down poles, visible node rings and rattan lashes.
def bamboo(a,b,r,bind=False):
    col=shade(.49,.92); a=np.array(a); b=np.array(b)
    tube('bamboo',a,b,r,r*.82,11,col,U(-.011,.011))
    dist=np.linalg.norm(b-a)
    for q in np.arange(U(.15,.31),dist-.08,U(.27,.49)):
        t=q/dist; rad=r*(1-.18*t)
        tube('nodes',a+(b-a)*(t-.012/dist),a+(b-a)*(t+.012/dist),rad*1.11,rad*1.035,11,tuple(np.array(col)*.79))
    if bind:
        for j in range(5):
            t=(.075+j*.015)/dist
            tube('rattan',b+(a-b)*t,b+(a-b)*(t+.009/dist),.94*r,.98*r,11,shade(.69,.99))
# Packed-earth floor, with rough irregular edge and a shallow raised threshold.
N=56
per=[]
for j in range(N+1):
    a=(j%N)*2*M.pi/N; cx=M.cos(a); cz=M.sin(a)
    per.append((3.13*M.copysign(abs(cx)**.46,cx)*U(.98,1.02),2.25*M.copysign(abs(cz)**.5,cz)*U(.98,1.02)+.08))
per[-1]=per[0]
grid('earth',[(x*s,y,z*s) for s,y in ((1.045,.016),(1,.096),(.93,.12),(.53,.128),(.001,.126)) for x,z in per],N+1,5,(.9,.9,.9),True,[(.5+x*s*.14,.5+z*s*.19) for s in (1.045,1,.93,.53,.001) for x,z in per])
for x in (-2.58,-.77,.79,2.57):
    bamboo((x,.08,1.48),(x+U(-.04,.04),2.43,1.49),U(.082,.105),True)
for x in (-2.57,.01,2.57):
    bamboo((x,.08,-1.66),(x+U(-.03,.03),2.40,-1.66),.095,True)
for x in (-2.86,2.86):
    bamboo((x,.10,2.06),(x+U(-.045,.045),2.15,2.05),.095,True)
    bamboo((x,.11,-1.61),(x,2.36,-1.61),.079,True)
    bamboo((x,1.78,2.04),(x*.81,2.19,2.045),.05,True)
for z,y in ((1.48,2.32),(-1.66,2.31),(2.07,2.12)):
    bamboo((-2.96,y,z),(2.96,y+.016,z),.084,True)
for x in (-2.72,-1.82,-.90,0,.93,1.83,2.72):
    bamboo((x,2.19,-2.05),(x,3.84,0),.054,True)
    bamboo((x,3.85,0),(x,2.05,2.29),.053)
bamboo((-3.09,3.81,0),(3.11,3.80,0),.083,True)
for x in (-2.57,2.57):
    bamboo((x,2.32,-1.68),(x,2.31,1.54),.078,True)
    bamboo((x,2.32,0),(x,3.79,0),.064,True)
# Woven panels with curved over/under ribbons instead of painted grid.
def panel(w0,w1,h0,h1,tf,cols=None,rows=None):
    c=cols or max(2,round((w1-w0)/.071)); r=rows or max(2,round((h1-h0)/.065))
    dx=(w1-w0)/c; dy=(h1-h0)/r
    phase=U(0,5)
    for orient,number,samples in ((0,c,r),(1,r,c)):
        for j in range(number):
            col=shade(.58,.98); a=[]; uv=[]
            width=U(.74,.94)
            for k in range(2*samples+1):
                u=k/2
                wave=M.cos((u-.5+j)*M.pi)*.009*(1 if orient==0 else -1)
                for side in (-1,1):
                    x,y=((j+.5+side*width/2,u) if orient==0 else (u,j+.5+side*width/2))
                    a.append(tf(w0+x*dx,h0+y*dy,wave+.004*M.sin(x*.17+y*.29+phase)+.003*(1-abs(side))))
                    uv.append((.1 if side<0 else .91, u*.17))
            grid('woven',a,2,2*samples+1,col,False,uv)
def front(u,y,d): return (u,y,1.52+d)
def back(u,y,d): return (u,y,-1.63-d)
def side(sign): return lambda u,y,d:(sign*(2.63+d),y,u)
for lo,hi in ((-2.60,-.77),(.79,2.60)): panel(lo,hi,.22,2.33,front)
panel(-.78,.80,2.10,2.34,front)
panel(-2.59,2.60,.22,2.32,back)
panel(-1.63,1.52,.22,2.33,side(-1))
sf=side(1)
for z0,z1,y0,y1 in ((-1.63,-.60,.22,2.33),(.48,1.53,.22,2.33),(-.60,.48,.22,1.11),(-.60,.48,1.88,2.33)):
    panel(z0,z1,y0,y1,sf)
for x in (-.78,.80):
    bamboo((x,.14,1.55),(x,2.17,1.54),.060,True)
bamboo((-.83,2.13,1.56),(.86,2.13,1.56),.063)
for x in (-2.59,2.62):
    for z in (-1.65,1.53):
        bamboo((x,.22,z),(x*.996,2.31,z),.034)
for z in (-1.64,1.52):
    if z>0:
        for xa,xb in [(-2.65,-.8),(.81,2.64)]: bamboo((xa,.23,z),(xb,.24,z),.034)
    else: bamboo((-2.62,.22,z),(2.64,.22,z),.035)
for z in (-.60,.48): bamboo((2.66,1.08,z),(2.66,1.89,z),.045,True)
for y in (1.09,1.89): bamboo((2.66,y,-.65),(2.66,y,.53),.048)
# Split-bamboo shutter propped outward, visually distinct from the open aperture.
panel(-.58,.46,0,.70,lambda z,h,d:(2.69+(.70-h)*.52+d,1.15+h,z),14,11)
for z in (-.59,.47):
    bamboo((3.06,1.15,z),(2.69,1.86,z),.034,True)
bamboo((2.66,1.22,.22),(3.03,1.18,.38),.016)
# Woven upper gables fitted under the ridge and roof.
for sign in (-1,1):
    for j in range(21):
        y=2.32+j*.064; z=(3.79-y)*1.08
        if z<.07: break
        panel(-z,z,y,y+.066,side(sign),max(2,int(z*24)),1)
# Open porch: low bamboo sitting platform and a single step, both included in the prop.
for z in (1.78,2.00):
    for x in (-2.37,-1.27):
        bamboo((x,.125,z),(x,.48,z),.041,True)
for j in range(7):
    z=1.73+j*.043
    bamboo((-2.43,.49,z),(-1.19,.49,z+.003),.024)
box('earth',-.79,.80,.1,.23,1.43,1.84,(.77,.71,.65))
# Overlapping long palm-leaf bundles; the ends vary in curl, length and split.
def profile(x,v,sign):
    return 3.91-1.73*v+.035*M.sin(1.17*x)-.057*M.sin(M.pi*v),sign*(2.43*v)
def roofpoint(x,v,sign,h=0):
    y,z=profile(x,v,sign); return x,y+h,z
for sign in [-1,1]:
    # Dark underlay continuous below the loose overlapping fibers.
    grid('under',[roofpoint(-3.05+6.1*i/30,j/10,sign,-.058) for j in range(11) for i in range(31)],31,11,(.69,.65,.58),sign>0,[(i/30*5,j/10*2) for j in range(11) for i in range(31)])
    for layer in range(12):
        v0=layer*.082; nv=5
        # Taper rows and shade them subtly; no alternating striped pattern.
        x=-3.10+U(-.06,.035)
        while x<3.11:
            w=U(.044,.113); v=v0+U(-.020,.028); length=U(.10,.22)+(U(-.008,.040) if layer==11 else 0)
            s=U(-.055,.055); curl=U(-.044,.099)
            base=U(.012,.062)
            pts=[]; uv=[]; tex=U(0,.91)
            for j in range(nv):
                t=j/(nv-1); yz=v+t*length
                for k in range(3):
                    a=k-1; xx=x+s*t+a*w/2*(1-.6*t*t)+U(-.009,.009)*t
                    pts.append(roofpoint(xx,yz+(U(-.018,.02) if j==4 else 0),sign,base+curl*t**3+(.017 if k==1 else 0)*M.sin(M.pi*t/1.2)))
                    uv.append((tex+k*w*.72,U(0,.14) if j==0 else t*.94))
            grid('thatch',pts,3,nv,shade(.43,.98),sign>0,uv)
            x+=w*U(.61,.88)
    # Wispy split ends at the eave, in the same draw call as the broad leaves.
    for j in range(325):
        x=U(-3.10,3.11); v=U(.92,1.015); L=U(.048,.152); drift=U(-.045,.043); w=U(.003,.015); k=U(.0,.055)
        grid('thatch',[roofpoint(x+drift*t+w*(1-.91*t)*s,v+L*t,sign,k-.035*t*t+U(-.008,.008)) for t in (0,.5,1) for s in (-1,1)],2,3,shade(.50,.90),sign>0)
# Ridge cap: offset folded leaf bundles overlap the two slopes, with subdued rope ties.
for j in range(110):
    x=-3.10+j*.057+U(-.03,.025); w=U(.048,.127)
    grid('thatch',[(x+t*.025+s*w,y+.029*M.sin(x*1.17)+U(-.013,.014),z) for t,y,z in [(0,3.77,-U(.20,.34)),(.5,3.966,0),(1,3.76,U(.21,.36))] for s in (-1,1)],2,3,shade(.50,.87),True)
for x in np.arange(-2.92,3.0,.48):
    for j in range(3):
        i=x+j*.014
        tube('rattan',(i,3.80,-.24),(i+.006,3.973,0),.009,s=6,color=(.51,.46,.35))
        tube('rattan',(i+.006,3.973,0),(i+.019,3.79,.24),.009,s=6,color=(.51,.46,.35))

def texture(kind, seed):
    n=768; rng=np.random.default_rng(seed); rand=random.Random(seed)
    base={'thatch':(156,126,81),'bamboo':(161,144,102),'earth':(130,105,78)}[kind]
    hm=Image.new('L',(n,n),128); dr=ImageDraw.Draw(hm)
    if kind=='earth':
        for k in range(26000):
            x,y=rand.randrange(n),rand.randrange(n); w=rand.choice((1,1,1,2,3,5,7))
            dr.ellipse((x,y,x+w,y+w),fill=rand.randrange(62,193))
    else:
        for k in range(8500):
            x,y=rand.randrange(n),rand.randrange(n); L=rand.randrange(9,240); dx=rand.uniform(-7,7)
            dr.line([(x,y),(x+dx*.37,y+L*.58),(x+dx,y+L)],fill=rand.randrange(65,189),width=rand.choices((1,2,3,5,8),(8,8,3,2,1))[0])
    fine=np.array(hm.filter(ImageFilter.GaussianBlur(.52)),dtype=float)
    broad=sum(np.asarray(Image.fromarray(rng.integers(0,255,(lod,lod),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC),dtype=float)*a for lod,a in ((4,.28),(13,.13),(32,.07)))
    val=(fine-128)*.56+broad-61+rng.normal(0,4,(n,n))
    data=np.clip(np.array(base)[None,None,:]+val[:,:,None]*np.array([1,.90,.73]),0,255).astype('uint8')
    ioa=io.BytesIO(); Image.fromarray(data).save(ioa,format='JPEG',quality=85,optimize=True)
    yy,xx=np.gradient(fine*.022)
    nm=np.dstack([-xx,-yy,np.ones_like(xx)]); nm/=np.linalg.norm(nm,axis=2,keepdims=True)
    iob=io.BytesIO(); Image.fromarray(((nm+1)*127.5).astype('uint8')).save(iob,format='JPEG',quality=85,optimize=True)
    return ioa.getvalue(),iob.getvalue()

g={'asset':{'version':'2.0','generator':'Nông Bách Chí • Đá Bạc V3'},'scene':0,'scenes':[{'nodes':[0]}],
   'nodes':[{'name':'Nhà tranh Nam Bộ','mesh':0}],'meshes':[{'name':'Mô hình 3D','primitives':[]}],
   'materials':[],'bufferViews':[],'accessors':[],'buffers':[],'textures':[],'images':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]}
binary=bytearray()
def view(data,target=None):
    start=len(binary); binary.extend(data); binary.extend(b'\0'*((-len(binary))%4))
    d={'buffer':0,'byteOffset':start,'byteLength':len(data)}
    if target: d['target']=target
    g['bufferViews'].append(d); return len(g['bufferViews'])-1
def access(a, typ, ct, target, bounds=False, normalized=False):
    d={'bufferView':view(a.tobytes(),target),'componentType':ct,'count':len(a),'type':typ}
    if normalized: d['normalized']=True
    if bounds: d.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
    g['accessors'].append(d); return len(g['accessors'])-1
texids={}
for k,seed in [('thatch',545),('bamboo',736),('earth',114)]:
    ids=[]
    for b in texture(k,seed):
        im=len(g['images']); g['images'].append({'bufferView':view(b),'mimeType':'image/jpeg'})
        ids.append(len(g['textures'])); g['textures'].append({'source':im,'sampler':0})
    texids[k]=ids
total=0
maps={'under':'thatch','nodes':'bamboo','rattan':'bamboo','woven':'bamboo'}
for k,(p,n,t,c,i) in B.items():
    pair=texids[maps.get(k,k)]
    m={'name':k,'doubleSided':True,
       'pbrMetallicRoughness':{'baseColorTexture':{'index':pair[0]},'metallicFactor':0,'roughnessFactor':.96},
       'normalTexture':{'index':pair[1],'scale':.49 if k=='thatch' else .31}}
    num=len(g['materials']); g['materials'].append(m)
    idx16=len(p)<=65536
    attrs={'POSITION':access(np.array(p,'<f4'),'VEC3',5126,34962,True),
           'NORMAL':access(np.array(n,'<f4'),'VEC3',5126,34962),
           'TEXCOORD_0':access(np.array(t,'<f4'),'VEC2',5126,34962),
           'COLOR_0':access(np.column_stack((np.clip(np.array(c)*255,0,255).astype('uint8'),np.full(len(c),255,dtype='uint8'))),'VEC4',5121,34962,normalized=True)}
    g['meshes'][0]['primitives'].append({'attributes':attrs,'indices':access(np.array(i,'<u2' if idx16 else '<u4'),'SCALAR',5123 if idx16 else 5125,34963),'material':num})
    total+=len(i)//3
g['buffers']=[{'byteLength':len(binary)}]
js=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode(); js+=b' '*((-len(js))%4)
out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('nha-tranh-nam-bo.glb')
out.write_bytes(struct.pack('<4sII',b'glTF',2,28+len(js)+len(binary))+struct.pack('<I4s',len(js),b'JSON')+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
print(f'{out.name}: {out.stat().st_size:,} bytes, {total:,} triangles, {len(B)} draw groups')
