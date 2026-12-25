"""Real hatchbacks to measure the body against: four views each, to scale.
python car/blueprints.py: fetches the drawings (kept out of the repository, in car/.cache/blueprints), and writes what is
measured from them, the outlines in metres, to car/blueprints.json. The viewer shows the drawings if they are there, or else the outlines."""
import os, json, base64, subprocess, sys, urllib.request, numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage.measure import find_contours, approximate_polygon
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '.cache', 'blueprints'); CDN = 'https://cdn.prod.website-files.com/5b44edefca321a1e2d0c2aa6/'
CARS = {'A': ('674ccb148ff2eac84c9a1701_Dimensions-Transport-Compact-Cars-Volkswagen-Golf-Dimensions.svg', 2.636),          # the file, the wheelbase
        'B': ('66d77067d13f216833851222_Dimensions-Transport-Compact-Cars-Toyota-Corolla-Hatchback-Dimensions.svg', 2.640),
        'C': ('674328705a277004f8cde7c5_Dimensions-Transport-Compact-Cars-Mazda3-Hatchback-Dimensions.svg', 2.725)}
JS = "const {chromium}=require('playwright'),fs=require('fs');(async()=>{const b=await chromium.launch(),D=process.argv[1];for(const n of ['A','B','C']){const p=await b.newPage({viewport:{width:4000,height:2800},javaScriptEnabled:false});await p.setContent('<body style=\"margin:0\"><img style=\"width:4000px\" src=\"data:image/svg+xml;base64,'+fs.readFileSync(D+'/'+n+'.svg').toString('base64')+'\">');await p.waitForTimeout(500);await p.screenshot({path:D+'/'+n+'.png'});await p.close();}await b.close();})();"


def views(ink):
    """The four drawings on the sheet, as boxes (r0, c0, r1, c1)."""
    lab, _ = nd.label(nd.binary_dilation(ink, iterations=3)); B = [(b[0].start, b[1].start, b[0].stop, b[1].stop) for b in nd.find_objects(lab)]
    B = [b for b in B if b[2] - b[0] > 500 and b[3] - b[1] > 600]; g = lambda left, up: [b for b in B if (b[1] < 1000) == left and (b[0] < 900) == up][0]
    return dict(side=g(1, 1), front=g(0, 1), top=g(1, 0), rear=g(0, 0))


def solid(a, cut):
    """Filled silhouette; the dashed ground line is taken off and the tyres closed again. Also the tyres' middles."""
    a = a.copy(); mid = []
    if cut:
        r = a.shape[0] - cut - 1; a[r + 1:] = False; l, k = nd.label(a[r - 1]); c = [(q.min(), q.max()) for q in (np.nonzero(l == i)[0] for i in range(1, k + 1))]; i = 0
        while i < len(c) - 1:
            if 60 < c[i + 1][1] - c[i][0] < 240: a[r - 1:r + 1, c[i][0]:c[i + 1][1]] = True; mid.append((c[i][0] + c[i + 1][1]) / 2); i += 2
            else: i += 1
    l, _ = nd.label(~np.pad(a, 4)); return ~(l == l[0, 0]), mid


def main():
    os.makedirs(D, exist_ok=True)
    for n, (f, _) in CARS.items():
        p = os.path.join(D, n + '.svg')
        if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(CDN + f, headers={'User-Agent': 'car-blueprints/1.0'}), timeout=40).read())
    subprocess.run(['node', '-e', JS, D], check=True, env=dict(os.environ, NODE_PATH='/opt/node22/lib/node_modules')); out = {}
    for n, (_, wb) in CARS.items():
        im = np.asarray(Image.open(os.path.join(D, n + '.png')).convert('L')).astype(float); ink = nd.binary_dilation(im < 200); V = views(ink); out[n] = {}; m = x0 = None
        for v in ('side', 'top', 'front', 'rear'):
            b = V[v]; s_ = slice(b[0] - 6, b[2] + 6), slice(b[1] - 6, b[3] + 6); s, mid = solid(ink[s_], 0 if v == 'top' else 24); h, w = ink[s_].shape
            if v == 'side': m = wb / (mid[1] - mid[0]); x0 = (mid[0] + mid[1]) / 2
            u0 = x0 if v in ('side', 'top') else w / 2; r0 = h / 2 if v == 'top' else h - 12        # where the drawing's own zero is
            c = max(find_contours(s.astype(float), .5), key=len) - 4; c = approximate_polygon(c, 2); out[n][v] = dict(box=[round(float(q), 4) for q in ((0 - u0) * m, (r0 - h) * m, (w - u0) * m, r0 * m)], line=[[round(float((q[1] - u0) * m), 3), round(float((r0 - q[0]) * m), 3)] for q in c])
            al = np.clip((235 - im[s_]) / 90, 0, 1) * 255; Image.fromarray(np.dstack([np.full((h, w), 190), np.full((h, w), 0), np.full((h, w), 40), al]).astype(np.uint8)).save(os.path.join(D, '%s_%s.png' % (n, v)))
        print(n, {v: len(o['line']) for v, o in out[n].items()})
    json.dump(out, open(os.path.join(HERE, 'blueprints.json'), 'w'), separators=(',', ':'))


if __name__ == '__main__': main()
