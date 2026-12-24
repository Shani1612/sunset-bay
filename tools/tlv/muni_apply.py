#!/usr/bin/env python3
"""The tiles' buildings (city/assets/tlv/t_*.json.txt, azt.json.txt) by the municipality's survey (muni.py): measured heights and storeys, an outline that
held several buildings of different heights drawn as those, and the buildings the map lacked. Starts from the tiles as they were in git
(tools/tlv/raw-tiles.pkl, made on the first run), so it can run again: python tools/tlv/muni_apply.py ; then towers.py, make_towers.py"""
import collections, glob, json, math, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import muni, shapely
from shapely import STRtree
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
D = muni.D; C = D + '/../../city/assets/tlv/'; RAW = D + '/raw-tiles.pkl'
if not os.path.exists(RAW): pickle.dump({os.path.basename(f): open(f).read() for f in glob.glob(C + 't_*.json.txt') + [C + 'azt.json.txt', C + 'index.json.txt']}, open(RAW, 'wb'))
O = pickle.load(open(RAW, 'rb')); I = json.loads(O['index.json.txt']); AZ = json.load(open(C + 'az.json.txt')); AT = {k: json.loads(v) for k, v in json.loads(O['azt.json.txt']).items()}
F = {f: json.loads(s) for f, s in O.items() if f[:2] == 't_'}; R = muni.load(); tr = STRtree([r['g'] for r in R])
HOST = set()
def ids(o):
    if isinstance(o, dict): [ids(v) for v in o.values()]; [HOST.add(k) for k in o if isinstance(k, str) and k[:1] in 'wr' and k[1:].isdigit()]
    elif isinstance(o, list): [ids(v) for v in o]
    elif isinstance(o, str) and o[:1] in 'wr' and o[1:].isdigit(): HOST.add(o)
for f in ('street_shops', 'city_shops', 'dz', 'dzout', 'lm'): ids(json.load(open(C + f + '.json.txt')))
pg = lambda o: Polygon([(x / 10, z / 10) for x, z in o]).buffer(0); out = lambda g: [[round(x * 10), round(z * 10)] for x, z in list(g.exterior.coords)[:-1]]
NO = []; N = collections.Counter(); D_ = []; split = set()
PB = [b for T in list(F.values()) + list(AT.values()) for b in T['buildings'] if len(b['o']) > 2]; PG_ = [pg(b['o']) for b in PB]; PT = STRtree(PG_)
def podium(b, g):                                  # (a tower's base, the tower standing on it as parts of its own: the survey's height here is the tower's)
    return not b.get('base') and any(PB[j].get('base', 0) > 2.5 and PG_[j].intersection(g).area > .6 * PG_[j].area for j in PT.query(g))
def one(b):
    if podium(b, pg(b['o'])): N['base of a tower'] += 1; return [b]
    g = pg(b['o']); L = [(R[i]['g'].intersection(g).area, i) for i in tr.query(g)]; L = [(a, i) for a, i in L if a > .12 * g.area or a > .5 * R[i]['g'].area and a > 25]; s = sum(a for a, _ in L)
    if s < .35 * g.area or b.get('roofOnly') or b.get('base'): N['kept'] += 1; return [b]
    hs = [R[i]['h'] for _, i in L]
    if max(hs) - min(hs) > 6 and b['id'] not in HOST and not b.get('part') and s > .7 * g.area and all(R[i]['g'].geom_type == 'Polygon' and R[i]['g'].intersection(g).area > .6 * R[i]['g'].area for _, i in L):
        N['split'] += 1; o = []
        for _, i in L: split.add(i); o.append(new(R[i], b['kind']))
        return o
    h = sum(a * R[i]['h'] for a, i in L) / s; r = R[max(L)[1]]; b = dict(b); D_.append(h - b['h']); b['h'] = round(max(h, 6 if b['id'] in HOST else 3), 1); N['measured'] += 1
    if r['k'] and 2.6 <= b['h'] / r['k'] <= 5.6: b['lv'] = r['k']
    else: b.pop('lv', None)
    return [b]
def new(r, kind=None):
    g = r['g'].simplify(.15); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g; b = dict(id=r['id'], o=out(g), h=r['h'], base=0, kind=kind or ('public' if r['kind'] == 'מבנה ציבור' else 'apartments' if g.area > 80 and r['k'] != 1 else 'yes'))
    if r['k'] and 2.6 <= r['h'] / r['k'] <= 5.6: b['lv'] = r['k']
    return b
for T in list(F.values()) + list(AT.values()): T['buildings'] = [q for b in T['buildings'] for q in one(b)]
# ---- what the map had not: where nothing of the game stands or runs
E = json.load(open(C + 'roads.json.txt')); have = [pg(b['o']) for T in list(F.values()) + list(AT.values()) for b in T['buildings']]; block = have + [LineString([(x / 10, z / 10) for x, z in e['p']]).buffer((e['lf'] + e['lb']) * (e.get('lw') or 3.2) / 2 + 1.2, cap_style=2) for e in E['edges'] if len(e['p']) > 1]
block += [LineString([(x / 10, z / 10) for x, z in w['p']]).buffer((w.get('w') or 2.4) / 2, cap_style=2) for w in E['walk'] if len(w['p']) > 1]; SERV = {len(have) + i for i, e in enumerate([e for e in E['edges'] if len(e['p']) > 1]) if e['type'] == 'service'}
block += [Polygon(v).buffer(.5) for L in AZ['feet'].values() for v in L if len(v) > 2] + [Polygon(t['o']).buffer(0) for t in AZ['tw'] + AZ['sar']] + [LineString([p[:2] for p in q['p']]).buffer(5) for q in AZ['ramps']] + [Polygon(o[0] if isinstance(o[0][0], list) else o).buffer(0) for k in ('drv', 'plat', 'deck', 'trench') for o in AZ[k]]
import re
def roads2(): # (the Azrieli zone's own streets: its pavements' islands and ramps are data for the game's meshes; their crossings mark where they run)
    return [shapely.geometry.Point(q[0], q[1]).buffer(9) for q in json.load(open(C + 'azr.json.txt'))['zq']]
block += [LineString([(o['o'][0] - o['f'][0] * d, o['o'][1] - o['f'][1] * d) for d in (.5, 7)]).buffer(3.5, cap_style=2) for f in ('street_shops', 'city_shops') for o in json.load(open(C + f + '.json.txt'))['shops']]      # (the pavement at the street shops' doors)
block += roads2(); bt = STRtree(block); tile = {(t['i'], t['j']): t for t in I['tiles']}; add = 0; tallnew = 0; key = {(T['i'], T['j']): T for T in F.values()}; key2 = {(T['i'], T['j']): T for T in AT.values()}
park = STRtree([pg(p['o']) for p in I['park']])
for i, r in enumerate(R):
    g = r['g']; c = g.representative_point(); k = (math.floor(c.x / 250), math.floor(c.y / 250))
    if i in split or g.area < 40 or r['h'] < 3 or k not in key and k not in key2 or r['kind'] == 'מבנה בבנייה' and r['h'] < 12: continue
    hit = unary_union([block[j] for j in bt.query(g) if not (r['h'] > 25 and j in SERV)]); o_ = hit.intersection(g).area
    if o_ > min(.08 * g.area, 6):                                         # (it touches a street or a neighbour: what is clear of them, when that is most of it)
        q = g.difference(hit.buffer(.3)).buffer(-1).buffer(1, join_style=2); q = max(getattr(q, 'geoms', [q]), key=lambda v: v.area)
        if q.is_empty or q.area < 45 or q.area < .5 * g.area: N['no room'] += 1; NO.append((r['h'], round(g.area), round(c.x), round(c.y), round(o_ / g.area, 2))); continue
        g = q; r = dict(r, g=g)
    if g.geom_type != 'Polygon': continue
    if any(park.geometries[j].contains(c) for j in park.query(c)) and g.area < 150: continue
    T = key.get(k) if c.x < I['azX'] else key2.get(k)
    T = T or key.get(k) or key2[k]; T['buildings'].append(new(r)); add += 1; tallnew += r['h'] > 25
for f, T in F.items(): open(C + f, 'w').write(json.dumps(T, separators=(',', ':'), ensure_ascii=False))
open(C + 'azt.json.txt', 'w').write(json.dumps({k: json.dumps(T, separators=(',', ':'), ensure_ascii=False) for k, T in AT.items()}, separators=(',', ':'), ensure_ascii=False))
for t in I['tiles']:
    T = [q for q in (key.get((t['i'], t['j'])), key2.get((t['i'], t['j']))) if q]; L = [b for q in T for b in q['buildings']]
    if L: t['n'] = len(L); t['hmax'] = max(b['h'] for b in L)
open(C + 'index.json.txt', 'w').write(json.dumps(I, separators=(',', ':'), ensure_ascii=False))
pickle.dump({os.path.basename(f): open(f).read() for f in glob.glob(C + 't_*.json.txt') + [C + 'azt.json.txt']}, open(D + '/raw-houses.pkl', 'wb'))      # (roads_build.py fits the streets between them, and cuts what still reaches over a kerb)
print('no room', sorted(NO, reverse=True)[:20]); D_.sort(); print(N, 'mean change', round(sum(D_) / len(D_), 2), 'median', D_[len(D_) // 2], 'by over 4 m', sum(abs(d) > 4 for d in D_), 'taller by over 4', sum(d > 4 for d in D_), 'added', add, 'over 25 m', tallnew)
