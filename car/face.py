"""The face of a car: what fills the openings of its front and lies on its bumper, drawn in the front view (y out from the middle, z up, metres; both halves
at once) and laid on the skin. A piece is a plate with rounded edges: a bar, a frame, a net. <car>/face.py lists the pieces; coach.py and body.py build them."""
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, MultiPolygon, box as box_
from shapely.ops import unary_union
from shapely.affinity import scale
import surf
from kit import Geo


def sym(p): return unary_union([p, scale(p, -1, 1, origin=(0, 0))])
def poly(*pts, r=0.):
    """A closed outline (the half with y >= 0; one that touches the middle is joined to its other half), its corners rounded by r."""
    p = sym(Polygon(pts)); return round_(p, r) if r else p
def round_(p, r): return p.buffer(-r, 8).buffer(2 * r, 8).buffer(-r, 8)
def cell(L):
    """The openings as cut (coach.polys)."""
    return sym(unary_union([Polygon(q).buffer(0) for q in L]))
def line(*pts, w=.01, cap='flat', join='mitre', taper=None):
    """A strip along a line; taper: its widths at the points."""
    if taper:
        P = np.array(pts, float); W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(taper)), taper) / 2; d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); return sym(Polygon(np.vstack([P + n * W[:, None], (P - n * W[:, None])[::-1]])).buffer(0))
    return sym(LineString(pts).buffer(w / 2, cap_style=cap, join_style=join, mitre_limit=2.5))
def curve(pts, n=40):
    """A smooth line through points."""
    from scipy.interpolate import PchipInterpolator
    P = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, s[-1], n); return [tuple(q) for q in np.column_stack([PchipInterpolator(s, P[:, i])(u) for i in (0, 1)])]
def frame(p, a, b=0.):
    """What lies between b and a inside an outline."""
    return p.buffer(-b, join_style='mitre').difference(p.buffer(-a, join_style='mitre'))
def rows(p, step, h, z0=None, bow=0.):
    """Bars right across an outline; bow: how much lower they are 0.5 m out."""
    a, b, c, d = p.bounds; y = np.linspace(a, c, 41); z = np.arange(b + step * .5 if z0 is None else z0, d + bow + .05, step); f = lambda k: k - bow * (y / .5) ** 2; return MultiPolygon([g for k in z for g in parts(Polygon(np.vstack([np.column_stack([y, f(k - h / 2)]), np.column_stack([y, f(k + h / 2)])[::-1]])).intersection(p))])
def cols(p, step, w, lean=0.):
    """Upright bars; lean: how far each leans out per metre of its height and its distance from the middle."""
    a, b, c, d = p.bounds; n = int(c / step); m = (b + d) / 2; k = [step * (i + .5) for i in range(n + 1)]; return MultiPolygon([g for y in k for s in (1, -1) for g in parts(Polygon([(s * (y - w / 2 + lean * y * (b - m)), b), (s * (y + w / 2 + lean * y * (b - m)), b), (s * (y + w / 2 + lean * y * (d - m)), d), (s * (y - w / 2 + lean * y * (d - m)), d)]).buffer(0).intersection(p))])
def net(p, sx, sz, w, shape='hex'):
    """The web between holes set in staggered rows (hex, diamond) or a plain grid (box): sx, sz the pitch."""
    a, b, c, d = p.bounds; H = []; z0 = (b + d) / 2
    for j in range(-int((d - b) / sz) - 1, int((d - b) / sz) + 2):
        for i in range(-int((c - a) / sx) - 1, int((c - a) / sx) + 2):
            x, z = i * sx + (.5 * sx * (j % 2) if shape != 'box' else .5 * sx), z0 + j * sz
            if shape == 'box': q = box_(x - sx / 2 + w / 2, z - sz / 2 + w / 2, x + sx / 2 - w / 2, z + sz / 2 - w / 2)
            elif shape == 'diamond': q = Polygon([(x - sx / 2, z), (x, z - sz), (x + sx / 2, z), (x, z + sz)]).buffer(-w / 2, join_style='mitre')
            else: k = sz / 3; q = Polygon([(x, z - 2 * k), (x + sx / 2, z - k), (x + sx / 2, z + k), (x, z + 2 * k), (x - sx / 2, z + k), (x - sx / 2, z - k)]).buffer(-w / 2, join_style='mitre')
            if q.intersects(p): H.append(q)
    return MultiPolygon(parts(p.difference(unary_union(H))))
def parts(p): return [q for q in (p.geoms if hasattr(p, 'geoms') else [p]) if q.geom_type == 'Polygon' and q.area > 4e-6]


def bigs(g, k=.04):
    """A sheet without its crumbs: loose bits smaller than k of its whole area."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    r = []
    for v, t, n_ in g.p:
        if len(t): w = np.unique(np.round(v, 5), axis=0, return_inverse=True)[1].ravel()[t]; n = w.max() + 1; c = connected_components(coo_matrix((np.ones(2 * len(w)), (np.r_[w[:, 0], w[:, 1]], np.r_[w[:, 1], w[:, 2]])), (n, n)), directed=False)[1][w[:, 0]]; a = np.linalg.norm(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]), axis=1); s = np.bincount(c, a); t = t[(s > k * s.sum())[c]]
        r.append((v, t, n_))
    return Geo.of(r)


def plate(p, cast, b=0., th=.012, r=.0018, rd=None, slant=0., h=.012, steps=2, low=None):
    """An outline laid on the skin, b behind it (less than 0: before it), th deep, edges rounded by r (rd deep). slant: how much further back its lower edge is,
    per metre of height, measured in each piece on its own (louvres). low: below this height it hangs straight down instead of following the skin under the car."""
    from scipy.spatial import Delaunay
    rd = r if rd is None else rd; V, T = [], []; n0 = 0
    def tri(P, q):
        try: t = Delaunay(P, qhull_options='QJ Qbb').simplices
        except Exception: return np.zeros((0, 3), int)
        c = P[t].mean(1); d1, d2 = P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]; ar = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; return np.where(ar[:, None] < 0, t[:, ::-1], t)[(np.abs(ar) > 1e-9) & shapely.contains_xy(q.buffer(1e-6), c[:, 0], c[:, 1])]
    for q in parts(p):
        G = [q.buffer(-r * (1 - np.cos(k)), join_style='mitre') if k else q for k in np.linspace(0, np.pi / 2, steps + 1)]; R = []          # the rounded edge: a ring of points a step, each band filled on its own
        for g, k in zip(G, np.linspace(0, np.pi / 2, steps + 1)):
            c = [np.array(e.segmentize(h * .6).coords)[:-1] for g_ in parts(g) for e in [g_.exterior, *g_.interiors]]
            if not c: break
            c = np.vstack(c); _, u = np.unique(np.round(c, 6), axis=0, return_index=True); R.append((c[np.sort(u)], b + rd * (1 - np.sin(k)), g))
        P, Z, F = [], [], []; k0 = 0
        for i, (c, z, g) in enumerate(R):
            if i + 1 < len(R): F.append(tri(np.vstack([c, R[i + 1][0]]), g.difference(R[i + 1][2])) + k0)
            else:
                e = g.buffer(-h * .45); m = np.zeros((0, 2))
                if not e.is_empty: x0, z0, x1, z1 = q.bounds; X, Y = np.meshgrid(np.arange(x0, x1, h), np.arange(z0, z1, h)); m = np.column_stack([X.ravel(), Y.ravel()]); m = m[shapely.contains_xy(e, m[:, 0], m[:, 1])]
                c = np.vstack([c, m]); F.append(tri(c, g) + k0)
            P.append(c); Z.append(np.full(len(c), z)); k0 += len(c)
        P, Z, t = np.vstack(P), np.concatenate(Z), np.vstack(F); z1 = q.bounds[3]
        if not len(t): continue
        v = cast(P if low is None else np.column_stack([P[:, 0], np.maximum(P[:, 1], low)])); v[:, 2] = P[:, 1]; v[:, 0] -= Z + slant * (z1 - P[:, 1]); e = surf.boundary(t); k = len(v); w = v.copy(); w[:, 0] = v[:, 0] - np.maximum(th - (Z - b), .001); V.append(np.vstack([v, w])); T.append(np.vstack([t, np.column_stack([e[:, 1], e[:, 0], e[:, 0] + k]), np.column_stack([e[:, 1], e[:, 0] + k, e[:, 1] + k])]) + n0); n0 += 2 * k
    return Geo(np.vstack(V), np.vstack(T))
