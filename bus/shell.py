"""What one sees from outside: the panels, the panes, the lamps, the signs, the mirrors, the wipers and the roof's units."""
import numpy as np
from skin import *
from kit import *
import kit
_off = kit._off


class B:
    """One bus: the registry of its parts, with the bus's own prefix."""
    def __init__(s, S): s.S, s.p, s.c = S, S['prefix'], Car(); s.k = Skin(**S['skin']); s.full = None
    def nm(s, n): return n if n in ('car',) else s.p + '_' + n
    def group(s, n, parent='car', pivot=(0, 0, 0), sys='body', **x): s.c.group(s.nm(n), s.nm(parent), pivot, sys, **x)
    def add(s, n, geo, mat, parent='body', sys='body', out=None, pivot=None, **x):
        if geo is None or not geo.p or not geo.tris(): return
        for q in ('ap', 'bp'):
            if q in x: x[q] = s.nm(x[q])
        if s.nm(n) not in s.c.nodes and pivot is None: lo, hi = geo.bounds(); pivot = (lo + hi) / 2
        s.c.add(s.nm(n), geo, mat, s.nm(parent), sys, out, pivot, **x)


def split(Q, cuts): 
    """A region cut into pieces by polygons: what lies in each, and the rest."""
    out, rest = [], Q
    for c in cuts: out.append(rest.intersection(c)); rest = rest.difference(c)
    return out + [rest]


def paint(b, k, Q):
    """The livery on a region: [(material, polygon)]."""
    r = []; rest = Q
    for m, vw, p in b.S['livery']:
        if vw != k: continue
        c = b.k.view(k, p).intersection(rest); rest = rest.difference(c.buffer(1e-6)); r += [(m, g) for g in polys(c)]
    return r + [('body_a', g) for g in polys(rest)]


def panel(b, name, k, Q, sys='body', out=None, parent='body', t=.014, off=0., pivot=None, mat=None, **x):
    """A painted panel: one plate, its colours meeting without a gap."""
    K = b.k
    for i, g in enumerate(polys(Q)):
        n = name if i == 0 else '%s_%d' % (name, i + 1); G_ = g.buffer(-.0045, join_style=2)
        if G_.is_empty: continue
        L = [(mat, G_)] if mat else paint(b, k, G_)
        for m, q in L: v, nn, f = K.mesh(q, off); b.add(n, Geo(v, f, nn), m, parent, sys, out, pivot, **x)
        for m, q in ([(L[0][0], None)] if len({a for a, _ in L}) == 1 else edges(b, k, G_)): b.add(n, rim(K, G_, t, off, q), m, parent, sys)


def edges(b, k, Q): return [(m, unary_union([g for a, g in paint(b, k, Q.buffer(.004, join_style=2)) if a == m])) for m in {a for a, _ in paint(b, k, Q)}]


def rim(K, Q, t, off=0., only=None):
    """A plate's edge: a small round and the way in; only: the stretch of it inside a polygon."""
    from shapely.geometry import Point
    out = []
    for g in polys(Q):
        for i, r in enumerate([g.exterior, *g.interiors]):
            p = dens(np.array(r.coords)[:-1], .07)
            if only is not None:                       # cut the ring where the colours meet
                z = only.boundary.intersection(r); add = [q for q in getattr(z, 'geoms', [z]) if q.geom_type == 'Point']
                if add: d = np.array([r.project(Point(q)) for q in p]); e = np.array([r.project(q) for q in add]); p = np.array([r.interpolate(q).coords[0] for q in np.unique(np.round(np.r_[d, e], 6))])
            ar = np.sum(p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)); p = p[::-1] if (ar < 0) == (i == 0) else p
            q = [_off(p, -o) for o in (0, .0010, .0014, .0014)]; n = len(p); L = [K.lift(a, off - h) for a, h in zip(q, (0, .0004, .0014, t))]; V = np.vstack(L); j = np.arange(n); jn = (j + 1) % n
            if only is not None: c = (p + np.roll(p, -1, 0)) / 2; m = np.array([only.buffer(1e-5).contains(Point(a)) for a in c]); j, jn = j[m], jn[m]
            T = [np.vstack([np.column_stack([l * n + j, (l + 1) * n + j, (l + 1) * n + jn]), np.column_stack([l * n + j, (l + 1) * n + jn, l * n + jn])]) for l in range(3)]
            if len(j): out.append(Geo(V, np.vstack(T)))
    return join(out)


def pane(b, name, k, Q, inner, clear='pane', out=None, parent='body', t=.007, sys='glass', **x):
    """A bonded pane: its black printed border and the clear part."""
    K = b.k; q = Q.buffer(-.004, join_style=1)
    for g in polys(q.difference(inner)): v, n, f = K.mesh(g); b.add(name, Geo(v, f, n), 'frit', parent, sys, out, **x)
    b.add(name, rim(K, q, t), 'frit', parent, sys)
    for g in polys(q.intersection(inner)): v, n, f = K.mesh(g); b.add(name, Geo(v, f, n) + Geo(v - n * t, f[:, ::-1], -n), clear, parent, sys)


def ring(b, name, Q, w, h, mat, parent, out=None, sys='glass', depth=.012):
    """A raised frame round a region of the skin."""
    q = Q.difference(Q.buffer(-w, join_style=1)); K = b.k; v, n, f = K.mesh(q, h); b.add(name, Geo(v, f, n) + rim(K, q, depth, h), mat, parent, sys, out)


def lamp_round(b, name, k, c, r, mats, D, parent, out, sys='lights', cover='lens_red'):
    """A round lamp: a cup sunk in the body, a bright ring, the light and its cover."""
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False); Q = b.k.view(k, np.column_stack([c[0] + r * np.cos(a), c[1] + r * np.sin(a)]), 1)
    p = b.k.lift(np.array([Q.centroid.coords[0]]))[0]; D = np.array(D, float); fw = lambda g, d: g.aim(p + D * d, p)
    b.add(name, fw(lathe([(0, .003), (r * .60, 0), (r * .82, .012), (r * .97, .050)][::-1], 28), .050), {'L_tail': 'bowl_tail', 'L_brake': 'bowl_brake', 'L_indL': 'bowl_indL', 'L_indR': 'bowl_indR', 'L_rev': 'bowl_rev'}[mats], parent, sys, out)
    b.add(name, fw(lathe([(r * .99, .0), (r * 1.10, .0), (r * 1.12, .006), (r * 1.06, .010), (r * .99, .008), (r * .99, 0)][::-1], 32), .004), 'chrome' if cover != 'lens_red' else 'plastic_sm', parent, sys)
    for i in range(12): q = 2 * np.pi * i / 12; b.add(name, fw(cyl(.0085, .006, .002, 10).at(r * .62 * np.cos(q), r * .62 * np.sin(q), .008), .050), mats, parent, sys)
    b.add(name, fw(cyl(.012, .008, .003, 12).at(0, 0, .004), .050), mats, parent, sys)
    b.add(name, fw(lathe([(0, .056), (r * .5, .0545), (r * .9, .050), (r * .985, .044)][::-1], 32), .050), 'lens' if mats == 'L_rev' else mats.replace('L_', 'cover_'), parent, sys)


def shell(b):
    S, K = b.S, b.k; vt = float(K.v_of(S['band_top'])); vF = float(K.v_of(S.get('front_top', S['band_top'])));     # (the ends' glass may go higher than the flanks')
    vs = K.zs; F = S['front']; R_ = S['rear']
    uf = float(K.side([[S['x_front'], 1.5]])[0, 0]); ur = float(K.side([[S['x_rear'], 1.5]])[0, 0]); W2 = 2 * K.S
    us = np.linspace(-uf - .5, W2 + .5, 260); xs = K._at(np.where(us > K.S, us - W2, us), np.full(260, S['sill'](0)))[:, 0]; SILL = Polygon(np.vstack([[us[0], -1], np.column_stack([us, S['sill'](xs)]), [us[-1], -1]])); b.sill = SILL.union(sbox(-W2, -1, 0, 0)); import shapely.affinity as sa; b.sill = SILL.union(sa.translate(SILL, -W2, 0)); sill = lambda k, *a: b.sill
    faces = {'F': sbox(-uf, vs, uf, vF), 'L': sbox(uf, vs, ur, vt), 'R': sbox(-ur, vs, -uf, vt), 'B': sbox(ur, vs, W2 - ur, vF)}
    holes = []                                              # what the frame behind must leave open
    b.group('chassis', 'car', (0, 0, 0), 'chassis'); b.group('body', 'chassis', (0, 0, 0), 'body')
    out = {'L': (0, .9, 0), 'R': (0, -.9, 0), 'F': (1.1, 0, 0), 'B': (-1.1, 0, 0)}
    # the flanks
    for k in 'LR':
        sg = 'left' if k == 'L' else 'right'; f = faces[k]; doors = [K.view(k, rr(d['x0'], d['z0'], d['x1'], d['z1'], .012)) for d in S['doors'] if d['side'] == k]; b.door_q = getattr(b, 'door_q', []) + doors; low = f
        arch = [K.view(k, archp(x, *S['arch']), .04) for x in S['axles']]; holes += doors + arch; cut = unary_union(doors + arch)
        for i, a in enumerate(arch):
            lip = a.buffer(.032, join_style=1).difference(a).intersection(sbox(-99, vs, 99, vt)); b.add('wheel_arch_%s_%d' % (sg, i + 1), K.panel(lip.difference(unary_union(doors)), .05, .010, .004, 0), 'plastic', 'body', 'body', np.array(out[k]) * 1.2)
            v = K.edge(a.intersection(sbox(-99, vs, 99, vt)), .002, S['inside']['wheel_boxes'][min(i, len(S['inside']['wheel_boxes']) - 1)][2] + .06, flip=True); v = open_below(v); b.add('wheel_arch_%s_%d' % (sg, i + 1), v + two(v), 'undertray', 'body', 'body')
        band = []
        for w in S['panes'][k]:
            q = K.view(k, poly_of(w)).intersection(f); band.append(q); n = 'window_%s_%s' % (sg, w['n']); holes.append(q.buffer(-.045)); cz = w.get('clear', None)
            inner = K.view(k, rr(*cz, .035)) if cz else q.buffer(-.045, join_style=1)
            if w.get('dark'): inner = Polygon()
            pane(b, n, k, q, inner.intersection(q.buffer(-.02)), 'pane' if not w.get('driver') else 'pane_front', out[k])
            for j, h in enumerate(w.get('hop', ())):              # the top windows that open, in their own frames
                hq = K.view(k, rr(*h, .03)); ring(b, '%s_vent_%d' % (n, j + 1), hq, .026, .010, 'frame', 'body', np.array(out[k]) * 1.25); m = K.mesh(hq.buffer(-.02), .004); b.add('%s_vent_%d' % (n, j + 1), Geo(m[0], m[2], m[1]), 'pane', 'body', 'glass')
                c = [(h[0] + h[2]) / 2, h[1] + .055]; b.add('%s_vent_%d' % (n, j + 1), box(.10, .012, .022, .004).at(c[0], 0, 0).at(*(K.lift(K.side([[0, c[1]]], 1 if k == 'L' else -1), -.03)[0] * [0, 1, 1])), 'frame', 'body', 'glass')
        for h in S['grilles'].get(k, ()):
            q = K.view(k, rr(*h['r'], .02)); band.append(q); grille(b, 'grille_%s_%s' % (sg, h['n']), k, q, h['r'], out[k], h.get('step', .036)); holes.append(q)
        rest = f.difference(cut).difference(unary_union(band)).difference(unary_union([sill(k, S['x_rear'] - .4, S['x_front'] + .3)]))
        for i, (n, x0, x1, z0, z1) in enumerate(S['panels'][k]): q = K.view(k, rr(x0, z0, x1, z1, 0)).intersection(rest); rest = rest.difference(q.buffer(1e-5)); panel(b, 'panel_%s_%s' % (sg, n), k, q, 'body', out[k])
        panel(b, 'panel_%s_rest' % sg, k, rest.buffer(-.01).buffer(.01), 'body', out[k])
        for i, (x, z) in enumerate(S['markers'][k]): marker(b, 'side_marker_%s_%d' % (sg, i + 1), k, (x, z), np.array(out[k]) * 1.3)
    # the roof's edge, all the way round, and the roof
    for n, a, c, o in (('left', uf, ur, (0, .7, .4)), ('right', -ur, -uf, (0, -.7, .4)), ('front', -uf, uf, (.8, 0, .4)), ('rear', ur, W2 - ur, (-.8, 0, .4))): panel(b, 'cantrail_' + n, n[0].upper() if n != 'rear' else 'B', sbox(a, vt if n in ('left', 'right') else vF, c, K.vmax + .008).difference(unary_union(b.door_q if n in ('left', 'right') else [])), 'body', o, t=.02, mat='body_a')
    b.add('roof_skin', K.roof(), 'body_a', 'body', 'roof', (0, 0, .9))
    b.faces, b.holes, b.uf, b.ur, b.vt = faces, holes, uf, ur, vt
    front(b, faces['F'], out['F']); rear(b, faces['B'], out['B'])
    allq = sbox(-ur, vs + .02, ur, K.vmax); fr = allq.difference(unary_union([*b.holes, b.sill.buffer(.012)])); m = K.mesh(fr, -.022); b.add('body_frame', Geo(m[0], m[2], m[1]) + Geo(m[0] - m[1] * .02, m[2][:, ::-1], -m[1]), 'body_in', 'body', 'body', (0, 0, 0))
    q = sbox(ur, vs + .1, W2 - ur, K.vmax).difference(unary_union([*b.holes, b.sill.buffer(.012)])); m = K.mesh(q, -.022); b.add('body_frame', Geo(m[0], m[2], m[1]) + Geo(m[0] - m[1] * .02, m[2][:, ::-1], -m[1]), 'body_in', 'body', 'body')


def open_below(g):
    """Without the flat strip along its lowest edge."""
    def f(v, t, n): c = v[t][:, :, 2]; return (v, t[c.max(1) > v[t.ravel()][:, 2].min() + .004], n)
    return Geo.of([f(*q) for q in g.p])


def archp(x, hw, zt, zc, n=22):
    a = np.linspace(0, np.pi, n); return np.vstack([[x + hw, -.2], np.column_stack([x + hw * np.cos(a), zc + (zt - zc) * np.sin(a)]), [x - hw, -.2]])


def only_above(g, z):
    r = []
    for v, t, n in g.p: m = v[t][:, :, 2].min(1) > .19; r.append(Geo(v, t[m]))
    return join(r)


def hood(b, n, lo, hi, mat, parent='body', sys='interior', out=None, r=.03, open_y=0):
    """A box without a bottom: lined on the outside, sprayed black within, so that what it covers is seen from underneath."""
    lo, hi = np.array(lo, float), np.array(hi, float); g = box(*(hi - lo), r).at(*((lo + hi) / 2)); v, t, _ = g.p[0]; c = v[t][:, :, 2].max(1) < lo[2] + .03; e = hi[1] if open_y > 0 else lo[1]; c = c | (np.abs(v[t][:, :, 1] - e).max(1) < .02 + r if open_y else False); g = Geo(v, t[~c]); m = (lo + hi) / 2; b.add(n, g, mat, parent, sys, out); i = Geo((v - m) * (1 - .012 / (hi - lo) * 2) + m, t[~c][:, ::-1]); b.add(n, i, 'undertray', parent, sys)


def two(g): return Geo.of([(v, t[:, ::-1], None if n is None else -n) for v, t, n in g.p])


def poly_of(w): return np.array(w['q'], float) if 'q' in w else rr(*w['r'], w.get('rad', .02))


def grille(b, name, k, Q, r, out, step=.036, mat='net'):
    """An opening with slats, dark behind."""
    K = b.k; ring(b, name, Q.buffer(-.004), .022, .004, 'plastic_sm', 'body', out, 'body', .03); m = K.mesh(Q.buffer(-.01), -.045); b.add(name, Geo(m[0], m[2], m[1]), 'void', 'body', 'body')
    z = r[1] + .035
    while z < r[3] - .03:
        q = K.view(k, rr(r[0] + .015, z, r[2] - .015, z + step * .55, .002)); a = K.mesh(q, 0); v = a[0].copy(); lo = v[:, 2] < z + step * .27; v -= a[1] * np.where(lo, .004, .024)[:, None]; b.add(name, Geo(v, a[2]) + Geo(v - [0, 0, .003], a[2][:, ::-1]), mat, 'body', 'body'); z += step


def marker(b, name, k, c, out, w=.105, h=.036, mat='L_mark'):
    K = b.k; q = K.view(k, rr(c[0] - w / 2, c[1] - h / 2, c[0] + w / 2, c[1] + h / 2, .008)); b.add(name, K.panel(q.buffer(.006), .01, .004, .002, 0), 'plastic_sm', 'body', 'lights', out); b.add(name, K.panel(q, .006, .011, .003, 0), mat, 'body', 'lights')


def tubbed(b, name, k, Q, depth, D, out, cover='lens', parent='body'):
    K = b.k; b.add(name, K.tub(Q.buffer(-.003), depth, D), 'lamp_black', parent, 'lights', out); q = Q.buffer(-.0035); v, n, f = K.mesh(q, .001); b.add(name, Geo(v, f, n) + rim(K, q, .012, .001), cover, parent, 'lights'); b.holes.append(Q)


def bowl(b, name, p, r, D, lamp, mat='reflector', bulb='L_low', parent='body', depth=.055):
    """A reflector with its bulb and bright rim, open toward D."""
    p = np.array(p, float); D = np.array(D, float); f = lambda g: g.aim(p - D * depth, p)
    b.add(name, f(lathe([(r * .16, .002), (r * .45, .010), (r * .75, .026), (r * .96, .052)][::-1], 32)), mat, parent, 'lights'); b.add(name, f(lathe([(r * .95, .050), (r, .056), (r * 1.06, .052), (r * 1.06, .02)][::-1], 32)), 'chrome', parent, 'lights')
    b.add(name, f(lathe([(0, .040), (r * .14, .037), (r * .17, .026), (r * .17, .0)][::-1], 16)), bulb, parent, 'lights')


def led_strip(b, name, k, pts, w, mat, out=None, d=-.012, parent='body'):
    """A light guide just behind the glass."""
    K = b.k; from shapely.geometry import LineString
    p = dens2(np.array(pts, float), .02); q = LineString(K.end(p, k == 'B') if k in 'FB' else K.side(p, 1 if k == 'L' else -1)).buffer(w / 2, cap_style=2); m = K.mesh(q, d); b.add(name, Geo(m[0], m[2], m[1]), mat, parent, 'lights', out)


def dens2(q, step):
    out = [q[:1]]
    for a, b in zip(q[:-1], q[1:]): n = max(1, int(np.ceil(np.hypot(*(b - a)) / step))); out.append(a + (b - a) * np.arange(1, n + 1)[:, None] / n)
    return np.vstack(out)


def front(b, f, out):
    S, K, F = b.S, b.k, b.S['front']; V = lambda p, s=.05: K.view('F', p, s); both = lambda p: [V(p), V(np.array(p) * [-1, 1])]
    used = []
    ws = V(F['screen']); used.append(ws); b.holes.append(ws.buffer(-.04)); ins = ws.buffer(-F.get('frit', .05), join_style=1).intersection(V(rr(-9 if 0 else -K.W, F['screen_low'], K.W, 9 if 0 else F['screen_top'] - .04, .06)))
    pane(b, 'windscreen', 'F', ws, ins, 'pane_front', np.array(out) * 1.3)
    q = ins.intersection(V(rr(-K.W, F['screen_top'] - F.get('tint', .28), K.W, F['screen_top'], .0))); m = K.mesh(q, -.009); b.add('windscreen', Geo(m[0], m[2], m[1]), 'pane_band', 'body', 'glass')
    if F.get('split'): sq = V(rr(-.012, F['screen_low'] - .1, .012, F['screen_top'], 0)).intersection(ws); m = K.mesh(sq, .003); b.add('windscreen_seal', Geo(m[0], m[2], m[1]) + rim(K, sq, .008, .003), 'rubber', 'body', 'glass', np.array(out) * 1.35)
    if F.get('sign_glass') is not None:
        g = V(F['sign_glass']); used.append(g); pane(b, 'sign_glass_front', 'F', g, V(rr(*F['sign'], .02)).buffer(.03), 'pane_front', np.array(out) * 1.3); b.holes.append(g.buffer(-.04))
    for i, (n, p) in enumerate(F['lamps'].items()):
        for sd, q in zip(('left', 'right'), both(p['q'])):
            sg = 1 if sd == 'left' else -1; nm = '%s_%s' % (n, sd); q = q.intersection(f); used.append(q); D = (-1, 0, 0); tubbed(b, nm, 'F', q, p['depth'], D, (np.array(out) + [0, .35 * sg, 0]) * 1.2, p.get('cover', 'lens'))
            for kind, y, z, r, back in p['in']: 
                pt = K.lift(K.end([[sg * y, z]]))[0] - [back, 0, 0]
                if kind == 'low': bowl(b, nm, pt, r, (1, 0, 0), 'low', 'reflector_low', 'L_low')
                elif kind == 'high': bowl(b, nm, pt, r, (1, 0, 0), 'high', 'reflector_high', 'L_high')
                elif kind == 'fog': bowl(b, nm, pt, r, (1, 0, 0), 'fog', 'reflector', 'L_markw')
                elif kind == 'proj': g = lathe([(r, 0), (r, .05), (r * 1.14, .052), (r * 1.14, 0)][::-1], 28); b.add(nm, g.aim(pt - [.05, 0, 0], pt), 'lamp_silver', 'body', 'lights'); b.add(nm, lathe([(0, .068), (r * .5, .064), (r * .98, .046)][::-1], 28).aim(pt - [.05, 0, 0], pt), 'proj_glass', 'body', 'lights'); b.add(nm, cyl(r * .6, .004, .001, 20).aim(pt - [.045, 0, 0], pt), 'L_low', 'body', 'lights')
                elif kind == 'ind':
                    bowl(b, nm, pt, r, (1, 0, 0), 'ind', 'reflector', 'L_ind' + ('L' if sg > 0 else 'R'))
            for a in p.get('amber', ()): qa = V(np.array(a) * [sg, 1]).intersection(q.buffer(-.006)); m = K.mesh(qa, -.004); b.add(nm, Geo(m[0], m[2], m[1]), 'lens_amber', 'body', 'lights')
            for a, w in p.get('drl', ()): led_strip(b, nm, 'F', np.array(a) * [sg, 1], w, 'L_drl')
            for a, w in p.get('indled', ()): led_strip(b, nm, 'F', np.array(a) * [sg, 1], w, 'L_ind' + ('L' if sg > 0 else 'R'))
    rest = f.difference(unary_union(used)).difference(b.sill)
    for n, p, *mt in F['panels']:
        Q = V(p).intersection(rest); rest = rest.difference(Q.buffer(1e-5)); panel(b, 'front_' + n, 'F', Q, 'body', np.array(out) * (1.1 if n == 'flap' else 1), mat=mt[0] if mt else None)
    rest = rest.buffer(-.004).buffer(.004)
    for s, n in ((sbox(0, 0, 99, 99), 'left'), (sbox(-99, 0, 0, 99), 'right')): panel(b, 'front_corner_' + n, 'F', rest.intersection(s), 'body', out)
    for i, (y, z) in enumerate(F.get('top_lamps', ())): lp = K.lift(K.end([[y, z]]))[0]; b.add('front_top_marker_%d' % (i + 1), lathe([(0, .012), (.016, .010), (.022, 0)][::-1], 16).aim(lp - [.001, 0, 0], lp + [1, 0, 0]), 'L_markw', 'body', 'lights', np.array(out) * 1.4)
    if F.get('grille'): from van import grille_front; grille_front(b)
    # the plate, the wipers, the mirrors
    y, z = F['plate']; p = K.lift(K.end([[y, z]]))[0]; g = box(.52, .012, .11, .004); m_ = lambda g, d=0: g.rot('z', 90).at(p[0] + .008 + d, y, z); b.add('plate_front', m_(box(.55, .012, .14, .004)), 'plastic_sm', 'body', 'lights', np.array(out) * 1.5, pivot=(p[0], y, z)); b.add('plate_front', quad_yz(p[0] + .0162, y, z, .52, .11), 'plate_f', 'body', 'lights')
    for i, w in enumerate(F['wipers']): wiper(b, 'wiper_%s' % ('left' if i == 0 else 'right'), w, np.array(out) * 1.5)
    for sd, sg in (('left', 1), ('right', -1)): mirror(b, sd, sg, F['mirror'][sd], out)


def quad_yz(x, y, z, w, h, sg=1):
    """A flat face for a picture, looking forward (sg 1) or back."""
    v = np.array([[x, y - w / 2, z - h / 2], [x, y + w / 2, z - h / 2], [x, y + w / 2, z + h / 2], [x, y - w / 2, z + h / 2]]); t = np.array([[0, 1, 2], [0, 2, 3]]); return Geo(v, t if sg > 0 else t[:, ::-1])


def wiper(b, name, w, out):
    """The arm from its spindle to the blade's middle; the blade lies along the glass."""
    K = b.k; on = lambda q, d: K.lift(K.end([q]), d)[0]; piv = on(w['p'], .02); mid = np.array(w['a'], float); end = np.array(w['b'], float); hinge = w.get('hinge', 1); n = K.normal(*K.end([w['p']]).T)[0]
    b.group(name, 'body', piv, 'glass', wipe=w.get('sweep', 60) * np.pi / 180, axis=tuple(n)); P = lambda t, d: on(mid + (end - mid) * t, d); mm = P(.5, .045)
    b.add(name + '_arm', cyl(.022, .035, .004, 16).aim(piv - n * .02, piv + n) + tube([piv + n * .012, piv + n * .035, piv * .75 + mm * .25 + n * .012, piv * .4 + mm * .6 + n * .01, mm], .0085, 8), 'plastic_sm', name, 'glass', out)
    b.add(name + '_arm', tube([piv + n * .012 + [0, .022, 0], piv * .4 + mm * .6 + n * .004 + [0, .02, 0], mm], .005, 6), 'plastic_sm', name, 'glass')
    b.add(name + '_blade', tube([P(t, .030 + .010 * np.sin(np.pi * t)) for t in np.linspace(.06, .94, 9)], .0075, 6), 'plastic_sm', name, 'glass', out); b.add(name + '_blade', sweep([P(t, .010) for t in np.linspace(0, 1, 14)], [(-.003, -.008), (.003, -.008), (.004, .012), (-.004, .012)], up=n), 'rubber', name, 'glass')
    for t in (.08, .3, .5, .7, .92): b.add(name + '_blade', box(.012, .012, .024, .002).at(*P(t, .02)), 'plastic_sm', name, 'glass')


def mirror(b, sd, sg, m, out):
    """A mirror that hangs forward of the corner on its arm: the arm, the housing, two glasses."""
    n = 'mirror_' + sd; a = [np.array(q, float) * [1, sg, 1] for q in m['arm']]; c = np.array(m['c'], float) * [1, sg, 1]; w, h, d = m['size']; b.group(n, 'body', a[0], 'glass')
    P = bend(a, m.get('bend', .06), 8); s = np.linspace(0, 1, len(P)); b.add(n + '_arm', sweep(P, rrect(m['tube'][0], m['tube'][1], min(m['tube']) * .45, 4), up=(0, 1, 0), scale=1.15 - .3 * s), m.get('mat', 'plastic_sm'), n, 'glass', (.5, .5 * sg, 0)); b.add(n + '_arm', cyl(.035, .03, .005, 18).aim(a[0] - (a[1] - a[0]) / np.linalg.norm(a[1] - a[0]) * .015, a[1]), 'plastic', n, 'glass')
    # the housing: a rounded shell, open toward the driver
    def F(Pt):
        q = np.abs(Pt / [d / 2, w / 2, h / 2]); r = (np.maximum(q, 0) ** 3.4).sum(1) ** (1 / 3.4) - 1; g = r * min(w, h, d) / 2; return smax(g, -(Pt[:, 0] + d * .30), .004)
    H = solid(F, (-d / 2 - .02, -w / 2 - .02, -h / 2 - .02), (d / 2 + .02, w / 2 + .02, h / 2 + .02), .011, .35); tn = m.get('turn', 12) * -sg; place = lambda g: g.rot('z', tn).at(*c); b.add(n + '_housing', place(H), m.get('mat', 'plastic_sm'), n, 'glass', (.7, .7 * sg, 0))
    gl = lambda zc, hh, o: ext(rrect(w * .84, hh, .03, 5), .003, .0008, axis='x').at(-d * .30 - o, 0, zc); b.add(n + '_glass', place(gl(h * .12, h * .60, .004)), 'mirror', n, 'glass', (.4, .7 * sg, 0)); b.add(n + '_glass_wide', place(gl(-h * .33, h * .20, .004)), 'mirror', n, 'glass', (.4, .7 * sg, 0))


def rear(b, f, out):
    S, K, F = b.S, b.k, b.S['rear']; V = lambda p, s=.05: K.view('B', p, s); used = []; b.group('rear', 'body', (0, 0, 0), 'body')
    if F.get('window') is not None:
        g = V(F['window']).difference(unary_union([V(np.array(p['q']) * [q, 1]) for p in F['lamps'].values() for q in (1, -1)])); used.append(g); ins = V(rr(*F['clear'], .05)) if F.get('clear') else Polygon(); s = V(rr(*F['sign'], .015)); pane(b, 'rear_window', 'B', g, unary_union([ins, s.buffer(.012)]), 'pane', np.array(out) * 1.2); b.holes += [ins.buffer(.01), s.buffer(.01)]
    for n, p in F['lamps'].items():
        for sd, sg in (('left', 1), ('right', -1)):
            nm = 'tail_%s_%s' % (n, sd); L = 'L' if sg > 0 else 'R'; q = V(np.array(p['q']) * [sg, 1]).intersection(f)
            if p.get('round'):
                used.append(q); m = K.mesh(q.buffer(-.004), -.012); b.add(nm, Geo(m[0], m[2], m[1]) + rim(K, q.buffer(-.004), .01, -.012), 'lamp_black', 'body', 'lights', np.array(out) * 1.2); b.holes.append(q)
                for kind, y, z, r in p['round']: lamp_round(b, nm, 'B', (sg * y, z), r, {'tail': 'L_tail', 'brake': 'L_brake', 'ind': 'L_ind' + L, 'rev': 'L_rev', 'fog': 'L_tail'}[kind], (1, 0, 0), 'body', None, cover={'tail': 'lens_red', 'brake': 'lens_red', 'fog': 'lens_red', 'ind': 'lens_amber', 'rev': 'lens'}[kind])
            else:
                used.append(q); tubbed(b, nm, 'B', q, p.get('depth', .05), (1, 0, 0), np.array(out) * 1.2, p.get('cover', 'lens_smoke'))
                for kind, pts, w in p['strips']: led_strip(b, nm, 'B', np.array(pts) * [sg, 1], w, {'tail': 'L_tail', 'brake': 'L_brake', 'ind': 'L_ind' + L, 'rev': 'L_rev'}[kind], d=-.016)
    for h in F.get('grilles', ()): q = V(rr(*h['r'], .02)); used.append(q); grille(b, 'rear_grille_' + h['n'], 'B', q, h['r'], np.array(out) * 1.15, h.get('step', .036)); b.holes.append(q)
    rest = f.difference(unary_union(used)).difference(b.sill)
    for n, p, *mt in F['panels']: Q = V(p).intersection(rest); rest = rest.difference(Q.buffer(1e-5)); panel(b, 'rear_' + n, 'B', Q, 'body', np.array(out) * (1.25 if 'engine' in n else 1), mat=mt[0] if mt else None)
    rest = rest.buffer(-.004).buffer(.004)
    for s, n in ((sbox(-99, 0, K.S, 99), 'left'), (sbox(K.S, 0, 99, 99), 'right')): panel(b, 'rear_corner_' + n, 'B', rest.intersection(s), 'body', out)
    for y, z, w, h in F.get('hazard', ()):
        for sg in (1, -1): p = K.lift(K.end([[sg * y, z]], True))[0]; b.add('rear_stripes_%s' % ('left' if sg > 0 else 'right'), quad_yz(p[0] - .004, sg * y, z, w, h, -1), 'hazard', 'body', 'body', np.array(out) * 1.4, pivot=(p[0], sg * y, z))
    y, z = F['plate']; p = K.lift(K.end([[y, z]], True))[0]; b.add('plate_rear', box(.012, .55, .14, .004).at(p[0] - .008, y, z), 'plastic_sm', 'body', 'lights', np.array(out) * 1.5, pivot=(p[0], y, z)); b.add('plate_rear', quad_yz(p[0] - .0162, y, z, .52, .11, -1), 'plate_b', 'body', 'lights')
    for sg in (1, -1): b.add('plate_lamp', box(.03, .05, .02, .004).at(p[0] - .02, y + sg * .16, z + .09), 'L_plate', 'body', 'lights', np.array(out) * 1.5)


def signs(b):
    """The line's number and where it goes: a black box with a face of LEDs."""
    for n, (mat, k, r, d) in b.S['signs'].items():
        K = b.k; c = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2); w, h = r[2] - r[0], r[3] - r[1]
        if k in 'FB': p = K.lift(K.end([c], k == 'B'))[0]; sg = 1 if k == 'F' else -1; x = p[0] - sg * d; g = quad_yz(x, c[0], c[1], w, h, sg); bx = box(.05, w + .05, h + .04, .006).at(x - sg * .028, c[0], c[1])
        else: sg = 1 if k == 'L' else -1; y = sg * (K.W - d); v = np.array([[r[0], y, r[1]], [r[2], y, r[1]], [r[2], y, r[3]], [r[0], y, r[3]]]); t = np.array([[0, 1, 2], [0, 2, 3]]); g = Geo(v, t[:, ::-1] if sg > 0 else t); bx = box(w + .04, .04, h + .04, .006).at(c[0], y - sg * .023, c[1]); x = c[0]
        cen = (x, c[0], c[1]) if k in 'FB' else (c[0], y, c[1]); b.add(n, bx, 'plastic_sm', 'body', 'signs', {'F': (1.2, 0, 0), 'B': (-1.0, 0, 0), 'L': (0, .8, 0), 'R': (0, -.8, 0)}[k], pivot=cen, face=[w, h]); b.add(n, g, mat, 'body', 'signs')


def roof_units(b):
    """The air conditioning, the hatches, the aerials; on an electric bus the battery cases."""
    z = b.k.zc + b.k.R + .0
    for u in b.S['roof']:
        x0, x1, w, h, n = u['x0'], u['x1'], u['w'], u['h'], u['n']; r = u.get('r', .12); e0, e1 = u.get('slope', (.45, .45))
        def F(P):                                    # a moulded cover: long sloping ends, round shoulders
            x, y, q = P.T; t = h * np.minimum(sstep(x0, x0 + e0, x) if e0 else 1, sstep(x1, x1 - e1, x) if e1 else 1); s = np.abs(y) - w / 2 + (q * .25 if u.get('taper', 1) else 0); return smax(smax(q - t, s, r), smax(x0 - x, x - x1, .02), .05)
        if u['kind'] == 'cover':
            v, t = surf.mesh(lambda P: F(P - [0, 0, z]), (x0 - .06, -w / 2 - .06, z - .05), (x1 + .06, w / 2 + .06, z + h + .06), .032, 3); keep = v[t][:, :, 2].min(1) > z - .045; g = kit.thin(v, t[keep], lambda P: F(P - [0, 0, z]), .10); b.add(n, g, u.get('mat', 'roof_grey'), 'body', 'roof', (0, 0, 1.3))
            for i, (a, y, l, bb) in enumerate(u.get('vents', ())):
                top = z + h - .012; k = np.arange(0, l, .034); b.add('%s_grille_%d' % (n, i + 1), box(l + .03, bb + .03, .02, .004).at(a + l / 2, y, top + .006), 'void', 'body', 'roof', (0, 0, 1.5)); b.add('%s_grille_%d' % (n, i + 1), join([box(.012, bb, .016, .002).rot('y', 30).at(a + q + .01, y, top + .022) for q in k]) + ext(rrect(l + .05, bb + .05, .02), .02, .004, holes=[rrect(l, bb, .012)]).at(a + l / 2, y, top + .012), 'net', 'body', 'roof')
            for i, (a, y, rr_) in enumerate(u.get('fans', ())):
                top = z + h - .004; q = np.linspace(rr_ * .22, rr_, 6); b.add('%s_fan_%d' % (n, i + 1), cyl(rr_ * 1.04, .012, .002, 36).at(a, y, top - .002), 'void', 'body', 'roof', (0, 0, 1.6)); b.add('%s_fan_%d' % (n, i + 1), join([tube(np.column_stack([a + w_ * np.cos(np.linspace(0, 6.283, 36, endpoint=False)), y + w_ * np.sin(np.linspace(0, 6.283, 36, endpoint=False)), np.full(36, top + .022)]), .0035, 5, closed=True) for w_ in q] + [tube([(a - rr_ * np.cos(g_), y - rr_ * np.sin(g_), top + .02), (a + rr_ * np.cos(g_), y + rr_ * np.sin(g_), top + .02)], .004, 5) for g_ in (.4, 1.45, 2.5)] + [lathe([(rr_ * 1.0, 0), (rr_ * 1.0, .026), (rr_ * 1.09, .024), (rr_ * 1.12, 0)][::-1], 36).at(a, y, top)]), 'net', 'body', 'roof')
        elif u['kind'] == 'hatch':
            b.add(n, ext(rrect(x1 - x0, w, .06, 5), h, .012, steps=3).at((x0 + x1) / 2, 0, z - .005), u.get('mat', 'roof_grey'), 'body', 'roof', (0, 0, 1.2)); b.add(n, ext(rrect(x1 - x0 - .16, w - .16, .04, 5), .012, .005).at((x0 + x1) / 2, 0, z + h - .006), 'roof_grey', 'body', 'roof')
        elif u['kind'] == 'box':
            b.add(n, ext(rrect(x1 - x0, w, .04, 4), h, .02, steps=3).at((x0 + x1) / 2, u.get('y', 0), z - .02), u.get('mat', 'roof_grey'), 'body', 'roof', (0, 0, 1.2 + .1 * (u.get('y', 0) > 0)))
            for q in np.arange(x0 + .18, x1 - .1, .34): b.add(n, box(.03, w - .1, .012, .003).at(q, u.get('y', 0), z - .02 + h), u.get('mat', 'roof_grey'), 'body', 'roof')
            for sx in (x0 + .06, x1 - .06):
                for sy in (-1, 1): b.add(n, bolt(.012, .009).at(sx, u.get('y', 0) + sy * (w / 2 - .06), z - .02 + h), 'zinc', 'body', 'roof')
    for i, (x, y) in enumerate(b.S.get('aerials', ())): b.add('aerial_%d' % (i + 1), lathe([(.035, 0), (.030, .02), (.010, .045), (.004, .06), (.0025, .34), (0, .345)], 14).at(x, y, z), 'plastic_sm', 'body', 'roof', (0, 0, 1.4))
