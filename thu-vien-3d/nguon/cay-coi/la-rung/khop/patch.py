import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix
from finish import quality, normals, test, norm, unit
import igl


def region(X, F, origin, radius):
    dist = np.sum((X - origin) ** 2, 1)
    mask = dist < radius**2
    ids = np.flatnonzero(mask[F].any(1))
    f = F[ids]
    v, i = np.unique(f.ravel(), return_inverse=True)
    n, components = connected_components(igl.adjacency_matrix(i.reshape(-1, 3)))
    return ids[components[i.reshape(-1, 3)[:, 0]] == components[dist[v].argmin()]]


def fine(X, F, N, groups):
    # Split shared edges in the full trunk mesh, including the transition faces.
    marked = np.unique(np.concatenate(groups))
    take = np.zeros(len(X), bool)
    take[marked] = True
    vid = np.flatnonzero(take)
    q = np.flatnonzero(take[F].sum(1) >= 2)
    mids = {}
    points = []
    offset = []
    faces = []

    def edge(i, j):
        if not (take[i] and take[j]):
            return -1
        k = (min(i, j), max(i, j))
        if k not in mids:
            mids[k] = len(X) + len(points)
            a, b = X[i], X[j]
            m = (a + b) * 0.5
            v = N[i] * ((b - a) @ N[i]) + N[j] * ((a - b) @ N[j])
            v = -0.112 * v
            points.append(m)
            offset.append(v * min(1.0, 0.00052 / max(norm(v), 1e-10)))
        return mids[k]

    for a, b, c in F[q]:
        u, v, w = edge(a, b), edge(b, c), edge(c, a)
        if min(u, v, w) >= 0:
            faces.extend([(a, u, w), (u, b, v), (w, v, c), (u, v, w)])
        elif u >= 0:
            faces.extend([(a, u, c), (u, b, c)])
        elif v >= 0:
            faces.extend([(b, v, a), (v, c, a)])
        else:
            faces.extend([(c, w, b), (w, a, b)])
    f = np.vstack((np.delete(F, q, axis=0), faces)).astype(np.int32)
    x = np.vstack((X, points))
    trial = x.copy()
    trial[len(X) :] += np.asarray(offset)
    area = np.unique(np.asarray(faces))
    for it in range(5):
        a = np.asarray(faces).ravel()
        b = np.asarray(faces)[:, [1, 2, 0]].ravel()
        dist = norm(trial[a] - trial[b])
        step = np.full(len(trial), 1.0e3)
        np.minimum.at(step, a, dist)
        C = csr_matrix(
            (1.0 / np.maximum(dist, 0.00001), (a, b)), shape=(len(x), len(x))
        )
        move = np.r_[vid, np.arange(len(X), len(x))]
        delta = C[move] @ trial / np.maximum(C[move].sum(1).A, 1.0e-9) - trial[move]
        trial[move] += (
            [0.39, 0.34, -0.32, 0.26, -0.15][it]
            * delta
            * np.minimum(1.0, 0.43 * step[move] / np.maximum(norm(delta), 1e-12))[
                :, None
            ]
        )
    for i in range(10):
        trial = trial.astype("f4").astype(float)
        bad = quality(trial, f)
        if not bad.any():
            break
        ids = np.unique(f[bad])
        trial[ids] = x[ids]
    assert not bad.any()
    return trial, f, normals(trial, f)


def refine(X, F, N, sites, trans, select, lod):
    roots = cKDTree(np.array([v[0] for n, v in trans.items() if n != "CrownBud"]))
    knots = select(sites[roots.query(sites[:, 0])[0] < 0.00001])
    for i in range(1 if lod else 2):
        groups = [
            np.unique(F[region(X, F, k[:3], 0.066 if i == 0 else 0.043)]) for k in knots
        ]
        X, F, N = fine(X, F, N, groups)
    test(X, F)
    flags = np.zeros(len(F), bool)
    segments = []
    t = 0
    for k in knots:
        ix = region(X, F, k[:3], 0.137)
        assert not flags[ix].any() and len(ix) > 30
        flags[ix] = True
        segments.append(F[ix])
        k.extend([t, 3 * len(ix)])
        t += 3 * len(ix)
    return X, np.vstack([*segments, F[~flags]]), N, knots
