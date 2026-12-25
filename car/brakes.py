"""Brakes: vented 280x22 discs and sliding calipers in front, solid 262x10 with small calipers behind."""
from kit import *
from spec import C


def disc(r, w, vent, hat, y0=None):
    """Two faces with fine wear rings, vanes between, a hat with the bolt holes; y is the axle, outward."""
    y0 = y0 or (-.030 if vent else -.026); h = w / 2; ri = r - (.056 if vent else .046); hh = w / 2 - .007; rr = np.linspace(ri, r - .002, 15)
    out = [(ri, y0 + h - .001)] + [(q, y0 + h + (.00025 if i % 2 else -.0001)) for i, q in enumerate(rr)] + [(r, y0 + h - .002)]
    face = lathe([(a, b) for a, b in out][::-1], 96, 'y') + lathe([(a, 2 * y0 - b) for a, b in out], 96, 'y')
    if vent:                                                        # drilled in a spiral, with six shallow wiping slots
        hs = [circle(.0032, 10) + (ri + .012 + .0165 * j) * np.array([np.cos(q), np.sin(q)]) for i in range(20) for j in range(3) for q in [2 * np.pi * (i + j / 3) / 20]]
        ring = ext(circle(r - .001, 120), .0040, .0008, [circle(ri + .001, 90)] + hs, steps=1); face = ring.rot('x', -90).at(0, y0 + h - .0040, 0) + ring.rot('x', 90).at(0, y0 - h + .0040, 0)
    rim_ = [lathe([(r, y0 - h + .002), (r, y0 + h - .002)], 96, 'y')] if not vent else [lathe([(r, y0 + hh), (r, y0 + h - .002)], 96, 'y'), lathe([(r, y0 - h + .002), (r, y0 - hh)], 96, 'y'), lathe([(ri, y0 + hh), (r, y0 + hh)], 96, 'y'), lathe([(r, y0 - hh), (ri, y0 - hh)], 96, 'y')]
    if vent: rim_ += [ext(rrect(r - ri - .006, .0038, .0015, 2), 2 * hh, 0).rot('x', -90).at((r + ri) / 2, y0 - hh, 0).rot('y', i * 10) for i in range(36)]
    hub = lathe([(ri + .001, y0 - h + .001), (ri + .001, y0 + h - .001), (hat, y0 + h + .001), (hat - .002, .004), (hat - .006, .0055), (.0290, .0055), (.0290, -.001), (hat - .008, -.001), (hat - .008, y0 - h + .003)][::1], 72, 'y'); return face, join(rim_ + [hub])


def caliper(R, w, sz):
    """A one-piston sliding caliper, at the disc's rear edge: local x radial (out), y axial (the car's outside), z along the rim."""
    def F(P):
        x, y, z = P.T; r = np.hypot(x, z); a = np.abs(np.arctan2(z, x)); s = r * a; L = .062 * sz
        br = smax(smax(np.abs(r - (R + .014)) - .010, s - L * .95, .01), np.abs(y) - (w / 2 + .032), .006)                          # the bridge over the disc
        fo = smax(smax(np.abs(r - (R - .020)) - .036, s - L, .012), np.abs(y - (w / 2 + .024)) - .011, .006)                        # the outside fingers
        fo = smax(fo, -np.maximum(smax(np.abs(s) - .010, r - (R - .004), .006), -(y - w / 2)), .006); pc = dcyl(P, (R - .026, -(w / 2 + .062), 0), (R - .026, -(w / 2 + .012), 0), .034 * sz, .005)
        pf = smax(smax(np.abs(r - (R - .012)) - .026, s - L * .9, .01), np.abs(y + (w / 2 + .026)) - .012, .006); d = smin(smin(br, fo, .012), smin(pc, pf, .014), .012)
        for zz in (1, -1): d = smin(d, dcyl(P, (R - .020, -(w / 2 + .046), zz * (L + .012)), (R - .020, -(w / 2 + .018), zz * (L + .012)), .0115, .003), .01)
        return smax(d, -np.maximum(np.abs(s) - .020 * sz, np.abs(y + 0.0) - (w / 2 + .010)), .004) if sz > .9 else d
    return solid(F, (R - .075, -(w / 2 + .070), -.085), (R + .030, w / 2 + .042, .085), .0040, .3)


def build(c):
    from suspension import S_
    for s, (x, y) in WHEELS.items():
        f = s[0] == 'F'; k = 1 if y > 0 else -1; R, w, hat = C['brake']['front' if f else 'rear']; y0 = -.030 if f else -.026; U, W = 'upright_' + s, 'wheel_' + s; ang = 175 if f else 20
        def A(n, g, m, o, par=U, sp=True, turn=True):
            g = g.rot('y', ang) if turn else g; g = g if k > 0 else g.flip(); c.add(par + '/' + n, g.at(x, y, RW), m, par, 'brakes', (o[0], k * o[1], o[2]) if o else None)
        fc, bd = disc(R, w, w > .016, hat, y0); A('brake_disc', fc, 'disc_face', (0, .60, 0), W, turn=False); A('brake_disc', bd, 'cast_iron', None, W, turn=False)
        far = -1 if f else 1; q = (far * .22, .60, 0); sz = 1.0 if f else .82; Y = y0; L = .062 * sz
        A('caliper', caliper(R, w, sz).at(0, Y, 0), 'cast_iron' if False else 'alu_cast', q); A('caliper', join([bolt(.008).rot('x', 90).at(R - .020, Y - (w / 2 + .046), z * (L + .012)) for z in (1, -1)]), 'bolt', None); A('caliper', cyl(.0035, .012, .001, 8).aim((R - .02, Y - w / 2 - .055, .020), (R + .02, Y - w / 2 - .075, .035)) + cyl(.0048, .009, .001, 10).aim((R - .012, Y - w / 2 - .059, .023), (R + .02, Y - w / 2 - .075, .035)), 'rubber', None)
        br = sweep([(R - .034, Y - w / 2 - .016, z) for z in np.linspace(-(L + .026), L + .026, 5)], rrect(.030, .012, .003), up=(1, 0, 0)) + join([box(.055, w + .030, .016, .005, (R - .010, Y - .004, z * (L + .012))) for z in (1, -1)]); A('caliper_bracket', br, 'cast_iron', (far * .13, .50, 0)); A('piston', cyl(.027 * sz, .030, .003, 32, 'y', hole=.020 * sz).at(R - .026, Y - w / 2 - .036, 0), 'chrome', (far * .32, .42, 0))
        pad = lambda t: ext(outline([((R - .046) * np.cos(a) if i < 2 else (R - .003) * np.cos(a), (R - .046) * np.sin(a) if i < 2 else (R - .003) * np.sin(a), .006) for i, a in enumerate((-.40 * sz, .40 * sz, .40 * sz, .20 * sz, 0, -.20 * sz, -.40 * sz))]), t, .001, axis='y')
        for n, sg, o in (('pad_outer', 1, .72), ('pad_inner', -1, .48)):
            g0 = pad(.010).at(0, Y + (w / 2 + .0104 if sg > 0 else -w / 2 - .0004), 0); g1 = pad(.005).at(0, Y + (w / 2 + .0156 if sg > 0 else -w / 2 - .0106), 0); A(n, g0, 'felt', (far * .16, o, 0)); A(n, g1, 'steel_black', None)
        sh = ext(outline([((R - .002) * np.cos(a), (R - .002) * np.sin(a), .002) for a in np.radians(np.linspace(38, 322, 40))] + [(.052, -.03, .01), (.052, .03, .01)], n=2), .0016, .0004, [circle(.040, 32)], 'y'); A('dust_shield', sh.at(0, -.050 if f else -.044, 0), 'zinc', (0, .20, 0))
        # hoses: the rubber one from the body's bracket to the caliper
        if f: hp = [(1.16, .560, .470), (1.150, .580, .430), (1.140, .625, .385), (1.165, .668, .350), (1.205, .690, .330)]
        else: hp = [(-1.08, .530, .340), (-1.12, .545, .350), (-1.18, .600, .355), (-1.215, .665, .345), (-1.225, .690, .340)]
        hp = [(a, k * b, z) for a, b, z in hp]; c.add('brake_hose_%s/hose' % s, hose(hp, .0052, 10, 8), 'rubber', 'car' if f else ('rear_axle' if C.get('rear') in ('coil', 'leaf') else ('rear_lower_' if C['rear'] == 'multilink' else 'rear_arm_') + s[1]), 'brakes', (far * .1, k * .30, -.10)); c.add('brake_hose_%s/hose' % s, join([cyl(.0065, .016, .001, 6).aim(hp[0], hp[1]), cyl(.0065, .014, .001, 6).aim(hp[-1], hp[-2])]), 'zinc')
        if not f: A('handbrake_lever', tube(bend([(R - .026, Y - .075, .0), (R + .004, Y - .078, .0), (R + .018, Y - .078, .01)], .01), .004, 8), 'zinc', (.2, .35, .1)); c.add('handbrake_cable_' + s[1], hose([(-.10, .035 * k, .300), (-.40, .16 * k, .345), (-.80, .40 * k, .350), (-1.05, .50 * k, .330), (-1.17, .60 * k, .355), (-1.20, .680 * k, .375)], .0048, 8, 8), 'cable', 'car', 'brakes', (0, k * .12, -.50))
