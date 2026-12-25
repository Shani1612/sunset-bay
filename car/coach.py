"""The outside of a car on its drawn surface (hull.py): the surface cut into panels with real gaps, what is fixed to them, doors, glass and lamps.
Everything is found from the drawing's cells (car/<name>/lines.py): the same code builds every car. What a car has besides (spec.py, 'coach'):
  back    hatch | lid (a boot) | barn (two doors) | bed (a pickup's tailgate)
  doors   F, R (hinged), S (a sliding door instead of R)"""
from kit import *
import os, pickle, hashlib, hull, surf
from surf import split, weld, compact, _chunks
from spec import C as SP, CAR
from pts import *
H = hull.get(); M = hull.M; HERE = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(HERE, '.cache', CAR); CO = SP.get('coach', {}); BACK = CO.get('back', 'hatch'); LEN, WID, HIGH, WB = M.SIZE; W2 = WID / 2
G2, RI = .00175, .0014; ROLL = [(0, 0), (.0007, .0002), (.0012, .0007), (.0014, .0015), (.0014, .014)]; mid = lambda q: np.abs(q[:, 1]) < 1e-5; Z = np.array([0, 0, 1.])
B_, F_ = H.body, H.F; XN, XT = H.x1, H.x0
BELT = float(np.median(np.vstack(H.d['side']['cells']['GF'])[:, 1].min())) if 'GF' in H.d['side']['cells'] else .95


# ---------------------------------------------------------------- the cells as signed distances
from skimage.measure import approximate_polygon
Q_ = {}
def smooth_cells(L, a=.006, b=.012):
    from shapely.ops import unary_union; from shapely.geometry import Polygon
    p = unary_union([Polygon(q).buffer(0) for q in L]).buffer(a, 16).buffer(-a - b, 16).buffer(2 * b, 16).buffer(-b, 16); return [np.array(g.simplify(.0002).exterior.coords)[:-1] for g in (p.geoms if p.geom_type != 'Polygon' else [p]) if g.area > .01]
def polys(v, n):
    if (v, n) not in Q_ and n == 'hood' and v == 'top' and n in H.d[v]['cells']: Q_[(v, n)] = smooth_cells([q for q, _ in H.cell(v, n)])
    if (v, n) not in Q_: Q_[(v, n)] = [approximate_polygon(np.vstack([q, q[:1]]), .00025)[:-1] for q, _ in H.cell(v, n)] if n in H.d[v]['cells'] else []
    return Q_[(v, n)]
def has(v, n): return bool(polys(v, n))
IJ = dict(side=(0, 2), top=(0, 1), front=(1, 2), rear=(1, 2))
def cell(v, n):
    """P -> distance to a cell in one view (its two halves are taken as one)."""
    Q = polys(v, n)
    if not Q: return lambda P: np.full(len(P), 9.)
    def f(P): i, j = IJ[v]; U = np.column_stack([np.abs(P[:, i]) if i == 1 else P[:, i], np.abs(P[:, j]) if j == 1 else P[:, j]]); return np.minimum.reduce([poly_sd(q, U) for q in Q])
    return f
def nm(P, F=F_): g = np.column_stack([_chunks(F, P + d, 40000) - _chunks(F, P - d, 40000) for d in np.eye(3) * .0012]); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def turn_w(P):
    """How much the surface looks along the car (1) rather than sideways (0) near a point."""
    n = nm(P, H.F); a = np.abs(n[:, 0]) / np.maximum(np.abs(n[:, 0]) + np.abs(n[:, 1]), 1e-6); return sstep(.30, .62, a)
def both_(end, n, side=None):
    """A cell that runs round a corner: the end view's outline where the surface looks forward (or back), the side view's where it looks sideways."""
    a, b = cell(end, n), cell('side', side or n)
    if not has('side', side or n): return a
    if not has(end, n): return b
    def f(P): w = turn_w(P); return np.where(w > .999, 0, 1 - w) * b(P) + w * a(P)
    return f
def wrap_(end, n):
    """A lamp that runs round the corner: the end view's outline, its outermost edge moved to where the side view has the lamp end."""
    if not has(end, n) or not has('side', n): return both_(end, n)
    c = cell(end, n); a = [(np.abs(q) if q[:, 0].mean() < 0 else q, 1) for q in polys(end, n)]; al = np.vstack([q for q, _ in a]); z = np.linspace(al[:, 1].min() + .002, al[:, 1].max() - .002, 160); lo, hi = hull.span(a, 1, z); k = np.isfinite(lo); sd_ = [(q, 1) for q in polys('side', n)]; sl = np.vstack([q for q, _ in sd_]); zs = np.linspace(sl[:, 1].min() + .002, sl[:, 1].max() - .002, 160); x0, x1 = hull.span(sd_, 1, zs); m = np.isfinite(x0); fr = end == 'front'; xe = x0 if fr else x1
    if hi[k].max() < WID / 2 - .20: return both_(end, n)
    def f(P): y = np.abs(P[:, 1]); a_, b_ = np.interp(P[:, 2], z[k], lo[k]), np.interp(P[:, 2], z[k], hi[k]); Q = P.copy(); Q[:, 1] = np.minimum(y, np.maximum(b_ - .014, (a_ + b_) / 2)); e = np.interp(P[:, 2], zs[m], xe[m]); return np.maximum(np.maximum(c(Q), (e - P[:, 0]) * (1 if fr else -1) - CO.get('lamp_back', 0) * fr), (y - b_ - .022) * .9)
    return f
def lower_(end): return lambda P: P[:, 2]


# ---------------------------------------------------------------- the cut
E_ = 'front', 'rear'; un = lambda *f: (lambda P: np.minimum.reduce([g(P) for g in f])); neg = lambda f: (lambda P: -f(P)); inter = lambda *f: (lambda P: np.maximum.reduce([g(P) for g in f]))
hx = CO.get('fender', None)
def fender_(P):
    """The front wing ends behind the door's front edge."""
    q = np.vstack(polys('side', 'FD')); z = np.linspace(q[:, 1].min(), q[:, 1].max(), 60); a, b = hull.span([(p, 1) for p in polys('side', 'FD')], 1, z); m = np.isfinite(b); zb = min(BELT - .02, z[m].max()); e = np.interp(np.minimum(P[:, 2], zb), z[m], b[m]); return e - .012 + np.maximum(P[:, 2] - zb, 0) * CO.get('fender_tip', 2.2) - P[:, 0]
seam = CO.get('sill', None)
def low_edge(x):
    """How far out the body comes right down to its lower edge."""
    if not hasattr(low_edge, 't'):
        X = np.arange(XT - .02, XN + .02, .02); y = np.arange(W2 + .02, .1, -.005); x_, y_ = np.meshgrid(X, y, indexing='ij'); f = F_(np.column_stack([x_.ravel(), y_.ravel(), H.under(x_.ravel()) + .016])).reshape(x_.shape) < 0; low_edge.t = X, nd_g(np.where(f.any(1), y[f.argmax(1)], .1))
    return np.interp(x, *low_edge.t)
PANELS = [('under', lambda P: P[:, 2] - H.under(P[:, 0]) - .010, lambda P, n: P[:, 2] < H.under(P[:, 0]) + .08, 0),
          ('under', lambda P: np.abs(P[:, 1]) - low_edge(P[:, 0]) + .035, lambda P, n: (P[:, 2] < H.under(P[:, 0]) + .10) & (n[:, 2] < -.6), 0),      # and what looks down, but for a narrow lip
          ('arch', lambda P: H.wheelwell(P, .0005), lambda P, n: np.abs(P[:, 2]) < 2.6 * H.wheel, 0),
          ('hood', inter(cell('top', 'hood'), neg(cell('front', 'nothood'))) if has('front', 'nothood') else cell('top', 'hood'), lambda P, n: (P[:, 0] > CO.get('hood_x', .3)) & (n[:, 2] > .15), G2)]
PANELS += [('FD', cell('side', 'FD'), lambda P, n: (P[:, 1] > .35) & (n[:, 1] > CO.get('door_n', .15)), G2)] + ([('RD', cell('side', 'RD'), lambda P, n: (P[:, 1] > .35) & (n[:, 1] > CO.get('door_n', .15)), G2)] if has('side', 'RD') else [])
if has('side', 'fuel'): PANELS.append(('fuel', cell('side', 'fuel'), lambda P, n: P[:, 1] > .4, .0013))
if has('top', 'spoiler') and has('rear', 'spoiler'): PANELS.append(('spoiler', un(inter(cell('top', 'spoiler'), lambda P: CO.get('spoiler_z', HIGH * .80) - P[:, 2]), cell('rear', 'spoiler')), lambda P, n: (P[:, 0] < XT + .9) & (P[:, 2] > HIGH * .74) & ((n[:, 2] > .3) | (n[:, 0] < -.3)), .0012))
if has('side', 'bedside'): PANELS += [('bedtop', lambda P: 0 * P[:, 0] - 1, lambda P, n: (P[:, 2] > CO['bed_z'][1] - .08) & (P[:, 0] < CO['bed'][1] + .02) & (P[:, 0] > CO['bed'][0]) & (np.abs(P[:, 1]) < CO['bed_y'] - .002) & (n[:, 2] > .4), 0)]                 # a pickup: open above; its sides stand clear of the cab
PANELS.append(('gate', (un(both_('rear', 'gate'), cell('rear', 'bar')) if BACK != 'barn' else inter(both_('rear', 'gate'), lambda P: P[:, 2] - CO.get('gate_top', HIGH - .065))) if BACK != 'lid' else un(both_('rear', 'gate'), inter(cell('top', 'gate'), lambda P: CO.get('gate_z', HIGH * .71) - P[:, 2])), lambda P, n: (P[:, 0] < XT + CO.get('gate_x', 1.0)) & ((n[:, 0] < (-.12 if BACK != 'lid' else .35)) | (n[:, 2] > .5) | ((BACK == 'hatch') & (n[:, 2] < -.5))) & ((BACK != 'barn') | (n[:, 0] < -.30)), G2))
PANELS += [('fbump', both_('front', 'fbump'), lambda P, n: P[:, 0] > XF - .05, .0014), ('rbump', both_('rear', 'rbump') if not CO.get('step') else un(both_('rear', 'rbump'), lambda P: np.maximum(P[:, 2] - CO['step'][1], P[:, 0] - CO['step'][0])), lambda P, n: P[:, 0] < XR + .05, .0014)]
if has('side', 'bedside'): PANELS.append(('bedside', un(cell('side', 'bedside'), lambda P: np.maximum(np.maximum(P[:, 0] - CO['bed'][0] + .03, .690 - P[:, 1]), .79 - P[:, 2])), lambda P, n: (P[:, 0] < CO['bed'][1] + .08) & (P[:, 1] > .30) & ((np.abs(n[:, 0]) < .97) | (P[:, 0] < XT + .4)), .0045))
PANELS += [('sill', lambda P: np.maximum(P[:, 2] - CO.get('sill_z', .30), np.abs(P[:, 0]) - WB / 2 + H.arch[0][2] - .01), lambda P, n: P[:, 2] < CO.get('sill_z', .30) + .08, .0010), ('fender', fender_, lambda P, n: P[:, 0] > .3, G2), ('roof', inter(cell('top', 'roof'), lambda P: CO.get('roof_z', HIGH * .74) - P[:, 2]), lambda P, n: (P[:, 2] > HIGH * .74) & (n[:, 2] > .3), .0045)]
sd = lambda P, n: (P[:, 1] > .30) & (P[:, 2] > BELT - .12) & (n[:, 1] > .1)
def _screen():
    """The windscreen's outline from above, its foot where the profile turns level (from the front the bonnet hides it)."""
    from shapely.geometry import Polygon
    Q = max(polys('top', 'wind'), key=lambda q: np.ptp(q, 0).prod()); Q = ring(Q, 500); x = np.arange(np.interp(.5, [0, 1], [Q[:, 0].min(), Q[:, 0].max()]), Q[:, 0].max() + .02, .004); g = np.gradient(nd_g(H.top_(x)), x); m = g > .45 * np.median(g[:len(g) // 2]); foot = x[np.argmax(m)] if m.any() else Q[:, 0].max(); y = np.linspace(0, np.abs(Q[:, 1]).max() - .002, 80); xb = hull.span([(Q, 1)], 1, y)[1]; d = min(0, foot + .006 - np.nanmax(xb)); k = np.isfinite(xb); q = Q.copy(); q[:, 0] = np.minimum(q[:, 0], np.interp(np.abs(q[:, 1]), y[k], xb[k]) + d); p = Polygon(q).buffer(0); return np.array((max(p.geoms, key=lambda z: z.area) if p.geom_type != 'Polygon' else p).exterior.coords)[:-1]
def nd_g(v):
    from scipy.ndimage import gaussian_filter1d; return gaussian_filter1d(v, 2, mode='nearest')
def ring(Q, n, d=0.):
    q = np.vstack([Q, Q[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; k = np.r_[True, np.diff(s) > 1e-9]; u = np.linspace(0, s[-1], n, endpoint=False); p = np.column_stack([np.interp(u, s[k], q[k][:, i]) for i in range(Q.shape[1])])
    return inset(p, d, n) if d else p
WT = _screen(); WG = lambda P: poly_sd(WT, np.column_stack([P[:, 0], np.abs(P[:, 1])]))
_t = [q for q in polys('rear', 'tail')]; _g = polys('rear', 'gate')
def _share():
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    a, b = [unary_union([Polygon(q).buffer(0) for q in z]) for z in (_t, _g)]; return a.intersection(b).area / max(a.area, 1e-9)
if _t and _g and _share() < .15 and BACK != 'lid': _tail = inter(wrap_('rear', 'tail'), neg([p[1] for p in PANELS if p[0] == 'gate'][0]))         # lamps that only touch the back door end at its edge
else: _tail = wrap_('rear', 'tail')
FEATURES = [('wglass', WG, lambda P, n: (P[:, 0] > 0) & (P[:, 2] > BELT - .15) & (n[:, 0] > .12), .0014)] + ([('rglass', cell('rear', 'rwin'), lambda P, n: (P[:, 0] < XT + CO.get('rglass_x', 1.6)) & (P[:, 2] > BELT - .15) & (n[:, 0] < -.12), .0014)] if has('rear', 'rwin') else [])
FEATURES += [(k, cell('side', k), sd, .0008) for k in ('GF', 'GR', 'GX', 'GQ') if has('side', k)] + [('trim', un(*[cell('side', k) for k in ('dlo_f', 'dlo_r', 'sail', 'dlo_q') if has('side', k)]), sd, .0006)]
FEATURES += [('head', wrap_('front', 'head'), lambda P, n: (P[:, 0] > XF - .15) & (P[:, 2] > .35), .0012), ('tail', _tail, lambda P, n: P[:, 0] < XR + .15, .0012)]
if has('rear', 'bar'): FEATURES.append(('bar', cell('rear', 'bar'), lambda P, n: P[:, 0] < XR - .2, .0010))
FEATURES += [(k, cell('front', k), lambda P, n: P[:, 0] > CO.get('front_x', XF + .1), g) for k, g in (('ugrille', 0), ('mouth', 0), ('fog', 0), ('strip', .0008), ('vent', 0)) if has('front', k)]
if has('rear', 'reflector'): FEATURES.append(('reflector', cell('rear', 'reflector'), lambda P, n: (P[:, 0] < XR) & (n[:, 0] < -.1), .0008))
if has('rear', 'valance'): FEATURES.append(('valance', cell('rear', 'valance'), lambda P, n: (P[:, 0] < XR) & (n[:, 0] < -.05), .0006))
if has('front', 'lip'): FEATURES.append(('lipf', cell('front', 'lip'), lambda P, n: (P[:, 0] > XF) & (P[:, 2] < .5), .0006))
def arch_band(P):
    """The arches are built closer to the tyres than drawn: the plastic round them goes on inwards to their edge."""
    d = np.full(len(P), 9.)
    for (ax, az, r), n in zip(H.arch, ('arch_f', 'arch_r')):
        if has('side', n): q = np.vstack(polys('side', n)); e = np.hypot(q[:, 0] - ax, q[:, 1] - az)[q[:, 1] > az + .1]; d = np.minimum(d, np.hypot(P[:, 0] - ax, P[:, 2] - az) - np.percentile(e, 90) - .012)
    return d
if has('side', 'clad'): _gc = [p[1] for p in PANELS if p[0] == 'gate'][0]; FEATURES.append(('clad', un(cell('side', 'clad'), arch_band, *([lambda P: np.maximum(P[:, 2] - CO['clad_low'][1], P[:, 0] - CO['clad_low'][0])] if 'clad_low' in CO else [])), lambda P, n: (P[:, 1] > .4) & (n[:, 1] > .1) & ((P[:, 0] > XT + .4) | (_gc(P) > 0)), .0006))
if has('top', 'sun'): FEATURES.append(('sun', cell('top', 'sun'), lambda P, n: P[:, 2] > HIGH * .8, .0016))
_wy = float(np.vstack(polys('top', 'wind'))[:, 1].max()); _hx = float(np.vstack(polys('top', 'hood'))[:, 0].min())
FEATURES.append(('cowl', inter(neg(cell('top', 'hood')), lambda P: -WG(P) - .008, lambda P: np.abs(P[:, 1]) - _wy + .004, lambda P: CO.get('cowl_x', _hx - .30) - P[:, 0], lambda P: P[:, 2] - BELT - .22), lambda P, n: (P[:, 0] > 0) & (P[:, 2] > BELT - .25) & (n[:, 2] > .15) & (P[:, 0] < _hx + .30), 0))
WHOLE = ('head', 'wglass', 'ugrille', 'mouth', 'fog', 'cowl', 'strip', 'vent', 'sun') + (() if BACK == 'lid' else ()); PN, FN = [p[0] for p in PANELS], [f[0] for f in FEATURES]


def cut(h=.0085):
    F = F_; v, t = surf.mesh(F, (XT - .04, -.03, .06), (XN + .04, W2 + .05, HIGH + .05), h, 3); tag = np.zeros(len(t), int); v[np.abs(v[:, 1]) < 2e-4, 1] = 0; v, t, tag, s = split(v, t, tag, v[:, 1] + 0.); t = t[s > 0]; v, t, _ = compact(v, t); v[:, 1] = np.maximum(v[:, 1], 0); tag = np.zeros(len(t), int); n = nm(v, F)
    for name, phi, where, g in PANELS + FEATURES:
        w = where(v, n) if len(n) == len(v) else None
        if len(n) < len(v): n = np.vstack([n, nm(v[len(n):], F)]); w = where(v, n)
        val = np.full(len(v), 9.); val[w] = _chunks(phi, v[w], 20000)
        for l in ([0., RI] if g == 0 else [-g - RI, -g, g, g + RI]):
            if len(val) < len(v): new = v[len(val):]; k = nm(new, F); n = np.vstack([n, k]); e = np.full(len(new), 9.); wn = where(new, k); wn.any() and e.__setitem__(wn, _chunks(phi, new[wn], 20000)); val = np.r_[val, e]
            ph = val - l; ph[np.abs(ph) < 2e-6] = 2e-6; v, t, tag, _ = split(v, t, tag, ph, (val < 8)[t].all(1))
    v, t, tag = weld(v, t, tag, eps=2e-6); n = nm(v, F); c = v[t].mean(1); nc = n[t].mean(1); res = {}
    def label(L):
        lab = np.full(len(t), -1); st = np.zeros(len(t), bool); ro = np.zeros(len(t), bool)
        for i, (name, phi, where, g) in enumerate(L):
            w = where(c, nc); ph = np.full(len(c), 9.); ph[w] = _chunks(phi, c[w], 20000); free = (lab < 0) & ~st; hit = free & (ph < g); s_ = hit & (ph > -g); lab[hit] = i; st |= s_; ro |= free & (ph > g) & (ph < g + RI)
            if g: ro |= hit & (ph < -g) & (ph > -g - RI)
        return lab, st, ro
    A, sa, ra = label(FEATURES); B, sb, rb = label(PANELS); wh = np.isin(A, [i for i, f in enumerate(FN) if f in WHOLE]) & ~sa; sb &= ~wh; rb &= ~wh; ok = ~(sa | sb | ra | rb); left = ok; near = inside = np.zeros(len(t), bool)
    if 'fuel' in PN: near = (np.abs(cell('side', 'fuel')(c)) < .004) & (c[:, 1] > .4); inside = B == PN.index('fuel'); left = ok | ((near | inside) & ~sa & ~ra)
    for b in list(range(len(PN))) + [-1]:
        if b >= 0 and PN[b] in ('under', 'arch', 'bedtop'): continue
        for a in list(range(len(FN))) + [-1]:
            if a >= 0 and FN[a] in WHOLE: continue
            m = ok & (B == b) & (A == a)
            if m.sum() > 6: res[(PN[b] if b >= 0 else 'shell', FN[a] if a >= 0 else '')] = take(v, n, t[m])
    for a, f in enumerate(FN):
        if f in WHOLE and ((A == a) & ok).sum() > 6: res[('', f)] = take(v, n, t[(A == a) & ok])
    res[('shell_left', '')] = take(v, n, t[left & (A == -1) & ((B == -1) | inside | near)]); return res


def crumbs(t, least=40):
    """Without the specks: joined pieces of fewer than so many triangles."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = t.max() + 1; g = coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (n, n)); l = connected_components(g, False)[1][t[:, 0]]; return np.bincount(l)[l] >= least


def take(v, n, t, keep=.55):
    a, t, u = compact(v, t); n = n[u]; k = crumbs(t); 
    if k.any() and not k.all(): a, t, u = compact(a, t[k]); n = n[u]
    if len(t) > 3000:
        import pyfqmr
        s = pyfqmr.Simplify(); s.setMesh(a, t.astype(np.int32)); s.simplify_mesh(target_count=int(len(t) * keep), aggressiveness=3, preserve_border=True, verbose=False); a, t, _ = s.getMesh(); a = np.asarray(a, float); t = np.asarray(t, int); m = np.abs(a[:, 1]) < 1e-5; b = np.unique(surf.boundary(t)); q = surf.project(F_, a, 1); q[b] = a[b]; q[m, 1] = 0; a = q; n = nm(a, F_); n[m, 1] = 0
    return a, n, t


R_ = None
def pieces():
    global R_
    if R_ is None:
        src = open(os.path.join(HERE, 'coach.py')).read(); src = src[:src.index('# ---- parts')]
        k = hashlib.md5(src.encode() + b''.join(open(q, 'rb').read() for q in (os.path.join(HERE, 'hull.py'), os.path.join(HERE, CAR, 'lines.py'), os.path.join(HERE, 'surf.py'))) + repr(({k: CO.get(k) for k in ('back', 'hood_x', 'spoiler_z', 'roof_z', 'gate_x', 'sill_z', 'fender_tip', 'fender', 'sill') + tuple(k for k in ('step', 'clad_low', 'gate_top', 'cowl_x', 'front_x') if k in CO)}, SP['at'])).encode()).hexdigest(); f = os.path.join(CACHE, 'panels.pkl')
        if os.path.exists(f):
            d = pickle.load(open(f, 'rb'))
            if d['k'] == k: R_ = d['r']; return R_
        R_ = cut(); os.makedirs(CACHE, exist_ok=True); pickle.dump(dict(k=k, r=R_), open(f, 'wb'))
    return R_


# ---- parts
def piece(p, f=''): return pieces()[(p, f)]
def got(p, f=''): return (p, f) in pieces()



def skin(q, rings=ROLL, off=0.): v, n, t = q; a, b, d = surf.rolled(v - n * off, n, t, rings, mid); return Geo(a, d, b)
def fine(q, k=2):
    """A piece with every triangle in four, k times, laid on the surface: what is as smooth as a mirror shows every long triangle."""
    v, n, t = q
    for _ in range(k):
        e = np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); u, i = np.unique(e, axis=0, return_inverse=True); i = i.ravel().reshape(3, -1).T + len(v); v = np.vstack([v, v[u].mean(1)]); t = np.vstack([np.column_stack([t[:, 0], i[:, 0], i[:, 2]]), np.column_stack([i[:, 0], t[:, 1], i[:, 1]]), np.column_stack([i[:, 2], i[:, 1], t[:, 2]]), i])
    n = nm(v, F_); v = v - n * np.clip(F_(v), -.004, .004)[:, None]; return v, n, t
def near(q, C, h=.0045, k=4):
    """A piece with its triangles cut small round some places C = (x, z, rx, rz), where the surface is dented."""
    v, n, t = q; v0 = len(v); in_ = lambda p: np.any([((p[:, 0] - a) / b) ** 2 + ((p[:, 2] - c) / d) ** 2 < 1.5 for a, c, b, d in C], 0) if len(C) else np.zeros(len(p), bool)
    for _ in range(k):
        E = np.sort(np.stack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1), 2).reshape(-1, 2); u, i = np.unique(E, axis=0, return_inverse=True); L = np.linalg.norm(v[u[:, 0]] - v[u[:, 1]], axis=1); w = np.linspace(0, 1, 9)[:, None, None]; s = (L > h) & np.any([in_(v[u[:, 0]] * (1 - a[0, 0]) + v[u[:, 1]] * a[0, 0]) for a in w], 0)
        if not s.any(): break
        j = np.full(len(u), -1); j[s] = len(v) + np.arange(s.sum()); v = np.vstack([v, v[u[s]].mean(1)]); m = j[i.ravel()].reshape(-1, 3); c = (m >= 0).sum(1); r = [t[c == 0]]
        for a in range(3):
            q_, p = np.roll(t, -a, 1), np.roll(m, -a, 1); o = (c == 1) & (p[:, 0] >= 0); r += [np.column_stack([q_[o, 0], p[o, 0], q_[o, 2]]), np.column_stack([p[o, 0], q_[o, 1], q_[o, 2]])]
            o = (c == 2) & (p[:, 2] < 0); r += [np.column_stack([p[o, 0], q_[o, 1], p[o, 1]]), np.column_stack([q_[o, 0], p[o, 0], p[o, 1]]), np.column_stack([q_[o, 0], p[o, 1], q_[o, 2]])]
        o = c == 3; r += [np.column_stack([t[o, 0], m[o, 0], m[o, 2]]), np.column_stack([m[o, 0], t[o, 1], m[o, 1]]), np.column_stack([m[o, 2], m[o, 1], t[o, 2]]), m[o]]; t = np.vstack(r)
    a, b = v[v0:], np.zeros((len(v) - v0, 3))
    for _ in range(2): b = nm(a, F_) if len(a) else b; a = a - b * np.clip(F_(a), -.02, .02)[:, None] if len(a) else a
    v[v0:] = a; return v, np.vstack([n, b]), t
def back(q, d=.0016): v, n, t = q; return Geo(v - n * (np.reshape(d(v), (-1, 1)) if callable(d) else d), t[:, ::-1], None if callable(d) else -n)
def tint(g, phi):
    """A shape in two along phi = 0 (cut clean)."""
    from scipy.spatial import cKDTree
    r = ([], [])
    for v, t, n in g.p:
        p = phi(v); p = np.where(np.abs(p) < 2e-6, 2e-6, p)
        if (p < 0).all() or (p > 0).all(): r[int(p[0] < 0)].append((v, t, n)); continue
        a, f, _, sg = split(v, t, np.zeros(len(t), int), p); N_ = None if n is None else n[cKDTree(v).query(a)[1]]
        for k, m in ((0, sg > 0), (1, sg < 0)):
            if m.any(): b, h, u = compact(a, f[m]); r[k].append((b, h, None if N_ is None else N_[u]))
    return tuple(Geo.of(q) for q in r)
ABOVE = lambda v: BELT - .02 - v[:, 2]
def tuck_in(g, d=.007):
    """What would come through the body, pushed back under it."""
    r = []
    for v, t, n in g.p:
        for _ in range(2): f = _chunks(F_, v, 40000); m = f > -d; v = v.copy(); v[m] -= nm(v[m]) * (f[m] + d)[:, None] if m.any() else 0
        r.append((v, t, n))
    return Geo.of(r)
def whole(g): return join([g, g.flip()])
def on(O, D, b=0., far=1.6, n=80, F=F_): D = np.array(D, float); p, _ = surf.cast(F, np.atleast_2d(np.asarray(O, float)), D, far, n); return p + D * b
def front(yz, b=0.): yz = np.atleast_2d(yz); return on(np.column_stack([np.full(len(yz), XN + .1), yz]), (-1, 0, 0), b, 2.8, 170)
def rear(yz, b=0.): yz = np.atleast_2d(yz); return on(np.column_stack([np.full(len(yz), XT - .1), yz]), (1, 0, 0), b, 2.4, 150)
def side(xz, b=0.): xz = np.atleast_2d(xz); return on(np.column_stack([xz[:, 0], np.full(len(xz), W2 + .1), xz[:, 1]]), (0, -1, 0), b, W2 + .1)
def over(xy, b=0.): xy = np.atleast_2d(xy); return on(np.column_stack([xy, np.full(len(xy), HIGH + .12)]), (0, 0, -1), b, 1.4)
def normals(p): return nm(np.atleast_2d(p))
def inset(Q, d, n):
    from shapely.geometry import Polygon
    p = Polygon(Q).buffer(0).buffer(-d); p = max(p.geoms, key=lambda z: z.area) if p.geom_type != 'Polygon' else p
    if p.is_empty: return Q * 0 + Q.mean(0)
    return ring(np.array(p.exterior.coords)[:-1], n)
def big(v, n): q = polys(v, n); return max(q, key=lambda z: np.ptp(z, 0).prod())
def one(v, *names):
    """One closed outline round several cells."""
    from shapely.ops import unary_union; from shapely.geometry import Polygon
    p = unary_union([Polygon(q).buffer(.002) for n in names for q in polys(v, n)]).buffer(-.002); p = max(p.geoms, key=lambda z: z.area) if p.geom_type != 'Polygon' else p; return np.array(p.exterior.coords)[:-1]
def trimmed(F, lo, hi, h, cut, keep=.3): v, t = surf.mesh(F, lo, hi, h, 3); p = cut(v); p = np.where(np.abs(p) < 1e-6, 1e-6, p); v, t, _, s = split(v, t, np.zeros(len(t), int), p); v, t, _ = compact(v, t[s < 0]); return thin(v, t, F, keep)
def band(Q, d, a, b, n=240): r = ring(Q, n, d) if d > 0 else ring(Q, n); u, w = side(r, a), side(r, b); i = np.arange(n); j = (i + 1) % n; t = np.vstack([np.column_stack([i, j, j + n]), np.column_stack([i, j + n, i + n])]); return Geo(np.vstack([u, w]), t) + Geo(np.vstack([u, w]), t[:, ::-1])
def heights(q, i, j, k):
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    v = np.vstack([q[0], q[0] * [1, -1, 1]]); a = LinearNDInterpolator(v[:, [i, j]], v[:, k]); b = NearestNDInterpolator(v[:, [i, j]], v[:, k])
    def f(x, y): z = a(x, y); m = np.isnan(z); return np.where(m, b(x, y), z)
    return f
def two(c, name, geo, mat, parent, out, sys='lights'):
    for s, k in (('L', 1), ('R', -1)): c.add(name.replace('#', s), geo if k > 0 else geo.flip(), mat.replace('#', s), parent.replace('#', s), sys, None if out is None else (out[0], k * out[1], out[2]))


_WQ = []
def wind_yz():
    """The windscreen's outline looked at from the front, its foot too."""
    if not _WQ:
        p = over(ring(WT, 400)); _WQ.append(p[:, 1:])
    return _WQ[0]
def gate_yz():
    """The back door's outline from behind, with its window (and the spoiler that rides on it)."""
    return one('rear', *[k for k in ('gate', 'rwin', 'spoiler', 'bar', 'plate', 'handle') if has('rear', k)])


# ---------------------------------------------------------------- the shell
S_ = 'body'
def liner(prof, x, z):
    v, t, _ = lathe(prof, 72, 'y', 159, 381).at(x, 0, z).p[0]; v = v.copy(); m = v[:, 1] > W2 - .16; p, no = surf.cast(F_, np.column_stack([v[m, 0], 0 * v[m, 0] + W2 + .1, np.maximum(v[m, 2], .24)]), np.array([0, -1., 0]), .6, 60); v[m, 1] = np.where(no, W2 - .16, np.minimum(v[m, 1], p[:, 1] - .010)); v[:, 2] = np.maximum(v[:, 2], H.under(v[:, 0]) + .004); return Geo(v, t) + Geo(v, t[:, ::-1])


def opening(c, name, f, depth, parent, floor=None, D=(-1., 0, 0), out=(.9, 0, 0)):
    v, n, t = piece('', f); D = np.array(D, float); e = surf.boundary(t); e = e[~mid(v[e].mean(1))]; k = len(v); w = np.vstack([np.column_stack([e[:, 1], e[:, 0], e[:, 0] + k]), np.column_stack([e[:, 1], e[:, 0] + k, e[:, 1] + k])]); g = Geo(np.vstack([v - n * .0015, v + D * depth]), w)
    if floor: g = g + Geo(v + D * depth, t, np.broadcast_to(-D, v.shape))
    c.add(name, whole(g), 'plastic', parent, S_, out)


def honeycomb(Q, s, sx, b, w=.0058, d=.016):
    A, B = [], []; Q = np.vstack([Q]); lo, hi = Q.min(0), Q.max(0)
    for i in range(int(lo[0] / (1.5 * s * sx)) - 1, int(hi[0] / (1.5 * s * sx)) + 2):
        for j in range(-1, int((hi[1] - lo[1]) / (1.7 * s)) + 2):
            cx, cz = i * 1.5 * s * sx, lo[1] + (j + .5 * (i % 2)) * np.sqrt(3) * s; a = np.radians([0, 60, 120, 180]); q = np.column_stack([cx + s * sx * np.cos(a), cz + s * np.sin(a)])
            for k in range(3): A.append(q[k]); B.append(q[k + 1])
    A, B = np.array(A), np.array(B); m = poly_sd(Q, (A + B) / 2) < .004; A, B = A[m], B[m]; u, inv = np.unique(np.round(np.vstack([A, B]), 5), axis=0, return_inverse=True); inv = inv.ravel(); p = front(u, b); p0, p1 = p[inv[:len(A)]], p[inv[len(A):]]
    return bars_between(p0, p1, w, d)
def bars_between(p0, p1, w, d, D=np.array([-1., 0, 0])):
    T = p1 - p0; T = T / np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, D); W /= np.linalg.norm(W, axis=1, keepdims=True); p0 = p0 - T * w * .3; p1 = p1 + T * w * .3; V = np.stack([q + W * sg * w / 2 * (1 if dz else .55) + D * dz for q in (p0, p1) for dz in (0, d) for sg in (-1, 1)], 1).reshape(-1, 3); F = np.array([[0, 1, 5], [0, 5, 4], [0, 4, 6], [0, 6, 2], [1, 3, 7], [1, 7, 5]]); return Geo(V, (np.arange(len(p0))[:, None, None] * 8 + F[None, :, ::-1]).reshape(-1, 3))
def slats(Q, step, h, b, d=.016, vert=False):
    """Bars across a grille's mouth."""
    lo, hi = Q.min(0), Q.max(0); g = []; k = 0 if vert else 1
    for z in np.arange(lo[k] + step * .6, hi[k] - step * .3, step):
        u = np.linspace(lo[1 - k], hi[1 - k], 130); q = np.column_stack([0 * u + z, u] if vert else [u, 0 * u + z]); m = poly_sd(Q, q) < -.001; e = np.nonzero(np.diff(np.r_[0, m.astype(int), 0]))[0].reshape(-1, 2)
        for a, z1 in e:
            if z1 - a > 3: p = front(q[a:z1], b); g.append(sweep(p[::2] if len(p) > 12 else p, np.array([(-d * .5, -h * .3), (d * .25, -h / 2), (d * .5, -h * .2), (d * .5, h * .2), (d * .25, h / 2), (-d * .5, h * .3)]), up=(0, 1, 0) if vert else (0, 0, 1)))
    return join(g)


def plate(c, name, C_, tilt, parent, out, s='73-518-26'):
    """An Israeli plate: yellow, the blue strip on the left, embossed black figures."""
    turn_ = (lambda g: g._map([[0, 0, 1], [1, 0, 0], [0, 1, 0]]).rot('y', tilt)) if C_[0] > 0 else (lambda g: g._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('y', tilt)); P_ = lambda g: turn_(g).at(*C_); A = c.add
    A(name, P_(ext(rrect(.520, .110, .008), .0012, .0004).at(0, 0, .006)), 'plate', parent, S_, out); A(name, P_(ext(rrect(.034, .098, .004), .0004, .0001).at(-.236, 0, .0072)), 'plate_blue'); A(name, P_(text(s, .098, .0010).scale(.86, 1, 1).at(.018, .002, .0072) + ext(rrect(.512, .102, .006), .0008, .0002, [rrect(.504, .094, .005)]).at(0, 0, .0072)), 'ink'); A(name, P_(text('IL', .020, .0006).at(-.236, -.034, .0076)), 'label'); A(name + '_holder', P_(ext(rrect(.532, .122, .012), .006, .002) + join([cyl(.005, .0022, .0006, 14).at(x, 0, .0072) for x in (-.21, .245)])), 'plastic_sm', parent, S_, tuple(np.array(out) * .85))


def shelf_w(x, z):
    """Half the width a level shelf has room for under the skin."""
    y = np.linspace(.3, W2 * .81, 60); return float(y[np.max([F_(np.column_stack([0 * y + x + d, y, 0 * y + z])) for d in (-.12, 0, .12)], 0) < -.014].max())
def boot_sill(c):
    """The scuff plate between the opening's lower edge and the floor."""
    v = piece('gate')[0]; yb = np.linspace(0, v[:, 1].max() - .02, 40); zb = np.array([v[np.abs(v[:, 1] - y) < .02, 2].min() for y in yb]); m = zb < zb[0] + .07; yb, zb = yb[m], zb[m] - .010; zb[1:-1] = (zb[:-2] + zb[1:-1] * 2 + zb[2:]) / 4; o = rear(np.column_stack([yb, zb - .006]))[:, 0]; L = [np.column_stack([o + a, yb, zb + b]) for a, b in (((.006, -.012), (.010, .000), (.060, .004), (.150, .002), (.160, -.05)) if BACK != 'barn' else ((.006, -.012), (.010, .000), (.055, .003), (.062, .008), (.066, SP['cab']['cargo'][2] - .004 - zb)))]; V = np.vstack(L); n = len(yb); q = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(L) - 1) for j in range(n - 1)]; t = np.array([(a, b, c_) for a, b, c_, d in q] + [(a, c_, d) for a, b, c_, d in q]); g = whole(Geo(V, t)); c.add('trim/boot_sill', g + g.flip(), 'plastic_sm', 'car', S_, (-.45, 0, .2))
GAPV = lambda v: (lambda a, b, z: np.maximum(np.abs(v[:, 0] - (a + b) / 2) - (b - a) / 2, v[:, 2] - z))(*CO['flap_gap']); PAINT_TRIM = CO.get('trim', 'gloss_black'); CLAD = [(0, 0), (.0008, .0006), (.001, .010)]
def bars(c, name, cells, *args): pass


def outline_xy(q):
    """The outline from above of a piece that lies flat, both halves: what was really cut, lamps and all."""
    from shapely.geometry import LineString, box as box_
    from shapely.ops import polygonize, unary_union
    v, _, t = q; e = surf.boundary(t); P = max(polygonize(unary_union([LineString(v[k][:, :2]) for k in e if np.ptp(v[k][:, :2], 0).max() > 1e-6])), key=lambda p: p.area).buffer(.002)
    P = unary_union([P, box_(P.bounds[0], 0, P.bounds[2], .004).intersection(P.buffer(.01))]); m = type(P)(np.array(P.exterior.coords) * [1, -1]) if P.geom_type == 'Polygon' else P; P = unary_union([P, m]).buffer(-.002).simplify(.0008); P = max(P.geoms, key=lambda p: p.area) if P.geom_type != 'Polygon' else P
    return np.array(P.exterior.coords)[:-1]


def shell(c):
    A = c.add; B = c.both
    # --- bonnet
    q = piece('hood'); v = q[0]; hx0 = v[:, 0].min(); hz_ = float(v[v[:, 0] < hx0 + .03, 2].max()); hp = (hx0 + .045, 0, hz_ - .030); HG = 'body/hood_hinge'; c.group(HG, 'car', hp, S_, hinge='hood', axis=(0, -1, 0), open=.95); A('body/hood', whole(skin(q)), 'paint', HG, S_, (.25, 0, .95)); hz = heights(q, 0, 1, 2); HQ = big('top', 'hood'); HQ = outline_xy(q); x1 = v[:, 0].max(); w1 = v[:, 1].max(); xc = (hx0 + x1) / 2; L_ = x1 - hx0
    nh = cell('front', 'nothood'); far = lambda x, y: poly_sd(HQ, np.column_stack([x, y]))
    def segd(x, y, a, b): a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
    def inner(x, y):
        u = -far(x, y); b = sstep(.115, .085, u)
        for a, e in (((x1 - .10, 0), (hx0 + .10, w1 * .55)), ((x1 - .10, 0), (hx0 + .10, -w1 * .55)), ((xc, -w1), (xc, w1))): b = np.maximum(b, sstep(.048, .030, segd(x, y, a, e)))
        return hz(x, y) - .0085 - .018 * b * sstep(.004, .030, u)
    A('body/hood_inner', tuck_in(sheet(inner, hx0, x1, -w1, w1, .0145, [], lambda x, y: far(x, y) + .010, .0012, .5)), 'paint_in', 'body/hood', S_, (.25, 0, .72)); xs = x1 - .09; zs = float(hz(np.array([xs]), np.array([0.]))[0]) - .032; A('body/hood_striker', tube(bend([(xs, .022, zs), (xs + .01, .022, zs - .040), (xs + .01, -.022, zs - .040), (xs, -.022, zs)], .012), .0045, 8) + box(.05, .07, .004, .001, (xs, 0, zs)), 'zinc', 'body/hood', S_, (.25, 0, .62))
    se = inset(HQ, .042, 150); se = se[-far(se[:, 0], se[:, 1]) > .03]; A('body/hood_seal', tube(np.column_stack([se, hz(se[:, 0], se[:, 1]) - .030]), .0065, 8, True), 'seal', 'body/hood', S_, (.25, 0, .55))
    for s, k in (('L', 1), ('R', -1)):
        yh = w1 * .82; A('body/hood_hinge_' + s, sweep(bend([(hp[0] + .13, k * yh, hp[2] - .050), (hp[0] + .04, k * yh, hp[2] - .040), (hp[0], k * yh, hp[2] - .026)], .02), rrect(.022, .004, .001), up=(0, k, 0)) + cyl(.010, .012, .002, 16, 'y').at(hp[0], k * yh - .006, hp[2]), 'steel_black', HG, S_, (.1, 0, .5))
    p0, p1 = np.array([x1 - .28, .52 * w1 / .75, hz_ - .24]), np.array([x1 - .28, -.30, hz_ - .24]); A('body/hood_prop', tube(np.array([p0 + (0, 0, .02), p0, p1]), .0045, 8), 'steel_black', 'car', S_, (.3, 0, .4))
    # --- wings, roof, sides, sills
    q = piece('fender'); B('body/fender_#', skin(q), 'paint', 'car', S_, (.18, .62, .1)); b, b2 = tint(back(q), ABOVE); b.p and B('body/fender_#', b, 'paint_in'); b2.p and B('body/fender_#', b2, 'dash_low')
    A('body/roof', whole(skin(piece('roof'))), 'paint', 'car', S_, (0, 0, .75)); A('body/roof', whole(back(piece('roof'))), 'dash_low')
    if got('', 'sun'): A('body/roof_glass', whole(skin(piece('', 'sun'), CLAD, .0004)), 'glass_dark', 'body/roof', 'glass', (0, 0, .85)); A('body/roof_glass', whole(back(piece('', 'sun'), .005)), 'dash_low')
    e = v = piece('roof')[0]; r = surf.boundary(piece('roof')[2]); r = np.unique(r); w = v[r]; w = w[w[:, 1] > .8 * np.interp(w[:, 0], *edge_of(w))]; w = w[np.argsort(-w[:, 0])]; w = spaced(w, .012); d = over(np.column_stack([w[:, 0], surf.gaussian_filter1d(w[:, 1], 3, mode='nearest') + .004])[::2], .003); B('body/roof_ditch_#', sweep(d, rrect(.0095, .004, .0015, 2), up=(0, 0, 1)), 'seal', 'body/roof', S_, (0, .1, .85)); c.roofline = d
    for s, n in (('L', 'shell_left'), ('R', 'shell')):
        q = piece(n); f = (lambda z: z) if s == 'L' else (lambda z: z.flip()); k = 1 if s == 'L' else -1; A('body/side_' + s, f(skin(q)), 'paint', 'car', S_, (0, k * .55, .30)); b, b2 = tint(back(q), ABOVE); b.p and A('body/side_' + s, f(b), 'paint_in'); b2.p and A('body/side_' + s, f(b2), 'dash_low')
    if got('bedside'): B('body/bed_side_#', skin(piece('bedside')), 'paint', 'car', S_, (-.25, .60, .15)); B('body/bed_side_#', back(piece('bedside')), 'paint_in')
    br = [(0, 0), (.0004, .0003), (.0006, .008)]; tr = [piece(p, 'trim') for p in ('shell', 'fender') if got(p, 'trim')]; tr and B('body/window_trim_#', join([skin(fine(p), br, .0008) for p in tr]), PAINT_TRIM, 'body/fender_#', S_, (.05, .72, .25))
    cl = [(p, piece(p, 'clad')) for p in ('shell', 'fender', 'sill', 'fbump', 'rbump') if got(p, 'clad')]; cl and B('body/cladding_#', join([tint(skin(near(q, [((CO['flap_gap'][0] + CO['flap_gap'][1]) / 2, .50, .05, .12)], .010), CLAD, -.004), GAPV)[0] if p == 'shell' and CO.get('flap_gap') else skin(q, CLAD, -.004) for p, q in cl]), 'plastic', 'car', S_, (0, .70, .1), dirt=.4)
    if got('sill'): B('body/sill_skirt_#', skin(piece('sill')), 'plastic' if CO.get('sill_mat', 'paint') != 'paint' else 'paint', 'car', S_, (0, .55, -.25), dirt=.4); B('body/sill_skirt_#', back(piece('sill')), 'plastic')
    for (x, z, r0), n in zip(H.arch, ('front', 'rear')):
        r = r0 - .0015; yi = W2 - (.33 if n == 'front' else .215); B('body/liner_%s_#' % n, liner([(r + .002, yi), (r + .002, W2 - .02), (r, W2 - .02), (r - .0015, W2 - .09), (r, W2 - .15), (r - .0015, W2 - .19), (r, yi)], x, z), 'felt', 'car', S_, (0, .42, .30), dirt=.8)
        dn = lambda g: Geo.of([(np.column_stack([v[:, 0], v[:, 1], np.maximum(v[:, 2], H.under(v[:, 0]) + .004)]), t, None) for v, t, _ in g.p])
        if n == 'front': w_ = lambda g: g + Geo.of([(v, t[:, ::-1], None) for v, t, _ in g.p]); B('body/liner_front_#', dn(join([w_(lathe([(r, yi + .01), (r, yi - .085), (r - .012, yi - .092), (.60 * r, yi - .092)], 26, 'y', a, b).at(x, 0, z)) for a, b in ((160, 226), (314, 380))])), 'felt')
    # --- bumpers and what is let into them
    F = 'body/bumper_front'; q = piece('fbump'); A(F, whole(skin(q)), CO.get('bumper', 'paint'), 'car', S_, (.75, 0, 0)); A(F, whole(back(q, .0025)), 'plastic_sm'); R = 'body/bumper_rear'; q = piece('rbump'); A(R, whole(skin(q)), CO.get('rbumper', CO.get('bumper', 'paint')), 'car', S_, (-.75, 0, 0)); A(R, whole(back(q, .0025)), 'plastic_sm')
    if got('fbump', 'lipf'): A('body/splitter', whole(skin(piece('fbump', 'lipf'), CLAD, -.002)), 'plastic', F, S_, (.75, 0, -.18), dirt=.3)
    if got('rbump', 'valance'): A('body/diffuser', join([whole(tint(skin(near(piece(p, 'valance'), [((CO['flap_gap'][0] + CO['flap_gap'][1]) / 2, .43, .05, .12)], .010), CLAD, -.0015), GAPV)[0] if CO.get('flap_gap') else skin(piece(p, 'valance'), CLAD, -.0015)) for p in ('rbump', 'shell') if got(p, 'valance')]), 'plastic', R, S_, (-.75, 0, -.18), dirt=.3)
    if got('rbump', 'reflector'): A('reflectors', whole(skin(piece('rbump', 'reflector'), CLAD, -.0005)), 'L_tail', R, 'lights', (-.95, 0, 0))
    for k in ('strip', 'vent'):
        if got('', k): A('body/front_' + k, whole(skin(piece('', k), CLAD, .0015)), 'gloss_black', F, S_, (1.0, 0, .05)); A('body/front_' + k, whole(back(piece('', k), .004)), 'plastic_sm')
    if got('gate', 'bar') or got('rbump', 'bar') or got('shell', 'bar'): A('body/tail_bar', join([whole(skin(piece(p, 'bar'), CLAD, .0006)) for p in ('gate', 'rbump', 'shell') if got(p, 'bar')]), CO.get('bar', 'gloss_black'), 'body/tailgate' if BACK != 'barn' else R, S_, (-.95, 0, .3))
    gr = CO.get('grilles', {})
    for k in ('ugrille', 'mouth', 'fog'):
        if not got('', k): continue
        opening(c, 'body/%s_frame' % k, k, CO.get(k + '_d', .055), F, floor=k == 'fog'); Qs = polys('front', k); st = gr.get(k, 'slats' if k == 'ugrille' else 'comb')
        for Q in Qs:
            Q = Q if abs(Q[:, 0].mean()) < .1 or k == 'fog' else Q
            if k == 'fog': continue
            g = honeycomb(Q, .0155, 1.25, .016) if st == 'comb' else slats(Q, {'slats': .030, 'wide': .075, 'fine': .017}.get(st, .030), {'slats': .011, 'wide': .034, 'fine': .005}.get(st, .011), .012) if st != 'vert' else slats(Q, .034, .011, .012, vert=True); g = g if st == 'comb' or abs(Q[:, 0].mean()) > .1 else g + slats(np.column_stack([np.clip(Q[:, 0], -.017, .017), Q[:, 1]]), .034, .009, .008, vert=True); g = g if abs(Q[:, 0].mean()) < .1 else whole(g); A('body/' + k, g, gr.get(k + '_mat', 'gloss_black' if k == 'ugrille' else 'plastic_sm'), F, S_, (1.0, 0, -.02))
            if k + '_ribs' in CO: g = slats(Q, float(np.ptp(Q[:, 0])) / CO[k + '_ribs'], .006, .022 + CO.get(k + '_d', .055) / 2, CO.get(k + '_d', .055) - .02, vert=True); A('body/%s_ribs' % k, g if abs(Q[:, 0].mean()) < .1 else whole(g), 'plastic', F, S_, (.95, 0, -.02))   # the ribs of the duct behind the bars
            r = ring(Q, 200, .0035); t = tube(front(r, .0005), .0030, 8, True); A('body/%s_trim' % k, t if abs(Q[:, 0].mean()) < .1 else whole(t), gr.get(k + '_trim', 'gloss_black'), F, S_, (1.1, 0, 0))
    if has('front', 'fog'):
        for i, Q in enumerate(polys('front', 'fog')):
            C0 = Q[Q[:, 0] > 0].mean(0) if (Q[:, 0] > 0).all() else Q.mean(0); C0 = np.array(CO['fog_c'][:2]) if 'fog_c' in CO else C0; r = CO['fog_c'][2] if 'fog_c' in CO else min(np.ptp(Q, 0).min() / 2 - .008, .040); p = front([[C0[0], C0[1]]], .020)[0]; d = np.array([1., .12, 0]); d /= np.linalg.norm(d); ai = lambda g: g.aim(p, p + d)
            if r > .012: two(c, 'foglamp_#/lens', ai(lathe([(r, 0), (r, .004), (r * .75, .008), (0, .0095)], 36)), 'lens', F, (.95, .15, -.05)); two(c, 'foglamp_#/reflector', ai(lathe([(0, -.020), (r * .5, -.016), (r * .95, .0), (r, .001)], 36) + lathe([(r, -.010), (r + .004, -.006), (r + .005, .004), (r + .001, .006), (r, .003)], 36)), 'reflector', 'foglamp_#/lens', (.85, .14, -.05)); two(c, 'foglamp_#/lamp', ai(cyl(.010, .004, .001, 20).at(0, 0, -.012)), 'L_drl', 'foglamp_#/lens', (.88, .14, -.05))
            break
    zp = CO.get('plate_f', .40); x_, tl = lie(front, zp); plate(c, 'body/plate_front', (x_, 0, zp), CO.get('plate_ft', max(-4, min(8, tl))), F, (.95, 0, 0))
    sen = lambda p, d: lathe([(0, .0025), (.007, .0025), (.0085, .0012), (.0088, -.004)], 18).aim(p, np.array(p) + d); zf, zr = CO.get('sensors', (.50, .52)); A('body/parking_sensors_rear', join([sen(rear([[y, zr]])[0], (-1, 0, 0)) for y in (-.60, -.22, .22, .60)]), 'gloss_black', R, S_, (-.95, 0, 0))
    if CO.get('fsensors', 1): A('body/parking_sensors_front', join([sen(front([[y, zf]])[0], (1, 0, 0)) for y in (-.60, .60)]), 'gloss_black', F, S_, (.95, 0, 0))
    {'hatch': gate_hatch, 'lid': gate_lid, 'barn': gate_barn, 'bed': gate_bed}[BACK](c, R)
    if got('fuel'):
        Q = big('side', 'fuel'); m = Q.mean(0); f0 = side([[Q[:, 0].max(), m[1]]])[0]; r = np.ptp(Q, 0).min() / 2; c.group('body/fuel_hinge', 'car', (Q[:, 0].max() - .004, -f0[1] + .012, m[1]), S_, hinge='fuel', axis=(0, 0, 1), open=1.9); A('body/fuel_door', skin(piece('fuel')).flip(), 'paint', 'body/fuel_hinge', S_, (0, -.85, .3)); A('body/fuel_door', back(piece('fuel'), .004).flip(), 'plastic_sm'); y_ = -side([m])[0][1]; A('body/fuel_pocket', lathe([(r + .001, .0), (r, .010), (r - .006, .045), (.034, .060), (.034, .064), (r, .050), (r + .004, .0)], 40, 'y').at(m[0], y_ + .006, m[1]) + cyl(.028, .022, .004, 30, 'y').at(m[0], y_ + .030, m[1]), 'plastic_sm', 'car', S_, (0, -.65, .3))
    top_things(c)


def edge_of(w):
    x = np.linspace(w[:, 0].min(), w[:, 0].max(), 40); k = np.clip(np.searchsorted(x, w[:, 0]), 0, 39); y = np.zeros(40); np.maximum.at(y, k, w[:, 1]); m = y > 0; return x[m], y[m]


def gate_skin(c, hinge, parent, half=False, k=1):
    """The outer and the inner pressing of the back door."""
    A = c.add; T = 'body/tailgate' + ('' if not half else '_L' if k > 0 else '_R'); g = piece('gate'); f = whole if not half else (lambda z: z) if k > 0 else (lambda z: z.flip()); o = (-.75, k * .2 * half, .35); A(T, f(skin(g)), 'paint', parent, S_, o); gp = [p[1] for p in PANELS if p[0] == 'gate'][0]; rg = cell('rear', 'rwin'); dd = lambda v: .006 + .028 * sstep(.004, .040, np.minimum(-gp(v), rg(v))); b, b2 = tint(back(g, dd), ABOVE); b.p and A(T + '_inner', f(b), 'paint_in' if BACK == 'bed' else 'dash_low', T, S_, (-.55, k * .2 * half, .30)); b2.p and A(T + '_inner', f(b2), 'dash_low'); return T


def spaced(w, d):
    """Points of a line at least d apart."""
    k = [0]
    for i in range(1, len(w)):
        if np.linalg.norm(w[i] - w[k[-1]]) > d: k.append(i)
    return w[k]
def frame_seal(c, d=CO.get('gate_in', .045)):
    q = ring(gate_yz(), 400, .075); q = q[q[:, 0] > .004]; q = q[np.argsort(np.arctan2(q[:, 0], q[:, 1] - q[:, 1].mean()))]; q = spaced(np.vstack([[0, q[0, 1]], q, [0, q[-1, 1]]]), .035); p = rear(q) + [d, 0, 0]; h = smooth_path(p, 3); h = np.vstack([h, (h * [1, -1, 1])[::-1]]); c.add('body/gate_seal', tube(h, .0085, 8, True), 'seal', 'car', S_, (-.45, 0, .15)); c.add('body/gate_frame', sweep(h + [.012, 0, 0], rrect(.036, .034, .008, 3), True, up=(1, 0, 0)), 'dash_low', 'car', S_, (-.40, 0, .12))


def lie(cast, z, y0=0.):
    """Where a plate lies on an end of the car: x of its middle and its slope, all of it clear of the skin."""
    y, w = np.meshgrid(np.linspace(-.25, .25, 11), np.linspace(-.055, .055, 7)); y, w = y.ravel(), w.ravel(); p = cast(np.column_stack([y + y0, w + z])); s = 1 if cast is front else -1; k = np.isfinite(p).all(1) & (s * p[:, 0] > s * np.median(p[:, 0]) - .06); y, w, x = y[k], w[k], p[k, 0]
    e = np.array([(s * x[np.abs(w - q) < .004]).max() if (np.abs(w - q) < .004).any() else np.nan for q in np.linspace(-.055, .055, 7)]); q = np.linspace(-.055, .055, 7)[np.isfinite(e)]; e = e[np.isfinite(e)]; b = np.clip(np.polyfit(q, e, 1)[0], -.18, .18); return s * ((e - b * q).max() + .003), float(np.degrees(np.arctan(b)))


def rear_plate(c, R):
    if has('rear', 'plate'): Q = big('rear', 'plate'); z = float(Q[:, 1].mean())
    else: z = CO.get('plate_r', .46)
    y0 = CO.get('plate_y', 0.); e, tl = lie(rear, z, y0); par = ('body/tailgate' if BACK != 'barn' else 'body/tailgate_L') if CO.get('plate_on') == 'gate' and BACK in ('hatch', 'lid', 'bed', 'barn') else R; plate(c, 'body/plate_rear', (e, y0, z), -tl, par, (-.95, 0, .30)); (two(c, 'plate_lamp_#', box(.018, .034, .006, .002, (e - .004, .13, z + .072)), 'L_plate', par, (-1.0, .05, .30)) if not y0 else c.add('plate_lamp_L', join([box(.018, .034, .006, .002, (e - .004, y0 + q, z + .072)) for q in (.13, -.13)]), 'L_plate', par, 'lights', (-1.0, .05, .30)))


def gate_hatch(c, R):
    A = c.add; v = piece('gate')[0]; sp = got('spoiler'); w = np.vstack([v] + ([piece('spoiler')[0]] if sp else [])); xt = w[:, 0].max(); zt = float(w[w[:, 0] > xt - .04, 2].max()); T = 'body/tailgate_hinge'; c.group(T, 'car', (xt + .02, 0, zt - .045), S_, hinge='tailgate', axis=(0, 1, 0), open=1.25); G = gate_skin(c, T, T)
    if sp: A('body/spoiler', whole(skin(piece('spoiler'))), CO.get('spoiler_mat', 'paint'), G, S_, (-.80, 0, .62)); A('body/spoiler', whole(back(piece('spoiler'), .0025)), 'plastic_sm')
    frame_seal(c); boot_sill(c); zl = v[:, 2].min(); GQ_ = gate_yz(); zu = zt - .14; zd = max(zl + .12, zu - .46); ye = lambda z: float(hull.span([(GQ_, 1)], 1, np.array([z]))[1][0]); a_ = np.array([H.tail(np.array([zu]))[0] + .16, ye(zu) - .045, zu]); b_ = np.array([rear([[ye(zd) - .06, zd]])[0][0] + .075, ye(zd) - .050, zd])      # shut, they lie along the opening's sides
    for _ in range(40):                                     # all of it well under the skin
        s_ = np.linspace(0, 1, 9)[:, None]; o_ = F_(a_ + (b_ - a_) * s_) + .035
        if o_.max() <= 0: break
        k = o_ > 0; a_, b_ = (q + (np.array([.006, -.004, 0]) if k[m].any() else 0) for q, m in ((a_, slice(0, 5)), (b_, slice(4, 9))))
    for s, k in (('L', 1), ('R', -1)): p, q = a_ * [1, k, 1], b_ * [1, k, 1]; h = np.linalg.norm(q - p); x = dict(a=p, ap='car', b=q, bp=T); A('body/gate_strut_' + s, cyl(.0095, h * .6, .003, 18).aim(p, q), 'steel_black', 'car', S_, (-.3, k * .2, .2), **x); x = dict(a=q, ap=T, b=p, bp='car'); A('body/gate_strut_rod_' + s, cyl(.0045, h * .62, .001, 12).aim(q, p), 'chrome', 'car', S_, (-.3, k * .2, .28), **x); A('body/gate_hinge_' + s, box(.07, .045, .005, .002, (xt - .02, k * .36, zt - .055)) + cyl(.008, .05, .002, 14, 'y').at(xt + .02, k * .36 - .025, zt - .045), 'steel_black', T, S_, (-.3, 0, .55))
    if has('rear', 'handle'): Q = big('rear', 'handle'); y = np.linspace(-np.ptp(Q[:, 0]) / 2 + .02, np.ptp(Q[:, 0]) / 2 - .02, 16); A('body/tailgate_handle', sweep(rear(np.column_stack([y, 0 * y + Q[:, 1].mean()]), .003), rrect(.018, np.ptp(Q[:, 1]) * .8, .006), up=(0, 0, 1)), 'gloss_black', G, S_, (-.90, 0, .35))
    A('body/tailgate_latch', box(.05, .07, .035, .004, (max(XT + .10, float(rear([[0, zl + .04]])[0][0]) + .035), 0, zl + .04)), 'zinc', G, S_, (-.5, 0, .2)); rear_plate(c, R); high_lamp(c, 'body/spoiler' if sp else G)
    if CO.get('wiper_r', 1): wiper_r(c, T)


def high_lamp(c, parent):
    y = np.linspace(-.15, .15, 20)
    if has('rear', 'hlamp'): Q = big('rear', 'hlamp'); z = Q[:, 1].mean(); y = np.linspace(-1, 1, 20) * (np.ptp(Q[:, 0]) / 2 - .01); h = np.ptp(Q[:, 1]) * .5
    else: z = CO.get('hlamp', HIGH - .09); h = .009
    c.add('brake_lamp_high', sweep(rear(np.column_stack([y, 0 * y + z]), .001), rrect(.006, h, .002), up=Z), 'L_brake', parent, 'lights', (-1.0, 0, .62))


def wiper_r(c, T):
    Q = big('rear', 'rwin'); z0 = float(hull.span([(Q, 1)], 0, np.array([.02]))[0][0]); pv = rear([[0, z0 + .015]])[0] - (.005, 0, 0); L = min(.30, np.ptp(Q[:, 0]) * .28); y = np.linspace(-.01, L, 24); xg = rear(np.column_stack([y, 0 * y + z0 + .045])); N = normals(xg); W = 'body/wiper_rear_axis'; c.group(W, T, pv, S_, spin='wiper_rear', axis=tuple(-N[12]), ratio=1.6); c.add('body/wiper_rear', sweep(xg + N * .006, rrect(.011, .007, .002), up=N[12]) + tube(np.array([pv, pv + (0, .05, .008), xg[14] + N[14] * .011]), .005, 10) + cyl(.016, .022, .004, 24, 'x').at(pv[0] - .008, pv[1], pv[2]), 'plastic_sm', W, S_, (-1.0, 0, .45))


def gate_lid(c, R):
    A = c.add; v = piece('gate')[0]; xt = v[:, 0].max(); zt = float(v[v[:, 0] > xt - .03, 2].max()); T = 'body/tailgate_hinge'; c.group(T, 'car', (xt + .05, 0, zt - .03), S_, hinge='tailgate', axis=(0, 1, 0), open=1.15); G = gate_skin(c, T, T); y = W2 * .60
    for s, k in (('L', 1), ('R', -1)): A('body/gate_hinge_' + s, tube(bend([(xt + .05, k * y, zt - .03), (xt + .06, k * y, zt - .16), (xt - .05, k * y, zt - .17), (xt - .10, k * y, zt - .03)], .05), .0095, 10), 'steel_black', T, S_, (-.3, 0, .45))
    A('body/tailgate_latch', box(.05, .07, .035, .004, (XT + .12, 0, v[:, 2].min() + .05)), 'zinc', G, S_, (-.5, 0, .2)); rear_plate(c, R); w = polys('rear', 'rwin'); Q = big('rear', 'rwin'); ztop = Q[:, 1].max() - .035; y = np.linspace(-.13, .13, 16); c.add('brake_lamp_high', sweep(rear(np.column_stack([y, 0 * y + ztop]), .014), rrect(.012, .012, .003), up=Z), 'L_brake', 'glass/rear_window', 'lights', (-1.0, 0, .62)); hatch_seal_lid(c, v); boot_sill(c)


def hatch_seal_lid(c, v):
    from shapely.geometry import Polygon
    q = piece('gate')[0]; tp = q[normals(q)[:, 2] > .55]; yb = np.linspace(0, tp[:, 1].max() - .02, 14); xa = np.array([tp[np.abs(tp[:, 1] - y) < .03, 0].max() for y in yb]); xb = np.array([tp[np.abs(tp[:, 1] - y) < .03, 0].min() for y in yb]); o = Polygon(np.vstack([np.column_stack([xa, yb]), np.column_stack([xb, yb])[::-1]])).buffer(0); o = o.union(Polygon([(x, -y) for x, y in o.exterior.coords]).buffer(.002)).buffer(-.045).buffer(.03).simplify(.002); o = max(o.geoms, key=lambda g: g.area) if o.geom_type != 'Polygon' else o; r = ring(np.array(o.exterior.coords)[:-1], 90); h = over(r) - [0, 0, .030]; z_ = np.minimum(h[:, 2], over(r - [.02, 0])[:, 2] - .030); h[:, 2] = z_
    k = np.argmin(np.abs(h[:, 1]) - h[:, 0]); a = np.roll(h, -k, 0); a = a if a[8, 1] > 0 else np.roll(a[::-1], 1, 0); a = a[:np.argmax(a[4:, 1] < 0) + 4]; a = a[1:][a[1:, 0] > a[:, 0].min() + .10]                # the front and the side; behind, the seal lies on the sill
    y = np.linspace(a[-1, 1] * .93, 0, 16); z = np.array([q[np.abs(q[:, 1] - min(k, q[:, 1].max() - .02)) < .025, 2].min() for k in y]); b = rear(np.column_stack([y, z - .004])) + [.045, 0, .012]; h = smooth_path(spaced(np.vstack([[[a[0, 0], 0, a[0, 2]]], a, b]), .04), 3); h = np.vstack([h, (h * [1, -1, 1])[::-1]]); c.add('body/gate_seal', tube(h, .0085, 8, True), 'seal', 'car', S_, (-.45, 0, .15))


def gate_barn(c, R):
    A = c.add; v = piece('gate')[0]
    for s, k in (('L', 1), ('R', -1)):
        ye = v[:, 1].max(); xe = float(v[v[:, 1] > ye - .02, 0].mean()); T = 'body/tailgate_hinge_' + s; c.group(T, 'car', (xe - .004, k * (ye + .004), .9), S_, hinge='tailgate', axis=(0, 0, -k), open=1.62); gate_skin(c, T, T, True, k); G = 'body/tailgate_' + s
        for z in (v[:, 2].min() + .22, (v[:, 2].min() + v[:, 2].max()) / 2, v[:, 2].max() - .22): xh = float(rear(np.array([[k * (ye - .03), z]]))[0, 0]); A('body/barn_hinges_' + s, box(.012, .05, .06, .004, (xh - .001, k * (ye - .026), z)) + cyl(.008, .08, .003, 18).at(xh - .004, k * (ye + .004), z - .04), 'paint', T, S_, (-.8, k * .3, .1))
        A('body/barn_seal_' + s, tube(np.array([rear([[k * .012, z]], .020)[0] for z in np.linspace(v[:, 2].min() + .04, v[:, 2].max() - .04, 12)]), .006, 8), 'seal', G, S_, (-.7, 0, .2))
    A('body/barn_handle', sweep(rear(np.array([[-.040, z] for z in np.linspace(-.075, .075, 8) + CO.get('barn_h', 1.02)]), -.006), rrect(.018, .030, .007), up=(0, 1, 0)), 'plastic_sm', 'body/tailgate_R', S_, (-.95, -.1, .2)); frame_seal(c); boot_sill(c); rear_plate(c, R); high_lamp(c, 'body/roof')


def gate_bed(c, R):
    """A pickup: the tailgate folds down; the bed's inside in one pressing."""
    A = c.add; v = piece('gate')[0]; z0 = v[:, 2].min(); T = 'body/tailgate_hinge'; xe = float(v[v[:, 2] < z0 + .05, 0].mean()); c.group(T, 'car', (xe + .03, 0, z0 + .02), S_, hinge='tailgate', axis=(0, -1, 0), open=1.52); G = gate_skin(c, T, T); xb, xa = CO['bed']; zf, zt = CO['bed_z']; yb = CO['bed_y']; wy = CO.get('house', (.50, .30))
    def bed(P):
        x, y, z = P.T; f = smax(smax(np.abs(y) - yb, np.maximum(xb - x, x - xa), .05), zf - z, .04); ax, az, ar = H.arch[1]; hw = smax(smax(np.hypot(x - ax, z - az) - ar - .035, wy[0] - np.abs(y), .04), z - zf - wy[1], .05); f = smax(f, -hw, .02); return f + .0045 * np.clip(np.sin(y * 2 * np.pi / .11) * 2, -1, 1) * sstep(zf + .03, zf, z) * (np.abs(x - (xa + xb) / 2) < (xa - xb) / 2 - .06)
    v_, t_ = surf.mesh(bed, (xb - .02, -yb - .03, zf - .03), (xa + .03, yb + .03, zt + .02), .014, 2); m = np.maximum(v_[:, 2] - zt, xb + .02 - v_[:, 0]); m = np.where(np.abs(m) < 1e-6, 1e-6, m); v_, t_, _, s = split(v_, t_, np.zeros(len(t_), int), m); v_, t_, _ = compact(v_, t_[s < 0]); g = thin(v_, t_, bed, .4); A('body/bed_inner', Geo.of([(a, b[:, ::-1], None if n is None else -n) for a, b, n in g.p]) + Geo.of([(a + (0 if n is None else n * .002), b, n) for a, b, n in g.p]), 'plastic', 'car', S_, (0, 0, .55), dirt=.5)
    # the caps on the sides: from the bed's lining over the edge down onto the skin
    x = np.linspace(xb + .02, xa - .01, 60); top = H.top_(x) - .003; o = side(np.column_stack([x, top - .055])); yo = o[:, 1] + .003; y2 = np.minimum(side(np.column_stack([x, top - .024]))[:, 1] + .002, yo - .006); L = [np.column_stack([x, y, z]) for y, z in ((yo - .004, top - .068), (yo, top - .055), (y2, top - .022), (y2 - .012, top - .006), (y2 - .026, top), (0 * x + yb + .004, top), (0 * x + yb - .006, top - .006), (0 * x + yb - .008, top - .045))]; V = np.vstack(L); n = len(x); q = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(L) - 1) for j in range(n - 1)]; g = Geo(V, np.array([(a, b, c_) for a, b, c_, d in q] + [(a, c_, d) for a, b, c_, d in q])); g = g + g.flip(); c.both('body/bed_cap_#', g, 'plastic', 'car', S_, (0, .1, .62), dirt=.3)
    hk = join([tube(bend([(x, k * (yb - .002), zt - .10), (x, k * (yb - .035), zt - .10), (x, k * (yb - .035), zt - .05), (x, k * (yb - .002), zt - .05)], .015), .005, 8) for x in (xb + .25, xa - .25) for k in (1, -1)]); A('body/bed_hooks', hk, 'zinc', 'body/bed_inner', S_, (0, 0, .65))
    for s, k in (('L', 1), ('R', -1)): p, q = np.array([xb + .16, k * (yb - .01), zt - .06]), np.array([xb - .005, k * (yb - .02), zt - .05]); A('body/bed_stay_' + s, cyl(.004, np.linalg.norm(q - p), .001, 8).aim(p, q), 'zinc', 'car', S_, (-.4, k * .1, .5), a=p, ap='car', b=q, bp=T, stretch=1)
    if has('rear', 'handle'): Q = big('rear', 'handle'); y = np.linspace(-.5, .5, 12) * (np.ptp(Q[:, 0]) - .03); A('body/tailgate_handle', sweep(rear(np.column_stack([y, 0 * y + Q[:, 1].mean()]), .003), rrect(.018, np.ptp(Q[:, 1]) * .8, .006), up=(0, 0, 1)), 'plastic_sm', G, S_, (-.90, 0, .35))
    rear_plate(c, R); y = np.linspace(-.14, .14, 14); A('brake_lamp_high', sweep(rear(np.column_stack([y, 0 * y + CO['hlamp']]), .001), rrect(.010, .014, .003), up=Z), 'L_brake', 'body/roof', 'lights', (-.6, 0, .62))


def top_things(c):
    """Cowl, wipers, aerial, rails."""
    A = c.add
    if got('', 'cowl'): q = piece('', 'cowl'); A('body/cowl', whole(skin(q, [(0, 0), (.0008, .0006), (.001, .012)], .008)), 'plastic', 'car', S_, (.1, 0, .70)); A('body/cowl', whole(back(q, .012)), 'plastic')
    v = piece('hood')[0]; hx0 = v[:, 0].min(); z0 = float(v[v[:, 0] < hx0 + .03, 2].max()); A('body/cowl_shelf', box(.24, 2 * shelf_w(hx0 - .02, z0 - .075), .004, .001, (hx0 - .02, 0, z0 - .075)) , 'paint_in', 'car', S_, (.05, 0, .45))
    Q = wind_yz(); ys = np.linspace(-W2, W2, 200); lo, _ = hull.span([(Q, 1)], 0, ys); w = np.isfinite(lo); lz = lambda y: np.interp(y, ys[w], lo[w]); wy = ys[w].max(); L = wy * 2
    for n, a, b in (('L', wy * .72, -wy * .16), ('R', -wy * .06, -wy * .80)):
        y = np.linspace(a, b, 40); xg = front(np.column_stack([y, lz(y) + .030 + .020 * np.linspace(0, 1, 40)])); N = normals(xg); nn = N[20]; pv = xg[0] + (.055, .03, -.030); W = 'body/wiper_%s_axis' % n; c.group(W, 'car', pv, S_, spin='wiper', axis=tuple(-nn), ratio=1.30 if n == 'L' else 1.25)
        A('body/wiper_' + n, sweep(xg + N * .0045, np.array([(-.0012, -.0045), (.0012, -.0045), (.0035, .002), (-.0035, .002)]), up=nn) + sweep(xg + N * .0085, rrect(.012, .005, .002), up=nn) + tube(np.array([pv, pv * .75 + (xg[18] + nn * .017) * .25 + (0, 0, .006), xg[18] + nn * .015]), .0055, 10, scale=[1.7, 1.1, .8]) + cyl(.013, .020, .003, 20).at(pv[0], pv[1], pv[2] - .012), 'plastic_sm', W, S_, (.35, 0, .95))
    an = CO.get('antenna', ('fin', None))
    if an[0]:
        x = an[1] if an[1] is not None else max(piece(p)[0][:, 0].max() for p in ('gate', 'spoiler') if got(p)) + .16 if BACK != 'lid' else float(rear([[0, big('rear', 'rwin')[:, 1].max()]])[0][0]) + .20; z = float(over([[x, 0]])[0][2])
        if an[0] == 'fin':
            def fin(P): u, y, w = P.T; t = np.clip((w - z + .004) / .058, 0, 1.2); lo, hi = x - .085 + .030 * t ** 2, x + .085 - .125 * t ** 1.3; return smax(smax(np.maximum(lo - u, u - hi), np.abs(y) - (.021 * (1 - t) + .004), .008), np.maximum(w - z - .055, z - .012 - w), .004)
            A('body/antenna', solid(fin, (x - .10, -.03, z - .015), (x + .10, .03, z + .065), .0028, .5), 'paint', 'body/roof', S_, (0, 0, .95))
        else: d = np.array([-.72, 0, .69]); p = np.array([x, 0, z]); A('body/antenna', lathe([(.0, .012), (.012, .011), (.018, .003), (.019, -.006), (0, -.006)], 24).at(*p) + tube(np.array([p + d * .006, p + d * an[2]]), .0032, 10, scale=[1.3, .8]), 'plastic_sm', 'body/roof', S_, (0, 0, .95))
    if CO.get('rails'):
        x0, x1 = CO['rails'][:2]; h = CO['rails'][2] if len(CO['rails']) > 2 else .035; d = c.roofline; x0 = max(x0, max(piece(p)[0][:, 0].max() for p in ('gate', 'spoiler') if got(p)) + .03); d = d[(d[:, 0] > x0) & (d[:, 0] < x1)][::-1]; d = over(np.column_stack([d[:, 0], np.polyval(np.polyfit(d[:, 0], d[:, 1], 2), d[:, 0]) - CO.get('rail_in', 0.)]));      # a long even curve, in from the roof's edge
        u = (d[:, 0] - x0) / (x1 - x0); lv = CO['rails'][3] if len(CO['rails']) > 3 else 0; rp = .06 / (x1 - x0) if lv else .07; up = (h if not lv else lv - .008 - d[:, 2]) * (sstep(0, rp, u) * sstep(1, 1 - rp, u)); hu = lambda q: float(up[np.argmin(np.abs(u - q))]); p = d + np.column_stack([0 * u, 0 * u + .012, up - .002]); c.both('body/roof_rail_#', sweep(smooth_path(p[::3] if not lv else p, 3), rrect(CO.get('rail_w', .026), .020, .008, 3), up=(0, 0, 1)), CO.get('rail_mat', 'satin'), 'body/roof', S_, (0, .12, .95)); g = [box(.05, .022, hu(q), .006, d[np.argmin(np.abs(u - q))] + (0, .012, hu(q) / 2 - .002)) for q in (.36, .66)]; c.both('body/roof_rail_#', join(g), 'gloss_black')
    if has('side', 'deflector'):                       # the flap ahead of a front wheel
        y0, y1 = CO.get('deflector', (.62, .86)); q = one('side', 'deflector'); g = ext(q, (y1 - y0) / 2, .002)._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]).at(0, (y0 + y1) / 2, 0); c.both('body/deflector_#', Geo.of([(v, np.vstack([t, t[:, ::-1]]), None) for v, t, n in g.p]), 'plastic', 'car', S_, (.4, .1, -.4), dirt=.5)
    if CO.get('steps'): x0, x1, y, z = CO['steps']; za, zb = z if isinstance(z, tuple) else (z, z); c.both('body/step_#', sweep(smooth_path([(x0, y - .10, za + .02), (x0 + .06, y, za), ((x0 + x1) / 2, y, (za + zb) / 2), (x1 - .06, y, zb), (x1, y - .10, zb + .02)], 8), rrect(.11, CO.get('step_h', .045), .016, 4), up=(0, 0, 1)), 'plastic', 'car', S_, (0, .8, -.1), dirt=.5)
    if CO.get('rbar'):                                  # the sports bar behind a pickup's cab
        x, y, z0, z1 = CO['rbar']; p = [(x + .10, y, z0), (x, y - .03, z1 - .10), (x - .02, y - .12, z1), (x - .02, 0, z1 + .01), (x - .02, -(y - .12), z1), (x, -(y - .03), z1 - .10), (x + .10, -y, z0)]; A('body/sports_bar', tube(smooth_path(np.array(p)[[0, 1, 2]], 6), .030, 18) + tube(np.array([p[2], p[3], p[4]]), .030, 18) + tube(smooth_path(np.array(p)[[4, 5, 6]], 6), .030, 18), 'gloss_black', 'car', S_, (-.1, 0, .8))


# ---------------------------------------------------------------- doors
DOOR = [w for w in 'FR' if has('side', w + 'D')]; SLIDE = CO.get('slide')                                                   # SLIDE: the back door on the right slides, the left one is a fixed panel
def glass_of(w): return [k for k in (('GF', 'GQ') if w == 'F' else ('GR', 'GX')) if has('side', k) and got(w + 'D', k)]
def door_out(w): return one('side', w + 'D')
def belt_z(w):
    """The window's lower edge over x."""
    G = [k for k in glass_of(w)]
    if not G: return lambda x: 0 * x + BELT
    q = np.vstack(polys('side', G[0])); x = np.linspace(q[:, 0].min() + .02, q[:, 0].max() - .02, 40); lo, _ = hull.span([(p, 1) for g in G for p in polys('side', g)], 0, x); m = np.isfinite(lo) & (lo < np.nanmin(lo) + .14); return lambda u: np.interp(u, x[m], lo[m])


def doors(c, only='FR'):
    A = c.add
    for w in [q for q in DOOR if q in only]:
        Q = door_out(w); GS = glass_of(w); wd = w + 'D'; bz = belt_z(w); hole = (lambda U, GS=GS: np.minimum.reduce([poly_sd(q, U) for g in GS for q in polys('side', g)])) if GS else (lambda U: np.full(len(U), 9.)); x0, x1 = Q[:, 0].min(), Q[:, 0].max(); z0, z1 = Q[:, 1].min(), Q[:, 1].max(); xe = xh = float(np.interp(.55, *front_edge(Q))); xm = (x0 + x1) / 2; hp = np.array([xh - .055, min(side([[xh - .055, z0 + .20]])[0][1], side([[xh - .055, BELT - .14]])[0][1], side([[xh - .02, BELT - .14]])[0][1]) - .030, .62]); lo = (x0 - .02, W2 * .5, z0 - .02); hi = (x1 + .02, W2 + .06, z1 + .03)
        def shell_(P):
            D = -H.sides(P); x, y, z = P.T; U = P[:, [0, 2]]; u = poly_sd(Q, U); b = bz(x); core = smax(u + .040 - .016 * sstep(b, b + .05, z), np.abs(D - .043) - .029 + .012 * sstep(b + .02, b + .08, z), .010); fl = np.maximum(u + .0045, np.abs(D - .0125) - .0085); d = smin(core, fl, .006); d = smax(d, -(hole(U) + .010), .005); d = smax(d, -np.maximum(np.hypot(x - xm, z - .52) - .13, .05 - D), .01); return np.maximum(d, .0025 + F_(P))
        inner = trimmed(shell_, lo, hi, .0078, lambda v: .003 - hole(v[:, [0, 2]])); sk = skin(near(piece(wd), H.dents)); upb = lambda v, bz=bz: bz(v[:, 0]) - .012 - v[:, 2]; bk, bk2 = tint(back(piece(wd)), upb); inner, inner2 = tint(inner, lambda v, u=upb: np.minimum(u(v), .034 + H.sides(v))); edge = band(Q, .0045, .004, .0225); reveal = join([band(q, -.0032, .003, .062, 260) for g in GS for q in polys('side', g)]) if GS else None; trs = [piece(wd, 'trim')] if got(wd, 'trim') else []; tr = join([skin(fine(q), [(0, 0), (.0005, .0004), (.0007, .010)], .0010) for q in trs]) if trs else None; seal = tube(side(ring(Q, 200, .030), .026), .0070, 8, True); cl = skin(piece(wd, 'clad'), CLAD, -.004) if got(wd, 'clad') else None
        HQ = big('side', 'handle_' + w.lower()) if has('side', 'handle_' + w.lower()) else None
        if HQ is not None:
            hc = (HQ.min(0) + HQ.max(0)) / 2; hl = min(max(np.ptp(HQ[:, 0]) / 2, .07), .13); yh = side([hc])[0][1]
            X = np.linspace(-hl, hl, 41); a = np.abs(X) / hl; o_ = np.interp(np.abs(X), [0, hl - .040, hl - .024, hl - .010, hl], [.0165, .0155, .0120, .0030, -.0060]); o_ = np.convolve(np.pad(o_, 3, mode='edge'), np.ones(7) / 7, 'valid'); base = side(np.column_stack([X + hc[0], 0 * X + hc[1]])); ye = np.polyval(np.polyfit(X[a > .72], base[a > .72, 1], 2), X); p_ = base * [1, 0, 1] + np.column_stack([0 * X, ye + o_, 0 * X])
            handle = sweep(p_, rrect(.0105, .0235, .0046, 5), up=(0, 0, 1), scale=.80 + .20 * (1 - a ** 4))
        else: handle = None
        for s, k in (('L', 1), ('R', -1)):
            f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = w + s; Hn = 'door_%s_hinge' % n; o = lambda a, b=0, e=0: (e, k * a, b); d = 'door_%s/' % n; sl = w == 'R' and SLIDE
            if sl and s == 'L': c.group(Hn, 'car', tuple(hp * [1, k, 1]), S_)
            elif sl: c.group(Hn, 'car', tuple(hp * [1, k, 1]), S_, hinge=n, axis=(0, 0, 1), open=0, slide=[SLIDE[0], k * SLIDE[1], 0.])
            else: c.group(Hn, 'car', tuple(hp * [1, k, 1]), S_, hinge=n, axis=(0, 0, -k), open=1.13)
            A(d + 'skin', f(sk), 'paint', Hn, S_, o(.95)); A(d + 'skin', f(bk), 'paint_in'); bk2.p and A(d + 'skin', f(bk2), 'dash_low'); A(d + 'inner', f(edge), 'paint_in', Hn, S_, o(.72)); A(d + 'inner', f(inner), 'paint_in'); inner2.p and A(d + 'inner', f(inner2), 'dash_low'); reveal is not None and A(d + 'inner', f(reveal), 'dash_low'); tr is not None and A(d + 'window_trim', f(tr), PAINT_TRIM, d + 'skin', S_, o(1.10)); A(d + 'seal', f(seal), 'seal', Hn, S_, o(.60)); cl is not None and A(d + 'cladding', f(cl), 'plastic', d + 'skin', S_, o(1.05), dirt=.4)
            if handle is not None: A(d + 'handle', f(handle), CO.get('handle', 'paint'), d + 'skin', S_, o(1.12))
            if sl:
                zr = CO.get('rail_z', BELT - .16); s == 'R' and A('body/slide_rail', sweep(side(np.column_stack([np.linspace(x0 - SLIDE[0] * -1 * .92 if SLIDE[0] < 0 else x0, x0 - .02, 24), np.full(24, zr)]), .004), rrect(.012, .022, .004), up=(0, 0, 1)).flip(), 'plastic_sm', 'car', S_, (0, -.7, .1)); continue
            hg = lambda z: box(.060, .010, .055, .003, (hp[0] - .015, hp[1] - .040, z)) + cyl(.0085, .070, .002, 16).at(hp[0], hp[1], z - .035) + box(.045, .045, .008, .002, (hp[0] - .012, hp[1] - .018, z)); bh = lambda z: box(.010, .050, .055, .003, (hp[0] + .022, hp[1] - .022, z)) + box(.03, .02, .012, .002, (hp[0] + .010, hp[1] - .004, z + .012)); zz = (z0 + .20, BELT - .14)
            A(d + 'hinges', f(join([hg(z) for z in zz])), 'steel_black', Hn, S_, o(.60, 0, .06)); A('body/door_hinge_posts_' + n, f(join([bh(z) for z in zz])), 'steel_black', 'car', S_, o(.38, 0, .06)); zl = min(.70, BELT - .2); xl = back_edge(Q, zl); yl = side([[xl + .05, zl]])[0][1]; A(d + 'latch', f(box(.022, .030, .085, .004, (xl + .038, yl - .042, zl)) + box(.012, .012, .03, .002, (xl + .030, yl - .042, zl))), 'zinc', Hn, S_, o(.62, 0, -.06)); A('body/striker_' + n, f(tube(bend([(xl + .012, yl - .075, zl - .015), (xl + .012, yl - .048, zl - .015), (xl + .012, yl - .048, zl + .015), (xl + .012, yl - .075, zl + .015)], .006), .0045, 8)), 'zinc', 'car', S_, o(.40, 0, -.06))


def front_edge(Q): z = np.linspace(Q[:, 1].min() + .01, Q[:, 1].max() - .01, 60); return z, hull.span([(Q, 1)], 1, z)[1]
def back_edge(Q, z): return float(hull.span([(Q, 1)], 1, np.array([z]))[0][0])


def frames(c):
    """The side of the shell round the openings: pillars, rail and sill in one pressing."""
    Qs = [door_out(w) for w in DOOR]; al = np.vstack(Qs); x0, x1 = al[:, 0].min() - .10, al[:, 0].max() + .07; mn = lambda U: np.minimum.reduce([poly_sd(q, U) for q in Qs])
    def frame(P): D = -F_(P); Ds = -H.sides(P); x, y, z = P.T; u = mn(P[:, [0, 2]]) + .034; d = smax(smax(-u, Ds - .088, .024), .024 - np.minimum(D, Ds), .030); r = H.wheelwell(P, .03); return np.maximum(np.maximum(d, -r), np.maximum(np.maximum(x - x1, x0 - x), al[:, 1].min() - .06 - z))
    lo_, up_ = tint(solid(frame, (x0 - .02, W2 * .5, al[:, 1].min() - .08), (x1 + .02, W2 + .05, al[:, 1].max() + .07), .0082, .24), ABOVE); c.both('body/side_frame_#', lo_, 'paint_in', 'car', S_, (0, .32, .20)); up_.p and c.both('body/side_frame_#', up_, 'dash_low')
    for w, q in zip(DOOR, Qs): c.both('body/aperture_seal_%s_#' % w, tube(side(ring(q, 190, .032), .050), .0075, 8, True), 'seal', 'body/side_frame_#', S_, (0, .44, .22))


def mirrors(c):
    MS, MT = big('side', 'mirror'), big('top', 'mirror'); MT = np.column_stack([MT[:, 0], np.abs(MT[:, 1])]); MF = max(polys('front', 'mirror'), key=lambda q: np.ptp(q, 0).prod()) if len(polys('front', 'mirror')) == 1 else one('front', 'mirror'); MF = np.column_stack([np.abs(MF[:, 0]), MF[:, 1]]); yi = CO.get('mirror_y', MF[:, 0].min() + .01); fr = lambda P: poly_sd(MF, P[:, 1:]); A = c.add; MR = CO.get('mirror_r', .030)
    def mir(P): return smax(smax(smax(poly_sd(MS, P[:, [0, 2]]), poly_sd(MT, P[:, :2]), MR), fr(P), MR), yi - P[:, 1], .02)
    lo = np.array([max(MS[:, 0].min(), MT[:, 0].min()), yi, max(MS[:, 1].min(), MF[:, 1].min())]) - .015; hi = np.array([min(MS[:, 0].max(), MT[:, 0].max()), MT[:, 1].max(), MF[:, 1].max()]) + .015; e = MT[MT[:, 1] > yi + .02]; y_ = np.linspace(yi + .03, e[:, 1].max() - .03, 12); xb, _ = hull.span([(MT, 1)], 1, y_); k = np.polyfit(y_[np.isfinite(xb)], xb[np.isfinite(xb)], 1); xb_ = lambda y: np.polyval(k, y); bk = lambda P: P[:, 0] - xb_(P[:, 1])               # the plane where its glass is
    F = lambda P: smax(mir(P), -np.maximum(mir(P) + .007, bk(P) - .022), .002); v, t = surf.mesh(F, lo, hi, .0042, 3); zc = float(np.percentile(MF[:, 1], CO.get('mirror_cut', 28))); v, t, _, m = split(v, t, np.zeros(len(t), int), np.maximum(zc - v[:, 2], .010 - bk(v))); m = m < 0
    def cm(q): a, b, _ = compact(v, t[q]); return thin(a, b, F, .4)
    g = inset(MF, .013, 90); g = g[g[:, 0] > yi + .008]; V_ = np.column_stack([xb_(g[:, 0]) + .012, g]); cc = V_.mean(0); V_ = np.vstack([V_, cc]); i = np.arange(len(g)); tr = np.column_stack([i, np.roll(i, -1), 0 * i + len(g)]); e_ = np.cross(V_[tr[:, 1]] - V_[tr[:, 0]], V_[tr[:, 2]] - V_[tr[:, 0]])[:, 0].sum(); gl = Geo(V_, tr if e_ < 0 else tr[:, ::-1]); C0 = np.array([MS[:, 0].mean(), yi + .035, MF[:, 1].min() + np.ptp(MF[:, 1]) * .25]); C1 = side([[C0[0] + .015, C0[2] - .035]])[0] - (0, .012, 0); arm = solid(lambda P: smin(dcap(P, C1, C0, .021), dbox(P, C1 + (0, .006, 0), (.036, .014, .024), .012), .015), np.minimum(C0, C1) - .06, np.maximum(C0, C1) + .06, .0050, .4)
    ys = np.linspace(yi + .05, MT[:, 1].max() - .012, 24); st, no = surf.cast(mir, np.column_stack([np.full(24, hi[0] + .1), ys, np.full(24, MF[:, 1].mean())]), np.array([-1., 0, 0]), .6, 200); st = st[~no]
    for s, k_ in (('L', 1), ('R', -1)):
        f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = 'door_F' + s; pr = n + '/skin'; o = lambda a: (0, k_ * a, .05); Mn = n + '/mirror_'; A(Mn + 'arm', f(arm), 'gloss_black', pr, S_, o(1.15)); A(Mn + 'housing', f(cm(m)), CO.get('mirror', 'paint'), pr, S_, o(1.28)); A(Mn + 'housing', f(cm(~m)), 'gloss_black'); A(Mn + 'glass', f(gl), 'mirror', Mn + 'housing', S_, (-.12, k_ * 1.28, .05)); len(st) > 6 and A(Mn + 'indicator', f(sweep(st, rrect(.0035, .0075, .0015, 2), up=(0, 0, 1))), 'L_ind' + s, Mn + 'housing', 'lights', (.12, k_ * 1.28, .05))


# ---------------------------------------------------------------- glass
def pane(q, off=.0012, t=.0046): v, n, f = q; a = v - n * off; b = a - n * t; e = surf.boundary(f); e = e[~mid(v[e].mean(1))]; k = len(v); return Geo(a, f, n) + Geo(b, f[:, ::-1], -n) + Geo(np.vstack([a, b]), np.vstack([np.column_stack([e[:, 1], e[:, 0], e[:, 0] + k]), np.column_stack([e[:, 1], e[:, 0] + k, e[:, 1] + k])]))
def split_(q, phi):
    v, n, t = q; ph = phi(v); ph[np.abs(ph) < 1e-5] = 1e-5; v, t, _, s = split(v, t, np.zeros(len(t), int), ph); n = nm(v, F_); n[np.abs(v[:, 1]) < 1e-5, 1] = 0; r = []
    for k in (s < 0, s > 0): a, b, u = compact(v, t[k]); r.append((a, n[u], b))
    return r
def dots(Q, cast_):
    g = []; L = np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]), axis=0), axis=1).sum()
    for i, (d, r) in enumerate(((.0045, .0017), (.0095, .0013), (.0140, .0009))):
        n = int(L / .0072); p = cast_(ring(Q, n * 2, d)[i % 2::2], 0); N = normals(p); p = p - N * .0010; h = np.array([0, 1., 0]); U = np.cross(h, N); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(N, U); a = np.arange(6) * np.pi / 3; V = p[:, None] + r * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None]); f = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]); g.append(Geo(V.reshape(-1, 3), (np.arange(len(p))[:, None, None] * 6 + f).reshape(-1, 3), np.repeat(N, 6, 0)))
    return join(g)
def mergeq(L):
    """Several cut pieces as one."""
    v, n, t = [], [], []; k = 0
    for a, b, f in L: v.append(a); n.append(b); t.append(f + k); k += len(a)
    v, n, t = np.vstack(v), np.vstack(n), np.vstack(t); q = np.round(v / 4e-6).astype(np.int64); _, i, inv = np.unique(q, axis=0, return_index=True, return_inverse=True); t = inv.ravel()[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return v[i], n[i], t


def glass(c):
    A = c.add; G = 'glass'; rp = [p for p in ('gate', 'shell', 'spoiler', 'roof') if got(p, 'rglass')]; rear_in = 'body/tailgate' if BACK == 'hatch' else 'car'
    for f, n, v_, ca, pr, o in (('wglass', 'windshield', 'front', front, 'car', (.55, 0, .75)), ('rglass', 'rear_window', 'rear', rear, rear_in, (-1.0, 0, .55))):
        cl = {'front': 'wind', 'rear': 'rwin'}[v_]
        if f == 'rglass' and not rp: continue
        q = piece('', f) if f == 'wglass' else mergeq([piece(p, f) for p in rp]); Qo = wind_yz() if f == 'wglass' else big(v_, cl); Qi = big(v_, cl + '_clear') if has(v_, cl + '_clear') and f == 'rglass' else None
        if Qi is None or np.ptp(Qi, 0).prod() > np.ptp(Qo, 0).prod() * .97: Qi = inset(Qo, .035, 200)
        a, b = split_(q, lambda v: poly_sd(Qi, v[:, 1:])); pan = whole(pane(a)); split2 = BACK == 'barn' and f == 'rglass'
        if split2:
            for s, k in (('L', 1), ('R', -1)): h = (lambda z: z) if k > 0 else (lambda z: z.flip()); A('glass/rear_window_' + s, h(pane(a)), CO.get('rear_glass', 'glass'), 'body/tailgate_' + s, G, o); A('glass/rear_window_' + s, h(pane(b)), 'gloss_black')
            continue
        A('glass/' + n, pan, 'glass' if f == 'wglass' else CO.get('rear_glass', 'glass'), pr, G, o); A('glass/%s_frit' % n, whole(pane(b)) + dots(Qi, ca), 'gloss_black', 'glass/' + n, G, o); A('glass/%s_bond' % n, sweep(ca(ring(Qo, 200, .012), .012), rrect(.010, .008, .002, 2), True), 'rubber', 'glass/' + n, G, tuple(np.array(o) * .85))
        if f == 'rglass':
            z0, z1 = Qi[:, 1].min() + .03, Qi[:, 1].max() - .03; g = []
            for z in np.linspace(z0, z1, 9): lo, hi = hull.span([(Qi, 1)], 1, np.array([z])); y = np.linspace(lo[0] + .03, hi[0] - .03, 40); g.append(tube(rear(np.column_stack([y, 0 * y + z]), .0070), .0007, 4))
            A('glass/rear_heater', join(g), 'copper', 'glass/rear_window', G, (-.95, 0, .52))
    for w in DOOR:
        for g_ in glass_of(w):
            g = pane(piece(w + 'D', g_), .0022, .0036); Q = big('side', g_); run = tube(side(ring(Q, 160), .004), .0040, 8, True); m = 'glass' if w == 'F' else CO.get('rear_glass', 'glass')
            for s, k in (('L', 1), ('R', -1)): f = (lambda z: z) if s == 'L' else (lambda z: z.flip()); n = 'glass/door_' + w + s + ('' if g_ in ('GF', 'GR') else '_fixed'); A(n, f(g), m, 'door_%s_hinge' % (w + s), G, (0, k * 1.25, .1)); A(n.replace('door', 'run_channel'), f(run), 'seal', 'door_%s_hinge' % (w + s), G, (0, k * 1.16, .1))
    for g_ in ('GX', 'GQ'):
        for p, pr in (('shell', 'body/side_#'), ('fender', 'body/fender_#')):
            if got(p, g_): c.both('glass/%s_%s_#' % ({'GX': 'side', 'GQ': 'quarter'}[g_], p), pane(piece(p, g_), .0022, .0036), CO.get('rear_glass', 'glass') if p == 'shell' else 'glass', pr, G, (0, .75, .2)); c.both('glass/%s_%s_seal_#' % ({'GX': 'side', 'GQ': 'quarter'}[g_], p), tube(side(ring(big('side', g_), 90), .003), .0035, 8, True), 'seal', pr, G, (0, .70, .2))


# ---------------------------------------------------------------- lamps
def lamp_plane(q, end):
    """The flat view to look at a lamp in: along its own mean direction; and its outline there."""
    v, n, t = q; a = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); s = n[t].mean(1); w = np.linalg.norm(a, axis=1); D = (s * w[:, None]).sum(0) * [1, 1, 0]; D /= np.linalg.norm(D); U = np.array([-D[1], D[0], 0]); U = U if U[1] > 0 else -U; e = surf.boundary(t); nx = {}
    for i, j in e: nx.setdefault(i, []).append(j)
    best = []
    while nx:
        i0 = next(iter(nx)); L = [i0]; i = i0
        while i in nx:
            j = nx[i].pop(); 
            if not nx[i]: del nx[i]
            if j == i0: break
            L.append(j); i = j
        if len(L) > len(best): best = L
    p = v[best]; Q = np.column_stack([p @ U, p[:, 2]])
    from shapely.geometry import Polygon
    g = Polygon(Q).buffer(0); g = max(g.geoms, key=lambda z: z.area) if g.geom_type != 'Polygon' else g; return U, D, ring(np.array(g.exterior.coords)[:-1], 260)


def lamp(c, end, q, base, parent, out):
    U, D, Q = lamp_plane(q, end); far = 3.0; e = 1 if end == 'front' else -1; o = lambda a, y=0., z=0.: (out[0] + e * a, out[1] + a * .4 + y, out[2] + z); cast_ = lambda u, z, b=0.: on(U * np.reshape(u, (-1, 1)) + Z * np.reshape(z, (-1, 1)) + D * far, -D, b, far + .2, 220); dep = lambda u, z: cast_(u, z) @ D; sd = lambda u, z: poly_sd(Q, np.column_stack([u, z])); lo, hi = Q.min(0), Q.max(0); from shapely.geometry import Polygon; thick = Polygon(Q).area / max(np.ptp(Q, 0)); d1 = .060 if end == 'front' else .036; wall = min(.016, thick * .22)
    f = lambda u, z: dep(u, z) - .008 - d1 * sstep(0, wall, -sd(u, z)); g = sheet(f, lo[0] - .004, hi[0] + .004, lo[1] - .004, hi[1] + .004, .0050, [], lambda u, z: sd(u, z) + .0004, .0016, .6)._map(np.column_stack([U, Z, D])); g = g if np.linalg.det(np.column_stack([U, Z, D])) > 0 else Geo.of([(v, t[:, ::-1], n) for v, t, n in g.p]); two(c, base + 'housing', g + Geo.of([(v, t[:, ::-1], None if n is None else -n) for v, t, n in g.p]), 'housing', parent, out)
    f2 = lambda u, z: dep(u, z) - .0125 - d1 * sstep(0, wall, .0055 - sd(u, z)); g = sheet(f2, lo[0] - .004, hi[0] + .004, lo[1] - .004, hi[1] + .004, .0050, [], lambda u, z: sd(u, z) - .0052, .0010, .4)._map(np.column_stack([U, Z, D])); g = g if np.linalg.det(np.column_stack([U, Z, D])) > 0 else Geo.of([(v, t[:, ::-1], n) for v, t, n in g.p]); two(c, base + 'housing', g + Geo.of([(v, t[:, ::-1], None if n is None else -n) for v, t, n in g.p]), 'plastic_sm', parent, out)            # black behind
    v, n, t = q; a, b, d = surf.rolled(v - n * .0004, n, t, [(0, 0), (.0006, .0005), (.0006, .012)], mid); two(c, base + 'lens', Geo(a, d, b), 'lens' if end == 'front' else 'lens_red', base + 'housing', o(.55)); return U, D, Q, cast_, sd, o, thick


def rooms(Q, n, least):
    """The n roomiest places inside an outline, apart from each other: (u, z, radius)."""
    lo, hi = Q.min(0), Q.max(0); u, z = np.meshgrid(np.arange(lo[0], hi[0], .003), np.arange(lo[1], hi[1], .003)); P = np.column_stack([u.ravel(), z.ravel()]); r = -poly_sd(Q, P); out = []
    for _ in range(n):
        i = r.argmax()
        if r[i] < least: break
        out.append((P[i, 0], P[i, 1], r[i])); d = np.hypot(*(P - P[i]).T); r = np.minimum(r, d - r[i] * .95)
    return out


def lamps(c):
    A = c.add; F = np.array([1., 0, 0]); ai = lambda g, p, D: g.aim(p, np.array(p) + D); hs = CO.get('head', {})
    U, D, Q, cast_, sd, o, th = lamp(c, 'front', piece('', 'head'), 'headlamp_#/', 'car', (.55, .12, .15)); N = 'headlamp_#/'; HO = N + 'housing'; R = rooms(Q, 3, .011)
    R = sorted(R, key=lambda q: -q[2])[:hs.get('eyes', 2)]
    for i, (u, z, r0) in enumerate(R):
        r = min(r0 - .009, .032); p = cast_([u], [z], .046)[0]
        if r < .006: continue
        for _ in range(12):                                 # its ring well behind the lens
            a = np.linspace(0, 2 * np.pi, 16); q_ = np.array(p) + np.column_stack([0 * a + .008, r * np.cos(a), r * np.sin(a)]); e_ = F_(q_ * [1, 1, 1]).max() + .006
            if e_ <= 0: break
            p = p - F * max(e_, .002)
        if i == 0 or hs.get('led'): a = np.linspace(0, np.pi / 2, 12); two(c, N + 'projector' + '_2' * i, ai(lathe([(r * .8 * np.sin(q_), r * .52 * np.cos(q_)) for q_ in a][::-1] + [(0, r * .52)], 36), p, F), 'bulb', HO, o(.30)); two(c, N + 'projector_ring' + '_2' * i, ai(lathe([(r + .003, -.022), (r + .0025, -.002), (r, .006), (r * .86, .004), (r * .8, -.002), (r * .8, -.022)], 40), p, F), 'chrome', HO, o(.24)); two(c, N + ('low_beam' if i == 0 else 'high_beam'), ai(cyl(r * .76, .003, .001, 28), p - F * .010, F), 'L_low' if i == 0 else 'L_high', HO, o(.18))
        else: par = [(q_, .55 * q_ ** 2 / .026 - .020) for q_ in np.linspace(.004, r, 12)]; g = ai(lathe(par, 40), p, F); two(c, N + 'high_reflector', g + ai(lathe(par[::-1], 40), p, F), 'reflector', HO, o(.24)); two(c, N + 'high_beam', ai(lathe([(.0058, -.020), (.0058, -.004), (.0045, .001), (0, .003)], 18), p, F), 'L_high', HO, o(.28))
        two(c, N + 'socket', ai(cyl(max(r, .014), .045, .004, 24), p - F * .066, F), 'nylon', HO, (.35, .10, .12))
    inn = inset(Q, min(.011, th * .22), 320); lo, hi = inn.min(0), inn.max(0); cy = np.interp(inn[:, 0], *mids(inn)); dr = hs.get('drl', 'low')
    sel = {'low': (inn[:, 1] < cy) & (inn[:, 0] < hi[0] - .02), 'top': (inn[:, 1] > cy) & (inn[:, 0] < hi[0] - .02), 'ring': np.ones(len(inn), bool), 'inner': inn[:, 0] < lo[0] + (hi[0] - lo[0]) * .45, 'outer': inn[:, 0] > lo[0] + (hi[0] - lo[0]) * .55}[dr]; p = run_of(inn, sel); two(c, N + 'drl', tube(cast_(p[:, 0], p[:, 1], .014)[::2], .0046, 10, closed=dr == 'ring'), 'L_drl', HO, o(.40))
    isel = {'low': (inn[:, 1] > cy) & (inn[:, 0] > (lo[0] + hi[0]) / 2), 'top': (inn[:, 1] < cy) & (inn[:, 0] > (lo[0] + hi[0]) / 2)}.get(dr, (inn[:, 0] > hi[0] - (hi[0] - lo[0]) * .3)); inn2 = inset(Q, min(.020, th * .36), 320); p = run_of(inn2, isel); len(p) > 5 and two(c, N + 'indicator', tube(cast_(p[:, 0], p[:, 1], .024)[::2], .0042, 8), 'L_ind#', HO, o(.36)); b = []
    for k in range(4):
        q = inset(Q, .006 + .0036 * k, 240); e = np.interp(q[:, 0], *mids(inn)); m = (q[:, 1] > e) if dr != 'top' else (q[:, 1] < e); p = run_of(q, m); len(p) > 5 and b.append(tube(cast_(p[:, 0], p[:, 1], .020 + .008 * k)[::2], .0008, 5))
    b and two(c, N + 'bezel', join(b), 'satin', HO, o(.32))
    tl = [(p, piece(p, 'tail')) for p in ('shell', 'rbump', 'bedside') if got(p, 'tail')]; gt = [piece('gate', 'tail')] if got('gate', 'tail') and len(piece('gate', 'tail')[2]) > 400 else []
    for base, L, pr, ow, main in ((['taillamp_#/', mergeq([q for _, q in tl]), 'car', (-.55, .30, .15), 1],) if tl else ()) + ((['taillamp_gate_#/', gt[0], 'body/tailgate' if BACK != 'barn' else 'body/tailgate_#', (-.95, .05, .35), 0],) if gt else ()):
        U, D, Q, cast_, sd, o, th = lamp(c, 'rear', L, base, pr, ow); HO = base + 'housing'; q = inset(Q, min(.011, th * .22), 260); two(c, base + 'tail', tube(cast_(q[:, 0], q[:, 1], .012)[::2], .0042, 8, True), 'L_tail', HO, o(.25)); q2 = inset(Q, min(.024, th * .40), 200)
        lo, hi = q2.min(0), q2.max(0); tall = hi[1] - lo[1] > hi[0] - lo[0]; s = 1 if tall else 0; rng = lambda a, b: np.linspace(lo[s] + (hi[s] - lo[s]) * a, lo[s] + (hi[s] - lo[s]) * b, 9)
        def block(a, b, mat, nm_):
            g = []
            for w in rng(a, b):
                x0, x1 = hull.span([(q2, 1)], s, np.array([w]))
                if np.isfinite(x0[0]) and x1[0] - x0[0] > .006: t = np.linspace(x0[0], x1[0], 8); g.append(tube(cast_(*( (t, 0 * t + w) if tall else (0 * t + w, t)), .020), .0030, 7))
            g and two(c, base + nm_, join(g), mat, HO, o(.20))
        if main: block(.55, .98, 'L_brake', 'brake'); block(.27, .48, 'L_ind#', 'indicator'); block(.02, .20, 'L_rev', 'reverse')
        else: block(.05, .95, 'L_tail', 'tail_bars')


def mids(q):
    """The middle height of an outline over its length."""
    x = np.linspace(q[:, 0].min() + .001, q[:, 0].max() - .001, 60); a, b = hull.span([(q, 1)], 0, x); m = np.isfinite(a); return x[m], ((a + b) / 2)[m]
def run_of(q, m):
    """The longest unbroken stretch of a closed line where m holds."""
    if m.all(): return q
    k = int(np.argmin(m)); q, m = np.roll(q, -k, 0), np.roll(m, -k); e = np.nonzero(np.diff(np.r_[0, m.astype(int), 0]))[0].reshape(-1, 2)
    if not len(e): return q[:0]
    a, b = max(e, key=lambda z: z[1] - z[0]); return q[a:b]


def build(c, what='shell'): dict(shell=shell, door_F=lambda c: doors(c, 'F'), door_R=lambda c: doors(c, 'R'), frames=lambda c: (frames(c), mirrors(c)), glass=glass, lamps=lamps, trim=lambda c: None)[what](c)


if __name__ == '__main__':
    import time; t = time.time(); r = pieces(); print('%.1f s' % (time.time() - t), {k: len(q[2]) for k, q in r.items()})
