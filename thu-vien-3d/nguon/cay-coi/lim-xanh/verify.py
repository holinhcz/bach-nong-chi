"""Check exported GLBs with Blender's triangle BVH. Run with blender -b -P verify.py."""
import json
import struct
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree

def load(path):
    raw = path.read_bytes()
    magic, version, size, length = struct.unpack_from('<4sIII', raw)
    assert magic == b'glTF' and version == 2 and size == len(raw)
    doc = json.loads(raw[20:20+length])
    view = doc['bufferViews'][doc['images'][0]['bufferView']]
    base = 28+length+view['byteOffset']
    tex = raw[base:base+view['byteLength']]
    assert tex.startswith(b'\x89PNG')
    def array(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        dtype = {5126:'<f4', 5125:'<u4', 5123:'<u2', 5121:'u1'}[a['componentType']]
        w = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        return np.frombuffer(raw,dtype,a['count']*w,28+length+v['byteOffset']).reshape(-1,w)
    meshes = {}
    for m in doc['meshes']:
        prim = m['primitives'][0]
        attrs = {k:array(i) for k,i in prim['attributes'].items()}
        p = attrs['POSITION']
        if m['name']=='Leaves':
            uv = attrs['TEXCOORD_0']
            assert uv.min()>=0 and uv.max()<=1 and uv[:,0].min()>=.5
            assert doc['materials'][prim['material']]['alphaMode']=='MASK'
        assert all(len(a)==len(p) and np.isfinite(a).all() for a in attrs.values())
        assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.001)
        f = array(prim['indices']).reshape(-1,3).astype(int)
        assert f.max()<len(p)
        meshes[m['name']] = (p,f)
    return meshes, doc['extras'], tex

def bvh(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

def part_ids(F):
    return np.cumsum(np.r_[True,np.maximum.accumulate(F.max(1))[:-1]<F[1:].min(1)])-1
def connected(items):
    # Test a chain from the main trunk to every scaffold or fine root, ignoring twigs.
    names=['Trunk','Boughs','Roots']
    maps={};graphs={};ids={}
    for name in names:
        P,F=items[name]
        graphs[name]=bvh(P,F)
        ids[name]=part_ids(F) if name!='Trunk' else np.zeros(len(F),int)
        maps[name]=set()
    maps['Trunk'].add(0)
    links=set()
    for i,name in enumerate(names):
        for other in names[i:]:
            if name==other and name=='Trunk':continue
            for a,b in graphs[name].overlap(graphs[other]):
                m,n=ids[name][a],ids[other][b]
                if name==other and m==n:continue
                links.add((name,m,other,n))
    while True:
        count=sum(map(len,maps.values()))
        for A,u,B,v in links:
            if u in maps[A]:maps[B].add(v)
            if v in maps[B]:maps[A].add(u)
        if count==sum(map(len,maps.values())):break
    for name in names[1:]:
        assert len(maps[name])==ids[name].max()+1, (name, set(ids[name])-maps[name])

def sway(p,t):
    x,y,z=p.T
    h=y-8.
    f=np.clip((y-5)/18,0,1)
    a=.0061*np.sin(1.24*t)+.0024*np.sin(3.28*t)
    b=.0034*np.sin(1.11*t)+.0015*np.sin(2.62*t)
    roll=.0027*np.sin(2.03*t)
    return p+(f*f*(3-2*f))[:,None]*np.stack([a*h-z*roll,-.7*(x*a+z*b),b*h+x*roll],1)

podLengths=[]
leafLengths=[]

base = Path(__file__).resolve().parents[3]/'tep'
total = 0
for lod,ext in enumerate(['','-lod1','-lod2']):
    atlas = None
    for key in ['lim-than-tru','lim-tan-o','lim-song-than']:
        models,meta,tex = load(base/(key+ext+'.glb'))
        assert meta['form']==key and meta['level']==lod
        if atlas is None:atlas=tex
        assert tex==atlas
        if key=='lim-song-than':
            # Prevent the central slit from returning as detail changes.
            # Each 3 m tier must carry foliage across the middle of the fork.
            x,y,_ = models['Leaves'][0].T
            for bottom in (19,22,25):
                centre=(np.abs(x)<.8) & (y>=bottom) & (y<bottom+3)
                assert centre.mean()>.01, ('sparse centre',lod,bottom)
        p,f = models['Trunk']
        edges = np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
        counts = np.unique(edges,axis=0,return_counts=True)[1]
        tree = bvh(p,f)
        hits = [(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i]).intersection(f[j])]
        n = sum(len(t) for v,t in models.values())
        print(key,lod,n,'pods',meta['fruitCount'],'edges',np.sum(counts!=2),'crossings',len(hits),flush=True)
        if hits:print(p[f[hits[0][0]]])
        assert np.all(counts==2) and not hits
        if lod==2:
            total+=30*n
        else:
            # Only test the actual pods. The stems start inside leaf clusters.
            fp,ff=models['Fruit']
            connected(models)
            assert len(meta['podFaces'])==meta['fruitCount']>0
            sections,sides=(7,6) if lod else (19,12)
            regions=[]
            for start,count in meta['podFaces']:
                block=ff[start:start+count]
                assert len(block)==2*(sections*sides-2)
                edges=np.sort(np.vstack([block[:,[0,1]],block[:,[1,2]],block[:,[2,0]]]),axis=1)
                assert np.all(np.unique(edges,axis=0,return_counts=True)[1]==2)
                regions.append(block)
                if not lod:
                    rings=fp[np.unique(block)].reshape(sections,sides,3).mean(axis=1)
                    podLengths.append(np.linalg.norm(rings[-1]-rings[0]))
            pods=np.vstack(regions)
            lp,lf=models['Leaves']
            for t in (0,.65,1.4,2.7,4.1,6.3):
                overlap=bvh(sway(lp,t),lf).overlap(bvh(sway(fp,t),pods))
                assert not overlap, (key,lod,t,len(overlap))
        if not lod:
            # The base of each pinna should coincide with its parent rachis.
            stems = models['Petioles'][0].reshape(-1,4,3)
            start = stems[:,:2].mean(axis=1)
            end = stems[:,2:].mean(axis=1)
            leafLengths.extend(np.linalg.norm(end-start,axis=1))
            leaf = models['Leaves'][0].reshape(-1,6,6,3)[:,:,:2].mean(axis=2)
            t = np.array([.188,.212,.458,.482,.728,.752])/.758
            expected = start[:,None,:]+(end-start)[:,None,:]*t[None,:,None]
            assert np.max(np.abs(leaf-expected))<.00001
print('90 trees',total)
for label,lengths in [('pod',podLengths),('rachis',leafLengths)]:
    print(label,len(lengths),'min/median/max (cm)',np.percentile(lengths,[0,50,100])*100)
