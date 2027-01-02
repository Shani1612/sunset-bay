"""The airport project: what its tools share. The game's metres (origin: Dizengoff Square, tools/tlv/origin.json), the raw data
(tools/tlv/raw-ap, not in git: fetch.py brings it again) and the area: the road there and 3 km round the airport's fence."""
import json, math, os, pickle, sys
import numpy as np, shapely
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); TLV = os.path.dirname(HERE); ROOT = os.path.dirname(os.path.dirname(TLV))
RAW = os.path.join(TLV, 'raw-ap'); OUT = os.path.join(ROOT, 'city', 'assets', 'airport'); sys.path.insert(0, TLV)
O = json.load(open(os.path.join(TLV, 'origin.json'))); KX = O['mLon'] * math.cos(math.radians(O['lat0'])); KZ = O['mLat']
BB = (34.775, 31.94, 34.955, 32.075)                                    # what is fetched, degrees
GX0, GZ0, GX1, GZ1 = 0, 500, 17000, 15000                                # the height grid, the game's metres
def m(g): return shapely.transform(g, lambda c: (c - [O['lon0'], O['lat0']]) * [KX, -KZ])
def xz(lon, lat): return (lon - O['lon0']) * KX, (O['lat0'] - lat) * KZ
def raw(n): return pickle.load(open(os.path.join(RAW, n + '.pkl'), 'rb'))
def save(n, o): pickle.dump(o, open(os.path.join(RAW, n + '.pkl'), 'wb'))
_g = {}
def layer(n):                                                            # [(record, its shape in metres)]
    if n not in _g:
        R = raw(n); G = m(shapely.from_wkb([r['geometry'] for r in R])); _g[n] = list(zip(R, G))
    return _g[n]
_t = None
def tags(r, k='way'):                                                    # a record's OSM tags (from the planet file)
    global _t
    if _t is None: _t = raw('tags')
    for s in r['sources']:
        i = s['record_id']
        if i and s['dataset'] == 'OpenStreetMap':
            t = _t[{'w': 'way', 'r': 'relation', 'n': 'node'}[i[0]]].get(int(i[1:].split('@')[0])) if i[0] != 'n' else None
            if t: return dict(t['tags'])
    return dict(r.get('source_tags') or [])
ROUTE = [(1230, 1700), (1000, 2200), (1250, 2900), (1500, 3600), (2800, 4700), (4000, 6000), (5000, 7000), (7000, 8700), (9000, 9300)]
_r = None
def region():                                                            # the area, less the city that is there already
    global _r
    if _r is None:
        A = next(g for r, g in layer('infrastructure') if r['class'] == 'international_airport')
        _r = A, unary_union([A.buffer(3000), shapely.LineString(ROUTE).buffer(900)]).difference(shapely.box(-5000, -5000, 1160, 1640)).difference(shapely.box(1160, -5000, 20000, 1722))
    return _r
# ---- the three car parks of many storeys (OpenStreetMap's way): their outline and their own aisles are taken out of the roads' net: parking.py lays the storeys
GAR = {'kerem': 'w198217608', 'pardes': 'w30678354', 't1': 'w30678190'}
def osm(i, n='building'): return next(g for r, g in layer(n) if str(r['sources'][0]['record_id']).startswith(i + '@'))
_q = None
def garages():                                                           # name -> outline, with the strip of its outer ramps
    global _q
    if _q is None:
        _q = {k: osm(i).buffer(0) for k, i in GAR.items()}
        for k, d in (('kerem', -13.6), ('pardes', 13.6)):
            m = _q[k].minimum_rotated_rectangle; c = np.array(m.exterior.coords); e = max((c[1] - c[0], c[2] - c[1]), key=lambda a: np.hypot(*a)); u = e / np.hypot(*e); u = u if u[1] < 0 else -u; n = np.array([-u[1], u[0]]); o = np.array(m.centroid.coords[0]); W = lambda a: [tuple(o + u * s + n * t) for s, t in a]
            _q[k] = unary_union([_q[k], shapely.Polygon(W([(-62, -26), (-62, -42), (55, -42), (55, -26)] if d < 0 else [(-65, 17), (-65, 32), (53, 32), (53, 17)]))])
    return _q
def inside_garage(g, t):                                                 # (an aisle up on a storey, or in the house)
    lv = str(t.get('level', '0')); up = lv not in ('0', '') and t.get('service') == 'parking_aisle'; q = g.interpolate(.5, normalized=True); return any(G.contains(q) for G in garages().values()) or up and any(G.distance(q) < 15 for G in garages().values())

def parkways(w=1.5):                                                        # (the strips, 2w wide, the car parks' drivers go by: nothing else may stand on them; storeys left out)
    import json, shapely; from shapely.geometry import LineString
    f = os.path.join(OUT, 'parking.json.txt'); T = json.load(open(f))['trips'] if os.path.exists(f) else []
    return shapely.STRtree([LineString([p[:2] for p in q[k]]).buffer(w) for q in T if not q.get('gar') for k in 'io' if len(q[k]) > 1])
