"""From a drawing to its outline in metres.   python bus/trace.py bus12
The drawings themselves (bus/.cache/drawings) stay out of the repository; the outline goes to bus/<bus>/blueprint_lines.json, for the
viewer and for tools/test/bus_check.py. One entry a view: the file, the part of it, metres a pixel, where 0 is, and what is not the body."""
import sys, os, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '.cache', 'drawings')


def view(f, box, sx, sz, ox, oz, by='col', no=(), thr=235, flip=1, fill=()):
    """box: x0, y0, x1, y1 of the view in the picture; ox: the pixel column of 0; oz: the row of the ground (or of the middle line, for a plan)."""
    im = Image.open(os.path.join(D, f)).convert('RGBA'); b = Image.new('RGBA', im.size, 'white'); b.alpha_composite(im); a = np.array(b.convert('L')).astype(int)[box[1]:box[3], box[0]:box[2]]; m = a < thr
    for x0, y0, x1, y1 in no: m[max(y0 - box[1], 0):max(y1 - box[1], 0), max(x0 - box[0], 0):max(x1 - box[0], 0)] = 0
    for x0, y0, x1, y1 in fill: m[y0 - box[1]:y1 - box[1], x0 - box[0]:x1 - box[0]] = 1
    if by == 'row': m = m.T
    up, dn = [], []
    for i in range(m.shape[1]):
        q = np.flatnonzero(m[:, i])
        if len(q): up += [(i, q[0]), (i + 1, q[0])]; dn += [(i, q[-1] + 1), (i + 1, q[-1] + 1)]
    p = np.array(up + dn[::-1], float); p = p[:, ::-1] if by == 'row' else p
    u = (p[:, 0] + box[0] - ox) * sx * flip; v = (oz - p[:, 1] - box[1]) * sz; q = np.column_stack([u, v]); k = np.ones(len(q), bool)
    for i in range(1, len(q) - 1): a_, b_ = q[i] - q[i - 1], q[i + 1] - q[i]; k[i] = abs(a_[0] * b_[1] - a_[1] * b_[0]) > 1e-9
    e = [(box[0] - ox) * sx * flip, (oz - box[3]) * sz, (box[2] - ox) * sx * flip, (oz - box[1]) * sz]
    return dict(outline=np.round(q[k], 4).tolist(), lines={}, image=dict(file=f, box=[round(float(z), 4) for z in e], crop=list(box)))


def rect(x0, z0, x1, z1): return [[x0, z0], [x1, z0], [x1, z1], [x0, z1], [x0, z0]]


def bus12():
    f = 'man-lions-city-2005.gif'; sx, sz = 5.875 / 192.1, 2.88 / 85.7; S = view(f, (0, 0, 405, 92), sx, sz, 211.06, 90.7, no=[(393, 25, 405, 37), (0, 85, 98, 92), (133, 85, 293, 92), (325, 85, 405, 92)]); X = lambda p: (p - 211.06) * sx; Z = lambda p: (90.7 - p) * sz
    S['lines'] = {n: rect(X(a), Z(d), X(c), Z(b)) for n, (a, b, c, d) in dict(window_1=(288, 18, 335, 53), window_2=(239, 18, 286, 53), window_3=(190, 18, 237, 53), window_4=(91, 18, 138, 46), window_5=(42, 18, 89, 46), window_6=(17, 18, 39, 35), band=(15, 8, 386.5, 55), door_front=(338, 23.5, 386, 84.5), door_middle=(140, 23.5, 187.5, 84.5), grille=(17, 58, 38, 77)).items()}
    s2 = 2.5 / 79.8; F = view(f, (413, 0, 502, 91), s2, sz, 458, 90.7, thr=190, no=[(405, 18, 418, 37), (498, 18, 512, 37)]); Y = lambda p: (p - 458) * s2; F['lines'] = {n: rect(Y(a), Z(d), Y(c), Z(b)) for n, (a, b, c, d) in dict(sign_glass=(421, 9, 495, 23.5), screen=(421, 23.5, 495, 65), lamp_1=(420, 73, 430, 77.3), lamp_2=(486, 73, 496.5, 77.3)).items()}
    B = view(f, (522, 0, 604, 91), s2, sz, 563, 90.7, thr=190, flip=-1, no=[]); s = B['image']['box']
    return dict(size=dict(length=11.88, width=2.5, height=2.88, wheelbase=5.875, wheel=.478, mid=-.32), views=dict(side=S, front=F, rear=B, top=plan(5.625, -6.27, 1.25, .30, .13)))


def bus12e():
    f = 'solaris-urbino-12-cng.png'; s = 5.90 / 712.5; ox, oz = 893.75, 458; S = view(f, (127, 116, 1577, 457), s, s, ox, oz, no=[(1556, 150, 1577, 174), (243, 423, 481, 470), (592, 423, 1192, 470), (1307, 423, 1577, 470)] + [(x, int(403 + (x - 100) * .1257 + 2.5), x + 8, 470) for x in range(120, 243, 8)])      # (not the mirror's arm, the lines of the approach angles, the ground)
    X = lambda p: (p + 100 - ox) * s; Z = lambda p: (oz - p) * s; S['lines'] = {n: rect(X(a), Z(d), X(c), Z(b)) for n, (a, b, c, d) in dict(door_front=(1260, 178, 1423, 418), door_middle=(634, 184, 800, 418), door_rear=(146, 178, 310, 418), window_1=(1078, 173, 1256, 308), window_2=(943, 173, 1076, 308), window_3=(807, 173, 940, 308), window_4=(452, 173, 631, 308), window_5=(316, 173, 449, 308), window_6=(50, 173, 142, 308)).items()}
    s2 = 2.55 / 306; F = view(f, (1905, 115, 2216, 456), s2, s2, 2060.7, 456.5, thr=200, no=[(1880, 110, 1918, 120), (1880, 146, 1907, 222), (2213, 146, 2240, 232)], fill=[(1917, 418, 1951, 456), (2171, 418, 2206, 456)]); Y = lambda p: (p - 2060.7) * s2; ZF = lambda p: (456.5 - p) * s2
    F['lines'] = dict(sign_glass=rect(Y(1940), ZF(178), Y(2181), ZF(129)), screen=rect(Y(1908), ZF(312), Y(2213), ZF(178)))
    R = dict(outline=[[-a, c] for a, c in F['outline']], lines={}, derived=True)
    return dict(size=dict(length=11.98, width=2.55, height=2.85, wheelbase=5.90, wheel=.478, mid=-.35), hide=['mirror', 'wiper', 'aerial', 'air_conditioner', 'battery_case', 'roof_junction', 'plate', 'inner_tyre', 'inner_rim'], views=dict(side=S, front=F, rear=R, top=plan(5.641, -6.341, 1.275, .34, .14, .07, .015)))


def bus18():
    f = 'citaro-g-eurovi-c628254.png'; s = 11.835 / 6066.5; ox, oz = 6427.25, 1602.5; X = lambda p: (p - ox) * s; Z = lambda p: (oz - p) * s     # the middle of the front and the middle axle; both read from the wheels (columns 7927, 4927.5 and 1860.5)
    S = view(f, (40, 5, 9620, 1610), s, s, ox, oz, no=[(9150, 270, 9620, 580), (9330, 900, 9460, 1100), (3530, 1482, 4420, 1520)]); S['lines'] = {n: rect(X(a), Z(d), X(c), Z(b)) for n, (a, b, c, d) in dict(door_front=(8403, 412, 9108, 1452), door_middle=(5383, 412, 6093, 1452), door_third=(2309, 412, 3022, 1452), door_rear=(668, 412, 1378, 1452), bellows=(3575, 130, 4406, 1500), window_1=(7490, 200, 8400, 1015), window_2=(6720, 200, 7490, 1015), window_3=(6110, 200, 6720, 1015), window_4=(4420, 200, 5380, 1015)).items()}
    s2 = 2.55 / 1267; F = view(f, (9777, 5, 11047, 1602), s2, s, 10411.5, 1601, thr=200, no=[(9640, 230, 9783, 620), (11037, 380, 11206, 660), (9640, 1590, 11206, 1602)], fill=[(9803, 1430, 9950, 1601), (10873, 1430, 11020, 1601)]); Y = lambda p: (p - 10411.5) * s2; ZF = lambda p: (1601 - p) * s
    F['lines'] = dict(sign_glass=rect(Y(9908), ZF(357), Y(10917), ZF(190)), screen=rect(Y(9851), ZF(1100), Y(10972), ZF(115)))
    R = view(f, (9775, 1780, 11017, 3331), 2.55 / 1240, s, 10396, 3323, thr=200, flip=-1, no=[(9640, 2130, 9782, 2400), (11008, 1990, 11206, 2300), (9640, 3319, 11206, 3331)], fill=[(9785, 3130, 9927, 3322), (9943, 3130, 10087, 3322), (10703, 3130, 10849, 3322), (10863, 3130, 11006, 3322)])
    S['hide'] = F['hide'] = ['inner_tyre', 'inner_rim']; R['hide'] = ['air_conditioner']                        # (the drawing's rear view leaves the roof's units out)
    return dict(size=dict(length=18.13, width=2.55, height=2.99, wheelbase=5.845, wheel=.478, mid=-3.33), hide=["mirror", "wiper", "aerial", "joint_arm", "joint_bearing", "plate"], views=dict(side=S, front=F, rear=R, top=plan(5.728, -12.386, 1.275, .32, .14, .08, .02)))


def midi():
    f = 'solaris-alpino-86.png'; s = 3.72 / 445; ox, oz = 766.5, 390.5; S = view(f, (208, 40, 1240, 390), s, s, ox, oz, no=[(1187, 84, 1240, 110)] + [(x, int(348 + (x - 208) * .125), x + 8, 392) for x in range(208, 296, 8)] + [(296, 357, 487, 392), (601, 357, 931, 392), (1047, 353, 1240, 392)], fill=[(502, 340, 588, 382), (946, 340, 1032, 382)])
    X = lambda p: (p - ox) * s; Z = lambda p: (oz - p) * s; S['lines'] = {n: rect(X(a), Z(d), X(c), Z(b)) for n, (a, b, c, d) in dict(door_front=(1088, 122, 1187, 353), door_middle=(671, 110, 835, 357), window_1=(976, 110, 1078, 243), window_2=(840, 110, 973, 243), window_3=(529, 110, 667, 243), window_4=(425, 110, 528, 243), window_5=(309, 110, 423, 243), window_6=(261, 114, 298, 212)).items()}
    s2 = 2.40 / 285; F = view(f, (1597, 50, 1884, 392), s2, s2, 1740.5, 391, thr=200, no=[(1560, 85, 1600, 160), (1882, 85, 1920, 165), (1635, 356, 1845, 392), (1490, 390, 1940, 396), (1560, 48, 1628, 58)], fill=[(1599, 300, 1630, 390), (1851, 300, 1882, 390)]); Y = lambda p: (p - 1740.5) * s2; ZF = lambda p: (391 - p) * s2; F['lines'] = dict(sign_glass=rect(Y(1630), ZF(115), Y(1850), ZF(66)), screen=rect(Y(1599), ZF(272), Y(1881), ZF(115)))
    R = dict(outline=[[-a, c] for a, c in F['outline']], lines={}, derived=True)
    return dict(size=dict(length=8.60, width=2.40, height=2.85, wheelbase=3.72, wheel=.478, mid=-.36), hide=['mirror', 'wiper', 'aerial', 'air_conditioner', 'plate', 'inner_tyre', 'inner_rim', 'axle', 'differential', 'knuckle', 'air_spring', 'damper', 'link_', 'mud_flap', 'beam', 'cross_member', 'track_rod', 'drag_link'], views=dict(side=S, front=F, rear=R, top=plan(3.940, -4.660, 1.20, .30, .13, .10, .02)))


def sherut():
    f = 'MercedesBenz_Sprinter_City_2016.gif'; s = 4.325 / 1374; ox, oz = 1232.5, 892; S = view(f, (30, 0, 2255, 892), s, s, ox, oz, thr=215, no=[(662, 800, 1800, 892), (30, 800, 430, 892), (2042, 800, 2255, 892)], fill=[(470, 650, 620, 800), (1840, 650, 2000, 800)]); X = lambda p: (p - ox) * s; Z = lambda p: (oz - p) * s
    S['lines'] = {n: rect(X(a), Z(d), X(c), Z(b)) for n, (a, b, c, d) in dict(door=(1125, 127, 1570, 784), windows=(135, 210, 1117, 453)).items()}
    F = view(f, (3286, 20, 3932, 892), s, s, 3609, oz, thr=215, no=[(3200, 360, 3289, 500), (3929, 360, 4000, 500), (3286, 889, 3932, 895)], fill=[(3295, 700, 3370, 889), (3848, 700, 3923, 889)]); Y = lambda p: (p - 3609) * s; F['lines'] = dict(screen=[[Y(a), Z(c)] for a, c in ((3347, 225), (3871, 225), (3892, 442), (3326, 442), (3347, 225))])
    R = view(f, (4343, 20, 4982, 892), s, s, 4662.5, oz, thr=215, flip=-1, no=[(4200, 360, 4350, 500), (4978, 360, 5070, 500), (4343, 889, 4982, 895)], fill=[(4352, 700, 4500, 889), (4826, 700, 4974, 889)])
    return dict(size=dict(length=6.96, width=2.01, height=2.72, wheelbase=4.325, wheel=.36, mid=-.295), hide=['mirror', 'wiper', 'aerial', 'plate'], views=dict(side=S, front=F, rear=R, top=plan(3.185, -3.776, 1.005, .46, .16, .15, .03)))


def plan(xf, xr, w, rf, rr, cf=.09, cr=.02):
    """Where no plan is drawn: from the drawn length and width, and the corners as photographs show them."""
    a = np.radians(np.linspace(0, 90, 12)); y = np.linspace(-(w - rf), w - rf, 21); r = []
    r += [(xf - cf * (abs(q) / w) ** 2.2, q) for q in y]; x0 = r[-1][0]; r += [(x0 - rf + rf * np.cos(t), w - rf + rf * np.sin(t)) for t in a[1:]]; r += [(xr + rr - rr * np.sin(t), w - rr + rr * np.cos(t)) for t in a]; q = r[len(y):]; r += [(x, -y_) for x, y_ in q[::-1]]
    return dict(outline=np.round(r, 4).tolist(), lines={}, derived=True)


if __name__ == '__main__':
    for n in sys.argv[1:]:
        o = os.path.join(HERE, n); os.makedirs(o, exist_ok=True); j = globals()[n](); json.dump(j, open(os.path.join(o, 'blueprint_lines.json'), 'w'), separators=(',', ':'))
        for v, q in j['views'].items(): p = np.array(q['outline']); print(n, v, p.min(0), p.max(0), len(p))
