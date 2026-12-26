"""The engine across the bay (the 1.6 four, or three or six cylinders as spec.py says): crank along y, belt end on the right, gearbox on the left,
intake in front, exhaust behind; and everything round it under the bonnet. An engine that stands along the car is built the same and turned by
place(): its belt end looks forward, the intake is on the left and the exhaust on the right."""
from kit import *
from spec import C as SP
NC = SP['engine']['cyl']; LONG = SP['engine']['lay'] == 'long'; DY = (4 - NC) * .084          # DY: how far the belt end moves (fewer cylinders: inwards)

EX, EZ = 1.500, .400                               # the crank's axis (x, z)
LEAN = 8                                           # the block leans back (degrees)
CY = [-.300, -.216, -.132, -.048] if NC == 4 else [-.048 - .084 * (NC - 1 - i) for i in range(NC)]                  # the cylinders (y), bores 84 mm apart
Y0, Y1 = -.352 + DY, .004                               # the block's two ends
L_ = lambda g: g.rot('y', -LEAN, (EX, 0, EZ))      # from the upright engine to the leaning one
def Lp(p):
    a = np.radians(-LEAN); x, y, z = p[0] - EX, p[1], p[2] - EZ; return np.array([EX + x * np.cos(a) + z * np.sin(a), y, EZ - x * np.sin(a) + z * np.cos(a)])
YB = -.398 + DY                                          # the belt's plane
PUL = {'crank': (EX, EZ, .072), 'ac': (1.625, .345, .056), 'alt': (1.640, .560, .029), 'tens': (1.575, .470, .034), 'pump': (1.435, .535, .055)}


def wheel(r, w=.024, sp=0):
    g = lathe([(.012, -w / 2 + .003), (r * .55, -w / 2 + .003), (r - .006, -w / 2 + .002), (r, -w / 2), (r + .0025, -w / 2)] + [(r + (.0 if i % 2 else -.0018), -w / 2 + .003 + (w - .006) * i / 10) for i in range(11)] + [(r + .0025, w / 2), (r, w / 2), (r - .006, w / 2 - .002), (r - .008, w / 2 - .009), (r * .45, w / 2 - .010), (r * .40, w / 2 - .002), (.012, w / 2 - .002)], 48, 'y')
    return g


def belt(P, w=.0225, t=.0045):
    """A belt round pulleys given in order (x, z, r, +1 inside the loop / -1 its back rides on it)."""
    n = len(P); seg = []
    for i in range(n):
        x0, z0, r0, s0 = P[i]; x1, z1, r1, s1 = P[(i + 1) % n]; d = np.array([x1 - x0, z1 - z0]); L = np.linalg.norm(d); d = d / L; q = np.array([-d[1], d[0]]); k = (s0 * r0 - s1 * r1) / L; m = q * np.sqrt(1 - k * k) + d * k; seg.append((np.array([x0, z0]) + m * r0 * s0, np.array([x1, z1]) + m * r1 * s1))
    pts = []
    for i in range(n):
        c = np.array(P[i][:2]); a = seg[i - 1][1]; b = seg[i][0]; s = P[i][3]; a0 = np.arctan2(*(a - c)[::-1]); a1 = np.arctan2(*(b - c)[::-1]); da = (a1 - a0) % (2 * np.pi); da = da - 2 * np.pi if s > 0 and da > 0 else da
        for u in np.linspace(0, 1, 14): pts.append(c + P[i][2] * np.array([np.cos(a0 + da * u), np.sin(a0 + da * u)]))
        for u in (.25, .5, .75): pts.append(seg[i][0] * (1 - u) + seg[i][1] * u)
    p = np.array(pts); return sweep(np.column_stack([p[:, 0], np.full(len(p), YB), p[:, 1]]), np.array([(-t / 2, -w / 2), (t / 2, -w / 2), (t / 2, w / 2), (-t / 2, w / 2)]), True, up=(0, 1, 0))


BELT_END = ('alternator', 'ac_compressor', 'water_pump', 'belt_tensioner', 'oil_cap')            # what sits at the belt end and goes with it
OWN = ('airbox', 'air_filter', 'intake_hose', 'air_duct', 'ac_pipes')                            # not on an engine along the car: long_bay() has its own


def place(p):
    """A point of the engine built across the bay, on an engine along the car: a quarter turn about its own middle."""
    p = np.asarray(p, float); c = np.array([EX, (Y0 + Y1) / 2, EZ]); q = p - c; return np.stack([-q[..., 1], q[..., 0], q[..., 2]], -1) + [EX + SP['engine'].get('dx', 0), SP['engine'].get('dy', 0), EZ]


def build(c):
    if NC != 4 or LONG:
        real = c.add
        class W:                                            # (the same calls, with the belt end moved and the parts of the bay left out)
            nodes = c.nodes
            def __getattr__(s, k, c0=c): return getattr(c0, k)
            def add(s, n, g, m, *a, **k):
                b = n.split('/')[1]
                if LONG and b in OWN: return
                real(n, g.at(0, DY, 0) if b in BELT_END and DY else g, m, *a, **k)
        c = W()
    A = c.add; S = 'engine'; up = lambda z, x=0, y=0: (x, y, z); ym = (Y0 + Y1) / 2; hy = (Y1 - Y0) / 2
    c.group('engine', 'car', (1.45, 0, .55), S); E = 'engine'
    def block(P):
        x, y, z = P.T; X = x - EX; d = smin(dbox(P, (EX, ym, .515), (.062, hy, .115), .014), dbox(P, (EX, ym, .385), (.105, hy, .070), .022), .05)
        for cy in CY: d = smin(d, np.maximum(np.hypot(X, y - cy) - .066, np.abs(z - .55) - .078), .012)                # the bores show in the walls
        for yy in np.linspace(Y0 + .02, Y1 - .02, 6): d = smin(d, np.maximum(np.abs(y - yy) - .0035, dbox(P, (EX, yy, .43), (.108, .02, .10), .02)), .006)
        d = smin(d, dbox(P, (EX, ym, .624), (.082, hy + .002, .008), .003), .006); return smin(d, np.maximum(np.abs(y - (Y1 - .008)) - .008, np.hypot(X, z - EZ) - .150), .008)
    A('engine/block', L_(solid(block, (1.33, Y0 - .03, .29), (1.67, Y1 + .03, .66), .0075, .30)), 'alu_cast', E, S, (0, 0, .35), dirt=.4)
    A('engine/core_plugs', L_(join([lathe([(0, .002), (.013, .002), (.016, .0), (.017, .004), (.014, .005)], 24, 'x').at(EX + .067, (a + b) / 2, .47) for a, b in zip(CY[:-1], CY[1:])])), 'zinc', 'engine/block', S, (.30, 0, .35))
    def head(P):
        x, y, z = P.T; X = x - EX; d = dbox(P, (EX, ym, .678), (.088, hy, .044), .010); d = smin(d, dbox(P, (EX, ym, .727), (.105, hy + .004, .008), .003), .008)
        for cy in CY: d = smin(d, dcap(P, (EX + .06, cy, .665), (EX + .118, cy, .690), .026), .012); d = smin(d, dcap(P, (EX - .06, cy, .660), (EX - .108, cy, .655), .024), .012)
        return d
    A('engine/head', L_(solid(head, (1.36, Y0 - .03, .62), (1.64, Y1 + .03, .75), .0065, .32)), 'alu_cast', E, S, (0, 0, .62)); A('engine/head_gasket', L_(box(.168, 2 * hy + .004, .0016, .0005, (EX, ym, .6330))), 'steel', E, S, (0, 0, .48))
    vo = lambda e: outline([(EX - .100 - e, Y0 - .002 - e, .02), (EX + .100 + e, Y0 - .002 - e, .02), (EX + .100 + e, Y1 + e, .02), (EX - .100 - e, Y1 + e, .02)])
    def vc(P):
        x, y, z = P.T; X = x - EX; d = smax(dbox(P, (EX, ym, .752), (.096, hy - .002, .034), .020), .735 - z, .001)
        for s in (1, -1): d = smin(d, smax(np.hypot(X - s * .058, z - .745) - .044, np.abs(y - ym) - hy + .010, .008), .012)                  # over the two camshafts
        for cy in CY: d = smin(d, np.maximum(np.hypot(X, y - cy) - .024, z - .7905), .006)
        for yy in np.arange(Y0 + .035, Y1, .021): d = d - .0016 * np.exp(-((y - yy) / .0035) ** 2) * (np.abs(X) > .030)
        return d
    A('engine/valve_cover', L_(solid(vc, (1.38, Y0 - .02, .735), (1.62, Y1 + .02, .81), .0042, .34) + ext(vo(0), .006, .001).at(0, 0, .734)), 'cover', E, S, (0, 0, .88)); A('engine/valve_cover', L_(join([bolt(.006).at(EX + sx * .093, y, .7405) for sx in (1, -1) for y in np.linspace(Y0 + .012, Y1 - .014, 5)])), 'bolt')
    A('engine/oil_cap', L_(lathe([(0, .026), (.016, .026), (.022, .022), (.0225, .006), (.019, 0), (0, 0)], 28).at(EX + .058, -.300 + .02, .786) + box(.034, .008, .010, .003, (EX + .058, -.280, .813))), 'yellow_pl', E, S, (0, 0, 1.10))
    for i, cy in enumerate(CY):
        A('engine/ignition_coil_%d' % (i + 1), L_(box(.030, .034, .030, .005, (EX, cy, .807)) + box(.030, .020, .016, .003, (EX + .026, cy, .812)) + cyl(.012, .05, .002, 18).at(EX, cy, .755)), 'nylon', E, S, (0, 0, 1.12)); A('engine/ignition_coil_%d' % (i + 1), L_(box(.018, .024, .018, .003, (EX + .048, cy, .812))), 'cable'); A('engine/ignition_coil_%d' % (i + 1), L_(bolt(.006).at(EX - .021, cy, .802) + ext(rrect(.022, .016, .006), .004, .001).at(EX - .021, cy, .797)), 'bolt')
        A('engine/spark_plug_%d' % (i + 1), L_(cyl(.0055, .05, .001, 12).at(EX, cy, .685) + lathe([(.0095, .0), (.0095, .014)], 6).at(EX, cy, .674) + cyl(.0068, .022, .001, 14).at(EX, cy, .652) + tube(np.array([(EX + .005, cy, .652), (EX + .005, cy, .646), (EX - .001, cy, .646)]), .0012, 6)), 'label', E, S, (0, 0, .74))
    hr = smooth_path([(EX + .062, Y0 + .03, .830), (EX + .066, -.17, .828), (EX + .062, Y1 - .02, .828), (EX + .02, Y1 + .06, .790), (EX - .06, .10, .74)], 8); A('engine/coil_harness', L_(tube(hr, .0062, 10)), 'cable', E, S, (0, 0, 1.0))
    # intake: a moulded plenum in front with four runners, the throttle at its left end
    PX, PZ = 1.665, .640
    def pl(P):
        x, y, z = P.T; d = smax(np.hypot((x - PX) * 1.05, z - PZ) - .044, np.abs(y - ym) - hy + .012, .018)
        for cy in CY:
            e = Lp((EX + .112, cy, .690)); d = smin(d, np.minimum(dcap(P, (PX + .008, cy, PZ - .02), (PX - .030, cy, PZ + .092), .0245), dcap(P, (PX - .030, cy, PZ + .092), e, .0235)), .018)
            d = d - .0014 * np.exp(-((y - cy) / .003) ** 2)
        for yy in np.arange(Y0 + .03, Y1 - .02, .0205): d = d - .0016 * np.exp(-((y - yy) / .003) ** 2) * (z < PZ + .02)
        return d
    A('engine/intake_manifold', solid(pl, (1.53, Y0 - .02, .56), (1.75, Y1 + .02, .80), .0052, .32), 'nylon', E, S, (.42, 0, .42)); e = Lp((EX + .112, ym, .690)); fl_ = ext(outline([(.034, -hy + .004, .012), (.034, hy - .004, .012), (-.034, hy - .004, .012), (-.034, -hy + .004, .012)]), .009, .002).rot('y', 90 - LEAN - 8).at(*Lp((EX + .100, ym, .686))); A('engine/intake_manifold', fl_, 'nylon')
    rail = np.array([Lp((EX + .100, Y0 + .02, .745)), Lp((EX + .100, Y1 - .02, .745))]); A('engine/fuel_rail', tube(rail, .0085, 14) + tube(bend([rail[1], rail[1] + (-.0, .05, 0), (1.32, .07, .70), (1.10, .10, .56), (1.05, .10, .50)], .03), .0042, 8), 'zinc', E, S, (.25, 0, .80))
    for i, cy in enumerate(CY): p = Lp((EX + .100, cy, .740)); q = Lp((EX + .095, cy, .692)); A('engine/injector_%d' % (i + 1), cyl(.0068, np.linalg.norm(q - p), .001, 14).aim(p, q) + box(.012, .010, .014, .002, p + (.014, .0, -.018)), 'orange_pl', E, S, (.32, 0, .72))
    A('engine/throttle_body', lathe([(.027, 0), (.036, .0), (.036, .008), (.030, .010), (.030, .042), (.0335, .044), (.0335, .058), (.027, .058), (.027, 0)], 36, 'y').at(PX, Y1 - .012, PZ) + box(.030, .050, .062, .008, (PX + .040, Y1 + .018, PZ + .002)) + ext(rrect(.082, .082, .014), .007, .001, [circle(.027, 24)], 'y').at(PX, Y1 - .006, PZ), 'alu', E, S, (.46, .22, .42)); A('engine/throttle_plate', cyl(.0268, .0015, .0004, 30, 'y').rot('x', 12).at(PX, Y1 + .02, PZ), 'brass', 'engine/throttle_body', S, (.46, .36, .42)); A('engine/throttle_body', box(.02, .024, .026, .003, (PX + .062, Y1 + .018, PZ + .01)), 'cable')
    # the air box beside the battery's place, on the left front, its hose to the throttle
    BX = np.array([1.690, .335, .620])
    def ab(P):
        d = dbox(P, BX, (.125, .105, .078), .024); x, y, z = P.T
        for xx in np.arange(1.60, 1.80, .024): d = d + .0022 * np.exp(-((x - xx) / .004) ** 2) * (z > BX[2] + .05)
        return smin(d, dcyl(P, BX + (-.03, -.10, .010), BX + (-.03, -.150, .010), .035, .003), .008)
    A('engine/airbox', solid(ab, BX - (.15, .17, .10), BX + (.15, .13, .10), .0062, .32) + ext(rrect(.262, .222, .026), .009, .002).at(BX[0], BX[1], BX[2] + .012), 'nylon', E, S, (.30, .15, .62)); A('engine/airbox', join([box(.018, .008, .034, .002, (BX[0] + sx, BX[1] + sy * .113, BX[2] + .016)) for sx in (-.08, .08) for sy in (1, -1)]), 'zinc')
    A('engine/air_filter', join([ext(np.array([(BX[0] - .105, BX[2] - .030), (BX[0] + .105, BX[2] - .030), (BX[0] + .105, BX[2] + .004), (BX[0] - .105, BX[2] + .004)]), .003, .0005, axis='y').at(0, BX[1] - .08 + i * .0085, 0) for i in range(20)]), 'label', E, S, (.30, .15, .92))
    A('engine/intake_hose', hose([(BX[0] - .03, BX[1] - .150, BX[2] + .010), (1.662, .145, .632), (1.664, .10, .640), (PX, Y1 + .040, PZ)], .0345, 26, 10, 9), 'rubber', E, S, (.45, .15, .58)); A('engine/intake_hose', clamp(.0355, axis='y').at(BX[0] - .03, BX[1] - .140, BX[2] + .010) + clamp(.0355, axis='y').at(PX, Y1 + .048, PZ), 'zinc'); A('engine/air_duct', hose([(1.76, .335, .60), (1.83, .335, .665), (1.90, .30, .700), (1.955, .28, .705)], .030, 18, 8), 'nylon', E, S, (.58, .15, .55))
    # exhaust manifold: four bent tubes into one, with its shield
    ME = np.array([1.262, -.10, .430]); g = []
    for cy in CY:
        a = Lp((EX - .102, cy, .655)); g.append(tube(bend([a, a + (-.060, 0, .002), a * [0, .5, 0] + (1.335, ME[1] * .5, .555), ME + (.004, (cy + .17) * .12, .045), ME], .045, 7), .0185, 16))
    A('exhaust/manifold', join(g) + lathe([(.030, -.012), (.036, .0), (.040, .022), (.044, .050)], 28).at(*ME) + ext(outline([(-.028, -hy + .004, .012), (.028, -hy + .004, .012), (.028, hy - .004, .012), (-.028, hy - .004, .012)]), .010, .002).rot('y', -90 - LEAN).at(*Lp((EX - .098, ym, .655))), 'cat_steel', E, 'exhaust', (-.32, 0, .32), rust=1); A('exhaust/manifold', join([bolt(.008).rot('y', -90 - LEAN).at(*Lp((EX - .108, cy + d, .655 + dz))) for cy in CY for d, dz in ((.032, .016),)]), 'bolt')
    sh = lambda x, y: .030 * np.sin(np.clip((y - Y0) / (Y1 - Y0), 0, 1) * np.pi) ** .6 + .018 * np.sin(np.clip(x / .185, 0, 1) * np.pi) + .003 * np.exp(-((np.abs(y - (Y0 + Y1) / 2) - .07) / .006) ** 2) + .0012 * np.sin(x * 170) * np.sin(y * 170); A('exhaust/manifold_shield', sheet(sh, 0, .185, Y0 + .02, Y1 - .02, .0085, [hole2(.03, y, .005) for y in (-.31, -.03)], t=.0008, keep=.8)._map([[0, 0, -1], [0, 1, 0], [-1, 0, 0]]).rot('y', 14).at(1.300, 0, .700), 'foil', E, 'exhaust', (-.48, 0, .42))
    # accessories and the belt round them
    x, z, r = PUL['alt']; A('engine/alternator', lathe([(0, -.095), (.030, -.095), (.052, -.088), (.060, -.074), (.0615, -.020), (.0615, .030), (.058, .044), (.040, .052), (0, .052)], 40, 'y').at(x, -.300, z) + join([box(.004, .036, .010, .001, (.0605, 0, 0)).rot('y', a).at(x, -.318, z) for a in range(0, 360, 20)]) + join([cyl(.010, .07, .002, 16, 'y').at(x + a, -.345, z + b) for a, b in ((-.062, .03), (.02, -.066))]), 'alu_cast', E, S, (.55, -.12, .05)); A('engine/alternator', box(.030, .016, .030, .004, (x + .02, -.250, z + .022)) + tube(smooth_path([(x, -.245, z + .03), (x - .0, -.18, z + .06), (1.70, -.05, .50), (1.70, .12, .46)], 8), .0055, 8), 'cable')
    x, z, r = PUL['ac']; A('engine/ac_compressor', lathe([(0, -.150), (.040, -.150), (.047, -.142), (.047, -.090), (.0575, -.084), (.0575, -.010), (.050, .0), (.034, .010), (0, .010)], 40, 'y').rot('z', 180).at(x, -.375, z) + join([cyl(.011, .10, .002, 16, 'x').at(x - .09, y, z + s * .045) for y in (-.33, -.25) for s in (1, -1)]) + box(.045, .05, .034, .006, (x, -.27, z + .060)), 'alu_cast', E, S, (.50, -.12, -.28)); A('engine/ac_pipes', tube(bend([(x - .01, -.27, z + .075), (x + .01, -.27, z + .13), (1.78, -.36, .50), (1.835, -.36, .52)], .03), .0085, 12) + tube(bend([(x + .014, -.27, z + .075), (x + .035, -.29, z + .11), (1.75, -.41, .60), (1.62, -.435, .700), (1.18, -.432, .700), (1.05, -.42, .655), (.80, -.41, .650), (.725, -.40, .62)], .05), .0065, 12), 'alu', E, S, (.35, -.35, .30))
    x, z, r = PUL['pump']; A('engine/water_pump', solid(lambda P: smin(dcyl(P, (x, -.352, z), (x, -.380, z), .040, .003), dcap(P, (x, -.358, z), (x - .05, -.352, z + .045), .018), .015), (x - .09, -.40, z - .06), (x + .06, -.33, z + .08), .005, .4), 'alu_cast', E, S, (-.15, -.32, .28))
    c.group('engine/crank', E, (EX, YB, EZ), S, spin='engine', axis=(0, 1, 0), ratio=1); A('engine/crank_pulley', wheel(PUL['crank'][2]).at(EX, YB, EZ) + lathe([(0, .012), (.016, .012), (.016, -.004), (0, -.004)], 6, 'y').rot('z', 180).at(EX, YB - .010, EZ) + join([cyl(.007, .003, .0005, 14, 'y').at(.045 * np.cos(a), -.0125, .045 * np.sin(a)).at(EX, YB, EZ) for a in np.arange(3) * 2.094]), 'steel_black', 'engine/crank', S, (0, -.40, 0))
    for k, n in (('alt', 'alternator_pulley'), ('pump', 'water_pump_pulley'), ('ac', 'ac_pulley')): x, z, r = PUL[k]; c.group('engine/' + n + '_axis', E, (x, YB, z), S, spin='belt', axis=(0, 1, 0), ratio=.072 / r); A('engine/' + n, wheel(r).at(x, YB, z) + cyl(.010, .012, .002, 6, 'y').at(x, YB - .016, z), 'steel', 'engine/' + n + '_axis', S, {'alt': (.60, -.46, .05), 'pump': (-.12, -.48, .28), 'ac': (.50, -.46, -.28)}[k])
    x, z, r = PUL['tens']; A('engine/belt_tensioner', cyl(r, .024, .002, 36, 'y', hole=.008).at(x, YB - .012, z) + bolt(.010).rot('x', 90).at(x, YB - .012, z), 'plastic_sm', E, S, (.18, -.46, .12)); A('engine/belt_tensioner', cyl(.030, .026, .003, 28, 'y').at(x - .045, YB + .016, z - .015) + sweep([(x - .045, YB + .018, z - .015), (x, YB + .018, z)], rrect(.024, .010, .003), up=(0, 1, 0)), 'alu_cast')
    A('engine/drive_belt', belt([(*PUL['crank'][:2], PUL['crank'][2] + .003, 1), (*PUL['pump'][:2], PUL['pump'][2] + .003, 1), (*PUL['tens'][:2], PUL['tens'][2] + .0025, -1), (*PUL['alt'][:2], PUL['alt'][2] + .003, 1), (*PUL['ac'][:2], PUL['ac'][2] + .003, 1)]), 'rubber', E, S, (0, -.58, 0))
    A('engine/timing_cover', L_(ext(outline([(EX - .098, .335, .03), (EX + .098, .335, .03), (EX + .080, .60, .04), (EX + .098, .77, .03), (EX - .098, .77, .03), (EX - .080, .60, .04)]), .024, .005, axis='y').at(0, Y0, 0) + join([bolt(.007).rot('x', 90).at(EX + sx, Y0 - .024, zz) for sx in (-.084, .084) for zz in (.36, .50, .66, .75)])), 'cover', E, S, (0, -.24, .25))
    # sump, filter, dipstick
    def pan(P): x, y, z = P.T; return smin(dbox(P, (EX, ym, .302), (.098, hy - .002, .020), .012), dbox(P, (EX - .005, ym + .05, .262), (.085, .110, .046), .022), .03) - .0012 * np.exp(-((np.abs(y - ym) - .06) / .004) ** 2)
    A('engine/oil_pan', solid(pan, (1.38, Y0 - .02, .20), (1.62, Y1 + .02, .34), .007, .34) + ext(vo(.004), .005, .001).at(0, 0, .318), 'alu_cast', E, S, (0, 0, -.32), dirt=.7); A('engine/oil_pan', bolt(.014, .008).rot('x', 180).at(EX - .01, ym + .05, .216) + join([bolt(.006).rot('x', 180).at(EX + sx * .097, y, .318) for sx in (1, -1) for y in np.linspace(Y0 + .02, Y1 - .02, 5)]), 'bolt')
    A('engine/oil_filter', lathe([(0, -.082), (.028, -.082), (.036, -.077), (.038, -.070), (.038, -.006), (.036, 0), (0, 0)], 36, 'x').rot('z', 180).rot('y', 18).at(1.612, -.18, .400), 'blue_pl', E, S, (.42, 0, -.12)); A('engine/oil_filter', join([box(.018, .003, .007, .001, (.074, .0355, 0)).rot('x', a) for a in range(0, 360, 24)]).rot('y', 18).at(1.612, -.18, .400), 'blue_pl')
    dp = bend([(1.595, -.045, .345), (1.640, -.035, .50), (1.625, -.030, .74), (1.610, -.028, .835)], .08, 6); A('engine/dipstick', tube(dp, .0042, 8), 'steel', E, S, (.28, .05, .75)); A('engine/dipstick', tube(np.array([(1.610, -.028, .835) + .014 * np.array([np.cos(a), np.sin(a), 1 + 0 * a]) * [1, 1, 0] + (0, 0, .004) for a in np.linspace(0, 6.2832, 20, endpoint=False)]), .0036, 8, True) + cyl(.006, .012, .002, 12).at(1.610, -.028, .826), 'yellow_pl')
    if LONG:
        for n, d in c.nodes.items():
            if n != 'engine' and n.split('/')[1] in OWN: continue
            turn_node(d)
        long_bay(c, S)
    cooling(c, S); bay(c, S)


def long_bay(c, S):
    """The intake of an engine along the car: the air box on the left behind the lamp, its hose back to the throttle; the air conditioning's pipes."""
    A = c.add; BX = np.array([1.600, .470, .630]); th = place((1.665, Y1 + .055, .640)); t2 = place((1.665, Y1 + .12, .640)); mo = BX + (-.12, -.02, .01)
    def ab(P):
        d = dbox(P, BX, (.105, .095, .078), .024); x, y, z = P.T
        for xx in np.arange(1.50, 1.70, .024): d = d + .0022 * np.exp(-((x - xx) / .004) ** 2) * (z > BX[2] + .05)
        return smin(d, dcyl(P, BX + (-.09, -.02, .010), BX + (-.145, -.02, .010), .037, .003), .008)
    A('engine/airbox', solid(ab, BX - (.17, .12, .10), BX + (.13, .12, .10), .0062, .32) + ext(rrect(.222, .202, .026), .009, .002).at(BX[0], BX[1], BX[2] + .012), 'nylon', 'car', S, (.20, .15, .62)); A('engine/air_filter', join([ext(np.array([(BX[0] - .085, BX[2] - .030), (BX[0] + .085, BX[2] - .030), (BX[0] + .085, BX[2] + .004), (BX[0] - .085, BX[2] + .004)]), .003, .0005, axis='y').at(0, BX[1] - .07 + i * .0085, 0) for i in range(17)]), 'label', 'car', S, (.20, .15, .92))
    A('engine/intake_hose', hose([mo + (-.02, 0, 0), mo + (-.10, -.01, .005), (t2 + mo) / 2 + (-.06, .02, .01), t2, th], .0345, 26, 10, 9), 'rubber', 'car', S, (.0, .15, .78)); A('engine/air_duct', hose([BX + (.09, 0, 0), BX + (.17, -.02, .05), (1.86, .40, .700), (1.93, .34, .705)], .030, 18, 8), 'nylon', 'car', S, (.48, .15, .55))
    p = place((1.625, -.27 + DY, .42)); A('engine/ac_pipes', tube(bend([p, p + (.03, .03, .05), (1.80, .30, .50), (1.835, .30, .52)], .03), .0085, 12) + tube(bend([p + (-.03, 0, 0), p + (-.05, .10, .05), (1.40, .36, .52), (1.05, .33, .60), (.725, .30, .62)], .04), .0065, 12), 'alu', 'car', S, (.0, .30, .30))


def turn_node(d):
    M = np.array([[0, -1., 0], [1, 0, 0], [0, 0, 1]]); o = place(np.zeros(3)); d['geo'] = [(m, g._map(M, o)) for m, g in d['geo']]; x = d['x']
    if d['pivot'] is not None: d['pivot'] = place(d['pivot'])
    if 'axis' in x and not isinstance(x['axis'], str): x['axis'] = tuple(M @ np.array(x['axis'], float))
    if d.get('out') is not None: d['out'] = tuple(M @ np.array(d['out'], float) * [.35, 1, 1])


def hole2(cx, cy, r): return lambda x, y: np.hypot(x - cx, y - cy) - r


def cooling(c, S):
    A = c.add; RX = 1.862
    A('engine/radiator', box(.026, .640, .360, .002, (RX, 0, .485)), 'fins', 'car', S, (.48, 0, .28)); A('engine/radiator', box(.042, .034, .380, .010, (RX, .335, .485)) + box(.042, .034, .380, .010, (RX, -.335, .485)) + cyl(.0175, .035, .002, 22, 'x').rot('z', 180).at(RX - .015, -.335, .625) + cyl(.0175, .035, .002, 22, 'x').rot('z', 180).at(RX - .015, .335, .345), 'nylon')
    A('engine/ac_condenser', box(.016, .620, .340, .002, (RX + .032, 0, .490)), 'fins', 'car', S, (.66, 0, .28)); A('engine/ac_condenser', cyl(.010, .34, .002, 14).at(RX + .032, .316, .32) + cyl(.010, .34, .002, 14).at(RX + .032, -.316, .32) + cyl(.017, .28, .004, 20).at(RX + .034, .345, .34), 'alu')
    FC = np.array([RX - .058, .03, .490]); o = outline([(-.275, -.175, .03), (.275, -.175, .03), (.275, .175, .03), (-.275, .175, .03)]); A('engine/fan_shroud', ext(o, .012, .003, [circle(.155, 60)], 'x').at(RX - .032, .03, .490) + lathe([(.155, -.040), (.163, -.040), (.166, -.034), (.172, .0), (.172, .006), (.157, .006), (.155, .0)], 60, 'x').at(RX - .030, .03, .490) + join([sweep([FC + (.0, .040 * np.cos(a), .040 * np.sin(a)), FC + (-.004, .160 * np.cos(a), .160 * np.sin(a))], rrect(.012, .006, .002), up=(1, 0, 0)) for a in np.arange(4) * np.pi / 2 + .5]), 'nylon', 'car', S, (.34, 0, .28))
    c.group('engine/fan_axis', 'car', FC, S, spin='fan', axis=(1, 0, 0)); bl = []
    for k in range(7):
        r = np.linspace(.040, .150, 7); s = np.linspace(-1, 1, 6); R, U = np.meshgrid(r, s, indexing='ij'); an = .10 * (R / .15) ** 2 * 1.6 + U * (.016 + .012 * (R - .04) / .11) / R; X = .016 - U * .012 * (1.15 - R * 3) + .003 * U * U; V = np.stack([X, R * np.cos(an), R * np.sin(an)], -1).reshape(-1, 3); i, j = [q.ravel() for q in np.meshgrid(np.arange(6), np.arange(5), indexing='ij')]; q = i * 6 + j; t = np.vstack([np.column_stack([q, q + 1, q + 7]), np.column_stack([q, q + 7, q + 6])]); bl.append((Geo(V, t) + Geo(V - (.0022, 0, 0), t[:, ::-1])).rot('x', k * 360 / 7))
    A('engine/fan', join(bl).at(*FC) + lathe([(0, .030), (.030, .030), (.041, .024), (.043, .004), (0, .004)], 36, 'x').at(*FC) + lathe([(.1495, .004), (.1525, .004), (.1525, .022), (.1495, .022), (.1495, .004)], 60, 'x').at(*FC), 'plastic_sm', 'engine/fan_axis', S, (.20, 0, .28)); A('engine/fan_motor', lathe([(0, -.040), (.026, -.040), (.032, -.034), (.033, .0), (0, .0)], 30, 'x').at(*FC), 'steel_black', 'engine/fan_shroud', S, (.12, 0, .28))
    A('engine/radiator_hose_upper', hose([(RX - .050, -.335, .625), (1.770, -.330, .645), (1.730, -.20, .705), (1.62, .02, .742), (1.50, .045, .715)] if not LONG else [(RX - .050, -.335, .625), (1.76, -.330, .66), (1.62, -.27, .72), place((1.40, .10, .735)), place((1.48, .045, .715))], .0190, 18, 10), 'rubber', 'car', S, (.22, 0, .72)); A('engine/radiator_hose_upper', clamp(.0195, axis='x').at(RX - .040, -.335, .625), 'zinc')
    A('engine/radiator_hose_lower', hose([(RX - .050, .335, .345), (1.74, .30, .330), (1.66, .10, .300), (1.62, -.05, .310), (1.60, -.10, .36)] if not LONG else [(RX - .050, .335, .345), (1.76, .31, .330), (1.70, .20, .34), place((PUL['pump'][0] + .10, Y0 - .01, .47)), place((PUL['pump'][0] + .02, Y0 - .01, PUL['pump'][1]))], .0190, 18, 10), 'rubber', 'car', S, (.22, .10, -.42)); A('engine/radiator_hose_lower', clamp(.0195, axis='x').at(RX - .040, .335, .345), 'zinc'); A('engine/thermostat_housing', solid(lambda P: smin(dcap(P, (1.45, .010, .690), (1.49, .045, .715), .022), dcyl(P, (1.45, .002, .69), (1.45, .014, .69), .036, .003), .012), (1.40, -.02, .64), (1.55, .09, .76), .005, .4), 'nylon', 'engine', S, (0, .18, .55))


def bay(c, S):
    A = c.add
    def jar(name, C_, h, r, cap, cm, out, neck=.02, extra=None):
        def F(P): d = dbox(P, C_, h, r); d = d + .002 * np.exp(-((P[:, 2] - C_[2]) / .0025) ** 2); return smin(d, dcyl(P, np.array(C_) + (0, 0, h[2] - .01), np.array(C_) + (0, 0, h[2] + .016), neck, .002), .012)
        A(name, solid(F, np.array(C_) - h - .02, np.array(C_) + h + .04, .006, .34), 'white_pl', 'car', S, out); A(name, lathe([(0, .022), (neck * .8, .022), (neck + .004, .018), (neck + .005, .002), (neck, 0), (0, 0)], 28).at(C_[0], C_[1], C_[2] + h[2] + .014) + join([box(.003, .003, .012, .001, (neck + .005, 0, .010)).rot('z', a).at(C_[0], C_[1], C_[2] + h[2] + .014) for a in range(0, 360, 24)]), cm)
    jar('engine/coolant_tank', (1.66, -.560, .690), (.075, .055, .060), .035, 0, 'plastic_sm', (.1, -.35, .55), .021); A('engine/coolant_hose', hose([(1.62, -.545, .635), (1.60, -.46, .60), (1.72, -.40, .62), (1.80, -.34, .652)], .0075, 10, 8), 'rubber', 'car', S, (.1, -.30, .45))
    jar('engine/washer_tank', (1.78, .610, .560), (.065, .045, .120), .03, 0, 'blue_pl', (.2, .42, .25), .024)
    # brake booster, master cylinder and its jar on the firewall, in front of the driver
    B = np.array([.735, .365, .690]); A('engine/brake_booster', lathe([(0, 0), (.090, .0), (.112, .010), (.119, .030), (.1215, .034), (.1215, .042), (.118, .046), (.108, .072), (.075, .088), (.040, .094), (0, .094)][::1], 56, 'x').at(*B), 'steel_black', 'car', S, (.05, .10, .62)); A('engine/master_cylinder', cyl(.016, .125, .003, 24, 'x').at(B[0] + .090, B[1], B[2]) + ext(rrect(.075, .040, .014), .010, .002, axis='x').at(B[0] + .092, B[1], B[2]) + join([cyl(.006, .012, .001, 6, 'y').at(B[0] + dx, B[1] - .026, B[2]) for dx in (.14, .18)]), 'alu_cast', 'car', S, (.18, .10, .62))
    jar('engine/brake_reservoir', (B[0] + .150, B[1], B[2] + .046), (.052, .030, .026), .012, 0, 'yellow_pl', (.18, .10, .85), .019); A('engine/vacuum_hose', hose([(B[0] + .085, B[1] - .05, B[2] + .03), (.90, .24, .715), (1.10, .10, .70), (1.33, .05, .755), (1.52, .045, .77), (1.64, .0, .69)] if not LONG else [(B[0] + .085, B[1] - .05, B[2] + .03), (.92, .30, .74), place((1.665, .06, .72)), place((1.665, -.02, .69))], .0075, 10, 8), 'rubber', 'car', S, (.05, .05, .92))
    # abs block
    A('engine/abs_unit', box(.09, .075, .07, .005, (1.00, .575, .56)) + cyl(.026, .06, .003, 24, 'x').at(1.045, .575, .555), 'alu_cast', 'car', S, (-.1, .35, .35)); A('engine/abs_unit', box(.03, .078, .074, .004, (.945, .575, .56)), 'cable')
    # the battery in its tray behind the air box
    K = np.array([1.455, .350, .700]) ; K = np.array([1.180, .430, .655]); A('engine/battery', box(.175, .242, .150, .008, K) , 'plastic_sm', 'car', S, (-.05, .25, .72)); A('engine/battery', box(.180, .247, .028, .007, K + (0, 0, .083)) + join([cyl(.010, .005, .001, 18).at(K[0] - .03, K[1] - .085 + i * .034, K[2] + .097) for i in range(6)]) + box(.02, .10, .008, .003, K + (.055, 0, .099)), 'plastic'); A('engine/battery', box(.0012, .150, .075, .0004, K + (.088, 0, -.005)), 'label')
    A('engine/battery_tray', ext(rrect(.205, .275, .02), .010, .003).at(K[0], K[1], K[2] - .087) + box(.012, .30, .022, .003, K + (-.096, 0, -.068)) + join([sweep(bend([K + (dx, .06, -.085), K + (dx, .085, -.10), (K[0] + dx, .505, .545)], .02), rrect(.030, .004, .001), up=(1, 0, 0)) for dx in (-.06, .06)]), 'steel_black', 'car', S, (-.05, .25, .40))
    for y, m, n, p in ((.085, 'red_pl', 'battery_cable_positive', [(1.21, .515, .762), (1.15, .56, .77), (1.02, .60, .72), (.98, .585, .66)]), (-.085, 'cable', 'battery_cable_negative', [(1.21, .345, .762), (1.28, .30, .755), (1.34, .28, .68), (1.36, .25, .58)])):
        A('engine/' + n, hose(p, .0062, 10, 8), m, 'car', S, (-.05, .25, .92)); A('engine/' + n, box(.030, .026, .020, .004, (K[0] + .045, K[1] + y, K[2] + .108)), m); A('engine/' + n, cyl(.0088, .017, .001, 16, r2=.0080).at(K[0] + .045, K[1] + y, K[2] + .104) + bolt(.005).rot('y', 90).at(K[0] + .061, K[1] + y, K[2] + .110), 'zinc')
    F = np.array([1.055, -.545, .765]); A('engine/fuse_box', box(.235, .125, .075, .012, F), 'plastic_sm', 'car', S, (-.05, -.30, .62)); A('engine/fuse_box_lid', solid(lambda P: dbox(P, F + (0, 0, .045), (.121, .066, .014), .010) - .0016 * (np.abs(np.mod(P[:, 0], .024) - .012) < .004) * (P[:, 2] > F[2] + .05), F + (-.14, -.08, .02), F + (.14, .08, .07), .005, .4), 'plastic', 'engine/fuse_box', S, (-.05, -.30, .85))
    fu = []
    for i in range(4):
        for j in range(8): fu.append((['red_pl', 'blue_pl', 'yellow_pl', 'orange_pl'][(i * 3 + j) % 4], box(.012, .005, .010, .001, (F[0] - .085 + j * .017, F[1] - .035 + i * .022, F[2] + .040))))
    for m, g in fu: A('engine/fuses', g, m, 'engine/fuse_box', S, (-.05, -.30, .73))
    A('engine/main_harness', tube(smooth_path([(1.16, -.52, .75), (1.30, -.50, .77), (1.42, -.40, .82), (1.44, -.36, .825)], 8), .010, 12) + tube(smooth_path([(.95, -.52, .75), (.80, -.46, .80), (.752, -.30, .825), (.748, .0, .83), (.750, .20, .825), (.78, .50, .80), (.95, .56, .70), (.985, .575, .60)], 8), .011, 12), 'cable', 'car', S, (-.2, 0, .85))
    A('engine/horn', lathe([(0, .0), (.030, .0), (.040, .006), (.042, .012), (.030, .020), (0, .022)], 30, 'x').at(1.96, .22, .42), 'gloss_black', 'car', S, (.55, .1, -.1))
