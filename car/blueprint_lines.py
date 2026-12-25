"""The drawing the body is built from, as lists of points in metres: python car/blueprint_lines.py [the drawing as a picture].
The sheet has four views (side, front, rear, top) of one five-door hatchback: 4.37 long, 1.79 wide, 1.45 high, wheelbase 2.64.
Each view is cut out and stretched to the measurements written on it; the outline and the inner lines go to car/blueprint_lines.json.
The lines come from the sheet's own curves (their middles; a drawn line is about 2 cm thick), and the picture is a check on them: its pink
line is found, and the distance between the two outlines is printed and kept in the file. The sheet itself is not in the repository.
x forward from the middle of the wheelbase, y left, z up from the ground."""
import os, re, sys, json, numpy as np, xml.etree.ElementTree as ET
HERE = os.path.dirname(os.path.abspath(__file__)); SVG = os.path.join(HERE, '.cache', 'blueprints', 'B.svg')
LEN, WID, HIGH, WB = 4.37, 1.79, 1.45, 2.64
NUM = re.compile(r'[A-Za-z]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?')
OUT = dict(side=309, top=310, front=308, rear=307)       # the outlines' places in the sheet
LINES = dict(
    side=dict(roof=214, windscreen=215, tailgate_glass=207, surround=205, lid=206, glass_edge=208, gutter=213, window_outer=227, window_inner=228, belt=229, window_nose=231,
              pillar_b_rear=223, pillar_b_line=221, pillar_b_front=224, pillar_c_front=219, pillar_c_rear=220, pillar_a_rear=233, pillar_a_front=232, door_split=222,
              crease=52, shoulder=51, sill_line=54, scallop=55, sill=53, arch_line_front=47, arch_line_rear=48, handle_front=234, handle_rear=237, mirror=225, mirror_foot=226,
              tail_lamp=200, tail_lamp_inner=50, bumper_rear=49, head_lamp=245, head_lamp_inner=57, head_lamp_bar=58, head_lamp_end=246, nose_strip=249, fog=242, bumper_front=56, antenna=204),
    top=dict(outline_rear=303, bumper_step=295, lid=251, surround=293, glass_edge=302, spoiler_edge=294, gutter=292, tail_lamp=296, shoulder=268, roof_line=254, windscreen=300, windscreen_top=299,
             window_outer=265, window_inner=262, pillar_b_rear=257, pillar_b_line=264, pillar_b_front=258, pillar_c_rear=256, pillar_c_front=255, pillar_a_rear=260, pillar_a_front=259, door_front=263,
             mirror=266, mirror_foot=267, bonnet=301, bonnet_crease=62, head_lamp=252, head_lamp_inner=60, nose_strip=304, antenna=298),
    front=dict(roof=107, roof_front=110, glass=108, windscreen=109, bonnet=111, nose_strip=115, bonnet_crease=39, grille_and_lamps=114, head_lamp_inner=38, mouth=121, mouth_low=112, lip=113, bumper=35, bumper_side=34,
               fog=116, mirror=117, plate=127, wheel=120),
    rear=dict(body=75, surround=77, spoiler_low=74, glass_frame=73, glass=72, lid_top=82, lamps_lid=81, tail_lamp=28, bumper_low=80, diffuser=88, crease=27, reflector=90, plate=103, step=24, wheel=87))


def path(d, n=14):
    t = NUM.findall(d); i = 0; p = st = np.zeros(2); out = []; cur = []; c2 = cmd = None
    def g(k):
        nonlocal i; r = np.array([float(q) for q in t[i:i + k]]); i += k; return r
    while i < len(t):
        if t[i].isalpha(): cmd = t[i]; i += 1
        rel = cmd.islower(); C = cmd.upper(); o = p if rel else np.zeros(2); keep = None
        if C == 'M':
            if cur: out.append(np.array(cur))
            p = st = o + g(2); cur = [p]; cmd = 'l' if rel else 'L'
        elif C == 'L': p = o + g(2); cur.append(p)
        elif C == 'H': p = np.array([g(1)[0] + o[0], p[1]]); cur.append(p)
        elif C == 'V': p = np.array([p[0], g(1)[0] + o[1]]); cur.append(p)
        elif C in 'CS':
            a = o + g(2) if C == 'C' else p if c2 is None else 2 * p - c2; b = o + g(2); e = o + g(2); s = np.linspace(0, 1, n + 1)[1:, None]
            cur += list((1 - s) ** 3 * p + 3 * s * (1 - s) ** 2 * a + 3 * s * s * (1 - s) * b + s ** 3 * e); p = e; keep = b
        elif C == 'Z': cur.append(st); p = st
        c2 = keep
    return out + ([np.array(cur)] if cur else [])


def load(f):
    R = []
    for e in ET.parse(f).getroot().iter():
        k = e.tag.split('}')[1]; v = lambda *q: [float(e.get(z)) for z in q]
        if k == 'path' and e.get('stroke'): R += path(e.get('d'))
        elif k == 'line': R.append(np.array([v('x1', 'y1'), v('x2', 'y2')]))
        elif k == 'polyline': R.append(np.array([float(q) for q in re.findall(r'[-\d.]+', e.get('points'))]).reshape(-1, 2))
    return R


def scales(R):
    """For every view the way from the sheet to metres. The scale is the wheelbase's; the overhangs, the width and the height are then stretched to the written numbers (under 1%)."""
    c = [((q.min(0) + q.max(0)) / 2)[0] for q in R if len(q) > 20 and q[:, 1].max() < 262 and abs(np.ptp(q[:, 0]) - 83.3) < .3 and abs(np.ptp(q[:, 1]) - 83.3) < .3]; a, b = min(c), max(c); m = WB / (b - a); o = R[OUT['side']]
    f = LEN - WB; k = f / ((np.ptp(o[:, 0]) - (b - a)) * m); mid = (a + b) / 2; roof = R[LINES['side']['roof']][:, 1].min(); zero = o[:, 1].max(); kz = HIGH / ((zero - roof) * m); side_ = R[LINES['top']['shoulder']]; t = R[OUT['top']]; y0 = (t[:, 1].min() + t[:, 1].max()) / 2; ky = WID / 2 / ((y0 - side_[:, 1].min()) * m)
    def X(u): u = (u - mid) * m; h = WB / 2; return np.where(np.abs(u) > h, np.sign(u) * (h + (np.abs(u) - h) * k), u)
    fr, re_ = R[OUT['front']], R[OUT['rear']]; cy = (fr[:, 0].min() + fr[:, 0].max()) / 2
    print('one unit %.5f m; between the wheels %.4f m; stretched: overhangs %.2f%%, height %.2f%%, width %.2f%%' % (m, (b - a) * m, (k - 1) * 100, (kz - 1) * 100, (ky - 1) * 100))
    return dict(side=lambda q: np.column_stack([X(q[:, 0]), (zero - q[:, 1]) * m * kz]), top=lambda q: np.column_stack([X(q[:, 0]), (y0 - q[:, 1]) * m * ky]),
                front=lambda q: np.column_stack([(q[:, 0] - cy) * m * ky, (fr[:, 1].max() - q[:, 1]) * m * kz]), rear=lambda q: np.column_stack([(q[:, 0] - cy) * m * ky, (re_[:, 1].max() - q[:, 1]) * m * kz])), (m, k, kz, ky)


def simplify(p, e=.0006):
    from skimage.measure import approximate_polygon
    return [[round(float(a), 4), round(float(b), 4)] for a, b in approximate_polygon(np.asarray(p), e)]


def dense(O, step=.002):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(O, axis=0), axis=1))]; s = np.arange(0, d[-1], step); return np.column_stack([np.interp(s, d, O[:, i]) for i in (0, 1)])


def picture(f, V):
    """The pink line in the picture: each view's outline, its middle, against the sheet's own curve."""
    from PIL import Image; from scipy import ndimage as nd; from skimage.measure import find_contours; from scipy.spatial import cKDTree
    a = np.asarray(Image.open(f).convert('RGB')).astype(float); w = a.min(2) > 250; rows = np.nonzero(w.mean(1) > .5)[0]; a = a[rows[0]:rows[-1] + 1]; pink = np.clip((255 - a[:, :, 1]) / (255 - 104.), 0, 1) * (a[:, :, 0] > 200); lab, n = nd.label(nd.binary_dilation(pink > .3, iterations=1)); H = {}
    B = sorted((b for b in nd.find_objects(lab) if b[0].stop - b[0].start > 120 and b[1].stop - b[1].start > 200), key=lambda b: (b[0].start > 330, b[1].start)); r = {}
    for b, n in zip(B, ('side', 'front', 'top', 'rear')):
        s = slice(max(b[0].start - 6, 0), b[0].stop + 6), slice(max(b[1].start - 6, 0), b[1].stop + 6); q = pink[s]; O = V[n]; big = nd.zoom(q, 4, order=1) > .5
        ex = nd.label(~np.pad(big, 1))[0]; out = ex == ex[0, 0]
        if n != 'top': low = np.nonzero(~out.all(1))[0].max(); out[low - 16:] = True                                       # the dashed ground line, and with it the last of the tyres
        l, _ = nd.label(~out); out = l != np.argmax(np.bincount(l.ravel())[1:]) + 1; c = max(find_contours((~out).astype(float), .5), key=len)[:, ::-1]; half = 1.65 * (np.ptp(c[:, 0])) / (np.ptp(O[:, 0]) / .00766 + 3.25)
        lo, hi = c.min(0) + half, c.max(0) - half; Olo, Ohi = O.min(0), O.max(0); k = (Ohi[0] - Olo[0]) / (hi[0] - lo[0]); p = np.column_stack([(c[:, 0] - lo[0]) * k + Olo[0], Ohi[1] - (c[:, 1] - lo[1]) * k])
        P = dense(O); g = p[p[:, 1] > .06] if n != 'top' else p; e = cKDTree(P).query(g)[0] - half * k; r[n] = [round(float(np.abs(e).mean() * 1000), 1), round(float(np.percentile(np.abs(e), 98) * 1000), 1)]; print('picture %-6s one pixel %.1f mm; off the curve %.1f mm on average, 98%% within %.1f mm' % (n, k * 4000, *r[n]))
    return r


def main():
    R = load(SVG); V, k = scales(R); out = dict(size=dict(length=LEN, width=WID, height=HIGH, wheelbase=WB), stretch=[round(float(q), 5) for q in k], views={})
    O = {v: V[v](R[i]) for v, i in OUT.items()}
    for v in OUT: out['views'][v] = dict(outline=simplify(O[v]), lines={n: simplify(V[v](R[i])) for n, i in LINES[v].items()})
    if len(sys.argv) > 1: out['picture_mm'] = picture(sys.argv[1], O)
    json.dump(out, open(os.path.join(HERE, 'blueprint_lines.json'), 'w'), separators=(',', ':')); print({v: (len(q['outline']), len(q['lines'])) for v, q in out['views'].items()}, {v: (O[v].min(0).round(3).tolist(), O[v].max(0).round(3).tolist()) for v in O})


if __name__ == '__main__': main()
