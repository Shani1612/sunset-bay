"""The buses' lines and stops of Tel Aviv, on the game's own streets: python tools/tlv/bus_lines.py  ->  city/assets/tlv/bus.json.txt
From bus_src/osm_bus.json.gz: OpenStreetMap's bus stops (Overture's copy: place, name, shelter, the numbers of the lines that stop there: `route_ref`)
and its route relations. A line's way: the stops that carry its number, each put on the lane beside it, chained so that all the drives from stop to
stop together are the shortest (no turning round in the road); a chain is one direction of the line. Data (c) OpenStreetMap contributors, ODbL."""
import collections, gzip, heapq, json, math, os, sys
import numpy as np
from scipy.optimize import linear_sum_assignment
D = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(D, '..', '..', 'city', 'assets', 'tlv'); X = lambda lo, la: ((lo - 34.7741) * 111320 * math.cos(math.radians(32.0778)), (32.0778 - la) * 110574)
# line: (which bus runs it, where to: as on the sign, in English)
LINES = {'1': 'bus18', '2': 'bus12', '3': 'bus12e', '4': 'bus18', '5': 'bus18', '7': 'bus12e', '8': 'bus12e', '9': 'bus12', '10': 'midi', '11': 'midi', '13': 'bus12e', '14': 'midi', '16': 'bus12', '18': 'bus18', '24': 'bus12', '25': 'bus18', '39': 'midi', '54': 'bus12', '61': 'bus12e', '62': 'bus12e', '63': 'bus12', '72': 'bus12e',
         '89': 'bus12', '104': 'bus18', '125': 'bus12', '126': 'bus12e', '142': 'bus12e', '172': 'bus12', '189': 'bus12e', '222': 'midi', '174': 'bus12', '445': 'bus12e'}
J = json.load(open(os.path.join(OUT, 'roads.json.txt'))); E = J['edges']; N = J['nodes']; S0 = json.load(gzip.open(os.path.join(D, 'bus_src', 'osm_bus.json.gz'), 'rt')); STOPS, ROUTES = S0['stops'], S0['routes']
BAD = {'service', 'living_street', 'motorway'}
P = [np.array(e['p'], float) / 10 for e in E]; CUM = [np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))] for p in P]; LEN = [float(c[-1]) for c in CUM]
SPAN = [(e.get('s0', 0), e.get('s1', L)) for e, L in zip(E, LEN)]
DE = [(i, d) for i, e in enumerate(E) for d in (1, -1) if e.get('lf' if d > 0 else 'lb') and e['a'] != e['b'] and LEN[i] > .5 and not e.get('tunnel')]; ID = {q: k for k, q in enumerate(DE)}
restr = collections.defaultdict(list)
for r in J['restr']: restr[(r['f'], r['v'])].append(r)
OUTE = collections.defaultdict(list)
for i, d in DE: OUTE[E[i]['a'] if d > 0 else E[i]['b']].append((i, d))


def nexts(i, d):
    v = E[i]['b'] if d > 0 else E[i]['a']; C = [q for q in OUTE[v] if q[0] != i]
    for r in restr.get((i, v), ()):
        only = r['k'].startswith('only'); C2 = [q for q in C if (q[0] == r['t']) == only]; C = C2 or C
    return C


NX = {q: nexts(*q) for q in DE}; W = {'service': 4, 'residential': 1.5, 'living_street': 4, 'unclassified': 1.3, 'motorway': 3}
cost = lambda q: LEN[q[0]] * W.get(E[q[0]]['type'], 1)


def snap(x, z):
    """The lane a stop stands beside: on the right hand of whoever drives there."""
    best = None
    for i, d in DE:
        e = E[i]
        if e['type'] in BAD or e.get('tunnel'): continue
        p = P[i]; a, b = p[:-1], p[1:]; u = b - a; L2 = (u ** 2).sum(1); t = np.clip(((np.array([x, z]) - a) * u).sum(1) / np.maximum(L2, 1e-9), 0, 1); q = a + u * t[:, None]; r = np.array([x, z]) - q; ds = np.hypot(*r.T); k = int(ds.argmin()); dist = float(ds[k])
        if dist > 32: continue
        side = (u[k][0] * r[k][1] - u[k][1] * r[k][0]) * d           # (x east, z south: right of the way when positive)
        one = not (e.get('lf') and e.get('lb')); w = dist + (0 if side > 0 else 9 if one else 14) + {'residential': 3}.get(e['type'], 0); s = CUM[i][k] + t[k] * math.sqrt(L2[k])
        if best is None or w < best[0]: best = (w, i, d, float(s))
    return best


def drive(src, far=1000):
    """Shortest drives from (edge, dir, s) on: {edge-dir: cost at its start}, and where from."""
    i, d, s = src; L = LEN[i]; left = (L - s) if d > 0 else s; D_ = {}; F = {}; H = []
    for q in NX[(i, d)]: heapq.heappush(H, (left, q, (i, d)))
    while H:
        c, q, f = heapq.heappop(H)
        if q in D_ or c > far: continue
        D_[q] = c; F[q] = f
        for n in NX[q]:
            if n not in D_: heapq.heappush(H, (c + cost(q) + (6 if E[n[0]].get('name') != E[q[0]].get('name') else 0), n, q))
    return D_, F


ALL = {}
for k, s in STOPS.items():
    x, z = X(s['lo'], s['la']); q = snap(x, z)
    if q: ALL[k] = dict(s, x=x, z=z, e=q[1], d=q[2], s=q[3])
print(len(ALL), 'stops of', len(STOPS), 'on the streets'); MEMO = {}
along = lambda o: o['s'] if o['d'] > 0 else LEN[o['e']] - o['s']


def dist(a, b):
    """-> metres from stop a to stop b."""
    A, B_ = ALL[a], ALL[b]
    if (A['e'], A['d']) == (B_['e'], B_['d']) and along(B_) > along(A) + 1: return along(B_) - along(A)
    if a not in MEMO: MEMO[a] = drive((A['e'], A['d'], A['s']))
    c = MEMO[a][0].get((B_['e'], B_['d'])); return None if c is None else c + along(B_)


def path(a, b):
    A, B_ = ALL[a], ALL[b]
    if (A['e'], A['d']) == (B_['e'], B_['d']) and along(B_) > along(A) + 1: return []
    F = MEMO[a][1]; q = (B_['e'], B_['d']); L = [q]
    while F[q] != (A['e'], A['d']) or q not in NX[(A['e'], A['d'])]:
        q = F[q]; L.append(q)
        if len(L) > 400: break
    return L[::-1]


def chains(ids, END=900):
    n = len(ids); BIG = 1e6; C = np.full((n, 2 * n), BIG); C[np.arange(n), n + np.arange(n)] = END
    for i, a in enumerate(ids):
        for j, b in enumerate(ids):
            if i != j and (c := dist(a, b)) is not None and c < 1000: C[i, j] = c
    for _ in range(40):                       # (a ring is opened at its longest drive)
        r, c = linear_sum_assignment(C); nx = {i: j for i, j in zip(r, c) if j < n}; seen = set(); ring = None
        for i in range(n):
            if i in seen: continue
            q = i; walk = []
            while q in nx and q not in walk: walk.append(q); q = nx[q]
            seen |= set(walk) | {q}
            if q in walk: ring = walk[walk.index(q):]; break
        if not ring or len(ring) > 24: break
        w = max(ring, key=lambda k: C[k, nx[k]]); C[w, nx[w]] = BIG
    heads = [i for i in range(n) if i not in nx.values()]; R = []
    if ring and len(ring) > 24: w = max(ring, key=lambda k: C[k, nx[k]]); h = nx.pop(w); heads.append(h)
    for h in heads:
        L = [h]
        while L[-1] in nx: L.append(nx[L[-1]])
        R.append([ids[k] for k in L])
    return R


def build():
    lines = []; used = set()
    for num, kind in LINES.items():
        ids = [k for k, s in ALL.items() if num in s['r']]
        if len(ids) < 6: print(num, 'too few stops', len(ids)); continue
        n = 0
        for ch in chains(ids):
            if len(ch) < 6: continue
            r = [(ALL[ch[0]]['e'], ALL[ch[0]]['d'])]; st = [(ch[0], 0)]
            for a, b in zip(ch, ch[1:]): r += path(a, b); st.append((b, len(r) - 1))
            L = sum(LEN[i] for i, _ in r); n += 1; used |= set(ch); to = ALL[ch[-1]]
            lines.append(dict(n=num, k=kind, to=to['he'].split('/')[0].strip(), en=to['en'].split('/')[0].strip(), r=r, st=st, L=L))
        print(num, len(ids), 'stops', [(len(l['st']), round(l['L']), l['to']) for l in lines[len(lines) - n:]] if n else '-')
    return lines, used


def main():
    lines, used = build(); key = {k: i for i, k in enumerate(sorted(ALL))}; serve = collections.defaultdict(set)
    for l in lines:
        for k, _ in l['st']: serve[k].add(l['n'])
    num = lambda n: (int(n), n); C = lambda e, d, q: round(min(max(q, SPAN[e][0]), SPAN[e][1]), 1)
    # (what runs by the hour of the day: the metres between two buses of a line are the game's; here only which line is a night one)
    st = [dict(x=round(s['x'], 1), z=round(s['z'], 1), e=s['e'], d=s['d'], s=C(s['e'], s['d'], s['s']), he=s['he'], en=s['en'], c=s['c'], sh=int(s['sh'] == 'yes'), b=int(s['b'] == 'yes'), l=sorted(serve[k], key=num), a=sorted({x for x in s['r'] if x.isdigit()}, key=num)) for k, s in ((k, ALL[k]) for k in sorted(ALL))]
    L = [dict(n=l['n'], k=l['k'], to=l['to'], en=l['en'], r=[i * 2 + (d < 0) for i, d in l['r']], st=[[key[k], j] for k, j in l['st']]) for l in lines]
    # the shared taxis go the way of lines 4 and 5, every day of the week and most of the night
    L += [dict(l, k='sherut') for l in L if l['n'] in ('4', '5')]
    json.dump(dict(attribution='© OpenStreetMap contributors (ODbL)', stops=st, lines=L), open(os.path.join(OUT, 'bus.json.txt'), 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(st), 'stops,', len(L), 'ways,', sum(1 for s in st if s['l']), 'served;', os.path.getsize(os.path.join(OUT, 'bus.json.txt')) // 1000, 'kB'); return L


if __name__ == '__main__': main()
