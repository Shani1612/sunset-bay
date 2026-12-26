"""The exhaust from the manifold back: flex, catalyst, resonator, silencer, tip, hung on rubbers."""
from kit import *


def can(p, ax, rx, rz, h, seam=1):
    """An oval can along ax ('x' or 'y') with rolled ends and pressed bands."""
    a = np.linspace(0, 2 * np.pi, 56, endpoint=False); e = 2 / 2.5; sec = np.column_stack([rx * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** e, rz * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** e]); prof = [(-h, .30), (-h, .80), (-h - .002, .96), (-h - .001, 1.02), (-h + .007, 1.02), (-h + .010, 1.0), (-h * .36, 1.0), (-h * .34, 1.018), (-h * .28, 1.018), (-h * .26, 1.0), (h * .26, 1.0), (h * .28, 1.018), (h * .34, 1.018), (h * .36, 1.0), (h - .010, 1.0), (h - .007, 1.02), (h + .001, 1.02), (h + .002, .96), (h, .80), (h, .30)]
    P = np.array([[t, 0, 0] if ax == 'x' else [0, t, 0] for t, _ in prof]) + p; V = np.vstack([np.column_stack([np.zeros(56), sec[:, 0] * k, sec[:, 1] * k]) + q if ax == 'x' else np.column_stack([sec[:, 0] * k, np.zeros(56), sec[:, 1] * k]) + q for q, (_, k) in zip(P, prof)])
    n = len(prof); i, j = [q.ravel() for q in np.meshgrid(np.arange(n - 1), np.arange(56), indexing='ij')]; j2 = (j + 1) % 56; t = np.vstack([np.column_stack([i * 56 + j, i * 56 + j2, (i + 1) * 56 + j2]), np.column_stack([i * 56 + j, (i + 1) * 56 + j2, (i + 1) * 56 + j])]); c = V[t] - p
    if np.einsum('ij,ij->i', c[:, 0], np.cross(c[:, 1], c[:, 2])).sum() < 0: t = t[:, ::-1]
    return Geo(V, t)


def flange(p, d, r=.026): return ext(outline([(-.050, -.012, .016), (0, -.040, .03), (.050, -.012, .016), (.050, .012, .016), (0, .040, .03), (-.050, .012, .016)]), .010, .002, [circle(r, 28)]).aim(p, np.array(p) + d)
def hanger(p, up=.050):
    """A rubber ring between a hook on the pipe and one on the floor."""
    a = np.linspace(0, 2 * np.pi, 28, endpoint=False); p = np.array(p, float); return tube(np.column_stack([0 * a, .017 * np.cos(a), .031 * np.sin(a)]) + p, .0072, 10, True), tube(bend([p + (-.03, 0, -.045), p + (-.03, 0, -.022), p + (.022, 0, -.022)], .008), .0042, 8) + tube(bend([p + (-.022, 0, .022), p + (.03, 0, .022), p + (.03, 0, up)], .008), .0042, 8)


def build(c):
    def lift(g): return Geo.of([(v + np.outer(.018 * surf.sstep(-.1, .2, v[:, 0]) * surf.sstep(1.26, 1.10, v[:, 0]), (0, 0, 1)), t, n) for v, t, n in g.p])      # tucked up between the seats: 14 cm clear
    A = lambda n, g, *a, **k: c.add(n, lift(g), *a, **k); S = 'exhaust'; r = .0245; dn = lambda d, x=0, y=0: (x, y, -d); st = lambda n, p, o, m='stainless': A('exhaust/' + n, tube(bend(p, .075, 8), r, 24), m, 'car', S, o)
    J0 = (1.262, -.100, .418); st('front_pipe', [J0, (1.262, -.085, .345), (1.18, -.03, .185) if False else (1.235, -.03, .190), (1.05, .0, .163), (.960, .0, .163)], dn(.45, .12), 'cat_steel'); A('exhaust/front_pipe', flange((1.262, -.100, .424), (0, 0, -1)) , 'cat_steel')
    x0, x1 = .955, .800; z = .163; k = 14; u = np.linspace(x0, x1, 2 * k + 1); A('exhaust/flex_pipe', lathe([(.0265, -x0 - .012), (.0285, -x0 - .010)] + [(.0335 + (.0022 if i % 2 else -.0012), -q) for i, q in enumerate(u)] + [(.0285, -x1 + .010), (.0265, -x1 + .012)], 40, 'x')._map(np.diag([-1, 1, 1])).at(0, 0, z), 'steel', 'car', S, dn(.45, .06))
    A('exhaust/catalyst', lathe([(.0265, -.150), (.034, -.140), (.055, -.112), (.0605, -.100), (.0605, -.055), (.0625, -.052), (.0625, -.044), (.0605, -.041), (.0605, .041), (.0625, .044), (.0625, .052), (.0605, .055), (.0605, .100), (.055, .112), (.034, .140), (.0265, .150)], 48, 'x').scale(1, 1, .82).at(.640, 0, .2130 - .035), 'cat_steel', 'car', S, dn(.48), rust=1); A('exhaust/catalyst', lathe([(.0635, -.075), (.0645, -.075), (.0645, .075), (.0635, .075)], 48, 'x', 190, 350).scale(1, 1, .85).at(.640, 0, .178), 'foil')
    for n, x, zz in (('front', .815, .175), ('rear', .470, .180)): A('exhaust/lambda_sensor_' + n, cyl(.0105, .012, .001, 6).at(x, 0, zz + .014) + cyl(.0065, .034, .001, 14).at(x, 0, zz + .024) if n == 'rear' else cyl(.0105, .012, .001, 6).rot('x', 40).at(1.13, -.02, .200) + cyl(.0065, .034, .001, 14).rot('x', 40).at(1.13, -.026, .208), 'steel', 'car', S, dn(.35, .08))
    st('link_pipe', [(.800, 0, .163), (.780, 0, .168), (.490, 0, .178)], dn(.46, 0)); st('mid_pipe', [(.495, 0, .178), (.20, 0, .185), (-.02, 0, .188)], dn(.48)); A('exhaust/mid_pipe', flange((.420, 0, .180), (-1, 0, 0)) + flange((.409, 0, .180), (-1, 0, 0)), 'stainless'); A('exhaust/mid_pipe', join([bolt(.008).rot('y', 90).at(.421, y, .180) for y in (.040, -.040)]), 'bolt')
    A('exhaust/mid_silencer', can(np.array([-.155, 0, .205]), 'x', .068, .050, .130), 'stainless', 'car', S, dn(.55))
    st('over_axle_pipe', [(-.285, 0, .205), (-.345, .02, .210), (-.440, .300, .205), (-.74, .330, .205), (-.93, .330, .330), (-1.18, .335, .365), (-1.36, .345, .345), (-1.470, .385, .270), (-1.530, .455, .262)], dn(.50)); A('exhaust/over_axle_pipe', lathe([(.0250, -.030), (.0285, -.030), (.0285, .030), (.0250, .030)], 28).aim((-.60, .322, .205), (-.80, .330, .205)), 'zinc'); A('exhaust/clamp', lathe([(.0287, -.012), (.0310, -.012), (.0310, .012), (.0287, .012)], 28).aim((-.60, .322, .205), (-.80, .330, .205)) + bolt(.008).rot('x', -90).at(-.60, .355, .205), 'zinc', 'car', S, dn(.62))
    A('exhaust/rear_silencer', can(np.array([-1.755, .470, .270]), 'x', .150, .066, .190), 'stainless', 'car', S, dn(.58, -.05, .1)); st('tail_pipe', [(-1.940, .500, .262), (-2.000, .505, .258), (-2.030, .505, .254)], dn(.52, -.22, .1))
    A('exhaust/tip', lathe([(.0270, .0), (.0300, .0), (.0315, .010), (.0315, .070), (.0300, .0745), (.0278, .0735), (.0275, .050), (.0275, .010)], 40).aim((-1.975, .505, .258), (-2.050, .505, .250)), 'chrome', 'exhaust/tail_pipe', S, dn(.52, -.34, .1))
    for i, (p, u_) in enumerate((((.02, .055, .245), .05), ((-.30, -.055, .262), .045), ((-1.02, .285, .372), .035), ((-1.60, .315, .315), .045), ((-1.93, .640, .300), .055))):
        a, b = hanger(p, u_); A('exhaust/hanger_%d' % (i + 1), a, 'rubber', 'car', S, dn(.30)); A('exhaust/hanger_%d' % (i + 1), b, 'steel_black')
