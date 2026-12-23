# the light inside the Center, worked out beforehand from the finished building (run last by make_outside.py, in its names): for each
# floor a map from above, 0.25 m a cell, laid by the game on everything there by its place. Red: the lamps' warm light, spread
# from every lamp and stopped by the walls. Green: daylight from the glass roofs, falling through the voids and into the galleries.
# Blue: how open the spot is (dark at the foot of walls, columns, counters). → tex/ctrlight.png, OUT['light']
import numpy as np
from PIL import Image, ImageDraw
LX0, LZ0, LST = 18, 203, .25; LW, LH = 748, 592; LFL = [-4.86, .14, 5.12, 10.12, 15.12]; LTOP = [-.1, 5.0, 10.0, 15.0, 22]
def ltris(test):
    """every triangle of the materials that pass, as arrays of corners and normals"""
    Ps, Ns = [], []
    for (z, m), B in K.g.items():
        if not test(m, z) or not B['i']: continue
        P = np.array(B['p'], 'f8'); I = np.array(B['i']).reshape(-1, 3); Ps.append(P[I]); Ns.append(np.array(B['n'], 'f8')[I[:, 0]])
    return np.concatenate(Ps), np.concatenate(Ns)
def lcell(x, z): return (x - LX0) / LST, (z - LZ0) / LST
def lmask(T):
    im = Image.new('L', (LW, LH)); d = ImageDraw.Draw(im)
    for t in T: d.polygon([lcell(p[0], p[2]) for p in t], fill=1)
    return np.array(im, bool)
def lspread(a, open_, n, loss=1.0, wall=1.0):
    """n steps of spreading to the four neighbours; what would go into a wall comes back (wall=1) or is lost (0)"""
    a = a * open_; o = open_.astype('f4')
    for _ in range(n):
        s = np.zeros_like(a); w = np.zeros_like(a)
        for ax_, sh_ in ((0, 1), (0, -1), (1, 1), (1, -1)): s += np.roll(a, sh_, ax_); w += np.roll(o, sh_, ax_)
        a = (a * .5 + .125 * (s + a * (4 - w) * wall)) * o * loss
    return a
VT, VN = ltris(lambda m, z: m in ('ctr_in', 'ctr_inb', 'ctr_wood', 'ctr_paint', 'ctr_stone', 'ctr_ware', 'ctr_cloth')); v_ = np.abs(VN[:, 1]) < .3; VT = VT[v_]
CT, CN = ltris(lambda m, z: m == 'ctr_ceil'); LT, LN = ltris(lambda m, z: m == 'ctr_lamp' and not z.startswith('TW')); la = np.linalg.norm(np.cross(LT[:, 1] - LT[:, 0], LT[:, 2] - LT[:, 0]), axis=1) / 2
skyT = (LN[:, 1] < -.9) & (LT[:, :, 1].min(1) > 12.5) & (la > .4); SKY = lmask(LT[skyT]); lights = LT[~skyT]; la = la[~skyT]; lc = lights.mean(1)
sheet = np.zeros((LH * 3, LW * 2, 3), 'u1'); sheet[:] = (0, 0, 255)
for k_, (fl, tp) in enumerate(zip(LFL, LTOP)):
    lo, hi = VT[:, :, 1].min(1), VT[:, :, 1].max(1); w_ = (hi > fl + 1.5) & (lo < fl + 1.1); im = Image.new('L', (LW, LH)); d = ImageDraw.Draw(im)
    for t in VT[w_]:
        q = [lcell(p[0], p[2]) for p in t]; d.line(q + q[:1], fill=1)
    opn = ~np.array(im, bool); low = (hi > fl + .3) & (lo < fl + .35); im = Image.new('L', (LW, LH)); d = ImageDraw.Draw(im)
    for t in VT[low]:
        q = [lcell(p[0], p[2]) for p in t]; d.line(q + q[:1], fill=1)
    nolow = ~np.array(im, bool); on = (lc[:, 1] > fl + .3) & (lc[:, 1] < tp); E = np.zeros((LH, LW), 'f4')
    for (x, _, z), a in zip(lc[on], la[on]):
        i, j = lcell(x, z); i, j = int(i), int(j)
        if 0 <= i < LW and 0 <= j < LH: E[j, i] += .04 + min(a, .25)
    E = np.minimum(E, .7); put = E * opn; miss = E * ~opn      # (lamps drawn on a wall's own cells: to the cells beside it)
    for ax_, sh_ in ((0, 1), (0, -1), (1, 1), (1, -1)): put += np.roll(miss, sh_, ax_) * opn * .3
    cov = np.zeros((LH, LW), bool)
    for c_ in (CT[(CT[:, 0, 1] > fl + .5)],): cov |= lmask(c_)
    day = lspread((SKY & ~cov).astype('f4'), opn, 170, .998); warm = lspread(put, opn, 10) * 5 + lspread(put, opn, 150, .995) * 16; ao = lspread(np.ones((LH, LW), 'f4'), nolow, 7, 1.0, 0.0)
    for a_ in (warm, day, ao):      # (a wall's own cells take the open cells' beside them, so no dark line shows at its foot)
        for _ in range(3):
            z0 = a_ <= 0; s = np.zeros_like(a_); w = np.zeros_like(a_)
            for ax_, sh_ in ((0, 1), (0, -1), (1, 1), (1, -1)): r_ = np.roll(a_, sh_, ax_); s += r_; w += r_ > 0
            a_[z0] = (s / np.maximum(w, 1))[z0]
    warm = 1 - np.exp(-warm); im3 = np.dstack([warm, np.clip(day, 0, 1), np.clip(ao, 0, 1)]); sheet[LH * (k_ // 2):LH * (k_ // 2 + 1), LW * (k_ % 2):LW * (k_ % 2 + 1)] = (im3 * 255).astype('u1')
    print('light', fl, 'lamps', int(on.sum()), 'warm', np.percentile(warm[cov], (10, 50, 90)).round(2) if cov.any() else '', 'day', round(float(day.mean()), 3))
Image.fromarray(sheet).save(os.path.join(OUTD, 'tex', 'ctrlight.png'), optimize=True); OUT['light'] = [LX0, LZ0, LW * LST, LH * LST]
