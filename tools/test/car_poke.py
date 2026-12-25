"""What comes out through the body: tools/test/bvenv/bin/python tools/test/car_poke.py   Every part inside the car (cabin, lamps' insides, chassis, engine) must stay under the outer surface."""
import os, sys, numpy as np
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path[:0] = [os.path.join(R, 'car'), os.path.join(R, 'tools', 'test')]
import glb_read, shape as S
OUT = ('mirror', 'wiper', 'antenna', 'plate', 'handle', 'badge', 'wheel_', 'upright', 'caliper', 'liner', 'grille', 'splitter', 'brake_lamp', 'reflector_', 'tow', 'glass/', 'spoiler', 'fuel_', 'diffuser', 'sensor', 'latch', 'fog', 'seal', 'window_trim'); q = []
for n, p in glb_read.points(os.path.join(R, 'city', 'assets', 'car', 'car_parts.glb')).items():
    if any(o in n for o in OUT): continue
    p = p[p[:, 2] > .30]; p = p[::max(1, len(p) // 1500)]
    if len(p): d = S.body(p, False); i = d.argmax(); q.append((d[i], n, p[i]))
q = sorted(q, key=lambda r: -r[0]); bad = [r for r in q if r[0] > .006]
for d, n, p in bad: print('%-40s %5.1f mm out at (%.2f, %.2f, %.2f)' % (n, d * 1000, *p))
print('PASS' if not bad else '%d parts out' % len(bad)); sys.exit(bool(bad))
