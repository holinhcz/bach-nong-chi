"""Shared prototypes. Instance transforms use Blender axes and metre units."""
from contextlib import contextmanager
linked = {}
linked_scales = {}

def placed_vertex(name,v):
    if name not in linked:return v
    point=v-anchors[linked[name]]
    if name in linked_scales:point=point*linked_scales[name]
    return point+anchors[name]

members = defaultdict(list)
batches = {}
series_count = defaultdict(int)

def link(key,base,delta):
    assert base in groups and base not in linked and key not in linked, (key,base)
    linked[key]=base
    anchors[key]=anchors[base]+V(delta)
    groups[key]=groups[base]

@contextmanager
def part(parent,label,origin):
    """Build the first part; remaining placements only register a transform."""
    global cur
    old=cur
    series_count[label]+=1
    name=f'{label}_{series_count[label]:03d}'
    first=label+'_001'
    members[parent].append(name)
    batches[name]=label
    if name==first:
        group(name,origin)
        yield True
    else:
        link(name,first,V(origin)-anchors[first])
        yield False
    cur=old

def subset(src,indices):
    pts,faces,normals,colors,uv=src
    triangles=np.asarray(faces,dtype=np.int32)[indices]
    ids,inv=np.unique(triangles.ravel(),return_inverse=True)
    data=[[a[i] for i in ids] for a in (pts,normals,colors,uv)]
    data.insert(1,inv.reshape(-1,3).tolist())
    return data

def split_windows():
    # Separate fixed window sections from the walls, retaining the entry spans.
    spans=defaultdict(list)
    for idx,(o,*_) in enumerate(bay_windows,1):
        name=f'Khung_so_{idx}'
        group(name,o)
        members['Vach_dat_va_khung' if idx<=4 else 'Vach_bep_sau'].append(name)
        for owner,i,a,b in opening_spans[aperture(o)]:
            spans[owner,i].append((name,a//3,b//3))
        opening_spans[aperture(o)]=[[k,-1,0,0] for k in [name,*members[name]]]
    for owner in ('Vach_dat_va_khung','Vach_bep_sau'):
        keep={}
        for i,(mat,src) in enumerate(groups[owner].items()):
            labels=np.zeros(len(src[1]),dtype=int)
            for name,a,b in spans[owner,i]:
                labels[a:b]=int(name.split('_')[-1])
            for n in np.unique(labels):
                if n:groups[f'Khung_so_{n}'][mat]=subset(src,labels==n)
            for row in opening_spans['entry']:
                if row[:2]==[owner,i]:
                    a,b=row[2]//3,row[3]//3
                    assert not labels[a:b].any()
                    row[1]=len(keep)
                    row[2]-=3*np.count_nonzero(labels[:a])
                    row[3]=row[2]+3*(b-a)
            if (labels==0).any():keep[mat]=subset(src,labels==0)
        groups[owner]=keep
    # Match dimensions, direction and hinge side. Never scale a sealing edge.
    originals={}
    for i,(o,axis,w,head) in enumerate(bay_windows,1):
        shape=(tuple(axis),round(w,5),round(head-o.z,5))
        if shape in originals:
            j=originals[shape]
            delta=o-bay_windows[j-1][0]
            for pattern in ('Khung_so_{}','Chop_{}_L','Chop_{}_R'):
                link(pattern.format(i),pattern.format(j),delta)
        else:originals[shape]=i

def split_bowls():
    # Separate the bowls in each stack, leaving their original small offsets.
    base=None
    for j,count in enumerate((3,2,4,2,3),1):
        owner=f'Bat_{j}'
        obj=groups[owner]
        for i in range(count):
            key=owner if not i else f'{owner}_{i+1}'
            start=V(obj['su'][0][i*(len(obj['su'][0])//count)])
            if base is None:
                base=start
                groups[key]={m:subset(src,slice(0,len(src[1])//count)) for m,src in obj.items()}
                anchors[key]=start
            else:link(key,'Bat_1',start-base)
            if i:members[owner].append(key)

def link_contents():
    split_bowls()
    for key in ('Den_dau','Den_bep','Chau_trai','Chau_phai'):
        members[key].append(key+('_moc' if key.startswith('Den_') else '_gom'))
    # Cups share porcelain. Tea is a separate reusable insert.
    for i in (2,3,5):
        k=f'Chen_{i}'
        key=f'Nuoc_tra_{i}'
        groups[key]={'glass':groups[k].pop('glass')}
        anchors[key]=zero
        members[k].append(key)
    # Scan every complete item. Keep distinct topology or fit; small procedural
    # differences on paired hand-made pieces are resolved to one master.
    choices=defaultdict(list)
    for key,obj in list(groups.items()):
        if key in linked or key in batches or key.startswith(('Vach_','Cua_','Chop_','Khung_so_','Chan_cot_')):continue
        shape=tuple((m,len(v[0]),len(v[1])) for m,v in obj.items())
        if not shape:continue
        pts=np.asarray([p for v in obj.values() for p in v[0]])
        for base,original in choices[shape]:
            delta=pts-original
            move=np.median(delta,axis=0)
            if np.max(abs(delta-move))<.00002 and all(np.array_equal(obj[m][1],groups[base][m][1]) for m in obj):
                link(key,base,move)
                break
        else:choices[shape].append((key,pts))
    for k,base,move in [('Ghe_trong','Ghe_ngoai',(.184,1.242,0)),('Lo_2','Lo_1',(.909,.058,0))]:
        if k not in linked:link(k,base,move)
