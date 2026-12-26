"""The outer skin of a bus as one surface: s runs round the plan outline (0 at the middle of the nose, + to the left, the tail's
middle at the ends), v runs up the wall and over the roof's edge. Whatever sits in the skin (panels, panes, lamps) is a
polygon drawn as in the drawing's side, front or rear view, and laid on it.
Axes: x forward, y left, z up, metres, the origin on the ground midway between the first and the last axle."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'car')]
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, box as sbox
from shapely.ops import unary_union
import surf
from surf import sstep
from kit import Geo, tri2d, join


def bez(a, b, c, d, n):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d


class Skin:
    def __init__(s, xf, xr, w, zsill, ztop, front, rear, side, R=.14, rf=.30, cf=.10, rr=.12, cr=.03, tol=6., crown=.03, slope=0):
        """front, rear, side: (z, inset) points; cf, cr: how far the nose and tail bulge; rf, rr: their corners' radii; R: the roof edge's."""
        s.slope = slope      # (how far back a sloping front draws the flanks with it; 0: half a metre)
        s.W, s.xf, s.xr, s.R, s.zc, s.zs, s.crown, s.tol = w, xf, xr, R, ztop - R, zsill, crown, tol
        def end(x, c, r, sg):
            y = np.linspace(0, w - r, 60); P = np.column_stack([x - sg * c * (y / w) ** 2.2, y]); t = P[-1] - P[-2]; t /= np.linalg.norm(t); e = np.array([P[-1, 0] - sg * r, w])
            return np.vstack([P, bez(P[-1], P[-1] + t * r * .56, e + [sg * r * .56, 0], e, 60)[1:]])
        f = end(xf, cf, rf, 1); b = end(xr, cr, rr, -1); s.xa, s.xb = f[-1, 0], b[-1, 0]
        P = np.vstack([f, np.column_stack([np.linspace(s.xa, s.xb, 200)[1:-1], np.full(198, w)]), b[::-1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        s.P, s.d, s.S = P, d, d[-1]; s.nf, s.nb = len(f), len(b)
        g = lambda t: (np.array([q[0] for q in t], float), np.array([q[1] for q in t], float))
        z = np.linspace(zsill, s.zc, 160); s.tz = z; s.tab = {k: surf.fair(np.column_stack([z, np.interp(z, *g(t))]), .03, .01) if 0 else np.column_stack([z, s._soft(z, *g(t))]) for k, t in (('f', front), ('r', rear), ('s', side))}
        s.vmax = s.zc + R * np.radians(82)
        # where the surface has to be cut to follow its curves
        a = np.unwrap(np.arctan2(*np.gradient(P, axis=0).T[::-1])); cu = np.r_[0, np.cumsum(np.abs(np.diff(a)))]; n = max(2, int(np.degrees(cu[-1]) / tol)); q = np.interp(np.linspace(0, cu[-1], n + 1), cu + np.arange(len(cu)) * 1e-9, d); q = np.unique(np.round(np.r_[q, s.d[s.nf - 1], s.d[-s.nb]], 4)); s.sl = np.unique(np.r_[-q[::-1], q])
        cu = np.zeros(len(z))
        for k in 'frs': cu = np.maximum(cu, np.r_[0, np.cumsum(np.abs(np.diff(np.arctan(np.gradient(s.tab[k][:, 1], z)))))])
        n = int(np.degrees(cu[-1]) / tol); q = np.interp(np.linspace(0, cu[-1], n + 1), cu + np.arange(len(cu)) * 1e-9, z) if n else []; s.vl = np.unique(np.round(np.r_[q, s.zc + R * np.radians(np.linspace(0, 82, max(3, int(82 / tol / 1.6))))], 4))
    @staticmethod
    def _soft(z, a, b):
        from scipy.interpolate import PchipInterpolator as PI
        return PI(a, b)(np.clip(z, a[0], a[-1])) if len(a) > 1 else np.full(len(z), b[0])
    def ins(s, k, v): return np.interp(v, s.tab[k][:, 0], s.tab[k][:, 1])
    def _e(s, v): a = np.clip((v - s.zc) / s.R, 0, None); return s.R * (1 - np.cos(a)), np.where(v > s.zc, s.zc + s.R * np.sin(a), v)
    def _w(s, x):
        if s.slope: return np.clip((x - s.xa + s.slope) / s.slope, 0, 1), sstep(s.xb + .5, s.xb, x)
        return sstep(s.xa - .5, s.xa, x), sstep(s.xb + .5, s.xb, x)
    def at(s, u, v, off=0.):
        u, v = np.asarray(u, float), np.asarray(v, float); p = s._at(u, v)
        return p if np.all(off == 0) else p + s.normal(u, v) * np.reshape(off, (-1, 1) if np.ndim(off) else ())
    def _at(s, u, v):
        a = np.abs(u); x = np.interp(a, s.d, s.P[:, 0]); y = np.interp(a, s.d, s.P[:, 1]); e, z = s._e(v); f, r = s._w(x)
        return np.column_stack([x - f * (s.ins('f', v) + e) + r * (s.ins('r', v) + e), np.sign(u) * y * (1 - (s.ins('s', v) + e) / s.W), z])
    def normal(s, u, v):
        h = .004; a = s._at(u + h, v) - s._at(u - h, v); w = np.minimum(v + h, s.vmax); b = s._at(u, w) - s._at(u, w - 2 * h); n = np.cross(a, b); return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    # from the drawing's views to the surface
    def v_of(s, z): z = np.asarray(z, float); return np.where(z <= s.zc, z, s.zc + s.R * np.arcsin(np.clip((z - s.zc) / s.R, 0, np.sin(np.radians(82)))))
    def side(s, q, sg=1):
        q = np.asarray(q, float); v = s.v_of(q[:, 1]); e = s._e(v)[0]; x0 = q[:, 0].copy()
        for _ in range(60 if s.slope else 12): f, r = s._w(x0); x0 = np.clip(q[:, 0] + f * (s.ins('f', v) + e) - r * (s.ins('r', v) + e), s.P[-1, 0], s.P[0, 0])
        i = np.argsort(s.P[:, 0], kind='stable'); return np.column_stack([sg * np.interp(x0, s.P[i, 0], s.d[i]), v])
    def end(s, q, rear=False):
        q = np.asarray(q, float); v = s.v_of(q[:, 1]); e = s._e(v)[0]; y = np.abs(q[:, 0]) / (1 - (s.ins('s', v) + e) / s.W); n = s.nf if not rear else s.nb
        Y, D = (s.P[:n, 1], s.d[:n]) if not rear else (s.P[::-1][:n, 1], s.d[::-1][:n]); u = np.interp(y, Y, D) + np.maximum(y - s.W, 0) * (-1 if rear else 1); return np.column_stack([np.where(q[:, 0] < 0, -u, u), v])
    def view(s, k, q, step=.06):
        """A polygon of a view ('L', 'R': (x, z); 'F', 'B': (y, z)) as one on the surface; B is cut at the seam, so its u runs past the end."""
        q = dens(np.asarray(q, float), step)
        if k in 'LR': return Polygon(s.side(q, 1 if k == 'L' else -1)).buffer(0)
        p = s.end(q, k == 'B')
        if k == 'B': p[:, 0] = np.where(q[:, 0] < 0, 2 * s.S + p[:, 0], p[:, 0])
        return Polygon(p).buffer(0)
    # surfaces
    def mesh(s, Q, off=0., extra=()):
        """A polygon on the skin (or a list of them, cut along each other) as vertices, normals and triangles."""
        V, T, b = [], [], 0; L = Q if isinstance(Q, (list, tuple)) else [Q]
        sl = np.unique(np.r_[s.sl, s.sl[s.sl > 0], 2 * s.S - s.sl[s.sl >= 0], 2 * s.S + s.sl[s.sl <= 0]])
        for q in L:
            if q.is_empty: continue
            x0, y0, x1, y1 = q.bounds; sx = np.r_[x0 - 1, sl[(sl > x0 + .001) & (sl < x1 - .001)], x1 + 1]; sy = np.r_[y0 - 1, s.vl[(s.vl > y0 + .001) & (s.vl < y1 - .001)], y1 + 1]
            for i in range(len(sx) - 1):
                c = q.intersection(sbox(sx[i], y0 - 1, sx[i + 1], y1 + 1)) if len(sx) > 2 else q
                if c.is_empty: continue
                for j in range(len(sy) - 1):
                    e = c.intersection(sbox(sx[i] - 1, sy[j], sx[i + 1] + 1, sy[j + 1])) if len(sy) > 2 else c
                    for g in polys(e):
                        R = [np.array(g.exterior.coords)[:-1]] + [np.array(h.coords)[:-1] for h in g.interiors]; t = tri2d(R); p = np.vstack(R); V.append(p); T.append(t + b); b += len(p)
        if not V: return None
        p = np.vstack(V); v, i, inv = np.unique(np.round(p, 5), axis=0, return_index=True, return_inverse=True); t = inv.ravel()[np.vstack(T)]; p = p[i]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        u = np.where(p[:, 0] > s.S, p[:, 0] - 2 * s.S, p[:, 0]); n = s.normal(np.where(np.abs(np.abs(u) - s.S) < .005, np.sign(u) * (s.S - .005), u), p[:, 1]); return s._at(u, p[:, 1]) + n * off, n, t
    def panel(s, Q, t=.012, off=0., bev=.0022, gap=.003, back=False):
        """A panel of the skin with its rolled edge, a little smaller than its place."""
        q = Q.buffer(-gap - bev, join_style=2) if gap + bev else Q; m = s.mesh(q, off)
        if m is None: return Geo(np.zeros((0, 3)), np.zeros((0, 3), int))
        v, n, f = surf.rolled(*m, [(0, 0), (bev * .7, bev * .3), (bev, bev), (bev, t)]); g = Geo(v, f, n)
        if back: g = g + Geo(m[0] - m[1] * t, m[2][:, ::-1], -m[1])
        return g
    def sheet(s, Q, off=0., both=False):
        m = s.mesh(Q, off); g = Geo(m[0], m[2], m[1]); return g + Geo(m[0] - m[1] * .002, m[2][:, ::-1], -m[1]) if both else g
    def edge(s, Q, a, b, flip=False, shrink=0., D=None):
        """The wall along a polygon's outline from depth a to depth b (metres inward); shrink draws its far end together; D: a fixed way in."""
        out = []
        for g in polys(Q):
            for k, r in enumerate([g.exterior, *g.interiors]):
                p = dens(np.array(r.coords)[:-1], .08); ar = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)); p = p[::-1] if (ar < 0) == (k == 0) else p
                P0 = s.lift(p, -a); P1 = s.lift(p, -b) if D is None else P0 + np.array(D) * (b - a); c = P1.mean(0); P1 = c + (P1 - c) * (1 - shrink); n = len(p); i = np.arange(n); j = (i + 1) % n
                t = np.vstack([np.column_stack([i, i + n, j + n]), np.column_stack([i, j + n, j])]); out.append(Geo(np.vstack([P0, P1]), t[:, ::-1] if flip else t))
        return join(out)
    def lift(s, p, off=0.):
        p = np.asarray(p, float); u = np.where(p[:, 0] > s.S, p[:, 0] - 2 * s.S, p[:, 0]); return s.at(u, p[:, 1], off)
    def tub(s, Q, d, D, shrink=.12):
        """A sunk housing behind an opening: its walls and its floor."""
        out = []
        for g in polys(Q):
            p = dens(np.array(g.exterior.coords)[:-1], .03); P0 = s.lift(p, -.004); c0 = P0.mean(0); P1 = P0 + np.array(D, float) * d; D_ = np.array(D, float); k = (P1 - c0) @ D_; P1 = P1 + D_ * ((d - k) * .75)[:, None]; c = P1.mean(0); P1 = c + (P1 - c) * (1 - shrink); n = len(p); i = np.arange(n); j = (i + 1) % n
            t = np.vstack([np.column_stack([i, i + n, j + n]), np.column_stack([i, j + n, j])]); f = tri2d([p]) + n
            for a in (np.vstack([t, f]),):
                V = np.vstack([P0, P1]); m = V[a]; N = np.cross(m[:, 1] - m[:, 0], m[:, 2] - m[:, 0]); cen = (P0.mean(0) + P1.mean(0)) / 2; w = np.einsum('ij,ij->i', N, cen - m.mean(1)) < 0; a = a.copy(); a[w] = a[w][:, ::-1]; out.append(Geo(V, a))
        return join(out)
    def roof(s, x0=None, x1=None, zadd=0.):
        """The roof inside its rounded edge; between x0 and x1 only when given."""
        n = 90; u = np.r_[np.linspace(0, s.S, 2), s.sl[s.sl >= 0]]; u = np.unique(np.round(np.r_[u, np.linspace(s.d[s.nf], s.d[-s.nb - 1], 14)], 4)); e = s._at(u, np.full(len(u), s.vmax)); z0 = e[:, 2]; Y = e[:, 1]; K = np.linspace(1, 0, 6)
        V = np.concatenate([np.column_stack([e[:, 0], Y * k, z0 + s.crown * (1 - k * k)]) for k in K]); m = len(u); i, j = [q.ravel() for q in np.meshgrid(np.arange(5), np.arange(m - 1), indexing='ij')]; t = np.vstack([np.column_stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1]), np.column_stack([i * m + j, (i + 1) * m + j + 1, (i + 1) * m + j])])
        c = V[t]; N = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); t = np.where((N[:, 2] < 0)[:, None], t[:, ::-1], t); g = Geo(V, t); return g + g.flip()


def polys(q):
    if q.is_empty: return []
    if q.geom_type == 'Polygon': return [q] if q.area > 1e-7 else []
    return [g for h in getattr(q, 'geoms', []) for g in polys(h)]


def dens(q, step):
    out = []
    for a, b in zip(q, np.roll(q, -1, 0)): n = max(1, int(np.ceil(np.hypot(*(b - a)) / step))); out.append(a + (b - a) * np.arange(n)[:, None] / n)
    return np.vstack(out)


def rr(x0, z0, x1, z1, r=.03, n=4):
    """A rectangle with rounded corners; r may be four radii from the lower left one, counter-clockwise."""
    R = [r] * 4 if np.ndim(r) == 0 else r; out = []
    for (cx, cz, a), q in zip(((x0, z0, 180), (x1, z0, 270), (x1, z1, 0), (x0, z1, 90)), R):
        sx = 1 if cx == x0 else -1; sz = 1 if cz == z0 else -1
        if q <= 0: out.append([[cx, cz]]); continue
        t = np.radians(np.linspace(a, a + 90, n + 1)); out.append(np.column_stack([cx + sx * q + q * np.cos(t), cz + sz * q + q * np.sin(t)]))
    return np.vstack(out)


def curve(pts, *_, it=2):
    """An open line with its corners rounded off (the ends stay)."""
    p = np.asarray(pts, float)
    for _i in range(it): a, b = p[:-1], p[1:]; q = np.empty((2 * len(a), p.shape[1])); q[0::2] = a * .75 + b * .25; q[1::2] = a * .25 + b * .75; p = np.vstack([p[:1], q[1:-1], p[-1:]])
    return p
