#!/usr/bin/env python3
"""Tel Aviv's towers and its skyline, from raw-tw-*.pkl (tw_fetch.py; Overture, whose heights here are OpenStreetMap's): python tools/tlv/towers.py
Writes city/assets/tlv/sky.json.txt (every other building as a box, for the view from afar; what the tiles no longer draw, 'cut'; the
land's edge), tools/tlv/raw-tw-model.json (each tower's bodies, for blender/make_towers.py) and tools/tlv/towers.json (the table).
Sources and decisions: TOWERS_LOG.md. x east, z south, metres."""
import base64, collections, glob, json, math, os, pickle, sys, zlib
import numpy as np, shapely
from shapely import wkb, STRtree
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); import muni
D = muni.D; C = os.path.join(D, '../../city/assets/tlv'); kx = 111320 * math.cos(math.radians(32.0778)); TALL = 45
geo = lambda b: shapely.transform(wkb.loads(b['geometry']), lambda a: (a - [34.7741, 32.0778]) * [kx, -110574])
osm = lambda b: next((s['record_id'].split('@')[0] for s in b['sources'] if s['dataset'] == 'OpenStreetMap' and s.get('record_id')), None)
nm = lambda b: (b.get('names') or {}).get('primary') or ''
rnd = lambda s: zlib.crc32(s.encode()) / 2 ** 32
# what the data lacks or has too low (x, z near its middle; height, storeys, name): Wikipedia's list of 2025-2026 and others, in TOWERS_LOG.md
FIX = [(831, -841, 194, 54, 'דואו 2'), (842, -894, 194, 54, 'דואו 1'), (2094, 469, 152.5, 37, ''), (1041, 760, 162, 42, ''), (4587, -2029, 175, 42, ''), (4597, -2085, 160, 37, '')]
NAMES = [(1440, -931, 'מגדל כיכר המדינה 1'), (1542, -945, 'מגדל כיכר המדינה 2'), (1519, -1054, 'מגדל כיכר המדינה 3'), (1098, 780, 'לנדמרק B')]; OVER = [(1098, 780, 205, 45)]      # (the second is finished since the survey, by its published height)
B = pickle.load(open(D + '/raw-tw-building.pkl', 'rb')); Q = pickle.load(open(D + '/raw-tw-building_part.pkl', 'rb')); parts = collections.defaultdict(list)
for q in Q: parts[q['building_id']].append(q)
for b in B: b['g'] = geo(b).buffer(0); b['o'] = osm(b) or b['id']; b['c'] = b['g'].representative_point()
H = lambda b: b['height'] or ((b['num_floors'] or 0) * (3.7 if b.get('class') in ('office', 'commercial') else 3.3) + 2 if b['num_floors'] else 0)
# ---- the municipality's survey over it (muni.py): in Tel Aviv itself its measured heights go before the map's
R = muni.load(); mt = STRtree([q['g'] for q in R]); got = set()
for x, z, h, n in OVER: q = min(R, key=lambda q: q['g'].centroid.distance(Point(x, z))); q.update(h=h, k=n, over=1)
chg = collections.Counter()
for b in B:
    g = b['g']; L = [(R[i]['g'].intersection(g).area, i) for i in mt.query(g)]; L = [(a, i) for a, i in L if a > .12 * g.area or a > .5 * R[i]['g'].area and a > 25]; s = sum(a for a, _ in L)
    if s < .35 * g.area: continue
    h0 = H(b); m = sum(a * R[i]['h'] for a, i in L) / s; k = R[max(L)[1]]['k']; tops = [(max(muni.tall(R[i]['raw']), R[i]['h']), i) for a, i in L if .3 < R[i]['g'].area / g.area < 3.4 and (a > .3 * g.area or a > .5 * R[i]['g'].area)]
    if h0 >= 45 and tops:
        t, i = max(tops); r_ = R[i]
        m = t if t > .45 * h0 and not (g.area > 5000 and r_['raw']['dsm_mean'] and r_['raw']['dsm_mean'] < .55 * t) else m
        if m < 10 < h0: continue                                  # (only a hole in the ground when it was surveyed)
    got |= {i for a, i in L if a > .5 * R[i]['g'].area and R[i]['h'] < 1.25 * m}
    if m > 2.5: chg['taller' if m > h0 + 3 and h0 else 'lower' if h0 and m < h0 - 3 else 'new' if not h0 else 'same'] += 1; b['mk'] = m / h0 if h0 else 1; b['height'] = round(m, 1); b['num_floors'] = k or b['num_floors']
for i, q in enumerate(R):                                         # (and the buildings the map lacks)
    if i in got or q['h'] < 3 or q['g'].area < 40: continue
    if q['g'].area > 2500 and q['h'] >= 45 and q['raw']['dsm_mean'] and q['raw']['dsm_mean'] < .6 * q['h']: q['h'] = round(q['raw']['dsm_mean'] * 1.1, 1)
    chg['added'] += 1; B.append(dict(id=q['id'], o=q['id'], g=q['g'], c=q['g'].representative_point(), height=q['h'], num_floors=q['k'], names=dict(primary=q['name']) if q['name'] else None, subtype=None, facade_color=None, min_height=0, has_parts=False, sources=[dict(dataset='municipality')], **{'class': 'apartments'}, r=1))
print('survey', chg)
fixed = {}
for x, z, h, n, name in FIX:
    b = min((b for b in B if b['g'].area > 300), key=lambda b: b['g'].distance(Point(x, z)) + .01 * b['g'].centroid.distance(Point(x, z))); fixed[b['o']] = (h, n, name)
# ---- what the game has: the tiles, the Azrieli model's own, the landmarks
G = {}; GT = {}; AZT = json.load(open(C + '/azt.json.txt')); TI = json.load(open(C + '/index.json.txt'))['tiles']
for f in glob.glob(C + '/t_*.txt'):
    for b in json.load(open(f))['buildings']: G[b['id']] = b
for s in AZT.values():
    for b in json.loads(s)['buildings']: G.setdefault(b['id'], b)
AZ = json.load(open(C + '/az.json.txt')); HOST = set()
for f in ('street_shops', 'city_shops'):
    def ids(o):
        if isinstance(o, dict): [ids(v) for v in o.values()]
        elif isinstance(o, list): [ids(v) for v in o]
        elif isinstance(o, str) and o[:1] in 'wr' and o[1:].isdigit(): HOST.add(o)
    ids(json.load(open(f'{C}/{f}.json.txt')))
LM = json.load(open(C + '/lm.json.txt')); DZ = json.load(open(C + '/dz.json.txt')); DRAWN = set(LM['hide']) | set(DZ.get('hide', [])) | set(AZ['hide'])
mdl = [Polygon(t['o']).buffer(0) for t in AZ['tw'] + AZ['sar']] + [Polygon(v).buffer(0) for k, L in AZ['feet'].items() for v in L if len(v) > 2]; own = shapely.prepared.prep(unary_union(mdl).buffer(.5))
spiral = Point(1734, 216).buffer(40)
gp = [(Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0), b) for b in G.values()]; gt = STRtree([g for g, _ in gp])
def ingame(g):                                    # (the tallest thing the game had there before)
    h = 0
    for i in gt.query(g):
        if gp[i][0].intersection(g).area > .3 * min(g.area, gp[i][0].area): h = max(h, gp[i][1]['h'])
    for t in AZ['tw']:
        if Polygon(t['o']).buffer(0).intersection(g).area > .2 * g.area: h = max(h, t['h'])
    return h
rg = lambda g: [q for q in getattr(g, 'geoms', [g]) if q.geom_type == 'Polygon' and q.area > 1]
r1 = lambda c: [[round(float(x), 2), round(float(z), 2)] for x, z in list(c)[:-1]]
# ---- the towers: their bodies (a building's parts, where they are mapped), each an outline from y0 to y1
T = []; cut = {}; used = set()
for b in B:
    h = H(b); n = b['num_floors']; name = nm(b); P_ = [dict(g=geo(q).buffer(0), y=q['min_height'] or (q['min_floor'] or 0) * 3.4, h=H(q), n=q['num_floors'], o=osm(q)) for q in parts.get(b['id'], [])]
    mk = b.get('mk', 1)
    if .55 < mk < 1.9 and b['o'] not in fixed:
        for q in P_: q['h'] *= mk; q['y'] *= mk
    elif mk != 1: P_ = []
    if b['o'] in fixed: h, n, nn = fixed[b['o']]; name = name or nn
    top = max([h] + [q['h'] for q in P_]) if 'mk' not in b else h
    if top < TALL or b['g'].area < 90 and not P_: continue
    c = b['g'].centroid
    name = next((k for x, z, k in NAMES if math.hypot(c.x - x, c.y - z) < 25), name)
    if not (-4000 < c.x < 7200 and -4700 < c.y < 6200): continue
    bod = [q for q in P_ if q['h'] > q['y'] + .5 and q['g'].area > 3]
    if b['o'] in fixed or not bod or unary_union([q['g'] for q in bod if q['y'] < 8] or [Point(0, 0)]).area < .5 * b['g'].area and h > .9 * top: bod = [dict(g=b['g'], y=b['min_height'] or 0, h=h, n=n, o=b['o'])] + [q for q in bod if q['h'] > h + 1]
    where = 'azrieli' if own.context.intersection(b['g']).area > .35 * b['g'].area or spiral.contains(b['c']) else 'landmark' if b['o'] in DRAWN else 'new' if b['o'] not in G else 'map'
    t = dict(name=name, h=round(top, 1), n=n or 0, x=round(c.x, 1), z=round(c.y, 1), a=round(b['g'].area), kind=b['class'] or b['subtype'] or '', col=b['facade_color'], src='muni' if 'mk' in b or b.get('r') else 'osm', id=b['o'], was=round(ingame(b['g']), 1), where=where, b=[])
    T.append(t); used.add(b['o'])
    if where in ('azrieli', 'landmark'): continue
    for q in bod:
        for g in rg(q['g'].simplify(.25)): t['b'].append([r1(g.exterior.coords), round(q['y'], 1), round(q['h'], 1)])
    t['g'] = b['g']; foot = b['g'].buffer(1)
    for i in gt.query(b['g']):                    # (what the tiles draw there: only the shops' ground floor stays)
        g, e = gp[i]
        if g.intersection(foot).area > .7 * g.area: cut[e['id']] = 7.4 if e['id'] in HOST and not e.get('base') else 0
# (the map has some towers twice, once with parts and once whole: the lower or smaller copy goes, its name stays)
L = sorted([t for t in T if t['b']], key=lambda t: (-t['h'], -len(t['b']))); tr = STRtree([t['g'] for t in L]); gone = set()
for i, t in enumerate(L):
    if i in gone: continue
    for j in tr.query(t['g']):
        u = L[j]
        if j <= i or j in gone or t['g'].intersection(u['g']).area < .6 * min(t['a'], u['a']): continue
        if t['a'] > .6 * u['a'] or u['h'] > .8 * t['h'] and u['a'] < t['a'] * 3: gone.add(j); t['name'] = t['name'] or u['name']; t['kind'] = t['kind'] or u['kind']; t['n'] = t['n'] or u['n']
        elif u['a'] > 3500 and u['h'] > 60: u['h'] = 21.8; u['b'] = [[b_[0], 0, 21.8] for b_ in u['b'][:1]]      # (a podium with its towers' height)
gone = {L[j]['id'] for j in gone}; T = [t for t in T if t['id'] not in gone and t['h'] >= TALL]
for t in T:                                       # (a part mapped only from some height up, with nothing under it: down to the ground)
    P_ = [(Polygon(o).buffer(0), o, y0, y1) for o, y0, y1 in t['b']]
    for i, (g, o, y0, y1) in enumerate(P_):
        if y0 > 8 and unary_union([q for q, _, a, b in P_ if a < y0 - 1 and b > y0 - 2] or [Point(0, 0)]).intersection(g).area < .5 * g.area: t['b'][i][1] = 0
for t in T: t.pop('g', None)
print('twice', len(gone)); print('towers', len(T), collections.Counter(t['where'] for t in T), 'cut', len(cut), 'shop hosts', sum(v > 0 for v in cut.values()))
json.dump(dict(cut=cut, t=[t for t in T if t['b']]), open(D + '/raw-tw-model.json', 'w'), ensure_ascii=False)
json.dump([{k: v for k, v in t.items() if k != 'b'} for t in sorted(T, key=lambda t: -t['h'])], open(D + '/towers.json', 'w'), ensure_ascii=False, indent=0)
# ---- all the rest as boxes: middle, sides, turn, height; the tile that draws it when near (255: none)
tl = {(t['i'], t['j']): k for k, t in enumerate(TI)}; X = []
def guess(b):                                     # (no data: like build.mjs's)
    a, r, j, k = b['g'].area, rnd(b['o'] + 's'), rnd(b['o'] + 'j'), b['class']
    if k in ('detached', 'house', 'garage', 'shed', 'kindergarten', 'retail', 'roof', 'service', 'industrial', 'warehouse', 'synagogue', 'greenhouse'): return 4 + 4 * r
    return 3.5 if a < 60 else 7 + 3 * r if a < 130 else (22 + 6 * j if r < .1 else 10 + 4 * j) if a < 300 else (20 + 9 * j if r < .3 else 10 + 6 * j) if a < 550 else (20 + 9 * j if r < .5 else 11 + 6 * j) if a < 1500 else 9 + 8 * r
def box(g, h, k):
    q = g.minimum_rotated_rectangle
    if q.geom_type != 'Polygon': return
    c = list(q.exterior.coords); a, b = math.dist(c[0], c[1]), math.dist(c[1], c[2]); f = min(1, g.area / max(1, a * b)) ** .5; m = q.centroid
    X.append((h * math.sqrt(a * b) * (1.5 if k < 255 else 1), m.x, m.y, a * f, b * f, math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]), h, k))
for i, e in G.items():
    if i in DRAWN or i in cut and cut[i] == 0 or e.get('roofOnly'): continue
    g = Polygon([(x / 10, z / 10) for x, z in e['o']]).buffer(0)
    if g.is_empty or g.area < 40: continue
    c = g.centroid; box(g, cut.get(i) or e['h'], tl.get((math.floor(c.x / 250), math.floor(c.y / 250)), 255))
game = shapely.prepared.prep(unary_union([Polygon([(t['i'] * 250, t['j'] * 250), (t['i'] * 250 + 250, t['j'] * 250), (t['i'] * 250 + 250, t['j'] * 250 + 250), (t['i'] * 250, t['j'] * 250 + 250)]) for t in TI if t['n'] > 3]))
nin = len(X)
site = unary_union([Polygon(v) for k, L in AZ['feet'].items() if k in ('עזריאלי משולש', 'עזריאלי עגול', 'מרכז עזריאלי', 'עזריאלי מרובע') for v in L if len(v) > 2]).convex_hull      # (Azrieli's block is a model of its own, to its last corner)
for b in B:
    c = b['c']; g = b['g']
    if b['o'] in used or b['o'] in G or b.get('r') and len(gt.query(g)) and sum(gp[i][0].intersection(g).area for i in gt.query(g)) > .2 * g.area or b['o'] in DRAWN or game.contains(c) or own.contains(c) or site.intersection(g).area > .5 * g.area or not (-4000 < c.x < 6200 and -4300 < c.y < 5600): continue
    far = max(-1200 - c.x, c.x - 2600, -1500 - c.y, c.y - 1750, 0); h = H(b) or guess(b)
    if g.area < (70 if far < 900 else 160 if far < 2000 else 330) and h < 20: continue
    box(g, h, 255)
# (a box is only a house's rough outline: the solid ones, in no tile, never stand on a road or over the Ayalon's trench)
RD = [__import__('shapely').geometry.LineString([(x / 10, z / 10) for x, z in e['p']]).buffer((e['lf'] + e['lb']) * (e.get('lw') or 3.2) / 2 + .5, cap_style=2) for e in json.load(open(C + '/roads.json.txt'))['edges'] if len(e['p']) > 1 and not e.get('tunnel')]; AZ_ = json.load(open(C + '/az.json.txt')); RD += [__import__('shapely').geometry.Polygon(AZ_['trench'][0], AZ_['trench'][1:]).buffer(0)]; RT_ = __import__('shapely').STRtree(RD); n0 = len(X)
def clear(q):
    if q[7] < 255: return True
    c, s_ = math.cos(q[5]), math.sin(q[5]); g = __import__('shapely').geometry.Polygon([(q[1] + a * c - b * s_, q[2] + a * s_ + b * c) for a, b in ((-q[3] / 2, -q[4] / 2), (q[3] / 2, -q[4] / 2), (q[3] / 2, q[4] / 2), (-q[3] / 2, q[4] / 2))])
    return not any(RD[i].intersection(g).area > 4 for i in RT_.query(g))
X = [q for q in X if clear(q)]; print('boxes that stood on a road, taken out', n0 - len(X))
X.sort(key=lambda q: -q[0]); print('boxes', nin, 'in the map,', len(X), 'all')
a = np.zeros((len(X), 7), np.int16)
for i, (_, x, z, w, d, t, h, k) in enumerate(X): a[i] = [round(x * 4), round(z * 4), round(w * 10), round(d * 10), round(t * 5000), round(h * 10), k]
# ---- the land's edge along the sea, north to south (the westernmost houses, less a beach)
E = []
for z in range(-4700, 6300, 250):
    L = sorted(b['c'].x for b in B if abs(b['c'].y - z) < 220)
    if len(L) > 5: E.append([round(L[2] - 90), z])
json.dump(dict(attribution='© OpenStreetMap contributors (ODbL), Overture Maps', n=len(X), box=base64.b64encode(a.tobytes()).decode(), coast=E), open(C + '/sky.json.txt', 'w'), separators=(',', ':'), ensure_ascii=False)
print('sky.json', os.path.getsize(C + '/sky.json.txt'), 'coast', E[::6])
