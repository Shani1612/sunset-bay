"""What comes out through the body: tools/test/bvenv/bin/python tools/test/car_poke.py   Every part inside the car (cabin, lamps' insides, chassis, engine) must stay under the outer surface."""
import os, sys, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path[:0] = [os.path.join(R, 'car'), os.path.join(R, 'tools', 'test')]
import glb_read; CAR = os.environ.get('CAR', 'hatch')
if CAR == 'hatch': import shape as S; body = lambda p: S.body(p, False); FILE = 'car_parts.glb'
else: import hull; from spec import C; body = hull.get().F; FILE = CAR + '_parts.glb'
OUT = ('mirror', 'body/back_', 'wiper', 'antenna', 'plate', 'handle', 'badge', 'wheel_', 'upright', 'caliper', 'liner', 'grille', 'splitter', 'brake_lamp', 'reflector_', 'tow', 'glass/', 'spoiler', 'fuel_', 'diffuser', 'sensor', 'latch', 'fog', 'seal', 'window_trim') + (() if CAR == 'hatch' else ('mouth', 'step_', 'deflector', 'roof_rail', 'barn_', 'sports_bar', 'tail_bar', 'tail_pipe', 'exhaust/tip', 'taxi', 'cladding', 'slide_rail')); q = []
for n, p in glb_read.points(os.path.join(R, 'city', 'assets', 'car', FILE)).items():
    if any(o in n for o in OUT): continue
    p = p[p[:, 2] > .30]; p = p[::max(1, len(p) // 1500)]
    if CAR != 'hatch' and C.get('frame') == 'ladder' and len(p): p = p[p[:, 2] > hull.get().under(p[:, 0]) + .10]            # a ladder frame, its axle and its spare wheel hang below the body
    if CAR != 'hatch' and len(p): h_ = hull.get(); p = p[(p[:, 2] > h_.under(p[:, 0]) + .05) | (np.abs(np.abs(p[:, 0]) - hull.WB / 2) > h_.wheel)]            # between the wheels, lower than the sills: the suspension is there
    if len(p): d = body(p); i = d.argmax(); q.append((d[i], n, p[i]))
q = sorted(q, key=lambda r: -r[0]); bad = [r for r in q if r[0] > .006]
for d, n, p in bad: print('%-40s %5.1f mm out at (%.2f, %.2f, %.2f)' % (n, d * 1000, *p))
print('PASS' if not bad else '%d parts out' % len(bad)); sys.exit(bool(bad))
