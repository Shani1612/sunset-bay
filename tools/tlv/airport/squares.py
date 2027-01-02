"""Square by square (500 m): what the map has there and what stands in the game; written to AIRPORT_SQUARES.md.   python squares.py
'seen': the squares whose picture from above was set beside the satellite's (squares_seen.json: {"i_j": "what was found"})."""
import collections as C, json, os, pickle
import numpy as np, shapely
from shapely.geometry import box
import ap, surf
NAMES = [('איילון', 0, 1500, 2000, 4200), ('מחלף קיבוץ גלויות', 700, 2900, 1700, 3800), ('מחלף שפירים', 3500, 5500, 5000, 6900), ('אור יהודה', 6000, 4300, 8600, 6600), ('יהוד', 9000, 4300, 12400, 6400), ('טרמינל 3', 8800, 7800, 9700, 8900), ('טרמינל 1', 11000, 8900, 11900, 9500), ('איירפורט סיטי', 12400, 9200, 13700, 10500), ('לוד', 9500, 10800, 12600, 13500), ('שוהם', 14000, 9500, 16500, 12500), ('כפר טרומן', 13600, 8200, 14800, 9300)]
def main():
    E = ap.raw('net'); R = ap.region()[1]; shapely.prepare(R); P = pickle.load(open(os.path.join(ap.RAW, 'props.pkl'), 'rb')); err = pickle.load(open(os.path.join(ap.RAW, 'check.pkl'), 'rb'))['err']
    F = os.path.join(ap.TLV, 'airport', 'squares_seen.json'); seen = json.load(open(F)) if os.path.exists(F) else {}; cells = surf.cells(); at = lambda x, z: (int(x // 500), int(z // 500)); B = C.Counter()
    for r, g in ap.layer('building'):
        if not g.is_empty:
            c = g.representative_point()
            if R.contains(c) and g.area >= 12: B[at(c.x, c.y)] += 1
    ER = C.Counter(at(x, z) for L in err.values() for x, z, *_ in L); IX = {(i, j): n for i, j, n in json.load(open(os.path.join(ap.OUT, 'index.json.txt')))['c']} if os.path.exists(os.path.join(ap.OUT, 'index.json.txt')) else {}
    LS = [shapely.LineString(e['P']) for e in E]; T = shapely.STRtree(LS); rows = []; tot = C.Counter()
    for i, j in cells:
        b = box(i * 500, j * 500, i * 500 + 500, j * 500 + 500); km = [0, 0]
        for k in T.query(b, 'intersects'): km[E[k]['k'] == 'rail'] += LS[k].intersection(b).length / 1000
        p = P.get((i, j), {}); n = lambda *k: sum(len(p.get(q, [])) for q in k); have, put = B[i, j], IX.get((i, j), 0); cx, cz = i * 500 + 250, j * 500 + 250; nm = next((a for a, x0, z0, x1, z1 in NAMES if x0 <= cx <= x1 and z0 <= cz <= z1), '')
        ok = not ER[i, j] and (j <= 3 or put >= have * .93 - 2);      # (up to z = 2000 some of the houses are the old city's own)
        s = seen.get(f'{i}_{j}'); tot['ok' if ok else 'bad'] += 1; tot['seen'] += bool(s); tot['have'] += have; tot['put'] += put
        rows.append(f"| {i},{j} | {nm} | {km[0]:.1f} | {km[1]:.1f} | {have} / {put} | {n('tree')} | {n('lamp', 'sig', 'stop', 'sign', 'gantry')} | {n('pylon', 'pole', 'fence', 'wire')} | {ER[i, j]} | {'✔' if ok else '✗'} | {s or ''} |")
    o = f"""# The squares of the airport's world (500 x 500 m)
Made by `tools/tlv/airport/squares.py`; the square i,j is from x = 500 i, z = 500 j (metres from the game's zero). In `?studio=airport` the field "משבצת" goes to it.
**Built** (✔): every road and railway the map has is laid there with 0 errors in `check.py`, and the map's houses stand (a few are left out by rule: on a road, or too small). **Seen**: its picture from above was set beside the satellite's.
Squares {len(cells)}, built {tot['ok']}, not yet {tot['bad']}, seen {tot['seen']}. Houses in the map {tot['have']}, in the game {tot['put']}.

| i,j | place | roads km | rail km | houses map / game | trees | lamps, lights, signs, stops | pylons, poles, fences | errors | built | seen |
|---|---|---|---|---|---|---|---|---|---|---|
"""
    open(os.path.join(ap.ROOT, 'AIRPORT_SQUARES.md'), 'w').write(o + '\n'.join(rows) + '\n'); print(dict(tot)); print([r for r in rows if '✗' in r][:20])
if __name__ == '__main__': main()
