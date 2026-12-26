"""How well a bus covers its drawing: the viewer's black silhouettes (orthographic) against the drawing's outline, pixel for pixel.
   python tools/test/bus_check.py bus12 OUTDIR [side,front,rear,top]     (the file server on 8765)
What stands out of the body and is left out of the drawing's outline (mirrors, wipers, aerials, the roof's units) is hidden."""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); bus, out = sys.argv[1:3]; J = json.load(open(os.path.join(H, '..', '..', 'bus', bus, 'blueprint_lines.json'))); V = sys.argv[3].split(',') if len(sys.argv) > 3 else ['side', 'front', 'rear', 'top']; W, Ht = 1400, 700
hide = J.get('hide', ['mirror', 'wiper', 'aerial', 'air_conditioner', 'roof_hatch', 'roof_fan', 'plate']); L = J['size']['length']; mid = J['size'].get('mid', 0)
subprocess.run(['node', os.path.join(H, 'bus_shots.js'), out] + ['sil_%s|{flat:"%s",sil:1,hide:%s,state:{bend:0}}' % (v, v, json.dumps(hide + J['views'][v].get('hide', []))) for v in V], env=dict(os.environ, BUS=bus, W=str(W), H=str(Ht)), check=True, stdout=subprocess.DEVNULL)
for v in V:
    m = np.array(Image.open(os.path.join(out, 'sil_%s.jpg' % v)).convert('L')) < 128; end = v in ('front', 'rear'); w = max((4.4 if end else L * 1.12) / (W / Ht), 3.4 if v == 'top' else 4) / 2 * (W / Ht); s = W / 2 / w
    p = np.array(J['views'][v]['outline']); cx = 0 if end else mid; cy = 0 if v == 'top' else 1.45; sg = -1 if v == 'rear' else 1; q = np.column_stack([W / 2 + sg * (p[:, 0] - cx) * s, Ht / 2 - (p[:, 1] - cy) * s]); d = Image.new('L', (W, Ht), 0); ImageDraw.Draw(d).polygon([tuple(z) for z in q], fill=1); d = np.array(d) > 0
    i, u = (m & d).sum(), (m | d).sum(); print('%s %-5s %.2f%%   too big %.2f%%   missing %.2f%%%s' % (bus, v, 100 * i / u, 100 * (m & ~d).sum() / d.sum(), 100 * (d & ~m).sum() / d.sum(), '   (the plan is worked out, not drawn)' if J['views'][v].get('derived') else ''))
    o = np.full((Ht, W, 3), 255, np.uint8); o[m & d] = (205, 210, 214); o[m & ~d] = (30, 90, 220); o[d & ~m] = (225, 30, 60); Image.fromarray(o).save(os.path.join(out, 'diff_%s.png' % v))
