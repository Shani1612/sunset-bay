"""Curved glass with its own thickness; the windscreen and the rear window have a black printed band with fading dots."""
from skin import *
T = .0046


def pane(q, off=.0012, t=T):
    v, n, f = q; a = v - n * off; b = a - n * t; e = surf.boundary(f); e = e[~mid(v[e].mean(1))]; k = len(v); return Geo(a, f, n) + Geo(b, f[:, ::-1], -n) + Geo(np.vstack([a, b]), np.vstack([np.column_stack([e[:, 1], e[:, 0], e[:, 0] + k]), np.column_stack([e[:, 1], e[:, 0] + k, e[:, 1] + k])]))


def split_(q, phi):
    v, n, t = q; ph = phi(v) + P.FRIT; ph[np.abs(ph) < 1e-5] = 1e-5; v, t, _, s = surf.split(v, t, np.zeros(len(t), int), ph); n = P.nm(S.body, v); n[np.abs(v[:, 1]) < 1e-5, 1] = 0; r = []
    for k in (s < 0, s > 0): a, b, u = surf.compact(v, t[k]); r.append((a, n[u], b))
    return r


def dots(Q, cast_, ax):
    """The band's edge breaks up into three rows of dots."""
    g = []; L = np.linalg.norm(np.diff(np.vstack([Q, Q[:1]]), axis=0), axis=1).sum()
    for i, (d, r) in enumerate(((.0385, .0017), (.0435, .0013), (.0480, .0009))):
        n = int(L / .0072); q = np.roll(ring(Q, n * 2, P.FRIT * 0 + d), 0, 0)[i % 2::2]; p = cast_(q, 0); N = surf.normals(S.body, p); p = p - N * (.0012 - .0002); h = np.array([0, 1., 0]); U = np.cross(h, N); U /= np.linalg.norm(U, axis=1, keepdims=True); W = np.cross(N, U); a = np.arange(6) * np.pi / 3; V = p[:, None] + r * (np.cos(a)[None, :, None] * U[:, None] + np.sin(a)[None, :, None] * W[:, None]); f = np.array([[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]); g.append(Geo(V.reshape(-1, 3), (np.arange(len(p))[:, None, None] * 6 + f).reshape(-1, 3), np.repeat(N, 6, 0)))
    return join(g)


def build(c):
    A = c.add; S_ = 'glass'; D = lambda n: 'door_%s_hinge' % n
    for f, n, Q, ca, pr, o in (('wglass', 'windshield', S.WIND, front, 'car', (.55, 0, .75)), ('rglass', 'rear_window', S.REARW, rear, 'body/tailgate', (-1.0, 0, .55))):
        a, b = split_(piece('' if f == 'wglass' else 'gate', f), S.rear_glass if f == 'rglass' else lambda v: poly_sd(S.WIND, v[:, 1:])); A('glass/' + n, whole(pane(a)), 'glass', pr, S_, o); A('glass/%s_frit' % n, whole(pane(b)) + dots(Q, ca, 0), 'gloss_black', 'glass/' + n, S_, o)
        k = ca(ring(Q, 200, .010), .010); A('glass/%s_bond' % n, sweep(k, rrect(.010, .008, .002, 2), True), 'rubber', 'glass/' + n, S_, tuple(np.array(o) * .85))
    for y in np.linspace(1.095, 1.222, 7): yy = np.linspace(-.52, .52, 40) * np.interp(y, [1.05, 1.27], [1.03, .92]); p = rear(np.column_stack([yy, y + 0 * yy]), .0070); A('glass/rear_heater', tube(p, .0007, 4), 'copper', 'glass/rear_window', S_, (-.95, 0, .52))
    for w in 'FR':
        g = pane(piece(w + 'D', 'G' + w), .0022, .0036); Q = S.GF if w == 'F' else S.GR; q = ring(Q, 160, -.002); run = tube(side(q, .004), .0040, 8, True)
        for s, k in (('L', 1), ('R', -1)): f = (lambda z: z) if s == 'L' else (lambda z: z.flip()); n = w + s; A('glass/door_' + n, f(g), 'glass', D(n), S_, (0, k * 1.25, .1)); A('glass/run_channel_' + n, f(run), 'seal', D(n), S_, (0, k * 1.16, .1))
