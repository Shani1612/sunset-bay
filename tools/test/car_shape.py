"""Measures the car's body against the numbers it must keep, and fails if one is out of range.
tools/test/bvenv/bin/python tools/test/car_shape.py   (from the built model, car/.cache or city/assets/car/car_parts.glb, and the shape itself)"""
import sys, os, json; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'car'))
import numpy as np, shape as S, lines as L
from surf import cast
import glb_read
V = glb_read.points(os.path.join(ROOT, 'city/assets/car/car_parts.glb'))              # node name -> points (x forward, y left, z up)
pick = lambda *k: np.vstack([v for n, v in V.items() if n.startswith(k)]); bad = []
skip = ('body/mirror', 'body/antenna', 'body/wiper'); B = np.vstack([v for n, v in V.items() if n.startswith(('body/', 'glass/', 'headlamp', 'taillamp', 'door_')) and not n.startswith(skip) and 'mirror' not in n and 'antenna' not in n])
T = {k: V['wheel_%s/tire' % k] for k in ('FL', 'FR', 'RL', 'RR')}; ax = {k: (v[:, 0].min() + v[:, 0].max()) / 2 for k, v in T.items()}; cz = {k: (v[:, 2].min() + v[:, 2].max()) / 2 for k, v in T.items()}
def say(name, v, lo, hi, k=1, u='m'):
    ok = lo - 1e-9 <= v <= hi + 1e-9; print('%-4s %-46s %8.3f %-4s (%g to %g)' % ('ok' if ok else 'BAD', name, v * k, u, lo * k, hi * k)); ok or bad.append(name)
def prof(x): return float(cast(lambda p: S.body(p, False), [[x, 0, 1.9]], np.array([0, 0, -1.]), 1.6, 160)[0][0, 2])       # the top edge on the centre line
def slope(z0, z1, d):                                     # the angle from the vertical of the face between two heights
    p, _ = cast(lambda p: S.body(p, False), [[2.6 * d, 0, z0], [2.6 * d, 0, z1]], np.array([-d, 0, 0.]), 3.4, 400); return np.degrees(np.arctan2(abs(p[1, 0] - p[0, 0]), z1 - z0))
say('length', np.ptp(B[:, 0]), 4.28, 4.32); say('width without mirrors', np.ptp(B[:, 1]), 1.785, 1.815); say('height', B[:, 2].max(), 1.435, 1.465)
say('wheelbase', ax['FL'] - ax['RL'], 2.645, 2.655); say('front overhang', B[:, 0].max() - ax['FL'], .85, .90); say('rear overhang', ax['RL'] - B[:, 0].min(), .75, .80)
say('tyre diameter', 2 * cz['FL'], .625, .637); say('track', np.ptp(np.r_[T['FL'][:, 1], T['FR'][:, 1]]) - np.ptp(T['FL'][:, 1]), 1.545, 1.555)
for k, n in (('FL', 'body/fender_L'), ('RL', 'body/side_L')):
    r = np.ptp(T[k][:, 2]) / 2; W = V[n] if n in V else pick(n); q = W[(np.abs(W[:, 0] - ax[k]) < .20) & (W[:, 2] > .5) & (W[:, 1] > .80)]; e = q[q[:, 2] < .75]; d = np.hypot(e[:, 0] - ax[k], e[:, 2] - cz[k])
    say('gap above the %s tyre' % ('front' if k[0] == 'F' else 'rear'), d.min() - r, .020, .040, 100, 'cm'); near = e[d < d.min() + .02]; say('tyre in from the %s wing' % ('front' if k[0] == 'F' else 'rear'), near[:, 1].max() - T[k][:, 1].max(), 0, .020, 100, 'cm')
low = np.vstack([v for n, v in V.items() if not n.startswith(('wheel_', 'brake', 'suspension/')) and 'mudflap' not in n]); m = low[np.abs(low[:, 0]) < 1.0]; say('ground clearance between the axles', m[:, 2].min(), .130, .152)
hd = V['body/hood']; c = hd[np.abs(hd[:, 1]) < .06]; say("bonnet's front edge, height", c[c[:, 0] > c[:, 0].max() - .012][:, 2].max(), .75, .80); say('bonnet at the windscreen, height', c[c[:, 0] < c[:, 0].min() + .02][:, 2].max(), .95, 1.0)
b0, b1 = float(L.belt(.5)), float(L.belt(-.9)); say('beltline, front', b0, .95, 1.0); say('beltline, rear', b1, .95, 1.0); say('beltline rises to the rear', b1 - b0, .01, .05)
say('windscreen from the vertical', slope(1.06, 1.30, 1), 58, 62, 1, 'deg'); x = np.linspace(.6, 1.5, 181); z = np.array([prof(q) for q in x]); sl = np.gradient(z, x); base = x[np.argmax(sl > -.30)]; say("windscreen's base, behind the front axle", L.XF - base, 0, .25)
x = np.linspace(-1.6, .6, 111); z = np.array([prof(q) for q in x]); say('highest point of the roof, x (front seat -0.35 to 0.15)', x[z.argmax()], -.35, .15); say('roof falls to the rear by', z.max() - prof(-1.65), .05, .13); say('tailgate glass from the vertical', slope(1.06, 1.24, -1), 20, 30, 1, 'deg')
y = cast(lambda p: S.body(p, False), [[q, 1.3, 1.20] for q in (-.9, -.5, -.1, .2)], np.array([0, -1., 0]), 1.3, 200)[0][:, 1]; say('glasshouse width at 1.20 m up', 2 * y.mean(), 1.35, 1.45)
print('\n%s' % ('all in range' if not bad else 'OUT OF RANGE: ' + ', '.join(bad))); sys.exit(bool(bad))
