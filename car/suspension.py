"""Front MacPherson struts, rear twist beam, and the steering from the wheel to the tie rods.
Moving nodes: `upright_X` rides up and down with its wheel and turns with the steering; parts with a/b (and ap/bp, the
nodes their ends sit on) are pointed from a to b every frame, and stretched too where `stretch` is set."""
from kit import *
from spec import C as SP

TOP = np.array([1.305, .572, .846])                      # the strut's top bearing
LOW = np.array([1.322, .668, .440])                      # where the strut enters the knuckle
BJ = np.array([1.335, .708, .212])                       # the lower ball joint
BF, BR = np.array([1.365, .345, .226]), np.array([1.055, .372, .222])     # the arm's bushes
TE = np.array([1.185, .700, .315]); RE = np.array([1.165, .325, .318])    # tie rod: outer end, inner end
S_ = lambda k: TOP + (LOW - TOP) * k


def build(c):
    A, B = c.add, c.both; S = 'suspension'
    for s, (x, y) in WHEELS.items():
        c.group('upright_' + s, 'car' if s[0] == 'F' else 'arm_' + s[0] + s[1], (x, y, RW), 'suspension')
    if SP['rear'] == 'beam': c.nodes['upright_RL']['parent'] = 'rear_arm_L'; c.nodes['upright_RR']['parent'] = 'rear_arm_R'
    else:
        for s in ('upright_RL', 'upright_RR'): del c.nodes[s]; c.order.remove(s)                       # rear.py has its own
    def bothF(n, g, m, p='car', o=None, **x):
        for s, q, k in (('FL', g, 1), ('FR', g.flip(), -1)):
            f = lambda v: v if not isinstance(v, (tuple, list, np.ndarray)) else (v[0], k * v[1], v[2])
            A(n.replace('#', s), q, m, p.replace('#', s), S, f(o), **{a: f(v) if a in 'ab' else v.replace('#', s) if isinstance(v, str) else v for a, v in x.items()})
    ax = lambda g, k0=0., k1=1.: g.aim(S_(k0), S_(k1))
    up = (0, .55, .45)
    # top mount: a pressed cup, rubber and the bearing
    bothF('strut_#/top_mount', lathe([(.012, -.012), (.030, -.014), (.056, -.006), (.062, .004), (.058, .012), (.040, .018), (.016, .016), (.012, .010)], 40).at(*TOP), 'rubber', 'car', (0, .35, .75)); bothF('strut_#/top_mount', ext(outline([(np.cos(a) * r, np.sin(a) * r, .02) for a, r in ((0, .084), (60 / 57.3, .055), (120 / 57.3, .084), (180 / 57.3, .055), (240 / 57.3, .084), (300 / 57.3, .055))]), .004, .0012, [circle(.03, 24)]).at(*(TOP + (0, 0, .0085))), 'steel'); bothF('strut_#/top_mount', join([bolt(.008).at(TOP[0] + .070 * np.cos(a), TOP[1] + .070 * np.sin(a), TOP[2] + .013) for a in (0, 2.094, 4.189)] + [bolt(.012, .010).at(TOP[0], TOP[1], TOP[2] + .017)]), 'bolt')
    L = np.linalg.norm(LOW - TOP); at = lambda d: d / L
    bothF('strut_#/spring_seat_upper', ax(lathe([(.018, .018), (.050, .020), (.076, .026), (.080, .036), (.077, .038), (.070, .030), (.050, .026), (.018, .024)], 40)), 'steel_black', 'car', (0, .42, .62))
    bothF('strut_#/rod', ax(cyl(.0105, .245, .002, 24).at(0, 0, -.010)), 'chrome', 'car', (0, .62, .36), a=TOP, ap='car', b=LOW, bp='upright_#')
    bothF('strut_#/bump_stop', ax(lathe([(.011, .030), (.027, .030), (.028, .044), (.022, .050), (.027, .058), (.020, .066), (.022, .076), (.013, .088), (.011, .088)], 28)), 'yellow_pl', 'strut_#/rod', (0, .75, .46))
    r = [(.030 + .004 * np.cos(k * np.pi), .030 + .0045 * k) for k in range(22)]; bothF('strut_#/dust_boot', ax(lathe([(.012, .030)] + r + [(.027, .128)], 28)), 'rubber', 'strut_#/rod', (0, .88, .38))
    SP0, SP1 = .038, .222
    bothF('strut_#/spring', ax(helix(.0665, .0063, 4.6, SP1 - SP0, 10, 30)._map(np.eye(3), (0, 0, SP0))), 'spring', 'car', (0, .50, .50), a=S_(at(SP0)), ap='car', b=S_(at(SP1)), bp='upright_#', stretch=1)
    # what turns with the wheel
    U = 'upright_#'
    bothF('upright_#/spring_seat', ax(lathe([(.0265, .232), (.045, .226), (.072, .222), (.080, .214), (.083, .216), (.076, .228), (.046, .234), (.0265, .246)], 40)), 'steel_black', U, (0, .62, .10))
    bothF('upright_#/strut_body', ax(lathe([(.0115, .168), (.020, .168), (.0265, .174), (.0265, L + .045), (.022, L + .050), (0, L + .050)], 36)), 'steel_black', U, (0, .50, -.02)); bothF('upright_#/strut_body', box(.036, .016, .030, .004, (1.285, .625, .520)) + ext(rrect(.05, .012, .004), .02, .002).at(1.322, .625, .52), 'steel_black')
    K = np.array([XF, YW - .062, RW])                       # the hub carrier's middle
    def knuckle(P):
        x, y, z = P.T; ring = np.maximum(np.hypot(x - XF, z - RW) - .056, np.abs(y - K[1]) - .024); a, b = LOW + (0, -.0, .035), LOW - (0, -.008, .045)
        col = dcap(P, a, b, .038); d = smin(ring - .004, col, .035); d = smin(d, dcap(P, (XF, K[1], RW - .03), BJ + (0, -.006, .030), .026, .021), .03)
        d = smin(d, dcap(P, (XF - .03, K[1], RW + .0), (TE[0] + .0, TE[1] - .004, TE[2] - .012), .022, .014), .03)
        for zz in (.052, -.052): d = smin(d, dcap(P, (XF + .03, K[1] - .004, RW + zz * .7), (XF + .086, K[1] - .010, RW + zz), .018, .013), .02)
        d = smax(d, -(np.hypot(x - XF, z - RW) - .036), .004); u = (P - a) @ ((b - a) / np.linalg.norm(b - a)); rad = np.linalg.norm(P - a - u[:, None] * ((b - a) / np.linalg.norm(b - a)), axis=1)
        d = smax(d, -(rad - .0268), .003); d = smax(d, -np.maximum(np.abs(x - XF) - .003, -(y - LOW[1] + .01)), .002); return smax(d, -(np.hypot(x - TE[0], y - TE[1]) - .006), .002)
    bothF('upright_#/knuckle', solid(knuckle, (1.14, .60, .19), (1.44, .75, .52), .0055, .32), 'cast_iron', U, (0, .30, 0)); bothF('upright_#/knuckle', bolt(.010, .008).rot('y', 90).at(1.362, .650, .455) + bolt(.010, .008).rot('y', 90).at(1.362, .660, .425), 'bolt')
    # lower arm: pressed, with a big opening, and its bushes
    o = outline([(BJ[0] + .020, .725, .024), (1.392, .47, .05), (1.392, .385, .03), (1.335, .375, .03), (1.29, .50, .07), (1.16, .47, .07), (1.085, .405, .02), (1.03, .400, .02), (1.045, .455, .04), (1.15, .56, .08), (1.29, .705, .05)], n=6)
    q = outline([(1.350, .60, .02), (1.352, .52, .02), (1.312, .53, .025), (1.255, .575, .03), (1.310, .655, .02)], n=5)
    arm = ext(o, .030, .008, [q], steps=3).at(0, 0, .202)
    pv = ((BF + BR) / 2); mv = dict(a=BJ, ap='upright_#', hinge='x')
    for s, k in (('FL', 1), ('FR', -1)): c.group('lower_arm_' + s, 'car', (pv[0], k * pv[1], pv[2]), S, arm=1, b=(BJ[0], k * BJ[1], BJ[2]), bp='upright_' + s)
    P_ = 'lower_arm_#'; bothF('lower_arm_#/arm', arm, 'steel_black', P_, (0, .42, -.38), dirt=.8)
    bothF('lower_arm_#/bushing_front', cyl(.024, .050, .003, 28, 'x').at(BF[0] - .025, BF[1], BF[2]), 'steel_black', P_, (.10, .30, -.38)); bothF('lower_arm_#/bushing_front', cyl(.019, .056, .003, 24, 'x', hole=.0065).at(BF[0] - .028, BF[1], BF[2]), 'rubber'); bothF('lower_arm_#/bushing_front', bolt(.010).rot('y', 90).at(BF[0] + .029, BF[1], BF[2]) + cyl(.006, .066, .001, 12, 'x').at(BF[0] - .034, BF[1], BF[2]), 'bolt')
    bothF('lower_arm_#/bushing_rear', cyl(.031, .036, .003, 32).at(BR[0], BR[1], BR[2] - .018), 'steel_black', P_, (-.10, .30, -.38)); bothF('lower_arm_#/bushing_rear', cyl(.026, .042, .003, 28).at(BR[0], BR[1], BR[2] - .021), 'rubber'); bothF('lower_arm_#/bushing_rear', bolt(.012, .009).rot('x', 180).at(BR[0], BR[1], BR[2] - .021), 'bolt')
    bothF('lower_arm_#/ball_joint', lathe([(0, -.020), (.016, -.020), (.021, -.015), (.021, .006), (.024, .008), (.024, .012), (.017, .013)], 28).at(*BJ), 'steel', P_, (0, .55, -.48)); bothF('lower_arm_#/ball_joint', lathe([(.017, .012), (.020, .018), (.018, .024), (.010, .030), (.0075, .030)], 24).at(*BJ), 'rubber'); bothF('lower_arm_#/ball_joint', cyl(.0072, .050, .001, 16).at(BJ[0], BJ[1], BJ[2] + .005) + join([bolt(.007).at(BJ[0] + a, BJ[1] - .030 + b, .232) for a, b in ((-.026, 0), (.0, -.016))]), 'bolt')
    # the stabilizer, its rubbers and links
    LB = np.array([1.225, .560, .285]); LT = np.array([1.262, .614, .520])
    for s, k in (('L', 1), ('R', -1)):                       # two halves, each following its own wheel: the bar twists between them
        c.group('stabilizer_' + s, 'car', (1.018, 0, .287), S, bar=1)
        A('stabilizer/bar_' + s, tube(bend([(1.018, 0, .287), (1.018, k * .46, .287), (1.12, k * .545, .285), LB * [1, k, 1]], .05, 8), .0112, 14), 'steel_black', 'stabilizer_' + s, S, (-.20, 0, -.45), dirt=.7)
    B('stabilizer/bushing_#', box(.040, .034, .040, .010, (1.018, .30, .285)), 'rubber', 'car', S, (-.2, .05, -.32)); B('stabilizer/bushing_#', sweep(bend([(.985, .30, .256), (.996, .30, .256), (.996, .30, .309), (1.040, .30, .309), (1.040, .30, .256), (1.052, .30, .256)], .010, 5), rrect(.003, .026, .001, 2) if False else np.array([(-.0015, -.013), (.0015, -.013), (.0015, .013), (-.0015, .013)]), up=(0, 1, 0)), 'steel')
    for s, k in (('L', 1), ('R', -1)):
        a, b = LB * [1, k, 1], LT * [1, k, 1]; h = np.linalg.norm(b - a); g = (cyl(.005, h, .001, 12) + lathe([(0, -.013), (.011, -.012), (.014, 0), (.011, .012), (0, .013)], 18) + lathe([(0, -.013), (.011, -.012), (.014, 0), (.011, .012), (0, .013)], 18).at(0, 0, h)).aim(a, b)
        A('stabilizer/link_' + s, g, 'steel_black', 'car', S, (-.1, k * .35, -.2), a=a, ap='stabilizer_' + s, b=b, bp='upright_F' + s, stretch=1); A('stabilizer/link_' + s, (bolt(.009).rot('x', 90 * k).at(0, k * .012, 0)).at(*a) + bolt(.009).rot('x', 90 * k).at(*b).at(0, -k * .012, 0), 'bolt')
    if SP['rear'] == 'beam': rear(c, S)
    steering(c)


PIV = np.array([-.915, .560, .302]); SPR = np.array([-1.205, .470, .275]); DLO, DUP = np.array([-1.455, .610, .240]), np.array([-1.395, .590, .660])


def rear(c, S):
    A, B = c.add, c.both
    for s, k in (('L', 1), ('R', -1)): c.group('rear_arm_' + s, 'car', PIV * [1, k, 1], S, trail='R' + s)
    c.group('rear_beam', 'car', PIV * [1, 0, 1], S, beam=1)
    # the beam: a V section open to the rear and down, set between the arms
    v = np.array([(-.052, -.036), (-.047, -.041), (.0, .006), (.047, -.041), (.052, -.036), (.004, .020), (-.004, .020)])
    A('rear_beam/beam', sweep([(-1.115, y, .300) for y in np.linspace(.505, -.505, 9)], v, up=(-.35, 0, 1)), 'steel_black', 'rear_beam', S, (0, 0, -.62), dirt=.8)
    A('rear_beam/torsion_bar', tube([(-1.112, .50, .283), (-1.112, -.50, .283)], .009, 12), 'steel_black', 'rear_beam', S, (0, 0, -.76))
    p = smooth_path([PIV + (0, 0, 0), (-1.02, .545, .300), (-1.14, .545, .292), (-1.24, .580, .295), (-1.335, .630, .312)], 7); arm = sweep(p, rrect(.052, .058, .016, 5), up=(0, 0, 1), scale=np.interp(np.arange(len(p)), [0, 6, 14, 28], [.75, 1, 1.15, 1.05]))
    seat = lathe([(.012, -.004), (.060, -.004), (.066, .004), (.066, .012), (.062, .012), (.060, .002), (.012, .002)], 32).at(*SPR) + ext(outline([(-1.10, .535, .02), (-1.13, .43, .03), (-1.205, .400, .04), (-1.28, .45, .03), (-1.28, .575, .02)]), .008, .002).at(0, 0, SPR[2] - .012)
    lug = ext(outline([(-1.30, .270, .02), (-1.30, .345, .02), (-1.40, .335, .03), (-1.490, .262, .024), (-1.470, .215, .024), (-1.42, .222, .03)]), .010, .002, axis='y'); plate = ext(outline([(-.062, -.060, .02), (.062, -.060, .02), (.062, .060, .02), (-.062, .060, .02)]), .010, .002, [circle(.026, 24)], 'y').at(XR, .690, RW)
    P = 'rear_arm_#'; B('rear_beam/arm_#', arm + seat + lug.at(0, .585, 0) + lug.at(0, .645, 0) + plate, 'steel_black', P, S, (0, .26, -.52), dirt=.8)
    B('rear_beam/bushing_#', cyl(.036, .062, .004, 32, 'y').at(PIV[0], PIV[1] - .031, PIV[2]), 'steel_black', P, S, (.16, .26, -.52)); B('rear_beam/bushing_#', cyl(.030, .070, .004, 28, 'y', hole=.007).at(PIV[0], PIV[1] - .035, PIV[2]), 'rubber')
    B('rear_beam/bracket_#', ext(outline([(-.868, .345, .015), (-.962, .345, .015), (-.948, .280, .03), (-.882, .280, .03)]), .004, .001, axis='y').at(0, PIV[1] - .036, 0) + ext(outline([(-.868, .345, .015), (-.962, .345, .015), (-.948, .280, .03), (-.882, .280, .03)]), .004, .001, axis='y').at(0, PIV[1] + .040, 0) + box(.13, .11, .005, .002, (-.915, PIV[1], .345)), 'steel_black', 'car', S, (.16, .20, -.32)); B('rear_beam/bracket_#', bolt(.012, .009).rot('x', -90).at(PIV[0], PIV[1] + .042, PIV[2]) + cyl(.0068, .094, .001, 12, 'y').at(PIV[0], PIV[1] - .046, PIV[2]), 'bolt')
    top = SPR + (.012, .010, .150); h = .150
    B('spring_R#/spring', helix(.052, .0056, 5.2, h, 10, 28, .046).aim(SPR + (0, 0, .004), top), 'spring', 'car', S, (0, .05, -.30), a=SPR + (0, 0, .004), ap='rear_arm_#', b=top, bp='car', stretch=1)
    B('spring_R#/seat_upper', lathe([(.016, -.018), (.030, -.016), (.040, -.004), (.060, -.002), (.060, .006), (.016, .006)], 30).at(*top), 'rubber', 'car', S, (0, .05, -.14)); B('spring_R#/seat_lower', lathe([(.014, .010), (.030, .010), (.036, .002), (.058, .002), (.058, -.004), (.014, -.004)], 30).at(*(SPR + (0, 0, .002))), 'rubber', P, S, (0, .05, -.40))
    H = np.linalg.norm(DUP - DLO)
    B('damper_R#/body', (lathe([(0, .016), (.018, .018), (.0235, .026), (.0235, .232), (.020, .238), (.006, .238)], 30) + cyl(.017, .040, .003, 24, 'y').at(0, -.020, 0)).aim(DLO, DUP), 'steel_black', 'car', S, (-.15, .42, -.18), a=DLO, ap='rear_arm_#', b=DUP, bp='car', dirt=.6); B('damper_R#/body', bolt(.010).rot('x', -90).at(*(DLO + (0, .042, 0))) + cyl(.006, .084, .001, 12, 'y').at(*(DLO - (0, .042, 0))), 'bolt')
    B('damper_R#/rod', cyl(.0062, .235, .001, 16).at(0, 0, .0).aim(DUP, DLO), 'chrome', 'car', S, (-.15, .42, .06), a=DUP, ap='car', b=DLO, bp='rear_arm_#')
    B('damper_R#/dust_tube', lathe([(.012, .018), (.026, .018), (.029, .024), (.029, .150), (.0275, .150), (.0275, .026), (.012, .022)], 28).aim(DUP, DLO), 'plastic', 'damper_R#/rod', S, (-.15, .56, .12)); B('damper_R#/top_mount', lathe([(.006, -.012), (.024, -.012), (.028, -.004), (.028, .010), (.016, .018), (.006, .018)], 28).at(*DUP), 'rubber', 'car', S, (-.15, .42, .24)); B('damper_R#/top_mount', bolt(.010).at(*(DUP + (0, 0, .018))), 'bolt')


HW = np.array([.400, .365, .930]); TILT = 24.0                    # the steering wheel's middle; its plane leans back


def steering(c):
    column(c)
    if SP['frame'] != 'ladder': rack(c)                    # (truck.py has its own)


def column(c):
    A, B = c.add, c.both; S = 'steering'; t = np.radians(TILT); AXS = np.array([np.cos(t), 0, -np.sin(t)])        # down the column
    c.group('steering/wheel', 'car', HW, S, spin='steer', axis=-AXS)
    F = lambda g: g._map(np.column_stack([[-np.sin(t), 0, -np.cos(t)], [0, 1, 0], -AXS])) .at(*HW)                # local: -x up, y left, z to the driver
    a = np.linspace(0, 2 * np.pi, 96, endpoint=False); fl = sstep(.80, .99, np.cos(a)); R = .184 - .014 * fl
    W = 'steering/wheel'; ring = np.column_stack([R * np.cos(a), R * np.sin(a), 0 * a]); thick = 1 + .10 * (np.exp(-((np.degrees(np.arctan2(np.sin(a), -np.cos(a))) - 62) / 14) ** 2) + np.exp(-((np.degrees(np.arctan2(np.sin(a), -np.cos(a))) + 62) / 14) ** 2))
    A('steering/wheel/rim', F(sweep(ring, circle(.0152, 16, .0165), True, scale=thick)), 'leather', W, S, (-.35, 0, .2)); st = np.column_stack([(R - .0150 * thick) * np.cos(a), (R - .0150 * thick) * np.sin(a), 0 * a]); A('steering/wheel/rim', F(join([tube(np.array([st[i] + (0, 0, -.0022), st[i] + (0, 0, .0022)]) * 1.0, .0007, 5) for i in range(0, 96, 1)])), 'thread')
    def hub(P):
        x, y, z = P.T; d = dbox(P, (.008, 0, .006), (.052, .070, .020), .022)
        for sg in (1, -1): d = smin(d, dbox(P, (.000, sg * .115, -.002), (.017, .062, .0065), .006), .02)
        return smin(d, dbox(P, (.115, 0, -.006), (.062, .016, .0055), .005), .02)
    A('steering/wheel/hub', F(solid(hub, (-.06, -.19, -.03), (.19, .19, .04), .0042, .35)), 'dash', W, S, (-.45, 0, .22)); A('steering/wheel/trim', F(join([sweep([(.018, k * .080, .0055), (.018, k * .168, .0065)], rrect(.004, .003, .001), up=(0, 0, 1)) for k in (1, -1)] + [box(.105, .012, .003, .001, (.118, 0, .0005))])), 'satin', W, S, (-.52, 0, .22))
    A('steering/wheel/airbag', F(solid(lambda P: smax(dbox(P, (.006, 0, .020), (.044, .058, .013), .013), -(np.hypot(P[:, 0] - .004, P[:, 1]) - .013 + 0) * 0 - .5, .001), (-.05, -.07, 0), (.06, .07, .04), .004, .4)), 'dash_low', W, S, (-.62, 0, .26)); bt = []
    for k in (1, -1):
        for i, (dx, dy) in enumerate(((-.007, .098), (-.007, .122), (.008, .098), (.008, .122))): bt.append(box(.0115, .019, .005, .0018, (dx, k * dy, .0062)))
    A('steering/wheel/buttons', F(join(bt)), 'gloss_black', W, S, (-.66, 0, .22)); A('steering/wheel/buttons', F(join([box(.0012, .007, .0008, .0002, (dx, k * dy, .0090)) for k in (1, -1) for dx in (-.007, .008) for dy in (.098, .122)])), 'label')
    C0, C1 = HW + AXS * .03, HW + AXS * .330; UJ1, UJ2 = C1 + AXS * .03, np.array([1.060, .235, .372]); PIN = np.array([1.135, .205, .322])
    A('steering/column', (cyl(.026, .27, .002, 28)).aim(C0 + AXS * .02, C1) + (box(.05, .10, .07, .008)).aim(C0 + AXS * .17, C1), 'steel_black', 'car', S, (-.15, 0, .30)); A('steering/column_shroud', solid(lambda P: dbox(P, (0, 0, .055), (.040, .048, .058), .026), (-.05, -.06, -.02), (.05, .06, .13), .005, .4).aim(C0 + AXS * .005, C1), 'dash', 'car', S, (-.25, 0, .28))
    for k, n, m in ((1, 'indicator', 'I'), (-1, 'wiper', 'W')): 
        p0 = C0 + AXS * .035; q = [p0 + (0, k * .035, .004), p0 + (-.012, k * .085, .010), p0 + (-.028, k * .150, .014)]; A('steering/stalk_' + n, tube(smooth_path(q, 6), .0062, 12, scale=np.linspace(.8, 1.25, 13)), 'dash', 'car', S, (-.3, k * .2, .2))
    c.group('steering/shaft', 'car', C1, S, spin='steer', axis=-AXS); A('steering/column_shaft', cyl(.0095, .07, .001, 16).aim(C1 - AXS * .02, C1 + AXS), 'steel', 'steering/shaft', S, (0, 0, .25))
    d = UJ2 - UJ1; d = d / np.linalg.norm(d); c.group('steering/intermediate', 'car', UJ1, S, spin='steer', axis=-d)
    A('steering/intermediate_shaft', (cyl(.0095, np.linalg.norm(UJ2 - UJ1) - .06, .001, 16).at(0, 0, .03) + cyl(.0135, .12, .002, 20).at(0, 0, .08)).aim(UJ1, UJ2), 'steel', 'steering/intermediate', S, (.05, .12, .1))
    yoke = ext(outline([(-.013, -.004, .003), (.013, -.004, .003), (.013, .020, .012), (-.013, .020, .012)]), .005, .001, [circle(.005, 12) + [0, .012]], 'x'); uj = lambda p, e: (yoke.at(-.0155, 0, -.024) + yoke.at(.0105, 0, -.024) + yoke.rot('z', 90).rot('x', 180).at(0, -.0025 + .0155, .012) + yoke.rot('z', 90).rot('x', 180).at(0, -.0025 - .0105, .012) + cyl(.0045, .030, .001, 10, 'x').at(-.015, 0, -.010) + cyl(.0045, .030, .001, 10, 'y').at(0, -.015, -.010) + cyl(.013, .018, .002, 18).at(0, 0, -.040) + cyl(.013, .018, .002, 18).at(0, 0, .008)).aim(p, e)
    A('steering/u_joint_upper', uj(UJ1, UJ2), 'steel', 'steering/intermediate', S, (.05, .16, .2)); A('steering/u_joint_lower', uj(UJ2, PIN), 'steel', 'steering/intermediate', S, (.05, .16, -.1))


def rack(c):
    A, B = c.add, c.both; S = 'steering'; UJ2 = np.array([1.060, .235, .372])
    # the rack: a tube with the pinion's tower, gaiters and tie rods
    RX, RZ = RE[0], RE[2]
    A('steering/rack_housing', cyl(.0225, .50, .003, 30, 'y').at(RX, -.25, RZ) + cyl(.029, .10, .004, 30, 'y').at(RX, .15, RZ) + lathe([(.0, -.062), (.021, -.060), (.024, -.052), (.024, .03), (.017, .046), (.0125, .052), (.0125, .060), (.0085, .061), (.0085, .098), (0, .098)], 28).aim((RX, .205, RZ), UJ2) + join([ext(outline([(-.045, -.016, .012), (.045, -.016, .012), (.045, .016, .012), (-.045, .016, .012)]), .034, .005, [circle(.007, 14) + [-.030, 0], circle(.007, 14) + [.030, 0]]).at(RX, y, RZ - .050) for y in (.10, -.205)]), 'alu_cast', 'car', S, (-.1, 0, -.34), dirt=.5)
    A('steering/rack_motor', lathe([(0, 0), (.030, 0), (.036, .006), (.036, .085), (.030, .092), (0, .092)], 32, 'y').at(RX - .055, -.055, RZ + .030) + box(.05, .055, .05, .01, (RX - .028, .02, RZ + .015)), 'alu_cast', 'steering/rack_housing', S, (-.25, 0, -.28)); A('steering/rack_motor', box(.036, .045, .026, .004, (RX - .055, -.01, RZ + .075)), 'cable')
    c.group('steering/rack', 'car', (RX, 0, RZ), S, rack=1); A('steering/rack_bar', cyl(.0125, .60, .001, 20, 'y').at(RX, -.30, RZ), 'steel', 'steering/rack', S, (-.1, 0, -.50))
    n = 9; zz = np.linspace(0, .088, 2 * n + 1); g = [(.0245 - .010 * z / .088 + (.006 if i % 2 else -.001), z) for i, z in enumerate(zz)]
    B('steering/boot_#', lathe([(.0232, -.012), (.0245, -.010)] + g + [(.0095, .094), (.0085, .100), (.0065, .100)], 26, 'y').at(RX, .245, RZ), 'rubber', 'car', S, (-.1, .14, -.34))
    for s, k in (('L', 1), ('R', -1)):
        a, b = RE * [1, k, 1], TE * [1, k, 1]; h = np.linalg.norm(b - a); u = 'upright_F' + s
        A('steering/tie_rod_' + s, (cyl(.0072, h - .055, .001, 14) + lathe([(0, -.016), (.012, -.011), (.0155, 0), (.011, .012), (.008, .018)], 20)).aim(a, b), 'steel', 'car', S, (-.05, k * .22, -.34), a=a, ap='steering/rack', b=b, bp=u, stretch=1)
        A('steering/tie_rod_end_' + s, (cyl(.0115, .062, .002, 6).at(0, 0, h - .085) + lathe([(.0075, h - .098), (.0125, h - .098), (.0125, h - .089), (.0075, h - .089)], 6)).aim(a, b) + lathe([(0, .016), (.011, .016), (.0165, .010), (.0165, -.004), (.012, -.010)], 22).rot('x', 180).at(*b).at(0, 0, 0), 'steel', 'steering/tie_rod_' + s, S, (-.05, k * .34, -.34)); A('steering/tie_rod_end_' + s, bolt(.009).rot('x', 180).at(b[0], b[1] - k * .004, b[2] - .032) + cyl(.0055, .042, .001, 12).at(b[0], b[1] - k * .004, b[2] - .036), 'bolt'); A('steering/tie_rod_end_' + s, lathe([(.0155, -.004), (.017, -.010), (.013, -.018), (.0075, -.021)], 20).at(*b), 'rubber')
