"""The four doors on their hinges, with inner shells, seals, handles and mirrors, and the body side they shut against."""
from skin import *
from lines import L as L_
D_ = {'F': (S.FD, S.GF, (.800, .838, .62)), 'R': (S.RD, S.GR, (-.290, .838, .62))}


def build(c, what='FRS'):
    A = c.add; S_ = 'body'
    for w in what.replace('S', ''):
        Q, GL, hp = D_[w]; pn = w + 'D'; lo = (Q[:, 0].min() - .02, .50, .225); hi = (Q[:, 0].max() + .02, .94, 1.40); 
        def shell(P):
            D = -S.sides(P); x, y, z = P.T; u = poly_sd(Q, P[:, [0, 2]]); Dt = -S.body(P, False); core = smax(u + .040 + .012 * sstep(.95, 1.0, z), np.abs(D - .043) - .029 + .012 * sstep(.97, 1.03, z), .010); fl = np.maximum(u + .0045, np.abs(D - .0125) - .0085); d = smin(core, fl, .006)
            d = np.maximum(d, -(poly_sd(GL, P[:, [0, 2]]) + .022)); d = smax(d, -np.maximum(np.hypot((x - Q[:, 0].mean()) / 1.0, z - .52) - .13, .05 - D), .01); return np.maximum(d, .0025 - Dt)
        for hz_, m in ((None, 0),): inner = trimmed(shell, lo, hi, .0070, lambda v: .003 - poly_sd(GL, v[:, [0, 2]]))
        sk = skin(piece(pn)); up_ = lambda v, G=GL: np.interp(v[:, 0], *belt(G)) - .012 - v[:, 2]; bk, bk2 = tint(back(piece(pn)), up_); inner, inner2 = tint(inner, lambda v, u=up_: np.minimum(u(v), .034 + S.sides(v))); run = band(GL, -.003, .004, .066); edge = band(Q, .0045, .004, .0225); tr = skin(piece(pn, 'trim'), [(0, 0), (.0005, .0004), (.0007, .010)], .0010); q = ring(Q, 200, .030); k = side(q, .026); seal = tube(k, .0070, 8, True)
        hx = S.HANDLES[0 if w == 'F' else 1]
        def bar(P):
            B = S.lower(P, False); x, y, z = P.T; X = x - hx[0]; a = np.abs(X); g = np.maximum(np.hypot(np.maximum(a - .086, 0), z - hx[1] - .004) - .0125, np.abs(B - .004 - .008 * (1 - (a / .1) ** 2)) - .0045); post = np.maximum(np.hypot(a - .088, z - hx[1] - .004) - .010, np.maximum(B - .008, -.018 - B)); return smin(g, post, .006)
        yh = side([hx])[0][1]; handle = solid(bar, (hx[0] - .12, yh - .05, hx[1] - .03), (hx[0] + .12, yh + .05, hx[1] + .035), .0030, .4)
        for s, k in (('L', 1), ('R', -1)):
            f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = w + s; H = 'door_%s_hinge' % n; p = np.array(hp) * [1, k, 1]; o = lambda a, b=0, e=0: (e, k * a, b); c.group(H, 'car', tuple(p), S_, hinge=n, axis=(0, 0, -k), open=1.13); d = 'door_%s/' % n
            A(d + 'skin', f(sk), 'paint', H, S_, o(.95)); A(d + 'skin', f(bk), 'paint_in'); A(d + 'inner', f(edge), 'paint_in', H, S_, o(.72)); A(d + 'inner', f(run), 'seal'); bk2.p and A(d + 'skin', f(bk2), 'dash_low'); A(d + 'inner', f(inner), 'paint_in', H, S_, o(.72)); A(d + 'inner', f(inner2), 'dash_low'); A(d + 'window_trim', f(tr), 'gloss_black', d + 'skin', S_, o(1.10)); A(d + 'seal', f(seal), 'seal', H, S_, o(.60)); A(d + 'handle', f(handle), 'paint', d + 'skin', S_, o(1.12))
            hg = lambda z: box(.060, .010, .055, .003, (hp[0] - .015, hp[1] - .040, z)) + cyl(.0085, .070, .002, 16).at(hp[0], hp[1], z - .035) + box(.045, .045, .008, .002, (hp[0] - .012, hp[1] - .018, z)); body_h = lambda z: box(.010, .050, .055, .003, (hp[0] + .022, hp[1] - .022, z)) + box(.03, .02, .012, .002, (hp[0] + .010, hp[1] - .004, z + .012))
            A(d + 'hinges', f(join([hg(z) for z in (.42, .80)])), 'steel_black', H, S_, o(.60, 0, .06)); A('body/door_hinge_posts_' + n, f(join([body_h(z) for z in (.42, .80)])), 'steel_black', 'car', S_, o(.38, 0, .06)); A(d + 'check_strap', f(box(.09, .012, .016, .002, (hp[0] - .02, hp[1] - .055, .61))), 'zinc', H, S_, o(.58, 0, .06))
            xl = Q[np.argmin(np.abs(Q[:, 1] - .70) + 9 * (Q[:, 0] > Q[:, 0].mean()))][0]; yl = side([[xl + .05, .70]])[0][1]; A(d + 'latch', f(box(.022, .030, .085, .004, (xl + .038, yl - .042, .70)) + box(.012, .012, .03, .002, (xl + .030, yl - .042, .70))), 'zinc', H, S_, o(.62, 0, -.06)); A('body/striker_' + n, f(tube(bend([(xl + .012, yl - .075, .685), (xl + .012, yl - .048, .685), (xl + .012, yl - .048, .715), (xl + .012, yl - .075, .715)], .006), .0045, 8)), 'zinc', 'car', S_, o(.40, 0, -.06))
    if 'S' in what: frames(c)
    if 'F' not in what: return
    # mirrors
    MS, MT, MF = L_('side', 'mirror')[:-1], L_('top', 'mirror')[:-1], L_('front', 'mirror'); MF = MF[MF[:, 1] > .905]; MF = MF[np.argsort(np.arctan2(MF[:, 1] - .99, MF[:, 0] - .91))]; C = np.array([MS[:, 0].mean(), .925, MS[:, 1].mean()]); a_, b_ = np.array([.591, .833]), np.array([.509, .996]); t_ = (b_ - a_) / np.linalg.norm(b_ - a_); nb = np.array([-t_[1], t_[0]]); nb = nb if nb[0] < 0 else -nb      # the housing is what the three drawings of it have in common; nb: where its glass looks
    bk_ = lambda P: (P[:, 0] - a_[0]) * nb[0] + (P[:, 1] - a_[1]) * nb[1]
    def mir(P): return smax(smax(poly_sd(MS, P[:, [0, 2]]), poly_sd(MT, P[:, :2]), .034), poly_sd(MF, P[:, 1:]), .034)
    F = lambda P: smax(mir(P), -np.maximum(mir(P) + .007, -.016 - bk_(P)), .002); lo, hi = np.array([.49, .81, .88]), np.array([.73, 1.03, 1.08]); v, t = surf.mesh(F, lo, hi, .0038, 3); v, t, _, m = surf.split(v, t, np.zeros(len(t), int), np.maximum(.984 - .18 * (v[:, 0] - .6) - v[:, 2], bk_(v) + .010)); m = m < 0
    def cutm(k_): a, b, _ = surf.compact(v, t[k_]); return thin(a, b, F, .4)
    g = MF[np.argsort(np.arctan2(MF[:, 1] - .99, MF[:, 0] - .91))]; g = S.inset(g, .012); ax = np.array([nb[0], nb[1], 0]); w_ = g[:, 0] - a_[1]; V_ = np.column_stack([a_[0] + t_[0] * w_ / t_[1], a_[1] + w_, g[:, 1]]) - ax * .011; cc = V_.mean(0); V_ = np.vstack([V_, cc]); k_ = np.arange(len(g)); tr = np.column_stack([k_, np.roll(k_, -1), 0 * k_ + len(g)]); e_ = np.cross(V_[tr[0, 1]] - V_[tr[0, 0]], V_[tr[0, 2]] - V_[tr[0, 0]]) @ ax; gl = Geo(V_, tr if e_ > 0 else tr[:, ::-1])
    arm = solid(lambda P: smin(dcap(P, (.690, .845, .868), (.665, .872, .935), .020), smin(dbox(P, (.688, .848, .870), (.034, .022, .020), .012), dcap(P, (.665, .872, .935), (.650, .885, .955), .024), .015), .015), (.60, .80, .83), (.76, .93, 1.0), .0048, .4)
    ys = np.linspace(.90, .998, 24); st = surf.cast(mir, np.column_stack([np.full(24, 1.0), ys, np.full(24, .972)]), np.array([-1., 0, 0]), .6, 200)[0]
    for s, k in (('L', 1), ('R', -1)):
        f = (lambda g: g) if s == 'L' else (lambda g: g.flip()); n = 'door_F' + s; pr = n + '/skin'; o = lambda a: (0, k * a, .05); M = n + '/mirror_'; A(M + 'arm', f(arm), 'gloss_black', pr, S_, o(1.15)); A(M + 'housing', f(cutm(m)), 'paint', pr, S_, o(1.28)); A(M + 'housing', f(cutm(~m)), 'gloss_black'); A(M + 'glass', f(gl), 'mirror', M + 'housing', S_, (-.12, k * 1.28, .05)); A(M + 'indicator', f(sweep(st, rrect(.0035, .0075, .0015, 2), up=(0, 0, 1))), 'L_ind' + s, M + 'housing', 'lights', (.12, k * 1.28, .05))


def belt(G):
    """The window's lower edge: x, z."""
    x = np.linspace(G[:, 0].min(), G[:, 0].max(), 60); q = S.dense(np.vstack([G, G[:1]]), .004); k = np.clip(np.searchsorted(x, q[:, 0]), 0, 59); z = np.full(60, 9.); np.minimum.at(z, k, q[:, 1]); z[z > 5] = np.interp(x[z > 5], x[z < 5], z[z < 5]); m = z < z.min() + .10; return x[m], z[m]

def frames(c):
    S_ = 'body'
    # the side of the shell round the openings: pillars, rail and sill in one pressing
    Q1, Q2 = S.FD, D_['R'][0]
    def frame(P):
        D = -S.body(P, False); Ds = -S.sides(P); x, y, z = P.T; U = P[:, [0, 2]]; u = np.minimum(poly_sd(Q1, U), poly_sd(Q2, U)) + .052; d = smax(smax(-u, Ds - .088, .012), .024 - np.minimum(D, Ds), .008); d = np.maximum(d, np.minimum(np.maximum(-(np.minimum(poly_sd(Q1, U), poly_sd(Q2, U)) + .030), 9 * 0 + Ds - .088), 9) if False else d); r = np.hypot(x - XR, z - S.AZ)
        return np.maximum(np.maximum(d, .378 - r), np.maximum(np.maximum(x - .905, -1.40 - x), .225 - z))
    lo_, up_ = tint(solid(frame, (-1.42, .46, .215), (.93, .90, 1.42), .0072, .24), ABOVE); c.both('body/side_frame_#', lo_, 'paint_in', 'car', S_, (0, .32, .20)); c.both('body/side_frame_#', up_, 'dash_low')
    for w in 'FR': c.both('body/aperture_seal_%s_#' % w, tube(side(ring(D_[w][0], 190, .050), .050), .0075, 8, True), 'seal', 'body/side_frame_#', S_, (0, .44, .22))
