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

base = Path(__file__).resolve().parents[3]/'tep'
total = 0
for lod,ext in enumerate(['','-lod1','-lod2']):
    atlas = None
    for key in ['lim-than-tru','lim-tan-o','lim-song-than']:
        models,meta,tex = load(base/(key+ext+'.glb'))
        assert meta['form']==key and meta['level']==lod
        if atlas is None:atlas=tex
        assert tex==atlas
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
            pods=ff[((ff[:,2]==ff[:,0]+3)&(ff[:,1]==ff[:,0]+1))|(ff[:,2]==ff[:,0]+2)&(ff[:,1]==ff[:,0]+3)]
            # grid() emits (i,i+1,i+3), (i+1,i+4,i+3).
            assert len(pods)==meta['fruitCount']*(32 if lod==0 else 12)
            overlap=bvh(*models['Leaves']).overlap(bvh(fp,pods))
            print('Pod intersections with leaf cards:', len(overlap),flush=True)
            assert not overlap
        if not lod:
            # The base of each pinna should coincide with its parent rachis.
            stems = models['Petioles'][0].reshape(-1,4,3)
            start = stems[:,:2].mean(axis=1)
            end = stems[:,2:].mean(axis=1)
            leaf = models['Leaves'][0].reshape(-1,6,6,3)[:,:,:2].mean(axis=2)
            t = np.array([.188,.212,.458,.482,.728,.752])/.758
            expected = start[:,None,:]+(end-start)[:,None,:]*t[None,:,None]
            assert np.max(np.abs(leaf-expected))<.00001
print('90 trees',total)
