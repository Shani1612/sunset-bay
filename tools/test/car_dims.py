"""A car's sizes, measured on the built model: CAR=city tools/test/bvenv/bin/python tools/test/car_dims.py   Fails when one is out of its range.
Against the sizes the drawing gives (car/<name>/lines.py SIZE, spec.py): length, width, height, wheelbase, track, wheel, the gap from tyre to arch (2-4 cm), the clearance."""
import os, sys, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path[:0] = [os.path.join(R, 'car'), os.path.join(R, 'tools', 'test')]
import glb_read; from spec import C, CAR; from pts import XF, XR, YF, YR, RW
SIZE = (4.37, 1.79, 1.45, 2.64) if CAR == 'hatch' else __import__('hull').M.SIZE
P = glb_read.points(os.path.join(R, 'city', 'assets', 'car', 'car_parts.glb' if CAR == 'hatch' else CAR + '_parts.glb')); real = C.get('real', {}); bad = 0
body = np.vstack([p for n, p in P.items() if n.startswith(('body/', 'door_', 'glass/', 'headlamp', 'taillamp')) and not any(k in n for k in ('antenna', 'mirror', 'plate', 'wiper', 'taxi', 'step_', 'roof_rail', 'sensor', 'snorkel'))]); tyre = {k: P['wheel_%s/tire' % k] for k in ('FL', 'FR', 'RL', 'RR')}; mid = {k: (p.min(0) + p.max(0)) / 2 for k, p in tyre.items()}
low = min((p[:, 2].min(), n) for n, p in P.items() if not n.startswith(('wheel_', 'upright', 'rear_axle', 'lower_arm', 'door_', 'taxi')))


def row(name, v, want, tol, unit='m'):
    global bad
    lo, hi = (want - tol, want + tol) if np.isscalar(want) else want; ok = lo - 1e-9 <= v <= hi + 1e-9; bad += not ok; k = 1000 if unit == 'mm' else 1; print('%-28s %8.3f %-3s wanted %.3f to %.3f  %s' % (name, v * k, unit, lo * k, hi * k, 'ok' if ok else 'OUT'))


row('length', np.ptp(body[:, 0]), SIZE[0], .02); row('width (without mirrors)', np.ptp(body[:, 1]), SIZE[1], .02); row('height', body[:, 2].max(), SIZE[2], .02); row('wheelbase', mid['FL'][0] - mid['RL'][0], SIZE[3], .01)
row('track, front', mid['FL'][1] - mid['FR'][1], real.get('track_f', 2 * YF), .015); row('track, rear', mid['RL'][1] - mid['RR'][1], real.get('track_r', 2 * YR), .015); row('wheel, diameter', np.ptp(tyre['FL'][:, 2]), 2 * C['tyre']['r'], .008)
for k, x in (('FL', XF), ('RL', XR)):
    s = np.vstack([p for n, p in P.items() if n in ('body/fender_L', 'body/side_L', 'body/cladding_L', 'body/bumper_front', 'body/bumper_rear', 'door_RL/skin')]); d = np.hypot(s[:, 0] - x, s[:, 2] - RW); m = (s[:, 2] > RW + .12) & (np.abs(s[:, 0] - x) < .3) & (s[:, 1] > SIZE[1] / 2 - .13); row('gap tyre to arch, ' + ('front' if k == 'FL' else 'rear'), np.percentile(d[m], .5) - C['tyre']['r'], (.02, .04), 0, 'mm')
row('ground clearance (%s)' % low[1], low[0], real.get('clearance', (.12, .24)), .03)
print('PASS' if not bad else '%d OUT' % bad); sys.exit(bool(bad))
