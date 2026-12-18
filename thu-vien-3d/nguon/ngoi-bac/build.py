"""Northern Vietnamese courtyard house. Model units are metres. The main hall faces -Y."""
import os,json
from pathlib import Path
from mathutils import Matrix
from runpy import run_path
root=Path(__file__).resolve().parent
shared=root.parent/'hien-tre'
for file in ['house.py','export.py']:
    source=shared/file
    exec(compile(source.read_text(),str(source),'exec'))
defs=run_path(str(shared/'catalog.py'))
catalog=defs['catalog']
sel=defs['selection']
slug='nha-dat-ngoi-bac'
W,D,P,E,H=8.25,6.5,2.2,0,.92
ground=-.185
cols=[-8.25,-5.25,-1.75,1.75,5.25,8.25]
lac='wood:b06549'
lim='wood:d7a576'
brass='metal:efbc60'
lime='daub'
ocher='clay:cf9768'
slate='grit'
def place_group(k,dx=0,dy=0,dz=0,angle=0):
    rot=Matrix.Rotation(angle,3,'Z')
    for m in groups[k].values():
        m[0]=[rot@p+V((dx,dy,dz)) for p in m[0]]
        m[2]=[rot@v for v in m[2]]
def obstacle(k):
    p=np.array([v for m in groups[k].values() for v in m[0]])
    bounds.append([*p.min(0)[:2],*p.max(0)[:2],0])
def pave(x0,x1,y0,y1,z,pitch,shade):
    nx=round((x1-x0)/pitch);ny=round((y1-y0)/pitch)
    dx=(x1-x0)/nx;dy=(y1-y0)/ny
    box((x0+x1)/2,(y0+y1)/2,z-.028,x1-x0,y1-y0,.044,'grit',.43)
    for i in range(nx):
        for j in range(ny):
            x=x0+(i+.5)*dx;y=y0+(j+.5)*dy
            points=[V((x+a*(dx-.006)/2+u(-.001,.001),y+b*(dy-.006)/2,z+u(-.001,.001))) for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            c='clay:'+pick(['cd7853','c77250','bf6b48','d98761','bb7057'])
            l=shade*u(.78,1.12)*(.95+.093*sin(.9*x+1.3*y))
            face(points,c,[(p.x*1.15,p.y*1.15) for p in points],l)
            for k,p in enumerate(points):
                q=points[k-1]
                face([q,p,p-Z*.009,q-Z*.009],c,light=.59*l)
def stone_post(x,y,top,r=.115,z=F):
    lathe((x,y,z),[(.222,0),(.222,.043),(.187,.055),(.176,.132),(.198,.158),(.175,.196)],slate,8,light=.72)
    lathe((x,y,z+.191),[(r*1.34,0),(r*1.36,.025),(r*1.08,.046),(r,.101),(r*1.115,.19),(r*1.07,(top-z)*.52),(r*.9,top-z-.19)],lim,18,light=.76)
    for h in [.254,top-z-.171]:ring((x,y,z+h),r*1.04,.011,lac,16)
    block(x,y,.29,.29)
def scroll(p,v,L):
    # Carved console with a rolled end, rising to meet the tie.
    path=[p+v*L*t+Z*(.38*sqrt(t)) for t in [0,.06,.17,.31,.48,.72,1]]
    tube(path,[.083,.076,.061,.052,.071,.052,.033],lim,9)
    q=p+v*L*.77+Z*.235
    tube([q+v*.087*cos(i*.33)*(1-i/26)+Z*.087*sin(i*.33)*(1-i/26) for i in range(23)],.019,lim,7)
    beam(p+Z*.33,p+v*L+Z*.367,.132,.084,lim,.76,.009)
def roof(name,o,A,B,w,d,eave,rise,detail=True):
    group(name)
    o=V(o)
    def point(x,t,sign):
        return o+A*x+B*(sign*d*(1-t))+Z*(eave+rise*t-.073*sin(pi*t)+.122*(abs(x)/w)**8)
    # Concave pans alternate with half-round covers. A projecting lower lip
    # casts a separate shadow at each overlap, including the underside at the eave.
    n=round(2*w/.232);dx=2*w/n
    rows=max(4,round(hypot(d,rise)/.236))
    for s in [-1,1]:
        normal=(Z*d+s*B*rise).normalized()
        def surf(x,t,h):return point(x,t,s)+normal*h
        for k in range(rows+1):
            t=k/rows
            if k%2==0:
                tube([surf(w*(j/8-1),t,-.099) for j in range(17)],.056,lim,9,.72)
        for i in range(n+1):
            x=-w+dx*i
            if i%2==0:
                tube([surf(x,j/8,-.157) for j in range(9)],.056,wood,8,.65)
            if i<n:
                row=[[surf(x+dx*a,j/rows,-.028) for a in [0,1]]for j in range(rows+1)]
                surface(row,'clay:974726',lights=.46)
            # Each segment has its own kiln tone, dirtier towards the pignon.
            for k in range(rows):
                shade=(.791-.223*(abs(x)/w)**5)*u(.72,1.135)
                col='clay:'+pick(['b94e32','cb6039','ad4929','c75833','ce6440','b55837'])
                if u(0,1)<.042+.063*(abs(x)/w)**6:col='clay:796443'
                t0=(k-.085+u(-.025,.025))/rows;t1=(k+1.015)/rows
                profile=[(-.059,.023),(-.047,.064),(0,.088),(.047,.064),(.059,.023)]
                if i<n:profile.extend([(dx*.5,.002),(dx-.059,.023)])
                r=[[surf(x+a,t,h+lift)for a,h in profile] for t,lift in [(t0,-.012),(t0,.015),(t1,0)]]
                if k==0:
                    for p in r[0]:p-=normal*.036
                surface(r,col,[(j*.14,k*.3+v) for v in [0,.03,.33]for j in range(len(profile))],
                        [shade*l for l in [.38,1,.77] for _ in profile],rev=s>0)
                if k==0 and detail:
                    q=surf(x,t0,.032)
                    rod(q-B*s*.011,q+B*s*.011,.059,col,12,.8)
                    ring(q+B*s*.012,.042,.005,'clay:de8154',12,B)
                    rod(q+B*s*.008,q+B*s*.017,.017,'clay:914025',8)
        for a in [-1,1]:
            side=[surf(a*w,j/14,.069) for j in range(15)]
            tube(side,.104,'grit',8,.65)
            tube([p+Z*.088 for p in side],.038,'daub',8,.83)
            tube([p+A*a*.074-Z*.113 for p in side],.043,'grit',8,.52)
    ridge=[point(i*w/16,1,1)for i in range(-16,17)]
    for h,r,c in [(.081,.15,slate),(.188,.081,lime),(.251,.058,'grit')]:
        tube([p+Z*h for p in ridge],r,c,10,.76)
    for s in [-1,1]:
        p=point(w*s,1,1)
        tube([p-A*s*.51+Z*.129,p-A*s*.225+Z*.23,p+Z*.363,p+A*s*.041+Z*.497],[.111,.116,.075,.012],slate,11,.72)
        for j in [-1,1]:
            q=p+B*j*.107+Z*.199
            ring(q,.087,.019,lime,13,B)
            rod(q,q+B*j*.019,.052,'glaze:486351',14)
        for j in [-1,1]:
            a=point(w*s,0,j)
            tube([a-B*j*.26+Z*.318,a+Z*.215,a+B*j*.127+Z*.25,a+B*j*.207+Z*.352],[.07,.077,.051,.011],slate,10,.76)
def lattice(p,axis,w,h,n):
    p=V(p);front=axis.cross(Z)
    for x in [0,w]:
        beam(p+x*axis,p+x*axis+Z*h,.073,.078,lim,.87,.006,axis)
    for z in [0,h*.77,h]:
        beam(p+Z*z,p+Z*z+axis*w,.076,.061,lim,.85,.006)
    for i in range(1,n):
        a=p+axis*(w*i/n)
        beam(a,a+Z*h,.021,.036,lim,.96,.003,axis)
    for i in range(n):
        q=p+axis*(w*(i+.5)/n)+Z*(h*.885)
        for s in [-1,1]:
            for t in [-1,1]:
                beam(q+axis*s*w*.5/n,q+Z*t*h*.113,.016,.022,lim,.94)
def house():
    group('Nen_dap')
    box(0,2.01,-.012,16.94,9.38,.344,'grit',.63,.01)
    pave(-8.465,8.465,-2.68,6.7,F,.335,.82)
    for i in range(51):
        x=(i-25)*.332
        box(x,-2.69,F-.055,.327,.13,.106,slate,.73,.006)
        for j in range(3):
            box(x,-1.961,F-.143-j*.09,.326,.045,.083,'clay:b45e3b',u(.61,.89),.003)
    for j in range(2):
        for i in range(15):
            box((i-7)*.547,-2.92-j*.334,.009-j*.13,.544,.351,.133,slate,u(.53,.78),.007)
    box(0,-2.92,-.121,8.19,.333,.129,slate,.58)
    group('Vach_dat_va_khung')
    def wall(o,a,w,h,windows=()):
        o=V(o)
        def span(lo,hi,z0,z1):
            if hi-lo<.005:return
            p=o+a*lo;q=o+a*hi
            beam(p+Z*((z0+z1)/2),q+Z*((z0+z1)/2),.18,z1-z0,lime,.95,.011)
            if z0==F:
                block((p.x+q.x)/2,(p.y+q.y)/2,abs(p.x-q.x)+.12,abs(p.y-q.y)+.12)
                for z in [.34,.489]:
                    beam(p+Z*z,q+Z*z,.203,.122,slate,.733,.008)
        last=0
        for x,l,z,b in windows:
            span(last,x,F,h)
            if z>F:
                span(x,x+l,F,z)
                lattice(o+a*x+Z*z,a,l,b-z,round(l/.112))
            span(x,x+l,b,h)
            if z==F:
                for dx in [0,l]:
                    p=o+a*(x+dx)
                    beam(p+Z*F,p+Z*b,.123,.134,lim,.81,.01)
                    block(p.x,p.y,.13,.13)
            for v in ([b] if z==F else [b,z]):
                beam(o+a*(x-.074)+Z*v,o+a*(x+l+.074)+Z*v,.25,.093,wood,.71,.005)
            last=x+l
        span(last,w,F,h)
    wall((-W,D,0),X,2*W,2.9,[(.79,1.42,1.41,2.34),(3.92,1.58,1.29,2.32),(12.16,1.14,F,2.42),(13.95,1.51,1.39,2.35)])
    for s in [-1,1]:
        wall((s*W,0,0),Y,D,2.9,[(2.25,1.48,1.301,2.19)])
        wall((s*5.25,0,0),Y,D,2.91,[(.287,1.14,F,2.41)])
        wall((5.25 if s==1 else -W,0,0),X,3,2.91,[(.823,1.354,1.17,2.274)])
        # The plaster gables follow the camber of the tiled roof.
        for j in range(22):
            a=-2.52+9.19*j/22;b=a+9.19/22
            def edge(y):
                t=1-abs(y-2.05)/5
                return 2.645+3.104*t-.073*sin(pi*t)
            for d in [-.091,.091]:
                x=s*W+d
                face([(x,a,2.72),(x,b,2.72),(x,b,edge(b)),(x,a,edge(a))],lime,[(a,2.72),(b,2.72),(b,edge(b)),(a,edge(a))],.89)
            beam((s*W,a,edge(a)),(s*W,b,edge(b)),.223,.113,slate,.69,.006,X)
        box(s*W,2.048,2.724,.246,9.257,.164,slate,.68,.01)
        box(s*W,-1.271,2.829,.184,2.59,.238,lime,.93)
    for x in cols:
        stone_post(x,-P,2.774,.126)
        for y in [0,D-.112]:stone_post(x,y,3.076,.137)
        for d in [-1,1]:
            if abs(x+d*.54)<W:scroll(V((x,-P,2.232)),X*d,.542)
        for y,h in [(-P,2.68),(0,3.011),(D-.112,2.972)]:
            box(x,y,h,.337,.334,.149,lim,.75,.012)
        beam((x,-P,2.721),(x,.086,4.192),.168,.177,lim,.84,.013,X)
        beam((x,0,3.016),(x,D,3.016),.161,.209,lim,.75,.009)
        for y,z in [(0,4.192),(D,2.849)]:
            beam((x,y,z),(x,2.05,5.513),.171,.199,lim,.64,.01,X)
        rod((x,2.05,2.94),(x,2.05,5.634),.099,lim,16)
        for y in [.39,4.71]:
            beam((x,y,3.077),(x,2.05,5.062),.118,.157,wood,.65,.009,X)
        if abs(x)<W:
            for y,h in [(1.622,5.37),(4.65,3.862)]:
                stone_post(x,y,h,.143)
                box(x,y,2.922,.364,.34,.143,lim,.77,.013)
                for k in [-1,1]:scroll(V((x,y,2.509)),X*k,.457)
            box(x,0,3.676,.168,.166,1.157,wood,.72,.013)
    for y,h in [(-P,2.664),(0,2.876),(D,2.881),(1.622,2.956),(4.65,2.956)]:
        box(0,y,h,16.76,.167,.188,lim,.71,.009)
    # Ventilation panels between the passage and the eaves, above the front wall.
    for a,b in zip(cols,cols[1:]):
        lattice((a+.084,0,3.193),X,b-a-.168,.992,23)
    for a,b in zip(cols[1:4],cols[2:5]):
        lattice((a+.071,.004,2.449),X,b-a-.142,.323,17)
        box((a+b)/2,0,2.391,b-a,.164,.12,lim,.91,.008)
        if a<0<b:
            for s in [-1,1]:
                box(s*.976,-.05,1.313,.101,.171,2.222,lim,.77,.007)
                box(s*1.354,0,1.323,.688,.073,2.237,wood,.7,.009)
                block(s*1.35,0,.708,.144)
            continue
        for j in range(4):
            w=(b-a-.215)/4
            x=a+.1075+(j+.5)*w
            for y,h,t in [(0,.733,.997),(0,2.262,.181)]:
                box(x,y,h,w-.006,.082,t,lim,.78,.007)
            for h,t in [(.71,.731),(2.267,.114)]:
                box(x,-.047,h,w-.098,.027,t,wood,.591,.008)
                box(x,-.067,h,w-.148,.022,t-.063,lim,.891,.008)
            lattice((x-w/2+.036,0,1.201),X,w-.072,.972,6)
            for s in [-1,1]:
                box(x+s*(w/2-.034),-.019,1.312,.064,.111,2.206,lim,.82,.007)
            box(x,0,.241,w,.113,.067,lim,.54)
        block((a+b)/2,0,b-a,.147)
    doors()
    roof('Mai_thao_roi',(0,2.05,0),X,Y,8.577,5,2.61,3.153)


def ancestral():
    # Recessed lacquered panels, carved corner spandrels and turned bronze candlesticks.
    group('Tu_tho')
    y=D-.584;z=F+1.077;walnut='wood:a35d37'
    for s in [-1,1]:
        for t in [-1,1]:
            p=V((s*.866,y+t*.28,F))
            lathe(p,[(.067,0),(.078,.021),(.064,.068),(.046,.086),(.059,.158)],walnut,16)
            box(p.x,p.y,F+.573,.101,.105,.854,walnut,.813,.009)
    box(0,y,F+.553,1.786,.593,.768,walnut,.482,.012)
    for dx,h0,w0,d0 in [(0,.154,1.917,.698),(0,.219,1.849,.682),(0,.919,1.884,.706),(0,.988,1.961,.766),(0,1.051,2.018,.819)]:
        box(dx,y,F+h0,w0,d0,.052,walnut,.75,.01)
        box(dx,y-d0/2,F+h0,.997*w0,.008,.008,'metal:c99643',.86)
    for i in [-1,0,1]:
        x=i*.561
        for k,(w0,h0,l) in enumerate([(.54,.651,.94),(.479,.566,.57),(.406,.499,1)]):
            box(x,y-.309-k*.022,F+.564,w0,.041,h0,walnut,l,.012)
        for j in range(8):
            a=j*pi/4
            p=V((x,y-.379,F+.562));v=X*cos(a)+Z*sin(a)
            tube([p,p+v*.063,p+v*.124],[.004,.021,.004],'metal:bb8031',7,.79)
        ring((x,y-.391,F+.565),.142,.004,'metal:be8b44',28,Y)
        ring((x,y-.39,F+.754),.031,.006,'metal:e4ad5d',22,Y)
        rod((x,y-.369,F+.781),(x,y-.396,F+.781),.01,bronze)
    block(0,y,2.02,.82)
    group('Hoanh_phi')
    box(0,D-.151,2.205,1.837,.092,.492,walnut,.549,.012)
    for j in [-1,1]:
        box(0,D-.215,2.205+j*.221,1.835,.049,.058,walnut,1,.007)
        box(j*.884,D-.215,2.205,.063,.049,.408,walnut,1,.007)
    group("Do_tho")
    for s in [-1,1]:
        x=s*.732
        lathe((x,y+.064,z),[(.096,0),(.098,.021),(.052,.068),(.024,.116),(.038,.132),(.021,.171),(.024,.26),(.063,.294),(.085,.302),(.082,.316),(.041,.314),(.036,.332)],'metal:c89445',32)
        rod((x,y+.064,z+.315),(x,y+.064,z+.506),.028,'b5351b',20)
        rod((x,y+.064,z+.504),(x,y+.064,z+.519),.002,dark)
        lathe((s*.439,y+.17,z),[(.06,0),(.061,.024),(.093,.113),(.075,.168),(.034,.209),(.031,.292),(.047,.304),(.037,.313),(.026,.304),(.026,.258)],'glaze:537578',32)
        for k in [.022,.301]:ring((s*.439,y+.17,z+k),.062 if k<.1 else .044,.003,'metal:c79743',32)
    lathe((0,y,z),[(.114,0),(.124,.023),(.1,.049),(.145,.088),(.148,.169),(.159,.183),(.158,.197),(.139,.2),(.133,.17),(.124,.127)],'glaze:638e78',40)
    for k,r in [(.016,.124),(.07,.129),(.164,.148),(.198,.151)]:ring((0,y,z+k),r,.004,'metal:b78038',36)
    rod((0,y,z+.132),(0,y,z+.167),.134,'grit',32,.599)
    for i in [-1,0,1]:
        p=V((.025*i,y,z+.155));q=p+Z*.385+X*(.024*i)
        rod(p,q,.003,'bc3b21',8);rod(q,q+Z*.019,.003,'51504c',8)
    for i in [-1,0,1]:bowl(i*.169,y-.287,z,.818)

def shrine():
    glyphs=json.loads((root/'chu.json').read_text())
    def letter(ch,x,y,z,size):
        # Split glyph outlines at each vertical extremum. The winding rule
        # preserves counters and avoids overlapping triangles on narrow strokes.
        segments=[]
        for loop in glyphs[ch]:
            for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]):
                if b!=d:segments.append((a,b,c,d))
        levels=sorted({v for a,b,c,d in segments for v in [b,d]})
        for lo,hi in zip(levels,levels[1:]):
            cuts=[]
            for a,b,c,d in segments:
                if min(b,d)<=lo and hi<=max(b,d):
                    l=a+(lo-b)*(c-a)/(d-b);h=a+(hi-b)*(c-a)/(d-b)
                    cuts.append((l+h,l,h,1 if d>b else -1))
            winding=0
            def pt(x0,y0):return V((x+(x0-500)*size/1000,y,z+(y0-380)*size/1000))
            for _,l,h,direction in sorted(cuts):
                if winding==0:left=(l,h)
                winding+=direction
                if winding==0:
                    if l-left[0]>.001:face([pt(left[0],lo),pt(l,lo),pt(h,hi)],brass,n=-Y)
                    if h-left[1]>.001:face([pt(left[0],lo),pt(h,hi),pt(left[1],hi)],brass,n=-Y)
    ancestral()
    group('Hoanh_phi')
    for i,ch in enumerate('德流光'):
        letter(ch,.512-i*.512,D-.205,2.205,.377)
    group('Cau_doi')
    for s,words in [(1,'祖宗功德千年盛'),(-1,'子孫榮華萬代春')]:
        x=s*1.75
        box(x,D-.249,1.544,.244,.073,2.111,'wood:a03823',1.35,.011)
        for j in [-1,1]:
            box(x+.11*j,D-.289,1.544,.009,.011,2.066,brass)
            box(x,D-.289,1.544+j*1.021,.221,.011,.011,brass)
        for j,ch in enumerate(words):letter(ch,x,D-.29,2.362-.274*j,.201)
    group('Do_tho')
    # Glazed altar fruit plate and pomelos.
    p=V((.381,D-.64,F+1.077))
    lathe(p,[(.083,0),(.091,.014),(.047,.042),(.126,.059),(.154,.091),(.149,.099),(.117,.074),(.034,.068)],'glaze:b8be94',27)
    for j in range(5):
        q=p+radial(j*2.4)*(.066 if j<4 else .005)+Z*(.074 if j<4 else .153)
        lathe(q,[(.011,0),(.044,.014),(.051,.048),(.037,.082),(.009,.091)],'fruit:'+pick(['bcb040','d79b39','8eaa43']),14)
        rod(q+Z*.084,q+Z*.102,.004,wood)
    group('Buc_tho')
    for yy,h in [(4.983,.112),(5.349,.206)]:
        box(0,yy,F+h/2,1.98,.363,h,lac,.74,.012)
        box(0,yy,F+h,2.023,.367,.026,wood,.7,.005)
        box(0,yy-.183,F+h-.025,1.987,.005,.009,brass)
    block(0,5.146,2.046,.736)
def panel(x,y,z,w,h):
    box(x,y,z,w,.056,h,lac,.63,.006)
    box(x,y-.037,z,w-.067,.031,h-.069,wood,.52,.005)
    for s in [-1,1]:
        box(x+s*(w/2-.044),y-.054,z,.009,.007,h-.087,brass)
        box(x,y-.054,z+s*(h/2-.044),w-.087,.007,.009,brass)
    p=V((x,y-.057,z))
    r=min(w,h)*.296
    for i in range(8):
        v=X*cos(i*pi/4)+Z*sin(i*pi/4)
        tube([p,p+v*r*.62,p+v*r],[.003,.016,.002],brass,6,.8)
    ring(p,r+.007,.004,brass,20,Y)
def furniture():
    # Replace the simple stools with a facing pair of long carved benches.
    for sign,key in [(-1,'Ghe_ngoai'),(1,'Ghe_trong')]:
        group(key)
        x=-3.48;y=3.325+sign*.784
        for s in [-1,1]:
            for t in [-1,1]:
                p=V((x+.795*s,y+.194*t,F))
                lathe(p,[(.05,0),(.055,.026),(.042,.076),(.031,.134),(.048,.245),(.044,.37)],lac,12)
                rod(p+Z*.314,p+Z*(.878 if t==1 else .583),.033,lim,10)
            box(x+s*.796,y,F+.58,.094,.51,.061,lac,.91,.016)
            beam((x+s*.794,y-.19,F+.151),(x+s*.794,y+.19,F+.151),.042,.052,lim)
        for j in [-1,1]:
            box(x,y+.119*j,F+.401,1.734,.234,.064,wood,.582,.009)
            box(x,y+.198*j,F+.331,1.682,.043,.088,lac,.9,.008)
        for z in [.521,.914]:
            box(x,y+.194,F+z,1.753,.079,.083,lim,.64,.012)
        for j in [-1,0,1]:
            panel(x+j*.504,y+.19,F+.718,.427,.342)
        for j in [-1,1]:
            q=V((x+j*.24,y+.193,F+.529))
            lathe(q,[(.029,0),(.036,.052),(.016,.114),(.026,.192),(.033,.324),(.028,.38)],lim,10)
        if sign<0:place_group(key,2*x,2*y,angle=pi)
        obstacle(key)
    group('Sap_gu')
    x=3.418;y=3.153
    for s in [-1,1]:
        for t in [-1,1]:
            p=V((x+s*.92,y+t*.653,F))
            lathe(p,[(.079,0),(.086,.041),(.053,.123),(.049,.201),(.076,.281),(.074,.388)],lim,14,light=.71)
        box(x+s*.921,y,F+.339,.094,1.429,.136,lac,.86,.009)
        box(x,y+s*.651,F+.34,1.924,.086,.146,lac,.8,.008)
        for j in range(9):ring((x+(j-4)*.21,y+s*.701,F+.34),.042,.006,brass,14,Y)
    for j in range(4):box(x+(j-1.5)*.508,y,F+.444,.506,1.568,.081,wood,.76,.012)
    sheet((x-.943,y-.715,F+.486),X*1.882,Y*1.429,17,12,'reedmat',.883,.85,.001)
    for a in [-1,1]:
        box(x+.733,y+a*.331,F+.557,.213,.558,.141,'khan',.78,.032)
    obstacle('Sap_gu')
    group('Tu_che')
    x=2.804;y=5.839
    for s in [-1,1]:
        for t in [-1,1]:
            lathe((x+s*.885,y+t*.193,F),[(.052,0),(.071,.039),(.039,.088),(.052,.163)],lac,13)
        box(x+s*.934,y,F+.645,.067,.507,1.053,lim,.65,.008)
        for z in [.399,.891]:panel(x+s*.665,y-.24,F+z,.467,.454)
    box(x,y+.211,F+.643,1.871,.048,1.084,wood,.49)
    for z in [.141,.631,1.164]:
        box(x,y,F+z,1.98,.541,.064,lac,.89,.009)
        box(x,y-.272,F+z,1.946,.007,.009,brass)
    for dx in [-.424,.424]:box(x+dx,y,F+.655,.045,.483,1.044,wood,.61,.005)
    for j in range(3):
        for z in [.176,.664]:
            p=V((x+.242*(j-1),y,F+z))
            lathe(p,[(.061,0),(.075,.023),(.085,.126),(.055,.151),(.057,.17)],'glaze:'+['476d65','a76d39','c8d6bb'][j],21)
            lathe(p+Z*.169,[(.064,0),(.064,.016),(.014,.027),(.017,.043)],wood,19)
    obstacle('Tu_che')
def grain_store():
    group('Bo_thoc')
    for x,y,r,h in [(8.436,11.458,.598,1.246),(9.972,11.617,.371,.941)]:
        p=V((x,y,F))
        lathe(p,[(r*.84,0),(r*.93,.095),(r,h*.81),(r,h),(r-.02,h),(r-.03,h-.228)],'weave',40)
        for z in [.091,h*.42,h*.821,h-.009]:ring(p+Z*z,r*(.915+.086*min(1,z/(.81*h))),.017,wood,34)
        for j in range(16):
            v=radial(j*tau/16)
            tube([p+v*r*.85,p+v*r*.933+Z*.095,p+v*r+Z*(h*.81),p+v*r+Z*h],.014,reed,6)
        lathe(p,[(r-.023,h-.092),(r*.59,h-.017),(.066,h+.033)],'straw',32)
        for j in range(186):
            a=radial(j*2.4);d=sqrt(j/186)
            q=p+a*(r-.033)*d+Z*(h+.041-.126*d**1.67)
            rod(q,q+radial(1.7*j)*.018,.0045,pick(['dba64a','b9842f','e4c266']),4)
        block(x,y,r*1.96,r*1.96)
    group('Bau_gat')
    for j in range(3):
        x=10.202+.117*sin(j);y=9.433+j*.439
        p=V((x,y,F))
        lathe(p,[(.132,0),(.177,.054),(.188,.24),(.166,.42),(.064,.521),(.035,.56),(.081,.642)],'reedmat',17,light=.82)
        bind(p+Z*.541,Z,.049,3)
    obstacle('Bau_gat')
def kitchen():
    start=len(bounds)
    keys=(defs['armoire']+' '+defs['kitchen']+' Gia_treo '+defs['tools']+
        ' Ke_bep Cui_bep Thot Dao_bep Gia_vi Cui_ngoai Nha_bep Binh_phong_bep').split()
    group('Nha_bep')
    box(6.329,-5.975,-.094,3.64,5.982,.177,slate,.6,.009)
    pave(4.508,8.151,-8.965,-2.983,.02,.331,.74)
    for y in [-8.84,-3.11]:
        box(6.33,y,1.224,3.548,.16,2.401,lime,.87,.009)
        box(6.33,y,2.248,3.56,.191,.134,wood,.63)
        for k in [-1,1]:
            face([(4.558,y+k*.081,2.37),(8.107,y+k*.081,2.37),(6.336,y+k*.081,3.427)],lime,[(0,0),(2.4,0),(1.2,.74)],.86)
        block(6.33,y,3.54,.17)
    for y in [-8.79,-6.934,-5.036,-3.16]:
        for x in [4.641,8.022]:
            stone_post(x,y,2.316,.093,.02)
        box(6.33,y,2.275,3.574,.118,.141,wood,.65)
        for x in [4.49,8.17]:beam((x,y,2.258),(6.33,y,3.313),.099,.125,wood,.61,.005,Y)
    for x in [4.641,8.022]:box(x,-5.986,2.232,.154,6.149,.166,lim,.746,.009)
    for y in [-7.867,-4.061]:
        box(4.64,y,.448,.129,1.784,.854,lime,.85)
        lattice((4.64,y-.837,.884),Y,1.674,1.257,12)
        block(4.64,y,.14,1.82)
    box(8.03,-5.974,.971,.169,5.753,1.914,lime,.839)
    for j in range(3):
        box(8.03,-5.974,1.968+.105*j,.129,5.738,.044,lim,.81)
    block(8.03,-5.974,.155,5.72)
    group('Binh_phong_bep')
    for i in range(13):
        for j in range(9+i%2):
            a=max(0,j-.5*(i%2));b=min(9,j+1-.5*(i%2))
            y=-8.451+(a+b)*.112
            soot=sum(exp(-((y+v)/.32)**2)for v in [7.162,8.071])
            box(7.891,y,.085+i*.13,.111,.224*(b-a)-.006,.125,'clay:a54f35',u(.55,.81)*(1-.75*soot*min(1,i/6)),.006)
    group('Nha_bep')
    for j in range(4):
        for sign in [-1,1]:
            box(8.03,-5.978+sign*(.341+j*.686),2.094,.088,.044,.438,wood,.68)
    # Rotate the entire kitchen, including walk barriers, to face the rear door.
    for key in keys:
        place_group(key,-1.53,4.19,0,pi/2)
    for b in bounds[start:]:
        l,f,r,t,_=b
        b[:4]=[-1.53-t,4.19+l,-1.53-f,4.19+r]
    roof('Mai_bep',(6.13,10.52,0),X,Y,4.891,2.198,2.288,1.266)
    group('Kho_thoc')
    box(9.09,10.52,-.007,3.288,3.633,.354,slate,.62,.008)
    pave(7.446,10.734,8.704,12.337,F,.333,.81)
    for y in [8.812,12.228]:
        box(9.06,y,2.247,3.421,.177,.204,lim,.72,.009)
        for x in [7.53,10.579]:
            stone_post(x,y,2.279,.101)
    for x in [7.55,9.069,10.595]:
        box(x,10.52,2.276,.13,3.526,.13,wood,.72)
        for y in [8.641,12.399]:
            beam((x,y,2.218),(x,10.52,3.317),.12,.138,lim,.72,.011,X)
    box(10.61,10.52,1.249,.171,3.524,2.099,lime,.84,.007)
    block(10.61,10.52,.19,3.524)
    for x in [10.523,10.697]:
        face([(x,8.76,2.28),(x,12.28,2.28),(x,10.52,3.485)],lime,[(0,0),(3.52,0),(1.76,1.205)],.87)
    box(9.058,12.23,1.095,3.323,.153,1.79,lime,.78)
    lattice((7.546,12.23,1.972),X,2.993,.236,23)
    block(9.058,12.23,3.323,.161)
    for sign in [-1,1]:
        x=9.059+sign*1.049
        box(x,8.82,.633,.963,.156,.875,lime,.89)
        lattice((x-.442,8.82,1.053),X,.884,1.113,7)
        block(x,8.82,.966,.155)
        stone_post(9.059+sign*.595,8.82,2.247,.072)
    # Raised dry threshold and stone tread.
    box(9.059,8.531,.027,1.498,.341,.171,slate,.86,.01)
    group('Loi_bep')
    box(6.117,7.703,-.117,9.278,2.012,.14,slate,.7,.009)
    pave(1.478,10.756,6.705,8.701,0,.291,.82)
    box(4.48,6.896,.031,1.529,.372,.133,slate,.81,.012)
    for j in [-1,1]:
        x=4.48+j*.567
        box(x,6.447,1.296,.131,.26,2.232,lim,.88,.009)
        for i in range(5):
            box(x+j*(.09+i*.098),6.636,1.29,.096,.06,2.145,wood,.73,.004)
        for z in [.474,1.414,2.108]:
            box(x+j*.285,6.677,z,.52,.051,.078,lim,.85,.004)
    box(4.48,6.477,2.404,1.324,.234,.153,lim,.8,.009)
    group('San_gach')
    box(0,-4.846,-.16,16.947,4.322,.05,slate,.72,.008)
    pave(-8.473,8.473,-7.007,-2.689,-.115,.379,.76)
    for i in range(51):
        box((i-25)*.332,-7.053,-.148,.329,.094,.074,'clay:924829',.83,.005)
def prepare():
    global groups,anchors,bounds,W,D,P,E,H
    rng.seed(4661)
    dims=W,D,P,E,H
    W,D,P,E,H=3.1,4.41,1.604,.32,.812
    inside();yard()
    W,D,P,E,H=dims
    source=groups
    groups={};anchors={};bounds=[]
    def place(names,x,y,z=0,a=0):
        for key in names.split():
            group(key);groups[key]=source[key]
            place_group(key,x,y,z,a)
    for m in source['Vo_2'].values():
        m[0]=[V((p.x,p.y,.406+(p.z-.406)*.944))for p in m[0]]
    place(defs['bedset']+' Man_tuyn',-4.897,1.591)
    place('Ruong_ao',-4.846,.711)
    place('Dem_ngoi',-4.8,.204)
    place('Khan_treo',-5.143,1.117)
    place('Phen_ngan',-4.392,1.985)
    place('Ban_tra Dia_oi Chieu_tra '+defs['tea'],-5.327,2.165)
    place('Den_dau',.391,1.604-P,.327)
    place('Non_la',-2.212,1.604-P)
    place('Hanh_tim',6.16,1.604-P)
    place('Sap_tre Thung_bi',-4.727,.041)
    place('Chau_phai',1.553,-.346)
    place('Chau_trai',-1.057,-.426)
    place('Guoc_moc',.294,.243)
    place('Choi',6.279,0)
    place('Gio_ca',-2.969,.481)
    place('Lu_nuoc Gao_dua',3.764,-.157)
    place('Chum_nho',4.095,.247)
    place('Nia_tre',12.627,-.991,.205,pi/2)
    place('Cui_ngoai',2.496,-6.722,.021)
    place(defs['armoire'],3.598,-4.806,-.185,-pi/2)
    place(defs['kitchen']+' Gia_treo '+defs['tools'],3.519,-5.647,-.185,-pi/2)
    place('Ke_bep Cui_bep Thot Dao_bep Gia_vi',4.26,-3.464,-.185,-pi/2)
    for name in ['Giuong_chieu','Ruong_ao','Phen_ngan','Ban_tra','Sap_tre','Lu_nuoc','Gio_ca','Chum_nho','Chau_phai','Chau_trai','Nia_tre']:obstacle(name)
    house();shrine();furniture();grain_store();kitchen()
    for name in ['Chan_bat','Bep_cui','Ke_bep','Cui_ngoai']:obstacle(name)
    # A second sleeping platform with a carved timber headboard and a woven rush mat.
    group('Giuong_go')
    x=6.965;y=4.364
    for dx in [-.746,.746]:
        for dy in [-.981,.981]:
            p=V((x+dx,y+dy,F))
            lathe(p,[(.066,0),(.079,.026),(.052,.096),(.055,.254),(.073,.302),(.071,.495),(.05,.533)],lim,17)
            if dy>0:
                rod(p+Z*.479,p+Z*.972,.052,lim,16)
                lathe(p+Z*.951,[(.054,0),(.073,.033),(.047,.067),(.015,.1)],lac,17)
        box(x+dx,y,F+.394,.083,1.966,.167,lac,.8,.008)
        box(x,y+dx*1.315,F+.394,1.509,.093,.168,lac,.78,.008)
    for i in range(13):
        box(x,y+.151*(i-6),F+.451,1.462,.148,.054,wood,.75,.005)
    for i in [-1,0,1]:panel(x+i*.449,y+.982,F+.713,.443,.341)
    for z in [.534,.916]:box(x,y+.976,F+z,1.465,.091,.068,lim,.91,.009)
    sheet((x-.726,y-.939,F+.483),X*1.452,Y*1.878,17,18,'reedmat',.901,.83,.002)
    for dx in [-.339,.339]:
        box(x+dx,y+.649,F+.561,.592,.315,.152,'khan',.94,.067)
    for i in range(3):
        box(x+.043,y-.557,F+.521+i*.061,1.267,.49,.067,'cloth',.67+i*.09,.03)
        for dx in [-.507,.567]:box(x+dx,y-.557,F+.556+i*.061,.031,.477,.006,'khan',.85)
    obstacle('Giuong_go')
    group('Tu_ao')
    # Double-door wardrobe with raised panels, brass pulls and a lower drawer.
    x=6.978;y=.512
    for dx in [-.64,.64]:
        for dy in [-.213,.213]:box(x+dx,y+dy,F+.091,.099,.106,.182,lim,.71,.008)
    box(x,y,F+.991,1.419,.562,1.661,wood,.57,.016)
    for h,w in [(.172,1.517),(.439,1.446),(1.823,1.511),(1.891,1.584)]:
        box(x,y,F+h,w,.667,.067,lim,.84,.012)
    for dx in [-.332,.332]:
        for h,d in [(.694,.389),(1.344,.822)]:panel(x+dx,y-.304,F+h,.637,d)
        for z0,off in [(1.123,.082),(.301,.332)]:
            p=V((x+copysign(off,dx),y-.387,F+z0))
            rod(p+Y*.041,p-Y*.019,.018,brass,12)
            ring(p-Y*.019-Z*.031,.035,.006,brass,18,Y)
    box(x,y-.302,F+.308,1.334,.084,.172,lac,.9,.009)
    place_group('Tu_ao',7.759-y,1.271+x,angle=-pi/2)
    obstacle('Tu_ao')
    group('Choi')
    q=V((7.809,-.17,1.37))
    rod((7.812,-.066,1.493),(7.812,-.229,1.493),.015,wood)
    tube([q-X*.013,q+Z*.141,q+X*.013],.004,rope)
    group('Hoanh_phi')
    for x in [-.713,.713]:
        box(x,D-.098,2.204,.056,.043,.38,wood,.65,.005)
    group('Phen_ngan')
    for y in [4.919,6.204]:
        box(-5.48,y,F+.024,.177,.078,.048,wood,.54,.007)
        box(-5.396,y,2.148,.173,.066,.044,wood,.53,.005)
    group('Vach_dat_va_khung')
    # Tongue-and-groove timber screens close the spaces above the lintels.
    for a,b in zip(cols,cols[1:]):
        for i in range(14):
            x=a+(i+.5)*(b-a)/14
            box(x,0,3.097,(b-a)/14-.005,.059,.315,wood,u(.476,.722),.003)
    for x in [-W,W]:
        for y in [.063,D-.071]:
            box(x,y,1.51,.232,.198,2.613,lime,.89,.01)
            for h in [.514,2.366,2.442]:
                box(x,y,h,.28,.241,.062,slate,.67,.005)
    # Rest the winnowing tray against the outermost porch column.
    group('Nia_tre')
    rod((8.022,-2.179,.648),(8.201,-2.179,.648),.012,wood,10)
    group('Vach_dat_va_khung')
    # Set the base of the house on the ground plane and retain the hinges.
    for name in groups:
        for m in groups[name].values():m[0]=[p-Z*ground for p in m[0]]
        anchors[name]-=Z*ground
    for label in catalog[0]:
        if label[0]=='Ghế băng':label[0]='Ghế trường kỷ'
        if label[0]=='Bộ bàn trà':label[0]='Bộ trường kỷ và trà'
    catalog[0][:0]=[sel('Gian thờ','Tu_tho Do_tho Hoanh_phi Cau_doi Buc_tho'),sel('Tủ thờ','Tu_tho'),sel('Đồ thờ','Do_tho'),sel('Hoành phi','Hoanh_phi'),sel('Câu đối','Cau_doi'),sel('Bục thờ','Buc_tho'),sel('Sập gụ','Sap_gu'),sel('Tủ chè','Tu_che'),sel('Bồ thóc','Bo_thoc'),sel('Bao thóc','Bau_gat')]
    catalog[0].extend([sel('Giường gỗ chái phải','Giuong_go',37),sel('Tủ áo hai cánh','Tu_ao',-68)])
    for entry in catalog[0]:
        if entry[0] in ['Chạn bát','Giá treo','Muôi gỗ','Chảo nhỏ','Bếp đôi','Lò đất','Chùm ớt','Hũ gia vị','Bàn sơ chế','Củi bếp']:entry[2]=23
    catalog[1][:]=[item for item in catalog[1] if item[0]!='Bụi môn']
    for entry in catalog[1]:
        if entry[0]=='Nia tre':entry[2]=-68
        if entry[0]=='Mái lá':entry[0]='Mái ngói âm dương'
        if entry[0]=='Củi bên hông':entry[0]='Củi khô'
    catalog[1][:0]=[sel('Sân gạch','San_gach',21),sel('Bếp và kho sau nhà','Nha_bep Kho_thoc Mai_bep Binh_phong_bep',24),sel('Tường chắn lửa','Binh_phong_bep',25),sel('Kho thóc','Kho_thoc Bo_thoc Bau_gat',-26),sel('Cửa hậu và lối bếp','Loi_bep',-132)]
    for label,keys,_ in sum(catalog,[]):
        assert all(k in groups for k in keys),label
def build():
    if os.getenv('BUILD','1')=='1':
        prepare();export()
        plan=json.loads((studio/'plan.json').read_text())
        plan.update(catalog=catalog,center=[.82,2.62,1.95],span=25,floorLift=-ground,extraRoofs=['Mai_bep'])
        (studio/'layout.json').write_text(json.dumps(plan,ensure_ascii=False,separators=(',',':')))
    if os.getenv('SAVE','1')=='1' or os.getenv('RENDER','1')=='1':load_house()
    if os.getenv('RENDER','1')=='1':
        source=root/'photos.py'
        exec(compile(source.read_text(),str(source),'exec'),globals())
        render_views()
if __name__=='__main__' and not os.getenv('PARTS'):build()
