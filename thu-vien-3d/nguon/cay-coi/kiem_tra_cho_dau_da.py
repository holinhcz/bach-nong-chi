from pathlib import Path
import json, struct, numpy as np
from mathutils.bvhtree import BVHTree


class Net:
    def __init__(self, n):
        self.links = list(range(n))

    def parent(self, i):
        while i != self.links[i]:
            self.links[i] = self.links[self.links[i]]
            i = self.links[i]
        return i

    def merge(self, i, j):
        x, y = self.parent(i), self.parent(j)
        if x != y:
            self.links[max(x, y)] = min(x, y)


def arr(p):
    b = p.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])

    def get(i):
        a = g["accessors"][i]
        v = g["bufferViews"][a["bufferView"]]
        return np.frombuffer(
            b,
            {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[a["componentType"]],
            count=a["count"] * (3 if a["type"] == "VEC3" else 1),
            offset=n + 28 + v["byteOffset"],
        )

    return {
        m["name"]: (
            get(q["attributes"]["POSITION"]).reshape(-1, 3),
            get(q["indices"]).astype(int).reshape(-1, 3),
        )
        for m in g["meshes"]
        for q in m["primitives"]
    }


def combine(meshes):
    x = []
    f = []
    base = 0
    for p, q in meshes:
        x.append(p)
        f.append(q + base)
        base += len(p)
    return np.vstack(x), np.vstack(f)


def bv(p, f):
    return BVHTree.FromPolygons(p.tolist(), f.tolist(), all_triangles=True, epsilon=0.0)


from mathutils import Vector
from mathutils.geometry import intersect_line_line


def dist(p, f, P, F, surface):
    # minimum vertex-face and interior edge-edge distance, test potentially close faces
    s = bv(p, f)
    d = min(surface.find_nearest(tuple(v))[3] for v in p[np.unique(f)])
    box = BVHTree.FromPolygons(
        p.tolist(), f.tolist(), all_triangles=True, epsilon=d + 0.000001
    )
    cross = box.overlap(surface)

    def edges(A, t):
        return {
            tuple(sorted((v, w))) for i in t for v, w in zip(A[i], np.roll(A[i], 1))
        }

    if not cross:
        return d * 1000
    af, bf = zip(*cross)
    d = min(d, min(s.find_nearest(tuple(P[v]))[3] for v in np.unique(F[list(bf)])))
    for a, b in edges(f, set(af)):
        x, y = Vector(p[a]), Vector(p[b])
        for i, j in edges(F, set(bf)):
            c, e = Vector(P[i]), Vector(P[j])
            pts = intersect_line_line(x, y, c, e)
            if pts:
                u, v = pts
                if (u - x).dot(u - y) <= 0 and (v - c).dot(v - e) <= 0:
                    d = min(d, (u - v).length)
    return 1000 * d


def check(key):
    a = arr(Path(__file__).resolve().parents[2] / "tep" / (key + ".glb"))
    names = [
        x
        for x in ["Trunk", "Boughs", "Twigs", "Roots", "AirRoots", "Deadwood"]
        if x in a
    ]
    P, F = combine([a[k] for k in names])
    sizes = np.cumsum([len(a[k][0]) for k in names])
    net = Net(len(P))
    for x, y, z in F.tolist():
        net.merge(x, y)
        net.merge(x, z)
    same = {}
    for i, v in enumerate(P):
        net.merge(same.setdefault(tuple(v), i), i)
    _, labels = np.unique([net.parent(i) for i in range(len(P))], return_inverse=True)
    n = labels.max() + 1
    which = np.array(names)[
        np.searchsorted(sizes, np.unique(labels, return_index=True)[1], side="right")
    ]
    fl = labels[F[:, 0]]
    B = bv(P, F)
    uni = Net(n)
    for j, k in B.overlap(B):
        u, v = fl[j], fl[k]
        if u != v:
            uni.merge(u, v)
    components = np.array([uni.parent(i) for i in range(n)])
    groups = []
    main = components == components[0]
    P0, F0 = combine([a[k] for k in names[:3]])
    tree = bv(P0, F0)
    p, f = a["Petioles"]
    S = bv(p, f)
    hits = S.overlap(tree)
    touched = set(int(f[i, 0]) // 8 for i, j in hits)
    ids = sorted(set(range(len(p) // 8)) - touched)
    missing = []
    for i in ids:
        D = dist(p[8 * i : 8 * i + 8], f[f[:, 0] // 8 == i] - 8 * i, P0, F0, tree)
        missing.append([i, round(D, 5)])
    for c in np.unique(components[~main]):
        mask = components == c
        sub = F[mask[fl]]
        trim, inv = np.unique(sub, return_inverse=True)
        outtree = F[~mask[fl]]
        surf = bv(P, outtree)
        gap = dist(P[trim], inv.reshape(-1, 3), P, outtree, surf)
        leaf = len(set(int(f[i, 0]) // 8 for i, j in S.overlap(bv(P, sub))))
        groups.append(
            dict(
                kind=",".join(sorted(set(which[mask].tolist()))),
                n=int(mask.sum()),
                verts=len(trim),
                mm=round(gap, 5),
                leaves=leaf,
                center=P[trim].mean(0).tolist(),
            )
        )
    result = dict(
        total={k: int((which == k).sum()) for k in names},
        missing=missing,
        groups=groups,
    )
    print(key, len(missing), len(groups), str(groups)[:210], flush=True)
    return result


out = {}
for key in [
    "cho-truong-thanh",
    "cho-dai-thu",
    "cho-ngan-nam",
    "dau-non",
    "dau-truong-thanh",
    "dau-co-thu",
    "dau-moc-lech",
    "dau-rung-gia",
    "da-lang",
    "da-ben",
    "da-rung",
]:
    out[key] = check(key)

assert all(not result["groups"] and not result["missing"] for result in out.values())
