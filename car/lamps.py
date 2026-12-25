"""Lamps out of real parts, set in the opening the body has for them. A lamp is looked at flat, along its own direction: u along it (from the middle of the car out),
z up, b how deep behind the cover. Places are given as (s, t): s 0..1 along the lamp from its inner end to its outer, t 0..1 from its lower edge to its upper there.
A car's lamps are a list of parts (car/<name>/lamp.py), read off photographs of the real one:
  mask    the black inner frame between the parts: how deep, its finish
  proj    a projector: a domed lens in a ring, a bowl and a cut-off plate behind it
  bowl    a reflector: a bright bowl with its bulb; amber: the bulb's glass
  cubes   a row of small square LED eyes, each in a bright cup
  guide   a light guide along a path: a frosted bar in a dark channel
  fins    ridges on the inner frame along a path
  blade   a bright strip along a path
  dots    LED points along a path
  field   a tail lamp's bright stepped reflector behind a part of the cover
  clear, amber   zones of the cover that are not red (tail) / not clear (head)"""
from kit import *
import surf, coach_lamp
from surf import _chunks, sstep, poly_sd, split, compact
Z = np.array([0, 0, 1.]); Y = np.array([0, 1., 0])


class Lamp:
    def __init__(s, c, F, q, base, parent, out, end, depth=.17, rim=.010, bb=False):
        s.bb = bb
        s.c, s.F, s.q, s.base, s.parent, s.out, s.end = c, F, q, base, parent, out, end; s.e = 1 if end == 'front' else -1; s.A = np.array([float(s.e), 0, 0])
        from coach_lamp import plane; s.U, s.D, s.Q = plane(q); s.lo, s.hi = s.Q.min(0), s.Q.max(0); s.depth, s.rim = depth, rim
        x = np.linspace(s.lo[0] + 5e-4, s.hi[0] - 5e-4, 160); a, b = coach_lamp.span([(s.Q, 1)], 0, x); m = np.isfinite(a); s.x, s.a, s.b = x[m], a[m], b[m]; s.w, s.h = s.hi - s.lo
        u = np.linspace(s.lo[0] - .02, s.hi[0] + .02, 90); z = np.linspace(s.lo[1] - .02, s.hi[1] + .02, 50); G_ = np.array(np.meshgrid(u, z, indexing='ij')).reshape(2, -1).T
        far = 3.0; p, miss = surf.cast(F, s.U * G_[:, :1] + Z * G_[:, 1:] + s.D * far, -s.D, far + .2, 220); d = p @ s.D
        if miss.any():                                      # beside the car: as far as the nearest that is on it
            from scipy.spatial import cKDTree; d[miss] = d[~miss][cKDTree(G_[~miss]).query(G_[miss])[1]]
        from scipy.interpolate import RectBivariateSpline; s.f = RectBivariateSpline(u, z, d.reshape(90, 50), s=0); s.cells = []; s.B0 = .020; s.steps = []; s.ch = []; s.lines = []
        u = np.arange(s.lo[0] - .03, s.hi[0] + .03, .0012); z = np.arange(s.lo[1] - .03, s.hi[1] + .03, .0012); from scipy.interpolate import RegularGridInterpolator as RG; s.sdg = RG((u, z), poly_sd(s.Q, np.array(np.meshgrid(u, z, indexing='ij')).reshape(2, -1).T).reshape(len(u), len(z)), bounds_error=False, fill_value=.03)
    # --- places
    def sd(s, u, z): return s.sdg(np.column_stack([np.ravel(u), np.ravel(z)]))
    def top(s, u, z): return s.f.ev(np.ravel(u), np.ravel(z))
    def uz(s, st):
        st = np.atleast_2d(st).astype(float); u = s.lo[0] + s.w * st[:, 0]
        if s.bb: return u, s.lo[1] + s.h * st[:, 1]
        k = np.interp(u, s.x, s.a), np.interp(u, s.x, s.b); return u, k[0] + (k[1] - k[0]) * st[:, 1]
    def st(s, u, z): a, b = np.interp(u, s.x, s.a), np.interp(u, s.x, s.b); return (u - s.lo[0]) / s.w, (z - a) / np.maximum(b - a, 1e-4)
    def at(s, u, z, b=0.): u, z = np.ravel(u), np.ravel(z); return s.U * u[:, None] + Z * z[:, None] + s.D * (s.top(u, z) - b)[:, None]
    def add(s, name, geo, mat, k=.3, up=0.): two(s.c, s.base + name, geo, mat, s.parent if name == 'housing' else s.base + 'housing', None if s.out is None else (s.out[0] + s.e * k, s.out[1] + k * .4, s.out[2] + up))
    def path(s, pts, n=60, r=.012):
        """A path through (s, t) places, rounded at its corners."""
        if isinstance(pts, dict):                           # along the lamp's own edge: from, to (places), how far in; 'long': the other way round
            from shapely.geometry import Polygon
            g = Polygon(s.Q).buffer(-pts['inset']); g = max(g.geoms, key=lambda z: z.area) if g.geom_type != 'Polygon' else g; q = ring_(np.array(g.exterior.coords)[:-1], 500); e = [int(np.hypot(*(q - np.column_stack(s.uz([k]))[0]).T).argmin()) for k in (pts['from'], pts['to'])]; L = q[np.arange(e[0], e[0] + (e[1] - e[0]) % 500 + 1) % 500]; R = q[np.arange(e[0], e[0] - (e[0] - e[1]) % 500 - 1, -1) % 500]; p = L if (len(L) < len(R)) != bool(pts.get('long')) else R
        else: u, z = s.uz(pts); p = np.column_stack([u, z])
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if d[-1] < .01: return np.vstack([p[0], p[0] + .01])
        e = np.linspace(0, d[-1], max(n, 8) * 4); q = np.column_stack([np.interp(e, d, p[:, i]) for i in (0, 1)])
        from scipy.ndimage import gaussian_filter1d; w = r / max(e[1], 1e-6) / 2; g = np.vstack([2 * q[0] - q[1:][:int(w * 3) + 2][::-1], q, 2 * q[-1] - q[:-1][-(int(w * 3) + 2):][::-1]]); g = gaussian_filter1d(g, w, axis=0, mode='nearest')[int(w * 3) + 2:][:len(q)]; g[0], g[-1] = q[0], q[-1]; return g[::4] if len(g) > 40 else g
    # --- the inner frame
    def mask_b(s, u, z):
        """How deep the inner frame is: down from the edge, then its own steps."""
        u, z = np.ravel(u), np.ravel(z); b = .0040 + (s.B0 + sum([f(u, z) for f in s.steps], 0 * u) - .0040) * np.clip((-s.sd(u, z) - .0016) / s.rim, 0, 1)
        for f in s.ch: b = f(u, z, b)
        return b
    def frame(s, mat='lamp_black', step=.0030):
        """The inner frame: cut along its own edges, so that they are sharp."""
        lines = [lambda u, z, k=k: s.sd(u, z) + k for k in (.0016, .0016 + s.rim * .5, .0016 + s.rim)] + s.lines; g = plate(lambda u, z: s.top(u, z) - s.mask_b(u, z), s.lo - .003, s.hi + .003, step, s.cells, lines, lambda u, z: s.sd(u, z) - .0008); s.add('bezel', s.world(g), mat, .32)
        w = .012; s.add('housing', s.world(plate(lambda u, z: s.top(u, z) - .008 - (s.depth - .008) * np.clip((-s.sd(u, z) - .001) / w, 0, 1), s.lo - .003, s.hi + .003, .006, [], [lambda u, z: s.sd(u, z) + .001, lambda u, z: s.sd(u, z) + .001 + w], lambda u, z: s.sd(u, z) - .0012)), 'housing', 0)
        for k in 'LR': s.c.nodes[(s.base + 'housing').replace('#', k)]['x']['_keep'] = (s.U * [1, 1 if k == 'L' else -1, 1], s.D * [1, 1 if k == 'L' else -1, 1], s.Q, s.f, s.depth)
    def world(s, g): M = np.column_stack([s.U, Z, s.D]); g = g._map(M); return g if np.linalg.det(M) > 0 else Geo.of([(v, t, n) for v, t, n in g.p])
    # --- a part that looks along an axis of its own (turned out by yaw)
    def spot(s, st, b, yaw=0., pitch=0.):
        u, z = s.uz([st]); p = s.at(u, z, b)[0]; y = np.radians(yaw); a = np.array([s.e * np.cos(y), np.sin(y), np.tan(np.radians(pitch))]); a /= np.linalg.norm(a); w = np.cross(Z, a); w /= np.linalg.norm(w); w = w if w @ s.U > 0 else -w; return p, a, w, np.cross(a, w) * (1 if np.cross(a, w)[2] > 0 else -1)
    def hole(s, p, w, v, sdf):
        """Opens the inner frame where a part looks through it: sdf(x, y) about p, across w and v."""
        def h(u, z): q = s.at(u, z, s.mask_b(u, z)) - p; return sdf(q @ w, q @ v)
        s.cells.append(h)
    def rimmed(s, p, a, w, v, ring_, back):
        """The wall from the inner frame back to a part: along the axis, from where the ring meets the frame to 'back' behind p."""
        n = len(ring_); O = p + ring_[:, :1] * w + ring_[:, 1:] * v; k = np.linspace(.12, -.10, 45); P = (O[:, None] + a * k[None, :, None]).reshape(-1, 3); u, z = P @ s.U, P[:, 2]; d = (P @ s.D - (s.top(u, z) - s.mask_b(u, z))).reshape(n, -1); i = np.maximum((d < 0).argmax(1), 1); i[(d >= 0).all(1)] = 44; r = np.arange(n); t = d[r, i - 1] / np.where(np.abs(d[r, i - 1] - d[r, i]) < 1e-9, 1, d[r, i - 1] - d[r, i]); x = k[i - 1] + (k[i] - k[i - 1]) * np.clip(t, 0, 1)
        f = O + a * (np.maximum(x, -back) + .0004)[:, None]; e = O + a * (np.minimum(x, -back) - .003)[:, None]; j = (r + 1) % n; V = np.vstack([f, e]); T = np.vstack([np.column_stack([r, j, r + n]), np.column_stack([j, j + n, r + n])]); return Geo(V, T) + Geo(V, T[:, ::-1])
    def aim(s, g, p, a, w, v): M = np.column_stack([w, v, a]); return Geo.of([(q @ M.T + p, t if np.linalg.det(M) > 0 else t[:, ::-1], None if n is None else n @ M.T) for q, t, n in g.p])
    # --- parts
    def proj(s, st, r=.030, b=.030, yaw=0, name='projector', beam='low', ring='chrome', wall='lamp_black', cut=True):
        p, a, w, v = s.spot(st, b + r * .5, yaw); R = r + .0055; s.hole(p, w, v, lambda x, y: np.hypot(x, y) - R - .0015); c = circle(R + .0015, 40); s.later.append((name + '_wall', lambda: s.rimmed(p, a, w, v, c, .055), wall, .22))
        q = np.linspace(0, np.pi / 2, 14); s.add(name, s.aim(lathe([(r * np.sin(k), r * .55 * np.cos(k)) for k in q][::-1] + [(0, r * .55)], 44), p, a, w, v), 'proj_glass', .30)
        s.add(name + '_ring', s.aim(lathe([(R, -.030), (R, .002), (R - .001, .0042), (r + .001, .0036), (r, .0010), (r, -.012)], 48), p, a, w, v), ring, .26)
        P = [(k, 1.15 * k * k / r - .052) for k in np.linspace(.003, r * .98, 12)]; bowl = lathe(P, 40); s.add(name + '_bowl', s.aim(bowl + back_(bowl), p, a, w, v), 'reflector', .18)
        if cut: x = np.linspace(-r * .97, r * .97, 24); y = np.where(x < 0, .10 * r, -.06 * r); E = np.column_stack([np.r_[x, x[::-1]], np.r_[y, -np.sqrt(np.maximum((r * .97) ** 2 - x[::-1] ** 2, 0))]]); s.add(name + '_shield', s.aim(ext(E, .0012, .0003, steps=1).at(0, 0, -.016), p, a, w, v), 'steel_black', .22)
        s.add(name + '_beam', s.aim(cyl(r * .62, .002, .0006, 28).at(0, 0, -.024), p, a, w, v), 'L_' + beam, .20)
    def bowl(s, st, wd=.05, ht=.04, b=.028, yaw=0, name='high', beam='high', r=.35, bulb='bulb', deep=.050, facets=0, wall='reflector'):
        """A bright bowl cut to a rounded window, its bulb in the middle."""
        p, a, w, v = s.spot(st, b, yaw); c = rrect(wd, ht, min(wd, ht) * r, 6); H = lambda x, y: poly_sd(c, np.column_stack([x, y])); s.hole(p, w, v, lambda x, y: H(x, y) - .0006); s.later.append((name + '_wall', lambda: s.rimmed(p, a, w, v, ring_(c, 56) * (1 + .0006 / min(wd, ht)), .010), wall, .22)); R = np.hypot(wd, ht) / 2
        g = sheet(lambda x, y: -deep + (deep - .010) * np.minimum((np.hypot(x / wd, y / ht) * 1.75) ** 2, 1.) - .010 * 0 - (.0016 * np.abs(np.sin(x * np.pi / facets)) if facets else 0), -wd / 2 - .002, wd / 2 + .002, -ht / 2 - .002, ht / 2 + .002, .0028, [lambda x, y: np.hypot(x, y) - .0062], lambda x, y: H(np.ravel(x), np.ravel(y)).reshape(np.shape(x)) - .0008, .0010, .8); s.add(name + '_reflector', s.aim(g, p, a, w, v), 'reflector' if beam == 'ind#' else 'reflector_' + beam, .24)
        k = .0052; s.add(name + '_bulb', s.aim(lathe([(k * .8, -deep - .004), (k, -deep + .010), (k * .9, -deep + .020), (k * .5, -deep + .0245), (0, -deep + .026)], 20), p, a, w, v), bulb if beam not in ('ind#',) else 'L_ind#', .28)
        if beam != 'ind#': s.add(name + '_beam', s.aim(lathe([(.0024, -deep + .002), (.0024, -deep + .016), (0, -deep + .018)], 12), p, a, w, v), 'L_' + beam, .27); s.add(name + '_glare', s.aim(lathe([(.0100, -deep + .0028), (.0068, -deep + .0012)], 24), p, a, w, v), 'L_' + beam, .25)
        s.add(name + '_socket', s.aim(cyl(.011, .030, .003, 20).at(0, 0, -deep - .034), p, a, w, v), 'nylon', .10)
    def cubes(s, a0, a1, n=3, size=.026, b=.030, yaw=0, name='low', beam='low', tall=1., lens=True):
        """Square LED eyes in a row."""
        for i in range(n):
            k = i / max(n - 1, 1); st = (a0[0] + (a1[0] - a0[0]) * k, a0[1] + (a1[1] - a0[1]) * k); sz = size if np.isscalar(size) else size[0] + (size[1] - size[0]) * k; p, a, w, v = s.spot(st, b + sz * .2, yaw); c = rrect(sz, sz * tall, sz * .16, 4); H = lambda x, y, c=c: poly_sd(c, np.column_stack([x, y])); s.hole(p, w, v, lambda x, y, H=H: H(x, y) - .0012); m = name + '_%d' % (i + 1)
            s.later.append((name + '_cups', lambda p=p, a=a, w=w, v=v, c=c, sz=sz: s.rimmed(p, a, w, v, ring_(c, 40) * (1 + .0024 / sz), .016), 'chrome', .24))
            f = lambda x, y, sz=sz: -.020 + .016 * np.minimum((np.hypot(x, y / tall) / sz * 1.8) ** 2, 1); s.add(name + '_cups', s.aim(sheet(f, -sz / 2 - .002, sz / 2 + .002, -sz * tall / 2 - .002, sz * tall / 2 + .002, .003, [], lambda x, y, H=H: H(np.ravel(x), np.ravel(y)).reshape(np.shape(x)) - .0014, .0008, .8), p, a, w, v), 'reflector', .22)
            if lens: r = sz * .40; q = np.linspace(0, np.pi / 2, 9); s.add(name + '_lenses', s.aim(lathe([(r * np.sin(k), r * .5 * np.cos(k) - .004) for k in q][::-1] + [(0, r * .5 - .004)], 24).scale(1, tall, 1), p, a, w, v), 'proj_glass', .30)
            s.add(name + '_leds', s.aim(cyl(sz * .32, .0016, .0005, 16).at(0, 0, -.0165), p, a, w, v), 'L_' + beam, .20)
    def guide(s, pts, r=.0042, b=.012, mat='L_drl', name='drl', closed=False, chan=True, wide=1.0, rnd=.012, chm=None):
        """A light guide; the inner frame has a channel under it."""
        p = s.path(pts, 60, rnd); g = s.at(p[:, 0], p[:, 1], b); s.add(name, tube(g, r, 10, closed) if wide == 1 else sweep(g, circle(r, 12, r * wide), closed, up=s.D), mat, .38)
        if chm: s.add(name + '_channel', sweep(s.at(p[:, 0], p[:, 1], b + r + .0012), rrect(.0010, 2 * r * wide + .005, .0004, 2), closed, up=s.D), chm, .30)
    def blade(s, pts, w=.006, b=.018, mat='chrome', name='blade', t=.0016, rnd=.010): p = s.path(pts, 40, rnd); s.add(name, sweep(s.at(p[:, 0], p[:, 1], b), rrect(t, w, .0005, 2), up=s.D), mat, .34)
    def fins(s, pts, n=5, gap=.006, name='fins', mat='lamp_black', b=.0, t=.0016, w=.007, side=1):
        """Ridges side by side on the inner frame, across a path's direction upwards."""
        p = s.path(pts, 40); L = []
        for i in range(n):
            q = p + np.array([0, (i - (n - 1) / 2) * gap]); m = s.sd(q[:, 0], q[:, 1]) < -.007; q = q[m]
            if len(q) > 6: L.append(sweep(s.at(q[:, 0], q[:, 1], s.mask_b(q[:, 0], q[:, 1]) + b), rrect(w, t, .0005, 2), up=s.D))
        L and s.add(name, join(L), mat, .30)
    def dots(s, pts, n=10, r=.0032, b=.018, mat='L_brake', name='leds', cup=True):
        p = s.path(pts, n * 6); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; e = np.linspace(0, d[-1], n); q = np.column_stack([np.interp(e, d, p[:, i]) for i in (0, 1)]); P = s.at(q[:, 0], q[:, 1], b); a = s.A * .75 + s.D * .25 if s.end == 'rear' else s.D; a = a / np.linalg.norm(a); g = lathe([(r, -.0015), (r * .92, .0004), (r * .55, .0017), (0, .0022)], 14); s.add(name, join([g.aim(x, x + a) for x in P]), mat, .30)
        if cup: h = lathe([(r * 1.05, -.002), (r * 1.9, .0010), (r * 2.1, .0012), (r * 2.1, -.0004)], 14); s.add(name + '_cups', join([h.aim(x, x + a) for x in P]), 'reflector', .26)
    def field(s, poly, b=.030, pitch=.009, amp=.0045, mat='reflector', name='reflector', dire=0, glow=None):
        """A bright reflector in steps behind a part of the cover; poly in (s, t)."""
        u, z = s.uz(poly); C = np.column_stack([u, z]); C = ring_(C, 160); ins = lambda x, y: poly_sd(C, np.column_stack([np.ravel(x), np.ravel(y)])); lo, hi = C.min(0), C.max(0); s.cells.append(lambda u, z: ins(u, z) + .0005)
        saw = lambda x, y: (np.abs(((y if dire == 0 else x) / pitch) % 1 - .5) * 2) * amp + .0012 * np.cos((x if dire == 0 else y) / pitch * 2 * np.pi / 2.0)
        g = sheet(lambda x, y: s.top(x, y).reshape(np.shape(x)) - b - saw(x, y), lo[0] - .002, hi[0] + .002, lo[1] - .002, hi[1] + .002, min(pitch / 4, .0026), [], lambda x, y: np.maximum(ins(x, y), s.sd(x, y) + .004).reshape(np.shape(x)), .0010, .8); s.add(name, s.world(g), mat, .24)
        n = len(C); f = s.at(C[:, 0], C[:, 1], np.minimum(s.mask_b(C[:, 0], C[:, 1]), b)); e = s.at(C[:, 0], C[:, 1], b + amp + .002); r = np.arange(n); j = (r + 1) % n; k = np.hypot(*(C - C[j]).T) < .02; V = np.vstack([f, e]); T = np.vstack([np.column_stack([r, j, r + n]), np.column_stack([j, j + n, r + n])]); s.add(name + '_wall', Geo(V, T) + Geo(V, T[:, ::-1]), 'lamp_black', .22)
    later = None

    # --- the cover: one shell over everything, in zones of colour
    def cover(s, zones=(), base='lens'):
        v, n, t = s.q; tag = np.zeros(len(t), int); L = []
        for poly, mat in zones:
            u, z = s.uz(poly); C = np.column_stack([u, z]); L.append((ring_(C, 200), mat))
        for k, (C, mat) in enumerate(L):
            ph = poly_sd(C, np.column_stack([v @ s.U, v[:, 2]])); ph = np.where(np.abs(ph) < 1e-6, 1e-6, ph); nv = len(v); v, t, tag, side = split(v, t, tag, ph); tag = np.where(side < 0, k + 1, tag)
            if len(v) > nv: g = np.column_stack([_chunks(s.F, v[nv:] + d, 40000) - _chunks(s.F, v[nv:] - d, 40000) for d in np.eye(3) * .0012]); n = np.vstack([n, g / np.linalg.norm(g, axis=1, keepdims=True)])
        a, b, d = surf.rolled(v, n, t, [(0, 0), (.0004, .0002), (.0007, .0008), (.0007, .013)], lambda q: np.abs(q[:, 1]) < 1e-5); m = len(t)
        for k, mat in enumerate([base] + [m_ for _, m_ in L]):
            f = d[:m][tag == k]; f = np.vstack([f, d[m:]]) if k == 0 else f
            if len(f): x, f2, u = compact(a, f); s.add(mat if k else 'lens', Geo(x, f2, b[u]), mat, .55)


def plate(f, lo, hi, step, holes, lines, edge, t=.0012):
    """A sheet z = f(x, y) cut out by 'edge' and 'holes' (negative inside), its triangles split along 'lines' where it bends."""
    a, b = [max(2, int(round((hi[i] - lo[i]) / step)) + 1) for i in (0, 1)]; X, Y_ = np.meshgrid(np.linspace(lo[0], hi[0], a), np.linspace(lo[1], hi[1], b), indexing='ij'); v = np.column_stack([X.ravel(), Y_.ravel(), 0 * X.ravel()]); i, j = [q.ravel() for q in np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij')]; q = i * b + j; T = np.vstack([np.column_stack([q, q + b, q + b + 1]), np.column_stack([q, q + b + 1, q + 1])]); tag = np.zeros(len(T), int)
    lock = np.zeros(len(v), bool)
    for h, k in [(edge, -1)] + [(h, 1) for h in holes] + [(h, 0) for h in lines]:
        ph = np.asarray(h(v[:, 0], v[:, 1])).astype(float); near = (np.abs(ph) < step * .3) & ~lock
        if near.any():                                      # corners close to the line move onto it: no slivers
            q = v[near]; e = 2e-4; gx = (np.asarray(h(q[:, 0] + e, q[:, 1])) - np.asarray(h(q[:, 0] - e, q[:, 1]))) / (2 * e); gy = (np.asarray(h(q[:, 0], q[:, 1] + e)) - np.asarray(h(q[:, 0], q[:, 1] - e))) / (2 * e); l = np.maximum(gx * gx + gy * gy, .2); v[near, 0] -= ph[near] * gx / l; v[near, 1] -= ph[near] * gy / l
        on = near | (np.abs(ph) < step * .02); ph = np.where(on, np.where(ph < 0, -1e-10, 1e-10), ph); nv = len(v); v, T, tag, s = split(v, T, tag, ph); lock = np.r_[lock | on, np.ones(len(v) - nv, bool)]
        if k: T = T[s * k > 0]; tag = tag[s * k > 0]
        v, T, u = compact(v, T); lock = lock[u]
    v[:, 2] = f(v[:, 0], v[:, 1]); g = Geo(v, T); e = surf.boundary(T); n = len(v); w = v - [0, 0, t]; return Geo.of([(v[T.ravel()], np.arange(T.size).reshape(-1, 3), crease_normals(v, T, 13)), (w, T[:, ::-1], None), (np.vstack([v, w]), np.vstack([np.column_stack([e[:, 1], e[:, 0], e[:, 0] + n]), np.column_stack([e[:, 1], e[:, 0] + n, e[:, 1] + n])]), None)])


def back_(g): return Geo.of([(v, t[:, ::-1], None if n is None else -n) for v, t, n in g.p])
def ring_(Q, n): q = np.vstack([Q, Q[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; k = np.r_[True, np.diff(s) > 1e-9]; u = np.linspace(0, s[-1], n, endpoint=False); return np.column_stack([np.interp(u, s[k], q[k][:, i]) for i in (0, 1)])
def two(c, name, geo, mat, parent, out, sys='lights'):
    for s, k in (('L', 1), ('R', -1)): c.add(name.replace('#', s), geo if k > 0 else geo.flip(), mat.replace('#', s), parent.replace('#', s), sys, None if out is None else (out[0], k * out[1], out[2]))


def make(c, F, q, base, parent, out, end, spec):
    """One lamp from its description: a dict with 'parts' (kind, options), 'mask', 'depth', 'zones'."""
    s = Lamp(c, F, q, base, parent, out, end, spec.get('depth', .17 if end == 'front' else .09), spec.get('rim', .010), spec.get('bb', False)); s.later = []; s.B0 = spec.get('mask', .022); P = spec['parts']
    # steps of the inner frame: (places, how much deeper (or less, minus), softness)
    for poly, d, w in spec.get('steps', ()):
        u, z = s.uz(poly); C = ring_(np.column_stack([u, z]), 160); G_ = lambda u, z, C=C: poly_sd(C, np.column_stack([u, z])); s.steps.append(lambda u, z, G_=G_, d=d, w=w: d * np.clip(.5 - G_(u, z) / (2 * w), 0, 1)); s.lines += [lambda u, z, G_=G_, k=k: G_(u, z) + k for k in (-w, w)]
    for kind, a in P:                                       # the channels first: they are in the frame everything else stands on
        if kind == 'guide' and a.get('chan', True):
            p = s.path(a['pts'], 60, a.get('rnd', .012)); k = a.get('r', .0042) * max(a.get('wide', 1), 1) + .003; b = a.get('b', .012) + a.get('r', .0042) + .0012
            from scipy.spatial import cKDTree; K = cKDTree(np.vstack([np.column_stack([np.linspace(p[i, j], p[i + 1, j], 6) for j in (0, 1)]) for i in range(len(p) - 1)])); s.lines += [lambda u, z, K=K, k=k, x=x: K.query(np.column_stack([u, z]))[0] - k - x for x in (0, .003)]; s.ch.append(lambda u, z, base_, K=K, k=k, b=b: base_ + (b - base_) * np.clip((k + .003 - K.query(np.column_stack([u, z]))[0]) / .003, 0, 1))
    for kind, a in P: getattr(s, kind)(**a)
    s.frame(spec.get('finish', 'lamp_black'))
    for name, g, mat, k in s.later: s.add(name, g(), mat, k)
    s.cover(spec.get('zones', ()), 'lens' if end == 'front' else spec.get('cover', 'lens_red')); return s
