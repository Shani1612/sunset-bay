"""Step 2 of the road system (ROADS_RULES.md): the surface and the markings of every street as one drawing, from the smooth lines and
profiles of roads_align.py. The asphalt is one shape: the streets' bands, their tapers and the corners' curves together; the pavements, kerbs,
islands and dropped kerbs follow from it, and the markings from each road's line and lanes. Nothing is drawn by hand.
Out: city/assets/tlv/roads.json.txt (lines, profiles, where each road ends before its junctions: s0, s1) and azr.json.txt (the drawing, for
azSurf() in city/index.html).  Run: python (shapely 2.1+, scipy) tools/tlv/roads_build.py [-v]"""
import base64, collections, glob, gzip, json, math, os, pickle, struct, sys, time
from multiprocessing import Pool
t0 = time.time()
if '-t' in sys.argv: import faulthandler; faulthandler.dump_traceback_later(int(sys.argv[sys.argv.index('-t') + 1]), exit=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import road_rules as RR, roads_align, survey
import shapely
from shapely import wkb, STRtree, prepare
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import substring, unary_union
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '../../city/assets/tlv'); say = lambda *a: print(round(time.time() - t0, 1), *a, flush=True) if '-v' in sys.argv else None
polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]; MAIN = ('primary', 'secondary'); XL = lambda lon: (lon - 34.7741) * 111320 * math.cos(math.radians(32.0778)); Zl = lambda lat: (32.0778 - lat) * 110574; X = XL
def cached(name, src, f):                          # (a step's result kept while its sources stay as they are)
    c = os.path.join(D, 'raw-cache-%s.pkl' % name); k = [open(os.path.join(D, x), 'rb').read() for x in src]
    if os.path.exists(c):
        k0, v = pickle.load(open(c, 'rb'))
        if k0 == k: return v
    v = f(); pickle.dump((k, v), open(c, 'wb')); return v
from concurrent.futures import ThreadPoolExecutor
TP = ThreadPoolExecutor(4)
def clip(g, x0, z0, x1, z1):                       # (the fast clip fails now and then on a corner that touches the square: then the slow one)
    try: return shapely.clip_by_rect(g, x0, z0, x1, z1).buffer(0)
    except shapely.errors.GEOSException: return g.buffer(0).intersection(box(x0, z0, x1, z1))
def BU(g, *ds, a=160):                             # (g.buffer(d) one after another with round joins, in squares side by side: many times faster on the whole city)
    if g.is_empty: return g
    m = sum(abs(d) for d in ds) * 1.5 + 2; x0, z0, x1, z1 = g.bounds; z0 -= m; z1 += m; I = range(math.floor((x0 - m) / a), math.floor((x1 + m) / a) + 1); J_ = range(math.floor(z0 / a), math.floor(z1 / a) + 1); ps = polys(g); shapely.prepare(ps); t = STRtree(ps)
    def col(i):
        o = []; near = [clip(ps[k], i * a - m, z0 - m, i * a + a + m, z1 + m) for k in t.query(box(i * a - m, z0 - m, i * a + a + m, z1 + m))]; near = [q for n in near for q in polys(n)]; u = STRtree(near)
        for j in J_:
            c = [clip(near[k], i * a - m, j * a - m, i * a + a + m, j * a + a + m) for k in u.query(box(i * a - m, j * a - m, i * a + a + m, j * a + a + m))]
            if not c: continue
            c = unary_union(c)
            for d in ds: c = c.buffer(d, join_style=1)
            o += polys(clip(c, i * a, j * a, i * a + a, j * a + a))
        return o
    return unary_union([q for o in TP.map(col, I) for q in o])
class Cut:                                         # (a big shape in squares, to ask about one place quickly)
    def __init__(s, g, a=60):
        x0, z0, x1, z1 = g.bounds if not g.is_empty else (0, 0, 0, 0); s.p = []
        for i in range(math.floor(x0 / a), math.floor(x1 / a) + 1):
            c = clip(g, i * a, z0 - 1, i * a + a, z1 + 1)
            if not c.is_empty: s.p += [q for j in range(math.floor(z0 / a), math.floor(z1 / a) + 1) for q in polys(clip(c, i * a, j * a, i * a + a, j * a + a))]
        s.t = STRtree(s.p)
    def area(s, h): return sum(s.p[i].intersection(h).area for i in s.t.query(h))
    def at(s, h): return unary_union([s.p[i] for i in s.t.query(h)])
# @step junctions
AZ = json.load(open(OUT + '/az.json.txt')); RJ = cached('align', ('roads_src.json.gz', 'osm_ref.py', 'osm_ref.json.gz', 'roads_align.py', 'road_rules.py', 'survey.py', 'survey/hashalom.json', 'osm_restr.json', '../../data/tlv_road_overrides.json'), lambda: roads_align.align('-v' in sys.argv)); N = RJ['nodes']; XY = RJ['XY']; say('lines')
# ---- the roads
E = {}
for k, e in enumerate(RJ['edges']):
    if e.get('tunnel') and not e.get('az'): continue
    P = roads_align.thin([p for i, p in enumerate(e['P']) if i == 0 or math.dist(p, e['P'][i - 1]) > 1e-6] or e['P']); n = max(1, e['lf'] + e['lb']); LW = n * e['lw']; g = e.get
    if len(P) < 2 or LineString(P).length < .05: continue
    E[k] = dict(k=k, a=e['a'], b=e['b'], P=P, q=LineString(P), lf=e['lf'], lb=e['lb'], lw=e['lw'], LW=LW, hl=LW / 2 + g('cl', 0) + g('pl', 0), hr=LW / 2 + g('cr', 0) + g('pr', 0), sl=0 if g('ml') else g('sl', 0), sr=0 if g('mr') else g('sr', 0), ml=g('ml', 0), mr=g('mr', 0), gl=g('gl', 0), gr=g('gr', 0),
                pl=g('pl', 0), pr=g('pr', 0), cl=g('cl', 0), cr=g('cr', 0), type=e['type'], c=e['c'], name=g('name') or '', az=1, lo=1 if e['lo'] else 0, tn=g('tn'), one=1 if g('oneway') else 0, mp=g('mp', 0), bf=g('bf', 0), bb=g('bb', 0), tf=g('tf') or '', tb=g('tb') or '', nm=g('nm', 0), rd=g('rd', 0), dk=g('dk'), real=g('az') or g('sf'), s0=0., s1=0., inJ=0, src=e, draw=not g('tunnel'))
for c in set(RJ['ring'].values()):               # (a roundabout has one width all the way round)
    g = [E[k] for k, v in RJ['ring'].items() if v == c and k in E]
    for e in g: e['pl'] = e['pr'] = e['cl'] = e['cr'] = 0      # (no parking in a ring: one wide lane, 5 m)
    for w in ('hl', 'hr'):
        m = max(2.5, *[e['LW'] / 2 for e in g])
        for e in g: e[w] = m
for e in E.values(): e['L'] = e['q'].length; e['h'] = max(e['hl'], e['hr']); e['s1'] = e['L']; e['t'] = {e['a']: 0., e['b']: 0.}
legs = collections.defaultdict(list)
for e in E.values():
    if e['a'] != e['b'] and e['draw']: legs[e['a']].append(e); legs[e['b']].append(e)
flat = [e for e in E.values() if not e['lo'] and e['draw']]; low = [e for e in E.values() if e['lo'] and e['draw']]
G = dict(n={str(i): list(p) for i, p in enumerate(XY)}, y={str(i): n['y'] for i, n in enumerate(N) if n.get('y')}, x=[], j=[])
def ext(q, a, b):                                  # (the line carried on straight, a at its start and b at its end)
    c = list(q.coords); u = lambda p, r, d: (p[0] + (p[0] - r[0]) * d / (math.dist(p, r) or 1), p[1] + (p[1] - r[1]) * d / (math.dist(p, r) or 1))
    return LineString([u(c[0], c[1], a)] * (a > 0) + c + [u(c[-1], c[-2], b)] * (b > 0))
def side(q, sg, w): return q.buffer(sg * w, cap_style=2, join_style=1, single_sided=True) if w > .01 else Polygon()       # (sg +1: the game's right)
def band(e, q=None, g=0): q = q or e['q']; return unary_union([side(q, 1, e['hr'] + g), side(q, -1, e['hl'] + g), q.buffer(.02, cap_style=2)]).buffer(.01)
def side_pt(q, s, o): a, b = q.interpolate(max(0, s - .3)), q.interpolate(min(q.length, s + .3)); l = math.dist((a.x, a.y), (b.x, b.y)) or 1; p = q.interpolate(s); return (p.x - (b.y - a.y) / l * o, p.y + (b.x - a.x) / l * o)
def outward(e, n):                                 # (a leg seen going out of node n: its line, right and left half widths, lanes on its right and left)
    f = e['a'] == n; return dict(e=e, f=f, q=e['q'] if f else LineString(list(e['q'].coords)[::-1]), r=e['hr'] if f else e['hl'], l=e['hl'] if f else e['hr'], nr=e['lf'] if f else e['lb'], nl=e['lb'] if f else e['lf'])
# ---- no parking along the island of a divided main road: the island takes that room
npm = 0
for e in E.values():
    if e['lo'] or e['mp'] or e['c'] != 'arterial': continue
    for m, h, w in (('ml', 'hl', 'pl'), ('mr', 'hr', 'pr')):
        if e[m] and e[w]: e[h] -= e[w]; e[w] = 0; e['src'][w] = 0; npm += 1
    e['h'] = max(e['hl'], e['hr'])
say('no parking at an island', npm)
# ---- the profile fits between the houses: where one stands nearer than the kerb and a narrow pavement, the parked cars go first, then the lanes come down to the class's least
HSF = D + '/raw-houses.pkl'; HS = pickle.load(open(HSF, 'rb')) if os.path.exists(HSF) else {os.path.basename(f): open(f).read() for f in glob.glob(OUT + '/t_*.json.txt') + [OUT + '/azt.json.txt']}      # (as muni_apply.py left them)
def tiles(s): T = json.loads(s); return T, ({'': T} if 'buildings' in T else {k: json.loads(v) for k, v in T.items()})
hp = lambda b: Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0)
HOUSE = [hp(b) for f in sorted(HS) for t in tiles(HS[f])[1].values() for b in t.get('buildings', []) if len(b['o']) > 2 and (b.get('base') or 0) < 4.5 and not b.get('roofOnly')]; HOT = STRtree(HOUSE); nfit = [0, 0]
for e in E.values():
    if e['lo'] or e['tn'] or e['mp'] or not e['draw'] or e['L'] < 9 or e['k'] in RJ['ring'] or e['src'].get('dk'): continue
    q = substring(e['q'], min(5, e['L'] / 5), e['L'] - min(5, e['L'] / 5)); near = [HOUSE[i] for i in HOT.query(q.buffer(e['h'] + 1.5)) if HOUSE[i].distance(q) > 1.5]; ov = {}
    for sg, h, w in ((1, 'hr', 'pr'), (-1, 'hl', 'pl')):
        b = side(q, sg, e[h] + .9); d = min([x.distance(q) for g in near for x in [g.intersection(b)] if x.area > .3], default=99); v = e[h] + .9 - d
        if v > .05 and e[w]: k = e[w] - v if e[w] - v >= 1.9 else 0; e[h] -= e[w] - k; v -= e[w] - k; e[w] = k; e['src'][w] = round(k, 2); nfit[0] += 1
        ov[sg] = v
    if max(ov.values()) > .05 and (n := e['lf'] + e['lb']) and e['lw'] > RR.LANE[e['c']][0] + .02:
        l = max(RR.LANE[e['c']][0], e['lw'] - max(ov.values()) * 2 / n); c = (e['lw'] - l) * n / 2; e['lw'] = e['src']['lw'] = round(l, 2); e['LW'] = n * e['lw']; e['hl'] -= c; e['hr'] -= c; nfit[1] += 1
    e['h'] = max(e['hl'], e['hr'])
say('streets fitted between the houses: parking', nfit[0], 'lanes', nfit[1])
# ---- what is a junction: three streets or more. The way into a car park is none: the street runs on past it, its lines too
real = lambda n: [e for e in legs[n] if e['c'] != 'service']
def through(n):                                    # (the two legs that are one road here, or None)
    L = [e for e in legs[n] if not e['lo']]
    if len(L) == 2 and len(legs[n]) == 2 and L[0] is not L[1]: return None if (L[0]['k'], n) in RJ['off'] or n in RJ['apart'] else L      # (two ways that turn back into one another: a turning head)
    f = RJ['fork'].get(n)                          # (a branch leaves from the side of the road that runs on, or joins it)
    if f and len(L) == 3 == len(legs[n]) and all(i in E for i in f): return [E[f[0]], E[f[1]]]
    R = [e for e in real(n) if not e['lo']]
    if len(L) > 2 and len(R) == 2 and len(real(n)) == 2 and not N[n].get('sig'):
        a, b = outward(R[0], n), outward(R[1], n); p = XY[n]; u, v = (side_pt(o['q'], min(6, o['q'].length), 0) for o in (a, b)); c = ((u[0] - p[0]) * (v[0] - p[0]) + (u[1] - p[1]) * (v[1] - p[1])) / ((math.dist(u, p) * math.dist(v, p)) or 1)
        if c < -.9: return R
# ---- the tapers: where a road's width or lanes change, over the length the rules ask
TAP = []; TW = {}
def lowjoin(n):                                    # (two low roads that run on into one another, or a street into the ramp down)
    L = legs[n]; return L if len(L) == 2 and L[0] is not L[1] and any(e['lo'] for e in L) and not (all((e['k'], n) in RJ['off'] for e in L) and math.dist(*[RJ['off'][(e['k'], n)][:2] for e in L]) > .3) and n not in RJ['apart'] else None
for n in list(legs):
    T = through(n)
    if not T and (T := lowjoin(n)):
        if all(e['lo'] for e in T):                # (a ramp gains or loses a lane: the wider one drawn in to the other's width; the game does it)
            a, b = sorted(T, key=lambda e: e['h'])
            if b['h'] - a['h'] > .1: TW.setdefault(b['k'], [0, 1, 0, 1]); i = 0 if b['a'] == n else 2; TW[b['k']][i:i + 2] = [round(min(b['L'] * .45, (b['h'] - a['h']) * RR.TAPER[a['c']]), 1), round(a['h'] / b['h'], 4)]
            continue
        T = sorted(T, key=lambda e: e['lo'])
    if not T: continue
    A, B = outward(T[0], n), outward(T[1], n); dr, dl = A['r'] - B['l'], A['l'] - B['r']; d = max(abs(dr), abs(dl)); dw = abs(A['e']['LW'] - B['e']['LW']) / 2
    if d < .1 and dw < .1: continue
    c = min((A['e']['c'], B['e']['c']), key=lambda c: RR.TAPER[c]); need = max(dw * RR.TAPER[c], (d - dw) * RR.PARK_TAPER, 3); la, lb = A['e']['L'] * .45, B['e']['L'] * (0 if B['e']['lo'] else .45); ta = min(la, need / 2); tb = min(lb, need - ta); ta = min(la, need - tb)
    A['e']['t'][n] = max(A['e']['t'][n], ta); B['e']['t'][n] = max(B['e']['t'][n], tb); TAP.append((n, A, B, ta, tb, need))
say('tapers', len(TAP), 'too short', [(round(XY[n][0]), round(XY[n][1]), round(ta + tb, 1), round(q, 1)) for n, A, B, ta, tb, q in TAP if ta + tb < q * .8][:20])
# ---- the junctions: the corners' curves, and how far each street's own lines come
kr = lambda a, b: RR.KERB_R[min((a['c'], b['c']), key=lambda c: RR.KERB_R[c])]
def corners(J):                                    # (J: the node(s) of one junction, its legs [(k, n)]) -> the corners' shapes, each leg's trim
    ns, L = J; O = [outward(E[k], n) for k, n in L]; R0 = 75; fl = []; near = [substring(o['q'], 0, min(o['q'].length, R0)) for o in O]
    bd = [unary_union([side(q, 1, o['r']), side(q, -1, o['l']), Point(q.coords[0]).buffer(min(o['r'], o['l'], 3)), q.buffer(.02, cap_style=2)]).buffer(.01) for q, o in zip(near, O)]
    ang = [(lambda a, b: math.atan2(b[1] - a[1], b[0] - a[0]))(q.coords[0], (lambda p: (p.x, p.y))(q.interpolate(min(9, q.length)))) for q in near]; cov = [[] for _ in O]
    for i in range(len(O)):
        for j in range(i + 1, len(O)):
            if bd[i].distance(bd[j]) > 14: continue
            t = abs((ang[i] - ang[j] + math.pi) % (2 * math.pi) - math.pi); t = math.degrees(t); r = kr(O[i]['e'], O[j]['e'])
            r = r if t > 70 else 1.2 if t < 30 else 1.2 + (r - 1.2) * (t - 30) / 40
            u = unary_union([bd[i], bd[j]]); f = u.buffer(r, join_style=1, quad_segs=10).buffer(-r - .01, join_style=1, quad_segs=10).difference(u.buffer(.02)) if t < 172 else Polygon()
            for g in polys(f):
                if g.area > .15 and min(g.distance(Point(XY[n])) for n in ns) < 24: fl.append(g.buffer(.05)); cov[i].append(g); cov[j].append(g)
            if t > 150 and math.dist(near[i].coords[0], near[j].coords[0]) < .3 and not any(o['e']['k'] in RJ['ring'] for o in O) and all(abs((ang[a] - ang[b] + math.pi) % (2 * math.pi) - math.pi) < math.radians(t) + .01 for a in (i, j) for b in range(len(O)) if b != a):                            # (straight on, but one is wider: the kerb is drawn in along the narrower one, no step)
                for a, b, z_ in ((O[i]['r'], O[j]['l'], 1), (O[i]['l'], O[j]['r'], -1)):
                    k, sg = (j, -z_) if a > b else (i, z_); w_, v_ = max(a, b), min(a, b); D = min((w_ - v_) * RR.PARK_TAPER, near[k].length * .6)
                    if .15 < w_ - v_ < 4 and D > .5 and near[k].distance(Point(near[i].coords[0])) < 1: g = Polygon([side_pt(near[k], D * q_ / 8, sg * (v_ + (w_ - v_) * (1 - q_ / 8))) for q_ in range(9)] + [side_pt(near[k], D * q_ / 8, sg * (v_ - .3)) for q_ in range(8, -1, -1)]).buffer(0); fl.append(g.buffer(.02)); cov[k].append(g)
            x = bd[i].intersection(bd[j])
            if x.area > .05: cov[i].append(x); cov[j].append(x)
    trim = {}
    for i, o in enumerate(O):
        m = 0; q = near[i]; me = bd[i].buffer(.12)
        for g in cov[i]:
            for h in polys(g):
                if h.distance(bd[i]) > .3: continue
                for p in h.exterior.coords:
                    if me.distance(Point(p)) < .25: s = q.project(Point(p)); m = max(m, s if s < q.length - .01 or q.length >= o['q'].length - .01 else m)
        trim[(L[i][0], L[i][1])] = min(m + .4, 34)
    return fl, trim
def run(JS):
    with Pool(4) as p: return p.map(corners, JS, 24)

JN = [n for n in legs if len([e for e in legs[n] if not e['lo']]) >= 2 and not through(n)]; THR = [n for n in legs if len([e for e in legs[n] if not e['lo']]) > 2 and through(n)]
lg = lambda n: [(e['k'], n) for e in legs[n] if not e['lo']]
def main():
    global FIL, JCL
    out = run([([n], lg(n)) for n in JN + THR]); TR = {}; FIL = {}
    for n, (f, t) in zip(JN + THR, out): FIL[n] = f; TR.update(t)
    par = {n: n for n in JN}
    def fd(i):
        while par[i] != i: i = par[i]
        return i
    for e in flat:                                 # (a piece too short to have lines of its own between two junctions: inside one junction)
        if e['a'] in par and e['b'] in par and e['a'] != e['b'] and e['k'] not in RJ['ring'] and e['L'] < min(44, TR[(e['k'], e['a'])] + TR[(e['k'], e['b'])] + 7): e['inJ'] = 1; par[fd(e['a'])] = fd(e['b'])
    CL = collections.defaultdict(list)
    for n in JN: CL[fd(n)].append(n)
    many = [ns for ns in CL.values() if len(ns) > 1]; out2 = run([(ns, [(k, n) for n in ns for k, _ in lg(n) if not E[k]['inJ']]) for ns in many])
    for ns, (f, t) in zip(many, out2):
        FIL[ns[0]] = FIL[ns[0]] + f
        for k, v in t.items(): TR[k] = max(v, TR[k])
    JCL = list(CL.values()); SV = set(THR); JS_ = set(JN); tapn = {t[0] for t in TAP}
    for (k, n), v in TR.items():
        e = E[k]
        if n in SV and e in through(n): v = 0
        e['t'][n] = max(e['t'][n], v)
    for _ in range(4):                             # (a piece shorter than its trims lies inside the junction; what is left of the trim goes on into the next piece)
        for e in flat:
            if e['a'] == e['b'] or e['k'] in RJ['ring']: continue
            for n, m in ((e['a'], e['b']), (e['b'], e['a'])):
                T = through(m)
                if T and e in T and m not in tapn and e['t'][n] > e['L'] - 3 and n in JS_:
                    o = T[0] if T[1] is e else T[1]; o['t'][m] = max(o['t'][m], min(e['t'][n] - e['L'] + .5, 34)); e['inJ'] = 1
    for e in flat:
        a, b = e['t'][e['a']], e['t'][e['b']]
        if a + b > e['L'] - 2.5 and e['a'] != e['b'] and e['k'] not in RJ['ring'] and (e['a'] in JS_ or e['b'] in JS_): e['inJ'] = 1
        if a + b > max(1e-6, e['L'] - .6): f = max(0, e['L'] - .6) / (a + b); a *= f; b *= f
        cs = []; s = 0
        for u, v in zip(e['P'], e['P'][1:]): s += math.dist(u, v); cs.append(s)
        def snap(v, up):                           # (a trim no nearer than .7 m to the line's next point: the band's end would fold)
            c = next((c for c in (cs[:-1] if up else cs[-2::-1]) if (0 <= c - v < .7 if up else 0 <= v - c < .7)), v); return c
        a, b = (snap(a, True) if a > 0 else a), (e['L'] - snap(e['L'] - b, False) if b > 0 else b)
        if a + b > max(1e-6, e['L'] - .6): f = max(0, e['L'] - .6) / (a + b); a *= f; b *= f
        e['s0'], e['s1'] = a, e['L'] - b
    say('junctions', len(JCL), 'of several nodes', len(many))
main()
def tpiece(q, sg, a, b, s0, s1):                   # (one side of a road from half width a at s0 to b at s1, an S curve)
    n = max(4, int(abs(s1 - s0) / 1.5)); f = lambda t: t * t * (3 - 2 * t); return [side_pt(q, s0 + (s1 - s0) * k / n, sg * (a + (b - a) * f(k / n))) for k in range(n + 1)]
def joined(A, B, ta, tb):                          # (the two roads' lines across the taper as one, from A into B)
    a = [(p.x, p.y) for p in [A['q'].interpolate(ta)]] + [c for c in list(A['q'].coords)[::-1] if 1e-3 < A['q'].project(Point(c)) < ta - 1e-3]; b = [c for c in list(B['q'].coords) if 1e-3 < B['q'].project(Point(c)) < tb - 1e-3] + [(p.x, p.y) for p in [B['q'].interpolate(tb)]]; m = [A['q'].coords[0]]; P = [p for i, p in enumerate(a + m + b)]
    return LineString([p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1e-3])
TB = []; TN = {}
for n, A, B, ta, tb, need in TAP:
    q = joined(A, B, ta, tb); L_ = q.length; pr = tpiece(q, 1, A['l'], B['r'], 0, L_); pl = tpiece(q, -1, A['r'], B['l'], 0, L_); g = Polygon(pl + pr[::-1]).buffer(0)
    for o, t, i in ((A, ta, 0), (B, tb, -1)):      # (its ends meet the bands' ends with no wedge between them)
        if o['q'].length > t + .5: m = substring(o['q'], t, min(t + 3, o['q'].length)); g = g.union(MultiPoint([side_pt(m, 0, o['r']), side_pt(m, 0, -o['l']), pr[i], pl[i], side_pt(m, .1, 0)]).convex_hull.buffer(.02))
    TB.append(g); TN[n] = (q, A, B, g)
BA = {}
for e in flat:
    inT = lambda n: n in TN and any(o['e'] is e for o in TN[n][1:3]); a = e['t'][e['a']] if inT(e['a']) else 0; b = e['t'][e['b']] if inT(e['b']) else 0; BA[e['k']] = band(e, substring(e['q'], a, max(a + .05, e['L'] - b)) if a or b else e['q'])
fills = [f for L in FIL.values() for f in L] + TB
# (a bend as sharp as OSM draws it: the line keeps to the map, the inner kerb is rounded as at a corner)
def spots():
    dr = lambda q, s: (lambda a, b: math.atan2(b.y - a.y, b.x - a.x))(q.interpolate(max(0, s - 1.5)), q.interpolate(min(q.length, s + 1.5)))
    for e in flat:
        P_ = [(e['q'], 0, e['L'])]
        for n in (e['a'], e['b']):
            L_ = [o for o in legs[n] if not o['lo']]
            if len(L_) == 2 and L_[0] is not L_[1] and e is L_[0]: A, B = L_; a = list((A['q'] if A['b'] == n else A['q'].reverse()).coords); b = list((B['q'] if B['a'] == n else B['q'].reverse()).coords); P_.append((LineString(a + b[1:]) if math.dist(a[-1], b[0]) < .2 else None, A['L'] - 7, A['L'] + 7))
        for q, a, b in P_:
            if q is None or q.length < 12: continue
            s = max(a, 5); best = None
            while s < min(b, q.length - 5):
                g = abs((dr(q, s + 5) - dr(q, s - 5) + math.pi) % (2 * math.pi) - math.pi)
                if g > .6 and (best is None or g > best[0]): best = (g, s)
                if best and s - best[1] > 12: yield q.interpolate(best[1]), e; best = None
                s += 2
            if best: yield q.interpolate(best[1]), e
BAT = STRtree([BA[e['k']] for e in flat]); BAL = [BA[e['k']] for e in flat]; nsp = 0
for p, e in spots():
    d_ = p.buffer(15); g = unary_union([BAL[i] for i in BAT.query(d_)]).intersection(d_); r_ = RR.KERB_R[e['c']]; f = g.buffer(r_).buffer(-r_).difference(g).intersection(p.buffer(10)); f = f.difference(unary_union([HOUSE[i].buffer(.9) for i in HOT.query(d_)]))
    for q in polys(f):
        if .05 < q.area < 25: fills.append(q.buffer(.02)); nsp += 1
say('bends with a rounded inner kerb', nsp)
for n in THR + JN: fills.append(Point(XY[n]).buffer(min(max(e['h'] for e in legs[n] if not e['lo']), 3) * .8))      # (no notch at the node itself)
for n in legs:
    T = through(n)
    if T and n not in TN and len(T) == 2: fills.append(Point(XY[n]).buffer(min(min(e['hl'], e['hr']) for e in T) - .02))
for e in low:                                      # (a ramp's first metres, level with the street)
    for at in ('a', 'b'):
        if not G['y'].get(str(e[at]), 0) and any(not o['lo'] for o in legs[e[at]]): fills.append(band(e, substring(e['q'], 0, 6) if at == 'a' else substring(e['q'], max(0, e['L'] - 6), e['L'])))
for c in set(RJ['ring'].values()):                 # (nothing runs into a roundabout's island)
    d_ = Point(c[0], c[1]).buffer(c[2] - max(max(E[k]['hl'], E[k]['hr']) for k, v in RJ['ring'].items() if v == c and k in E), quad_segs=32); fills = [f.difference(d_) if f.intersects(d_) else f for f in fills]
    for k in BA:
        if BA[k].intersects(d_): BA[k] = BA[k].difference(d_)
say('bands')
bs = []
for f in glob.glob(OUT + '/t_*.json.txt') + [OUT + '/azt.json.txt']:
    T = json.load(open(f)); T = [T] if 'buildings' in T else [json.loads(v) for v in T.values()]
    for t in T:
        for b in t.get('buildings', []):
            if len(b['o']) > 2 and not b.get('base') and not b.get('roofOnly'): bs.append(Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0))
BL = unary_union(bs + [Polygon(a).buffer(0) for a in json.load(open(os.path.join(D, 'raw-az-bl.json'))) if len(a) > 3]); Z0 = box(-1300, -2200, 2600, 2300)
PG = lambda a: Polygon(a[0], a[1:]).buffer(0); LOT = unary_union([PG(a) for a in AZ.get('lot2', [])]); DRV = unary_union([PG(a) for a in AZ.get('drv', [])])
R0_ = unary_union(list(BA.values()) + fills); say('asphalt')
R1_ = R0_.intersection(DRV.buffer(20)); DV = DRV.difference(R1_.buffer(-.5)); DV = unary_union([DV, unary_union([DRV, R1_]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1).intersection(DRV.buffer(3.6)).difference(R0_)]) if not DRV.is_empty else DV      # (the ways into the car parks, their mouths rounded)
R = BU(unary_union([R0_, DV, LOT]), .35, -.35); say('closed')
RC = [Point(c[0], c[1]).buffer(c[2] - 2.6) for c in set(RJ['ring'].values())]
R = unary_union([Polygon(g.exterior, [h for h in g.interiors if not (Polygon(h).area < 6 or Polygon(h).buffer(-.55).is_empty)]) for g in polys(R)]); R = BU(R, -.6, .6).simplify(.03)      # (slivers between lanes: asphalt)
# (a step in the kerb by a junction, where a street parts in two or a bay ends: drawn in over three times its size)
J3_ = STRtree([Point(XY[n]) for n in legs if len(legs[n]) > 2]); nst = 0
for it_ in range(4):
    ad = []; cu = []
    for c_, x_, y_, w_, b_ in RR.steps(R):
        p_ = Point(x_)
        if not len(J3_.query(p_.buffer(26), predicate='intersects')): continue
        tri = lambda o, q: (lambda l: Polygon([c_, x_, (o[0] + (q[0] - o[0]) * min(w_ * RR.PARK_TAPER, l * .9) / l, o[1] + (q[1] - o[1]) * min(w_ * RR.PARK_TAPER, l * .9) / l)]))(math.dist(o, q)).buffer(.12, join_style=2)
        if it_ == 3: cu.append(tri(c_, b_)); continue      # (a house stands there: the wider side drawn in instead)
        d_ = p_.buffer(7); l_ = R.intersection(d_.buffer(3)); tooth = [q for q in polys(l_.buffer(1.2).buffer(-1.2).difference(l_).intersection(d_)) if q.area < 5]      # (and a tooth of kerb left between two such places)
        g = unary_union([tri(x_, y_)] + [q.buffer(.05) for q in tooth]).difference(unary_union([HOUSE[i].buffer(.6) for i in HOT.query(p_.buffer(14))]))
        if not g.is_empty: ad.append(g)
    nst += len(ad) + len(cu); R = BU(unary_union([R] + ad), .35, -.35)
    if cu: R = R.difference(unary_union(cu))
    R = BU(R, -.6, .6).simplify(.03)
nt_ = 0; ad = []; RT_ = Cut(R, 60)
for p_ in [Point(XY[n]) for n in legs if len(legs[n]) > 2 and not any(e['lo'] for e in legs[n])]:      # (a tooth of kerb at a mouth, narrower than 3.3 m: off)
    d_ = p_.buffer(24); l_ = RT_.at(d_).intersection(d_); f_ = unary_union([q for q in polys(d_.difference(l_)) if q.area > 60 and q.distance(d_.exterior) < .1])      # (the blocks; an island or a car park's divider keeps its shape)
    if f_.is_empty: continue
    for q in polys(l_.buffer(1.65).buffer(-1.65).difference(l_).intersection(d_)):      # (whole ones only)
        if q.distance(d_.exterior) > 2.5 and .12 < q.area < 8 and not LOT.intersects(q) and f_.difference(q.buffer(.03)).intersection(q.buffer(.3)).area > .02: ad.append(q.buffer(.03)); nt_ += 1
R = BU(unary_union([R] + ad), -.6, .6).simplify(.03)
ad = []; RT_ = Cut(R, 60)
for p_ in J3_.geometries:      # (a bump of kerb up to 8 m along the road and deep enough to be seen: off too)
    d_ = p_.buffer(24); l_ = RT_.at(d_).intersection(d_); f_ = unary_union([q for q in polys(d_.difference(l_)) if q.area > 60 and q.distance(d_.exterior) < .1])
    if f_.is_empty or LOT.distance(p_) < 24: continue
    for q in polys(l_.buffer(4).buffer(-4).difference(l_).intersection(d_)):
        if q.distance(d_.exterior) > 4.5 and .8 < q.area < 9 and not q.buffer(-.35).is_empty and f_.difference(q.buffer(.03)).intersection(q.buffer(.3)).area > .02: ad.append(q.buffer(.03).difference(unary_union([HOUSE[i].buffer(.6) for i in HOT.query(q.buffer(2))]))); nt_ += 1
R = BU(unary_union([R] + ad), -.6, .6).simplify(.03)
ad = []                                            # (what the rounding left or made again)
for c_, x_, y_, w_, b_ in RR.steps(R):
    if w_ > 1 and len(J3_.query(Point(x_).buffer(26), predicate='intersects')): l = math.dist(x_, y_); k = min(w_ * RR.PARK_TAPER, l * .9) / l; ad.append(Polygon([c_, x_, (x_[0] + (y_[0] - x_[0]) * k, x_[1] + (y_[1] - x_[1]) * k)]).buffer(.12, join_style=2).difference(unary_union([HOUSE[i].buffer(.6) for i in HOT.query(Point(x_).buffer(14))])))
R = unary_union([R] + ad).simplify(.03)
say('steps in the kerb drawn in', nst, 'teeth', nt_)
OLD = Polygon(); dk = unary_union([Polygon(d) for d in AZ['deck']]); opened = unary_union([Polygon(c) for c in AZ['cut']] + [Polygon(AZ['trench'][0], AZ['trench'][1:])]).difference(unary_union([Polygon(d).buffer(.3) for d in AZ['deck']]))
# @step islands
# ---- the islands: the holes between two carriageways, and the narrow strips between them
MD = Cut(unary_union([side(e['q'], sg, (e['hr'] if sg > 0 else e['hl']) + m * 1.25 + 1.5) for e in flat for sg, m in ((1, e['mr']), (-1, e['ml'])) if m])); OP = Cut(opened)
JB = unary_union([Point(XY[n]).buffer(1.5) for n in JN]); jn3 = [Point(XY[n]) for n in JN]; jt3 = STRtree(jn3); rest0 = []; isl = []; mid = []; say('strips'); BP = STRtree([g.representative_point() for g in polys(BL)])
strip = BU(R, 1.7, -1.7).difference(BU(R, .01)); cand = [Polygon(h) for g in polys(R) for h in g.interiors]; ht = STRtree(cand); cand += [g for g in polys(strip) if g.area > 5 and not any(cand[i].contains(g.representative_point()) for i in ht.query(g))]; say('holes', len(cand))
CR_ = STRtree([LineString(RJ['edges'][c['e']]['P0']).interpolate(c['s']) for c in RJ['crossings'] if c['e'] in E]); SG_ = [Polygon(i['p']) for i in json.load(open(D + '/paint/islands.json'))['islands']]
for h in cand:
    ring_ = any(h.intersects(c) and h.intersection(c).area > .4 * h.area for c in RC)
    if not ring_ and h.area < 70 and h.area > .5 * h.length ** 2 / 12.57 and len(jt3.query(h.buffer(22), predicate='intersects')) > 3 and not any(c.distance(h) < 14 for c in RC) and not len(CR_.query(h.buffer(5), predicate='intersects')) and not any(g.intersects(h) for g in SG_): mid.append(h.buffer(.05)); nsq_ = globals().get('nsq_', 0) + 1; print('   a crumb of an island in a junction taken out', [round(v) for v in h.centroid.coords[0]], round(h.area)) if '-v' in sys.argv else 0; continue      # (what the lines leave between them where the streets cross, and nobody walks over: asphalt)
    if not ring_ and h.area < 300 and h.area > .5 * h.length ** 2 / 12.57 and len(jt3.query(h.buffer(9), predicate='intersects')) > 2 and not (MD.area(h) > .8 * h.area and h.area > 60): mid.append(h.buffer(.05)); continue        # (the square in the middle of a junction)
    for h in ([h] if OP.area(h) < .01 * h.area else polys(h.difference(OP.at(h.buffer(1)).buffer(.25)))):
        md = MD.area(h) / h.area
        if ring_ or md > .55 or (h.buffer(-6.5).is_empty or h.area < 450) and h.area < 6000 and not len(BP.query(h, predicate='contains')): isl.append(h.buffer(-.02))
isl = unary_union(isl).difference(opened); isl0 = isl; isl = unary_union([g for g in polys(BU(isl, -.55, .55).intersection(isl)) if g.area > (3 if not g.buffer(-.95).is_empty else 14)])      # (no tail thinner than 1.1 m: asphalt)
# (a median is one whole island from kerb to kerb: everything between two carriageways that run side by side up to 15 m apart, an underpass's opening
# taken out of it. Before this each side laid a pavement of its own there, and it stopped short in the middle: ROADS_RULES.md, 5a)
one_ = [e for e in E.values() if e['draw'] and e['one'] and e['c'] in ('arterial', 'collector', 'link') and e['L'] > 6 and e['k'] not in RJ['ring']]; ob_ = [side(e['q'], sg, (e['hr'] if sg > 0 else e['hl']) + 15) for e in one_ for sg in (1, -1)]; ot_ = STRtree(ob_); GP = []
way_ = lambda q, p: (lambda s: (lambda a, b: math.atan2(b.y - a.y, b.x - a.x))(q.interpolate(max(0, s - 3)), q.interpolate(min(q.length, s + 3))))(q.project(p))
faces_ = lambda e, sg, o: side(e['q'], sg, 40).intersection(o['q']).length > .25 * o['q'].intersection(e['q'].buffer(40)).length
for i, e in enumerate(one_):
    if e['lo']: continue
    for k in (0, 1):
        for j in ot_.query(ob_[2 * i + k], predicate='intersects'):
            o = one_[j // 2]
            if o is e or not o['lo'] and j // 2 < i: continue
            g = ob_[2 * i + k].intersection(ob_[j])
            if g.area < 8: continue
            c = g.representative_point(); d = abs(math.sin(way_(e['q'], c) - way_(o['q'], c)))
            m1, m2 = (o['q'].distance(c), e['q'].distance(c))
            if d > .3 or m1 + m2 > 15 + e['h'] + o['h'] or not faces_(e, 1 - 2 * k, o) or not faces_(o, 1 - 2 * (j % 2), e): continue      # (each on the side that faces the other)
            GP.append(g)
lowb_ = unary_union([band(e, e['q']).buffer(.3) for e in low]); GP = unary_union(GP).buffer(.4, join_style=1).buffer(-.4, join_style=1).difference(unary_union([R.buffer(.02), opened, lowb_, BL.buffer(1.2), LOT, DRV] + [g.buffer(.3) for g in mid]))      # (nor back over what was just taken out of a junction's middle)
GP = [g for g in polys(BU(GP, -.55, .55).intersection(GP)) if g.area > 8 and not len(BP.query(g, predicate='contains'))]; say('medians filled', len(GP), round(sum(g.area for g in GP)), 'm2')
isl = unary_union([isl] + [g.buffer(-.02) for g in GP]); isl = BU(isl, .3, -.3).difference(unary_union([R.buffer(.01), opened, lowb_]))
mid += [g.buffer(.06) for g in polys(isl0.difference(isl)) if g.area > .05]; R = BU(unary_union([R] + mid), .02, -.02).simplify(.03).difference(isl); ALL = R; say('islands', len(polys(isl)), 'taken out', len(mid))
# @step pave
# ---- the pavements: worked out square by square, side by side
SB = []
for e in flat:
    q = ext(e['q'], 7 if len(legs[e['a']]) > 1 else 0, 7 if len(legs[e['b']]) > 1 else 0)
    for sg, s in ((1, e['sr']), (-1, e['sl'])):
        if s > .5: SB.append(side(q, sg, (e['hr'] if sg > 0 else e['hl']) + s))
for n, L in legs.items():                          # (a street that ends: the pavement goes round its end)
    if len(L) == 1 and not L[0]['lo'] and not N[n].get('y'):
        e = L[0]; at = e['a'] == n; s_ = max(e['sr'], e['sl'], 1.5); q = ext(e['q'], s_ if at else 0, 0 if at else s_); q = substring(q, 0, s_ + .5) if at else substring(q, q.length - s_ - .5, q.length)
        SB.append(unary_union([side(q, 1, e['hr'] + e['sr']), side(q, -1, e['hl'] + e['sl'])]))
SB += polys(unary_union([LOT, DRV]).buffer(1.5, join_style=1))
def pave(i, a=200, m=40):
    j = dict(join_style=1); out = []; x0, x1 = i * a - m, i * a + a + m
    lay = lambda T, ps: polys(clip(unary_union([ps[k] for k in T.query(box(x0, -9e3, x1, 9e3))]), x0, -9e3, x1, 9e3))
    C = [(STRtree(q), q) for q in (lay(*t) for t in LAY)]
    for z in range(-12, 13):
        z0, z1 = z * a - m, z * a + a + m; B = box(x0, z0, x1, z1); rim = B.exterior.buffer(.05)
        S, A, I_, O_, H = (unary_union([clip(q[k], x0, z0, x1, z1) for k in t.query(B)]) for t, q in C)
        if S.is_empty: continue
        now = unary_union([A, I_.buffer(.01), O_]); nob = unary_union([now, H.buffer(.02)]); big = lambda g: [q for q in polys(g) if q.area > 12 or q.intersects(rim)]
        w = S.difference(now).buffer(1.2, **j).buffer(-1.2, **j).difference(now).buffer(-.45, **j).buffer(.45, **j).buffer(1.3, **j).buffer(-1.3, **j)
        w = unary_union([Polygon(g.exterior, [h for h in g.interiors if Polygon(h).area > 90 or len(BP.query(Polygon(h), predicate='contains'))]) for g in polys(w)]).difference(nob).buffer(-.4, **j).buffer(.4, **j)      # (no crumbs of earth in it, and round the houses)
        w = unary_union([w, w.buffer(4, **j).buffer(-4, **j).difference(nob.buffer(.25)).buffer(-.3, **j).buffer(.35, **j)]).difference(nob)      # (its outer edge runs on without notches)
        w = unary_union(big(w.simplify(.03).difference(A)))
        near = [jn3[k].buffer(24) for k in jt3.query(B.buffer(24))]
        if near:                                   # (at a junction the pavement goes on round the corner)
            st = A.buffer(2.6, **j).difference(unary_union([A, I_.buffer(.7), O_.buffer(.6), w, nob])).intersection(unary_union(near))
            gap = [g for g in polys(st.buffer(-.4, **j).buffer(.42, **j)) if g.area > 3 and (lambda t: t.length > 2 or t.area > .02)(g.buffer(.15).intersection(w))]
            if gap: w = unary_union([w] + gap).buffer(.3, **j).buffer(-.7, **j).buffer(.4, **j).difference(nob); w = unary_union(big(w.simplify(.03).difference(A)))
        out += polys(clip(w, i * a, z * a, i * a + a, z * a + a))
    return out
LAY = [(STRtree(q), q) for q in (SB, Cut(ALL, 200).p, polys(isl), polys(opened), polys(BL))]; say('pavements')
with Pool(4) as p_: W = unary_union([q for o in p_.imap_unordered(pave, sorted(range(-7, 14), key=lambda i: abs(i - 3))) for q in o])
W = unary_union([g for g in polys(W) if g.area > 12]); LAY = None
say('the pavements done', len(polys(W)))
# ---- a crossing read from the aerial picture (survey.py): its own kerbs and islands in place of those worked out
SVS = [survey.shapes(s) for s in survey.ALL]
for A_, r_, m_, f_, i_, g_ in SVS:
    no_ = unary_union([r_, m_, opened]); w_ = A_.difference(unary_union([no_, g_, BL.intersection(A_.buffer(1))])).union(i_.difference(no_)); w_ = unary_union([q for q in polys(w_.buffer(-.05).buffer(.05)) if q.area > 2])
    R = unary_union([R.difference(A_), r_]).buffer(.01).buffer(-.01); isl = unary_union([isl.difference(A_.buffer(.02)), m_]); W = unary_union([W.difference(unary_union([A_, r_.buffer(.01)])), w_])
    for e in flat:                                 # (the roads inside it are drawn as one surface; those that come to it end at its edge)
        t_ = e['q'].intersection(A_)
        if t_.is_empty or t_.length < .5: continue
        a_, b_ = A_.contains(Point(e['q'].coords[0])), A_.contains(Point(e['q'].coords[-1])); c_ = [e['q'].project(Point(p)) for h in getattr(e['q'].intersection(A_.exterior), 'geoms', [e['q'].intersection(A_.exterior)]) if not h.is_empty for p in h.coords]
        if t_.length > e['L'] - 1.5 or not c_: e['inJ'] = 1; e['s0'], e['s1'] = e['L'] / 2 - .3, e['L'] / 2 + .3
        elif a_: e['s0'] = max(c_)
        elif b_: e['s1'] = min(c_)
ALL = R; say('surveyed crossings', len(SVS))
# @step cross
from shapely.ops import nearest_points
# (a crossing the picture shows painted in two halves, with a gap between them that is bare asphalt here: the gap is an island people wait on. It is laid
# between the lanes, from a little beyond the crossing back to the island behind it, if one is near, as the street's middle goes on to its crossing)
SN_ = [q for q in json.load(gzip.open(D + '/zebra_seen.json.gz'))['seen'] if q[4] >= 7 and q[5] >= .6]; nref = []; IP_ = polys(isl); IT_ = STRtree(IP_); ab_ = opened.buffer(4); prepare(ab_); prepare(ALL); WYR = STRtree([e['q'] for e in flat])
for i_, a_ in enumerate(SN_):
    for b_ in SN_[i_ + 1:]:
        d_ = (b_[0] - a_[0], b_[1] - a_[1]); D_l = math.hypot(*d_)
        if not 8 < D_l < 40 or abs(a_[2] * b_[2] + a_[3] * b_[3]) < .95 or abs(d_[0] * a_[2] + d_[1] * a_[3]) / D_l < .97: continue
        gp = D_l - (a_[4] + b_[4]) / 2
        if not 1 < gp < 9: continue
        t_ = (a_[4] + gp) / 2 / D_l; c_ = Point(a_[0] + d_[0] * t_, a_[1] + d_[1] * t_); k_ = 1 if a_[2] * b_[2] + a_[3] * b_[3] > 0 else -1; u_ = (a_[3] + k_ * b_[3], -a_[2] - k_ * b_[2]); m_ = math.hypot(*u_); u_ = (u_[0] / m_, u_[1] / m_)      # (the street's way: square to the stripes)
        if len(IT_.query(c_, predicate='dwithin', distance=1)) or not ALL.contains(c_) or ab_.contains(c_): continue
        fan_ = [Polygon([(c_.x - u_[1] * .5, c_.y + u_[0] * .5), (c_.x + u_[1] * .5, c_.y - u_[0] * .5), (c_.x + (u_[0] * .97 * k + u_[1] * .24) * 46, c_.y + (u_[1] * .97 * k - u_[0] * .24) * 46), (c_.x + (u_[0] * .97 * k - u_[1] * .24) * 46, c_.y + (u_[1] * .97 * k + u_[0] * .24) * 46)]).convex_hull for k in (1, -1)]      # (what is ahead and behind along the street)
        k_ = max(((IP_[i].area, LineString([c_, nearest_points(g, c_)[0]])) for f_ in fan_ for i in IT_.query(f_, predicate='intersects') for g in [IP_[i].intersection(f_)] if not g.is_empty), key=lambda t: t[0], default=(0, None))[1]      # (the biggest: the street's own middle, not a stone across the junction)
        far_ = k_.coords[1] if k_ is not None else (c_.x - u_[0] * 4, c_.y - u_[1] * 4); sg_ = 1 if (far_[0] - c_.x) * u_[0] + (far_[1] - c_.y) * u_[1] < 0 else -1
        g = LineString([(c_.x + u_[0] * 3.2 * sg_, c_.y + u_[1] * 3.2 * sg_), (c_.x, c_.y), far_]).buffer((min(4, max(2, gp)) + 4) / 2)
        lanes = unary_union([side(e['q'], 1, max(1, e['hr'] - .75)).union(side(e['q'], -1, max(1, e['hl'] - .75))) for e in (flat[i] for i in WYR.query(g.buffer(14)))])
        ends_ = [Point(q.x + n0 * o, q.y + n1 * o).buffer(.9) for e in (flat[i] for i in WYR.query(g.buffer(14))) for s0_, s1_ in ((0, min(.5, e['L'])), (e['L'], max(0, e['L'] - .5))) for q, r in [(e['q'].interpolate(s0_), e['q'].interpolate(s1_))] for h in [math.dist((q.x, q.y), (r.x, r.y)) or 1] for n0, n1 in [(-(r.y - q.y) / h, (r.x - q.x) / h)] for o in (-e['hl'] + .25, e['hl'] - .25, 0, e['hr'] - .25, -e['hr'] + .25)]      # (a road's end stays on asphalt)
        lanes = unary_union([lanes] + ends_)
        g = [q for q in polys(BU(g.difference(unary_union([lanes, opened.buffer(.5), BL.buffer(1)])).intersection(ALL.buffer(.1)), -.55, .55)) if q.distance(c_) < 2.6 and 6 < q.area < 45 and not survey.inside(c_.x, c_.y, 5)]      # (more than that is no gap between two halves but a street's own middle)
        if g: isl = unary_union([isl, g[0]]); nref.append((round(c_.x), round(c_.y), round(g[0].area)))
R = R.difference(isl) if nref else R; ALL = R; say('islands between a crossing\'s halves', len(nref), nref)
# (each crossing of the map, on the new lines; and one across each mouth of a junction with lights that has none)
NC = []; CR = collections.defaultdict(list); OLDE = RJ['edges']
for c in RJ['crossings']:
    e = E.get(c['e'])
    if not e: continue
    P0 = OLDE[c['e']]['P0']; p = LineString(P0).interpolate(c['s']); s = e['q'].project(p); c['s'] = s; CR[c['e']].append(s)
for c in RJ['signs']:
    e = E.get(c['e'])
    if e: c['s'] = e['q'].project(LineString(OLDE[c['e']]['P0']).interpolate(c['s']))
for n in sorted({n for c in JCL if any(N[n].get('sig') for n in c) for n in c}):      # (a junction of several nodes: every street into it)
    for e in legs[n]:
        if e['lo'] or e['inJ'] or e['c'] == 'service' and not e['real']: continue
        at = e['a'] == n; s = e['s0'] + 2.4 if at else e['s1'] - 2.4
        if any(abs(v - s) < 17 for v in CR[e['k']]) or not .5 < s < e['L'] - .5: continue
        NC.append(dict(e=e['k'], s=s, k='signals'))
RJ['crossings'] += NC; say('crossings of the map', len(RJ['crossings']) - len(NC), 'at lights', len(NC))
RB = BU(R, 1); prepare(RB); prepare(opened)
# ---- the crossings: a flush passage through an island, a dropped kerb on each side
XR = {}; XI = {}; passg = []; ramps = []; rampcut = []; AP = []
for i in range(-11, 22):                             # (in squares, for speed)
    c_ = clip(ALL, i * 125, -2300, i * 125 + 125, 2400); AP += [q for j in range(-19, 20) for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125)))]
AT = STRtree(AP); prepare(isl); prepare(W)
def ray(p, d, mx=30):                              # (from a point on the asphalt out to its edge)
    l = LineString([p, (p[0] + d[0] * mx, p[1] + d[1] * mx)]); x = l.intersection(unary_union([AP[i] for i in AT.query(l)]))
    x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(Point(p))) if not x.is_empty else None
    return x.length if x is not None and x.distance(Point(p)) < .05 else None
# (the real ones the game's streets can't hold: inside a junction, at a ramp's head)
CW = [LineString([(X(a), Zl(b)) for a, b in wkb.loads(r['geometry']).coords]) for r in pickle.load(open(D + '/raw-az-segment.pkl', 'rb')) if r.get('subclass') == 'crosswalk']; MORE = []; prepare(R)
for c in RJ['crossings']:
    e = E.get(c['e'])
    if not e or e['lo'] or c['k'] == 'unmarked': continue
    p = e['q'].interpolate(c['s'])
    if not R.contains(p) or opened.contains(p) and not any(Polygon(d).contains(p) for d in AZ['deck']): continue
    l = next((l for l in CW if l.distance(p) < 1.5), None); q0, q1 = side_pt(e['q'], c['s'], 0), side_pt(e['q'], c['s'], 1); v = (q1[0] - q0[0], q1[1] - q0[1])
    if l:                                          # (along the surveyed crossing itself)
        t = l.project(p); a, b = l.interpolate(max(0, t - 1)), l.interpolate(min(l.length, t + 1)); m = math.dist((a.x, a.y), (b.x, b.y)); w = ((b.x - a.x) / m, (b.y - a.y) / m); g_ = w[0] * v[0] + w[1] * v[1]
        if abs(g_) > .5: v = w if g_ > 0 else (-w[0], -w[1])
    W_ = 4 if e['type'] in MAIN or e['type'] == 'tertiary' or 'link' in e['type'] else 3; MORE.append(dict(e=c['e'], s0=0, W=W_, zq=1, p=(p.x, p.y), u=(v[1], -v[0]), sig=c['k'] == 'signals'))
ZQ = []; ZX = []; HID = set(); LQ = []
rect = lambda c, u, h, w: Polygon([(c[0] + u[0] * i * w / 2 - u[1] * j * h, c[1] + u[1] * i * w / 2 + u[0] * j * h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
# (every crossing round here is laid by one rule: straight, from kerb to kerb (a pavement or an island at each end), clear of every
# other crossing. One that can't be so where the survey has it is turned or moved a little; if that fails too, it is left out)
RUN = []
for l in CW:                                       # (a surveyed line cut at its corners)
    c = list(l.coords); run = [c[0], c[1]]
    for q in c[2:]:
        a, b = run[0], run[-1]; t = math.atan2(q[1] - b[1], q[0] - b[0]) - math.atan2(b[1] - a[1], b[0] - a[0])
        if abs(math.sin(t / 2)) > .13: RUN.append(LineString(run)); run = [b, q]
        else: run.append(q)
    RUN.append(LineString(run))
RUN = [LineString([l.coords[0], l.coords[-1]]) for l in RUN if l.length > 3.5]
SGP = [Point(E[c['e']]['q'].interpolate(c['s'])) for c in RJ['crossings'] if c['k'] == 'signals' and c['e'] in E]; SGT = STRtree(SGP)
KB = unary_union([W, isl]); prepare(KB); WY = [(e, side(e['q'], 1, e['hr']).union(side(e['q'], -1, e['hl']))) for e in flat ]; WT = STRtree([b for _, b in WY]); FL = {}; XW = {}
LNT = STRtree([e['q'] for e in flat])
def slant(l, v):                                  # (how far from square a crossing goes over the streets' lines: the cosine)
    o = [0]
    for i in LNT.query(l, predicate='intersects'):
        g = flat[i]['q']; x = g.intersection(l).centroid; s = g.project(x); a, b = g.interpolate(max(0, s - 2)), g.interpolate(min(g.length, s + 2)); m = math.dist((a.x, a.y), (b.x, b.y)) or 1; o.append(abs(v[0] * (b.x - a.x) + v[1] * (b.y - a.y)) / m)
    return max(o)
def fit(c, w, W_, far=1., own=None):               # (the best crossing near c along w: centre, across, half length)
    loc = unary_union([AP[i] for i in AT.query(Point(c).buffer(44))]).intersection(Point(c).buffer(44)); prepare(loc); best = None; k0 = math.atan2(w[1], w[0]); near = [z for z in ZX if z.distance(Point(c)) < 40]
    ways = [(e['q'], b) for e, b in (WY[i] for i in WT.query(Point(c).buffer(9)))]; T = [(abs(d) * .22 + abs(m) * 1., d, m) for d in range(-40, 41, 5) for m in (0, -1.5, 1.5, -3, 3, -4.5, 4.5, -6, 6, -8, 8) if abs(m) <= 8 * far and abs(d) <= 40 * far]
    for pen, d, m in sorted(T):
        if best and pen > best[0] - 4: break
        t = k0 + math.radians(d); v = (math.cos(t), math.sin(t)); u = (v[1], -v[0]); o = (c[0] + math.sin(k0) * m, c[1] - math.cos(k0) * m)
        if not loc.contains(Point(o)): continue
        L = []; P_ = [(o[0] + u[0] * k * W_ / 2, o[1] + u[1] * k * W_ / 2) for k in (-.96, 0, .96)]
        for sg in (1, -1):
            for q in P_:
                x = LineString([q, (q[0] + v[0] * sg * 36, q[1] + v[1] * sg * 36)]).intersection(loc); x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(Point(q))) if not x.is_empty else None
                if x is None or x.distance(Point(q)) > .05 or x.length > 35 or not KB.contains(Point(q[0] + v[0] * sg * (x.length + .5), q[1] + v[1] * sg * (x.length + .5))): L = None; break
                L.append(x.length)
            if L is None: break
        if L is None: continue
        a, b = L[:3], L[3:]; sk = max(max(a) - min(a), max(b) - min(b))
        if sk > .8 * W_: continue
        hi, lo = min(a) + min(.3, sk / 3), -min(b) - min(.3, sk / 3); ln = hi - lo
        if not 2.6 < ln < 32: continue
        k = (hi + lo) / 2; q = (o[0] + v[0] * k, o[1] + v[1] * k); cost = pen + ln + sk * 1.5
        if best and cost >= best[0]: continue
        me = rect(q, u, ln / 2, W_); mb = me.buffer(.9, join_style=2)
        if any(z.intersects(mb) for z in near) or me.intersects(opened) and me.difference(dk).intersects(opened): continue
        al = [abs(v[0] * (y.x - x.x) + v[1] * (y.y - x.y)) / (math.dist((x.x, x.y), (y.x, y.y)) or 1) for g, b_ in ways if b_.intersects(me) for s_ in [g.project(Point(q))] for x, y in [(g.interpolate(max(0, s_ - 1)), g.interpolate(min(g.length, s_ + 1)))]]
        if al and min(al) > .62: continue          # (along the street, not over it)
        if slant(me.buffer(-.5, join_style=2), v) > RR.SLANT: continue
        best = (cost, q, u, v, ln / 2, me)
    return best
def same(me, u, W_=4):                             # (one like it is there already, side by side)
    return any(abs(u[0] * z[2] + u[1] * z[3]) > .8 and rect(z[:2], z[2:4], max(.5, (z[5] - z[4]) / 2 - .5), z[6] + 19).intersection(me).area > .3 * me.area for z in ZQ)
def lay(b, W_, sig):
    _, q, u, v, h, me = b; ZX.append(me); LQ.append((me, sig)); ZQ.append([round(t, 3) for t in (*q, *u, -h, h, W_)])
def whole(c):                                     # (the junction with the nodes its own short pieces lead to, where a street narrows or splits: the street goes on from there)
    c = set(c); q = list(c)
    while q:
        for e in legs[q.pop()]:
            if e['inJ']:
                for m in (e['a'], e['b']):
                    if m not in c: c.add(m); q.append(m)
    return sorted(c)
# ---- what is really painted (tools/tlv/zebra.py, from the municipality's aerial picture of 2023): a crossing is laid where one is seen; one that only
# the map or the rule has is laid only where the picture can't tell (a tree, deep shade) or shows a trace of it
DROP_ = json.load(open(D + '/cross_drop.json')) if os.path.exists(D + '/cross_drop.json') else []
# (a short faint one where a crossing was left out is a car's roof or a kerb, not paint)
SEEN = json.load(gzip.open(D + '/zebra_seen.json.gz')); WEAK = STRtree([Point(q[:2]) for q in SEEN['weak'] + SEEN['seen'] if (q[5] >= .45 or q[4] >= 4.5) and not (q[4] < 4.5 and any(math.dist(q[:2], y) < 9 for y in DROP_))]); HIDP = STRtree([Point(q) for q in SEEN['hid']]); VISP = STRtree([Point(q) for q in SEEN['see']]); VP_ = [Point(q) for q in SEEN['see']]; HP_ = [Point(q) for q in SEEN['hid']]
LOTB = LOT.buffer(1); prepare(LOTB)
def may(c, m=7):                                   # (may there be a crossing here, by the picture?)
    p = Point(c)
    if m and len(WEAK.query(p, predicate='dwithin', distance=m)): return True
    h = HIDP.query(p, predicate='dwithin', distance=5); v = VISP.query(p, predicate='dwithin', distance=5); return len(h) >= len(v)
OSMC = STRtree([Point(x['p']) for x in MORE]); CWT_ = STRtree(CW); JNT_ = STRtree([Point(XY[n]) for n in legs if len(legs[n]) > 2]); nweak = 0
CAND = []; nsee = 0; nfar = []
for x_, z_, vx_, vz_, ln_, sc_ in sorted(SEEN['seen'], key=lambda q: -q[4] * q[5]):
    l = LineString([(x_ - vx_ * (ln_ / 2 + 3), z_ - vz_ * (ln_ / 2 + 3)), (x_ + vx_ * (ln_ / 2 + 3), z_ + vz_ * (ln_ / 2 + 3))]); c = Point(x_, z_); o = []
    for i in LNT.query(l.buffer(9)):
        e = flat[i]; q = e['q']; g = q.intersection(l); t = q.project(g.centroid if not g.is_empty else c); a, b = q.interpolate(max(0, t - 2)), q.interpolate(min(q.length, t + 2)); m = math.dist((a.x, a.y), (b.x, b.y)) or 1
        k = abs(vx_ * (b.x - a.x) + vz_ * (b.y - a.y)) / m; d = 0 if not g.is_empty else max(0, q.distance(c) - e['h'])
        if k < .72 and d < 9: o.append((d + k * 4 + (3 if e['inJ'] else 0) + max(0, q.distance(c) - e['h']), i, t))
    if not o: nfar.append((round(x_), round(z_))); continue
    _, i, t = min(o); e = flat[i]
    osm_ = any(len(q.query(c, predicate='dwithin', distance=16)) for q in (OSMC, CWT_)); a_ = ln_ * sc_
    if not (a_ >= 1.7 and sc_ >= .46 if osm_ else sc_ >= .5 and a_ >= 2.2 or ln_ >= 8 if len(JNT_.query(c, predicate='dwithin', distance=24)) else sc_ >= .56 and a_ >= 3.4 or ln_ >= 9 and sc_ >= .5): nweak += 1; continue      # (looked through in the pictures: with no crossing in the map and no junction by it, a few even stripes are parked cars or a bay's lines)
    nsee += 1; w = (vx_, vz_); W_ = 4 if e['type'] in MAIN or e['type'] == 'tertiary' or 'link' in e['type'] else 3; n_ = (e['a'], -1) if t < e['L'] / 2 else (e['b'], 1); sg_ = len(SGT.query(l.buffer(9), predicate='intersects')) > 0
    if LOTB.contains(c): continue
    P_ = [(x_, z_)] + [(q.x, q.y) for q in (e['q'].interpolate(min(e['L'], max(0, t - n_[1] * k))) for k in (0, 3, 6, 9, 12))]; CAND.append((-1, -ln_ * sc_, P_, w, W_, sg_))
say('painted ones of the picture', nsee, 'on no street', len(nfar), 'too little to tell', nweak)
for l in RUN:
    if not len(AT.query(l)): continue
    a, b = l.coords[0], l.coords[-1]; m = math.dist(a, b); w = ((b[0] - a[0]) / m, (b[1] - a[1]) / m); x_ = l.intersection(unary_union([AP[i] for i in AT.query(l)]))
    for g in getattr(x_, 'geoms', [x_]):
        if g.geom_type != 'LineString' or g.length < 2: continue
        c = g.interpolate(.5, normalized=True)
        if may((c.x, c.y)) and RB.contains(c) and (not opened.intersects(c) or dk.contains(c)): CAND.append((0, -g.length, (c.x, c.y), w, 4, len(SGT.query(g.buffer(4), predicate='intersects')) > 0))
for x in MORE:
    if may(x['p']): CAND.append((1, 0, x['p'], (-x['u'][1], x['u'][0]), x['W'], x['sig']))
for x in G['x']:
    e = E.get(x['e'])
    if not e or e['lo']: continue
    HID.add('%d|%d' % (x['e'], round(x['s0'] * 10))); m = (x['s0'] + x['s1']) / 2; a, b = side_pt(e['q'], m, 0), side_pt(e['q'], m, 1); CAND.append((2, 0, a, (b[0] - a[0], b[1] - a[1]), x['W'], bool(x['sig'])))
STR_ = unary_union(list(BA.values()) + fills).buffer(.1); prepare(STR_); EN1 = [Point(G['n'][str(n)]) for n, L in legs.items() if len(L) == 1 and len(RJ['nodes'][int(n)]['e']) == 1]
CAND.sort(key=lambda t: t[:2]); out_n = []
for pr, _, c, w, W_, sig in CAND:
    if pr < 0:                                     # (a painted one: where it is, or as near on its street as the game's street has room)
        b = None
        for c_ in c:
            if any(z.distance(Point(c_)) < .5 for z in ZX): b = 0; break
            b = fit(c_, w, W_) if RB.contains(Point(c_)) and not (opened.contains(Point(c_)) and not dk.contains(Point(c_))) else None
            if b: break
        if b and not same(b[5], b[2]): lay(b, W_, sig)
        elif b is None: out_n.append((round(c[0][0]), round(c[0][1])))
        continue
    probe = rect(c, (w[1], -w[0]), 1.5, W_)
    if same(probe, (w[1], -w[0])): continue
    if LOTB.contains(Point(c)) or not STR_.contains(Point(c)) or any(q.distance(Point(c)) < 11 for q in EN1): continue      # (in a car park, at a dead end)
    b = fit(c, w, W_) if RB.contains(Point(c)) else None
    if b and not same(b[5], b[2]): lay(b, W_, sig)
    elif not b: out_n.append((round(c[0]), round(c[1])))
# (every street that comes to a junction with lights has one there: where the survey has none on it, as near the junction as there is room)
def full(c):                                      # (no lights, but a crossing on two of its streets or more, and three that aren't small: on all of them)
    L = [(e, n) for n in c for e in legs[n] if not e['lo'] and not e['inJ'] and e['c'] != 'service']; z = 0
    if len(L) < 3 or sum(e['c'] in ('collector', 'arterial') for e, _ in L) < 3: return False
    for e, n in L: s0, d_ = (e['s0'], 1) if e['a'] == n else (e['s1'], -1); q = substring(e['q'], *sorted((min(e['L'], max(0, s0 - 9 * d_)), min(e['L'], max(0, s0 + 26 * d_))))); z += any(x.intersects(q) for x in ZX)
    return z >= 2
ISB = isl.buffer(.7); prepare(ISB)
def atlights(walk):                               # (walk: only from pavement to pavement)
    nl = 0; nol = []
    rn = {n for k in RJ['ring'] if k in E for n in (E[k]['a'], E[k]['b'])}      # (a roundabout: across every arm)
    for n, sg_ in sorted([(n, any(N[m].get('sig') for m in c)) for c in JCL if any(N[n].get('sig') for n in c) or full(c) or rn & set(c) for n in whole(c)]):      # (a junction of several nodes: every street into it)
        for e in legs[n]:
            if e['lo'] or e['inJ'] or e['c'] == 'service' or e['k'] in RJ['ring']: continue
            at = e['a'] == n; s0, d_ = (e['s0'], 1) if at else (e['s1'], -1); q = substring(e['q'], *sorted((min(e['L'], max(0, s0 - 9 * d_)), min(e['L'], max(0, s0 + 26 * d_)))))
            if any(z.intersects(q) for z in ZX):
                if not any(z[0].intersects(q) for z in LQ): nol.append(('old', round(XY[n][0]), round(XY[n][1])))
                continue
            for o in (2.4, 5, 8, 12, 17):
                s = s0 + o * d_
                if not 1 < s < e['L'] - 1 or not may(e['q'].interpolate(s).coords[0], 0): continue
                a, b = side_pt(e['q'], s, 0), side_pt(e['q'], s, 1); p = e['q'].interpolate(s); b = fit((p.x, p.y), (b[0] - a[0], b[1] - a[1]), 4 if e['type'] in MAIN or e['type'] == 'tertiary' else 3, .6) if RB.contains(p) and (not opened.contains(p) or dk.contains(p)) else None
                if b and not same(b[5], b[2]) and not (walk and ISB.intersects(LineString([(b[1][0] + b[3][0] * k * b[4], b[1][1] + b[3][1] * k * b[4]) for k in (-1.05, 1.05)]))): lay(b, 4 if e['type'] in MAIN or e['type'] == 'tertiary' else 3, sg_); nl += 1; break
            else: nol.append((round(XY[n][0]), round(XY[n][1])))
    return nl, nol
nl, nol = atlights(False)
say('at lights, laid by the rule', nl, 'no room', len(nol), nol)
# (one that ends on an island goes on over the next carriageway; if it can't, it isn't there)
def ends(z):
    c, u, w = z[:2], z[2:4], (-z[3], z[2])
    for sg in (1, -1):
        h = z[5] if sg > 0 else -z[4]; f = lambda o, k=0: (c[0] + w[0] * sg * (h + o) + u[0] * k, c[1] + w[1] * sg * (h + o) + u[1] * k); yield sg, (w[0] * sg, w[1] * sg), f
IS = polys(BU(isl, -.35, .35)); IST = STRtree(IS); RCP = [Point(c[0], c[1]) for c in set(RJ['ring'].values())]; near_ = lambda g: [y for y in ZQ if g.distance(Point(y[:2])) < 24]; done = 0; bad = True; nadd = nrm = nturn = 0; WP_ = polys(W)
for rnd_ in range(6):
    kill = []
    for n_, z in enumerate(list(ZQ)):
        for sg, w, f in ends(z):
            md = Point(f(.9))
            if not isl.contains(md): continue
            g = IS[min(IST.query(md.buffer(.5)), key=lambda i: IS[i].distance(md))]; x = LineString([f(-.2), f(60)]).intersection(g); x = min(getattr(x, 'geoms', [x]), key=lambda q: q.distance(md)); t = x.length
            far_ = f(t + 2)
            ne = sum(g.distance(Point(q_(.5))) < .3 for y in near_(g) for _, _, q_ in ends(y))      # (how many crossings end on this island)
            rg = any(g.distance(c_) < .1 for c_ in RCP)
            if not rg and ne > 1 and any(y is not z and Point(far_).distance(q[0]) < 7 and not q[0].intersects(LineString([f(-.5), f(.2)])) for y, q in zip(ZQ, LQ)): continue
            b = fit(far_, w, z[6], .8) if not rg and RB.contains(Point(far_)) and t < 26 and (ne < 2 or may(far_, 9)) and not LOTB.contains(Point(far_)) else None
            if not b and not rg and ne < 2 and rnd_ < 3 and len(OSMC.query(g, predicate='dwithin', distance=14)):      # (not straight on, but round the corner: over to the nearest pavement, where the map has people cross)
                for h_ in sorted((q for q in WP_ if q.distance(g) < 13), key=g.distance)[:3]:
                    p0, p1 = nearest_points(g, h_); l_ = p0.distance(p1); m_ = ((p0.x + p1.x) / 2, (p0.y + p1.y) / 2)
                    if l_ < 2.6 or not RB.contains(Point(m_)) or not may(m_, 9): continue
                    b = fit(m_, ((p1.x - p0.x) / l_, (p1.y - p0.y) / l_), 3, .8)
                    if b and not same(b[5], b[2]): nturn += 1; break
                    b = None
            if b and not same(b[5], b[2]): lay(b, z[6], LQ[n_][1]); nadd += 1
            elif rnd_ and (ne < 2 or rg or g.area < RR.ISLAND_CROSS):
                if not rg and g.area < 40 and may(z[:2]):       # (a small island with no way on from it: the crossing moves along the street till it clears it, and goes over to the pavement)
                    me_ = LQ[n_][0]; ZX.remove(me_); kb_ = KB; KB = kb_.difference(g.buffer(1)); prepare(KB); b = next((q for o_ in (0, 6, -6, 9, -9) if RB.contains(Point(z[0] + z[2] * o_, z[1] + z[3] * o_)) for q in [fit((z[0] + z[2] * o_, z[1] + z[3] * o_), (-z[3], z[2]), z[6])] if q), None); KB = kb_; ZX.append(me_)
                    if b and not any(y is not z and (rect(y[:2], y[2:4], (y[5] - y[4]) / 2, y[6]).intersects(b[5]) or abs(b[2][0] * y[2] + b[2][1] * y[3]) > .8 and rect(y[:2], y[2:4], max(.5, (y[5] - y[4]) / 2 - .5), y[6] + 19).intersects(b[5])) for y in ZQ):
                        ZX.remove(me_); ZX.append(b[5]); LQ[n_] = (b[5], LQ[n_][1]); z[:6] = [round(t, 3) for t in (*b[1], *b[2], -b[4], b[4])]; nturn += 1; break
                kill.append(n_)
    if rnd_ in (1, 4):                             # (moved away from what the picture shows: only as the other half of one it does show)
        ok_ = [any(may((z[0] - z[3] * o, z[1] + z[2] * o), 12) for o in (z[4] / 2, 0, z[5] / 2)) for z in ZQ]; on_ = [{int(IST.nearest(Point(f(.9)))) for _, _, f in ends(z) if isl.contains(Point(f(.9)))} for z in ZQ]; good_ = {g for k, o in zip(ok_, on_) if k for g in o}
        kill += [n_ for n_ in range(len(ZQ)) if not ok_[n_] and not on_[n_] & good_]
    for n_ in sorted(set(kill), reverse=True): ZQ.pop(n_); q = LQ.pop(n_); ZX.remove(q[0]); nrm += 1
    if not kill and rnd_ > 1: break
    if rnd_ == 3: nl, nol = atlights(True); say('and after', nl, 'none', len(nol), nol)
WS_ = [g for g in polys(W) if g.area < 60 and g.distance(isl) < .4]; ISW = BU(unary_union([isl] + WS_), .3, -.3); IS = polys(ISW); IST = STRtree(IS)      # (a bit of pavement in the middle of an island is the island too)
def seen_(z):                                      # (as the checker asks it)
    return len(WEAK.query(LineString([(z[0] - z[3] * o, z[1] + z[2] * o) for o in (z[4] - 6, z[5] + 6)]), predicate='dwithin', distance=RR.CROSS_SEEN)) > 0 or len(HIDP.query(Point(z[:2]), predicate='dwithin', distance=9)) > 0 or not len(VISP.query(Point(z[:2]), predicate='dwithin', distance=9))
for _ in range(8):                                 # (nothing more is laid now: what still ends on an island alone, or lost the half the picture shows, goes)
    en_ = [{int(IST.nearest(Point(f(.9)))) for _, _, f in ends(z) if ISW.distance(Point(f(.9))) < .3} for z in ZQ]; ok_ = [seen_(z) for z in ZQ]
    mates = lambda n, g: [m for m in range(len(ZQ)) if m != n and g in en_[m] and math.hypot(ZQ[m][0] - ZQ[n][0], ZQ[m][1] - ZQ[n][1]) < 40 and min(abs((ZQ[m][0] - ZQ[n][0]) * ZQ[q][2] + (ZQ[m][1] - ZQ[n][1]) * ZQ[q][3]) for q in (m, n)) < 12]      # (its other half: on the same island and near)
    kill = [n for n in range(len(ZQ)) if any(not mates(n, g) for g in en_[n]) or not ok_[n] and not any(ok_[m] for g in en_[n] for m in mates(n, g))]
    if not kill: break
    for n_ in sorted(kill, reverse=True): ZQ.pop(n_); q = LQ.pop(n_); ZX.remove(q[0]); nrm += 1
for n_ in [n for n, z in enumerate(ZQ) if survey.inside(*z[:2]) or any(Polygon(s['clear']).contains(Point(z[:2])) for s in survey.ALL)][::-1]: ZQ.pop(n_); ZX.remove(LQ.pop(n_)[0])
for s, (_, r_, *_) in zip(survey.ALL, SVS):
    for c in s['cross']: z = [round(v, 3) for v in survey.crossing(c)]; me = rect(z[:2], z[2:4], (z[5] - z[4]) / 2, z[6]); ZQ.append(z); ZX.append(me); LQ.append((me, c['sig']))
# ---- the crossing and its kerbs are square to each other (ROADS_RULES.md, 6): it is turned (and moved a little along its street) to the kerbs, and what is
# still aslant in a kerb is made straight over the whole crossing, going back to the old line in a taper on either side
def local(c, r=30): return unary_union([AP[i] for i in AT.query(Point(c).buffer(r))]).intersection(Point(c).buffer(r)).union(unary_union([g for d, g in SQA if math.dist(d, c) < r + 8])).difference(unary_union([g for d, g in SQC if math.dist(d, c) < r + 8]))
def reach(loc, q, v, h, ks, out=5):                # (how far the asphalt goes at each k along the kerb, from the crossing's middle line)
    u = (v[1], -v[0]); o = []
    for k in ks:
        for b in (max(.3, h - 2.5), h * .5, .2):
            p = Point(q[0] + v[0] * b + u[0] * k, q[1] + v[1] * b + u[1] * k)
            if loc.covers(p): break
        else: o.append(None); continue
        x = LineString([p, (p.x + v[0] * (h - b + out), p.y + v[1] * (h - b + out))]).intersection(loc); x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(p)); t = b + x.length; o.append(t if t < h + out - .05 else None)
    return o
def slope(S, ks):
    P_ = [(k, t) for k, t in zip(ks, S) if t is not None]
    if len(P_) < 4: return None
    mk, mt = sum(k for k, _ in P_) / len(P_), sum(t for _, t in P_) / len(P_); return sum((k - mk) * (t - mt) for k, t in P_) / sum((k - mk) ** 2 for k, _ in P_)
import statistics
LNB = [e['q'].buffer(min(1.7, e['hl'], e['hr']), cap_style=2) for e in flat]; LNX = STRtree(LNB)      # (where one drives: never filled)
def lanes_(g): return unary_union([LNB[i] for i in LNX.query(g)])
SQA = []; SQC = []; SQZ = []; SQD = []; KZ = []; nsq = [0, 0, 0]; HB_ = Cut(BL.buffer(.25), 60); WC_ = Cut(W, 60); IC_ = Cut(isl, 60); turned = {}
for i_ in json.load(open(D + '/paint/islands.json'))['islands']:      # (an island seen in the aerial that OSM doesn't have)
    g = Polygon(i_['p']); SQC.append((tuple(g.centroid.coords[0]), g)); SQZ.append((True, g))
    for n_ in [n for n, z in enumerate(ZQ) if g.contains(Point(z[:2]))][::-1]: i = next(i for i, x in enumerate(ZX) if x is LQ[n_][0]); del ZX[i], LQ[n_], ZQ[n_]
ndr = 0      # (crossings the checker found with no way to join a pavement, or beside another one: python roads_check.py ... --drop writes them, the next build lays none there)
for x_, z_ in DROP_:
    # (its middle within 7 m; one that still runs over both carriageways has its middle far from the half the checker saw, and there may be two of them)
    n_ = min(range(len(ZQ)), key=lambda n: math.dist(ZQ[n][:2], (x_, z_)), default=None); out_ = [n for n in range(len(ZQ)) if not survey.inside(*ZQ[n][:2]) and (n == n_ and math.dist(ZQ[n][:2], (x_, z_)) < 7 or LQ[n][0].buffer(.6).contains(Point(x_, z_)))]
    for n in out_[::-1]: i = next(i for i, x in enumerate(ZX) if x is LQ[n][0]); del ZX[i], LQ[n], ZQ[n]
    ndr += len(out_); say('left out at', x_, z_, len(out_))
say('crossings that can not be joined, left out', ndr, 'of', len(DROP_))
def apart_(z, p): return abs((p[0] - z[0]) * z[2] + (p[1] - z[1]) * z[3])
for z in [z for z in ZQ if not survey.inside(*z[:2]) and (not seen_(z) or 12 < min((apart_(z, g.coords[0]) for g in WEAK.geometries[WEAK.query(LQ[ZQ.index(z)][0], predicate='dwithin', distance=20)]), default=0))]:      # (one that ended up too far from the painted one of the picture: to it, if there is room)
    P_ = sorted((apart_(z, p), p) for g in WEAK.geometries for p in [g.coords[0]] if apart_(z, p) < 24 and abs((p[1] - z[1]) * z[2] - (p[0] - z[0]) * z[3]) < z[5] + 4)
    for _, p in P_[:3]:
        k_ = (p[0] - z[0]) * z[2] + (p[1] - z[1]) * z[3]; b = fit((z[0] + z[2] * k_, z[1] + z[3] * k_), (-z[3], z[2]), z[6])
        if b is None or any(math.dist(b[1], q) < 12 for q in DROP_): continue      # (nor back to a place it was left out of)
        n_ = next(n for n, y in enumerate(ZQ) if y is z); i = next(i for i, x in enumerate(ZX) if x is LQ[n_][0]); kept = ZX[i], LQ[n_], ZQ[n_]; del ZX[i], LQ[n_], ZQ[n_]
        lay(b, kept[2][6], kept[1][1])
        if seen_(ZQ[-1]) and abs(k_) > 6 and all(apart_(ZQ[-1], y) > RR.CROSS_APART + .4 for y in ZQ[:-1] if math.dist(y[:2], ZQ[-1][:2]) < 18): say('to the painted one', [round(q) for q in (*z[:2], *b[1])]); break
        ZX.pop(), LQ.pop(), ZQ.pop(); ZX.append(kept[0]); LQ.append(kept[1]); ZQ.append(kept[2])
for g in polys(isl):                               # (a small bay in a big island's kerb, where no car goes: closed)
    if g.area < 100: continue
    for h in polys(Polygon(g.exterior).buffer(1.6).buffer(-1.6).difference(Polygon(g.exterior))):
        if .25 < h.area < 8 and R.buffer(0).contains(h.representative_point()) and lanes_(h).intersection(h).area < .05 and all(ZX[i].distance(h) > 1.5 for i in range(len(ZX)) if math.dist(ZQ[i][:2], h.centroid.coords[0]) < 40): SQC.append((tuple(h.centroid.coords[0]), h.buffer(.02))); SQZ.append((True, h.buffer(.02)))
def apart(q, u, y): return abs((y[0] - q[0]) * u[0] + (y[1] - q[1]) * u[1])
BIK = {}                                           # (a surveyed bike crossing goes beside its crossing, to the same kerbs)
for s in survey.ALL:
    for g in s['bike']:
        m_ = [sum(p[i] for p in g) / 4 for i in (0, 1)]; n_ = min((n for n in range(len(ZQ)) if survey.inside(*ZQ[n][:2])), key=lambda n: math.dist(m_, ZQ[n][:2])); z = ZQ[n_]; ks_ = sorted((p[0] - z[0]) * z[2] + (p[1] - z[1]) * z[3] for p in g); BIK.setdefault(n_, []).append([(ks_[0] + ks_[1]) / 2, (ks_[2] + ks_[3]) / 2])
def spread(S): t = [x for x in S if x is not None]; return max(t) - min(t) if len(t) > len(S) - 2 else 9
for n_, z in enumerate(ZQ):
    if opened.contains(Point(z[:2])) and not dk.contains(Point(z[:2])): continue
    c = z[:2]; W_ = z[6]; loc = local(c, max(z[5], -z[4]) + 9); prepare(loc); v0 = (-z[3], z[2]); sv_ = survey.inside(*c); on_i = any(isl.contains(Point(f(.9))) for _, _, f in ends(z)); ks = [(-.5 + i / 6) * (W_ + .8) for i in range(7)]
    A0_ = [reach(loc, c, (v0[0] * sg, v0[1] * sg), z[5] if sg > 0 else -z[4], [k * sg for k in ks]) for sg in (1, -1)]; t_ = [slope(a, ks) for a in A0_]
    if None in A0_[0] and None in A0_[1]: pass
    best = (spread(A0_[0]) + spread(A0_[1]), 0, 0, c, v0, z[5], -z[4]); B0_ = best
    sm_ = on_i and any(g.area < 30 for _, _, f in ends(z) for g in polys(IC_.at(Point(f(.9)).buffer(8))) if g.contains(Point(f(.9))))      # (a small island is only added to, never cut)
    if not sv_ and not sm_ and best[0] > .12:
        near = [q for i, q in enumerate(ZX) if q is not LQ[n_][0] and q.distance(Point(c)) < 30]; an = [math.degrees(math.atan(t)) * k for t, k in zip(t_, (1, -1)) if t is not None]; an = sorted({round(a * f_, 1) for a in an + ([sum(an) / 2] if len(an) > 1 else []) for f_ in (1, .5)} | {0}, key=abs)
        clo_ = [y for y in ZQ if y is not z and math.dist(y[:2], c) < 16]
        for m in ((0,) if on_i else (0, 1, -1)):
            for a in an:
                if abs(a) > 24 or not a and not m: continue
                pen = abs(m) * .16 + abs(a) * .012
                if pen >= best[0]: continue
                for sn in (1, -1):
                    r_ = math.radians(a * sn); v = (v0[0] * math.cos(r_) - v0[1] * math.sin(r_), v0[0] * math.sin(r_) + v0[1] * math.cos(r_)); u = (v[1], -v[0]); q = (c[0] + z[2] * m, c[1] + z[3] * m)
                    S = [reach(loc, q, (v[0] * sg, v[1] * sg), z[5] if sg > 0 else -z[4], [k * sg for k in ks]) for sg in (1, -1)]
                    if spread(S[0]) > 5 or spread(S[1]) > 5: continue
                    co = spread(S[0]) + spread(S[1]) + pen
                    if co >= best[0] - .02: continue
                    h1, h0 = statistics.median(x for x in S[0] if x is not None), statistics.median(x for x in S[1] if x is not None)
                    if h1 + h0 > (z[5] - z[4]) + 1.5 or h1 + h0 < 2.4: continue
                    me = rect((q[0] + v[0] * (h1 - h0) / 2, q[1] + v[1] * (h1 - h0) / 2), u, (h1 + h0) / 2, W_)
                    if (m or a) and seen_(z) and not seen_([q[0] + v[0] * (h1 - h0) / 2, q[1] + v[1] * (h1 - h0) / 2, *u, -(h1 + h0) / 2, (h1 + h0) / 2, W_]): continue
                    if any(apart(q, u, y) < min(RR.CROSS_APART + .3, apart(c, z[2:4], y) - .02) for y in clo_): continue      # (no nearer to the next one along the street than the rule lets it)
                    if any(g.intersects(me.buffer(.9, join_style=2)) for g in near) or slant(me.buffer(-.5, join_style=2), v) > RR.SLANT: continue
                    best = (co, m, a * sn, q, v, h1, h0)
    _, m, a, q, v, h1, h0 = best; nsq[0] += bool(m or a); u = (v[1], -v[0]); T_ = []; k0_, k1_ = -W_ / 2 - .3, W_ / 2 + .3
    for b0, b1 in BIK.get(n_, []): k0_, k1_ = min(k0_, b0 - .3), max(k1_, b1 + .3)
    for sg, h in ((1, h1), (-1, h0)):              # (each end's kerb: one straight line at T, from k0 to k1)
        w = (v[0] * sg, v[1] * sg); uu = (w[1], -w[0]); a0, a1 = (k0_, k1_) if sg > 0 else (-k1_, -k0_); n = max(6, round((a1 - a0) / .5)); kk = [a0 + (a1 - a0) * i / n for i in range(n + 1)]; S = reach(loc, q, w, h, kk, 7); G_ = [x for x in S if x is not None]
        f = lambda k, t: (q[0] + w[0] * t + uu[0] * k, q[1] + w[1] * t + uu[1] * k); ki = W_ / 2 + .12
        def hold(T, ti): KZ.append((ti, Polygon([f(-ki, 0), f(ki, 0), f(ki, T), f(-ki, T)]), Polygon([f(-ki, T), f(ki, T), f(ki, T + .7), f(-ki, T + .7)]), Polygon([f(-ki, T), f(ki, T), f(ki + 1.2, T + 1.2), f(-ki - 1.2, T + 1.2)])))      # (what stays through the cleaning below: the crossing's asphalt up to the kerb, the pavement behind it, and round both only small corners)
        if len(G_) < .6 * len(S): T_.append(h); nsq[2] += 1; continue
        G_ = sorted(G_); md = Point(q[0] + w[0] * (G_[len(G_) // 2] + .6), q[1] + w[1] * (G_[len(G_) // 2] + .6)); ti = isl.distance(md) < W.distance(md)
        if ti and not BIK.get(n_): a0, a1 = -ki - .04, ki + .04
        if G_[-1] - G_[0] < .04 and len(G_) == len(S): T_.append(G_[0]); hold(G_[0], ti); continue
        T = None; bst = None      # (of the lines it could have, the first with nothing in its way: no lane, no house, a taper on either side; or the one with the least)
        md_ = statistics.median(G_); en = [next(x for x in S_ if x is not None) for S_ in (S, S[::-1])]; hol = G_[len(G_) // 2] - sum(en) / 2      # (a round corner is cut to its chord, a bay is filled to its)
        for T in [md_ + max(-2, min(1.8, G_[int((len(G_) - 1) * p_)] - md_)) for p_ in (((1, .8, .6, .4, .2, 0) if hol < -.12 and not ti else (.1, .3, 0) if hol > .12 else (.7, .5, .3, 0) if ti else (.5, .3, 0)) + (.7, .85, 1, 0) if not (sm_ and ti) else (0, .4))]:
            L_ = [f(a0, T), f(a1, T)]; cst = 0; cn_ = []
            for sd, a_ in ((0, a0), (1, a1)):      # (the taper: 3 m along the kerb for each metre, 1 at least)
                for sl_, g_ in [(.6, g) for g in (.5, 1, 1.8, 2.6, 3.6, 5)] + [(1.05, g) for g in (.5, 1, 1.5, 2, 3, 4)]:
                    kx = a_ + (g_ if sd else -g_); t = reach(loc, q, w, h, [kx], 7)[0]
                    if t is not None and abs(t - T) < min(g_ * sl_ + .05, 1.6 if ti else 4): break
                    t = None
                if t is None:
                    s_ = 1 if sd else -1; cn_.append(Polygon([f(a_ - s_ * .02, T), f(a_ - s_ * .02, T - 2.4), f(a_ + s_ * 2.4, T - 2.4)]))      # (a corner that stands out beside it is cut at 45 degrees)
                    nx_ = reach(loc, q, w, h, [a_ + (.6 if sd else -.6)], 7)[0]; cst += abs(nx_ - T) if nx_ is not None else 0; kx, t = a_ + (0 if ti else .4 if sd else -.4), T
                L_.insert(len(L_) if sd else 0, f(kx, t))
            lo_, hi_ = G_[0] - .4, max(G_[-1] + .4, T + .9 if ti else 0); kl, kr = [((p[0] - q[0]) * uu[0] + (p[1] - q[1]) * uu[1]) for p in (L_[0], L_[-1])]; tl_, tr_ = [((p[0] - q[0]) * w[0] + (p[1] - q[1]) * w[1]) for p in (L_[0], L_[-1])]
            ad = Polygon([f(kl, min(lo_, tl_)), *L_, f(kr, min(lo_, tr_))]).buffer(0).difference(loc); cu = Polygon([f(kl, max(hi_, tl_)), *L_, f(kr, max(hi_, tr_))]).buffer(0).intersection(loc)
            if cn_ and not (sm_ and ti): cn_ = unary_union(cn_); ad = unary_union([ad, cn_.intersection(unary_union([WC_.at(cn_), IC_.at(cn_)]))])
            l0_ = ad.area + cu.area
            if not ad.is_empty: b_ = ad.difference(unary_union([WC_.at(ad), IC_.at(ad)])); cst += .3 * b_.area; ad = ad.difference(BL)      # (bare ground gives way too, but rather a pavement)
            if not cu.is_empty: cu = cu.difference(lanes_(cu).buffer(-1.2) if sm_ and ti else lanes_(cu).buffer(-.3))
            cst += 3 * (l0_ - ad.area - cu.area)
            oth = [x for i, x in enumerate(ZX) if x is not LQ[n_][0] and x.distance(md) < 25]; cu = cu.difference(unary_union([x.buffer(.15) for x in oth + [y for y in SQD if y.distance(md) < 25]])) if not cu.is_empty else cu; ad = ad.difference(unary_union([rect(y[:2], y[2:4], (y[5] - y[4]) / 2 + 1.5, y[6] + .8) for y in ZQ[:n_] if math.dist(y[:2], c) < 45])) if not ad.is_empty else ad
            cst += 9 * (not ad.is_empty and HB_.at(ad).intersects(ad))
            if bst is None or cst < bst[0] - .05: bst = (cst, T, ad, cu, L_)
            if cst < .12: break
        _, T, ad, cu, L_ = bst
        if ad.area > .001: SQA.append((q, ad))
        if cu.area > .001: SQC.append((q, cu)); SQZ.append((ti, cu))
        nsq[1] += 1; T_.append(T); hold(T, ti); loc = loc.union(ad).difference(cu)
    ln = T_[0] + T_[1] - .16; o = (T_[0] - T_[1]) / 2; z[:] = [round(x, 3) for x in (q[0] + v[0] * o, q[1] + v[1] * o, *u, -ln / 2, ln / 2, W_)]; me = rect(z[:2], u, ln / 2, W_); i = next(i for i, x in enumerate(ZX) if x is LQ[n_][0]); ZX[i] = me; LQ[n_] = (me, LQ[n_][1])
    SQD.append(me)
    if n_ in BIK: BIK[n_] = [[(z[0] + u[0] * k + v[0] * t, z[1] + u[1] * k + v[1] * t) for k, t in ((b0, -ln / 2), (b0, ln / 2), (b1, ln / 2), (b1, -ln / 2))] for b0, b1 in BIK[n_]]; SQD += [Polygon(g) for g in BIK[n_]]
if SQA or SQC:
    KL = unary_union([lanes_(g).buffer(-.3) for _, _, g, _ in KZ]); KA = unary_union([g for _, g, _, _ in KZ]); kn = lambda t: unary_union([g for t_, _, g, _ in KZ if t_ == t] or [Polygon()]).difference(KA).difference(BL.buffer(.02)).difference(KL)
    a_, c_ = unary_union([g for _, g in SQA] + [KA]), unary_union([g for _, g in SQC]); ci = unary_union([g for t, g in SQZ if t] + [kn(True)]).difference(KA); a_ = a_.difference(c_.difference(KA)).difference(kn(True)).difference(kn(False)); cw = unary_union([c_, kn(False)]).difference(KA).difference(ci); c_ = unary_union([cw, ci]); KP = STRtree([g for _, _, g, _ in KZ]); KS = STRtree([g for *_, g in KZ])
    R = unary_union([R, a_.buffer(.01)]).difference(c_); isl = unary_union([isl, ci.buffer(.01)]).difference(a_.buffer(.01)).difference(cw); W = unary_union([W, cw.buffer(.01)]).difference(a_.buffer(.01)).difference(ci)
    zn = unary_union([g for _, g in SQA + SQC]).buffer(3.2); zp = polys(zn); zt = STRtree(zp); RC2, IC2, WC2 = Cut(R, 60), Cut(isl, 60), Cut(W, 60); kp = STRtree(SQD); up = []; dn = []; di = []      # (no spikes, no slivers beside them; the corners a little round)
    for g in zp:
        q = g.buffer(4); r_ = RC2.at(q).intersection(q); i_, w_ = IC2.at(q).intersection(q), WC2.at(q).intersection(q); no_ = unary_union([SQD[k] for k in kp.query(q)]).buffer(.1)
        t = r_.difference(r_.buffer(-.6).buffer(.61)).intersection(g).difference(no_); r_ = r_.difference(t)      # (first the slits of asphalt, then what is left of pavement in points and crumbs)
        hr_ = polys(t)                             # (only this place's: with all of them so far it took a quarter of an hour)
        for h in hr_: (di if i_.distance(h) < w_.distance(h) else dn).append(h)
        big = unary_union([KZ[k][3] for k in KS.query(q)] + [KZ[k][2] for k in KP.query(q)]).difference(r_)      # (a crossing's kerb stays straight over its whole width, its corners are cut off beside it)
        for rad in (1, 1, .3): r_ = unary_union([r_, r_.buffer(rad).buffer(-rad).difference(big)])
        rest_ = g.difference(r_); keep_ = [h for h in polys(q.difference(r_)) if h.area > 3 or h.distance(q.boundary) < .05]; t = g.difference(unary_union(keep_ or [Polygon()])).difference(BL.intersection(q)); up.append(t.intersection(unary_union([i_, w_] + hr_).buffer(.03)))
    up, dn, di = (unary_union([h for x in L_ for h in polys(x) if h.area > .003] or [Polygon()]) for L_ in (up, dn, di)); R = unary_union([R.difference(unary_union([dn, di])), up.buffer(.01)]); isl = unary_union([isl, di.buffer(.01)]).difference(up.buffer(.01)); W = unary_union([W, dn.buffer(.01)]).difference(up.buffer(.01)).difference(isl)
    cr_ = [h for g in (isl, W) for h in polys(g) if h.area < 5 and h.distance(zn) < 1]; cr_ = unary_union(cr_) if cr_ else Polygon(); isl = isl.difference(cr_.buffer(.03)); W = W.difference(cr_.buffer(.03)); R = unary_union([R, cr_.buffer(.2).difference(unary_union([h for g in (isl, W) for h in polys(g) if h.distance(cr_) < 1])).difference(BL.buffer(.02))])
    fl_ = []; RC2, IC2, WC2 = Cut(R, 60), Cut(isl, 60), Cut(W, 60)      # (and no slit left open between the asphalt and what was cut)
    for g in zp:
        q = g.buffer(5); u_ = unary_union([c.at(q).intersection(q) for c in (RC2, IC2, WC2)]); fl_ += [h for h in polys(u_.buffer(.2).buffer(-.2).difference(u_).difference(BL)) if h.area > .001 and h.distance(q.boundary) > .3 and h.distance(RC2.at(h.buffer(.1))) < .01]
    if fl_: R = unary_union([R, unary_union(fl_).buffer(.01).difference(unary_union([isl.intersection(unary_union(fl_).buffer(1)), W.intersection(unary_union(fl_).buffer(1))]))])
    ad = []; hold_ = unary_union([Polygon()] + [KZ[k][2] for k in range(len(KZ))])      # (a tooth of kerb left beside a crossing's straight end: drawn in along the road over three times its size, as at every other step)
    for c_, x_, y_, w_, b_ in RR.steps(R):
        p_ = Point(x_)
        if w_ < 1 or not len(J3_.query(p_.buffer(26), predicate='intersects')) or survey.inside(*x_) or not any(g.distance(p_) < 9 for g in SQD): continue
        l = math.dist(x_, y_); k = min(w_ * RR.PARK_TAPER, l * .9) / l; g = Polygon([c_, x_, (x_[0] + (y_[0] - x_[0]) * k, x_[1] + (y_[1] - x_[1]) * k)]).buffer(0).buffer(.12, join_style=2)
        ad += polys(g.difference(unary_union([hold_, BL])))
    if ad: g = unary_union(ad); R = unary_union([R, g.buffer(.01)]); W = W.difference(g); isl = isl.difference(g)
    say('teeth beside the crossings drawn in', len(ad))
    ALL = R
    AP = [q for i in range(-11, 22) for c_ in [clip(ALL, i * 125, -2300, i * 125 + 125, 2400)] for j in range(-19, 20) for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125)))]; AT = STRtree(AP)
    for g in (R, isl, W): prepare(g)
say('crossings squared: turned or moved', nsq[0], 'kerbs made straight', nsq[1], 'left', nsq[2])
# @step ways
# (no pavement and no island over the way a street itself goes: what was cut for a crossing may not close a turn's lane)
RC3 = Cut(R, 60); core = [q_ for e in flat if e['c'] != 'service' and e['L'] > 4 for q_ in polys((lambda b_: b_.difference(RC3.at(b_)))(e['q'].buffer(max(1.4, min(e['hl'], e['hr']) - .1), cap_style=2)).buffer(-.05).buffer(.06)) if q_.area > 12 and q_.intersection(e['q']).length > 4.5]
survey_ = unary_union(survey.AREA); core = [q_ for q_ in core if not q_.intersects(survey_) and not q_.intersects(opened)]
if core:
    c_ = unary_union(core).difference(BL.buffer(.02)); say('pavement taken off a street\'s own way', len(core), [(round(q_.centroid.x), round(q_.centroid.y), round(q_.area)) for q_ in core][:60]); R = unary_union([R, c_.buffer(.01)]); isl = isl.difference(c_); W = W.difference(c_); ALL = R
    AP = [q for i in range(-11, 22) for c_ in [clip(ALL, i * 125, -2300, i * 125 + 125, 2400)] for j in range(-19, 20) for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125)))]; AT = STRtree(AP)
    for g in (R, isl, W): prepare(g)
    for z in ZQ:                                   # (a crossing over that way reaches the kerb as it is now)
        o_ = lambda t: (z[0] - z[3] * t, z[1] + z[2] * t); m_ = (z[4] + z[5]) / 2; l_ = LineString([o_(z[4] - 6), o_(z[5] + 6)])
        if not c_.intersects(LineString([o_(z[4] - 1.5), o_(z[5] + 1.5)])): continue
        r_ = []                                    # (along its middle and both its sides: a slanting kerb is met by none of them)
        for h_ in (-z[6] / 2, 0, z[6] / 2):
            l_ = LineString([(x + z[2] * h_, y + z[3] * h_) for x, y in (o_(z[4] - 6), o_(z[5] + 6))]); pm_ = Point(o_(m_)[0] + z[2] * h_, o_(m_)[1] + z[3] * h_)
            r_ += [sorted(z[4] - 6 + l_.project(Point(v)) for v in (q_.coords[0], q_.coords[-1])) for q_ in getattr(l_.intersection(R), 'geoms', [l_.intersection(R)]) if q_.geom_type == 'LineString' and q_.distance(pm_) < .05]
        if len(r_) == 3: z[4], z[5] = max([a for a, _ in r_] + [z[4] - 5.9]), min([b for _, b in r_] + [z[5] + 5.9])
bz_ = lambda g: (lambda l, w, u: [sum(p[0] for p in g) / 4, sum(p[1] for p in g) / 4, *u, -l / 2, l / 2, w])(math.dist(g[0], g[1]), math.dist(g[0], g[3]), ((g[3][0] - g[0][0]) / math.dist(g[0], g[3]), (g[3][1] - g[0][1]) / math.dist(g[0], g[3])))      # (a bike crossing as a crossing: its way over the island is as wide as its paint and in line with it)
BZ_ = [bz_(g) for L_ in BIK.values() for g in L_]; IS_ = Cut(isl, 60)
up_ = [q.buffer(1.2) for z in BZ_ for _, w, f in ends(z) if isl.contains(Point(f(.9))) for wy_ in [Polygon([f(-1.5, -z[6] / 2), f(-1.5, z[6] / 2), f(40, z[6] / 2), f(40, -z[6] / 2)])] for q in polys(wy_.intersection(IS_.at(wy_))) if q.distance(Point(f(.9))) < .3 and q.length < 90]
if up_: pl_ = lambda g: unary_union([q for q in polys(g) if q.area > .02]); up_ = pl_(unary_union(up_).intersection(isl)); W = pl_(unary_union([W, up_]).buffer(.01).buffer(-.01)); isl = pl_(isl.difference(up_)); IS_ = Cut(isl, 60); prepare(isl); prepare(W)      # (a bike crossing's island there is pavement, level, its kerb dropped at both ends: no slot with kerbs along it)
for z in ZQ + BZ_:      # (their kerbs dropped, or a way through the island)
    for sg, w, f in ends(z):
        md = Point(f(.9))
        if isl.contains(md):
            wy_ = Polygon([f(-1.5, -z[6] / 2), f(-1.5, z[6] / 2), f(40, z[6] / 2), f(40, -z[6] / 2)]); st = [q for q in polys(wy_.intersection(IS_.at(wy_))) if q.distance(md) < .3]
            if st and st[0].length < 90: passg.append(st[0])
        elif W.contains(md):
            T = [ray(f(-1, k * (z[6] / 2 - .1)), w) for k in (-1, 1)]
            if None in T or max(T) > 5: continue
            q = lambda i, o: (lambda p: (p[0] + w[0] * (T[i] + o), p[1] + w[1] * (T[i] + o)))(f(-1, (-1, 1)[i] * (z[6] / 2 - .1)))
            ramps.append([q(0, 0), q(1, 0), q(1, 1.15), q(0, 1.15)]); rampcut.append(Polygon([q(0, -.4), q(1, -.4), q(1, 1.15), q(0, 1.15)]))
say('crossings', len(ZQ), 'of', len(CAND), 'over an island', nadd, 'round its corner', nturn, 'taken out', nrm, 'no room', len(out_n), out_n)
# @step kerbs
PS = BU(unary_union(passg), .8, -.8).intersection(isl); I = BU(isl.difference(PS), -.25, .25); say('i1'); RC_ = STRtree(rampcut); W = unary_union([q for g in polys(W) for q in polys(g.difference(unary_union([rampcut[k] for k in RC_.query(g)])) if len(RC_.query(g)) else g)]); say('ramps cut')
I = unary_union([g.buffer(.9).buffer(-.9) for g in polys(I) if g.area > 1.2]).intersection(isl.buffer(1)).difference(PS); isl = unary_union([isl, I]); PS = BU(unary_union([PS] + [g.buffer(.03) for g in polys(isl.difference(I).difference(PS)) if g.distance(PS) < .05 and g.area > .02]), .05, -.05).intersection(isl).difference(I); rest = isl.difference(I).difference(PS)      # (an island's crumbs by a way through: paved with it; others: asphalt)
# ---- grass on the wide islands (paved by a crossing, on a bridge and where narrow), a kerb stone round it; the front gardens
grass = []; dk1 = dk.buffer(1); PS16 = PS.buffer(1.6)
for g in polys(I):
    if g.intersection(dk1).area > .15 * g.area or g.buffer(-1.05).is_empty: continue
    q = g.buffer(-.3).difference(PS16).buffer(-.5, join_style=1).buffer(.5, join_style=1); grass += [a for a in polys(q) if a.area > 5]
BARE = Polygon([(1500, 470), (1768, 470), (1768, 514), (1500, 514)]).union(unary_union(survey.AREA)); grass = [b for a in grass for b in polys(a.difference(BARE)) if b.area > 5]      # (Kaplan's islands by the Azrieli Center are paved, no grass and no palms: the municipality's picture of 2023, photographs of 2023 and 2025)
say('lawns'); GR = unary_union(grass); IP = I.difference(GR); GT = [Point(g['x'], g['z']).buffer(16) for g in json.load(open(OUT + '/dzout.json.txt')).get('gates', [])]
GD = [side(e['q'], sg, (e['hr'] if sg > 0 else e['hl']) + s_ + g_).difference(side(e['q'], sg, (e['hr'] if sg > 0 else e['hl']) + s_ - .02)) for e in flat if not e['inJ'] for sg, s_, g_ in ((1, e['sr'], e['gr']), (-1, e['sl'], e['gl'])) if g_]
CX = [Cut(g, 60) for g in (W, ALL, isl, opened, BL.buffer(.02))]; GO = []
for g in GD:
    q = g.difference(unary_union([c.at(g) for c in CX] + GT)).buffer(-.35, join_style=1).buffer(.35, join_style=1); GO += [h for h in polys(q) if h.area > 3]
GD = unary_union([g.difference(unary_union(survey.AREA)) for g in GO] + [g_.difference(BL) for *_, g_ in SVS]); say('grass', len(grass), 'gardens', len(polys(GD)))
# ---- the kerbs, each a line with the pavement on its right: 'k' plain stone, 'rw' red-white
import numpy as np
def inside(g, M):
    o = np.zeros(len(M), bool)
    if not g.is_empty: o[STRtree(Cut(g, 60).p).query(M, predicate='intersects')[0]] = True
    return o
jt = STRtree(jn3); et = STRtree([e['q'] for e in flat]); kerb = []; face = BU(unary_union([ALL, PS, rest]), .07); inI = I.buffer(.05); LK = LOT.buffer(1); RG = []
for g in polys(W) + polys(I):
    for rg, hole in [(g.exterior, False)] + [(h, True) for h in g.interiors]:
        c = list(rg.coords); c = c[::-1] if rg.is_ccw == hole else c; RG.append(shapely.get_coordinates(LineString(c).segmentize(6)))      # (seen from above, z to the south: the pavement on the line's right all the way, tlvNorms's side. The other way round the stone hangs over the asphalt and its face looks into the pavement)
M_ = shapely.points(np.concatenate([(c[:-1] + c[1:]) / 2 for c in RG])); on_, is_, lk_ = (inside(g, M_) for g in (face, inI, LK)); ne_ = et.nearest(M_); jd_ = shapely.distance(M_, np.array(jn3)[jt.nearest(M_)]); k0 = 0; say('kerb pieces', len(M_))
D__ = np.concatenate([c[1:] - c[:-1] for c in RG]); D__ = D__ / np.maximum(1e-9, np.hypot(*D__.T))[:, None] * .04; RT__ = np.stack([-D__[:, 1], D__[:, 0]], 1); XY__ = shapely.get_coordinates(M_); WI__ = STRtree(polys(W) + polys(I))
on__ = lambda P: np.isin(np.arange(len(P)), WI__.query(shapely.points(P), predicate='intersects')[0]); on_ &= on__(XY__ + RT__) & ~on__(XY__ - RT__) & ~(on__(XY__ - RT__ * 1.5) & ~on__(XY__ + RT__ * 1.5))      # (a kerb has the pavement behind it and none before it)
KP = lambda e: 'k' if e['type'] in MAIN or 'קפלן' in e['name'] or 'מוזס' in e['name'] else 'rw' if e['type'] == 'tertiary' else 'j' if e['c'] != 'service' else 'k'
KK = [KP(e) for e in flat]
for c in RG:
    run_ = None; kd = None
    for i in range(len(c) - 1):
        k = k0 + i; v = None if not on_[k] else 'k' if is_[k] or lk_[k] else KK[ne_[k]]; v = ('rw' if jd_[k] < 17 else 'k') if v == 'j' else v
        if v != kd:
            if run_ and kd and len(run_) > 1: kerb.append([kd, run_])
            run_ = [tuple(c[i])]; kd = v
        if v: run_.append(tuple(c[i + 1]))
    if run_ and kd and len(run_) > 1: kerb.append([kd, run_])
    k0 += len(c) - 1
say('kerbs', len(kerb))
# ---- the asphalt that no street's own band covers, in squares of 125 m
gb = [band(e, substring(e['q'], e['s0'] + .04, e['s1'] - .04), -.2).simplify(.01) for e in flat if not e['inJ'] and e['s1'] - e['s0'] > .2]      # (the junction's asphalt goes 4 cm under each street's end: no hairline between them)
def jarea(i, a=125):
    o = []; B = box(i * a, -9e3, i * a + a, 9e3); C = [(lambda q: (STRtree(q), q))([q for k in t.query(B) for q in polys(clip(g[k], i * a, -9e3, i * a + a, 9e3))]) for t, g in LAY]
    for j in range(-19, 20):
        b = box(i * a, j * a, i * a + a, j * a + a); r, x, g, w = (unary_union([clip(q[k], *b.bounds) for k in t.query(b)]) for t, q in C)
        if not r.is_empty: o += [((i, j), q) for q in polys(unary_union([r, x.buffer(.03)]).difference(g).difference(w.buffer(-.05)).buffer(-.004).buffer(.004)) if q.area > .02]
    return o
LAY = [(STRtree(q), q) for q in (Cut(R, 125).p, polys(rest), gb, polys(W) + polys(I))]
with Pool(4) as p_: Jc = [q for o in p_.map(jarea, range(-11, 22), 1) for q in o]
Jc = [(i_, Polygon(q.exterior, [h for h in q.interiors if Polygon(h).area > .15])) for i_, q in Jc]      # (no cracks between the pieces)
LAY = None; say('junction asphalt', len(Jc))
# @step marks
# (the lanes for buses and taxis: bf of those that go, bb of those that come, a bit for each from the right one on; from the readings or the tags, osm_ref.py)
# ---- each crossing's stop lines, then those at the stop and give-way signs
ZT = STRtree(ZX); prepare(R)
# (the two halves of one crossing, over an island, have the same lights)
def half_(a, b): dx, dy = b[0] - a[0], b[1] - a[1]; return abs(a[2] * b[2] + a[3] * b[3]) > .94 and abs(dx * a[2] + dy * a[3]) < RR.HALF[0] and a[5] - a[4] > 5 and b[5] - b[4] > 5 and abs(dx * a[3] - dy * a[2]) - (a[5] - a[4] + b[5] - b[4]) / 2 < RR.HALF[1]
hs_ = [i for i in range(len(ZQ)) if not LQ[i][1] and not survey.inside(*ZQ[i][:2]) and any(LQ[j][1] and math.dist(ZQ[i][:2], ZQ[j][:2]) < 30 and half_(ZQ[i], ZQ[j]) for j in range(len(ZQ)))]
for i in hs_: LQ[i] = (LQ[i][0], True)
say('halves of a crossing given their lights', len(hs_), [tuple(round(v) for v in ZQ[i][:2]) for i in hs_])
# ---- the stop lines before the surveyed crossings with lights: square to each street, 1.5 m back, across the lanes coming to it
JNS = set(JN)
def comes(e, s, way):                            # (does a car that goes this way meet the crossing before its junction? One that leaves the junction does not stop)
    if e['lo']: return True
    n0, d0, d1 = (e['a'], s, e['L'] - s) if way > 0 else (e['b'], e['L'] - s, s)
    if e['inJ']: return d0 < 14 and any(o is not e and not o['inJ'] and (o['lf'] if o['b'] == n0 else o['lb']) and o['c'] != 'service' and abs(math.cos(math.radians(RR.turn(*((side_pt(o['q'], v, 0) for v in ((o['L'] - 6, o['L'])[0:2] if o['b'] == n0 else (6, 0)))), side_pt(e['q'], min(6, e['L']) if way > 0 else max(0, e['L'] - 6), 0))))) > .8 for o in legs[n0])
    return not ((n0 in JNS or any(o['inJ'] for o in legs[n0])) and d0 < max(30, (e['s0'] if way > 0 else e['L'] - e['s1']) + 9) and d0 < d1 + 4)
SLN = [(e, e['q'].buffer(max(.3, min(e['hl'], e['hr']) - .5), cap_style=2)) for e in flat if e['L'] > 3 and e['c'] != 'service']; SLT = STRtree([b for _, b in SLN])
def lies(x0, y0, x1, y1):                          # (would the line lie in a street that runs along it?)
    l = LineString([(x0, y0), (x1, y1)]); m = l.interpolate(.5, normalized=True); L = l.length or 1
    for i in SLT.query(l, predicate='intersects'):
        e, b = SLN[int(i)]; t = e['q'].project(m); p, r = e['q'].interpolate(max(0, t - 1)), e['q'].interpolate(min(e['L'], t + 1)); v = (r.x - p.x, r.y - p.y)
        if abs((x1 - x0) * v[0] + (y1 - y0) * v[1]) / L / (math.hypot(*v) or 1) > .75 and l.intersection(b).length > 1.2: return True
ZS = []; ZSQ = []; SE = flat + [e for e in low if not G['y'].get(str(e['a']), 0) or not G['y'].get(str(e['b']), 0)]; SQ_ = STRtree([e['q'] for e in SE])
for (me, sig), z in zip(LQ, ZQ):
    if not sig: continue
    l = LineString([(z[0] - z[3] * h, z[1] + z[2] * h) for h in (z[4], z[5])]); IV = {1: [], -1: []}
    for e in [SE[i] for i in SQ_.query(l, predicate='intersects')]:
        if not e['q'].intersects(l): continue
        g = e['q'].intersection(l); g = min(getattr(g, 'geoms', [g]), key=lambda t: t.distance(Point(z[:2]))); s = e['q'].project(Point(g.coords[0]))
        a, b = side_pt(e['q'], s, 0), side_pt(e['q'], s, 1); t = (b[1] - a[1], a[0] - b[0]); c_ = t[0] * z[2] + t[1] * z[3]      # (t: the street's way; its angle to the crossing's)
        if abs(c_) < .7: continue
        for way in ((1 if e['lf'] else -1,) if e.get('one') else (1, -1)):
            if not comes(e, s, way): continue
            kw = -way * (1 if c_ > 0 else -1); k = kw * (z[6] / 2 + 1.75); f = LineString([(x + z[2] * k, y + z[3] * k) for x, y in l.coords]); q_ = substring(e['q'], max(0, s - 14), min(e['q'].length, s + 14))
            hb = (side(q_, 1, e['hr'] - .2).union(side(q_, -1, e['hl'] - .2)) if e.get('one') else side(q_, way, (e['hr'] if way > 0 else e['hl']) - .2).difference(q_.buffer(.2))).buffer(.01)
            f = f.intersection(hb).intersection(R); f = max(getattr(f, 'geoms', [f]), key=lambda g: g.length)
            if f.length > 2: IV[kw].append(sorted((x - z[0]) * -z[3] + (y - z[1]) * z[2] for x, y in (f.coords[0], f.coords[-1])))
    for kw, L_ in IV.items():                      # (one whole line for the lanes that come side by side)
        M_ = []
        for a, b in sorted(L_):
            if M_ and a - M_[-1][1] < 3.5: M_[-1][1] = max(b, M_[-1][1])
            else: M_.append([a, b])
        for a, b in M_:
            k = kw * (z[6] / 2 + 1.75); (x0, y0), (x1, y1) = [(z[0] + z[2] * k - z[3] * h, z[1] + z[3] * k + z[2] * h) for h in (a, b)]; q = LineString([(x0, y0), (x1, y1)]).buffer(.25, cap_style=2)
            if any(ZX[int(i)].intersection(q.buffer(.5)).area > .05 for i in ZT.query(q.buffer(.5))) or R.intersection(q).area < .97 * q.area or any(o.buffer(1).intersects(q) for o in ZSQ) or lies(x0, y0, x1, y1): continue
            ZSQ.append(q); ZS.append([round(v, 2) for i_, o in ((0, -.15), (1, -.15), (1, .15), (0, .15)) for v in ((x1 if i_ else x0) + z[2] * o, (y1 if i_ else y0) + z[3] * o)])
for c in RJ['signs']:
    e = E.get(c['e'])
    if not e or e['lo'] or e['inJ']: continue
    end = c['s'] > e['L'] / 2
    if not (e['lf'] if end else e['lb']) or e['s1'] - e['s0'] < 5: continue
    S = e['s1'] - .4 if end else e['s0'] + .4; near = [ZX[int(i)] for i in ZT.query(e['q']) if ZX[int(i)].distance(e['q'].interpolate(S)) < 9 and ZX[int(i)].intersects(e['q'])]
    if near: t = [e['q'].project(Point(v)) for z in near for v in z.intersection(e['q']).coords]; S = min(t) - 1.75 if end else max(t) + 1.75
    if not 1 < S < e['L'] - 1: continue
    oc = e['LW'] / 2 - e['lf'] * e['lw']; a, b = ((-e['hl'] + .2 if not e['lb'] else oc + .15, e['hr'] - .2) if end else (-e['hl'] + .2, e['hr'] - .2 if not e['lf'] else oc - .15)); P_ = [side_pt(e['q'], S + d, o) for d, o in ((-.15, a), (-.15, b), (.15, b), (.15, a))]; q = Polygon(P_).buffer(.02)
    if R.intersection(q).area < .97 * q.area or any(ZX[int(i)].intersects(q.buffer(.4)) for i in ZT.query(q.buffer(.5))) or any(o.buffer(1).intersects(q) for o in ZSQ): continue
    ZSQ.append(q); ZS.append([round(v, 2) for p in P_ for v in p])
say('stop lines', len(ZS), 'of', len(LQ))
# ---- the markings: from each road's line and lanes. A street that runs on over several pieces of the map is one line, its dashes too
# kinds: 0 lanes 801, 1 the same before a junction, 2 double solid 803, 3 warning 805, 4 solid, 5 a bus lane's yellow, 6 blocks 808, 10 a bus lane's yellow in two rows
PAT = {0: (1, 2), 1: (1, 1), 2: None, 3: (2, 1), 4: None, 5: (4.5, 1.5), 6: (1, 1), 10: (1.3, .9)}
def norms(P):
    o = []
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; d = (b[0] - a[0], b[1] - a[1])
        if 0 < i < len(P) - 1:
            l1, l2 = math.dist(a, p) or 1, math.dist(p, b) or 1; n1, n2 = (-(p[1] - a[1]) / l1, (p[0] - a[0]) / l1), (-(b[1] - p[1]) / l2, (b[0] - p[0]) / l2); m = (n1[0] + n2[0], n1[1] + n2[1]); ml = math.hypot(*m) or 1; c = max(.5, (m[0] * n1[0] + m[1] * n1[1]) / ml); o.append((m[0] / ml / c, m[1] / ml / c))
        else: l = math.hypot(*d) or 1; o.append((-d[1] / l, d[0] / l))
    return o
def offl(q, a, b, o):                              # (the line along q from a to b, o to its right)
    if b - a < .05: return []
    P = list(substring(q, a, b).coords); return RR.untwist(P, [(p[0] + n[0] * o, p[1] + n[1] * o) for p, n in zip(P, norms(P))], [o] * len(P))
CLR = [rect((z[0] - z[3] * (z[4] + z[5]) / 2, z[1] + z[2] * (z[4] + z[5]) / 2), (z[2], z[3]), (z[5] - z[4]) / 2 + .6, z[6] + (5.2 if q[1] else 2)) for z, q in zip(ZQ, LQ)] + [q.buffer(.5) for q in ZSQ]; CT = STRtree(CLR); MK = []; RI = BU(R, -.12); RI_ = Cut(RI, 60)
def fair(l):                                       # (ROADS_RULES.md 8: a line bends in a curve, never at a corner: a point every half metre, each drawn toward its neighbours' middle until none turns over BEND degrees)
    if len(l.coords) < 3 or max(abs(RR.turn(*t)) for t in zip(l.coords, l.coords[1:], l.coords[2:])) <= RR.LINE_BEND: return l
    n = max(4, round(l.length / .5)); P = np.array([l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]); O = P.copy()
    for i in range(400):
        P[1:-1] += .5 * ((P[:-2] + P[2:]) / 2 - P[1:-1])
        if i % 8 == 7:
            d = np.diff(P, axis=0); a = np.arctan2(d[:, 1], d[:, 0]); w = np.abs((np.diff(a) + math.pi) % (2 * math.pi) - math.pi)
            if w.max() < math.radians(RR.LINE_BEND * .75) or np.hypot(*(P - O).T).max() > .45: break
    return LineString(P)
def turns_(l):                                     # (the user's rule: no line in a turn. Where a street turns over TURN_A degrees on a radius under TURN_R: [from, to] along it)
    n = round(l.length)
    if n < 6: return []
    P = [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; h = np.unwrap([math.atan2(b[1] - a[1], b[0] - a[0]) for a, b in zip(P, P[1:])]); w = 6; o = []
    c = [abs(h[min(n - 1, i + w)] - h[max(0, i - w)]) / (min(n - 1, i + w) - max(0, i - w)) * n / l.length > 1 / RR.TURN_R for i in range(n)]; i = 0
    while i < n:
        if not c[i]: i += 1; continue
        j = i
        while j + 1 < n and any(c[j + 1:j + 5]): j += 1
        if abs(h[j] - h[i]) > math.radians(RR.TURN_A) or max(h[i:j + 1]) - min(h[i:j + 1]) > math.radians(RR.TURN_A): o.append([(i - 1) * l.length / n, (j + 2) * l.length / n])
        i = j + 1
    return o
def emit(kd, P, k):                                # (what is left of a line between the crossings, whole dashes only)
    if len(P) < 2: return
    l = LineString([p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1e-3] or P)
    if l.length < RR.LINE_MIN: return
    l = fair(l); ob = [CLR[i] for i in CT.query(l)]; g = l.difference(unary_union(ob)) if ob else l
    if not l.within(unary_union([RI_.at(l).buffer(.01)])): g = g.intersection(RI_.at(l).buffer(.01))
    g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g
    for h in getattr(g, 'geoms', [g]):
        if h.geom_type != 'LineString' or h.length < RR.LINE_MIN: continue
        P_ = list(h.coords)                        # (no hook at its ends)
        for _ in (0, 1):
            while len(P_) > 2 and abs(RR.turn(*P_[:3])) > 18: P_.pop(0)
            P_.reverse()
        h = LineString(P_)
        if h.length < RR.LINE_MIN: continue
        pt = PAT[kd]
        if pt:
            n = int((h.length + pt[1]) / sum(pt))
            if n < 2: continue
            ln = n * sum(pt) - pt[1]; a = (h.length - ln) / 2; h = substring(h, a, a + ln)
        MK.append((kd, k, h))
def ends_(e): return [(e['s0'], through(e['a']) is None and len(legs[e['a']]) > 1), (e['s1'], through(e['b']) is None and len(legs[e['b']]) > 1)]
cfg = lambda e, f: (e['lf'], e['lb'], round(e['lw'], 2), round(e['cl'], 1), round(e['cr'], 1), bool(e['pl']), bool(e['pr']), e['bf'], e['bb'], e['nm']) if f else (e['lb'], e['lf'], round(e['lw'], 2), round(e['cr'], 1), round(e['cl'], 1), bool(e['pr']), bool(e['pl']), e['bb'], e['bf'], e['nm'])
done_ = set(); MKE = [e for e in flat if not e['inJ'] and e['s1'] - e['s0'] > 1 and e['a'] != e['b']]; okm = {e['k'] for e in MKE}
def follow(e, n, f):                               # (the next piece of the same road over the node n, or None; f: e runs toward n)
    T = through(n)
    if not T or n in TN or e not in T: return None
    o = T[0] if T[1] is e else T[1]; g = o['a'] == n
    return (o, g) if o['k'] in okm and o['k'] not in done_ and cfg(o, g) == cfg(e, f) and o['mp'] == e['mp'] else None
nturn = 0
for e0 in MKE:
    if e0['k'] in done_: continue
    ch = [(e0, True)]; done_.add(e0['k'])
    while (o := follow(ch[-1][0], ch[-1][0]['b'] if ch[-1][1] else ch[-1][0]['a'], ch[-1][1])): ch.append(o); done_.add(o[0]['k'])
    while (o := follow(ch[0][0], ch[0][0]['a'] if ch[0][1] else ch[0][0]['b'], not ch[0][1])): ch.insert(0, (o[0], not o[1])); done_.add(o[0]['k'])
    e = ch[0][0]; f = ch[0][1]; nf, nb = (e['lf'], e['lb']) if f else (e['lb'], e['lf']); lw = e['lw']; H = e['LW'] / 2; k_ = e0['k']; c = e['c']; L_ = sum(o['s1'] - o['s0'] for o, _ in ch)
    fa = ends_(ch[0][0])[0 if ch[0][1] else 1][1]; fb = ends_(ch[-1][0])[1 if ch[-1][1] else 0][1]
    if c == 'service': continue
    def line(o, a=0, b=1e9):                       # (along the whole street, o to the right of its way)
        P = []; s = 0
        for q, g in ch:
            l = q['s1'] - q['s0']; u, v = max(0, a - s), min(l, b - s)
            if v > u: R_ = offl(q['q'], q['s0'] + u, q['s0'] + v, o) if g else offl(q['q'], q['s1'] - v, q['s1'] - u, -o)[::-1]; P += R_[1:] if P and R_ else R_
            s += l
        return P
    A0, B0 = (.5 if fa else 0), L_ - (.5 if fb else 0); L0_ = line(0); C_ = [p for i, p in enumerate(L0_) if i == 0 or math.dist(p, L0_[i - 1]) > .01]; TU = turns_(LineString(C_)) if len(C_) > 1 else []; nturn += len(TU)
    def lay(kd, o, a, b):                          # (the line from a to b, but for the turns in between)
        for u, v in TU + [[b, b]]:
            if u > a: emit(kd, line(o, a, min(u, b)), k_)
            a = max(a, v)
            if a >= b: break
    def zones(kd, o, za, zb):                      # (kd, and nearer the junctions za [(kind, metres)...] / zb)
        a, b = A0, B0; zl = []
        for kk, m in za:
            if (b - a) - m < 6: break
            zl.append((kk, a, a + m)); a += m
        for kk, m in zb:
            if (b - a) - m < 6: break
            zl.append((kk, b - m, b)); b -= m
        for kk, u, v in zl + [(kd, a, b)]:
            if kk is not None: lay(kk, o, u, v)
    oc = H - nf * lw; two = nf and nb and not e['one'] and not e['src'].get('sh')      # (sh: one lane for both ways, no line in it)
    if e['nm']: continue                           # (no lines on it, by the tag lane_markings)
    if two and nf + nb >= 2 and 2 * H >= 5:
        if nf >= 2 or nb >= 2 or e['bf'] or e['bb']: zones(2, oc, [], [])
        elif c == 'local': zones(0, oc, [(2, 15)] if fa else [], [(2, 15)] if fb else [])
        else: zones(0, oc, [(2, 20), (3, 25)] if fa else [], [(2, 20), (3, 25)] if fb else [])
    if e['mp']: sg = -1 if f else 1; m_ = e['ml'] if f else e['ml']; zones(4, sg * (e['hl'] + e['ml'] - .15), [], [])      # (no island between the two directions: each paints its half of a double white line)
    # (between the lanes: dashes, and a solid line over the last RR.SOLID m before a junction; beside a bus lane its yellow in two rows, all the way: who turns right goes over it)
    B_ = (e['bf'], e['bb']) if f else (e['bb'], e['bf']); by = lambda m, k: m >> k - 1 & 3
    for k in range(1, nf): zones(10 if by(B_[0], k) else 0, H - k * lw, [], [(4, RR.SOLID)] if fb and not by(B_[0], k) else [])
    for k in range(1, nb): zones(10 if by(B_[1], k) else 0, -H + k * lw, [(4, RR.SOLID)] if fa and not by(B_[1], k) else [], [])
    for sg in (1, -1):
        cy, pk = (e['cr'], e['pr']) if (sg > 0) == f else (e['cl'], e['pl'])
        if cy: lay(4, sg * H, A0, B0); lay(4, sg * (H + cy), A0, B0)
        elif pk and c in ('arterial', 'collector'): lay(4, sg * H, A0, B0)
say('lines', len(MK), 'turns left without', nturn)
# (the lines through each taper: they open with the lanes; a new lane's begins where it is 2 m wide)
sm = lambda t: t * t * (3 - 2 * t)
for n, (q, A, B, g_) in TN.items():
    ea, eb = A['e'], B['e']; L_ = q.length
    if ea['c'] == 'service' or eb['c'] == 'service' or ea['inJ'] or eb['inJ'] or L_ < 4: continue
    (fa, ba), (fb, bb) = (A['nl'], A['nr']), (B['nr'], B['nl']); Ha, Hb = ea['LW'] / 2, eb['LW'] / 2; dr, dl = B['r'] - A['l'], B['l'] - A['r']; ca, cb = Ha - fa * ea['lw'], Hb - fb * eb['lw']; k_ = ea['k']
    def tl(kd, o0, o1, a=0, b=1):                  # (from o0 to o1 to the right of the way, over the part a..b of the taper)
        m = max(4, int((b - a) * L_ / 1.5)); emit(kd, [side_pt(q, (a + (b - a) * i / m) * L_, o0 + (o1 - o0) * sm(a + (b - a) * i / m)) for i in range(m + 1)], k_)
    if fa and ba and fb and bb and min(Ha, Hb) >= 2.5: tl(2 if max(fa, ba, fb, bb) > 1 else 0, ca, cb)
    for sg, na, nb_, Ea, Eb, Ca, Cb, grow in ((1, fa, fb, Ha, Hb, ca, cb, dr), (-1, ba, bb, Ha, Hb, -ca, -cb, dl)):      # (each way: lanes counted from its kerb)
        if not na or not nb_: continue
        Sa, Sb = [Ea - k * ea['lw'] for k in range(1, na)], [Eb - k * eb['lw'] for k in range(1, nb_)]; d = abs(na - nb_); wide = Sb if nb_ > na else Sa; nar = Sa if nb_ > na else Sb; out_ = grow * (1 if nb_ >= na else -1) > .3      # (out_: the new lane at the kerb's side)
        for i, w_ in enumerate(wide):
            j = i - d if out_ else i; lwn = eb['lw'] if nb_ > na else ea['lw']
            if 0 <= j < len(nar): o0, o1 = (nar[j], w_) if nb_ > na else (w_, nar[j]); tl(0, sg * o0, sg * o1)
            else:
                e0_ = (Ea if out_ else Ca) if nb_ > na else (Eb if out_ else Cb); t0_ = next((t / 50 for t in range(51) if sm(t / 50) * lwn >= 2), 1)
                if d == 1 and t0_ < .95: (tl(0, sg * e0_, sg * w_, t0_, 1) if nb_ > na else tl(0, sg * w_, sg * e0_, 0, 1 - t0_))
say('with the tapers', len(MK))
# @step arrows
# ---- the arrows: what each lane may do at its junction. From the reading of the junction, else turn:lanes, else by where the streets out of it go
JOF = {n: c for c in JCL for n in c}; RS_ = collections.defaultdict(list); AR = []; NA = collections.Counter(); APP = []
for r in RJ['restr']: RS_[r['f']].append(r)
def exits(e, ni, f):                               # (the streets out of the junction a car may take from e: {k: (angle, l s r u)}, right positive)
    o_ = {}; rs = [r for r in RS_[e['k']] if r['v'] in JOF.get(ni, [ni])]; WAY_ = [ni]
    for i in WAY_:                                 # (only the nodes of the junction a car can get to, the way its pieces go)
        for o in legs[i]:
            if o['inJ'] and o is not e:
                for a_, b_, n_ in ((o['a'], o['b'], o['lf']), (o['b'], o['a'], o['lb'])):
                    if a_ == i and n_ and b_ not in WAY_: WAY_.append(b_)
    for i in WAY_:
        for o in legs[i]:
            if o is e or o['inJ'] or o['c'] == 'service': continue
            at = o['a'] == i
            if not (o['lf'] if at else o['lb']) or any(r['t'] == o['k'] and 'no_' in r['k'] for r in rs): continue
            s = o['s0'] + 1 if at else o['s1'] - 1; a, b = side_pt(o['q'], s, 0), side_pt(o['q'], s + (1 if at else -1), 0); g = (b[0] - a[0], b[1] - a[1]); o_[o['k']] = math.degrees(math.atan2(-g[0] * f[1] + g[1] * f[0], g[0] * f[0] + g[1] * f[1]))
    kind = lambda a: 's' if abs(a) <= 37 else 'u' if abs(a) > 152 else 'r' if a > 0 else 'l'; W_ = {'left': 'l', 'right': 'r', 'straight': 's', 'u_turn': 'u'}
    for r in rs:                                   # (a rule onto a piece inside the junction: by its name)
        t = next((v for k, v in W_.items() if k in r['k']), ''); K = {k: a for k, a in o_.items() if (kind(a) == t) == ('only' in r['k'])}
        if t and r['t'] not in o_ and K: o_ = K
        elif 'only' in r['k'] and r['t'] in o_: o_ = {r['t']: o_[r['t']]}
    L = {k: [a, kind(a)] for k, a in o_.items()}; S = sorted((v for v in L.values() if v[1] == 's'), key=lambda v: abs(v[0]))
    for v in S[1:]:                                # (a street that forks: one straight on, the other to its side)
        w = 'r' if v[0] > S[0][0] else 'l'
        if abs(v[0]) > 14 and abs(v[0] - S[0][0]) > 14 and not any(u[1] == w for u in L.values()): v[1] = w
    return L
LET = {'left': 'l', 'through': 's', 'right': 'r', 'reverse': 'u', 'merge': 's'}
WAY_or = lambda ni: JOF.get(ni, [ni])
def moves(e, ni, f, nL, T, bm, deep=True):                    # -> what is written in each lane from the right, a source, and {street out: the lanes that lead to it}
    X = exits(e, ni, f)
    if not X: return None
    FAR = set()                                    # (the way straight on is a short piece only, and the turn is at its other end)
    for k, v in X.items():
        o = E[k]
        if v[1] == 's' and o['L'] < 48 and deep:
            at = o['a'] in WAY_or(ni); m = o['b'] if at else o['a']; q = o['q']; g = (q.coords[-1], q.coords[-2]) if at else (q.coords[0], q.coords[1]); h = (g[0][0] - g[1][0], g[0][1] - g[1][1]); l_ = math.hypot(*h) or 1
            Y = exits(o, m, (h[0] / l_, h[1] / l_)); FAR |= {w[1] for w in Y.values()} - {'s'}
    has = {v[1] for v in X.values()}; A0 = next(iter(X.values()))[0]; T = T.split('|')[::-1] if T else []; src = ''
    if len(T) == nL and any(T):
        src = 'read' if e['rd'] else 'tag'; o = [''.join(c for c in 'ulsr' if any(LET.get(w) == c or c != 's' and LET.get(w.split('_')[-1]) == c for w in v.split(';'))) for v in T]
        for c in 'lrsu':                           # (an arrow whose street the game sees at another angle: the nearest that no other arrow names)
            U = set(''.join(o))
            if c in U and c not in has and c not in FAR:
                k = [v for v in X.values() if v[1] not in U and (v[0] < -8 if c == 'l' else v[0] > 8 if c == 'r' else abs(v[0]) < 80 if c == 's' else abs(v[0]) > 100)]
                if k: v = min(k, key=lambda v: v[0] * (1 if c == 'l' else -1) if c in 'lr' else abs(v[0]) * (1 if c == 's' else -1)); v[1] = c; has = {v[1] for v in X.values()}
        if len(X) == 1 and len(set(o)) == 1 and len(o[0]) == 1 and o[0] not in has and dict(l=-179 < A0 < -7, r=7 < A0 < 179, s=abs(A0) < 80, u=abs(A0) > 100)[o[0]]: next(iter(X.values()))[1] = o[0]; has = {o[0]}      # (one way out only: as the paint calls it)
        if '-v' in sys.argv and set(''.join(o)) - has - FAR: print('   arrow without its street', e['k'], e['name'], o, {E[k]['name'] + ' %d' % k: (round(v[0]), v[1]) for k, v in X.items()}, [r for r in RS_[e['k']]])
        for i, v in enumerate(o):
            w = ''.join(c for c in v if c in has or c in FAR)
            if w != v: NA['a street that is not in the game: arrow left out'] += 1; w = w or ('s' if 's' in has else min(has, key=lambda c: abs('ulsr'.index(c) - 'ulsr'.index(v[0])))) if v else w; o[i] = w
    else:                                          # (the user's rule: the right lane straight and right, the left one straight and left)
        l, s, r = 'l' in has, 's' in has, 'r' in has; o = []
        if not (l or s or r): o = ['u'] * nL
        elif nL == 1: o = ['l' * l + 's' * s + 'r' * r]
        elif not s: o = ['r' if l and r and (k < nL / 2 - .01 or not k) or not l else 'l' for k in range(nL)]
        else: o = ['s' + 'r' * (r and k == 0) if k < nL - 1 else 'l' * l + 's' for k in range(nL)]
        src = 'shape' if l + s + r + (nL > 1) > 1 else ''
    return o, src, {k: sum(1 << i for i, w in enumerate(o) if v[1] in w or v[1] == 's' and src == 'read' and set(w) & (FAR - has)) for k, v in X.items()}
for e in MKE:
    for end, ni in ((1, e['b']), (0, e['a'])):
        nL = e['lf'] if end else e['lb']
        if not nL or e['c'] == 'service' or ni not in JOF and len(legs[ni]) < 3 and not e['rd'] & (2 if end else 1): continue      # (where a lane only forks off, or lights at a crossing: with the arrows of the reading)
        S = e['s1'] if end else e['s0']; t = [e['q'].project(Point(v)) for i in ZT.query(e['q']) if ZX[int(i)].intersects(e['q']) for v in getattr(ZX[int(i)].intersection(e['q']), 'coords', [])]; t = [v for v in t if abs(v - S) < 16]
        if t: S = (min(t) - 1.9) if end else (max(t) + 1.9)
        a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S + (1 if end else -1), 0) if 1 < S < e['L'] - 1 else None
        if b is None: a, b = (side_pt(e['q'], e['L'] - 2, 0), side_pt(e['q'], e['L'] - 1, 0)) if end else (side_pt(e['q'], 2, 0), side_pt(e['q'], 1, 0))
        bm = e['bf'] if end else e['bb']; mv = moves(e, ni, (b[0] - a[0], b[1] - a[1]), nL, e['tf'] if end else e['tb'], bm)
        if not mv: continue
        mv, src, XL = mv; e['xf' if end else 'xb'] = [v for k, m in XL.items() if m for v in (k, m)]
        if not src or src == 'shape' and (ni not in JOF or nL == 1 and (not N[ni].get('sig') or len(mv[0]) == 3) or e['nm']) or e['lw'] < 2.7: continue
        NA['approaches with arrows: ' + src] += 1; APP.append([e['k'], end, src, bm, mv]); L_ = e['s1'] - e['s0']
        for d in (5, 15, 25, 35, 45) if RR.V[e['c']] > 30 else (5, 15, 25):
            s = S - d - 1.2 if end else S + d + 1.2
            if d == 5: s = min(s, e['s1'] - 2) if end else max(s, e['s0'] + 2)      # (the one by the line always, however short the piece is)
            if d == 5 and not e['s0'] + 2 < s < e['s1'] - 2 and e['s1'] - e['s0'] > 5: s = (e['s0'] + e['s1']) / 2
            elif d == 5 and '-v' in sys.argv and not e['s0'] + 2 <= s <= e['s1'] - 2: print('   no room for an arrow', e['k'], e['name'], round(s, 1), round(e['s0'], 1), round(e['s1'], 1))
            if not e['s0'] + 2 <= s <= e['s1'] - 2:
                if d == 5 or (s > e['s1'] - 2) == bool(end): continue
                break
            if d == 5:                             # (a crossing in the way: the next free place behind it)
                for _ in range(8):
                    c, w_ = side_pt(e['q'], s, 0), side_pt(e['q'], s + .5, 0); r = rect(c, ((w_[0] - c[0]) * 2, (w_[1] - c[1]) * 2), .9, 3)
                    if not any(CLR[i].intersects(r) for i in CT.query(r)) or not e['s0'] + 2 <= s + (-2 if end else 2) <= e['s1'] - 2: break
                    s += -2 if end else 2
            for k in range(nL):
                bus_ = bm >> k & 1; m = mv[k]
                if bus_ and d in (15, 35): m = 'd'      # (a bus lane: a diamond between its arrows)
                elif d in (15, 35) and RR.V[e['c']] > 30: continue
                if not m: continue
                o = (e['LW'] / 2 - (k + .5) * e['lw']) * (1 if end else -1); c = side_pt(e['q'], s, o); a, b = side_pt(e['q'], s - .5, 0), side_pt(e['q'], s + .5, 0); u = (b[0] - a[0], b[1] - a[1]) if end else (a[0] - b[0], a[1] - b[1]); r = rect(c, u, .7, 3)
                if not any(CLR[i].intersects(r) for i in CT.query(r)) and RI_.area(r) > .98 * r.area: AR.append([round(c[0], 2), round(c[1], 2), round(u[0], 3), round(u[1], 3), 1 if e['lw'] >= 2.95 else .85, ('y' if bus_ else '') + m])
                elif d == 5 and src == 'read' and '-v' in sys.argv: print('   arrow blocked', e['k'], e['name'], k, m, [round(v) for v in c], round(RI_.area(r) / r.area, 2), sum(CLR[i].intersects(r) for i in CT.query(r)))
say('arrows', len(AR), dict(NA)); nw_ = len(AR)
for e in MKE:                                    # (a bus lane: the word at its start, then a yellow arrow and a diamond after it every 45 m, up to the junction's own arrows)
    for way, bm, nL, nx, pv in ((1, e['bf'], e['lf'], e['b'], e['a']), (-1, e['bb'], e['lb'], e['a'], e['b'])):
        L_ = e['s1'] - e['s0']; s = 9.; lim = L_ - (54 if nx in JOF else 13); word = pv in JOF and L_ > 60
        if not bm: continue
        while s < lim:
            for ds, m in ((0, 'yn' if word else 'ys'), (6.5, 'yd')):
                S = e['s0'] + s + ds if way > 0 else e['s1'] - s - ds; a, b = side_pt(e['q'], S - .5, 0), side_pt(e['q'], S + .5, 0); u = ((b[0] - a[0]) * way, (b[1] - a[1]) * way)
                for k in range(nL):
                    if not bm >> k & 1: continue
                    c = side_pt(e['q'], S, (e['LW'] / 2 - (k + .5) * e['lw']) * way); r_ = rect(c, u, .9, 3)
                    if not any(CLR[i].intersects(r_) for i in CT.query(r_)) and RI_.area(r_) > .98 * r_.area: AR.append([round(c[0], 2), round(c[1], 2), round(u[0], 3), round(u[1], 3), 1 if e['lw'] >= 2.95 else .85, m])
            s += 22 if word else 45; word = False
say('marks of the public transport lanes', len(AR) - nw_)
# ---- the surveyed crossings' own lines, stop lines and arrows
def bits_(h, A): h = h.difference(A); return [q for q in getattr(h, 'geoms', [h]) if q.geom_type == 'LineString' and q.length > .3]
BK = []
for s, (A_, r_, *_) in zip(survey.ALL, SVS):
    MK = [(kd, k, q) for kd, k, h in MK for q in ([h] if not h.intersects(A_) else [q for q in bits_(h, A_) if q.length >= RR.LINE_MIN])]; AR = [a for a in AR if not A_.contains(Point(a[:2]))]; ZS = [q for q in ZS if not A_.contains(Point((q[0] + q[4]) / 2, (q[1] + q[5]) / 2))]
    pt_ = json.load(open(D + '/paint/hashalom.json')) if s is survey.ALL[0] else {}
    for c in [c for i, c in enumerate(s['along']) if i not in pt_.get('instead', [])]:      # (instead: those read again, point by point, in the paint file)
        l = LineString([p for i, p in enumerate([p for k in c['of'] for p in E[k]['P']]) if i == 0 or 1]); l = LineString([p for i, p in enumerate(l.coords) if i == 0 or math.dist(p, l.coords[i - 1]) > .02])
        for o in c['off']: v = 'x' if 'x' in c else 'z'; b_ = box(c['x'][0], -9e3, c['x'][1], 9e3) if v == 'x' else box(-9e3, c['z'][0], 9e3, c['z'][1]); MK += [(c['kind'], c['of'][0], q) for q in bits_(fair(l.offset_curve(o) if o else l).intersection(b_).intersection(r_.buffer(-.12)), Polygon())]
    if pt_.get('bus_end'):                         # (where a bus lane ends before the junction: from there its line is a white one)
        b_ = box(*pt_['bus_end']); MK = [(kd if kd != 10 or i_ == 0 else 0, k, q) for kd, k, h in MK for i_, g in enumerate((h.difference(b_), h.intersection(b_)) if kd == 10 and h.intersects(b_) else (h,)) for q in getattr(g, 'geoms', [g]) if q.length > .3]; AR = [a for a in AR if a[5][0] != 'y' or not b_.contains(Point(a[:2]))]
    MK += [(c['kind'], -1, q) for c in s['line'] + pt_.get('line', []) for q in bits_(fair(LineString(c['p'])).intersection(r_.buffer(-.12)), Polygon())]
    ra_ = R.intersection(A_).buffer(-.2)
    for (x0, y0), (x1, y1) in [(g.coords[0], g.coords[-1]) for q in s['stop'] for g in bits_(LineString(q).intersection(ra_), Polygon()) if g.length > 1.5]: l = math.dist((x0, y0), (x1, y1)); n_ = ((y0 - y1) / l * .15, (x1 - x0) / l * .15); ZS.append([round(v, 2) for v in (x0 - n_[0], y0 - n_[1], x1 - n_[0], y1 - n_[1], x1 + n_[0], y1 + n_[1], x0 + n_[0], y0 + n_[1])])
    for q in pt_.get('quads', []): ZS.append(q)
    AR += pt_.get('mark', [])                      # (a bus lane's own: y yellow, d a diamond)
    for l in pt_.get('outline', []):               # (a painted island's outline keeps its corners: no curve through them)
        for a, b in zip(l, l[1:]):
            d_ = math.dist(a, b); t = ((b[0] - a[0]) / d_ * .075, (b[1] - a[1]) / d_ * .075)
            for g in bits_(LineString([(a[0] - t[0], a[1] - t[1]), (b[0] + t[0], b[1] + t[1])]).intersection(ra_), Polygon()): (x0, y0), (x1, y1) = g.coords[0], g.coords[-1]; ZS.append([round(v, 2) for v in (x0 + t[1], y0 - t[0], x1 + t[1], y1 - t[0], x1 - t[1], y1 + t[0], x0 - t[1], y0 + t[0])])
    for x, y, k, m in s['arrow']: q = E[k]['q']; t = q.project(Point(x, y)); a, b = q.interpolate(max(0, t - 1)), q.interpolate(min(q.length, t + 1)); l = a.distance(b); AR.append([x, y, round((b.x - a.x) / l, 3), round((b.y - a.y) / l, 3), 1, m])
    for g in [g for L_ in BIK.values() for g in L_]: BK.append([v for p in g for v in p]); MK += [(7, -1, q) for p in ((g[0], g[1]), (g[3], g[2])) for q in bits_(LineString(p).intersection(r_.buffer(-.28)), Polygon())]
# @step out
def straight_(h):                                  # (a line that hooks aside where the lanes change is cut back to its straight part)
    c = list(h.coords)
    for _ in range(2):
        for i in range(1, len(c) - 1):
            if LineString(c[:i + 1]).length > 12: break
            if abs(RR.turn(c[i - 1], c[i], c[i + 1])) > RR.LINE_BEND + 2: return straight_(LineString(c[i:])) if len(c) - i > 1 and LineString(c[i:]).length >= RR.LINE_MIN else None
        l = 0; t_ = 0
        for i in range(1, len(c) - 1):             # (or that turns by more than 40 degrees over its first metres)
            l += math.dist(c[i - 1], c[i]); t_ += RR.turn(c[i - 1], c[i], c[i + 1])
            if l > 9: break
        if abs(t_) > 40: return straight_(LineString(c[i:])) if len(c) - i > 1 and LineString(c[i:]).length >= RR.LINE_MIN else None
        c = c[::-1]
    return LineString(c)
n0_ = len(MK); MK = [(kd, k, straight_(h) if k >= 0 and kd in (0, 1, 3, 4, 5, 10) and not survey.inside(*h.coords[0]) else h) for kd, k, h in MK]; ch_ = sum(m[2] is None for m in MK); MK = [m for m in MK if m[2] is not None]; say('hooked lines taken off', ch_)
# ---- no marking over another (ROADS_RULES.md, 5): of two lines that meet the lesser stops short; an arrow stands in the middle of its lane, clear of the lines and of the next sign
def clash(a, b):                                   # (two lines that cross or run into one another; not two that share an end: one line in two pieces, a corner)
    if a.distance(b) > RR.LINE_OFF: return False
    near = b.buffer(RR.LINE_OFF, cap_style=2).intersection(a).length
    if near > 1.2: return True
    if not a.crosses(b): return False
    return not any(min(p.distance(Point(l.coords[i])) for i in (0, -1)) < .4 and min(p.distance(Point(m.coords[i])) for i in (0, -1)) < .4 for p in getattr(a.intersection(b), 'geoms', [a.intersection(b)]) if p.geom_type == 'Point' for l, m in ((a, b),))
# (a lane's line runs up to the stop line before it, .8 m short: it ended where the junction's own piece of road begins, metres before)
SL_ = [LineString([((q[0] + q[6]) / 2, (q[1] + q[7]) / 2), ((q[2] + q[4]) / 2, (q[3] + q[5]) / 2)]) for q in ZS]; ST_ = STRtree(SL_); XB_ = [rect((z[0] - z[3] * (z[4] + z[5]) / 2, z[1] + z[2] * (z[4] + z[5]) / 2), (z[2], z[3]), (z[5] - z[4]) / 2, z[6]) for z in ZQ]; XT_ = STRtree(XB_); on_ = R.buffer(-.1); prepare(on_)
# (no line between the crossing at a street's mouth and the junction)
def past_(k, h):
    e = E.get(k)
    if not e or e['lo'] or e['inJ'] or survey.inside(*h.coords[0]): return False
    S = [e['q'].project(XB_[i].centroid) for i in XT_.query(e['q'], predicate='intersects')]; m = e['q'].project(h.interpolate(.5, normalized=True))
    return any(m < s and s - e['s0'] < RR.MOUTH and e['a'] in JNS or m > s and e['s1'] - s < RR.MOUTH and e['b'] in JNS for s in S)
n0_ = len(MK); MK = [m for m in MK if m[0] == 7 or not past_(m[1], m[2])]; say('lines past the crossing at a mouth taken off', n0_ - len(MK))
def reach_(h):
    c = list(h.coords); n = 0
    for _ in (0, 1):
        c = c[::-1]; q = LineString(c); L = q.length; p0, p1 = q.interpolate(max(0, L - 2)), Point(c[-1]); d = p0.distance(p1)
        if d < .5: continue
        u = ((p1.x - p0.x) / d, (p1.y - p0.y) / d); ray = LineString([c[-1], (p1.x + u[0] * RR.STOP_REACH, p1.y + u[1] * RR.STOP_REACH)]); best = None
        for i in ST_.query(ray, predicate='intersects'):
            s = SL_[i]; (x0, y0), (x1, y1) = s.coords[0], s.coords[-1]; t_ = s.intersection(ray)
            if t_.geom_type == 'Point' and s.length > 1.5 and abs((x1 - x0) * u[1] - (y1 - y0) * u[0]) / s.length > .7: best = min(best or 99, t_.distance(p1))
        if best is None or best < 1.3: continue
        e_ = (round(p1.x + u[0] * (best - .8), 3), round(p1.y + u[1] * (best - .8), 3)); g = LineString([c[-1], e_])
        if on_.contains(g) and not len(XT_.query(g, predicate='intersects')): c.append(e_); n += 1
    return LineString(c), n
nr_ = 0
for i, (kd, k, h) in enumerate(MK):
    if k >= 0 and kd != 7 and not (k in E and E[k]['lo']) and not survey.inside(*h.coords[0]): h, n = reach_(h); MK[i] = (kd, k, h); nr_ += n
say('lines brought up to their stop line', nr_)
PRI_ = lambda m: (0 if m[0] in (5, 10) else 1, 0 if m[1] < 0 else 1, -m[2].length); n0_ = nc_ = 0
MK.sort(key=PRI_); mt_ = STRtree([m[2] for m in MK]); done = {}
for i, (kd, k, h) in enumerate(MK):
    done[i] = [h]
    if kd == 7 or k in E and E[k]['lo']: continue
    for j in sorted(mt_.query(h.buffer(1))):
        if j >= i or MK[j][0] == 7 or kd == 4 == MK[j][0] or MK[j][1] in E and E[MK[j][1]]['lo']: continue
        for o in done[j]:
            if any(clash(q, o) for q in done[i]):
                nc_ += 1
                if '-v' in sys.argv: c_ = o.interpolate(o.project(h.centroid)); print('   line over a line', kd, k, MK[j][:2], [round(v) for v in h.intersection(o.buffer(.4)).centroid.coords[0]])
                done[i] = [r for q in done[i] for r in (bits_(q, o.buffer(.6)) if clash(q, o) else [q]) if r.length >= RR.LINE_MIN]
MK = [(kd, k, q) for i, (kd, k, h) in enumerate(MK) for q in done[i]]
LN2_ = [m[2] for m in MK if m[0] not in (7, 9)] + [LineString([((q[0] + q[6]) / 2, (q[1] + q[7]) / 2), ((q[2] + q[4]) / 2, (q[3] + q[5]) / 2)]) for q in ZS]; LT2_ = STRtree(LN2_); edge2_ = R.boundary; prepare(edge2_); AR2_ = []; cnt_ = collections.Counter()
def side2_(x, y, n, s):                            # (how far the lane's edge is on a side: a line's, else the kerb)
    r = LineString([(x, y), (x + n[0] * s * 4, y + n[1] * s * 4)]); D = [LN2_[i].intersection(r).distance(Point(x, y)) for i in LT2_.query(r, predicate='intersects')]; return min(D) if D else None
for a in sorted(AR, key=lambda a: ('d' in a[5], 'n' not in a[5] and a[5] == 'ys')):
    x, y, ux, uy, f, m = a; n = (-uy, ux); L_, R_ = side2_(x, y, n, -1), side2_(x, y, n, 1); kb = lambda s: (lambda g: None if g.is_empty else g.distance(Point(x, y)))(edge2_.intersection(LineString([(x, y), (x + n[0] * s * 4, y + n[1] * s * 4)])))
    L_ = kb(-1) if L_ is None else L_; R_ = kb(1) if R_ is None else R_
    if L_ and R_ and 2.2 < L_ + R_ < 4.6 and abs(R_ - L_) > .16: d = (R_ - L_) / 2; x, y = round(x + n[0] * d, 2), round(y + n[1] * d, 2); cnt_['put in the middle'] += 1
    b = rect((x, y), (ux, uy), RR.SYM(m) * f + .25, 1.35 * f)
    if any(LN2_[i].intersects(b) for i in LT2_.query(b)) or any(abs((x - o[0]) * ux + (y - o[1]) * uy) < RR.SYM_GAP and abs((x - o[0]) * n[0] + (y - o[1]) * n[1]) < 1.6 for o in AR2_ if abs(x - o[0]) < 9 and abs(y - o[1]) < 9):
        cnt_['on a line, left out' if any(LN2_[i].intersects(b) for i in LT2_.query(b)) else 'too near another, left out'] += 1; continue
    AR2_.append([x, y, ux, uy, f, m])
AR = AR2_; say('markings over markings: lines', nc_, 'signs', dict(cnt_))
prepare(GR); palm = []; PG_ = {}
for e in flat:
    if e['inJ'] or not (e['ml'] or e['mr']): continue
    S = e['s0'] + 4
    while S < e['s1'] - 3:
        for sg in (1, -1):
            a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S, sg); l = LineString([a, (a[0] + (b[0] - a[0]) * 30, a[1] + (b[1] - a[1]) * 30)]); h_ = l.intersection(GR)
            if h_.is_empty: continue
            g_ = min(getattr(h_, 'geoms', [h_]), key=lambda g: g.distance(Point(a)))
            if g_.length < 1 or g_.distance(Point(a)) > (e['hr'] if sg > 0 else e['hl']) + 4: continue
            m = g_.interpolate(.5, normalized=True)
            if (e['src'].get('az') or e['c'] in ('collector', 'arterial') and g_.length < 5) and GR.contains(m.buffer(.45)) and all(math.dist(p, (m.x, m.y)) > 8 for p in palm): palm.append((round(m.x, 1), round(m.y, 1)))
        S += 9
cm = lambda c: (lambda q: list(q[0]) + [b - a for p, r in zip(q, q[1:]) for a, b in zip(p, r)])([(round(x * 100), round(z * 100)) for x, z in c])
def rings_(g, a=125):                              # (a shape in squares: [square's middle, [ring, holes...]] in cm, each ring's points as steps from the one before)
    o = {}
    for (i, j), q in (g if isinstance(g, list) else [((i, j), q) for i in range(-11, 22) for q0 in polys(clip(g, i * a, -9e3, i * a + a, 9e3)) for j in range(math.floor(q0.bounds[1] / a), math.floor(q0.bounds[3] / a) + 1) for q in polys(clip(q0, i * a, j * a, i * a + a, j * a + a))]):
        q = q.simplify(.012)
        for q in polys(q.buffer(0)):
            if q.area > .05: cx, cz = i * a + 62, j * a + 62; o.setdefault((cx, cz), []).append([cm([(x - cx, y - cz) for x, y in list(r.coords)[:-1]]) for r in [q.exterior] + [h for h in q.interiors if Polygon(h).area > .01]])
    pk = lambda r: base64.b64encode(struct.pack('<%dh' % len(r), *r)).decode(); return [[*k, [[pk(r) for r in q] for q in v]] for k, v in o.items()]
O = dict(bk=BK, attribution='© OpenStreetMap contributors (ODbL)', road=rings_(Jc), walk=rings_(W), isw=rings_(IP), grass=rings_(GR), gard=rings_(GD), flush=rings_(PS), palm=palm, zq=[z + [1 if q[1] else 0] for z, q in zip(ZQ, LQ)], zs=ZS, mk=[[kd, k] + cm(h.simplify(.006).coords) for kd, k, h in MK], ar=AR,
         kerb=[[k] + cm(LineString(c).simplify(.012).coords) for k, c in kerb], ramp=[[round(v, 2) for p in q for v in p] for q in ramps])
# (the parks' lawns, off the asphalt: a street through a park was under its grass)
m10 = lambda r: [(x / 10, z / 10) for x, z in r]; d10 = lambda r: [[round(x * 10), round(z * 10)] for x, z in list(r.coords)[:-1]]; RC_ = Cut(R, 60); O['park'] = []; npk = 0
for a in json.load(open(OUT + '/index.json.txt'))['park']:
    k = Polygon(m10(a['o']), [m10(h) for h in a.get('h', [])]).buffer(0); c = RC_.at(k).intersection(k)
    if c.area < 3: O['park'].append(a); continue
    npk += 1; O['park'] += [dict(a, o=d10(q.exterior), h=[d10(h) for h in q.interiors if Polygon(h).area > 1]) for q in polys(BU(k.difference(c.buffer(.1)), -.3, .3).simplify(.05)) if q.area > 4]
PKR = [q for q in O['park']]; say('parks cut by streets', npk, 'pieces', len(PKR))
# (the ground behind the pavements, raised to their height: without it a pavement was a plate 15 cm over the ground, with nothing under its outer
# edge. 'fill': every spot within 60 m of a pavement that is no street, car park, lawn, beach, trench or the mall; 'edge': the lines where the
# raised ground ends with no kerb, closed down to the ground by a low wall)
_dz = json.load(open(OUT + '/dzout.json.txt')); _az = json.load(open(OUT + '/az.json.txt')); _ix = json.load(open(OUT + '/index.json.txt')); _B = 125
_land = unary_union([Polygon(q[0], q[1:]).buffer(0) for q in _az['land']] + [box(-9e3, -9e3, 1160, 9e3), box(2600, -9e3, 9e3, 9e3), box(1159, -9e3, 2601, -950), box(1159, 1720, 2601, 9e3)])
_pk = lambda L: [q for a in L if len(a['o']) > 2 for q in polys(Polygon(m10(a['o']), [m10(h) for h in a.get('h', []) if len(h) > 2]).buffer(0))]
def _cut(L):                                       # (big shapes in squares)
    D_c = {}
    for q in L:
        x0, z0, x1, z1 = q.bounds
        for i in range(math.floor(x0 / _B), math.floor(x1 / _B) + 1):
            c0 = clip(q, i * _B - 1, z0 - 1, i * _B + _B + 1, z1 + 1) if x1 - x0 > _B else q
            if c0.is_empty: continue
            for j in range(math.floor(z0 / _B), math.floor(z1 / _B) + 1): D_c.setdefault((i, j), []).extend(g for g in polys(clip(c0, i * _B - 1, j * _B - 1, i * _B + _B + 1, j * _B + _B + 1)) if g.area > .001)
    return D_c
_ua = lambda L, **k: (lambda r: Polygon() if r is None or r.is_empty else r)(shapely.union_all(L, **k) if L else None)
_hard = _cut([q for g in (R, PS, opened, LOT, DRV) for q in polys(g)] + _pk(O['park']) + _pk(_ix['beach']) + _pk(_ix['water']) + [q for k in ('hullA', 'hullB') for q in polys(Polygon(_dz[k]).buffer(0))] + [LineString(e['P']).buffer(12) for e in low] + [LineString(b['p']).buffer(b.get('w', 8) / 2 + 1) for b in _az['tn']])
_up = _cut([q for g in (W, GR, GD, IP) for q in polys(g)]); _wn = STRtree([q for v in _cut(polys(W)).values() for q in v])
_kl = [LineString(c) for k, c in kerb]; _kt = STRtree(_kl); _rl = [Polygon(q).buffer(.05) for q in ramps]; _rt = STRtree(_rl)
def _fill(k):
    b = box(k[0] * _B, k[1] * _B, k[0] * _B + _B, k[1] * _B + _B); b1 = b.buffer(1, join_style=2); n = _ua([_wn.geometries[i].buffer(60, quad_segs=3) for i in _wn.query(b.buffer(60))]).intersection(b1).intersection(_land)
    up = _ua([q.buffer(.01) for q in _up.get(k, [])], grid_size=.01); hard = _ua([q.buffer(0) for q in _hard.get(k, [])], grid_size=.01)
    n, up, hard = (_ua(polys(g)) for g in (n, up, hard))      # (surfaces only: a line where two just touch stops the overlay)
    f = n.difference(_ua([hard, up.buffer(-.4, join_style=2)]), grid_size=.01) if not n.is_empty else n
    f = _ua([q for q in polys(_ua(polys(f.simplify(.15))).difference(hard, grid_size=.01).buffer(-.1, join_style=2).buffer(.1, join_style=2)) if q.area > .4 and q.difference(up).area > .15])
    u = _ua([up, f.buffer(.03, join_style=2)]); e = u.buffer(.03, join_style=2).buffer(-.06, join_style=2).boundary.intersection(b)
    e = e.difference(_ua([_kl[i].buffer(.3) for i in _kt.query(b1)] + [_rl[i] for i in _rt.query(b1)]))
    e = shapely.line_merge(e) if e.geom_type == 'MultiLineString' else e
    return k, f.intersection(b), [list(l.simplify(.03).coords) for l in getattr(e, 'geoms', [e]) if l.geom_type == 'LineString' and l.length > .25]
with Pool(4) as p_: _F = p_.map(_fill, sorted(set(_up) | {(i + a, j + b) for i, j in _up for a in (-1, 0, 1) for b in (-1, 0, 1)}), 4)
O['fill'] = rings_([(k, q) for k, g, _ in _F for q in polys(g)]); O['edge'] = [cm(l) for _, _, L in _F for l in L]
say('ground raised to the pavements: m2', round(sum(g.area for _, g, _ in _F)), 'edges closed, m', round(sum(LineString(l).length for _, _, L in _F for l in L)))
json.dump(O, open(OUT + '/azr.json.txt', 'w'), ensure_ascii=False, separators=(',', ':')); say({k: (len(v), len(json.dumps(v, separators=(',', ':'))) >> 10) for k, v in O.items() if k != 'attribution'})
tpe = lambda e: sum(b for n, b in ((e['a'], 1), (e['b'], 2)) if n in TN and any(o['e'] is e for o in TN[n][1:3]))      # (which of its ends lie in a taper: 1 the start, 2 the end)
# ---- a house that still reaches over the asphalt: its corner cut back to the kerb; a street that goes through one goes under it
SHOP = set(__import__('re').findall(r'"([wrm]\d+[_\d]*)"', ''.join(open(OUT + '/%s.json.txt' % f).read() for f in ('street_shops', 'city_shops', 'dz', 'dzout', 'lm')))); RP = Cut(unary_union([R] + [band(e, substring(e['q'], e['s0'], e['s1']), 0) for e in flat if not e['inJ'] and e['s1'] - e['s0'] > .5] + [e['q'].buffer(min(e['hl'], e['hr']) - .3, cap_style=2) for e in flat if e['type'] != 'service']).difference(opened), 60); CT = json.load(open(OUT + '/towers.json.txt')).get('cut', {}); nh = collections.Counter(); left = []
for f, s_ in HS.items():
    T, S = tiles(s_)
    for t in S.values():
        add = []
        for b in t.get('buildings', []):
            if len(b['o']) < 3 or (b.get('base') or 0) >= 4.5 or b.get('roofOnly'): continue
            g = hp(b).difference(unary_union([Polygon([(x / 10, z / 10) for x, z in h]).buffer(0) for h in b.get('holes') or []])); x = RP.at(g).intersection(g)      # (a street in a yard of the house is not under it)
            if x.area < .4 or b.get('holes') and x.area > 25: continue
            if b['id'] in SHOP or b['id'] in CT and x.area > 25: left.append((b['id'], round(x.area), round(x.centroid.x), round(x.centroid.y))); continue
            thru = not x.buffer(-1.6).is_empty and x.area > 40 and b['h'] > 7; c = sorted((q for q in polys(g.difference(RP.at(g.buffer(1)).buffer(.3, join_style=2)).buffer(-.4, join_style=2).buffer(.4, join_style=2)) if q.area > 14), key=lambda q: -q.area)
            if not c: b['h'] = 0; nh['gone'] += 1; continue
            for i, q in enumerate(c):
                rg = lambda l: [[round(x * 10), round(z * 10)] for x, z in list(Polygon(l).simplify(.08).exterior.coords)[:-1]]; o = rg(q.exterior); hl_ = [rg(l) for l in q.interiors if Polygon(l).area > 6]; more = dict(holes=hl_) if hl_ else {}
                if i: add.append(dict(b, id='%s_%d' % (b['id'], i), o=o, **more))
                else: first = o; fm = more
            if thru:
                for q in polys(g.difference(unary_union(c)).buffer(-.3).buffer(.3, join_style=2)):
                    if q.area > 20: add.append(dict(b, id='%s_o%d' % (b['id'], len(add)), base=4.8, part=1, o=[[round(x * 10), round(z * 10)] for x, z in list(Polygon(q.exterior).simplify(.08).exterior.coords)[:-1]]))
            b['o'] = first; b.pop('holes', None); b.update(fm); nh['through' if thru else 'cut'] += 1
        if 'buildings' in t: t['buildings'] = [b for b in t['buildings'] if b['h']] + add
    open(OUT + '/' + f, 'w').write(json.dumps(T if '' in S else {k: json.dumps(t, separators=(',', ':'), ensure_ascii=False) for k, t in S.items()}, separators=(',', ':'), ensure_ascii=False))
say('houses at the kerb', dict(nh), 'left, with a shop or a model of their own', left)
J0 = json.load(__import__('gzip').open(D + '/roads_src.json.gz')); f1 = lambda v: (lambda r: int(r) if r == int(r) else r)(round(v * 10, 2))
KE_ = {a for e in J0['edges'] for a in e} | {'yp', 'bridge'}; KN_ = {a for n in J0['nodes'] for a in n}            # (roads and nodes that the lines' step cut in two are written too, with the turns that name them)
J0['nodes'] += [{a: v for a, v in n.items() if a in KN_} for n in RJ['nodes'][len(J0['nodes']):]]; J0['edges'] += [{a: v for a, v in e.items() if a in KE_} for e in RJ['edges'][len(J0['edges']):]]
for n, m in zip(J0['nodes'], RJ['nodes']): n['e'] = list(m['e'])
for e, m in zip(J0['edges'], RJ['edges']): e['a'], e['b'] = m['a'], m['b']
J0['restr'] = RJ['restr']
for n, p in zip(J0['nodes'], XY): n['x'], n['z'] = f1(p[0]), f1(p[1])
for k, e in enumerate(J0['edges']):
    s = RJ['edges'][k]; o = E.get(k)
    for a in ('lf', 'lb', 'lw', 'w', 'pl', 'pr', 'cl', 'cr', 'ml', 'mr', 'yp', 'bridge'):
        if a in s: e[a] = s[a]
        else: e.pop(a, None)
    e['p'] = [[f1(x), f1(z)] for x, z in (o['P'] if o else s['P'])]
    if o and k in RJ['ring']: e.pop('pl', None); e.pop('pr', None); e['w'] = round(o['hl'] + o['hr'], 2); e['cl'], e['cr'] = round(o['hl'] - o['LW'] / 2, 2), round(o['hr'] - o['LW'] / 2, 2)      # (a ring: one lane with room beside it, no parking)
    if o and not o['lo'] and o['draw']:
        e['sf'] = 1; e['s0'], e['s1'] = round(o['s0'], 2), round(o['s1'], 2)
        if o['inJ']: e['j'] = 1
        if tpe(o): e['tp'] = tpe(o)
    for a in ('bl', 'pt', 'tl', 'bf', 'bb', 'xf', 'xb'):      # (the public transport lanes; which streets each lane leads to)
        e.pop(a, None)
        if a in ('bf', 'bb', 'xf', 'xb') and o and o.get(a): e[a] = o[a]
    e.pop('tw', None)
    if k in TW: e['tw'] = TW[k]
J0['crossings'] = []                               # (where they are laid, on every street they go over)
for z, q in zip(ZQ, LQ):
    for i in LNT.query(q[0], predicate='intersects'): J0['crossings'].append(dict(e=flat[i]['k'], s=round(flat[i]['q'].project(Point(z[:2])), 1), k='signals' if q[1] else 'marked'))
J0['crossings'].sort(key=lambda c: (c['e'], c['s'])); J0['signs'] = RJ['signs']
for c in J0['signs']: c['s'] = round(c['s'], 1)
assert len(J0['edges']) == len(RJ['edges']) > max(E) and len(J0['nodes']) == len(RJ['nodes']), 'a road is missing from roads.json'
json.dump(J0, open(OUT + '/roads.json.txt', 'w'), ensure_ascii=False, separators=(',', ':')); say('sizes', os.path.getsize(OUT + '/azr.json.txt') >> 10, os.path.getsize(OUT + '/roads.json.txt') >> 10, 'KB')
# ---- the same as tools/test/roads_dump.js takes from the game, straight from here (tools/tlv/roads_check.py raw-roads-dump.json)
r3 = lambda P: [[round(x, 3), round(z, 3)] for x, z in P]; ED = []; nd_ = collections.defaultdict(list)
for e in E.values():
    if e['draw']: nd_[e['a']].append(e); nd_[e['b']].append(e)
rn = lambda n: 0 if len(nd_[n]) < 2 else (.6 if N[n].get('y') and all(e['lo'] and e['type'].startswith('motorway') for e in nd_[n]) else 1 if len(nd_[n]) == 2 else max(e['h'] for e in nd_[n]) + 2)
for e in E.values():
    if not e['draw']: continue
    s0, s1 = (min(rn(e['a']), e['L'] / 2), e['L'] - min(rn(e['b']), e['L'] / 2)) if e['lo'] else (e['s0'], e['s1']); yp = e['src'].get('yp') or [[0, N[e['a']].get('y') or 0], [e['L'], N[e['b']].get('y') or 0]]
    ED.append(dict(k=e['k'], a=e['a'], b=e['b'], P=r3(e['P']), y=[round(float(v), 3) for v in np.interp([min(e['L'], i * 3) for i in range(math.ceil(e['L'] / 3) + 1)], [q[0] for q in yp], [q[1] for q in yp])] if e['lo'] else 0, L=e['L'], s0=s0, s1=s1, hl=e['hl'], hr=e['hr'], sl=e['sl'], sr=e['sr'], lf=e['lf'], lb=e['lb'], lw=e['lw'], LW=e['LW'], sv=1 if e['src'].get('sv1') else 0, type=e['type'], name=e['name'], one=e['one'], lo=e['lo'], tn=1 if e['tn'] else 0, inJ=e['inJ'], az=0, tp=tpe(e), cl=e['cl'], cr=e['cr'], tw=TW.get(e['k'], 0), mp=e['mp'], bf=e['bf'], bb=e['bb'], rd=e['rd'], tag=1 if e['src'].get('tag') else 0, way=e['src'].get('way', 0)))
mk_ = [[(0, 0, 0, 0, 0, 3, 8, 7, 7)[kd], k, (.1, .1, .3, .15, .1, .15, .3, .4, 1)[kd], r3(h.coords)] for kd, k, h in [(5 if m[0] == 10 else m[0], *m[1:]) for m in MK]] + [[2, -1, .3, r3([((q[0] + q[6]) / 2, (q[1] + q[7]) / 2), ((q[2] + q[4]) / 2, (q[3] + q[5]) / 2)])] for q in ZS]
mk_ += [[1, -1, z[6], r3([(z[0] - z[3] * o, z[1] + z[2] * o) for o in (z[4] + .2, z[5] - .2)])] for z in ZQ] + [[4, -1, 1, r3([(a[0] + a[2] * d * a[4], a[1] + a[3] * d * a[4]) for d in (-1.2, 1.2)]), a[5]] for a in AR]
SVD = [[i, round(R.intersection(A_).symmetric_difference(r_).difference(unary_union([rect(z[:2], z[2:4], (z[5] - z[4]) / 2 + 5, z[6] + 9) for z in ZQ if survey.inside(*z[:2])] + [Polygon(g).buffer(3) for g in s['bike']])).area, 1), sum(any(math.dist(z[:2], o_[:2]) < 3 and apart(z[:2], z[2:4], o_) < 1 for z in ZQ for o_ in [survey.crossing(c)]) for c in s['cross']), len(s['cross'])] for i, (s, (A_, r_, *_)) in enumerate(zip(survey.ALL, SVS))]
json.dump(dict(app=APP, ar=AR, sv=SVD, pk=[[m10(a['o'])] + [m10(h) for h in a.get('h', [])] for a in PKR], e=ED, n=[[p[0], p[1], n.get('y') or 0] for p, n in zip(XY, N)], mk=mk_, P=dict(x=[r3(rect((z[0] - z[3] * (z[4] + z[5]) / 2, z[1] + z[2] * (z[4] + z[5]) / 2), (z[2], z[3]), (z[5] - z[4]) / 2, z[6]).exterior.coords[:4]) for z in ZQ], rc=[list(map(float, c[:3])) for c in set(RJ['ring'].values())], jr=[[r3(q.exterior.coords)] + [r3(h.coords) for h in q.interiors] for _, q in Jc], isl=[r3(g.exterior.coords) for g in polys(IP) if Polygon(g.exterior).area < 70], xs=[int(bool(q[1])) for q in LQ], zq=ZQ, jn=JN)), open(D + '/raw-roads-dump.json', 'w'))
