"""The surface of the streets round Azrieli as one drawing: the asphalt of the junctions, the pavements, the kerbs, the traffic
islands and the dropped kerbs at the crossings, computed as shapes (no teeth, holes or overlaps where streets meet).
In: the game's own streets as it lays them out (raw-az-game.json, written by tools/test/az_dump.js: every edge's line, half-widths and
crossings), az.json.txt (the trench, the underpasses). Out: city/assets/tlv/azr.json.txt, drawn by azSurf() in city/index.html.
Run: python with shapely 2.1+ (tools/tlv/azrieli.py's own)."""
import base64, json, math, os, struct, sys, time
t0 = time.time()
from shapely import STRtree, prepare, constrained_delaunay_triangles
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union, linemerge
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '../../city/assets/tlv')
G = json.load(open(os.path.join(D, 'raw-az-game.json'))); AZ = json.load(open(OUT + '/az.json.txt'))
Z0 = box(1080, -950, 2600, 1720); polys = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and not q.is_empty]
E = {e['k']: e for e in G['e']}; MAIN = ('primary', 'secondary'); SW_R = 5
for e in E.values(): e['q'] = LineString([p[:2] for p in e['P']]); e['h'] = max(e['hl'], e['hr'])
def ext(q, a, b):                                  # (the line carried on straight, a at its start and b at its end)
    c = list(q.coords); u = lambda p, r, d: (p[0] + (p[0] - r[0]) * d / (math.dist(p, r) or 1), p[1] + (p[1] - r[1]) * d / (math.dist(p, r) or 1))
    return LineString([u(c[0], c[1], a)] * (a > 0) + c + [u(c[-1], c[-2], b)] * (b > 0))
def side(q, sg, w): return q.buffer(sg * w, cap_style=2, join_style=1, single_sided=True) if w > .01 else Polygon()       # (sg +1: the game's right)
def band(e, q=None, g=0): q = q or e['q']; return unary_union([side(q, 1, e['hr'] + g), side(q, -1, e['hl'] + g), q.buffer(.02, cap_style=2)]).buffer(.01)
flat = [e for e in E.values() if e['az'] and not e['lo']]; old = [e for e in E.values() if not e['az'] and not e['lo']]; low = [e for e in E.values() if e['lo']]
legs = {}
for e in E.values():
    if e['a'] == e['b']: continue
    for n in (e['a'], e['b']): legs.setdefault(n, []).append(e)
BA = {e['k']: band(e) for e in flat}; OLD = unary_union([band(e) for e in old] + [Polygon(j).buffer(0) for j in G['j'] if len(j) > 2])
fills = []
for e in low:                                      # (a ramp's first metres, level with the street)
    for at in ('a', 'b'):
        if G['y'].get(str(e[at]), 0) == 0: fills.append(band(e, substring(e['q'], 0, e['s0']) if at == 'a' else substring(e['q'], e['s1'], e['q'].length)))
def side_pt(q, s, o): a, b = q.interpolate(max(0, s - .3)), q.interpolate(min(q.length, s + .3)); l = math.dist((a.x, a.y), (b.x, b.y)) or 1; p = q.interpolate(s); return (p.x - (b.y - a.y) / l * o, p.y + (b.x - a.x) / l * o)
def out(e, n): return (lambda q, a: (q if a else LineString(list(q.coords)[::-1]), e['hr'] if a else e['hl'], e['hl'] if a else e['hr']))(e['q'], e['a'] == n)
tap = 0
for n, L in legs.items():                          # (where a street gets wider: its side runs out over some metres)
    F = [e for e in L if not e['lo'] and e['az']]
    for i, A in enumerate(F):
        for B in F[i + 1:]:
            (qa, ar, al), (qb, br, bl) = out(A, n), out(B, n); ua = side_pt(qa, 0, 0), qa.interpolate(min(4, qa.length)); ub = qb.interpolate(min(4, qb.length)); o_ = Point(G['n'][str(n)])
            v, w = (ua[1].x - o_.x, ua[1].y - o_.y), (ub.x - o_.x, ub.y - o_.y); c = (v[0] * w[0] + v[1] * w[1]) / ((math.hypot(*v) * math.hypot(*w)) or 1)
            if c > -.93: continue
            for wa, wb, sa, sb in ((ar, bl, 1, -1), (al, br, -1, 1)):
                if abs(wa - wb) < .3: continue
                q, nar, wide, sg = (qa, wa, wb, sa) if wa < wb else (qb, wb, wa, sb); ln_ = min(q.length * .9, 9 * (wide - nar)); k_ = 8; tap += 1
                fills.append(Polygon([side_pt(q, 0, sg * (nar - .1))] + [side_pt(q, 0, sg * wide)] + [side_pt(q, ln_ * t / k_, sg * (nar + (wide - nar) * (1 - (3 * (t / k_) ** 2 - 2 * (t / k_) ** 3)))) for t in range(1, k_ + 1)] + [side_pt(q, ln_ * t / k_, sg * (nar - .1)) for t in range(k_, 0, -1)]).buffer(0))
for n, L in legs.items():
    F = [e for e in L if not e['lo']]
    if len(F) < 2 or not any(e['az'] for e in F): continue
    p = Point(G['n'][str(n)]); mh = max(e['h'] for e in F); r = 6 if any(e['type'] in MAIN or e['type'] == 'tertiary' for e in F) else 4
    u = unary_union([band(e) for e in F]).intersection(p.buffer(mh + 26)); fills.append(u.buffer(r, join_style=1).buffer(-r, join_style=1).intersection(p.buffer(mh + r + 3)))
PG = lambda a: Polygon(a[0], a[1:]).buffer(0); LOT = unary_union([PG(a) for a in AZ.get('lot2', [])]); DRV = unary_union([PG(a) for a in AZ.get('drv', [])])
R0_ = unary_union(list(BA.values()) + fills)
DV = DRV.difference(R0_.buffer(-.5)); DV = unary_union([DV, unary_union([DRV, R0_]).buffer(3.5, join_style=1).buffer(-3.5, join_style=1).intersection(DRV.buffer(3.6)).difference(R0_)]) if not DRV.is_empty else DV      # (the ways into the car parks, their mouths rounded)
R = unary_union([R0_, DV, LOT]).buffer(.35, join_style=1).buffer(-.35, join_style=1)
def holes(R):                                      # (slivers between lanes: asphalt; the rest are islands or blocks)
    out = []
    for g in polys(R): out.append(Polygon(g.exterior, [h for h in g.interiors if not (Polygon(h).area < 6 or Polygon(h).buffer(-.55).is_empty)]))
    return unary_union(out)
RO = [Polygon(h) for g in polys(unary_union(list(BA.values())).buffer(.3).buffer(-.3)) for h in g.interiors]     # (a roundabout's middle stays)
RO = [h.buffer(-.8, join_style=1).buffer(.8, join_style=1) for h in RO if 12 < h.area < 1500 and h.area > .6 * h.length ** 2 / 12.57 and len([1 for n, L in legs.items() if Point(G['n'][str(n)]).distance(h) < 9]) >= 2]
R = holes(R.difference(unary_union(RO))).buffer(-.6, join_style=1).buffer(.6, join_style=1).simplify(.04); ALL = unary_union([R, OLD]); opened = unary_union([Polygon(c) for c in AZ['cut']] + [Polygon(AZ['trench'][0], AZ['trench'][1:])]).difference(unary_union([Polygon(d).buffer(.3) for d in AZ['deck']]))
dk = unary_union([Polygon(d) for d in AZ['deck']])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the islands')
# ---- the islands: the holes between carriageways
RB = R.buffer(1); prepare(RB); prepare(opened); et0 = STRtree([e['q'] for e in flat]); midJ = []; isl = []; cand = [Polygon(h) for g in polys(ALL) for h in g.interiors]; bld = STRtree([Point(b) for b in G['b']]) if G.get('b') else None
for h in cand:
    if not RB.intersects(h): continue
    # (the square in the middle of a junction of two dual carriageways: asphalt)
    if h.area < 300 and h.area > .62 * h.length ** 2 / 12.57 and not any(h.intersection(o).area > .5 * h.area for o in RO) and sum(Point(G['n'][str(n)]).distance(h) < 16 for n, L in legs.items() if len(L) > 2) > 3: midJ.append(h.buffer(.05)); continue
    thin = h.buffer(-6.5).is_empty or h.area < 450
    if thin and h.area < 6000 and h.intersection(opened).area < .2 * h.area and not (bld is not None and len(bld.query(h, predicate='contains'))): isl.append(h.buffer(-.02))
isl = unary_union(isl).difference(opened) if isl else Polygon()
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the pavements')
# ---- the pavements
if midJ: R = unary_union([R] + midJ); ALL = unary_union([ALL] + midJ)
SB = []
for e in flat:
    q = ext(e['q'], 7 if len(legs[e['a']]) > 1 else 0, 7 if len(legs[e['b']]) > 1 else 0)
    for sg, s in ((1, e['sr']), (-1, e['sl'])):
        if s > .5: SB.append(side(q, sg, (e['hr'] if sg > 0 else e['hl']) + s))
SB.append(unary_union([LOT, DRV]).buffer(1.5, join_style=1))                                # (a path round each car park)
W = unary_union(SB).difference(unary_union([ALL, isl.buffer(.01), opened]))
W = W.buffer(1.2, join_style=1).buffer(-1.2, join_style=1).difference(unary_union([ALL, isl.buffer(.01), opened])).buffer(-.45, join_style=1).buffer(.45, join_style=1).intersection(Z0)
W = unary_union([g for g in polys(W.simplify(.04).difference(ALL)) if g.area > 4])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the crossings')
# ---- the crossings: a flush passage through an island, a dropped kerb on each side
XR = {}; XI = {}; passg = []; ramps = []; rampcut = []; AP = []
for i in range(8, 22):                             # (in squares, for speed)
    c_ = ALL.intersection(box(i * 125, -960, i * 125 + 125, 1730)); AP += [q for j in range(-8, 14) for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125)))]
AT = STRtree(AP); prepare(isl); prepare(W)
def ray(p, d, mx=30):                              # (from a point on the asphalt out to its edge)
    l = LineString([p, (p[0] + d[0] * mx, p[1] + d[1] * mx)]); x = l.intersection(unary_union([AP[i] for i in AT.query(l)]))
    x = min(getattr(x, 'geoms', [x]), key=lambda g: g.distance(Point(p))) if not x.is_empty else None
    return x.length if x is not None and x.distance(Point(p)) < .05 else None
for x in G['x']:
    e = E.get(x['e'])
    if not e or e['lo'] or not e['az']: continue
    a, b = e['q'].interpolate(x['s0']), e['q'].interpolate(x['s1']); u = ((b.x - a.x) / x['W'], (b.y - a.y) / x['W'])
    for sg in (1, -1):
        d = (-u[1] * sg, u[0] * sg); T = []
        for p, k in ((a, .2), (b, -.2)):
            o = (p.x + u[0] * k, p.y + u[1] * k); l = ray(o, d)
            if l is None: T = None; break
            T.append((o, l))
        if not T: continue
        hh = e['hr'] if sg > 0 else e['hl']; XR.setdefault('%d|%d' % (x['e'], round(x['s0'] * 10)), {})[sg] = [(o, l if l < hh + 4.5 else hh + .1) for o, l in T]
        pt = lambda i, m: (T[i][0][0] + d[0] * (T[i][1] + m), T[i][0][1] + d[1] * (T[i][1] + m)); mid = ((pt(0, .6)[0] + pt(1, .6)[0]) / 2, (pt(0, .6)[1] + pt(1, .6)[1]) / 2)
        XI['%d|%d|%d' % (x['e'], round(x['s0'] * 10), sg)] = isl.contains(Point(mid))
        if isl.contains(Point(mid)):
            strip = Polygon([pt(0, -1.5), pt(1, -1.5), pt(1, 40), pt(0, 40)]).intersection(isl); strip = [g for g in polys(strip) if g.distance(Point(mid)) < .1]
            if strip and strip[0].length < 90: passg.append(strip[0])
        elif W.contains(Point(mid)) and abs(T[0][1] - T[1][1]) < 3.4:
            D1 = 1.15 if W.contains(Point((pt(0, 1.6)[0] + pt(1, 1.6)[0]) / 2, (pt(0, 1.6)[1] + pt(1, 1.6)[1]) / 2)) else .7
            ramps.append([pt(0, 0), pt(1, 0), pt(1, D1), pt(0, D1)]); rampcut.append(Polygon([pt(0, -.4), pt(1, -.4), pt(1, D1), pt(0, D1)]))
PS = unary_union(passg); I = isl.difference(PS).buffer(-.25, join_style=1).buffer(.25, join_style=1); W = W.difference(unary_union(rampcut))
I = unary_union([g for g in polys(I) if g.area > 1.2]); rest = isl.difference(I).difference(PS)      # (an island's crumbs: asphalt)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'grass')
# ---- grass on the wide islands (paved by a crossing, on a bridge and where narrow), a kerb stone round it
grass = []
for g in polys(I):
    if g.intersection(dk.buffer(1)).area > .15 * g.area or g.buffer(-1.05).is_empty: continue
    q = g.buffer(-.3).difference(PS.buffer(1.6)).buffer(-.5, join_style=1).buffer(.5, join_style=1); grass += [a for a in polys(q) if a.area > 5]
GR = unary_union(grass); IP = I.difference(GR)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the kerbs')
# ---- the kerbs, each a line with the pavement on its right: 'k' plain stone, 'rw' red-white
jn = [Point(G['n'][str(n)]) for n, L in legs.items() if len([e for e in L if not e['lo']]) >= 3]; jt = STRtree(jn); et = STRtree([e['q'] for e in flat]); kerb = []
face = unary_union([ALL, PS, rest]).buffer(.07); inI = I.buffer(.05); LK = LOT.buffer(1); prepare(LK); prepare(face); prepare(inI)
for g in polys(W) + polys(I):
    for rg, hole in [(g.exterior, False)] + [(h, True) for h in g.interiors]:
        c = list(rg.coords); ccw = rg.is_ccw
        if ccw != hole: c = c[::-1]                # (clockwise outside, the other way round a hole: the inside on one hand)
        ln = LineString(c).segmentize(6).coords; run = None; kd = None
        for p, q in zip(ln, ln[1:]):
            m = Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); on = face.contains(m)
            e = flat[et.nearest(m)] if on else None; island = inI.contains(m)
            k = None if not on else 'k' if island or LK.contains(m) or e['type'] in MAIN or 'קפלן' in (e['name'] or '') or 'מוזס' in (e['name'] or '') else 'rw' if e['type'] == 'tertiary' or jn[jt.nearest(m)].distance(m) < 17 else 'k'
            if k != kd:
                if run and kd: kerb.append([kd, run])
                run = [p]; kd = k
            if k: run.append(q)
        if run and kd and len(run) > 1: kerb.append([kd, run])
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'the asphalt')
# ---- the asphalt that no street's own band covers
gb = unary_union([band(e, substring(e['q'], e['s0'], e['s1']), -.2) for e in flat if not e['inJ'] and e['s1'] - e['s0'] > .1])
J = unary_union([R, rest.buffer(.03)]).difference(gb).difference(unary_union([W, I]).buffer(-.05)); J = J.buffer(-.004).buffer(.004)
if '-v' in sys.argv: print(round(time.time() - t0, 1), 'out')
# ---- out, cut in squares of 125 m
r2 = lambda v: round(v, 2); ring = lambda c: [[r2(x), r2(y)] for x, y in list(c.coords)[:-1]]
def tiles(g):
    o = []
    for i in range(8, 21):
        c_ = g.intersection(box(i * 125, -960, i * 125 + 125, 1730))
        for j in range(-8, 14):
            T = []
            for q in polys(c_.intersection(box(i * 125, j * 125, i * 125 + 125, j * 125 + 125))):
                q = q.simplify(.015)
                if q.area > .05: T += [t.exterior.coords[:3] for t in constrained_delaunay_triangles(q).geoms]
            if not T: continue
            cx, cz = i * 125 + 62, j * 125 + 62; V = {}; X = []
            for t in T:
                k = [V.setdefault((round((x - cx) * 100), round((y - cz) * 100)), len(V)) for x, y in t]
                if len(set(k)) == 3: X += k
            b64 = lambda f, l: base64.b64encode(struct.pack('<%d%s' % (len(l), f), *l)).decode()
            o.append([cx, cz, b64('h', [v for p in V for v in p]), b64('H', X)])
    return o
# ---- each crossing's reach from kerb to kerb, and its stop lines' (offsets from the street's line, right positive)
XO = {}
for x in G['x']:
    k = '%d|%d' % (x['e'], round(x['s0'] * 10)); T = XR.get(k)
    if not T or 1 not in T or -1 not in T: continue
    e = E[x['e']]; f = lambda sg: (sum(l for _, l in T[sg]) / 2 if XI.get(k + '|%d' % sg) else max(l for _, l in T[sg])); o = [round(-f(-1), 2), round(f(1), 2)]
    for S in (x['s0'] - 1.75, x['s1'] + 1.75):
        q = None
        if 0 < S < e['q'].length:
            a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S, 1); d = (b[0] - a[0], b[1] - a[1]); l1, l2 = ray(a, d), ray(a, (-d[0], -d[1])); q = (min(l1, e['hr'] + 3), min(l2, e['hl'] + 3)) if l1 and l2 else None
        o += [round(-q[1], 2), round(q[0], 2)] if q else [0, 0]
    XO[k] = o
# ---- the palms along the grass islands: on the middle, every 9 m
palm = []; prepare(GR)
for e in sorted(flat, key=lambda e: e['k']):
    if e['inJ']: continue
    S = e['s0'] + 4
    while S < e['s1'] - 3:
        for sg in (1, -1):
            a, b = side_pt(e['q'], S, 0), side_pt(e['q'], S, sg); l = LineString([a, (a[0] + (b[0] - a[0]) * 30, a[1] + (b[1] - a[1]) * 30)]); h_ = l.intersection(GR)
            if h_.is_empty: continue
            g_ = min(getattr(h_, 'geoms', [h_]), key=lambda g: g.distance(Point(a)))
            if g_.length < 1 or g_.distance(Point(a)) > (e['hr'] if sg > 0 else e['hl']) + 4: continue
            m = g_.interpolate(.5, normalized=True)
            if GR.contains(m.buffer(.45)) and all(math.dist(p, (m.x, m.y)) > 8 for p in palm): palm.append((round(m.x, 1), round(m.y, 1)))
        S += 9
print('tapers', tap, 'palms', len(palm), 'reach', len(XO), 'mid squares', len(midJ))
O = dict(attribution='© OpenStreetMap contributors (ODbL)', road=tiles(J), walk=tiles(W), isw=tiles(IP), xo=XO, palm=palm, grass=tiles(GR), flush=tiles(PS), kerb=[[k, (lambda c: [round(v * 100) for v in c[0]] + [round(b * 100) - round(a * 100) for p, q in zip(c, c[1:]) for a, b in zip(p, q)])(list(LineString(c).simplify(.012).coords))] for k, c in kerb if len(c) > 1],
         ramp=[[r2(v) for p in q for v in p] for q in ramps], isl=[ring(g.exterior) for g in polys(GR)])
json.dump(O, open(OUT + '/azr.json.txt', 'w'), ensure_ascii=False, separators=(',', ':'))
print(round(time.time() - t0), {k: len(v) for k, v in O.items() if k != 'attribution'}, 'islands', len(polys(I)), 'asphalt', round(R.area), 'pavement', round(W.area), 'size', os.path.getsize(OUT + '/azr.json.txt'))
if len(sys.argv) > 5:                              # (a picture of it, x0 z0 x1 z1 out.png)
    from PIL import Image, ImageDraw
    x0, z0, x1, z1 = map(float, sys.argv[1:5]); s = 1500 / (x1 - x0); im = Image.new('RGB', (1500, int((z1 - z0) * s)), (170, 160, 140)); d = ImageDraw.Draw(im); f = lambda c: [((x - x0) * s, (y - z0) * s) for x, y in c]
    for g_, col in ((opened, (60, 70, 90)), (OLD, (95, 95, 100)), (R, (50, 50, 52)), (W, (205, 200, 190)), (I, (225, 215, 180)), (GR, (90, 140, 60)), (PS, (150, 150, 200))):
        for q in polys(g_):
            t = Image.new('1', im.size); td = ImageDraw.Draw(t); td.polygon(f(q.exterior.coords), 1); [td.polygon(f(h.coords), 0) for h in q.interiors]; im.paste(col, (0, 0), t)
    for q in ramps: d.polygon(f(q), (240, 120, 200))
    for k, c in kerb: d.line(f(c), (220, 30, 30) if k == 'rw' else (250, 250, 250), 2)
    im.save(sys.argv[5])
