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
    for b in pack.houses(all_=True):
        g = b['g']; c = g.representative_point(); k = T3.get(b['id'][2:7])
        if not F.contains(c) or not (k or g.area > 850) or (k is None and b['ro'] and g.area < 300): continue
        if k == 'oldtower' and c.x < 9000: continue
        n = b['name'] or ''
        k = k or ('t1' if n == 'טרמינל 1' else 'garage' if b['kind'] == 'parking' else 'hangar' if b['kind'] == 'hangar' or 'תחזוקה' in n else 'canopy' if b['ro'] and g.area < 3500 else 'shed' if g.area > 2400 and not (b['lv'] or 0) >= 3 else 'office')
        H = surf.dtm(np.array(g.exterior.coords)); O.append(dict(id=b['id'], k=k, name=n, o=[[round(x, 2), round(z, 2)] for x, z in g.exterior.coords[:-1]], holes=[[[round(x, 2), round(z, 2)] for x, z in r.coords[:-1]] for r in g.interiors if shapely.Polygon(r).area > 20], g=round(float(H.min()), 2), g1=round(float(H.max()), 2), h=HT.get(k, round(min(max(b['h'], 7), 22), 1)), lv=b['lv']))
    hall = next(o for o in O if o['k'] == 'hall'); hp = shapely.Polygon(hall['o']); hall['roads'] = [[round(float(v), 2) for p, y in zip(e['P'], e['y']) for v in (*p, y)] for l, e in roads if l.distance(hp) < 30 and l.length > 30]
    json.dump(O, open(os.path.join(ap.RAW, 'blds.json'), 'w'), ensure_ascii=False); import collections; print(len(O), collections.Counter(o['k'] for o in O)); print([(round(shapely.LineString([(r[i], r[i + 1]) for i in range(0, len(r), 3)]).distance(hp)), round(r[2], 1), round(r[-1], 1), len(r)) for r in hall['roads']])
if __name__ == '__main__': main()
