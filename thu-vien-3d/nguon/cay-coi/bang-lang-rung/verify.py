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
        assert all(len(a)==len(p) and np.isfinite(a).all() for a in attrs.values())
        assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=.001)
        f = array(prim['indices']).reshape(-1,3).astype(int)
        assert f.max()<len(p)
        meshes[m['name']] = (p,f)
    return meshes, doc['extras']

def wind(p,time):
    x,y,z = p.T
    u = np.clip((y-1.55)/4.95,0,1)
    a = .0061*np.sin(1.24*time)+.0024*np.sin(3.28*time)
    b = .0034*np.sin(1.11*time)+.0015*np.sin(2.62*time)
    roll = .0027*np.sin(2.03*time)
    delta = np.column_stack((a*(y-1)-z*roll,-.7*(x*a+z*b),b*(y-1)+x*roll))
    return p + (u*u*(3-2*u))[:,None]*delta

def bvh(p,f):
    return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)

def petals(f,lod,count):
    # Match the fan at the start of each six-petal flower, or a single LOD 1 quad.
    pattern = [[0,1,2],[2,1,3]] if lod else [[0,1,2],[0,2,3],[1,4,2],[2,10,3]]
    step = 2 if lod else 60
    indices = np.arange(len(f)-step+1)
    for j,face in enumerate(pattern):
        indices = indices[np.all(f[indices+j]-f[indices,:1]==face,axis=1)]
    if not lod:
        for k in range(1,6):
            indices = indices[f[indices+10*k,0]==f[indices,0]+11*k]
            indices = indices[f[indices+10*k+3,1]==f[indices,0]+11*k+10]
            indices = indices[f[indices+10*k+1,0]==f[indices,0]+11*k]
    assert len(indices)==count, (len(indices),count)
    return f[(indices[:,None]+np.arange(step)).ravel()],step

far = 0
for lod,suffix in enumerate(['','-lod1','-lod2']):
    for name in ['thang','doi','nghieng']:
        file = Path(__file__).resolve().parents[3]/'tep'/('bang-lang-than-'+name+suffix+'.glb')
        meshes, extras = load(file)
        n = sum(len(f) for p,f in meshes.values())
        p,f = meshes['Trunk']
        edges = np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
        counts = np.unique(edges,axis=0,return_counts=True)[1]
        tree = bvh(p,f)
        hits = [(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i]).intersection(f[j])]
        print(file.name, n, extras, 'height',round(float(meshes['Blossoms'][0][:,1].max()),3),
              'bad edges',np.sum(counts!=2),'crossings',len(hits),flush=True)
        assert np.all(counts==2) and not hits
        if lod==2:
            far+=30*n
            continue
        blades,lf = meshes['Leaves']
        flowers,ff = meshes['Blossoms']
        faces,step = petals(ff,lod,extras['flowers'])
        collisions = []
        for time in (0,.65,1.4,2.7,4.1,6.3):
            pairs = bvh(wind(blades,time),lf).overlap(bvh(wind(flowers,time),faces))
            collisions.append(len({j//step for _,j in pairs}))
        print('Flowers touching leaves',collisions,flush=True)
        assert not any(collisions)
print('90 trees',far)
