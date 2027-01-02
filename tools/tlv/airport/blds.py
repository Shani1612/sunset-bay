#!/usr/bin/env python3
"""The airfield's buildings for Blender -> raw-ap/blds.json: outline (OpenStreetMap), the ground under it, its height and what it is. blender/make_airport.py
builds them; the ids written here are drawn from there, and the game keeps only their solid (pack.py)."""
import json, os, numpy as np, shapely
from shapely.geometry import Point, LineString
import ap, pack, surf
T3 = {'827c5': 'hall', 'c76f4': 'core', '6cad8': 'dish', 'd2931': 'pier', 'd39f3': 'pier', 'c8212': 'pier', '97630': 'pier', '93363': 'tower', 'c4210': 'oldtower', '7730c': 'office', 'c9144': 'office', '319c1': 'garage', '8b996': 'garage', '09d72': 'ramp', 'e259a': 'ramp', '7cb48': 'canopy', '7b8fe': 'canopy', '4fc53': 'gate', '477b4': 'gate', 'f4876': 'gate'}
HT = dict(hall=21, core=15, dish=27, pier=10, tower=102, oldtower=40, garage=12.4, ramp=12.4, canopy=5, gate=6)
def main():
    F = ap.region()[0].buffer(150); surf.N = type('N', (), {})(); surf.N.DTM = np.load(os.path.join(ap.RAW, 'dtm.npy')); O = []; E = ap.raw('net'); roads = [(LineString(e['P']), e) for e in E if e['k'] != 'rail']
    HW = shapely.STRtree([l for l, e in roads if e['type'].split('_')[0] in ('motorway', 'trunk')]); R = ap.region()[1]; near = lambda g: HW.geometries[HW.nearest(g)].distance(g)
    for b in pack.houses(all_=True):
        g = b['g']; c = g.representative_point(); k = T3.get(b['id'][2:7]); city = 12600 < c.x < 13560 and 9400 < c.y < 10360
        if not k and not F.contains(c) and R.contains(c):                 # (Airport City, and what stands by the fast roads)
            if b['ro'] or not (city and g.area > 420 or g.area > 480 and near(g) < 95) or g.area > 20000: continue
            H = surf.dtm(np.array(g.exterior.coords)); r = int(b['id'][2:8], 16) % 100 / 100; lv = b['lv'] or 0
            if city: k = 'shed' if g.area > 2300 and b['h'] < 8.3 and c.y < 9760 else 'office'; h = 9.5 if k == 'shed' else 3.6 * (lv or (4 + int(r * 3) if g.area > 900 else 2 + int(r * 2)))      # (the surface model is too coarse for their height: 4 to 6 floors, as in the photographs)
            else: k = 'shed' if b['kind'] in ('industrial', 'warehouse', 'hangar', 'service', 'retail', 'supermarket') or g.area > 1500 and b['h'] < 11 and lv < 3 else 'flats' if b['kind'] in ('residential', 'apartments', 'house') or 11 < b['h'] < 34 and g.area < 900 else 'office'; h = max(b['h'], 5.5 if k == 'shed' else 6.8)
            O.append(dict(id=b['id'], k=k, name='', o=[[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]], holes=[[[round(x, 2), round(z, 2)] for x, z in r_.coords[:-1]] for r_ in g.interiors if shapely.Polygon(r_).area > 20], g=round(float(H.min()), 2), g1=round(float(H.max()), 2), h=round(h, 1), lv=lv if not city else 0, out=1)); continue
        if not F.contains(c) or not (k or g.area > 850) or (k is None and b['ro'] and g.area < 300): continue
        if k == 'oldtower' and c.x < 9000: continue
        n = b['name'] or ''
        k = k or ('t1' if n == 'טרמינל 1' else 'garage' if b['kind'] == 'parking' else 'hangar' if b['kind'] == 'hangar' or 'תחזוקה' in n else 'canopy' if b['ro'] and g.area < 3500 else 'shed' if g.area > 2400 and not (b['lv'] or 0) >= 3 else 'office')
        H = surf.dtm(np.array(g.exterior.coords)); O.append(dict(id=b['id'], k=k, name=n, o=[[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]], holes=[[[round(x, 2), round(z, 2)] for x, z in r.coords[:-1]] for r in g.interiors if shapely.Polygon(r).area > 20], g=round(float(H.min()), 2), g1=round(float(H.max()), 2), h=HT.get(k, round(min(max(b['h'], 7), 22), 1)), lv=b['lv']))
    for r, g in ap.layer('infrastructure'):                                  # (the station under the terminal's roads: its platform, at the rails' height)
        if r['class'] != 'platform' or g.geom_type != 'Polygon' or g.area < 900 or not F.contains(g.centroid): continue
        y = min(((LineString(e['P']).distance(g), float(np.interp(LineString(e['P']).project(g.centroid), np.r_[0, np.cumsum(np.hypot(*np.diff(e['P'], axis=0).T))], e['y']))) for e in E if e['k'] == 'rail'))[1]
        O.append(dict(id='apst%d' % g.area, k='station', name='נתב"ג', o=[[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]], holes=[], g=round(y, 2), g1=round(y, 2), h=4.4, lv=1))
    hall = next(o for o in O if o['k'] == 'hall'); hp = shapely.Polygon(hall['o']); hall['roads'] = [[round(float(v), 2) for p, y in zip(e['P'], e['y']) for v in (*p, y)] for l, e in roads if l.distance(hp) < 30 and l.length > 30]
    A, Z = np.array([9028.96, 8509.91]), np.array([9183.63, 8604.78]); u = (Z - A) / np.hypot(*(Z - A)); n = np.array([-u[1], u[0]]); UP = [(LineString(e['P']), e) for e in E if e['lay'] == 3 and e['br'] and e['k'] != 'rail']; hall['deck'] = []
    for f in (.2, .5, .8):                                                   # (the footbridges: at the departures road's height, as long as it is to its kerb)
        a = A + u * np.hypot(*(Z - A)) * f; l, e, x = min(((l, e, l.intersection(LineString([a, a + n * 70]))) for l, e in UP if l.intersects(LineString([a, a + n * 70]))), key=lambda q: q[2].distance(shapely.Point(a))); x = x if x.geom_type == 'Point' else x.geoms[0]; hall['deck'].append([round(float(np.interp(l.project(x), np.r_[0, np.cumsum(np.hypot(*np.diff(e['P'], axis=0).T))], e['y'])) + .15, 2), round(x.distance(shapely.Point(a)) - e['w'] / 2 - .3, 1)])
    print('footbridges', hall['deck'])
    json.dump(O, open(os.path.join(ap.RAW, 'blds.json'), 'w'), ensure_ascii=False); import collections; print(len(O), collections.Counter(o['k'] for o in O)); print([(round(shapely.LineString([(r[i], r[i + 1]) for i in range(0, len(r), 3)]).distance(hp)), round(r[2], 1), round(r[-1], 1), len(r)) for r in hall['roads']])
if __name__ == '__main__': main()
