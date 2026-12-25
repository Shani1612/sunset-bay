"""The floor and everything under it: pans, rails, cross members, subframe, tank, lines, shields, spare wheel."""
from kit import *

TUN = lambda y, w=.115, s=.045: sstep(w + s, w - s * .2, np.abs(y))


def rib(d, w=.016): return np.clip(1 - (d / w) ** 2, 0, 1) ** 2 * (np.abs(d) < w)
def seg(x, a, b, e=.03): return sstep(a, a + e, x) * sstep(b, b - e, x)


def floor_z(x, y):
    """The front floor: flat, a tunnel, pressed ribs, the toe board rising to the firewall."""
    z = .198 + .165 * TUN(y) * sstep(.86, .60, x) + .165 * TUN(y) * sstep(.60, .86, x)
    for yy in (.24, .33, .575, .645): z = z + .009 * rib(np.abs(y) - yy) * seg(x, -.26, .46)
    for xx in np.arange(-.20, .45, .13): z = z - .007 * rib(x - xx, .014) * seg(np.abs(y), .36, .56)
    t = np.maximum(x - .50, 0); return z + (.0 + 1.1 * t - .02 * 0) * (1 - TUN(y) * .6) * sstep(.50, .56, x)


def rear_z(x, y):
    """The rear floor: the heel board, over the tank, the kick over the axle, the boot with the spare wheel's well."""
    z = .198 + .175 * sstep(-.27, -.37, x) + .075 * sstep(-.80, -1.02, x) - .055 * sstep(-1.38, -1.52, x) + .16 * TUN(y) * sstep(-.45, -.30, x)
    r = np.hypot(x + 1.735, y + .12); z = z - .006 * sstep(.345, .318, r)
    for yy in (.22, .34, .46): z = z + .009 * rib(np.abs(y + .02) - yy) * seg(x, -.78, -.42)
    for xx in (-1.12, -1.22, -1.32): z = z + .008 * rib(x - xx) * seg(np.abs(y), -.4, .42)
    for yy in (.33, .42): z = z + .008 * rib(y - yy) * seg(x, -2.0, -1.5)
    return z + .008 * rib(y + .49) * seg(x, -2.0, -1.5)


def hole(cx, cy, r, ry=None): return lambda x, y: np.hypot(x - cx, (y - cy) * (r / (ry or r))) - r


def build(c):
    A = c.add; S = 'chassis'; dn = lambda d, y=0, x=0: (x, y, -d)
    drains = [(.36, .45), (.36, -.45), (-.15, .45), (-.15, -.45), (.10, .61), (.10, -.61)]
    A('chassis/floor_pan', sheet(floor_z, -.30, .72, -.70, .70, .011, [hole(x, y, .014) for x, y in drains] + [hole(.12, 0, .055, .03)], keep=.42), 'steel_body', 'car', S, dn(.55), dirt=1)
    for i, (x, y) in enumerate(drains): A('chassis/drain_plug_%d' % (i + 1), lathe([(0, -.004), (.010, -.004), (.0125, -.002), (.0175, 0), (.0175, .0015), (0, .003)], 20).rot('x', 180).at(x, y, float(floor_z(np.array([x]), np.array([y]))[0]) - .001), 'rubber', 'chassis/floor_pan', S, dn(.68))
    A('chassis/rear_floor', sheet(rear_z, -2.02, -.27, -.60, .60, .012, [hole(-1.735, -.12, .312), hole(-.60, -.16, .07)], keep=.42), 'steel_body', 'car', S, dn(.55), dirt=1)
    zt = float(rear_z(np.array([-1.735]), np.array([.193]))[0]); w = [(.316, zt), (.306, zt - .004), (.300, zt - .014), (.292, .245), (.286, .226), (.272, .216), (.232, .214), (.222, .222), (.206, .224), (.196, .216), (.100, .214), (.090, .222), (.074, .236), (.0, .238)]
    wl = lathe(w[::-1], 96) + lathe([(a, b - .0018) for a, b in w], 96); wl = wl + join([ext(rrect(.10, .018, .009), .0060, .0025).at(.155, 0, .2065).rot('z', k * 45) for k in range(8)])
    A('chassis/spare_wheel_well', wl.at(-1.735, -.12, 0), 'steel_body', 'chassis/rear_floor', S, dn(.75), dirt=1)
    A('chassis/fuel_pump_cover', cyl(.082, .006, .002, 40).at(-.60, -.16, .374) + join([bolt(.005, .003, segs=6).at(-.60 + .074 * np.cos(a), -.16 + .074 * np.sin(a), .380) for a in np.arange(6) * np.pi / 3]), 'steel', 'chassis/rear_floor', S, (0, 0, .35))
    # the firewall: x as a height over (z, y)
    fw = lambda z, y: .028 * rib(np.hypot(z - .62, y) - .17, .03) * .5 + .012 * rib(np.abs(y) - .52) + .010 * rib(z - .78, .02) - .05 * sstep(.50, .36, z) * 0
    ed = lambda z, y: np.maximum(np.maximum(np.abs(y) - .70, z - .90), .385 - z + .0 * y - .02) 
    A('chassis/firewall', sheet(fw, .34, .92, -.72, .72, .014, [hole(.60, .36, .035), hole(.70, -.20, .03), hole(.55, .0, .05, .08)], ed, keep=.4)._map([[0, 0, 1], [0, 1, 0], [1, 0, 0]], (.72, 0, 0)), 'steel_body', 'car', S, (.25, 0, .35))
    # rails: closed box sections, stepped down under the floor
    sec = rrect(.060, .095, .012, 4); fr = bend([(1.97, .505, .50), (1.05, .505, .50), (.86, .49, .43), (.62, .44, .205), (.45, .43, .172), (-.32, .43, .168)], .12, 7); sc = np.interp(fr[:, 0], [.45, .9], [.60, 1])
    c.both('chassis/front_rail_#', sweep(fr, sec, up=(0, 0, 1), scale=sc) + ext(rrect(.075, .12, .01), .006, .001, [circle(.012, 16)], 'x').at(1.968, .505, .50) + join([ext(rrect(.05, .03, .012), .004, .0012, axis='y').at(x, .540, .50) for x in (1.15, 1.45, 1.75)]), 'steel_body', 'car', S, (0, .22, -.35), dirt=.7)
    rr = bend([(-.22, .50, .19), (-.42, .53, .20), (-.80, .555, .31), (-1.05, .56, .42), (-1.45, .56, .43), (-1.62, .55, .365), (-2.03, .55, .36)], .15, 7)
    c.both('chassis/rear_rail_#', sweep(rr, rrect(.055, .080, .010, 4), up=(0, 0, 1)), 'steel_body', 'car', S, (0, .22, -.35), dirt=.7)
    # sills' inner boxes with the jacking seam
    c.both('chassis/sill_inner_#', sweep([(.78, .745, .245), (-.86, .745, .245)], np.array([(-.045, -.055), (.030, -.055), (.045, -.035), (.045, .055), (.02, .075), (-.045, .075)]), up=(0, 0, 1)) + ext(np.array([(.74, .148), (-.82, .148), (-.82, .195), (.74, .195)]), .004, .0008, axis='y').at(0, .752, 0), 'steel_body', 'car', S, (0, .30, -.25), dirt=.8)
    for x, n in ((.62, 'front'), (-.70, 'rear')):
        c.both('chassis/jack_point_%s_#' % n, box(.13, .034, .020, .006, (x, .752, .155)) + box(.05, .05, .012, .004, (x, .752, .147)), 'rubber', 'chassis/sill_inner_#', S, (0, .34, -.45))
    # cross members: a hat section, pressed with holes
    hat = np.array([(-.075, 0), (-.045, 0), (-.034, .040), (.034, .040), (.045, 0), (.075, 0), (.075, -.0025), (.043, -.0025), (.032, .037), (-.032, .037), (-.043, -.0025), (-.075, -.0025)])
    for i, x in enumerate((.30, -.12)):
        for sg, n in ((1, 'L'), (-1, 'R')): A('chassis/crossmember_%d_%s' % (i + 1, n), sweep([(x, sg * .17, .208), (x, sg * .70, .208)], hat, up=(0, 0, 1)) + join([bolt(.009).at(x, sg * y, .248) for y in (.26, .60)]), 'steel_body', 'car', S, (0, sg * .1, -.30))
    A('chassis/crossmember_3', sweep(bend([(-.97, .54, .40), (-.97, .30, .405), (-.97, -.30, .405), (-.97, -.54, .40)], .05), hat * [1, -1], up=(0, 0, 1)), 'steel_body', 'car', S, dn(.42), dirt=.7)
    A('chassis/crossmember_4', sweep([(-1.40, .53, .425), (-1.40, -.53, .425)], hat * [1, -1], up=(0, 0, 1)), 'steel_body', 'car', S, dn(.42), dirt=.7)
    # strut towers and inner wings
    tw = lathe([(.026, .846), (.034, .853), (.070, .853), (.092, .842), (.100, .815), (.112, .60), (.108, .60), (.096, .813), (.088, .838), (.068, .849), (.034, .849), (.026, .846)], 48).at(1.305, .572, 0)
    ap = lambda x, z: .640 - .135 * sstep(.62, .53, z) + .012 * rib(z - .70, .02) + .0 * x
    ae = lambda x, z: np.maximum(np.maximum(.52 - z, z - .80 + .10 * np.maximum(x - 1.35, 0)), np.maximum(x - 1.93, .74 - x))
    c.both('chassis/strut_tower_#', tw + sheet(ap, .72, 1.95, .50, .82, .016, [lambda x, z: np.hypot(x - 1.305, (z - .70) * 0) - .085, lambda x, z: np.hypot(x - 1.72, z - .66) - .05], ae, keep=.45)._map([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), 'steel_body', 'car', S, (.1, .30, .30))
    c.both('chassis/rear_wheelhouse_#', join([lathe([(.352, .600), (.352, .690), (.346, .690), (.346, .606), (.05, .606), (.05, .600)], 48, 'y', 178, 362).at(XR, 0, .355)]), 'steel_body', 'car', S, (0, .32, .15), dirt=.7)
    # the subframe: a pressed box frame, open in the middle
    o = outline([(1.415, .345, .03), (1.330, .405, .03), (1.10, .335, .05), (1.01, .420, .03), (.965, .400, .03), (.965, -.400, .03), (1.01, -.420, .03), (1.10, -.335, .05), (1.330, -.405, .03), (1.415, -.345, .03)], n=6)
    q = outline([(1.315, .20, .05), (1.315, -.20, .05), (1.165, -.24, .04), (1.165, .24, .04)], n=6)
    sub = ext(o, .050, .013, [q], steps=3).at(0, 0, .200) + sweep(bend([(1.37, .345, .235), (1.42, .42, .28), (1.42, .50, .44)], .05), rrect(.05, .04, .01), up=(1, 0, 0)) + sweep(bend([(1.37, -.345, .235), (1.42, -.42, .28), (1.42, -.50, .44)], .05), rrect(.05, .04, .01), up=(1, 0, 0))
    A('suspension/front_subframe', sub + join([cyl(.027, .060, .003, 28, hole=.009).at(x, y, .195) for x in (1.00,) for y in (.385, -.385)]), 'steel_black', 'car', S, dn(.75), dirt=.8)
    A('suspension/subframe_bolts', join([bolt(.012, .009).rot('x', 180).at(x, y, .194) for x, y in ((1.00, .385), (1.00, -.385))] + [bolt(.012, .009).at(1.42, y, .462) for y in (.50, -.50)]), 'bolt', 'suspension/front_subframe', S, dn(1.0))
    # bumper beams and the front carrier
    A('chassis/bumper_beam_front', sweep(smooth_path([(1.96, .58, .50), (2.035, .30, .50), (2.055, 0, .50), (2.035, -.30, .50), (1.96, -.58, .50)], 8), np.array([(-.02, -.06), (.02, -.06), (.02, -.012), (.004, 0), (.02, .012), (.02, .06), (-.02, .06)]) * [-1, 1], up=(0, 0, 1)) + join([box(.07, .055, .085, .008, (1.985, y, .50)) for y in (.505, -.505)]), 'alu', 'car', S, (.45, 0, -.15))
    A('chassis/bumper_beam_rear', sweep(smooth_path([(-2.00, .58, .42), (-2.045, .30, .42), (-2.055, 0, .42), (-2.045, -.30, .42), (-2.00, -.58, .42)], 8), rrect(.035, .10, .008), up=(0, 0, 1)), 'steel_black', 'car', S, (-.45, 0, -.15))
    fr_ = [(1.915, .56, .735), (1.915, .56, .28), (1.915, .48, .215), (1.915, -.48, .215), (1.915, -.56, .28), (1.915, -.56, .735)]
    A('chassis/radiator_support', sweep(bend(fr_, .05), rrect(.045, .035, .008), up=(1, 0, 0)) + sweep(smooth_path([(1.90, .66, .735), (1.945, .3, .745), (1.955, 0, .748), (1.945, -.3, .745), (1.90, -.66, .735)], 6), np.array([(-.045, 0), (.045, 0), (.045, .012), (.03, .03), (-.03, .03), (-.045, .012)]), up=(0, 0, 1)) + box(.03, .035, .45, .008, (1.945, 0, .50)), 'plastic', 'car', S, (.35, 0, .1))
    A('chassis/bonnet_latch', box(.022, .060, .055, .004, (1.975, 0, .725)) + tube(bend([(1.985, .02, .742), (1.985, .02, .765), (1.985, -.02, .765), (1.985, -.02, .742)], .01), .004, 8), 'zinc', 'chassis/radiator_support', S, (.4, 0, .25))
    # engine mounts
    mt = lambda x, y, z: lathe([(.012, -.028), (.040, -.028), (.046, -.022), (.046, .016), (.036, .028), (.012, .028)], 36).at(x, y, z)
    A('chassis/engine_mount_R', mt(1.48, -.470, .640), 'rubber', 'car', S, (0, -.35, .35)); A('chassis/engine_mount_R', ext(outline([(-.075, -.05, .015), (.075, -.05, .015), (.05, .055, .02), (-.05, .055, .02)]), .010, .003).at(1.48, -.485, .600) + cyl(.049, .034, .003, 36).at(1.48, -.470, .612) + bolt(.012, .010).at(1.48, -.470, .668) + sweep(bend([(1.48, -.470, .672), (1.48, -.40, .672), (1.48, -.335, .600)], .04), rrect(.070, .016, .005), up=(1, 0, 0)), 'alu_cast')
    A('chassis/engine_mount_L', mt(1.42, .475, .575), 'rubber', 'car', S, (0, .35, .35)); A('chassis/engine_mount_L', ext(outline([(-.075, -.05, .015), (.075, -.05, .015), (.05, .055, .02), (-.05, .055, .02)]), .010, .003).at(1.42, .480, .538) + cyl(.049, .032, .003, 36).at(1.42, .475, .548) + bolt(.012, .010).at(1.42, .475, .603) + sweep(bend([(1.42, .475, .606), (1.42, .37, .606), (1.42, .33, .54)], .04), rrect(.070, .016, .005), up=(1, 0, 0)), 'alu_cast')
    dog = ext(outline([(-.105, -.030, .03), (.075, -.021, .02), (.075, .021, .02), (-.105, .030, .03)], n=6), .034, .006, [circle(.023, 20) + [-.075, 0], circle(.013, 16) + [.050, 0]])
    A('chassis/engine_mount_rear', dog.at(1.245, .06, .262), 'alu_cast', 'suspension/front_subframe', S, dn(.55)); A('chassis/engine_mount_rear', cyl(.023, .036, .003, 24, hole=.007).at(1.17, .06, .261) + cyl(.013, .036, .002, 20, hole=.005).at(1.295, .06, .261), 'rubber'); A('chassis/engine_mount_rear', bolt(.010).at(1.17, .06, .297) + bolt(.010).at(1.295, .06, .297), 'bolt')
    # the exhaust's heat shields: embossed foil
    sh1 = lambda x, y: .300 + .045 * TUN(y, .095, .05) + .0016 * np.sin(x * 170) * np.sin(y * 170)
    A('chassis/heat_shield_tunnel', sheet(sh1, -.30, .70, -.125, .125, .0105, [hole(x, y, .006) for x in (-.24, .2, .64) for y in (-.112, .112)], t=.0008, keep=.7), 'foil', 'car', S, dn(.42), dirt=.6)
    sh2 = lambda x, y: .335 + .035 * sstep(.20, .15, np.abs(y - .47)) + .0016 * np.sin(x * 170) * np.sin(y * 170)
    A('chassis/heat_shield_rear', sheet(sh2, -1.93, -1.56, .25, .67, .0105, [hole(x, y, .006) for x in (-1.91, -1.58) for y in (.27, .65)], t=.0008, keep=.7), 'foil', 'car', S, dn(.42, .1), dirt=.6)
    # plastic covers, with drain slots and fixings
    slots = [(lambda x, y, a=a, b=b: poly_sd(rrect(.055, .012, .0055) + [a, b], np.column_stack([x, y]))) for a in (1.12, 1.30, 1.55, 1.78) for b in (-.30, -.10, .10, .30)]
    ut = lambda x, y: .158 + .055 * sstep(1.70, 1.98, x) + .010 * rib(np.abs(y) - .2, .02) * seg(x, 1.05, 1.7) + .010 * rib(np.abs(y) - .40, .02) * seg(x, 1.05, 1.9) + .008 * rib(x - 1.42, .02) * seg(np.abs(y), -.2, .42)
    ue = lambda x, y: poly_sd(outline([(1.97, .52, .06), (1.60, .56, .05), (1.57, .47, .05), (1.44, .45, .03), (1.44, -.45, .03), (1.57, -.47, .05), (1.60, -.56, .05), (1.97, -.52, .06)]), np.column_stack([x, y]))
    A('chassis/undertray_front', sheet(ut, 1.42, 1.99, -.58, .58, .012, slots + [hole(1.50, -.08, .05)], ue, .0025, keep=.5), 'undertray', 'car', S, dn(.95), dirt=1)
    A('chassis/undertray_front', join([lathe([(0, -.003), (.006, -.003), (.0105, 0), (.0105, .001), (0, .001)], 14).at(x, y, float(ut(np.array([x]), np.array([y]))[0]) - .003) for x in (1.50, 1.72, 1.94) for y in (-.44, .44)]), 'plastic_sm')
    st = lambda x, y: .150 + .010 * rib(y - .56, .03) * seg(x, -.6, .56) + .006 * rib(np.mod(x + .06, .12) - .06, .018) * seg(y, .49, .64)
    se = lambda x, y: poly_sd(outline([(.60, .49, .04), (.60, .66, .06), (-.55, .66, .06), (-.65, .60, .04), (-.62, .49, .03)]), np.column_stack([x, y]))
    c.both('chassis/undertray_#', sheet(st, -.67, .62, .47, .68, .012, [hole(x, .605, .009) for x in np.arange(-.5, .55, .2)], se, .0025, keep=.5), 'undertray', 'car', S, (0, .15, -.75), dirt=1)
    # the tank: blow-moulded, waisted for its straps, under the rear seat on the right
    TC = np.array([-.615, -.175, .268])
    def tank(P):
        d = dbox(P, TC, (.225, .400, .088), .052); x, y, z = (P - TC).T
        for yy in (-.20, .19): d = d + .010 * np.exp(-((y - yy) / .024) ** 2)
        d = d + .009 * np.exp(-((np.abs(x) - .10) / .02) ** 2) * sstep(-.02, -.06, z) + .012 * sstep(.05, .08, z) * np.exp(-(np.hypot(x - .02, y - .02) / .11) ** 6)
        return np.maximum(d, -dbox(P, TC + (.26, .33, -.02), (.12, .12, .12), .04))
    A('chassis/fuel_tank', solid(tank, TC - (.25, .43, .11), TC + (.25, .43, .11), .010, .3), 'tank', 'car', S, dn(.85, -.1), dirt=.8)
    A('chassis/fuel_pump', cyl(.058, .012, .003, 36).at(-.60, -.16, .352) + cyl(.03, .008, .002, 24).at(-.60, -.16, .362), 'nylon', 'chassis/fuel_tank', S, dn(.62, -.1)); A('chassis/fuel_pump', box(.022, .03, .018, .003, (-.585, -.16, .372)), 'cable')
    for i, y in enumerate((-.375, .015)):
        sp = bend([(-.36, y, .352), (-.372, y, .30), (-.385, y, .180), (-.845, y, .180), (-.858, y, .30), (-.87, y, .352)], .03); A('chassis/fuel_tank_strap_%d' % (i + 1), sweep(sp, rrect(.034, .0022, .001, 2), up=(0, 1, 0)) if False else sweep(sp, np.array([(-.0011, -.017), (.0011, -.017), (.0011, .017), (-.0011, .017)]), up=(0, 1, 0)) + bolt(.008).rot('x', 180).at(-.355, y, .350) + bolt(.008).rot('x', 180).at(-.875, y, .350), 'steel', 'car', S, dn(1.05, -.1))
    nk = [(-.76, -.56, .325), (-.93, -.60, .46), (-1.09, -.655, .70), (-1.23, -.755, .795), (-1.325, -.835, .818)]
    A('chassis/filler_neck', hose(nk, .0235, 20, 10), 'nylon', 'chassis/fuel_tank', S, (0, -.45, -.1)); A('chassis/filler_neck', hose([(p[0] + .035, p[1] + .01, p[2]) for p in nk], .008, 10, 8), 'rubber'); A('chassis/filler_neck', clamp(.0240).aim(nk[0], nk[1]).at(-.02, -.01, .008) + lathe([(.024, 0), (.034, .002), (.036, .010), (.026, .012)], 28).aim(nk[4], (-1.36, -.90, .832)), 'zinc')
    A('chassis/fuel_cap', lathe([(0, .026), (.014, .026), (.030, .020), (.033, .012), (.033, 0), (0, 0)], 32).aim(nk[4], (-1.36, -.90, .832)) + box(.052, .007, .012, .003).aim(nk[4], (-1.36, -.90, .832)).at(-.002, -.019, .021), 'plastic_sm', 'chassis/filler_neck', S, (0, -.70, 0)); A('chassis/charcoal_canister', box(.10, .17, .11, .018, (-.98, -.36, .33)), 'nylon', 'car', S, dn(.6))
    # brake and fuel lines along the floor with their clips
    runs = {'brake_line_RL': ([(.80, .30, .42), (.70, .26, .30), (.55, .205, .186), (-.28, .205, .186), (-.36, .24, .33), (-.80, .46, .375), (-.98, .50, .36), (-1.08, .53, .34)], .0024), 'brake_line_RR': ([(.80, .285, .42), (.70, .245, .30), (.55, .192, .186), (-.27, .192, .186), (-.34, .22, .345), (-.92, .22, .385), (-.95, -.44, .385), (-1.08, -.53, .34)], .0024),
            'brake_line_FL': ([(.84, .32, .47), (.98, .47, .45), (1.10, .53, .455), (1.16, .56, .47)], .0024), 'brake_line_FR': ([(.84, .30, .47), (.90, .20, .42), (.90, -.35, .42), (1.02, -.48, .45), (1.10, -.53, .455), (1.16, -.56, .47)], .0024),
            'fuel_line_feed': ([(1.05, .10, .50), (.82, .17, .42), (.70, .20, .30), (.55, .176, .186), (-.24, .176, .186), (-.33, .12, .33), (-.46, -.02, .368), (-.56, -.15, .372)], .0042), 'fuel_line_vapour': ([(1.03, .09, .53), (.81, .155, .44), (.70, .185, .315), (.55, .162, .188), (-.24, .162, .188), (-.32, .10, .34), (-.60, .06, .374), (-.90, -.30, .372)], .0035)}
    for n, (p, r) in runs.items(): A('chassis/' + n, tube(bend(p, .035, 5), r, 8), 'line', 'car', S, dn(.68, .05), dirt=.4)
    for i, x in enumerate((.42, .20, -.02, -.20)): A('chassis/line_clip_%d' % (i + 1), box(.016, .066, .012, .003, (x, .183, .190)) + bolt(.005, .004).rot('x', 180).at(x, .2135, .184), 'nylon', 'car', S, dn(.80, .05))
    # the spare: a narrow steel wheel lying in its well
    SX, SY = -1.735, -.12
    A('chassis/spare_wheel', lathe([(.190, .0), (.205, .004), (.262, .012), (.286, .028), (.291, .050), (.291, .078), (.286, .100), (.262, .116), (.205, .124), (.190, .128)], 72).at(SX, SY, .222), 'rubber', 'car', S, (-.2, 0, -.62)); A('chassis/spare_wheel', lathe([(.030, .070), (.060, .066), (.085, .076), (.120, .092), (.155, .084), (.172, .060), (.186, .010), (.200, .004), (.200, .001), (.183, .004), (.168, .056), (.152, .080), (.120, .088), (.085, .072), (.060, .062), (.030, .066)], 72).at(SX, SY, .222), 'steel_black'); A('chassis/spare_wheel', lathe([(0, .02), (.010, .02), (.045, .0), (.045, -.006), (0, -.004)], 28).at(SX, SY, .300) + box(.10, .016, .014, .005, (SX, SY, .318)), 'nylon')
