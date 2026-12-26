"""Smooth surfaces for car bodies: fair curves, implicit solids, meshing with exact normals, and cutting a
mesh along curves into panels with real gaps and rolled edges."""
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from skimage.measure import marching_cubes


def fair(pts, sigma=0.08, step=0.004):
    """A fair 1D curve: the control polygon smoothed by a gaussian (sigma in metres)."""
    p = np.array(sorted(pts), float)
    pad = 6 * sigma
    x = np.arange(p[0, 0] - pad - 1.0, p[-1, 0] + pad + 1.0, step)
    y = np.interp(x, p[:, 0], p[:, 1])
    s0 = (p[1, 1] - p[0, 1]) / (p[1, 0] - p[0, 0]); s1 = (p[-1, 1] - p[-2, 1]) / (p[-1, 0] - p[-2, 0])
    y = np.where(x < p[0, 0], p[0, 1] + s0 * (x - p[0, 0]), y)
    y = np.where(x > p[-1, 0], p[-1, 1] + s1 * (x - p[-1, 0]), y)
    y = gaussian_filter1d(y, sigma / step, mode='nearest')
    cs = CubicSpline(x, y)
    lo, hi = x[0], x[-1]
    return lambda t: cs(np.clip(t, lo, hi))


def smax(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.maximum(a, b) + h * h * h * k / 6


def smin(a, b, k):
    return -smax(-a, -b, k)


def sabs(t, e):
    return np.sqrt(t * t + e * e) - e


def sstep(a, b, t):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def grad(F, P, h=0.0008):
    g = np.empty_like(P)
    for i in range(3):
        d = np.zeros(3); d[i] = h
        g[:, i] = (F(P + d) - F(P - d)) / (2 * h)
    return g


def normals(F, P, h=0.0008):
    g = grad(F, P, h)
    return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)


def project(F, P, it=4):
    P = P.copy()
    for _ in range(it):
        g = grad(F, P)
        step = (F(P) / np.maximum((g * g).sum(1), 1e-4))[:, None] * g
        l = np.linalg.norm(step, axis=1, keepdims=True)
        P -= step * np.minimum(1, 0.01 / np.maximum(l, 1e-9))
    return P


def _chunks(F, P, n=200000):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        return np.concatenate(list(ex.map(F, [P[i:i + n] for i in range(0, len(P), n)])))


def mesh(F, lo, hi, h, it=4, band=2.0):
    # a coarse grid first; the fine one is evaluated only near the surface
    from scipy.ndimage import zoom
    q = 4
    nc = [int(np.ceil((b - a) / (h * q))) + 1 for a, b in zip(lo, hi)]
    ax = [a + np.arange((n - 1) * q + 1) * h for a, n in zip(lo, nc)]
    G = np.stack(np.meshgrid(*[a[::q] for a in ax], indexing='ij'), -1).reshape(-1, 3)
    co = _chunks(F, G).reshape(nc).astype(np.float32)
    vol = zoom(co, [len(a) / n for a, n in zip(ax, nc)], order=1, grid_mode=False)
    near = np.argwhere(np.abs(vol) < band * h * q)
    P = np.column_stack([ax[i][near[:, i]] for i in range(3)])
    vol[near[:, 0], near[:, 1], near[:, 2]] = _chunks(F, P)
    v, t, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h))
    v = v + np.array([a[0] for a in ax])
    v = project(F, v, it) if it else v
    # outward winding
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]
    s = np.random.default_rng(0).choice(len(t), min(2000, len(t)), replace=False)
    fn = np.cross(b - a, c - a)[s]
    if (fn * grad(F, ((a + b + c) / 3)[s])).sum() < 0:
        t = t[:, ::-1]
    return v, t.astype(np.int64)


def weld(v, t, *tags, eps=1e-6):
    q = np.round(v / eps).astype(np.int64)
    _, idx, inv = np.unique(q, axis=0, return_index=True, return_inverse=True)
    t = inv.ravel()[t]
    ok = (t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])
    return (v[idx], t[ok]) + tuple(g[ok] for g in tags)


def split(v, t, tag, phi, where=None):
    """Split the triangles where phi (per vertex) crosses zero; tag follows. Returns v, t, tag, side(+1/-1 per tri)."""
    s = phi > 0
    st = s[t]
    mix = st.any(1) & ~st.all(1)
    if where is not None:
        mix &= where
    side = np.where(phi[t].mean(1) > 0, 1, -1)
    if not mix.any():
        return v, t, tag, side
    T = t[mix]; S = st[mix]; G = tag[mix]
    # rotate so that vertex 0 is the lone one
    lone = np.where(S.sum(1) == 1, np.argmax(S, 1), np.argmin(S, 1))
    r = np.arange(len(T))
    a, b, c = T[r, lone], T[r, (lone + 1) % 3], T[r, (lone + 2) % 3]
    E = np.concatenate([np.column_stack([a, b]), np.column_stack([a, c])])
    Es = np.sort(E, 1)
    U, inv = np.unique(Es, axis=0, return_inverse=True); inv = inv.ravel()
    f0, f1 = phi[U[:, 0]], phi[U[:, 1]]
    w = (f0 / (f0 - f1))[:, None]
    nv = v[U[:, 0]] * (1 - w) + v[U[:, 1]] * w
    ab = inv[:len(T)] + len(v); ac = inv[len(T):] + len(v)
    t1 = np.column_stack([a, ab, ac]); t2 = np.column_stack([ab, b, c]); t3 = np.column_stack([ab, c, ac])
    la = np.where(phi[a] > 0, 1, -1)
    t = np.concatenate([t[~mix], t1, t2, t3])
    tag = np.concatenate([tag[~mix], G, G, G])
    side = np.concatenate([side[~mix], la, -la, -la])
    return np.vstack([v, nv]), t, tag, side


def compact(v, t):
    u, inv = np.unique(t, return_inverse=True)
    return v[u], inv.reshape(t.shape), u


def boundary(t):
    """Directed boundary edges (as the triangles wind them)."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    k = np.sort(e, 1)
    _, inv, cnt = np.unique(k, axis=0, return_inverse=True, return_counts=True)
    return e[cnt[inv.ravel()] == 1]


def rolled(v, n, t, rings, skip=None):
    """Add rolled edges along a panel's boundary: rings = [(out, in), ...] in metres from the cut edge
    (outward in the surface, inward along the normal). skip(P)->bool leaves out edges (the mirror plane)."""
    e = boundary(t)
    if skip is not None and len(e):
        e = e[~skip(v[e].mean(1))]
    if not len(e):
        return v, n, t
    d = v[e[:, 1]] - v[e[:, 0]]
    L = np.linalg.norm(d, axis=1, keepdims=True); d = d / np.maximum(L, 1e-9)
    out = np.zeros_like(v)
    o = np.cross(d, (n[e[:, 0]] + n[e[:, 1]]) / 2)
    o *= np.minimum(L, 0.004)                    # (slivers count little)
    np.add.at(out, e[:, 0], o); np.add.at(out, e[:, 1], o)
    b = np.unique(e)
    if skip is not None:                         # a boundary that ends on the mirror plane stays on it
        on = np.abs(v[b][:, 1]) < 1e-5
        out[b[on], 1] = 0
    # smooth the outward direction along the edge
    for _ in range(3):
        a = out.copy(); np.add.at(a, e[:, 0], out[e[:, 1]]); np.add.at(a, e[:, 1], out[e[:, 0]]); out = a
        out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-12)
    idx = np.full(len(v), -1); idx[b] = np.arange(len(b))
    V, N, T = [v], [n], [t]
    prev = np.arange(len(v)); base = len(v)
    pv = (0.0, 0.0)
    for (o_, i_) in rings:
        nv = v[b] + out[b] * o_ - n[b] * i_
        do, di = o_ - pv[0], i_ - pv[1]
        m = np.hypot(do, di) or 1
        nn = n[b] * (do / m) + out[b] * (di / m)
        cur = np.full(len(v), -1); cur[b] = base + np.arange(len(b))
        T += [np.column_stack([prev[e[:, 1]], prev[e[:, 0]], cur[e[:, 0]]]), np.column_stack([prev[e[:, 1]], cur[e[:, 0]], cur[e[:, 1]]])]
        V.append(nv); N.append(nn); prev = cur; base += len(b); pv = (o_, i_)
    return np.vstack(V), np.vstack(N), np.vstack(T)


# ---------------------------------------------------------------- closed outlines
def outline(pts, r=0.03, n=10, mirror=False):
    """A closed polygon with rounded corners. pts: (u, v) or (u, v, radius)."""
    P = [(p[0], p[1], p[2] if len(p) > 2 else r) for p in pts]
    if mirror:
        P = P + [(-p[0], p[1], p[2]) for p in P[::-1]]
    out = []
    m = len(P)
    for i in range(m):
        a, b, c = (np.array(P[(i + k) % m][:2], float) for k in (-1, 0, 1))
        rr = P[i][2]
        da, dc = a - b, c - b
        la, lc = np.linalg.norm(da), np.linalg.norm(dc)
        da /= la; dc /= lc
        cosw = np.clip(da @ dc, -1, 1); half = np.arccos(cosw) / 2
        tl = min(rr / max(np.tan(half), 1e-4), 0.48 * la, 0.48 * lc)
        if tl < 1e-5 or half > np.pi / 2 - 0.01:
            out.append(b); continue
        for s in np.linspace(0, 1, n):
            out.append(b + da * tl * (1 - s) ** 2 + dc * tl * s ** 2)
    return np.array(out)


def poly_sd(Q, U):
    """Signed distance of the points U (n,2) to the closed polygon Q: negative inside."""
    A = Q; B = np.roll(Q, -1, 0); D = B - A; L2 = np.maximum((D * D).sum(1), 1e-12)
    out = np.empty(len(U))
    for i in range(0, len(U), 20000):
        p = U[i:i + 20000, None, :]
        w = p - A
        s = np.clip((w * D).sum(2) / L2, 0, 1)[..., None]
        d = np.sqrt(((w - D * s) ** 2).sum(2)).min(1)
        up = (A[:, 1] > p[..., 1]) != (B[:, 1] > p[..., 1])
        xc = A[:, 0] + (p[..., 1] - A[:, 1]) * D[:, 0] / np.where(D[:, 1] == 0, 1e-12, D[:, 1])
        ins = ((up & (p[..., 0] < xc)).sum(1) % 2) == 1
        out[i:i + 20000] = np.where(ins, -d, d)
    return out


def cast(F, O, D, far=3.0, n=400):
    """The first surface point along each ray O + t D (outside to inside)."""
    O = np.atleast_2d(O).astype(float); D = np.broadcast_to(D, O.shape)
    ts = np.linspace(0, far, n)
    t0 = np.zeros(len(O)); t1 = np.full(len(O), np.nan); prev = F(O)
    for a, b in zip(ts[:-1], ts[1:]):
        f = F(O + D * b)
        hit = np.isnan(t1) & (f <= 0)
        t0[hit] = a; t1[hit] = b
        if not np.isnan(t1).any():
            break
    miss = np.isnan(t1); t1[miss] = far
    for _ in range(30):
        m = (t0 + t1) / 2; f = F(O + D * m[:, None])
        t1 = np.where(f <= 0, m, t1); t0 = np.where(f <= 0, t0, m)
    return O + D * t1[:, None], miss
