"""Another car's drawing (its .svg in car/.cache/blueprints/) cut into its four views and set to scale: python car/sheet.py NAME [--look VIEW OUT.png [x0 y0 x1 y1]]
The scale is the wheelbase's, the overhangs, the width and the height are then stretched to the written measurements. car/<name>/lines.py gives the
lines their names (numbers in the sheet); the result goes to car/<name>/blueprint_lines.json. x forward from the middle of the wheelbase, y left, z up."""
import os, sys, json, importlib.util, numpy as np
from blueprint_lines import load, simplify, dense
HERE = os.path.dirname(os.path.abspath(__file__))


def names(car): s = importlib.util.spec_from_file_location('l_' + car, os.path.join(HERE, car, 'lines.py')); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def views(R):
    """Which lines belong to which view: the four heaps of lines on the sheet."""
    B = np.array([np.r_[q.min(0), q.max(0)] for q in R]); n = len(R); lab = np.arange(n); ok = np.array([len(q) > 2 or np.ptp(q, 0).max() < 60 for q in R])
    for i in range(n):
        for j in range(i):
            if ok[i] and ok[j] and (B[i, :2] <= B[j, 2:] + .5).all() and (B[j, :2] <= B[i, 2:] + .5).all():
                a, b = lab[i], lab[j]
                if a != b: lab[lab == max(a, b)] = min(a, b)
    G = sorted((np.nonzero(lab == k)[0] for k in np.unique(lab)), key=len)[::-1][:4]; W = [np.ptp(np.vstack([R[i] for i in g]), 0) for g in G]; o = {}
    wide = sorted([g for g in range(4)], key=lambda g: -W[g][0]); long_, short = wide[:2], wide[2:]
    ang = lambda g: sum(1 for i in G[g] if len(R[i]) > 20 and abs(np.ptp(R[i][:, 0]) - np.ptp(R[i][:, 1])) < .4 and np.ptp(R[i][:, 0]) > 40)
    long_.sort(key=lambda g: -ang(g)); o['side'], o['top'] = G[long_[0]], G[long_[1]]; o['a'], o['b'] = G[short[0]], G[short[1]]; return o


def wheels(R, I):
    """The two tyres of the side view: (centre, radius)."""
    c = [((q.min(0) + q.max(0)) / 2, np.ptp(q[:, 0]) / 2) for q in (R[i] for i in I) if len(q) > 20 and abs(np.ptp(q[:, 0]) - np.ptp(q[:, 1])) < .5 and np.ptp(q[:, 0]) > 45]; r = max(q for _, q in c); a = [p for p, q in c if q > r * .93]; x = sorted(a, key=lambda p: p[0]); return x[0], x[-1], r


def faces(R, I, ext=1.2, least=1.5):
    """The drawing's cells: every closed patch between its lines, the largest first (open lines are drawn out a little at both ends so that they meet)."""
    from shapely.geometry import LineString; from shapely.ops import unary_union, polygonize
    L = []
    for i in I:
        q = R[i]; q = q[np.r_[True, np.hypot(*np.diff(q, axis=0).T) > 1e-4]]
        if len(q) < 2: continue
        if np.hypot(*(q[0] - q[-1])) > .3: a, b = q[0] - q[1], q[-1] - q[-2]; q = np.vstack([q[0] + a / np.hypot(*a) * ext, q, q[-1] + b / np.hypot(*b) * ext])
        else: q = np.vstack([q, q[:1]])
        L.append(LineString(q).simplify(.01))
    return sorted((p for p in polygonize(unary_union(L)) if p.area > least), key=lambda p: -p.area)


def main():
    car = sys.argv[1]; R = load(os.path.join(HERE, '.cache', 'blueprints', car + '.svg')); V = views(R); a, b, r = wheels(R, V['side'])
    if '--look' in sys.argv:
        from PIL import Image, ImageDraw, ImageFont
        k = sys.argv.index('--look'); v, out = sys.argv[k + 1:k + 3]; I = V[v]; w = [float(q) for q in sys.argv[k + 3:k + 7]]; P = np.vstack([R[i] for i in I]); lo, hi = P.min(0), P.max(0); w = w or [0, 0, 1, 1]; l2 = lo + (hi - lo) * w[:2]; h2 = lo + (hi - lo) * w[2:]; s = 1900 / (h2 - l2)[0]; T = lambda q: (q - l2) * s + 20; im = Image.new('RGB', (1940, int((h2 - l2)[1] * s) + 40), 'white'); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15); import colorsys; used = []
        for n, i in enumerate(I):
            c = tuple(int(255 * z) for z in colorsys.hsv_to_rgb(n * .381966 % 1, 1, .72)); q = T(R[i]); d.line([tuple(z) for z in q], fill=c, width=2)
            e = dense(q, 6) if len(q) > 1 else q; e = e[(e > 5).all(1) & (e < np.array(im.size) - 25).all(1)]
            if len(e): m = max(e, key=lambda z: min([np.hypot(*(z - u)) for u in used] + [60])); used.append(m); d.rectangle([m[0] - 1, m[1] - 1, m[0] + 9 * len(str(i)) + 2, m[1] + 15], fill='white'); d.text(tuple(m), str(i), fill=c, font=f)
        im.save(out); print(im.size, len(I)); return
    if '--faces' in sys.argv:                               # the cells, numbered
        from PIL import Image, ImageDraw, ImageFont; import colorsys
        k = sys.argv.index('--faces'); v, out = sys.argv[k + 1:k + 3]; G = faces(R, V[v]); P = np.vstack([R[i] for i in V[v]]); w = [float(q) for q in sys.argv[k + 3:k + 7]] or [0, 0, 1, 1]; lo, hi = P.min(0), P.max(0); l2, h2 = lo + (hi - lo) * w[:2], lo + (hi - lo) * w[2:]; s = 1900 / (h2 - l2)[0]; T = lambda q: [tuple(z) for z in (np.asarray(q) - l2) * s + 20]; im = Image.new('RGB', (1940, int((h2 - l2)[1] * s) + 40), 'white'); d = ImageDraw.Draw(im); f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 17)
        for n, p in enumerate(G): c = tuple(int(255 * z) for z in colorsys.hsv_to_rgb(n * .381966 % 1, .45, 1)); d.polygon(T(p.exterior.coords), fill=c, outline=(60, 60, 60))
        for n, p in enumerate(G): q = T([p.representative_point().coords[0]])[0]; d.text((q[0] - 8, q[1] - 9), str(n), fill='black', font=f)
        im.save(out); print(im.size, len(G)); return
    print({v: len(I) for v, I in V.items()}, 'wheels', a.round(1), b.round(1), r.round(1), [round(float(np.ptp(np.vstack([R[i] for i in V[v]]), 0)[0] / (b[0] - a[0]) if v != 'none' else 0), 4) for v in V])
    M = names(car); LEN, WID, HIGH, WB = M.SIZE; O = {v: R[M.OUT[v]] for v in M.OUT}; m = WB / (b[0] - a[0]); s = O['side']; mid = (a[0] + b[0]) / 2; fx = getattr(M, 'FACE', 1)              # FACE: the car looks to the right (1) or to the left
    zero = max(a[1], b[1]) + r; kz = HIGH / ((zero - s[:, 1].min() if not hasattr(M, 'ROOF') else zero - R[M.ROOF][:, 1].min()) * m); k = (LEN - WB) / ((np.ptp(s[:, 0]) - (b[0] - a[0])) * m)
    X = lambda u, q=mid: (lambda e: np.where(np.abs(e) > WB / 2, np.sign(e) * (WB / 2 + (np.abs(e) - WB / 2) * k), e))((u - q) * m * fx); t = O['top']; ts = R[M.BODY_TOP] if hasattr(M, 'BODY_TOP') else t; y0 = (ts[:, 1].min() + ts[:, 1].max()) / 2; ky = WID / (np.ptp(ts[:, 1]) * m); off = mid + (t[:, 0].max() - s[:, 0].max() + t[:, 0].min() - s[:, 0].min()) / 2
    def end(v): q = O[v]; w = R[M.BODY[v]] if hasattr(M, 'BODY') else q; c = (q[:, 0].min() + q[:, 0].max()) / 2; ze = q[:, 1].max(); sg = 1; return lambda p: np.column_stack([(p[:, 0] - c) * m * ky, (ze - p[:, 1]) * m * kz])
    T = dict(side=lambda q: np.column_stack([X(q[:, 0]), (zero - q[:, 1]) * m * kz]), top=lambda q: np.column_stack([X(q[:, 0], off), (y0 - q[:, 1]) * m * ky]), front=end('front'), rear=end('rear')); print('stretched: overhangs %.2f%%, height %.2f%%, width %.2f%%; tyre radius %.3f' % ((k - 1) * 100, (kz - 1) * 100, (ky - 1) * 100, r * m * kz))
    out = dict(size=dict(length=LEN, width=WID, height=HIGH, wheelbase=WB), wheel=round(float(r * m * kz), 4), stretch=[round(float(q), 5) for q in (m, k, kz, ky)], views={v: dict(outline=simplify(T[v](O[v])), lines={n: simplify(T[v](np.vstack([R[j] for j in i]) if isinstance(i, tuple) else R[i])) for n, i in M.LINES[v].items()}) for v in M.OUT})
    json.dump(out, open(os.path.join(HERE, car, 'blueprint_lines.json'), 'w'), separators=(',', ':')); print({v: (T[v](O[v]).min(0).round(3).tolist(), T[v](O[v]).max(0).round(3).tolist()) for v in M.OUT})


if __name__ == '__main__': main()
