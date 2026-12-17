from graft import *
import pickle, pymeshlab as ml


def quality(X, F):
    ms = ml.MeshSet()
    ms.add_mesh(ml.Mesh(X, F))
    ms.compute_selection_by_self_intersections_per_face()
    return ms.current_mesh().face_selection_array()


def smooth(X, F):
    X = X.astype("f4").astype(float)
    origin = X.copy()
    a = F.ravel()
    b = F[:, [1, 2, 0]].ravel()
    lengths = norm(X[a] - X[b])
    scale = np.full(len(X), 100.0)
    np.minimum.at(scale, a, lengths)
    # Fair the union seam without rounding off the taper of the twig.
    weight = 1.0 / np.maximum(lengths, 0.000025)
    C = csr_matrix((weight, (a, b)), shape=(len(X), len(X)))
    total = C.sum(axis=1).A
    for factor in [0.48, 0.42, 0.27, -0.29, 0.23]:
        delta = C @ X / total - X
        X += (
            factor
            * delta
            * np.minimum(1.0, 0.52 * scale / np.maximum(norm(delta), 1e-15))[:, None]
        )
    for j in range(24):
        X = X.astype("f4").astype(float)
        overlap = quality(X, F)
        if not overlap.any():
            break
        ix = np.unique(F[overlap])
        X[ix] = origin[ix]
    # Fair small folds caused by quantizing a narrow crotch to float32.
    for k in range(36):
        if not overlap.any():
            break
        ix = np.unique(F[overlap])
        X[ix] += 0.42 * (C[ix] @ X / total[ix] - X[ix])
        X = X.astype("f4").astype(float)
        overlap = quality(X, F)
        print("local fairing", k, overlap.sum(), flush=True)
    assert not overlap.any(), ("intersections", overlap.sum())
    return X


def test(X, F):
    a = F.ravel()
    b = F[:, [1, 2, 0]].ravel()
    adj = csr_matrix((np.ones_like(a), (a, b)), shape=(len(X), len(X)))
    assert (adj != adj.T).nnz == 0 and adj.max() == 1
    assert connected_components(adj, directed=False)[0] == 1
    assert len(F) == 2 * len(X) - 4
    assert solid(X, F).genus() == 0 and np.all(igl.is_vertex_manifold(F))
    U, V, W = X[F].transpose(1, 0, 2)
    assert norm(np.cross(V - U, W - U)).min() > 1.0e-16


def normals(X, F):
    corners = X[F]
    A, B, C = corners.transpose(1, 0, 2)
    normal = unit(np.cross(B - A, C - A))
    out = np.zeros_like(X)
    for i in range(3):
        a = unit(corners[:, (i + 1) % 3] - corners[:, i])
        b = unit(corners[:, (i - 1) % 3] - corners[:, i])
        angle = np.arccos((a * b).sum(1).clip(-1, 1))
        np.add.at(out, F[:, i], normal * angle[:, None])
    return unit(out)


if __name__ == "__main__":
    for label in sys.argv[1:]:
        start = time.monotonic()
        X, F, _, sites, _ = pickle.load(open(root / (label + ".cache"), "rb"))
        assert len(F) == 2 * len(X) - 4
        for lod in (0, 1):
            dest = root / (label + str(lod) + ".npz")
            if dest.exists():
                continue
            target = (15500 if not lod else 6800) + len(sites) * (49 if not lod else 28)
            X, F, _, _ = igl.qslim(X, F, target, True)
            print(
                label,
                lod,
                "simplified",
                len(F),
                round(time.monotonic() - start, 2),
                flush=True,
            )
            x = smooth(X, F)
            test(x, F)
            N = normals(x, F)
            np.savez(dest, X=x, F=F, N=N)
            print(
                label, lod, "verified", round(time.monotonic() - start, 2), flush=True
            )
