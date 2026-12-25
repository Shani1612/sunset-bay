"""The flat view to look at a lamp in: along its own mean direction, and its outline there."""
import numpy as np, surf


def plane(q):
    v, n, t = q; a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); m = n[t].mean(1); w = np.linalg.norm(a, axis=1); D = (m * w[:, None]).sum(0) * [1, 1, 0]; D /= np.linalg.norm(D); U = np.array([-D[1], D[0], 0]); U = U if U[1] > 0 else -U; nx = {}
    for i, j in surf.boundary(t): nx.setdefault(i, []).append(j)
    best = []
    while nx:
        i0 = next(iter(nx)); L = [i0]; i = i0
        while i in nx:
            j = nx[i].pop()
            if not nx[i]: del nx[i]
            if j == i0: break
            L.append(j); i = j
        if len(L) > len(best): best = L
    p = v[best]; Q = np.column_stack([p @ U, p[:, 2]])
    from shapely.geometry import Polygon
    g = Polygon(Q).buffer(0); g = max(g.geoms, key=lambda z: z.area) if g.geom_type != 'Polygon' else g; Q = np.array(g.exterior.coords)[:-1]
    q = np.vstack([Q, Q[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = np.r_[True, np.diff(s) > 1e-9]; u = np.linspace(0, s[-1], 280, endpoint=False); return U, D, np.column_stack([np.interp(u, s[k], q[k][:, i]) for i in (0, 1)])
