"""Distance profiles. Executed by game.py before generation; inherit the same anchors and RNG."""
far=level==2
slug+='-lod'+str(level)
def cane(p,q,r=.023):
    p,q=V(p),V(q)
    tone=pick(['split:c9d6e7','split:bcc8c7','split:bfcbc1','split:d6e1e8'])
    length=(q-p).length
    if far and in_group('Vach_nan') and p.y>.97 and r<.018 and abs(q.z-p.z)>.1:
        # A crossed pair of opaque ribbons keeps the gaps between the slats.
        for v in (X,Y):
            face([p-v*r,p+v*r,q+v*r,q-v*r],'a58456',light=.74)
        u(0,1)
    else:
        n=(4 if far else 6) if r>.032 else (3 if far else 4)
        full_tube([p,q],[r,.92*r],tone,n,.97,False)
    s=u(.082,.237)
    while s<length-.015:
        u(0,1)
        s+=u(.22,.34)

def tube(path,r,c,n=8,light=1,cap=True):
    radius=r if isinstance(r,(float,int)) else r[0]
    if in_group('Bat_sanh'):
        u(0,1)
        return
    if in_group('Mai_thao_roi') and radius in (.022,.017):
        # Follow the camber of each original roof batten.
        return full_tube(path[::2],r*1.12,c,4,light,False)
    count=min(len(path), (8 if far else 10) if radius>.11 else (4 if in_group('Mai_thao_roi') else (2 if far else 4)))
    path=[path[round(i*(len(path)-1)/(count-1))] for i in range(count)]
    full_tube(path,r,c,6 if radius>.1 else 4,light,False)

def ring(p,r,t,c,n=16,ax=Z,light=1):
    if not far and r>.15 and t>.01:
        full_lathe(p,[(r+t,-t),(r+t,t)],c,7,ax,light,False)

def bind(p,axis,r,num=4,tail=-.039):
    if not far and r>=.035:
        full_lathe(p,[(r+.008,0),(r+.008,num*.011)],'ae8254',5,axis,.86,False)
    for _ in range(3):u(0,1)

def lathe(o,prof,c,n=20,axis=Z,light=1,cap=True):
    if in_group('Bat_sanh'):return full_lathe(o,prof,c,12,axis,light,cap)
    if in_group('Trung_ga'):prof=prof[::5]+[prof[-1]];n=5
    if far and len(prof)>6:prof=[prof[i] for i in (0,2,4,-2,-1)]
    full_lathe(o,prof,c,min(n,7 if far else 11),axis,light,cap)

def basket(x,y,z,r,h):
    lathe((x,y,z),[(r*.58,0),(r,h),(r*.73,h*.4)],weave,10,light=.85)
    for _ in range(13):u(0,1)

def surface(rows,c,uv=None,lights=1,rev=False):
    if in_group('Vach_nan'):
        if far:
            # Retain individual courses, alternating in front of and behind the uprights.
            lights*=1.32
            rows=rows[::3]+([] if (len(rows)-1)%3==0 else [rows[-1]])
        return full_surface(rows,c,uv,lights,rev)
    if in_group('Mai_thao_roi') and len(rows[0])==153:
        cols=list(range(0,152,10 if far else 6))+[152]
        rowids=(0,1,2,3)
        keys=[i*153+j for i in rowids for j in cols]
        rows=[[rows[i][j] for j in cols] for i in rowids]
        uv=[uv[k] for k in keys];lights=[lights[k] for k in keys]
    elif in_group('Mai_thao_roi') and len(rows[0])==29:
        if far:return
    if in_group('O_rom') and len(rows)==3 and len(rows[0])==2:
        if detail.random()>.17:return
        rows=rows[::2]
    full_surface(rows,c,uv,lights,rev)

def emit(pts,tri,c,uv=None,norm=None,lights=1):
    if in_group('Mai_thao_roi'):
        if len(pts)==8 and isinstance(lights,list) and uv is None:
            if far:
                if min(p.z for p in pts)>=2.99:return
                if (pts[2]-pts[6]).length<.184 and detail.random()>.22:return
            elif min(p.z for p in pts)>=2.99 or (pts[2]-pts[6]).length<.184:
                if detail.random()>(.85 if min(p.z for p in pts)<2.99 else .09):return
            width=(pts[3]-pts[2])*(1.2 if far else .62)
            pts[2]-=width;pts[3]+=width
            ids=[2,3,6]
            full_emit([pts[k] for k in ids],[(0,1,2) if tri[0][0]==0 else (2,1,0)],c,
                      norm=[norm[k] for k in ids],lights=[lights[k] for k in ids])
            return
        if far and len(pts)<=4 and c!=wood:return
    full_emit(pts,tri,c,uv,norm,lights)

def finish_lod():
    for key in ['Vet_mon','Rom_vun']:
        groups.pop(key,None)
    if far:
        # Keep the supported perches and three open nests, simplify only the dividers.
        for key in ['Ngan_o','San_nua','Trung_ga']:
            groups.pop(key,None)
        group('San_nua')
        box(0,0,.438,3.16,1.985,.05,'wood:ac8a57',.78)
        group('Ngan_o')
        for y in [-.66,-.16,.34,.84]:
            box(1.275,y,.593,.56,.032,.26,'wood:ab8b51',.8)
