"""Wheels: a tyre with a real tread (205/55R16 by default), an alloy or a steel wheel, bolts, cap, valve, hub and bearing. They spin.
The sizes and the wheel's style come from spec.py."""
from kit import *
from spec import C
TY = C['tyre']; RT = TY['r']; HS = (RT - TY['rim']) / (.316 - .2032); WS = TY['half'] / .1025; RS = TY['rim'] / .2032       # against the 205/55 R16: the sidewall's height, the width, the rim

T_HALF = .1025                                    # half the section width


PROF = [(0, 0), (.0006, .045), (.0024, .066), (.0062, .0795), (.0135, .0890), (.024, .0950), (.040, .1000), (.057, T_HALF), (.074, .1005), (.090, .0945), (.101, .0890), (.1065, .0865), (.1105, .0850), (.1125, .0820)]     # below the tread's top, out from the middle
rz = lambda r: r if HS == RS == 1 else TY['rim'] + (r - .2032) * HS                                              # a radius on the 205/55's sidewall, on this one's


def tyre():
    from scipy.interpolate import PchipInterpolator as PI
    q = np.array([(RT - k_ * HS, y_ * WS) for k_, y_ in PROF])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; G = [(.016 * WS, .0042), (.050 * WS, .0046)]                  # two pairs of grooves
    d = np.unique(np.round(np.r_[np.arange(0, .072, .006) * WS, [g + k * w for g, w in G for k in (-1.25, -.85, .85, 1.25)], np.linspace(.072 * WS, .108 * WS, 9), np.linspace(.115 * WS, s[-1], 20), [s[7] + k for k in (-.0125, -.0115, -.0105, -.0095)], [s[11] - .003, s[11] - .0015]], 5)); r, y = PI(s, q[:, 0])(d), PI(s, q[:, 1])(d)
    rib_ = .0011 * ((d > s[7] - .0118) & (d < s[7] - .0102)); nr = np.gradient(y, d); ny = -np.gradient(r, d); r = r + rib_ * nr; y = y + rib_ * ny
    r = np.r_[r[::-1], r[1:]]; y = np.r_[-y[::-1], y[1:]]; sd = np.r_[-d[::-1], d[1:]]; ay = np.abs(sd); N = 300; dep = np.zeros((N, len(sd)))
    for g, w in G: dep[:, np.abs(ay - g) < w * .9] = .0070
    i = np.arange(N)[:, None]; sh = ((i % 5) < 1) & (ay > .062 * WS) & (ay < .088 * WS); ce = (((i + (sd[None] > 0) * 2) % 5) < 1) & (ay > .030 * WS) & (ay < .0445 * WS); dep[sh] = .0030; dep[ce] = .0016
    a = np.linspace(0, 2 * np.pi, N, endpoint=False)[:, None] + .16 * np.sign(sd)[None] * np.clip(ay - .02, 0, .072)[None] * 2.2
    rr = r[None] - dep; m = len(sd); V = np.stack([rr * np.cos(a), np.broadcast_to(y, rr.shape), rr * np.sin(a)], -1).reshape(-1, 3)
    I, J = [z.ravel() for z in np.meshgrid(np.arange(N), np.arange(m - 1), indexing='ij')]; K = (I + 1) % N; t = np.vstack([np.column_stack([I * m + J, I * m + J + 1, K * m + J + 1]), np.column_stack([I * m + J, K * m + J + 1, K * m + J])]); tr = (np.abs(sd[J]) < .094 * WS); tr = np.r_[tr, tr]
    a2 = np.linspace(0, 2 * np.pi, 120, endpoint=False); out = []                       # (the sidewalls need fewer steps)
    for sg in (1, -1):
        q = np.flatnonzero(sd * sg >= .0925 * WS); q = q if sg > 0 else q; p = np.column_stack([r[q], y[q]]); out.append(lathe(p, 120, 'y'))
    return Geo(V, t[tr]), join([Geo(g.p[0][0], g.p[0][1][:, ::-1]) if False else g for g in out])


def bent_text(s, size, r, up=1):
    """Raised letters round the sidewall, read from outside."""
    g = text(s, size, .0016); v, t, _ = g.p[0]; a = np.pi / 2 - v[:, 0] / r * up; q = r + v[:, 1] * up
    from scipy.interpolate import PchipInterpolator as PI
    y = PI([rz(e) for e in (.2146, .2190, .2260, .2420, .2590, .2760, .2920, .3025)], np.array([.0865, .0890, .0945, .1005, T_HALF, .1000, .0950, .0890]) * WS)(q)      # (the sidewall's own curve)
    return Geo(np.column_stack([q * np.cos(a), y - .0004 + v[:, 2] * .7, q * np.sin(a)]), t)


def side_word(g, k):
    """The lettering for the left (k 1) or right wheel: read from outside the car on both (forward is to the reader's left on the left side)."""
    q = [Geo(v * [-1, 1, 1] if k > 0 else v, t if k > 0 else t[:, ::-1]) for v, t, *_ in g.p]; return join(q)


NS = dict(five=5, twin=5, star=5, ten=10, six=6, mesh=9, steel=8)[C['rim']['style']]; NB = C['rim'].get('bolts', 5)       # spokes, bolts


def spokes(q):
    """Half a spoke's distance from its ray and its half width, over the radius."""
    m = C['rim']['style']
    if m == 'twin': return .0195 + .03 * np.maximum(q - .10, 0), .0112 + .004 * sstep(.10, .055, q) + .004 * sstep(.165, .20, q)
    if m == 'star': return 0 * q, .0225 + .010 * sstep(.09, .06, q) + .015 * sstep(.10, .20, q)                     # five broad blades, a dark channel down each
    if m == 'ten': return 0 * q, .0108 + .004 * sstep(.09, .055, q) + .007 * sstep(.15, .20, q)
    if m == 'six': return 0 * q, .0235 + .010 * sstep(.10, .06, q) + .014 * sstep(.15, .20, q)
    if m == 'mesh': return .003 + .21 * np.maximum(q - .125, 0), .0068 + .006 * sstep(.10, .06, q)
    return .0125 + .165 * np.maximum(q - .060, 0) ** 1.12, .0112 + .008 * sstep(.11, .05, q) + .005 * sstep(.165, .20, q)


def split(v, t, d):
    """The net cut along d = 0: (points, triangles, inside). A cut face's edge is then a clean line and not the net's teeth."""
    V = [v]; n = len(v); s = d[t] < 0; k = s.sum(1); T = [t[k == 3], t[k == 0]]; I = [np.ones((k == 3).sum(), bool), np.zeros((k == 0).sum(), bool)]
    for one in (1, 2):                                                       # (the corner that stands alone first)
        q = t[k == one]; a = np.argmax(s[k == one] == (one == 1), 1); i = np.arange(len(q)); a, b, c = q[i, a], q[i, (a + 1) % 3], q[i, (a + 2) % 3]
        X = lambda e, f: v[e] + (v[f] - v[e]) * (d[e] / (d[e] - d[f]))[:, None]
        V += [X(a, b), X(a, c)]; p = n + i; r = p + len(q); n += 2 * len(q); T += [np.column_stack([a, p, r]), np.column_stack([p, b, c]), np.column_stack([p, c, r])]; I += [np.full(len(q), one == 1)] + [np.full(len(q), one == 2)] * 2
    return np.vstack(V), np.vstack(T).astype(int), np.concatenate(I)


def rim():
    yf = fair([(0, .052), (.05, .050), (.10, .043), (.16, .050), (.178, .055), (.192, .061), (.22, .064)], .010, .001)        # the face's dish
    if C['rim']['style'] == 'steel': yf = fair([(0, .040), (.05, .038), (.085, .030), (.12, .036), (.15, .040), (.178, .030), (.195, .022), (.22, .018)], .008, .001)
    def pressed(P):
        r = np.hypot(P[:, 0], P[:, 2]); y = P[:, 1]; k = 2 * np.pi / NS; b = np.arctan2(P[:, 2], P[:, 0]) % k - k / 2; f = np.maximum(np.maximum(np.abs(y - yf(r) + .0025) - .0025, r - .1985), .0285 - r); f = smax(f, -np.hypot((r * np.cos(b) - .148) / 1.0, r * np.sin(b) / 1.35) + .017, .003)
        k = 2 * np.pi / NB; b = np.arctan2(P[:, 2], P[:, 0]) % k - k / 2; return np.maximum(f, -np.hypot(r * np.cos(b) - .056, r * np.sin(b)) + .0070)
    def F(P):
        if C['rim']['style'] == 'steel': return pressed(P)
        r = np.hypot(P[:, 0], P[:, 2]); a = np.arctan2(P[:, 2], P[:, 0]); y = P[:, 1]; k = 2 * np.pi / NS; a = np.abs((a + k / 2) % k - k / 2); s, q = r * np.sin(a), r * np.cos(a)
        cen, w = spokes(q); top = yf(r) - .0012 * (np.abs(s - cen) / w) ** 2; top = top - .0085 * sstep(.0088, .0062, s) * sstep(.078, .092, q) * sstep(.188, .176, q) if C['rim']['style'] in ('star', 'six') else top; th = .030 - .010 * sstep(.06, .18, r)
        sp = smax(np.abs(s - cen) - w - .25 * np.maximum(top - y, 0), smax(y - top, top - th - y, .004), .005); sp = np.maximum(sp, r - .1985); hub = smax(r - .075, smax(y - yf(r) + .001, .006 - y, .004), .007); f = smin(sp, hub, .012); k = 2 * np.pi / NB
        b = (np.arctan2(P[:, 2], P[:, 0])) % k - k / 2; f = smax(f, -np.maximum(np.hypot(r * np.cos(b) - .056, r * np.sin(b)) - .0135, .026 - y), .003); f = smax(f, -(np.hypot(r * np.cos(b) - .056, r * np.sin(b)) - .0070), .001)
        return smax(f, -np.maximum(r - .0285, .040 - y), .002)
    v, t = surf.mesh(F, (-.21, -.002, -.21), (.21, .072, .21), .0020, 4); g = thin(v, t, F, .28); v, t, *_ = g.p[0]
    if C['rim'].get('inner'):
        def E(P):                                                            # the lathe's line: a little inside each spoke's edge, the hub's disc, not the channel
            r = np.hypot(P[:, 0], P[:, 2]); k = 2 * np.pi / NS; a = np.abs((np.arctan2(P[:, 2], P[:, 0]) + k / 2) % k - k / 2); s, q = r * np.sin(a), r * np.cos(a); cen, w = spokes(q); e = np.minimum(np.abs(s - cen) - w + .0016, r - .0725)
            if C['rim']['style'] in ('star', 'six'): e = np.maximum(e, np.minimum(np.minimum(.0092 - s, q - .080), .187 - q))
            k = 2 * np.pi / NB; b = np.arctan2(P[:, 2], P[:, 0]) % k - k / 2; return np.maximum(e, .0148 - np.hypot(r * np.cos(b) - .056, r * np.sin(b)))
        v, t, ins = split(v, t, E(v)); n = surf.normals(F, v, .0018); c = v[t].mean(1); fn = n[t].mean(1); face = ins & (fn[:, 1] > .35) & (c[:, 1] > .03)
    else: n = surf.normals(F, v, .0018); c = v[t].mean(1); fn = n[t].mean(1); r = np.hypot(c[:, 0], c[:, 2]); face = (fn[:, 1] > .72) & (c[:, 1] > yf(r) - .007)
    cut = lambda m: Geo(*(lambda q: (q[0], q[1], n[q[2]]))(surf.compact(v, t[m])))
    bar = lathe([(.2030, -.0820), (.2145, -.0850), (.2170, -.0885), (.2160, -.0920), (.2125, -.0925), (.2060, -.0880), (.1985, -.0800), (.1955, -.060), (.1760, -.040), (.1740, .010), (.1800, .030), (.1935, .040), (.1965, .055), (.1985, .072), (.2060, .0865), (.2125, .0905), (.2158, .0905), (.2168, .0880), (.2145, .0850), (.2030, .0820), (.2020, .058), (.1990, .044), (.1850, .034), (.1795, .012), (.1810, -.036), (.2010, -.058), (.2030, -.0820)][::-1], 120, 'y')
    z = lambda g: g if RS == WS == 1 else g.scale(RS, WS, RS); fl = cut(face)
    if C['rim'].get('inner'): fl = fl + lathe([(.1972, .0672), (.1985, .072), (.2060, .0865), (.2125, .0905), (.2158, .0905), (.2168, .0880)][::-1], 120, 'y').at(0, .0003, 0)      # (the outer lip is turned bright with the face)
    return z(fl), z(cut(~face)), z(bar)


def build(c):
    tr, sw = tyre(); tz = .0175 * min(1, HS * 1.1) if HS < 1 else .0175; word = bent_text(TY['text'], tz, rz(.268)) + bent_text('TUBELESS   RADIAL', tz / 1.4, rz(.268)).rot('y', 180); fc, bk, bar = rim()
    for s, (x, y) in WHEELS.items():
        k = 1 if y > 0 else -1; W = 'wheel_' + s; c.group(W, 'upright_' + s, (x, y, RW), 'wheels', spin='wheel')
        def P(n, g, m, o):
            g = g if n in ('tire', 'rim', 'hub') or RS == WS == 1 else g.scale(RS, WS, RS); g = g if k > 0 else g.flip(); c.add(W + '/' + n, g.at(x, y, RW), m, W, 'wheels', (0, k * o, 0))
        P('tire', tr, 'tread', 1.05); P('tire', sw, 'rubber', 0); 
        P('tire', side_word(word, k), 'tire_mark', 0)
        mt = C['rim'].get('mat', 'alloy'); P('rim', fc, mt, .82); P('rim', bk + bar, C['rim'].get('inner', mt), 0)
        a = [2 * np.pi * (i + .5) / NB for i in range(NB)]
        for i, q in enumerate(a): P('bolt_%d' % (i + 1), (bolt(.0125, .013, False).at(0, 0, .0) + lathe([(.0075, -.030), (.0075, -.003), (.0118, .0), (.0118, .003), (.008, .004)], 16)).rot('x', -90).at(.056 * np.cos(q), .031, .056 * np.sin(q)), 'steel', 1.25)
        dy = 0. if C['rim']['style'] != 'steel' else -.012; at_ = (lambda g: g.at(0, dy, 0)) if dy else (lambda g: g); P('center_cap', at_(lathe([(0, .0495), (.018, .0492), (.0255, .0475), (.0282, .044), (.0282, .036)][::-1], 40, 'y')), 'gloss_black', 1.35); P('center_cap', at_(lathe([(.0205, .0497), (.0215, .0500), (.0225, .0492)][::-1], 40, 'y')), 'satin', 0)
        P('valve', tube(smooth_path([(.196, .048, 0), (.186, .054, 0), (.176, .066, 0)], 5), .0038, 10).rot('y', 36), 'rubber', 1.2); P('valve', cyl(.0042, .010, .001, 10).aim((.177, .065, 0), (.170, .073, 0)).rot('y', 36), 'gloss_black', 0)
        P('hub', lathe([(.012, -.060), (.0265, -.060), (.0265, -.012), (.040, -.008), (.069, -.006), (.071, -.003), (.071, .003), (.069, .005), (.0285, .005), (.0285, .016), (.026, .018), (.018, .018)], 48, 'y'), 'steel', .42); P('hub', bolt(.018, .012, True).rot('x', -90).at(0, .012, 0), 'bolt', 0)
        c.add('upright_%s/bearing' % s, (lathe([(.027, -.075), (.0352, -.075), (.0358, -.072), (.0358, -.040), (.0352, -.037), (.027, -.037)], 40, 'y') if k > 0 else lathe([(.027, -.075), (.0352, -.075), (.0358, -.072), (.0358, -.040), (.0352, -.037), (.027, -.037)], 40, 'y').flip()).at(x, y, RW), 'steel', 'upright_' + s, 'wheels', (0, k * .36, 0))
