"""The outer surface of a car from its drawing. The side view's silhouette is the start: a body as wide as it likes with that outline; then it is bent
away from the middle by three sheets (N: how far the nose draws back at (y, z); T: the tail; R: how far the roof, windscreen and bonnet fall at (x, y))
and cut by a fourth (Y: the flank's half width at (x, z)). Every sheet is the smoothest one through the lines that two views of the drawing have in
common, and is then corrected until the body's outline from the front, the back and above is the drawn one.
F(P) < 0 inside, about a distance."""
import os, json, pickle, hashlib, importlib.util, numpy as np
from scipy import sparse, ndimage as nd
from scipy.sparse.linalg import splu
import surf
from surf import smax, smin, sstep, poly_sd
from spec import CAR
import sheet as SH, blueprint_lines as BL
HERE = os.path.dirname(os.path.abspath(__file__)); M = SH.names(CAR); D = os.path.join(HERE, CAR); CACHE = os.path.join(HERE, '.cache', CAR)
LEN, WID, HIGH, WB = M.SIZE; XF, XR = WB / 2, -WB / 2


# ---------------------------------------------------------------- the drawing in metres
def drawing():
    """{view: dict(body, cells {name: polygon}, lines {number: points})}, straight from the sheet (it is not in the repository), or from blueprint_lines.json."""
    f = os.path.join(HERE, '.cache', 'blueprints', CAR + '.svg'); J = os.path.join(D, 'blueprint_lines.json')
    if not os.path.exists(f): j = json.load(open(J)); return {v: dict(body=np.array(q['outline']), cells={n: [np.array(z) for z in p] for n, p in q['cells'].items()}, lines={int(k): np.array(z) for k, z in q['lines'].items()}) for v, q in j['views'].items()}, j['wheel']
    from shapely.ops import unary_union; from shapely.geometry import Point, Polygon, box
    R = BL.load(f); V = SH.views(R); a, b, r = SH.wheels(R, V['side']); m = WB / (b[0] - a[0]); mid = (a[0] + b[0]) / 2; G = {v: SH.faces(R, V[k]) for v, k in M.VIEW.items()}; zero = (a[1] + b[1]) / 2 + r; U = {}
    clean = lambda p: max(p.geoms, key=lambda q: q.area) if p.geom_type != 'Polygon' else p
    for v, g in G.items():
        no = M.FACES[v].get('not_body', []); p = unary_union([q.buffer(.02) for i, q in enumerate(g) if i not in no] + [g[i].buffer(.02).intersection(box(-1e6, -1e6, 1e6, zero - z_ / m)) for i, z_ in getattr(M, 'BODY', {}).get(v, [])]); 
        if v == 'side':                                 # without the wheels: straight across under them
            w = [Point(*c).buffer(r * 1.02, 64) for c in (a, b)]; q = p.difference(unary_union(w)); q = clean(q); y = np.array(q.exterior.coords); cut = []
            for c in (a, b): s = y[np.abs(np.hypot(*(y - c).T) - r * 1.02) < .3]; e0, e1 = s[s[:, 0] < c[0]], s[s[:, 0] > c[0]]; i0, i1 = e0[e0[:, 1].argmax()], e1[e1[:, 1].argmax()]; cut.append(Polygon([(i0[0], c[1] - r), (i0[0] - 1, i0[1] - .05), (i0[0], i0[1]), (i1[0], i1[1]), (i1[0] + 1, i1[1] - .05), (i1[0], c[1] - r)]))
            p = unary_union([q] + [k_.buffer(.1) for k_ in cut]).buffer(1).buffer(-1)
        if v in getattr(M, 'CUT', {}): g_ = p.bounds; p = p.intersection(box(g_[0], g_[1], g_[2], g_[1] + (HIGH - M.CUT[v]) / m))            # a face that runs on into the wheels, cut at the car's floor
        if v == 'side' and v in getattr(M, 'CLOSE', {}): g_ = p.bounds; p = p.union(p.intersection(box(g_[0], g_[1], g_[2], g_[1] + M.CLOSE[v] / m)).convex_hull)            # the roof's line over the feet of its rails
        elif v in getattr(M, 'CLOSE', {}): u_ = M.CLOSE[v] / m; g_ = p.bounds; p = p.union(p.buffer(u_).buffer(-u_).intersection(box(g_[0], g_[1], g_[2], g_[1] + getattr(M, 'CLOSE_TO', .22) * (g_[3] - g_[1]))))
        U[v] = clean(clean(p).buffer(-.02))
    B = {v: np.array(U[v].exterior.coords)[:-1] for v in U}; s = B['side']; kz = HIGH / ((zero - s[:, 1].min()) * m); k = (LEN - WB) / ((np.ptp(s[:, 0]) - (b[0] - a[0])) * m); t = B['top']; ky = WID / (np.ptp(t[:, 1]) * m); y0 = (t[:, 1].min() + t[:, 1].max()) / 2; off = mid + (t[:, 0].max() - s[:, 0].max() + t[:, 0].min() - s[:, 0].min()) / 2
    X = lambda u, q: (lambda e: np.where(np.abs(e) > WB / 2, np.sign(e) * (WB / 2 + (np.abs(e) - WB / 2) * k), e))((u - q) * m); T = dict(side=lambda q: np.column_stack([X(q[:, 0], mid), (zero - q[:, 1]) * m * kz]), top=lambda q: np.column_stack([X(q[:, 0], off), (y0 - q[:, 1]) * m * ky]))
    for v in ('front', 'rear'): q = B[v]; c = (q[:, 0].min() + q[:, 0].max()) / 2; ze = np.vstack([np.array(p.exterior.coords) for p in G[v]])[:, 1].max(); kk = WID / (np.ptp(q[:, 0]) * m); top = q[:, 1].min(); kh = HIGH / ((ze - top) * m); T[v] = lambda q, c=c, ze=ze, kk=kk, kh=kh: np.column_stack([(q[:, 0] - c) * m * kk, (ze - q[:, 1]) * m * kh])
    O = {}
    for v in M.VIEW:
        cells = {}
        for n, ids in M.FACES[v].items():
            if n == 'not_body': continue
            p = unary_union([G[v][i].buffer(.03) for i in ids]).buffer(-.03); cells[n] = [T[v](np.array(q.exterior.coords)[:-1]) for q in (p.geoms if p.geom_type != 'Polygon' else [p]) if q.area > .5]
            for i, bb in getattr(M, 'PART', {}).get((v, n), []): p = unary_union([Polygon(z).buffer(.0006) for z in cells[n]] + [Polygon(T[v](np.array(G[v][i].exterior.coords)[:-1])).buffer(0).intersection(box(*bb) if np.ndim(bb) == 1 else Polygon(bb)).buffer(.0006)]).buffer(-.0006); cells[n] = [np.array(q.exterior.coords)[:-1] for q in (p.geoms if p.geom_type != 'Polygon' else [p]) if q.area > 1e-5]            # a piece of a cell the drawing doesn't divide
            if (v, n) in getattr(M, 'CLIP', {}):
                b = M.CLIP[(v, n)]; bx = box(*b) if v == 'side' else unary_union([box(*b), box(-b[2], b[1], -b[0], b[3])] if v != 'top' else [box(*b), box(b[0], -b[3], b[2], -b[1])]); w = [Polygon(z).buffer(0).intersection(bx) for z in cells[n]]; cells[n] = [np.array(k_.exterior.coords)[:-1] for q in w for k_ in (q.geoms if q.geom_type != 'Polygon' else [q]) if k_.geom_type == 'Polygon' and k_.area > 1e-5]
        ln = sorted({l for q in getattr(M, 'PAIRS', []) for w, l in ((q[0], q[1]), (q[2], q[3])) if w == v and l is not None} | ({q[0] for q in getattr(M, 'CREASE', [])} if v == 'side' else set()) | set(getattr(M, 'KEEP', {}).get(v, [])))
        full = unary_union([q.buffer(.03) for i, q in enumerate(G[v]) if i not in getattr(M, 'IGNORE', {}).get(v, [])]).buffer(-.03); g_ = full.bounds; full = full.union(full.buffer(.05 / m).buffer(-.05 / m).intersection(box(g_[0], g_[1], g_[2], g_[1] + .22 * (g_[3] - g_[1])))) if v in getattr(M, 'CLOSE', {}) and v != 'side' else full; full = [T[v](np.array(q.exterior.coords)[:-1]) for q in (full.geoms if full.geom_type != 'Polygon' else [full]) if q.area > 2]            # everything drawn, wheels and mirrors too: for the comparison
        O[v] = dict(full=full, body=T[v](B[v]), cells=cells, lines={i: T[v](R[i]) for i in ln})
    print('stretched: overhangs %.2f%%, height %.2f%%, width %.2f%%; wheel %.4f' % ((k - 1) * 100, (kz - 1) * 100, (ky - 1) * 100, r * m * kz)); w = float(r * m * kz); rd = lambda p, e=.0004: BL.simplify(p, e)
    json.dump(dict(size=dict(length=LEN, width=WID, height=HIGH, wheelbase=WB), wheel=round(w, 4), views={v: dict(outline=rd(np.vstack([q['body'], q['body'][:1]])), full=[rd(np.vstack([z, z[:1]])) for z in q['full']], cells={n: [rd(np.vstack([z, z[:1]])) for z in p] for n, p in q['cells'].items()}, lines={str(i): rd(z) for i, z in q['lines'].items()}) for v, q in O.items()}), open(J, 'w'), separators=(',', ':')); return O, w


# ---------------------------------------------------------------- the smoothest sheet through points
class Sheet:
    def __init__(s, lo, hi, h=.0125): s.lo = np.array(lo, float); s.h = h; s.n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; s.rows = []; s.v = np.zeros(s.n)
    def add(s, uv, val, w=1., spread=True):
        uv = np.atleast_2d(uv); g = (uv - s.lo) / s.h; ok = ((g >= 0) & (g <= s.n - 1.001)).all(1); s.rows.append((g[ok], np.broadcast_to(val, len(uv))[ok].astype(float), np.broadcast_to(w, len(uv))[ok].astype(float)))
    def solve(s, bend=1., mirror=None, slope=0.):
        """Least squares: the points, and the second differences (bending) all over; mirror: the axis that is symmetrical about its first row."""
        nx, ny = s.n; I = lambda i, j: i * ny + j; r, c, d, b = [], [], [], []; k = 0; i, j = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij')
        def eq(cols, co, w, rhs=0.):
            nonlocal k; n = len(cols[0]); w = np.broadcast_to(w, n)
            for q, e in zip(cols, co): r.append(np.arange(n) + k); c.append(q); d.append(np.broadcast_to(e, n) * w)
            b.append(np.broadcast_to(rhs, n) * w); k += n
        m = i[1:-1].ravel(), j[1:-1].ravel(); eq([I(m[0] - 1, m[1]), I(*m), I(m[0] + 1, m[1])], [1, -2, 1], bend); m = i[:, 1:-1].ravel(), j[:, 1:-1].ravel(); eq([I(m[0], m[1] - 1), I(*m), I(m[0], m[1] + 1)], [1, -2, 1], bend)
        m = i[:-1, :-1].ravel(), j[:-1, :-1].ravel(); eq([I(*m), I(m[0] + 1, m[1]), I(m[0], m[1] + 1), I(m[0] + 1, m[1] + 1)], [1, -1, -1, 1], bend * 1.414)
        if mirror == 0: q = np.arange(ny); eq([I(0 * q, q), I(0 * q + 1, q)], [1, -1], bend * 40)
        if mirror == 1: q = np.arange(nx); eq([I(q, 0 * q), I(q, 0 * q + 1)], [1, -1], bend * 40)
        for g, v, w in s.rows:
            f = np.floor(g).astype(int); t = g - f; a, e = f.T; x, y = t.T; eq([I(a, e), I(a + 1, e), I(a, e + 1), I(a + 1, e + 1)], [(1 - x) * (1 - y), x * (1 - y), (1 - x) * y, x * y], w, v)
        A = sparse.csr_matrix((np.concatenate(d), (np.concatenate(r), np.concatenate(c))), (k, nx * ny)); s.v = splu((A.T @ A + sparse.eye(nx * ny) * 1e-9).tocsc()).solve(A.T @ np.concatenate(b)).reshape(nx, ny); return s
    def done(s):
        s.c = nd.spline_filter(np.pad(s.v, 4, mode='reflect', reflect_type='odd'), 3); return s
    def __call__(s, u, v): return nd.map_coordinates(s.c, [np.clip((u - s.lo[0]) / s.h, 0, s.n[0] - 1) + 4, np.clip((v - s.lo[1]) / s.h, 0, s.n[1] - 1) + 4], order=3, prefilter=False)
    def axis(s, i): return s.lo[i] + np.arange(s.n[i]) * s.h


def dense(q, st=.006, closed=False):
    q = np.vstack([q, q[:1]]) if closed else q; d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = np.r_[True, np.diff(d) > 1e-9]; u = np.linspace(0, d[-1], max(int(d[-1] / st), 2) + 1); return np.column_stack([np.interp(u, d[k], q[k, i]) for i in (0, 1)])


def span(polys, ax, u):
    """Where a set of closed outlines (or open lines) crosses the lines `coordinate ax = u`: the least and the greatest of the other coordinate (nan: not at all)."""
    lo, hi = np.full(len(u), np.inf), np.full(len(u), -np.inf)
    for q, cl in polys:
        a = q; b = np.roll(q, -1, 0) if cl else np.vstack([q[1:], q[-1:]])
        for i in range(len(u)):
            m = (a[:, ax] - u[i]) * (b[:, ax] - u[i]) <= 0; m &= a[:, ax] != b[:, ax]
            if m.any(): z = a[m, 1 - ax] + (b[m, 1 - ax] - a[m, 1 - ax]) * (u[i] - a[m, ax]) / (b[m, ax] - a[m, ax]); lo[i] = min(lo[i], z.min()); hi[i] = max(hi[i], z.max())
    bad = ~np.isfinite(lo); lo[bad] = np.nan; hi[bad] = np.nan; return lo, hi


AXN = dict(side='xz', top='xy', front='yz', rear='yz')


def half(polys, v):
    """One side's part of cells drawn on either side, with y taken positive."""
    if 'y' not in AXN[v]: return polys
    k = AXN[v].index('y'); r = []
    for q, cl in polys:
        if q[:, k].mean() < -.05: q = q * [1 if i != k else -1 for i in (0, 1)]
        r.append((q, cl))
    return r


def grid_sd(Q, G, n, h):
    """The signed distance to an outline on a grid: exact beside the line, from the nearest point of it further off."""
    from scipy.spatial import cKDTree; from skimage.draw import polygon2mask
    d = cKDTree(dense(Q, .001, True)).query(G, workers=-1)[0]; ins = polygon2mask(tuple(n), (Q - G[0]) / h).ravel(); v = np.where(ins, -d, d); m = d < 2 * h; v[m] = poly_sd(Q, G[m]); return v.reshape(n)


def smooth_nose(q):
    """The side view's nose without the hollows of grille and bumper seams: those are cut into the skin (face.py), not pressed into it all the way across."""
    from shapely.geometry import Polygon, box; from shapely.ops import unary_union
    p = Polygon(q).buffer(0); x1 = q[:, 0].max(); r = getattr(M, 'NOSE', .55); z = q[q[:, 0] > x1 - .10][:, 1]; f = p.buffer(r, 64).buffer(-r, 64).intersection(box(x1 - getattr(M, 'NOSE_IN', .16), z.min() - .01, x1 + .1, getattr(M, 'NOSE_TOP', z.max() + .06)))
    g = unary_union([p, f.buffer(1e-5)]); g = max(g.geoms, key=lambda k: k.area) if g.geom_type != 'Polygon' else g; return np.array(g.exterior.coords)[:-1]


def flat_tail(q):
    """The side view's tail with the profile lines.py gives (TAIL: x, z from below upwards): what the drawing shows of the back door's middle only (a handle's bar, a hollow for the plate) would run right across."""
    if not hasattr(M, 'TAIL'): return q
    from shapely.geometry import Polygon, box; from shapely.ops import unary_union
    t = np.array(M.TAIL, float); x0, xm = q[:, 0].min() - .1, t[:, 0].max() + .20; p = Polygon(q).buffer(0).difference(box(x0, t[0, 1], xm, t[-1, 1])); p = unary_union([p, Polygon([*map(tuple, t), (xm + .001, t[-1, 1]), (xm + .001, t[0, 1])]).buffer(1e-5)]); p = max(p.geoms, key=lambda k: k.area) if p.geom_type != 'Polygon' else p; return np.array(p.exterior.coords)[:-1]


class Curve:
    def __init__(s, u, v): m = np.isfinite(v); s.u, s.v = u[m], v[m]
    def __call__(s, x): return np.interp(x, s.u, s.v)


class Hull:
    def __init__(s):
        s.d, s.wheel = drawing(); d = s.d; s.side = s_ = flat_tail(smooth_nose(d['side']['body'])); xs = np.linspace(s_[:, 0].min() + .001, s_[:, 0].max() - .001, 500); s.x0, s.x1 = s_[:, 0].min(), s_[:, 0].max()
        lo, hi = span([(s_, 1)], 0, xs); s.top_, s.under = Curve(xs, hi), Curve(xs, lo); k = xs > s.x1 - .09; s.under.v = np.where(k, np.minimum(s.under.v, np.interp(s.x1 - .09, xs, s.under.v)), s.under.v); zs = np.linspace(s_[:, 1].min() + .001, s_[:, 1].max() - .001, 500); a, b = span([(s_, 1)], 1, zs); s.nose, s.tail = Curve(zs, b), Curve(zs, a)
        t = d['top']['body']; a, b = span([(t, 1)], 0, xs); w = (b - a) / 2; k = s.notch('top', 0, xs); w[k] = np.nan; s.wide = Curve(xs, w); ys = np.linspace(0, WID / 2 - .0005, 400); a, b = span([(np.vstack([t]), 1)], 1, ys); a2, b2 = span([(t * [1, -1], 1)], 1, ys); s.tnose, s.ttail = Curve(ys, (b + b2) / 2), Curve(ys, (a + a2) / 2)
        def ends(v): q = d[v]['body']; a, b = span([(q, 1)], 1, zs); w = (b - a) / 2; w[s.notch(v, 1, zs)] = np.nan; return w
        fw, rw = ends('front'), ends('rear'); g = np.fmax(fw, rw); s.fw = Curve(zs, g if not hasattr(M, 'WIDTH') else np.where(np.isfinite(g) & ((zs < M.WIDTH[0][0] - .012) | (zs > M.WIDTH[-1][0] + .012)), g, np.where((zs >= M.WIDTH[0][0]) & (zs <= M.WIDTH[-1][0]), np.interp(zs, *np.transpose(M.WIDTH)), np.nan))); q = d['front']['body']; a, b = span([(q, 1)], 0, ys); a2, b2 = span([(q * [-1, 1], 1)], 0, ys); s.ftop = Curve(ys, (b + b2) / 2); s.zwide = zs[np.nanargmax(np.round(g, 3))]
        # a signed distance for the side view on a 3 mm grid, its corners eased a little
        h = s.gh = .003; s.gl = np.array([s.x0 - .20, s_[:, 1].min() - .15]); n = np.ceil((np.array([s.x1 + .20, s_[:, 1].max() + .30]) - s.gl) / h).astype(int) + 1; G = np.stack(np.meshgrid(s.gl[0] + np.arange(n[0]) * h, s.gl[1] + np.arange(n[1]) * h, indexing='ij'), -1).reshape(-1, 2); v = grid_sd(dense(s_, .004, True), G, n, h); s.sd = nd.spline_filter(nd.gaussian_filter(v, 1.6), 3); from shapely.geometry import Polygon; fill = Polygon(s_).buffer(.0).buffer(M.FILL if hasattr(M, 'FILL') else .30, 32).buffer(-(M.FILL if hasattr(M, 'FILL') else .30), 32); f = np.array(fill.exterior.coords)[:-1]; s.full = f; vf = grid_sd(dense(f, .004, True), G, n, h); z_ = s.gl[1] + np.arange(n[1]) * h; x_ = s.gl[0] + np.arange(n[0]) * h; low = sstep(*getattr(M, 'FILLZ', (HIGH * .74, HIGH * .62)), z_)[None] * sstep(.5, .9, np.abs(x_))[:, None]; vf = v + (vf - v) * low; s.sf = nd.spline_filter(nd.gaussian_filter(vf, 3.0), 3); gx, gz = np.gradient(nd.gaussian_filter(v, 5), h); s.gx, s.gz = [np.clip(q, -1, 1) for q in (gx, gz)]
        s.arches(); s.fit()
    def arches(s):
        """The wheel openings: circles through their drawn edges."""
        s.arch = []
        for n, x in (('arch_f', XF), ('arch_r', XR)):
            q = np.vstack([dense(z, .01, True) for z in s.d['side']['cells'][n]]); e = np.hypot(q[:, 0] - x, q[:, 1] - s.wheel); q = q[(e > s.wheel * 1.05) & (q[:, 1] > s.wheel * .9)]; A = np.column_stack([2 * q, np.ones(len(q))]); c = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0]; r = float(np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)); top = float(c[1]) + r; r = min(r, s.wheel + getattr(M, 'GAP', .038)); s.arch.append((x, s.wheel, r)); print('drawn %.0f mm over the tyre, built %.0f' % ((top - 2 * s.wheel) * 1000, (r - s.wheel) * 1000))
        print('arches', np.round(s.arch, 3).tolist())
    def wheelwell(s, P, d=0.):
        """< 0 in the wheel houses."""
        return np.minimum.reduce([np.maximum(np.hypot(P[:, 0] - x, P[:, 2] - z) - r - d, WID / 2 - .27 - np.abs(P[:, 1])) for x, z, r in s.arch])
    def body(s, P, wells=True):
        f = s.F(P); return smax(f, -s.wheelwell(P), .006) if wells else f
    def notch(s, v, ax, u):
        """Where the mirrors hide the body's edge."""
        m = s.d[v]['cells'].get('mirror'); return np.zeros(len(u), bool) if not m else (u > min(q[:, ax].min() for q in m) - .03) & (u < max(q[:, ax].max() for q in m) + .03)
    def cell(s, v, n): return half([(q, 1) for q in s.d[v]['cells'][n]], v)
    def line(s, v, i): q = s.d[v]['lines'][i]; r = [(q, 0)]; return r if v == 'side' else [(np.column_stack([q[:, 0], np.abs(q[:, 1])]) if v == 'top' else np.column_stack([np.abs(q[:, 0]), q[:, 1]]), 0)]
    def pair(s, A, va, B, vb, step=.012, edge=None, within=None):
        """Points in space: what two views of one thing say together. The two share a coordinate; at each value of it the upper edge of one goes with the inner (or the hinder) edge of the other."""
        c = (set(AXN[va]) & set(AXN[vb])).pop(); ia, ib = AXN[va].index(c), AXN[vb].index(c); oa, ob = AXN[va][1 - ia], AXN[vb][1 - ib]; al = np.vstack([q for q, _ in A]); bl = np.vstack([q for q, _ in B]); u0, u1 = max(al[:, ia].min(), bl[:, ib].min()), min(al[:, ia].max(), bl[:, ib].max())
        if u1 - u0 < .01: return np.zeros((0, 3))
        u = np.linspace(u0 + .0005, u1 - .0005, max(int((u1 - u0) / step), 3)); a0, a1 = span(A, ia, u); b0, b1 = span(B, ib, u); r = []; front = (al if oa == 'x' else bl if ob == 'x' else np.zeros((1, 2)))[:, 0].mean() > 0
        same = {('z', 'y'): False, ('y', 'z'): False, ('x', 'y'): not front, ('y', 'x'): not front, ('z', 'x'): not front, ('x', 'z'): not front}[(oa, ob)]            # higher goes with further in; at the front further out goes with further back and higher with further back, at the tail the other way
        for a, b in [(a0, b0 if same else b1), (a1, b1 if same else b0)][slice(None) if edge is None else slice(edge, edge + 1)]: p = np.zeros((len(u), 3)); p[:, 'xyz'.index(c)] = u; p[:, 'xyz'.index(oa)] = a; p[:, 'xyz'.index(ob)] = b; r.append(p[np.isfinite(p).all(1)])
        r = np.vstack(r); return r if within is None else r[(r >= np.array(within[0])).all(1) & (r <= np.array(within[1])).all(1)]
    def fit(s):
        W = WID / 2; H = HIGH; P = {k: [] for k in 'NTRY'}; s.curves = []; s.outer = []; o = getattr(M, 'HULL', {})
        for n, va, vb, on, *z in M.CELLS: p = s.pair(s.cell(va, n), va, s.cell(vb, n), vb, **(z[0] if z else {})); s.curves.append((n, p)); [P[k].append(p) for k in on]
        for va, i, vb, j, on, *z in M.PAIRS: p = s.pair(s.line(va, i), va, s.line(vb, j), vb, **{a: b for a, b in (z[0] if z else {}).items() if a != 'out'}); z and 'out' in z[0] and s.outer.append((p, z[0]['out'])); s.curves.append(('%s %d' % (va, i), p)); [P[k].append(p) for k in on]
        P = {k: np.vstack(v) if v else np.zeros((0, 3)) for k, v in P.items()}; s.P = P
        # the ends: how far each point lies behind the outline's front at its height
        s.zn = o.get('zn', (float(s.top_(s.x1 - .30)) + .16, .14)); hd = np.vstack([q for q, _ in s.cell('top', 'hood')])[:, 0].min(); s.xn = o.get('xn', (hd - .18, max(hd + .42, s.x1 - .34))); s.zt = o.get('zt', (HIGH - .12, .10)); z = np.linspace(.12, H - .02, 100); ends = []
        for k, prof, plan, sg in (('N', s.nose, s.tnose, 1), ('T', s.tail, s.ttail, -1)):
            E = Sheet((0, .05), (W + .06, H + .02)); x_ = np.array([prof(q) for q in z]); edge = x_.max() if sg > 0 else x_.min(); zz = z[np.abs(x_ - edge) < .03]; y = np.linspace(0, W - .004, 70); dr = np.abs(plan(y) - edge); E.add(np.column_stack([0 * z, z]), 0, .3)
            for q in z[::4]: E.add(np.column_stack([y, 0 * y + q]), np.minimum(dr, .5), .02)
            for q in np.linspace(zz.min(), zz.max(), 5): E.add(np.column_stack([y, 0 * y + q]), np.minimum(dr, .6), .6 * (dr < .35))
            p = P[k]
            if len(p): v = (prof(p[:, 2]) - p[:, 0]) * sg; m = (v > -.02) & (v < .75); g_ = np.ones(len(v)) if sg < 0 else sstep(*s.xn, p[:, 0]); m &= g_ > .3; v = v / np.maximum(g_, .3); E.add(p[m][:, 1:], v[m], g_[m] * 1.2 / (1 + (v[m] / .25) ** 2))
            E.solve(getattr(M, 'STIFF', 6.) * .45, 0); E.v = np.maximum(E.v - E.v[:1], -.004); s.corner(E, plan, edge, zz); k == 'T' and s.plan(E); E.done(); setattr(s, k, E); ends.append((k, prof, plan, sg, E)); s.zends = getattr(s, 'zends', ()) + (float(zz.mean()),)
        # the flank
        Y = s.Y = Sheet((s.x0 - .05, .05), (s.x1 + .05, H + .06)); x = np.linspace(s.x0 + .02, s.x1 - .02, 260); w = s.wide(x); f = s.fw; zw = s.zwide; full = (x > XR - .15) & (x < XF + .15)
        for q in np.linspace(zw - .05, zw + .05, 4): Y.add(np.column_stack([x, 0 * x + q]), w, .5)
        for q in np.arange(.14, H - .03, .04): Y.add(np.column_stack([x, 0 * x + q]), w - (W - f(q)) * 1.0, .02 + (.10 if q < zw else 0) * full)
        for q, o_ in s.outer: Y.add(q[:, [0, 2]], q[:, 1] + o_, .4)
        p = P['Y']; Y.add(p[:, [0, 2]], p[:, 1], getattr(M, 'TRUST', .35)); Y.solve(getattr(M, 'STIFF', 6.))
        for it in range(4):                             # the outlines from the front and from above, exactly
            Z = Y.axis(1); X_ = Y.axis(0); in_ = (X_ > s.x0 + .03) & (X_ < s.x1 - .03); ins = np.array([[(s.under(a) - .01 < b < s.top_(a) - .0) for b in Z] for a in X_]) if it == 0 else ins; v = np.where(ins, Y.v, -9); dz = f(np.clip(Z, .15, H - .015 if not hasattr(M, 'TOP') else H - M.TOP - .008)) - v.max(0); dz = dz if not hasattr(M, 'CABIN') else dz + (v.max(0) - v[(X_ < M.CABIN[0]) & (X_ > M.CABIN[1])].max(0)) * sstep(*M.CABIN[2:], Z); dz[(Z < .16) | (Z > H - getattr(M, 'TOP', .06))] = 0; dz = np.where(np.abs(dz) > .2, 0, dz); Y.v += nd.gaussian_filter1d(dz, 1.0)[None]
            v = np.where(ins, Y.v, -9); k = np.abs(Z - zw); dx = s.wide(X_) - v.max(1);
            if hasattr(M, 'WRAP'): zc = zw + (s.zends[0] - zw) * sstep(s.x1 - M.WRAP, s.x1 - M.WRAP * .4, X_) + (s.zends[1] - zw) * sstep(s.x0 + M.WRAP, s.x0 + M.WRAP * .4, X_); k = np.abs(Z[None] - zc[:, None]); dx = s.wide(X_) - np.where(k < .10, v, -9).max(1)      # towards the ends it is the bumper that is widest from above
            else: k = k[None]
            dx[~in_ | (np.abs(dx) > .2)] = 0; g = np.exp(-(np.maximum(k - .12, 0) / .16) ** 2); Y.v += nd.gaussian_filter1d(dx, 1.0)[:, None] * g
        if hasattr(M, 'HOLD'): Z = Y.axis(1); g_ = f(np.clip(Z, .15, H - .015)); v = np.where(ins, Y.v, -9); v = v[(X_ < M.CABIN[0]) & (X_ > M.CABIN[1])] if hasattr(M, 'HOLD_UP') else v; dz = np.clip(g_ + (0 if hasattr(M, 'HOLD_UP') else .004) - v.max(0), -9, M.HOLD_UP[0] * sstep(*M.HOLD_UP[1:], Z) if hasattr(M, 'HOLD_UP') else 0); dz[(Z > H - .06) | (dz < -.2)] = 0; dz = nd.gaussian_filter1d(dz, 2.6) * sstep(M.HOLD - .06, M.HOLD + .02, Z); Y.v += dz[None] * sstep(-.14, -.02, nd.gaussian_filter1d(Y.v, 3, axis=0) - g_[None])
        if hasattr(M, 'CABIN_UP'): Z = Y.axis(1); X_ = Y.axis(0); a, z0, z1 = M.CABIN_UP; v = np.where(ins, Y.v, -9)[(X_ < M.CABIN[0]) & (X_ > M.CABIN[1])]; dz = np.clip(f(np.clip(Z, .15, H - .015)) - v.max(0), 0, a * sstep(z0, z1, Z)); dz[Z > H - .06] = 0; Y.v += nd.gaussian_filter1d(dz, 7)[None] * (sstep(M.CABIN[0] + .15, M.CABIN[0] - .15, X_) * sstep(M.CABIN[1] - .15, M.CABIN[1] + .15, X_))[:, None]          # only the cabin let out to the width the front view gives it
        for x0, x1, gx, gz in getattr(M, 'CALM', ()): Y.v += (nd.gaussian_filter(Y.v, (gx, gz), mode='nearest') - Y.v) * sstep(x0, x1, Y.axis(0))[:, None]          # without waves, from x0 (none) to x1 (all) and beyond
        Y.done(); s.relief()
        # the roof, windscreen and bonnet: what is left to fall after the ends' bend
        R = s.R = Sheet((s.x0 - .05, 0), (s.x1 + .05, W + .05)); R.add(np.column_stack([x, 0 * x]), 0, .5); y = np.linspace(0, W - .02, 60); zr = np.array([s.ftop(q) for q in y]); xr = xs_ = np.linspace(s.x0, s.x1, 400); xm = xr[np.argmax(s.top_(xr))]; ed = y[np.abs(np.gradient(zr, y)) < getattr(M, 'CROWN', .6)]; ed = ed.max() if len(ed) else .5; ed = min(ed, y[np.argmax(np.abs(np.gradient(zr, y)) >= M.CROWN)]) if hasattr(M, 'CROWN') else ed; m = y < ed; crown = HIGH - zr
        for q in np.linspace(xm - .25, xm + .25, 9): R.add(np.column_stack([0 * y[m] + q, y[m]]), crown[m], .5)
        for q in np.linspace(s.x0 + .05, s.x1 - .05, 60): R.add(np.column_stack([0 * y + q, y]), crown[np.minimum(np.arange(60), m.sum() - 1)] * 1.0 + np.maximum(y - ed, 0) * .5, .02)
        p = P['R']
        if len(p): v = s.top_(np.clip(s.bent(p)[:, 0], s.x0 + .005, s.x1 - .005)) - p[:, 2]; ok = (v > -.03) & (v < .4); R.add(p[ok][:, :2], v[ok], 1.5)
        R.solve(getattr(M, 'STIFF', 6.) * .6, 1); R.v = np.maximum(R.v - R.v[:, :1], -.002); R.v *= 1 if not hasattr(M, 'FLAT') else (.03 + .97 * np.maximum(sstep(*M.FLAT[:2], R.axis(0)), sstep(*M.FLAT[2:], R.axis(0)) if len(M.FLAT) > 2 else 0))[:, None]; R.done()
        print('sheets: off the lines (mm, mean / most):', {k: '%.0f/%.0f' % (np.abs(e).mean() * 1000, np.abs(e).max() * 1000) for k, e in s.off().items()})
    def off(s):
        r = {}
        for n, p in s.curves: r[n] = s.F(p)
        return r
    def corner(s, E, plan, edge, zz):
        """Bends an end so that from above it has exactly the drawn plan."""
        y, z = E.axis(0), E.axis(1); m = (z >= zz.min()) & (z <= zz.max() + .004)
        if m.sum() < 2: return
        for _ in range(3): d = np.abs(plan(np.minimum(y, WID / 2 - .003)) - edge) - E.v[:, m].min(1) - (M.CORNER * sstep(WID / 2 - .42, WID / 2 - .20, y) if hasattr(M, 'CORNER') else .011 * sstep(WID / 2 - .20, WID / 2 - .05, y)); d = np.clip(nd.gaussian_filter1d(d, 2.6, mode='nearest'), -.08, .08) * sstep(WID * .17, WID * .30, y); E.v += d[:, None]
    def plan(s, E):
        """The back's plan as lines.py gives it (PLAN: how far it draws back at y): one curve above z0, drawn in with the cabin; 'low': the bumper's
        own under z0."""
        if not hasattr(M, 'PLAN'): return
        from scipy.interpolate import PchipInterpolator
        o = M.PLAN; y, z = E.axis(0), E.axis(1); c = np.array(o['at'], float); g = PchipInterpolator(c[:, 0], c[:, 1]); w = np.maximum(s.fw(z), .3); k = np.where(z > s.zwide, (w.max() / w) ** o.get('draw', .5), 1.); u = np.outer(y, k); e = (c[-1, 1] - c[-2, 1]) / (c[-1, 0] - c[-2, 0]); v = np.where(u < c[-1, 0], g(np.minimum(u, c[-1, 0])), c[-1, 1] + (u - c[-1, 0]) * e); z0 = o['z']; b = sstep(z0 - .012, z0 + .012, z)[None]; new = E.v + (v - E.v) * b
        if 'low' in o: q = np.array(o['low'], float); E.v = E.v + (PchipInterpolator(q[:, 0], q[:, 1])(np.minimum(y, q[-1, 0]))[:, None] + np.maximum(y - q[-1, 0], 0)[:, None] * 2.5 - E.v) * (1 - b); new = E.v + (v - E.v) * b
        E.v = new
    def relief(s):
        """Creases along the flank: smooth curves, kept as tables."""
        s.cre = []; s.dents = []
        for n in ('handle_f', 'handle_r'):
            q = s.d['side']['cells'].get(n)
            if q: q = max(q, key=lambda z: np.ptp(z, 0).prod()); m = (q.min(0) + q.max(0)) / 2; s.dents.append((m[0], m[1] - .004, .066, .036))
        for i, amp, w in getattr(M, 'CREASE', []):
            q = s.d['side']['lines'][i]; q = q[np.argsort(q[:, 0])]; x = np.arange(q[0, 0], q[-1, 0], .005); c = nd.gaussian_filter1d(np.interp(x, q[:, 0], q[:, 1]), 14, mode='nearest'); m = x - x[0] < .12; m2 = x[-1] - x < .12
            for k in (m, m2): a = np.polyfit(x[k], np.interp(x[k], q[:, 0], q[:, 1]), 1); b = np.polyval(a, x); e = np.clip(np.minimum(np.abs(x - x[k][0]), np.abs(x - x[k][-1])) / .12, 0, 1); c = np.where(k, b + (c - b) * sstep(0, 1, np.clip((x - x[0] if k is m else x[-1] - x) / .12, 0, 1)), c)
            s.cre.append((amp, w, x, c))
    def flank(s, x, z):
        """How far out the side is: the sheet, with its creases and the arches' raised edges."""
        v = s.Y(x, z); a, w = getattr(M, 'LIP', (.006, .045)); k = v * 0
        for amp, wd, X, C in s.cre: u = z - np.interp(x, X, C); e = sstep(X[0], X[0] + .25, x) * sstep(X[-1], X[-1] - .25, x); q = np.sqrt(u * u + .003 ** 2) - .003; v = v + amp * e * np.where(u > 0, np.exp(-q / wd), np.exp(-(u / wd) ** 2 * 1.5))
        for ax, az, r in s.arch: e = np.hypot(x - ax, z - az) - r; k = np.maximum(k, np.where(e < w * .5, 1, np.exp(-((e - w * .5) / (w * .5)) ** 2)) * sstep(az - .10, az + .10, z))
        for x0, x1, z0, z1, dp, rd in getattr(M, 'PRESS', ()):                 # a blank pressed into the sheet, where a glazed van has its window
            q = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2 + rd; u = np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 + rd; v = v - dp * sstep(.020, -.020, np.hypot(np.maximum(q, 0), np.maximum(u, 0)) + np.minimum(np.maximum(q, u), 0) - rd)
        for hx, hz, rx, rz in s.dents: e = ((x - hx) / rx) ** 2 + ((z - hz) / rz) ** 2; v = v - .013 * np.maximum(1 - e, 0) ** 2 * (3 - 2 * np.maximum(1 - e, 0))            # the hollow behind a door handle
        t = np.clip((x - s.x1) / getattr(M, 'NOSE_FREE', .36) + 1, 0, 2); return v + a * k + .35 * t * t            # right at the front the nose's own sheet says how wide it is: cut by the flank too, the bumper had a step
    def bent(s, P):
        x, y, z = P.T; ay = np.abs(y); f = sstep(*s.xn, x) * sstep(s.zn[0] + s.zn[1], s.zn[0], z); r = sstep(-.25, -.75, x) * sstep(s.zt[0] + s.zt[1], s.zt[0], z); return np.column_stack([x + f * s.N(ay, z) - r * s.T(ay, z), ay, z])
    def shell(s, P, bend=True):
        """The outline of the side view, bent: without the flanks."""
        q = s.bent(P); g = [(q[:, 0] - s.gl[0]) / s.gh, (P[:, 2] + s.R(np.clip(P[:, 0], s.x0, s.x1), q[:, 1]) * s.fall(P) - s.gl[1]) / s.gh]; mc = lambda c, o: nd.map_coordinates(c, g, order=o, prefilter=False, mode='nearest'); ymid = getattr(M, 'MIDDLE', (.26, .52)); d = mc(s.sd, 3); d = d + (mc(s.sf, 3) - d) * sstep(ymid[0] * WID, ymid[1] * WID, q[:, 1])
        e = .02; ay = q[:, 1]; z = P[:, 2]; sl = np.where(P[:, 0] > 0, np.hypot(s.N(ay + e, z) - s.N(ay - e, z), s.N(ay, z + e) - s.N(ay, z - e)), np.hypot(s.T(ay + e, z) - s.T(ay - e, z), s.T(ay, z + e) - s.T(ay, z - e))) / (2 * e) * (np.abs(P[:, 0]) > .5); rr = (s.R(P[:, 0], ay + e) - s.R(P[:, 0], ay - e)) / (2 * e); return d / np.sqrt(1 + (mc(s.gx, 1) * sl) ** 2 + (mc(s.gz, 1) * rr) ** 2)
    def fall(s, P):
        """From which height the roof's fall to the sides counts; at the back (TAIL_FALL) only in the roof, or every level line of the back door comes out bowed."""
        w = sstep(.30, .62, P[:, 2])
        return w if not hasattr(M, 'TAIL_FALL') else w + (sstep(*M.TAIL_FALL, P[:, 2]) - w) * sstep(XR - .10, XR - .50, P[:, 0])
    def sides(s, P): 
        x, y, z = P.T; e = .012; g = np.hypot(s.Y(x + e, z) - s.Y(x - e, z), s.Y(x, z + e) - s.Y(x, z - e)) / (2 * e); return (np.abs(y) - s.flank(x, z)) / np.sqrt(1 + np.minimum(g, 6) ** 2)
    def F(s, P):
        f = smax(s.shell(P), s.sides(P), getattr(M, 'EDGE', .025))
        if hasattr(M, 'BEHIND'): z0, e = M.BEHIND; f = smax(f, smin(s.tail(np.maximum(P[:, 2], z0 + .004)) - e - P[:, 0], P[:, 2] - z0, .006), .008); f = smax(f, s.tail(P[:, 2]) - .015 - P[:, 0], .005)
        return f


def get():
    # what comes after `# the front` in lines.py (openings redrawn) does not change the hull, nor doors, glass or lamps (build.py)
    import sys; sys.modules.setdefault('hull', sys.modules[__name__]); k = hashlib.md5(open(os.path.join(D, 'lines.py'), 'rb').read().split(b'\n# the front')[0] + b''.join(open(q, 'rb').read() for q in (os.path.join(HERE, 'hull.py'), os.path.join(HERE, 'sheet.py')))).hexdigest(); f = os.path.join(CACHE, 'hull.pkl')
    if os.path.exists(f):
        k0, st = pickle.load(open(f, 'rb'))
        if k0 == k: h = Hull.__new__(Hull); h.__dict__.update(st); return h
    h = Hull(); os.makedirs(CACHE, exist_ok=True); pickle.dump((k, h.__dict__), open(f, 'wb')); return h


if __name__ == '__main__':
    import time; t = time.time(); h = get(); print('%.1f s' % (time.time() - t)); v, f = surf.mesh(h.F, (h.x0 - .05, -WID / 2 - .06, .08), (h.x1 + .05, WID / 2 + .06, HIGH + .06), .014); print(len(f), v.min(0).round(3), v.max(0).round(3), '%.1f s' % (time.time() - t)); np.savez(os.path.join(CACHE, 'hull.npz'), v=v, f=f)
