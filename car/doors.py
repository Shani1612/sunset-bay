"""The four doors on their hinges, with inner shells, seals, handles and mirrors, and the body side they shut against."""
from skin import *
D_ = {'F': (S.FD, S.GF, (.795, .838, .62)), 'R': (outline([(-.190, .285, .05), (-.205, .60, .3), (-.190, .97, .4), (-.160, 1.381, .01), (-.70, 1.374, .4), (-.955, 1.305, .12), (-1.085, .985, .10), (-1.118, .80, .12), (-1.040, .640, .10), (-.930, .430, .15), (-.880, .285, .05)]), S.GR, (-.265, .846, .62))}


def build(c, what='FRS'):
    A = c.add; S_ = 'body'
    for w in what.replace('S', ''):
        Q, GL, hp = D_[w]; pn = w + 'D'; lo = (Q[:, 0].min() - .02, .50, .255); hi = (Q[:, 0].max() + .02, .94, 1.42); 
        def shell(P):
            D = -S.sides(P); x, y, z = P.T; u = poly_sd(Q, P[:, [0, 2]]); Dt = -S.body(P, False); core = smax(u + .040 + .012 * sstep(.95, 1.0, z), np.abs(D - .043) - .029 + .012 * sstep(.97, 1.03, z), .010); fl = np.maximum(u + .0045, np.abs(D - .0125) - .0085); d = smin(core, fl, .006)
            d = smax(d, -(poly_sd(GL, P[:, [0, 2]]) - .004), .004); d = smax(d, -np.maximum(np.hypot((x - Q[:, 0].mean()) / 1.0, z - .52) - .13, .05 - D), .01); return np.maximum(d, .0025 - Dt)
        for hz_, m in ((None, 0),): inner = solid(shell, lo, hi, .0088, .30)
        sk = skin(piece(pn)); bk = back(piece(pn)); tr = skin(piece(pn, 'trim'), [(0, 0), (.0005, .0004), (.0007, .010)], .0010); q = ring(Q, 200, .030); k = side(q, .026); seal = tube(k, .0070, 8, True)
        hx = S.HANDLES[0 if w == 'F' else 1]
        def bar(P):
            B = S.lower(P, False); x, y, z = P.T; X = x - hx[0]; a = np.abs(X); g = np.maximum(np.hypot(np.maximum(a - .086, 0), z - hx[1] - .004) - .0125, np.abs(B - .010 - .008 * (1 - (a / .1) ** 2)) - .0045); post = np.maximum(np.hypot(a - .088, z - hx[1] - .004) - .010, np.maximum(B - .014, -.018 - B)); return smin(g, post, .006)
        yh = side([hx])[0][1]; handle = solid(bar, (hx[0] - .12, yh - .05, hx[1] - .03), (hx[0] + .12, yh + .05, hx[1] + .035), .0030, .4)
        for s, k in (('L', 1), ('R', -1)):
            f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = w + s; H = 'door_%s_hinge' % n; p = np.array(hp) * [1, k, 1]; o = lambda a, b=0, e=0: (e, k * a, b); c.group(H, 'car', tuple(p), S_, hinge=n, axis=(0, 0, -k), open=1.13); d = 'door_%s/' % n
            A(d + 'skin', f(sk), 'paint', H, S_, o(.95)); A(d + 'skin', f(bk), 'paint_in'); A(d + 'inner', f(inner), 'paint_in', H, S_, o(.72)); A(d + 'window_trim', f(tr), 'gloss_black', d + 'skin', S_, o(1.10)); A(d + 'seal', f(seal), 'seal', H, S_, o(.60)); A(d + 'handle', f(handle), 'paint', d + 'skin', S_, o(1.12))
            hg = lambda z: box(.060, .010, .055, .003, (hp[0] - .015, hp[1] - .040, z)) + cyl(.0085, .070, .002, 16).at(hp[0], hp[1], z - .035) + box(.045, .045, .008, .002, (hp[0] - .012, hp[1] - .018, z)); body_h = lambda z: box(.010, .050, .055, .003, (hp[0] + .022, hp[1] - .022, z)) + box(.03, .02, .012, .002, (hp[0] + .010, hp[1] - .004, z + .012))
            A(d + 'hinges', f(join([hg(z) for z in (.42, .80)])), 'steel_black', H, S_, o(.60, 0, .06)); A('body/door_hinge_posts_' + n, f(join([body_h(z) for z in (.42, .80)])), 'steel_black', 'car', S_, o(.38, 0, .06)); A(d + 'check_strap', f(box(.09, .012, .016, .002, (hp[0] - .02, hp[1] - .055, .61))), 'zinc', H, S_, o(.58, 0, .06))
            xl = Q[np.argmin(np.abs(Q[:, 1] - .70) + 9 * (Q[:, 0] > Q[:, 0].mean()))][0]; yl = side([[xl + .05, .70]])[0][1]; A(d + 'latch', f(box(.022, .030, .085, .004, (xl + .038, yl - .042, .70)) + box(.012, .012, .03, .002, (xl + .030, yl - .042, .70))), 'zinc', H, S_, o(.62, 0, -.06)); A('body/striker_' + n, f(tube(bend([(xl + .012, yl - .075, .685), (xl + .012, yl - .048, .685), (xl + .012, yl - .048, .715), (xl + .012, yl - .075, .715)], .006), .0045, 8)), 'zinc', 'car', S_, o(.40, 0, -.06))
    if 'S' in what: frames(c)
    if 'F' not in what: return
    # mirrors
    C = np.array([.640, .958, 1.028]); E = np.array([.074, .112, .070])
    def mir(P): X, Y, Z = ((P - C) / E).T; e = (np.abs(X + .10 * Y) ** 2.3 + np.abs(Y) ** 2.9 + np.abs(Z - .12 * X + .06 * Y) ** 2.7 + 1e-9) ** (1 / 2.55) - 1; return smax(e * .066, C[0] - .040 + .16 * (P[:, 1] - C[1]) - P[:, 0], .008)
    F = lambda P: smax(mir(P), -np.maximum(mir(P) + .006, P[:, 0] - (C[0] - .020 + .16 * (P[:, 1] - C[1]))), .002); v, t = surf.mesh(F, C - E * 1.25, C + E * 1.25, .0038, 3); cm = v[t].mean(1); m = (cm[:, 2] > C[2] - .020 + .25 * (cm[:, 0] - C[0])) & (cm[:, 0] > C[0] - .034 + .16 * (cm[:, 1] - C[1]))
    def cutm(k_): a, b, _ = surf.compact(v, t[k_]); return thin(a, b, F, .3)
    a = np.linspace(0, 2 * np.pi, 64, endpoint=False); g = np.column_stack([.094 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .72, .054 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75]); gl = ext(g, .003, .0008)._map([[0, 0, -1], [-1, 0, 0], [0, 1, 0]]).rot('z', 9).at(C[0] - .030, C[1], C[2])
    arm = solid(lambda P: smin(dbox(turn(P, 'x', 10, (.635, .875, .975)), (.632, .870, .972), (.030, .050, .010), .008), smin(dbox(P, (.655, .835, .968), (.052, .012, .020), .010), dcap(P, (.64, .92, .985), (.64, .94, 1.0), .018), .015), .015), (.56, .79, .92), (.74, .97, 1.04), .0048, .4)
    ys = np.linspace(C[1] - .045, C[1] + .092, 24); st, _ = surf.cast(mir, np.column_stack([np.full(24, 1.0), ys, np.full(24, C[2] - .012)]), np.array([-1., 0, 0]), .5, 200)
    for s, k in (('L', 1), ('R', -1)):
        f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = 'door_F' + s; pr = n + '/skin'; o = lambda a: (0, k * a, .05); M = n + '/mirror_'; A(M + 'arm', f(arm), 'gloss_black', pr, S_, o(1.15)); A(M + 'housing', f(cutm(m)), 'paint', pr, S_, o(1.28)); A(M + 'housing', f(cutm(~m)), 'gloss_black'); A(M + 'glass', f(gl), 'mirror', M + 'housing', S_, (-.12, k * 1.28, .05)); A(M + 'indicator', f(sweep(st, rrect(.0035, .0075, .0015, 2), up=(0, 0, 1))), 'L_ind' + s, M + 'housing', 'lights', (.12, k * 1.28, .05))


def frames(c):
    S_ = 'body'
    # the side of the shell round the openings: pillars, rail and sill in one pressing
    Q1, Q2 = S.FD, D_['R'][0]
    def frame(P):
        D = -S.body(P, False); Ds = -S.sides(P); x, y, z = P.T; U = P[:, [0, 2]]; u = np.minimum(poly_sd(Q1, U), poly_sd(Q2, U)) + .052; d = smax(smax(-u, Ds - .088, .012), .024 - np.minimum(D, Ds), .008); d = np.maximum(d, np.minimum(np.maximum(-(np.minimum(poly_sd(Q1, U), poly_sd(Q2, U)) + .030), 9 * 0 + Ds - .088), 9) if False else d); r = np.hypot(x - XR, z - S.AZ)
        return np.maximum(np.maximum(d, .378 - r), np.maximum(np.maximum(x - .875, -1.27 - x), .245 - z))
    c.both('body/side_frame_#', solid(frame, (-1.29, .48, .235), (.89, .90, 1.44), .0095, .28), 'paint_in', 'car', S_, (0, .32, .20))
    for w in 'FR': c.both('body/aperture_seal_%s_#' % w, tube(side(ring(D_[w][0], 190, .050), .050), .0075, 8, True), 'seal', 'body/side_frame_#', S_, (0, .44, .22))
