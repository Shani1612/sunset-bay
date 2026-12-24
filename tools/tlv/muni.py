"""Tel Aviv municipality's measured buildings (raw-muni.json, muni_fetch.py), read into the game's metres: list of dicts g (outline), h (height in metres,
judged from the survey, the surface model and the storeys), k (storeys), year, name, kind, id."""
import json, math, os
import shapely
from shapely.geometry import Polygon
D = os.path.dirname(os.path.abspath(__file__)); kx = 111320 * math.cos(math.radians(32.0778))
KIND = {'מבנה רגיל', 'מבנה ציבור', 'מבנה בבנייה', 'לא ידוע', None}
def tall(a):                                                        # (the highest thing measured on this outline)
    v, d, dm, k = a['gova_simplex_2019'] or 0, a['dsm_max'] or 0, a['dsm_mean'] or 0, a['ms_komot'] or 0
    if v < 5 or (a['year'] or 0) >= 2019 or a['t_sug_mivne'] == 'מבנה בבנייה':       # (built since the survey: the surface models are later)
        if d > v * 1.12: v = d
        if dm > v * 1.08 and dm > 9: v = dm
    return v if v > 2.2 else 0
def height(a):
    v, d, dm, k = tall(a), a['dsm_max'] or 0, a['dsm_mean'] or 0, a['ms_komot'] or 0; s = k * 3.3 + 3 if k else 0
    if not v: return round(s if k <= 12 else 0, 1)                    # (storeys alone: believed for a low building; a tower is not built yet)
    if v > 20 and dm < .55 * v and (not k or v > s * 1.35 + 3): v = min(v, max(s, dm * 1.12 + 1))      # (a low building that took the height of a tower on it or beside it)
    if 3 <= k <= 14 and v < 48: v = min(v, max(k * 3.15 + 1 + (2.8 if a['t_amudim'] == 'כן' else 0), v - 2.7))      # (measured to the top of the stair house: the game puts that on the roof itself)
    return round(v, 1)
def load():
    R = []
    for f in json.load(open(D + '/raw-muni.json')):
        a = f['attributes']
        if a['t_sug_mivne'] not in KIND or not f.get('geometry'): continue
        r = [[((x - 34.7741) * kx, (32.0778 - z) * 110574) for x, z in q] for q in f['geometry']['rings'] if len(q) > 3]; h = height(a)
        if not r or not h: continue
        g = shapely.unary_union([Polygon(q).buffer(0) for q in r if not shapely.LinearRing(q).is_ccw] or [Polygon(r[0]).buffer(0)])      # (north is -z here: outer rings turn the other way)
        in_ = [Polygon(q).buffer(0) for q in r if shapely.LinearRing(q).is_ccw]
        if in_ and g.area > 1: g2 = g.difference(shapely.unary_union(in_)); g = g2 if g2.area > .2 * g.area else g
        if g.area < 12: continue
        R.append(dict(g=g, h=h, k=a['ms_komot'] or 0, year=a['year'] or 0, name=(a['shem_mivne'] or '').strip(), kind=a['t_sug_mivne'], id='m%d' % a['oid_mivne'], raw=a))
    return R
