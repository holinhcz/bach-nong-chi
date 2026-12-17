"""Build a continuous wood surface for the nine trees. See README.md."""

from pathlib import Path
from math import cos, sin, atan2, pi
import ctypes as ct, sys, time, json, struct, os
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.optimize import linear_sum_assignment
from scipy.spatial import cKDTree
import manifold3d as M
import igl
from info import read

root = Path(__file__).resolve().parent
grid = ct.CDLL(str(root / "spacing.so"))
grid.test.argtypes = [ct.c_void_p, ct.c_int, ct.c_int, ct.c_void_p, ct.c_double]
grid.test.restype = ct.c_double
names = [
    "bua-rung-non",
    "bua-rung-hoa",
    "bua-rung-qua",
    "chay-rung-non",
    "chay-rung-hoa",
    "chay-rung-qua",
    "de-non",
    "de-truong-thanh",
    "de-than-chac",
]
up = np.array([0.0, 1.0, 0.0])
zero = up * 0


def norm(x):
    return np.linalg.norm(x, axis=-1)


def unit(x):
    return x / np.maximum(norm(x)[..., None], 1e-20)


def log(*msg):
    print(label, round(time.monotonic() - start, 1), *msg, flush=True)


def solid(X, F):
    return M.Manifold(
        M.Mesh64(np.ascontiguousarray(X, float), np.ascontiguousarray(F, "uint64"))
    )


def union(parts):
    return M.Manifold.batch_boolean(parts, M.OpType.Add)


def arrays(obj):
    a = obj.to_mesh64()
    return np.array(a.vert_properties[:, :3], float), np.array(a.tri_verts, np.int32)


def tri(data, name):
    g, b, get = data
    p = next(m["primitives"][0] for m in g["meshes"] if m["name"] == name)
    return get(p["attributes"]["POSITION"]).astype(float), get(p["indices"]).reshape(
        -1, 3
    ).astype(int)


def split(F):
    n, lab = connected_components(igl.adjacency_matrix(F))
    return np.split(np.arange(len(lab)), np.flatnonzero(np.diff(lab)) + 1)


def segs(p, r):
    return np.c_[p[:-1], p[1:], r[:-1], r[1:]]


def assess(S, add=1, p=zero, skip=0):
    S = np.ascontiguousarray(S, dtype=float)
    p = np.ascontiguousarray(p, dtype=float)
    return grid.test(S.ctypes.data, len(S), add, p.ctypes.data, skip)


cache = {}


def loft(P, R, n, seed=1, coarse=False):
    # Parallel transport keeps the rings aligned as a shoot changes direction.
    P = np.asarray(P)
    R = np.asarray(R)
    T = unit(np.gradient(P, axis=0))
    a = np.cross(T[0], up if abs(T[0, 1]) < 0.95 else [1.0, 0.0, 0.0])
    A = []
    for t in T:
        a = unit(a - t * (t @ a))
        A.append(a)
    A = np.array(A)
    B = np.cross(T, A)
    theta = np.arange(n) * 2 * pi / n + seed * 0.391
    W = (
        np.cos(theta)[None, :, None] * A[:, None]
        + np.sin(theta)[None, :, None] * B[:, None]
    )
    rad = R[:, None] * (
        1 + 0.025 * np.cos(theta * 3.0 + 0.3 * seed + np.arange(len(P))[:, None] * 0.32)
    )
    X = (P[:, None] + rad[:, :, None] * W).reshape(-1, 3)
    X = np.vstack((X, P[0] - T[0] * R[0] * 0.40, P[-1] + T[-1] * R[-1] * 0.47))
    k = len(P), n
    if k not in cache:
        i = np.arange((len(P) - 1) * n)
        j = i + 1 - n * ((i + 1) % n == 0)
        a = np.arange(n)
        b = (a + 1) % n
        h = len(X) - 2
        cache[k] = np.vstack(
            (
                np.c_[i, j, j + n],
                np.c_[i, j + n, i + n],
                np.c_[a * 0 + h, b, a],
                np.c_[a * 0 + h + 1, a + h - n, b + h - n],
            )
        )
    return solid(X, cache[k])


def collar(P, R, dist):
    # Flared wood above the crotch, narrowing smoothly into the lateral.
    P = np.asarray(P)
    R = np.asarray(R)
    span = norm(P[1] - P[0])
    d = unit(P[1] - P[0])
    along = min(span * 0.34, dist)
    k = min(span * 0.8, along + R[0] * 1.85)
    pts = np.vstack((P[0], P[0] + d * along, P[0] + d * k, P[1:]))
    return pts, np.r_[R[0] * 1.27, R[0] * 1.21, R[0] * 0.99, R[1:]]


def ring(X, n):
    a = X.reshape(-1, n + 1, 3)[:, :n]
    p = a.mean(1)
    return p, norm(a - p[:, None]).mean(1)


def structure(data):
    pieces = []
    axes = []
    lows = []
    highs = []
    lastP = None
    parentPath = None
    lastMat = np.eye(3)
    from scipy.spatial.transform import Rotation

    def record(item):
        pieces.append(item)
        lo, hi = np.array(item.bounding_box()).reshape(2, 3)
        lows.append(lo)
        highs.append(hi)

    def limb(p, r, n, j, base=0, isTip=False, child=False):
        nonlocal lastP, lastMat, parentPath
        p = p.copy()
        if child and lastP is not None:
            p = (p - lastP) @ lastMat.T + lastP
        if species == 2 and child:
            # On Dẻ the start of a spray was placed at a spline control, not on the
            # sampled branch. Project it back to the parent centreline.
            a = parentPath[:-1]
            v = parentPath[1:] - a
            f = (((p[0] - a) * v).sum(1) / (v * v).sum(1)).clip(0, 1)
            q = a + v * f[:, None]
            p[0] = q[np.argmin(norm(q - p[0]))]
            if tree == 2:
                u = norm(v)
                s = np.r_[0, np.cumsum(u)]
                slot = j % (4 if tree == 0 else 6)
                m = np.argmin(norm(q - p[0]))
                dist = s[m] + u[m] * f[m]
                dist -= min(0.047, s[-1] * 0.144) * ((slot - 1) % 3)
                dist = np.clip(dist, 0.012, s[-1])
                p[0] = np.array([np.interp(dist, s, coord) for coord in parentPath.T])
        center = p[0]
        route = p
        if base:
            route, rr = collar(p, r, base)
        else:
            rr = r
        body = loft(route, rr, n, j)
        low = np.array(lows)
        high = np.array(highs)
        for trial in range(150):
            if species == 2 and tree == 2 and j == 762 and trial < 45:
                continue
            if trial in [45, 85, 125] and species == 2 and not child and n == 8:
                axis = deArms[j // (24 if tree == 0 else 36)]
                a = axis[:-1]
                v = axis[1:] - a
                f = (((center - a) * v).sum(1) / (v * v).sum(1)).clip(0, 1)
                q = a + v * f[:, None]
                i0 = np.argmin(norm(q - center))
                p[0] = q[i0] + unit(v[i0]) * (
                    [-0.125, 0.24, -0.31][[45, 85, 125].index(trial)]
                )
                r = r * 0.81
                center = p[0]
                route, rr = collar(p, r, base)
                body = loft(route, rr, n, j)
            mat = (
                np.eye(3)
                if trial == 0
                else Rotation.from_rotvec(
                    unit(
                        np.array(
                            [
                                cos(2.4 * trial + j),
                                sin(trial * 1.754),
                                sin(2.4 * trial + j),
                            ]
                        )
                    )
                    * min(1.47, 0.025 * trial**0.93)
                ).as_matrix()
            )
            item = body.transform(np.c_[mat, center - mat @ center])
            if not pieces:
                break
            lo, hi = np.array(item.bounding_box()).reshape(2, 3)
            patches = []
            for k in np.flatnonzero(((low < hi) & (high > lo)).all(axis=1)):
                patch = item ^ pieces[k]
                if not patch.is_empty():
                    patches.append(patch)
            if patches:
                link = union(patches)
                if len(link.decompose()) == 1 and link.genus() == 0:
                    break
        else:
            raise ValueError(("no parent", j, n, center))
        record(item)
        route = (route - center) @ mat.T + center
        assess(segs(route, rr))
        if isTip:
            axes.append(((p - center) @ mat.T + center, r))
        else:
            lastP, lastMat, parentPath = center, mat, (p - center) @ mat.T + center

    if species != 2:
        f = np.load(root / (label + ".npz"))
        for j, k in enumerate(f.files):
            q = f[k]
            p = q[:, :3]
            r = q[:, 3]
            n = int(q[0, 4])
            if n == 4:
                r = np.maximum(r, np.linspace(0.0053, 0.00255, len(r)))
                limb(p, r, 6, j, r[0] * 1.22, True, True)
            elif n == 7:
                r = np.maximum(r, np.linspace(0.0095, 0.0055, len(r)))
                limb(p, r, 8, j, r[0] * 1.3)
            else:
                limb(p, r, n, j)
    else:
        x, f = tri(data, "Trunk")
        x, rev = np.unique(x, axis=0, return_inverse=True)
        record(solid(x, rev[f]))
        deArms = []
        for kind, n in [("Boughs", 7), ("Twigs", 4)]:
            x, f = tri(data, kind)
            for j, idx in enumerate(split(f)):
                p, r = ring(x[idx], 3 if len(idx) == 8 else n)
                if len(idx) == 8:
                    r = np.array([0.0076, 0.0028])
                    limb(p, r, 6, j, 0.009, True, True)
                elif kind == "Twigs":
                    r = np.maximum(r, np.linspace(0.016, 0.008, len(r)))
                    limb(p, r, 8, j, r[0] * 1.33)
                else:
                    r = np.maximum(r, np.linspace(0.028, 0.013, len(r)))
                    limb(p, r, 10, j)
                    deArms.append(parentPath)
    log("backbone", len(pieces), len(axes))
    base = union(pieces)
    log("base components", len(base.decompose()), base.num_tri(), base.genus())
    return base, axes, pieces


def template(data, layer, lod):
    x, f = tri(data, layer)
    rods = split(f)
    main, _ = ring(x[rods[0]], 3 if lod else 4)
    arms = [i for i in rods[1:] if len(i) >= 20 and len(i) % 4 == 0 and len(i) != 8]
    # The largest ordinary blade has 18 vertices. Remaining long strips are wood.
    assert 3 <= len(arms) <= 9
    drop = np.hstack([rods[0], *arms])
    if lod:
        return drop
    r = np.linspace(0.00352, 0.00151, len(main))
    p = np.vstack((main[0], main[0] + unit(main[1] - main[0]) * 0.0058, main[1:]))
    r = np.r_[0.00441, 0.00398, r[1:]]
    parts = [loft(p, r, 6)]
    signals = [segs(p, r)]
    sites = []
    edits = {}
    for j, a in enumerate(arms):
        p, _ = ring(x[a], 3)
        t = j / (len(arms) - 1)
        rad = 0.00219 - 0.00079 * t
        r = np.linspace(rad, 0.000955, len(p))
        if j != len(arms) - 1:
            sites.append(
                (
                    p[0].copy(),
                    unit(p[1] - p[0]),
                    unit(main[np.argmin(norm(main - p[0])) + 1] - p[0]),
                )
            )
            p, r = collar(p, r, 0.00355 - 0.00155 * t)
        for it in range(36):
            angle = 0.105 * ((it + 1) // 2) * (-1 if it % 2 else 1)
            bent = (p - p[0]) @ yaw(angle).T + p[0]
            child = loft(bent, r, 5, j)
            if all((child ^ a).is_empty() for a in parts[1:]):
                break
        if it:
            edits[j] = (p[0], angle)
            p = bent
        parts.append(child)
        signals.append(segs(p, r))
    obj = union(parts).as_original().simplify(0.000112)
    assert len(obj.decompose()) == 1 and obj.genus() == 0
    return obj, np.vstack(signals), sites, edits


def evaluate(axis, t):
    p, r = axis
    d = norm(np.diff(p, axis=0))
    k = np.r_[0, np.cumsum(d)]
    i = min(len(p) - 2, np.searchsorted(k, t * k[-1]) - 1)
    u = (t * k[-1] - k[i]) / d[i]
    return (
        p[i] + (p[i + 1] - p[i]) * u,
        unit(p[i + 1] - p[i]),
        r[i] * (1 - u) + r[i + 1] * u,
    )


def yaw(a):
    c = cos(a)
    s = sin(a)
    return np.array([[c, 0.0, -s], [0.0, 1.0, 0.0], [s, 0.0, c]])


def place(data, axes, wood):
    g = data[0]
    nodes = [
        n for n in g["nodes"] if g["meshes"][n["mesh"]]["name"].startswith("Foliage")
    ]
    templates = [template(data, "Foliage" + str(k), 0) for k in range(10)]
    old = np.array([n["translation"] for n in nodes])
    # Distribute shoots across real internodes, with no duplicate origins.
    slots = [(j, t) for t in [0.66, 0.26, 0.87] for j in range(len(axes))]
    points = np.array([evaluate(axes[j], t)[0] for j, t in slots])
    from scipy.spatial.distance import cdist

    cost = cdist(old, points)
    cost[:, len(axes) :] += 0.044
    cost[:, 2 * len(axes) :] += 0.3
    _, assignment = linear_sum_assignment(cost)
    sites = []
    groups = []
    trans = {}
    scores = []

    # Verify the actual intersections, including knots which do not follow a capsule.
    def legal(obj):
        lo, hi = np.array(obj.bounding_box()).reshape(2, 3)
        patches = []
        for i in np.flatnonzero(
            ((low[: len(wood)] < hi) & (high[: len(wood)] > lo)).all(axis=1)
        ):
            patch = obj ^ wood[i]
            if not patch.is_empty():
                patches.append(patch)
        if not patches:
            return False
        joined = union(patches)
        return len(joined.decompose()) == 1 and joined.genus() == 0

    low = np.zeros((len(wood) + len(nodes) + 1, 3))
    high = low.copy()
    for i, obj in enumerate(wood):
        low[i], high[i] = np.array(obj.bounding_box()).reshape(2, 3)

    def plant(obj):
        low[len(wood)], high[len(wood)] = np.array(obj.bounding_box()).reshape(2, 3)
        wood.append(obj)
        groups.append(obj)

    if "CrownBud" in [m["name"] for m in g["meshes"]]:
        x, _ = tri(data, "CrownBud")
        P, R = ring(x[:341], 10)
        origin = P[0].copy()
        # Re-seat the isolated shoot on a real, exposed parent node.
        for j in np.argsort(norm(points - origin)):
            axis, u = slots[j]
            p, _, _ = evaluate(axes[axis], min(0.98, u + 0.09))
            branch = loft(P - origin + p, R, 10)
            if legal(branch):
                break
        else:
            raise ValueError("apex")
        plant(branch)
        assess(segs(P - origin + p, R))
        trans["CrownBud"] = p - origin

    for k, (node, index) in enumerate(zip(nodes, assignment)):
        j, t = slots[index]
        p, d, r = evaluate(axes[j], t)
        key = int(g["meshes"][node["mesh"]]["name"][7:])
        obj, S, knots, drop = templates[key]
        angle = -2 * atan2(node["rotation"][1], node["rotation"][3])
        scale = node["scale"][0]
        best = 1e9
        for attempt in range(960):
            if attempt >= 90 and not (attempt % 30):
                p, d, r = evaluate(
                    axes[j], np.clip(t + 0.32 * sin(attempt * 0.18), 0.084, 0.975)
                )
            a = angle + (
                0
                if attempt == 0
                else (-1 if attempt % 2 else 1) * (0.114 * ((attempt + 1) // 2))
            )
            scale = node["scale"][0] * (
                1 if attempt < 60 else 0.905 + 0.094 * cos(attempt * 1.23)
            )
            L = yaw(a) * scale
            step = unit(L @ S[0, 3:6])
            dot = step @ d
            seg = S.copy()
            seg[:, :6] = (S[:, :6].reshape(-1, 3) @ L.T + p).reshape(-1, 6)
            seg[:, 6:] *= scale
            score = (
                assess(seg, 0, p, 0.008) * 100 + max(0.0, abs(dot - 0.28) - 0.55) * 13
            )
            if score >= best:
                continue
            if score > 1e-9 and attempt < 50:
                continue
            candidate = obj.transform(np.c_[L, p])
            if not legal(candidate):
                continue
            best = score
            choice = (a, L, seg, dot, scale)
            if score < 1e-9 or attempt >= 50:
                break
        if best == 1e9:
            raise ValueError(("blocked", k, index))
        a, L, seg, dot, scale = choice
        assess(seg)
        plant(obj.transform(np.c_[L, p]))
        scores.append(best)
        trans[node["name"]] = (p, a, scale)
        sites.append((p, unit(seg[0, 3:6] - p), d))
        sites.extend(
            (p + L @ o, unit(L @ way), unit(L @ parent)) for o, way, parent in knots
        )
    log(
        "shoots",
        len(groups),
        "forks",
        len(sites),
        "fallbacks",
        sum(np.array(scores) > 0),
    )
    return (
        groups,
        trans,
        np.array(sites),
        {f"Foliage{k}": a[3] for k, a in enumerate(templates)},
    )


def build(data):
    grid.resetGrid()
    base, axes, wood = structure(data)
    if base.genus() != 0:
        a = 0
        b = len(wood)
        while b - a > 1:
            h = (a + b) // 2
            if union(wood[:h]).genus():
                b = h
            else:
                a = h
        raise ValueError(("loop", b - 1, wood[b - 1].bounding_box()))
    groups, trans, sites, drop = place(data, axes, wood)
    obj = union([base, *groups])
    log("union", obj.num_tri(), len(obj.decompose()), obj.genus())
    obj = obj.as_original().simplify(0.000108)
    x, f = arrays(obj)
    log("simplified", len(x), len(f), len(obj.decompose()))
    import pickle

    with (root / (label + ".cache")).open("wb") as file:
        pickle.dump((x, f, trans, sites, drop), file)
    return x, f, trans, sites, drop


if __name__ == "__main__":
    for label in sys.argv[1:]:
        start = time.monotonic()
        species, tree = divmod(names.index(label), 3)
        data = read(root / "base" / (label + ".glb"))
        build(data)
