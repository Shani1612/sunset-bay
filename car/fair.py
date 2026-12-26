"""The skin's normals without the drawing's waves. The hull goes through lines read off a drawing: each is right to a millimetre, but half a millimetre over
ten centimetres already bends what the paint mirrors. The normals are evened out over the surface (heat flow along it), and only where it bends little:
an edge, a crease, an arch's lip (more than KEEP degrees a centimetre) stays as it is. The shape itself, so the outline and every check of it, does not move.
Fair(F, lo, hi, file, key)(P) -> normals at P. tools/test/car_zebra.js shows them."""
import os, pickle, numpy as np
from scipy import sparse
from scipy.spatial import cKDTree
import surf
from surf import _chunks
H, REACH, KEEP = .010, .080, 2.6                         # the net; how far the evening reaches, m; degrees a centimetre


def raw(F, P, d=.0012):
    g = np.column_stack([_chunks(F, P + e, 40000) - _chunks(F, P - e, 40000) for e in np.eye(3) * d]); return unit(g)
def unit(g): return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


class Fair:
    def __init__(s, F, lo, hi, file, key, reach=REACH, keep=KEEP):
        s.F = F; key = repr((key, H, reach, keep, 5))
        if os.path.exists(file):
            k, s.v, s.d = pickle.load(open(file, 'rb'))
            if k == key: s.t = cKDTree(s.v); return
        v, t = surf.mesh(F, (lo[0], -.22, lo[2]), hi, H, 2); n0 = raw(F, v, .003); ok = np.isfinite(n0).all(1); e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.unique(np.sort(e, 1), axis=0); e = e[ok[e].all(1)]
        L = np.maximum(np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1), H * .4)
        def flow(n, m, k):                               # k rounds of the heat flow, each point towards its neighbours (weights m)
            i, j = e.T; A = sparse.coo_matrix((np.r_[m, m], (np.r_[i, j], np.r_[j, i])), (len(v),) * 2).tocsr(); D = np.asarray(A.sum(1)).ravel(); top = max(D.max(), 1e-9)
            for _ in range(k): n = unit(n + .9 * (A @ n - D[:, None] * n) / top)
            return n
        bend = lambda n: np.degrees(np.arccos(np.clip((n[e[:, 0]] * n[e[:, 1]]).sum(1), -1, 1))) / (L * 100)
        g = flow(n0, np.ones(len(e)), 6)                 # (how much it really bends, the finest grain aside)
        for k in range(3):
            b = bend(g); w = 1 / (1 + (b / keep) ** 4); n = flow(n0, w, int(1.3 * (reach / H) ** 2)); g = flow(n, np.ones(len(e)), 2)
        s.v, s.d = v[ok], (n - n0)[ok]; s.t = cKDTree(s.v); os.makedirs(os.path.dirname(file), exist_ok=True); pickle.dump((key, s.v, s.d), open(file, 'wb'))
        a = np.degrees(np.linalg.norm(s.d, axis=1)); print('normals evened out: mean %.2f degrees, 95%% under %.1f' % (a.mean(), np.percentile(a, 95)))
    def __call__(s, P):
        P = np.atleast_2d(P); n = raw(s.F, P, .003); Q = P * [1, 1, 1]; m = Q[:, 1] < -.10; Q[m, 1] *= -1; q, i = s.t.query(Q, k=10, distance_upper_bound=.03, workers=-1)
        g = np.where(np.isfinite(q), np.exp(-(np.minimum(q, 1) / .008) ** 2), 0); d = np.vstack([s.d, [0, 0, 0]])[np.minimum(i, len(s.d))]; d = (d * g[..., None]).sum(1) / np.maximum(g.sum(1), 1e-3)[:, None]; d[m, 1] *= -1; return unit(n + d)
