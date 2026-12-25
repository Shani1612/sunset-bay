"""Wheels: tyre 205/55R16 with a real tread, a 6.5Jx16 alloy, bolts, cap, valve, hub and bearing. They spin."""
from kit import *

T_HALF = .1025; RIM = .2032                        # half the section width; the bead seat's radius (16 in)


def tyre():
    from scipy.interpolate import PchipInterpolator as PI
    q = np.array([(RW, 0), (RW - .0006, .045), (RW - .0024, .066), (RW - .0062, .0795), (RW - .0135, .0890), (RW - .024, .0950), (RW - .040, .1000), (RW - .057, T_HALF), (RW - .074, .1005), (RW - .090, .0945), (RW - .101, .0890), (RW - .1065, .0865), (RW - .1105, .0850), (RW - .1125, .0820)])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; G = [(.016, .0042), (.050, .0046)]                  # two pairs of grooves
    d = np.unique(np.round(np.r_[np.arange(0, .072, .006), [g + k * w for g, w in G for k in (-1.25, -.85, .85, 1.25)], np.linspace(.072, .108, 9), np.linspace(.115, s[-1], 20), [s[7] + k for k in (-.0125, -.0115, -.0105, -.0095)], [s[11] - .003, s[11] - .0015]], 5)); r, y = PI(s, q[:, 0])(d), PI(s, q[:, 1])(d)
    rib_ = .0011 * ((d > s[7] - .0118) & (d < s[7] - .0102)); nr = np.gradient(y, d); ny = -np.gradient(r, d); r = r + rib_ * nr; y = y + rib_ * ny
    r = np.r_[r[::-1], r[1:]]; y = np.r_[-y[::-1], y[1:]]; sd = np.r_[-d[::-1], d[1:]]; ay = np.abs(sd); N = 300; dep = np.zeros((N, len(sd)))
    for g, w in G: dep[:, np.abs(ay - g) < w * .9] = .0070
    i = np.arange(N)[:, None]; sh = ((i % 5) < 1) & (ay > .062) & (ay < .088); ce = (((i + (sd[None] > 0) * 2) % 5) < 1) & (ay > .030) & (ay < .0445); dep[sh] = .0030; dep[ce] = .0016
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)[:, None] + np.where(np.abs(sd) > .02, .0, 0)[None] + .16 * np.sign(sd)[None] * np.clip(ay - .02, 0, .072)[None] * 2.2
    rr = r[None] - dep; m = len(sd); V = np.stack([rr * np.cos(a), np.broadcast_to(y, rr.shape), rr * np.sin(a)], -1).reshape(-1, 3)
    I, J = [z.ravel() for z in np.meshgrid(np.arange(N), np.arange(m - 1), indexing='ij')]; K = (I + 1) % N; t = np.vstack([np.column_stack([I * m + J, I * m + J + 1, K * m + J + 1]), np.column_stack([I * m + J, K * m + J + 1, K * m + J])]); tr = (np.abs(sd[J]) < .094); tr = np.r_[tr, tr]
    a2 = np.linspace(0, 2 * np.pi, 120, endpoint=False); out = []                       # (the sidewalls need fewer steps)
    for sg in (1, -1):
        q = np.flatnonzero(sd * sg >= .0925); q = q if sg > 0 else q; p = np.column_stack([r[q], y[q]]); out.append(lathe(p, 120, 'y'))
    return Geo(V, t[tr]), join([Geo(g.p[0][0], g.p[0][1][:, ::-1]) if False else g for g in out])


def bent_text(s, size, r, up=1):
    """Raised letters round the sidewall, read from outside."""
    g = text(s, size, .0016); v, t, _ = g.p[0]; a = np.pi / 2 - v[:, 0] / r * up; q = r + v[:, 1] * up
    from scipy.interpolate import PchipInterpolator as PI
    y = PI([.2146, .2190, .2260, .2420, .2590, .2760, .2920, .3025], [.0865, .0890, .0945, .1005, T_HALF, .1000, .0950, .0890])(q)      # (the sidewall's own curve)
    return Geo(np.column_stack([q * np.cos(a), y - .0004 + v[:, 2] * .7, q * np.sin(a)]), t)


def rim():
    yf = fair([(0, .052), (.05, .050), (.10, .043), (.16, .050), (.178, .051), (.195, .042), (.22, .036)], .010, .001)        # the face's dish
    def F(P):
        r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 0]); y = P[:, 1]; k = 2 * np.pi / 5; a = np.abs((a + k / 2) % k - k / 2); s, q = r * np.sin(a), r * np.cos(a)
        cen = .0115 + .135 * np.maximum(q - .055, 0) ** 1.12; w = .0088 + .008 * sstep(.11, .05, q) + .004 * sstep(.17, .20, q); top = yf(r) - .0015 * (np.abs(s - cen) / w) ** 2; th = .030 - .010 * sstep(.06, .18, r)
        sp = smax(np.abs(s - cen) - w - .25 * np.maximum(top - y, 0), smax(y - top, top - th - y, .004), .005); sp = np.maximum(sp, r - .1985); hub = smax(r - .075, smax(y - yf(r) + .001, .006 - y, .004), .007); f = smin(sp, hub, .012)
        b = (np.arctan2(P[:, 2], P[:, 0])) % k - k / 2; f = smax(f, -np.maximum(np.hypot(r * np.cos(b) - .056, r * np.sin(b)) - .0135, .026 - y), .003); f = smax(f, -(np.hypot(r * np.cos(b) - .056, r * np.sin(b)) - .0070), .001)
        return smax(f, -np.maximum(r - .0285, .040 - y), .002)
    v, t = surf.mesh(F, (-.21, -.002, -.21), (.21, .072, .21), .0020, 4); g = thin(v, t, F, .28); v, t, n = g.p[0]; n = surf.normals(F, v, .0018); c = v[t].mean(1); fn = n[t].mean(1); r = np.hypot(c[:, 0], c[:, 2]); face = (fn[:, 1] > .72) & (c[:, 1] > yf(r) - .007)
    cut = lambda m: Geo(*(lambda q: (q[0], q[1], n[q[2]]))(surf.compact(v, t[m])))
    bar = lathe([(.2030, -.0820), (.2145, -.0850), (.2170, -.0885), (.2160, -.0920), (.2125, -.0925), (.2060, -.0880), (.1985, -.0800), (.1955, -.060), (.1760, -.040), (.1740, .010), (.1800, .030), (.1935, .040), (.1965, .055), (.1985, .072), (.2060, .0865), (.2125, .0905), (.2158, .0905), (.2168, .0880), (.2145, .0850), (.2030, .0820), (.2020, .058), (.1990, .044), (.1850, .034), (.1795, .012), (.1810, -.036), (.2010, -.058), (.2030, -.0820)][::-1], 120, 'y')
    return cut(face), cut(~face), bar


def build(c):
    tr, sw = tyre(); word = bent_text('205/55 R16  91V', .0175, .268) + bent_text('TUBELESS   RADIAL', .0125, .268).rot('y', 180); fc, bk, bar = rim(); LY = .001
    for s, (x, y) in WHEELS.items():
        k = 1 if y > 0 else -1; W = 'wheel_' + s; c.group(W, 'upright_' + s, (x, y, RW), 'wheels', spin='wheel')
        def P(n, g, m, o):
            g = g if k > 0 else g.flip(); g = g if s[0] == 'F' or True else g; c.add(W + '/' + n, g.at(x, y, RW), m, W, 'wheels', (0, k * o, 0))
        P('tire', tr, 'tread', 1.05); P('tire', sw, 'rubber', 0); 
        wt = word if k > 0 else word._map(np.diag([-1, 1, 1])); P('tire', wt, 'tire_mark', 0)
        P('rim', fc, 'alloy', .82); P('rim', bk + bar, 'alloy_dark' if False else 'alloy', 0)
        a = [2 * np.pi * (i + .5) / 5 for i in range(5)]
        for i, q in enumerate(a): P('bolt_%d' % (i + 1), (bolt(.0125, .013, False).at(0, 0, .0) + lathe([(.0075, -.030), (.0075, -.003), (.0118, .0), (.0118, .003), (.008, .004)], 16)).rot('x', -90).at(.056 * np.cos(q), .031, .056 * np.sin(q)), 'steel', 1.25)
        P('center_cap', lathe([(0, .0495), (.018, .0492), (.0255, .0475), (.0282, .044), (.0282, .036)][::-1], 40, 'y'), 'gloss_black', 1.35); P('center_cap', lathe([(.0205, .0497), (.0215, .0500), (.0225, .0492)][::-1], 40, 'y'), 'satin', 0)
        P('valve', tube(smooth_path([(.196, .048, 0), (.186, .054, 0), (.176, .066, 0)], 5), .0038, 10).rot('y', 36), 'rubber', 1.2); P('valve', cyl(.0042, .010, .001, 10).aim((.177, .065, 0), (.170, .073, 0)).rot('y', 36), 'gloss_black', 0)
        P('hub', lathe([(.012, -.060), (.0265, -.060), (.0265, -.012), (.040, -.008), (.069, -.006), (.071, -.003), (.071, .003), (.069, .005), (.0285, .005), (.0285, .016), (.026, .018), (.018, .018)], 48, 'y'), 'steel', .42); P('hub', bolt(.018, .012, True).rot('x', -90).at(0, .012, 0), 'bolt', 0)
        c.add('upright_%s/bearing' % s, (lathe([(.027, -.075), (.0352, -.075), (.0358, -.072), (.0358, -.040), (.0352, -.037), (.027, -.037)], 40, 'y') if k > 0 else lathe([(.027, -.075), (.0352, -.075), (.0358, -.072), (.0358, -.040), (.0352, -.037), (.027, -.037)], 40, 'y').flip()).at(x, y, RW), 'steel', 'upright_' + s, 'wheels', (0, k * .36, 0))
