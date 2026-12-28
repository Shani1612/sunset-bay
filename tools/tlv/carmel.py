#!/usr/bin/env python3
"""The Carmel Market's plan -> city/assets/tlv/carmel.json.txt: python3 tools/tlv/carmel.py [REPORT.json]   (needs shapely and numpy)
Where everything stands along HaCarmel Street and the lanes off it. The street's line and the houses are OpenStreetMap's (the game's own tiles); how many stalls and
which trades stand along each 25 m, on which side, are the municipality's registers of businesses (tools/tlv/carmel_reg.json: counts by kind only, no names or holders);
the order of the trades between them follows the photographs (CARMEL_LOG.md). Places are in decimetres, turns in hundredths."""
import collections, hashlib, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); T = os.path.join(R, 'city', 'assets', 'tlv')
rj = lambda n: json.load(open(os.path.join(T, n + '.json.txt')))
h = lambda *a: int(hashlib.md5(repr(a).encode()).hexdigest()[:8], 16) / 0xffffffff
road = rj('roads'); walk = {}
for w in road['walk']:
    if w.get('name'): walk.setdefault(w['name'], []).append([(x / 10, z / 10) for x, z in w['p']])
P = [p for p in walk['הכרמל'][0]]; ax = LineString(P); L = 435.0
B = {}
for i in (-4, -3, -2, -1):
    for j in (3, 4, 5):
        try: t = rj(f't_{i}_{j}')
        except FileNotFoundError: continue
        for b in t['buildings']:
            p = Polygon([(x / 10, z / 10) for x, z in b['o']]).buffer(0)
            if p.distance(ax) < 60 and not b.get('roofOnly') and b.get('base', 0) < 1: B[b['id']] = (b, p)
ids = list(B); tree = STRtree([B[i][1] for i in ids]); REG = json.load(open(os.path.join(R, 'tools', 'tlv', 'carmel_reg.json')))
def near(g, d=0): return [ids[k] for k in tree.query(g.buffer(d) if d else g)]
def inside(x, z, m=0): p = Point(x, z); return any(B[i][1].distance(p) < m if m else B[i][1].contains(p) for i in near(p, m + .01))
def at(l, s):
    a, b, c = l.interpolate(max(0, s - 1.5)), l.interpolate(min(l.length, s + 1.5)), l.interpolate(s); d = math.hypot(b.x - a.x, b.y - a.y) or 1; return c.x, c.y, (b.x - a.x) / d, (b.y - a.y) / d
def ray(l, s, sg, far=14):
    x, z, ux, uz = at(l, s); r = LineString([(x, z), (x - uz * sg * far, z + ux * sg * far)]); best = (far, None)
    for i in near(r):
        q = r.intersection(B[i][1])
        if not q.is_empty: d = Point(x, z).distance(q); best = min(best, (d, i), key=lambda t: t[0])
    return best
S = np.arange(0, L, .5); LR = {sg: [ray(ax, s, sg) for s in S] for sg in (-1, 1)}
# the houses' line on each side; where there is none (a lane's mouth, a square) what stands before and after is carried across
def line(sg):
    d = np.array([q[0] for q in LR[sg]]); ok = d < 8.2; ok &= S > 10; i = np.where(ok)[0]; v = np.interp(np.arange(len(S)), i, d[i]); return v, ok
OUT = dict(note='The Carmel Market (tools/tlv/carmel.py). Street and houses: (c) OpenStreetMap contributors (ODbL); counts of stalls and trades: Tel Aviv-Yafo municipality, open data',
           stall=[], front=[], over=[], wire=[], prop=[], bulb=[], mid=[], lane=[], old=[], shop=[], sign=[])
dm = lambda v: int(round(v * 10)); hu = lambda v: int(round(v * 100))
wl, okl = line(-1); wr, okr = line(1); W = 2.4; DP = 2.35
c0 = np.convolve(np.pad((wr - wl) / 2, 8, 'edge'), np.ones(17) / 17, 'valid'); hw = np.convolve(np.pad((wr + wl) / 2, 8, 'edge'), np.ones(17) / 17, 'valid')
# ---- the trades. For each 25 m, a side's list: what the registers have there beside "stall for selling goods"
AREA = [      # (from, to: the stalls' trades, most frequent first; from the photographs of that part)
    (0, 75, 'cloth hats souv juice cloth bags socks nuts scarf sungl cloth shoes candy phone dress toys'),
    (75, 150, 'cloth dress jeans bags shoes socks house nuts juice scarf hats phone souv soap spice toys candy plast'),
    (150, 225, 'spice nuts olives halva veg fruit bread house dried cheese fish candy greens cloth sweets citrus juice flowers'),
    (225, 300, 'fruit veg greens citrus spice olives bread berry cheese nuts dried roots fish house trop candy pulse flowers'),
    (300, 380, 'veg fruit greens citrus roots berry trop fish meat olives cabb pepper melon bread pulse chick spice'),
    (380, 436, 'fruit veg roots greens meat cabb chick citrus trop olives spice melon')]
FR = {'דגים': ['meat', 'fish'], 'ביגוד': ['cloth', 'dress', 'jeans'], 'נעליים': ['shoes'], 'מזון': ['deli', 'spice'], 'מכולת': ['groc'], 'מאפה': ['bread'], 'פירות': ['veg', 'fruit'], 'כל בו': ['house', 'plast'], 'קפה': ['cafe'], 'מזנונים': ['cafe'], 'מיצים': ['juice'],
      'טלפונים': ['phone'], 'עישון': ['souv'], 'תיקים': ['bags'], 'קוסמטיקה': ['soap'], 'משקאות': ['groc'], 'סופר': ['groc'], 'קמעוני': ['house', 'souv', 'candy'], 'צעצועים': ['toys'], 'בניין': ['house'], 'סגורה': ['shut'], 'יופי': ['shut'], 'משרדים': ['shut'], 'מחסנים': ['shut']}
GRP = [set('cloth dress jeans socks hats bags shoes scarf'.split()), set('veg fruit greens citrus roots berry trop cabb pepper melon'.split())]
used = collections.deque(maxlen=5)
def pick(s, sd, k):
    A = next(a[2] for a in AREA if a[0] <= s < a[1]).split(); q = [(i * .55 + 7 * h(s, sd, k, a) + 9 * (a in used), a) for i, a in enumerate(A)]; a = min(q)[1]; used.append(a); return a
# ---- the shops one walks into: the types the game has (blender/make_street_shops.py), in a house deep enough
TY = {'cloth': 111, 'shoes': 112, 'bread': 104, 'groc': 108, 'cafe': 103, 'juice': 102}; NM = {111: ['בגדי השוק', 'בגדים מהמפעל', 'חולצות וגלביות', 'בגדי הכרם'], 112: ['נעלי השוק', 'סנדלים ונעליים', 'נעלי הסמטה'], 104: ['מאפיית השוק', 'לחמי הכרם', 'פיתות חמות'], 108: ['מכולת השוק', 'מעדני הכרם', 'שימורים ומשקאות', 'מכולת הסמטה'], 103: ['פלאפל בשוק', 'חומוס וטחינה', 'פלאפל בסמטה'], 102: ['מיצים בשוק', 'רימונים ותפוזים', 'מיץ טבעי']}; nm = collections.Counter()
def room(x, z, ux, uz, sg, hid):       # (does the whole room, 6.5 by 8 m, fit behind the wall here; out: the way out of the wall)
    ox, oz = uz * sg, -ux * sg; p = B[hid][1]; loc = lambda u, v: (x + ux * u - ox * v, z + uz * u - oz * v)
    return B[hid][0]['h'] > 6.2 and all(p.contains(Point(*loc(u, v))) and p.exterior.distance(Point(*loc(u, v))) > .1 for u in (-3.5, -1.7, 0, 1.7, 3.5) for v in (.3, 4, 8.3))
def wallat(l, s, sg):       # (the wall's own line where the ray meets it)
    d, i = ray(l, s, sg)
    if not i: return None
    x, z, ux, uz = at(l, s); X, Z = x - uz * sg * d, z + ux * sg * d; Q = list(B[i][1].exterior.coords); best = None
    for a, b in zip(Q, Q[1:]):
        g = LineString([a, b]); e = g.distance(Point(X, Z)); 
        if g.length > .5 and (best is None or e < best[0]): best = (e, a, b, g)
    a, b = best[1], best[2]; n = best[3].length; vx, vz = (b[0] - a[0]) / n, (b[1] - a[1]) / n
    if vx * ux + vz * uz < 0: vx, vz = -vx, -vz
    if vx * ux + vz * uz < .93: return None
    t = best[3].project(Point(X, Z)); return X, Z, vx, vz, i, min(t, n - t), d
SITE = {}; taken = []
for sg in (-1, 1):
    want = []
    for r in REG['shops']:
        if r['sd'] != sg or r['s'] < 8 or r['s'] > 425: continue
        f = next((v for k, v in FR.items() if k in r['k']), None)
        if f and f[0] in TY: want.append((r['s'], f[0]))
    for s0, t in want:
        if len(taken) > 13: break
        for ds in range(0, 26):
            ok = False
            for s in (s0 + ds, s0 - ds):
                if not 14 < s < 428 or any(abs(s - q[0]) < (9 if q[1] == sg else 0) or abs(s - q[0]) < 45 and q[2] == t for q in taken): continue
                w = wallat(ax, s, sg)
                if not w or w[5] < 3.9 or not room(w[0], w[1], w[2], w[3], sg, w[4]): continue
                n = TY[t]; name = NM[n][nm[n] % len(NM[n])]
                if nm[n] >= len(NM[n]): continue
                nm[n] += 1; taken.append((s, sg, t)); OUT['shop'].append(dict(id=901 + len(taken), t=n, o=[round(w[0], 3), round(w[1], 3)], f=[round(-w[3] * sg, 5), round(w[2] * sg, 5)], host=w[4], gap=.2, he=name, c=int(h(s, t) * 997), st='הכרמל')); ok = True; break
            if ok: break
# ---- the stalls, side by side, their backs to the houses; a way through now and then, and before each door
row = []; cover = {}; DOOR = {'cloth': 0, 'shoes': 1.9, 'bread': -1.8, 'groc': 2.25, 'juice': 1.65, 'cafe': 2.25}      # (how far along the front each kind of shop has its door)
WAYS = [LineString([(x / 10, z / 10) for x, z in w['p']]) for w in road['walk'] + road['edges'] if w.get('name') != 'הכרמל' and len(w['p']) > 1]; WAYS = [w for w in WAYS if w.distance(ax) < 25]
def off(sg, s):
    i = min(len(S) - 1, int(s * 2)); w = 2 * hw[i]; wall = (wr if sg > 0 else wl)[i]; bk = max(0, (w - 3.5) / 2 - DP); return max(wall - bk - .06, sg * c0[i] + DP + 1.55), wall
for sg in (-1, 1):
    okk = okr if sg > 0 else okl; s = 14.5 if sg > 0 else 33.5; k = 0; run = 0; prev = None; cnt = collections.Counter()
    while s < L - 4:
        i = int((s) * 2); o, wall = off(sg, s); x, z, ux, uz = at(ax, s); X, Z = x - uz * sg * (o - DP / 2), z + ux * sg * (o - DP / 2); lx = lambda u, v: (x + ux * u - uz * sg * v, z + uz * u + ux * sg * v)
        plaza = sg < 0 and 258 < s < 312; free = all(okk[min(len(S) - 1, max(0, i + q))] for q in (-3, 0, 3)); box = Polygon([lx(-1.15, o - .1), lx(1.15, o - .1), lx(1.15, o - DP), lx(-1.15, o - DP)])
        door = any(q[1] == sg and abs(q[0] - sg * DOOR[q[2]] - s) < 2.35 for q in taken); hit = any(B[q][1].intersection(box).area > .12 for q in near(box))
        r = next((r for r in REG['stalls'] if r['a'] <= s < r['b'] and r['sd'] == sg), None); dens = min(1, (r['n'] if r else 4) * W / 25 / .8)
        if door or hit or any(w.distance(box) < .9 for w in WAYS) or run >= 16: s += .5 if not run >= 16 else 1.2; run = 0; continue
        t = prev if run and prev and h('same', sg, k) < .42 and run % 3 else pick(s, sg, k); prev = t; cnt[t] += 1;     # (a stall is one or two of these wide)
        tilt = (h(sg, k, 1) - .5) * .05; xb, zb = lx((h(sg, k, 4) - .5) * .06, o); a = math.atan2(uz * sg, -ux * sg); a = math.atan2(uz * sg * 1.0, -ux * sg)     # (the way out: from the wall to the walkers)
        ox, oz = uz * sg, -ux * sg; a = math.atan2(ox, oz) + tilt; g = h(sg, k, 5); roof = 'roofU' if 50 < s < 118 else ['awnX', 'awnX', 'awnZ', ''][int(4 * h('aw', sg, int(s / 5.2)) * .999)] if h('aw2', sg, k) < .93 else 'roofP'
        OUT['stall'].append([dm(xb), dm(zb), hu(a), t, roof, int(h(sg, k, 6) * 1000), int(s), sg]); row.append((s, sg)); s += W + .05; k += 1; run += 1
    print('side', sg, dict(cnt))
OUT['wall'] = [[dm(v) for v in wl[::4]], [dm(v) for v in wr[::4]]]
# ---- the houses' ground floors: a bay every 3 m; open rooms and shutters; down the lanes too
def bays(l, s0, s1, sg, main):
    s = s0; k = 0
    while s < s1:
        w = wallat(l, s, sg)
        if not w or w[6] > 11 or w[5] < 1.5 or any(math.hypot(w[0] - q['o'][0], w[1] - q['o'][1]) < 5 for q in OUT['shop']) or any(math.hypot(w[0] - q[0] / 10, w[1] - q[1] / 10) < 2.95 for q in OUT['front']): s += .5; continue
        p = B[w[4]][1]; ox, oz = w[3] * sg, -w[2] * sg; deep = all(p.contains(Point(w[0] + w[2] * u - ox * 2.8, w[1] + w[3] * u - oz * 2.8)) for u in (-1.4, 1.4)); sd = h(round(w[0]), round(w[1]))
        rs = [r for r in REG['shops'] if r['sd'] == sg and abs(r['s'] - s) < 16] if main else []; t = 'shut'
        if rs: t = rs[int(sd * 7919) % len(rs)]; f = next((v for q, v in FR.items() if q in t['k']), ['shut']); t = f[int(sd * 104729) % len(f)]
        elif not main: t = ['cafe', 'shut', 'spice', 'shut', 'deli', 'meat', 'cafe', 'shut', 'wine', 'house', 'shut'][int(sd * 7919) % 11] if s < 28 else ['shut', 'cafe', 'shut', 'home'][int(sd * 7919) % 4]
        if t == 'home': s += 3.4; continue
        if main and h('sh', round(s), sg) < .16: t = 'shut'
        OUT['front'].append([dm(w[0]), dm(w[1]), hu(math.atan2(ox, oz)), t if deep else 'shut', w[4], int(sd * 1000), 1 if main else 0]); s += 3.0; k += 1
for sg in (-1, 1): bays(ax, 11, L - 3, sg, True)
LN = ['רבי עקיבא', 'רבן גמליאל', 'השומר', 'רבי מאיר', 'מל"ן', 'ישכון', 'רמב"ם', 'חיים חבשוש', 'רבינוביץ שפ"ר', 'כנפי נשרים', 'סמטת הכרמל']
alln = {}
for w in road['walk']: alln.setdefault(w.get('name'), []).append([(x / 10, z / 10) for x, z in w['p']])
for e in road['edges']: alln.setdefault(e.get('name'), []).append([(x / 10, z / 10) for x, z in e['p']])
seen = 0
for n, PP in alln.items():
    for q in PP:
        l = LineString(q)
        if n in ('הכרמל', 'אלנבי', 'המלך ג׳ורג׳') or n is None or l.length < 6: continue
        e = [(Point(q[0]).distance(ax), 0), (Point(q[-1]).distance(ax), 1)]; d, k = min(e)
        if d > 7 or l.length > 260: continue
        if k: l = LineString(q[::-1])
        seen += 1; ln = min(l.length, 62); OUT['lane'].append(dict(n=n, p=[[dm(x), dm(z)] for x, z in l.coords], l=round(ln, 1), s=round(ax.project(Point(l.coords[0])), 1)))
        for sg in (-1, 1): bays(l, 6, ln, sg, False)
        m = []        # (its ground from wall to wall, every 2 m, from where the market's own ends)
        for s in np.arange(1, ln - .5, 2.0):
            x, z, ux, uz = at(l, s); q = Point(x, z)
            if q.distance(ax) < hw[min(len(hw) - 1, int(ax.project(q) * 2))] + .4: continue
            m.append([dm(x), dm(z), hu(ux), hu(uz)] + [dm(min(a[0] if a[1] else 2.4, 5.5)) for a in (ray(l, s, -1), ray(l, s, 1))])
        OUT['lane'][-1]['m'] = m
        for s in np.arange(5, ln, 4.6):       # (lamps on wires, and cables, from house to house)
            a, b = ray(l, s, -1), ray(l, s, 1); x, z, ux, uz = at(l, s)
            if a[1] and b[1] and a[0] + b[0] < 13: OUT['wire'].append([dm(x + uz * a[0]), dm(z - ux * a[0]), dm(x - uz * b[0]), dm(z + ux * b[0]), 1 if h(n, s) < .34 else 0, dm(3.7 + 2.0 * h(n, s, 2))])
print('lanes', seen, [(q['n'], q['s']) for q in OUT['lane']])
# ---- over the street's middle: sheets where the photographs and the air picture have them (the first 130 m nearly all, then here and there), cables, lamps
s = 16.0; k = 0
while s < L - 6:
    i = int(s * 2); w = 2 * hw[i]; p = .62 if s < 50 else .3 if s < 118 else .34 if s < 330 else .22; ln = 2.6 + 2.6 * h('o', k); x, z, ux, uz = at(ax, s + ln / 2); c = c0[i]
    if h('ov', k) < p: OUT['over'].append([dm(x - uz * c), dm(z + ux * c), hu(math.atan2(ux, uz)), dm(ln), dm(min(3.6, max(2.2, w - 5.9))), dm(3.9 + .7 * h('oy', k)), int(h('oc', k) * 1000)])
    s += ln + .25 + (1.6 * h('og', k) if s > 130 else .3); k += 1
for s in np.arange(18, L - 4, 6.5):
    a, b = LR[-1][int(s * 2)], LR[1][int(s * 2)]; x, z, ux, uz = at(ax, s)
    if a[1] and b[1]: OUT['wire'].append([dm(x + uz * a[0]), dm(z - ux * a[0]), dm(x - uz * b[0]), dm(z + ux * b[0]), 0, dm(4.6 + 2.2 * h('w', s))])
OUT['mid'] = [[dm(x - uz * c0[int(s * 2)]), dm(z + ux * c0[int(s * 2)]), dm(hw[int(s * 2)])] for s in np.arange(0, L, 4) for x, z, ux, uz in [at(ax, s)]]
OUT['old'] = sorted({i for i in ids if B[i][1].distance(ax) < 32 and B[i][0]['h'] < 20} | {f[4] for f in OUT['front']})
json.dump(OUT, open(os.path.join(T, 'carmel.json.txt'), 'w'), ensure_ascii=False, separators=(',', ':'))
print({k: len(v) for k, v in OUT.items() if hasattr(v, '__len__')}, os.path.getsize(os.path.join(T, 'carmel.json.txt')) // 1024, 'KB'); print(collections.Counter(f[3] for f in OUT['front'])); print([(q['t'], q['he']) for q in OUT['shop']])
