# The marina's breakwater and north quay, which the game's one-shoreline-a-row coast leaves out: the land of OpenStreetMap's coast line that lies
# seaward of that shoreline. Run from the repo root (shapely): python3 city/graphics/make_marina.py -> city/assets/graphics/marina.json.txt (metres)
import json
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
I = json.load(open('city/assets/tlv/index.json.txt')); Z0, Z1 = -1200, -760
L = max(([(x / 10, z / 10) for x, z in c] for c in I['coast']), key=lambda c: sum(Z0 < z < Z1 for _, z in c))
i = [k for k, p in enumerate(L) if Z0 < p[1] < Z1]; S = L[i[0]:i[-1] + 1]
land = Polygon([(-300, S[0][1])] + S + [(-300, S[-1][1])]).buffer(0)
def shore(z):
    b = None
    for a, c in zip(L, L[1:]):
        if (a[1] > z) != (c[1] > z):
            x = a[0] + (c[0] - a[0]) * (z - a[1]) / (c[1] - a[1]); b = x if b is None or x > b else b
    return b
zs = [z for z in range(-1195, -760, 5)]; main = Polygon([(shore(z) + .5, z) for z in zs if shore(z) is not None] + [(-200, zs[-1]), (-200, zs[0])]).buffer(0)
ex = land.difference(main).buffer(-.6).buffer(.6); G = [g for g in getattr(ex, 'geoms', [ex]) if g.area > 40]
basin = [Polygon([(x / 10, z / 10) for x, z in w['o']]) for w in I['water']]; basin = [b for b in basin if 30000 < b.area < 34000 and b.bounds[1] < -1100][0]
sea = box(-900, -1250, -300, -700).difference(land)
out = [[round(v, 1) for p in g.exterior.simplify(.3).coords[:-1] for v in p] for g in G]
# the rocks: along the breakwater's outer side, a piece every 11 m, pointing along it
rocks = []
for g in G:
    r = LineString(g.exterior.simplify(1.5).coords); n = int(r.length / 11)
    for k in range(n):
        a, b = r.interpolate(k * 11), r.interpolate(k * 11 + 1); dx, dz = b.x - a.x, b.y - a.y
        q = [(a.x + s * dz * 5, a.y - s * dx * 5) for s in (1, -1)]
        for x, z in q:
            from shapely.geometry import Point
            p = Point(x, z)
            if sea.contains(p) and basin.distance(p) > 6 and main.distance(p) > 4: rocks.append([round(x, 1), round(z, 1), round(dx, 3), round(dz, 3)])
json.dump({'src': 'OpenStreetMap contributors (ODbL)', 'quay': out, 'rocks': rocks, 'basin': [round(v, 1) for p in basin.exterior.simplify(1).coords[:-1] for v in p]}, open('city/assets/graphics/marina.json.txt', 'w'), separators=(',', ':'))
print(len(G), [round(g.area) for g in G], len(rocks))
