"""The doors: two leaves each, every leaf on its own turning post, as the inward-gliding doors of a city bus: the post swings the
leaf's middle inward while the leaf turns the other way, so its closing edge runs along the sill. Also the ramp."""
from shell import *


def doors(b):
    S, K = b.S, b.k
    for d in S['doors']:
        n = 'door_' + d['n']; sg = 1 if d['side'] == 'L' else -1; x0, x1, z0, z1 = d['x0'], d['x1'], d['z0'], d['z1']; xm = (x0 + x1) / 2; y = lambda i: sg * (K.W - i); f = .045; o = (0, sg * 1.5, 0); key = d['n']
        # the frame round the opening
        out = rr(x0 + .004, z0 - .01, x1 - .004, z1 + .004, .012); inn = rr(x0 + f, z0 + .012, x1 - f, z1 - f, .02); g = ext(out, .10, .004, holes=[inn], axis='y')         # (drawn toward -y)
        b.group(n, 'body', (xm, y(0), z0), 'doors'); b.add(n + '_frame', g.at(0, y(.002) if sg > 0 else y(.102), 0), 'frame', n, 'doors', (0, sg * .5, 0)); b.add(n + '_sill', box(x1 - x0 - .09, .10, .016, .004).at(xm, y(.055), z0 + .022), 'pole_steel', n, 'doors', (0, sg * .4, -.2)); b.add(n + '_sill', box(x1 - x0 - .09, .035, .004, .001).at(xm, y(.13), S['floor'] + .003), 'step_edge', n, 'doors')
        # the motor's case over the door and its lamp
        zt = z1 - f; he = d.get('case', .24); b.add(n + '_engine', box(x1 - x0 - .02, .22, he, .015).at(xm, y(.23), z1 + he / 2 - .005), 'liner', n, 'doors', (0, -sg * .5, .3)); b.add(n + '_engine', box(.24, .004, he - .10, .002).at(xm, y(.342), z1 + he / 2), 'liner_dark', n, 'doors'); b.add(n + '_lamp', box(.34, .05, .016, .004).at(xm, y(.17), z1 - .008), 'L_door', n, 'doors', (0, -sg * .4, .1)); b.add(n + '_lamp', box(.10, .012, .03, .003).at(xm, y(.347), z1 + .02), 'L_doorgreen', n, 'doors')
        lw = (x1 - x0) / 2 - f + .010                                # a leaf's width; they meet in the middle
        if d.get('single'): lw = x1 - x0 - 2 * f; xM = x0 + f - .002     # (one leaf, on a post at the front)
        else: xM = xm
        for h, fr in (('front', 1), ('rear', -1))[:1 if d.get('single') else 2]:
            ln = n + '_' + h; xj = xM + fr * (lw + .002); xc = xM + fr * (lw / 2 + .002); w = lw - .006; post = (xj - fr * .012, y(.115), 0); a, c = z0 + .034, zt - .006
            b.group(ln + '_post', n, (post[0], post[1], z0), 'doors', hinge=key, axis=(0, 0, 1), open=-fr * -sg * np.pi / 2 * 1.0)
            b.add(ln + '_post_tube', cyl(.019, zt - z0 + .02, .002, 16).at(post[0], post[1], z0 + .02), 'pole_steel', ln + '_post', 'doors', (0, -sg * .3, 0))
            for z in (z0 + .16, zt - .12): b.add(ln + '_post_tube', tube(bend([(post[0], post[1], z), (xc + fr * .02, y(.115), z), (xc, y(.055), z)], .04, 5), .013, 10), 'frame', ln + '_post', 'doors')
            b.group(ln, ln + '_post', (xc, y(.045), z0), 'doors', hinge=key, axis=(0, 0, 1), open=-fr * sg * np.pi * 1.0); P = ln
            e = .040; R_ = lambda i, r: rr(xc - w / 2 + i, a + i, xc + w / 2 - i, c - i, r); Y = lambda g, i: g.at(0, y(i) if sg > 0 else y(i + .0), 0)
            fl = lambda pts, t, i, **k: ext(pts, t, .003, axis='y', **k).at(0, y(i) + (0 if sg > 0 else t), 0)       # (a plate whose outer face is i inside the skin)
            b.add(ln + '_leaf', fl(R_(0, .02), .030, .030, holes=[R_(e, .05)]), 'frame', P, 'doors', o); b.add(ln + '_glass', fl(R_(e - .012, .05), .006, .032), 'pane' if not d.get('clear') else 'pane_front', P, 'doors', (0, sg * 1.7, 0))
            b.add(ln + '_seal', sweep([(xM + fr * .0045, y(.045), a), (xM + fr * .0045, y(.045), c)], np.array([(-.007, -.016), (.004, -.016), (.004, .016), (-.007, .016)]) * [fr, 1], up=(0, 1, 0)), 'rubber_door', P, 'doors', (-fr * .06, sg * 1.5, 0)); b.add(ln + '_seal', box(w, .022, .022, .003).at(xc, y(.045), a - .010), 'rubber_door', P, 'doors')
            # the hand rail inside, bent down toward the closing edge
            yr = y(.105); r = bend([(xj - fr * .075, y(.055), 1.02 + z0), (xj - fr * .075, yr, 1.02 + z0), (xc + fr * .02, yr, 1.02 + z0), (xM + fr * .10, yr, .55 + z0), (xM + fr * .10, y(.055), .52 + z0)], .07, 7); b.add(ln + '_rail', tube(r, .015, 10), 'pole', P, 'doors', (0, sg * 1.25, 0))
        b.add(n + '_button', cyl(.030, .012, .003, 20).rot('x', 90 if sg < 0 else -90).at(x0 - .10 if d.get('btn', -1) < 0 else x1 + .10, y(-.002) - sg * .012 * 0, 1.12), 'frame', 'body', 'doors', (0, sg * 1.3, 0)); b.add(n + '_button', cyl(.021, .017, .004, 20).rot('x', 90 if sg < 0 else -90).at(x0 - .10 if d.get('btn', -1) < 0 else x1 + .10, y(-.002), 1.12), 'L_doorgreen', 'body', 'doors')
        if d.get('ramp'):
            zf = S['floor'] + .004; w = .92; l = .80; py = y(.10); b.group('ramp', n, (xm, py, zf), 'doors', hinge='ramp', axis=(1, 0, 0), open=(np.pi + .13) * (1 if sg < 0 else -1)); g = box(w, l, .022, .004).at(xm, py - sg * (l / 2 + .02), zf + .008); b.add('ramp_plate', g, 'vinyl', 'ramp', 'doors', (0, sg * 1.2, .3))
            b.add('ramp_plate', box(w, .04, .005, .001).at(xm, py - sg * (l), zf + .021), 'step_edge', 'ramp', 'doors'); b.add('ramp_plate', box(.03, l - .1, .005, .001).at(xm - w / 2 + .03, py - sg * (l / 2 + .02), zf + .021) + box(.03, l - .1, .005, .001).at(xm + w / 2 - .03, py - sg * (l / 2 + .02), zf + .021), 'step_edge', 'ramp', 'doors'); b.add('ramp_hinge', cyl(.010, w, .001, 10, 'x').at(xm - w / 2, py, zf + .006), 'pole_steel', n, 'doors')
