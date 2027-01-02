"""The airport's car parks -> city/assets/airport/pkit.glb (what stands at a barrier, each thing by itself, facing +x = the way the cars go) and
pg_kerem / pg_pardes / pg_t1.glb (the houses of many storeys, in the game's metres round their middle). Places, storeys and ramps: tools/tlv/airport/parking.py.
tools/test/bvenv/bin/python -B blender/make_parking.py [--renders DIR] [--kit]      (sizes in metres, in the code; what they follow: PARKING_LOG.md)"""
import bpy, json, math, os, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/airport'); from mb import MB, mat, export, hexc
OUT = HERE + '/../city/assets/airport/'; RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None; pi = math.pi
bpy.ops.wm.read_factory_settings(use_empty=True); J = json.load(open(OUT + 'parking.json.txt')); M = {}
for n, r, m in (('pk', .5, 0), ('pk_met', .34, .75), ('pk_gl', .08, .1), ('pk_lit', .5, 0), ('pk_rub', .85, 0), ('pk_conc', .88, 0), ('pk_floor', .8, 0), ('pk_cloth', .9, 0)): M[n] = mat(n, r, m)
GREY, DARK, WHITE, RED, YEL, BLUE = '#5b6268', '#24282c', '#eceeed', '#c3201d', '#f0b51c', '#1a4f96'; OB = []; ST = ['#6f7a80', '#1f8a5b', '#1d6fb5', '#d98a1a', '#b2333a']
class B(MB):
    def part(s, m): return MB.part(s, 'pk' if m == 'ap' else m)
    def rbox(s, a, b, c, m='pk', r=.03, n=3, at=(0, 0, 0), rot=0, top=None):        # (a box with its upright edges and its top's edge rounded)
        x0, y0, z0 = a; x1, y1, z1 = b; r = min(r, (x1 - x0) / 2.1, (z1 - z0) / 2.1, (y1 - y0) / 2.1); cr, sr = math.cos(rot), math.sin(rot); q = lambda x, y, z: (at[0] + x * cr - z * sr, at[1] + y, at[2] + x * sr + z * cr)
        def ring(i, y): return [q(cx + (r - i) * math.cos(t), y, cz + (r - i) * math.sin(t)) for cx, cz, t0 in ((x1 - r, z1 - r, 0), (x0 + r, z1 - r, pi / 2), (x0 + r, z0 + r, pi), (x1 - r, z0 + r, 1.5 * pi)) for t in [t0 + pi / 2 * k / n for k in range(n + 1)]]
        R = [ring(0, y0)] + [ring(r * (1 - math.cos(t)), y1 - r + r * math.sin(t)) for t in [pi / 2 * k / n for k in range(n + 1)]]; C = hexc(c)
        for A_, B_ in zip(R, R[1:]): [s.face([A_[i], B_[i], B_[(i + 1) % len(A_)], A_[(i + 1) % len(A_)]], C, m) for i in range(len(A_))]
        s.face(R[-1][::-1], hexc(top) if top else C, m)
    def poly(s, g, y, c, m, up=True, fn=None):
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'Polygon' or p.area < .01: continue
            for t in shapely.constrained_delaunay_triangles(p).geoms:
                r = list(t.exterior.coords)[:3]; a = (r[1][0] - r[0][0]) * (r[2][1] - r[0][1]) - (r[2][0] - r[0][0]) * (r[1][1] - r[0][1]); r = r if (a < 0) == up else r[::-1]; s.face([(x, y if fn is None else fn(x, z), z) for x, z in r], c, m)
    def side(s, g, y0, y1, c, m):
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type != 'Polygon': continue
            for rr in [p.exterior, *p.interiors]:
                r = list(rr.coords)[:-1]; out = LineString(rr.coords).is_ring and shapely.LinearRing(rr.coords).is_ccw; out = out if rr is p.exterior else not out; r = r if out else r[::-1]
                for a, b in zip(r, r[1:] + r[:1]): math.dist(a, b) > .02 and s.face([(a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1])], c, m)
    def slab(s, g, y0, y1, c, m, top=None, tm=None, under=.75): s.side(g, y0, y1, c, m); s.poly(g, y1, c if top is None else top, tm or m); s.poly(g, y0, np.asarray(hexc(c) if isinstance(c, str) else c) * under, m, False)
def add(b, n, smooth=35): OB.append(b.ob(n, M, smooth)); return OB[-1]
# ================================================================ the kit
def cabinet():                                                              # (a barrier's housing: 1.02 m, its lid, door and lock, the arm's hub toward the lane (+z), a warning light on top)
    b = B(); b.rbox((-.2, 0, -.18), (.2, .05, .18), DARK, r=.01); b.rbox((-.17, .05, -.15), (.17, .96, .15), YEL, r=.035); b.rbox((-.185, .955, -.165), (.185, 1.03, .165), DARK, r=.03); b.box((-.174, .16, -.11), (-.169, .86, .11), '#e0a512'); b.box((-.18, .52, .06), (-.172, .58, .085), '#30343a', 'pk_met'); [b.box((-.178, y, -.07), (-.17, y + .012, .07), DARK) for y in (.22, .25, .28, .31)]
    b.tube([(0, .84, .14), (0, .84, .25)], .062, '#8d9398', 14, 'pk_met'); b.tube([(0, .84, .25), (0, .84, .29)], .085, DARK, 14); b.lathe([(.045, 1.03), (.045, 1.09), (.032, 1.115), (0, 1.12)], '#e08a12', 12, 'pk_lit'); b.face([(.172, .62, .08), (.172, .62, -.08), (.172, .76, -.08), (.172, .76, .08)], WHITE); add(b, 'cab')
def arm():                                                                  # (1 m of it along +z from the hub's middle at z 0: the game stretches it to the lane; red and white by turns, a rubber edge under it, reflectors)
    b = B(); n = 6
    for k in range(n): z0, z1 = k / n, (k + 1) / n; b.box((-.03, -.045, z0), (.03, .045, z1), RED if k % 2 == 0 else WHITE, ends=True); b.box((-.018, -.072, z0), (.018, -.045, z1), DARK, 'pk_rub'); k % 2 and [b.box((e * .031 - .001, -.025, z0 + .05), (e * .031 + .001, .025, z0 + .1), '#ff5a3c', 'pk_lit') for e in (-1, 1)]
    add(b, 'arm', None)
    b = B(); b.box((-.05, -.06, -.42), (.05, .06, .06), GREY, 'pk_met'); b.box((-.06, -.085, -.5), (.06, .085, -.3), DARK); b.rbox((-.045, -.06, -.02), (.045, .06, .16), DARK, r=.02); add(b, 'armroot')
def post(n, body, kind):                                                     # (what the driver speaks to, its face toward him: a ticket, a payment or a card; 1.35 m, its head leaned toward the car)
    b = B(); b.rbox((-.2, 0, -.18), (.2, .04, .18), DARK, r=.01); pr = [(-.16, .04), (.16, .04), (.16, 1.0), (.16, 1.3), (.1, 1.36), (-.12, 1.36), (-.16, 1.32)]; b.prism(pr, -.14, .14, body, side=DARK); z = .1415
    f = lambda x0, y0, x1, y1, c, m='pk', d=.0: b.box((x0, y0, z + d), (x1, y1, z + d + .008), c, m)
    b.rbox((-.15, .98, .13), (.15, 1.33, .155), DARK, r=.01); f(-.12, 1.15, .06, 1.29, '#0e2233', 'pk_gl', .015); f(-.115, 1.155, .055, 1.285, '#2f7fc2', 'pk_lit', .018); [f(-.105, y, .03 - .03 * (i % 2), y + .012, '#dff1ff', 'pk_lit', .027) for i, y in enumerate((1.255, 1.235, 1.2, 1.18))]
    b.tube([(.105, 1.25, z + .012), (.105, 1.25, z + .024)], .022, '#2d9b4c' if kind != 'pay' else BLUE, 14, 'pk_lit'); [f(.082 + .011 * i, 1.17 + .0 * i, .088 + .011 * i, 1.205, '#101214', d=.016) for i in range(5)]          # (the help button, the speaker's slits)
    f(-.12, 1.03, .0, 1.1, '#17191c', d=.016); f(-.1, 1.06, -.02, 1.07, '#f2f4f4', 'pk_lit', .025); f(.03, 1.02, .12, 1.11, '#3a4046', 'pk_met', .016)
    if kind == 'ticket': f(-.09, .99, -.03, 1.061, '#fbfaf4', d=.035); f(.045, 1.035, .105, 1.095, '#35c05f', 'pk_lit', .024)
    else: [f(.04 + .024 * (i % 3), 1.028 + .02 * (i // 3), .058 + .024 * (i % 3), 1.042 + .02 * (i // 3), '#cfd5d8', d=.025) for i in range(12)]
    f(-.13, .3, .13, .92, body); f(-.05, .6, .05, .78, WHITE, d=.008); f(-.035, .625, -.015, .755, BLUE, d=.0165); f(-.035, .74, .025, .755, BLUE, d=.0165); f(-.035, .68, .025, .695, BLUE, d=.0165); f(.01, .68, .028, .755, BLUE, d=.0165); f(.115, .55, .125, .62, '#8d9398', 'pk_met', .006); add(b, n)
def lpr():                                                                   # (a number-plate camera on its post, looking at the car's front, two lamps beside it)
    b = B(); b.box((-.1, 0, -.1), (.1, .02, .1), GREY, 'pk_met'); b.tube([(0, .02, 0), (0, 1.0, 0)], .032, GREY, 10, 'pk_met'); at = (0, 1.04, 0); b.box((-.06, -.06, -.05), (.06, .0, .05), DARK, at=at); b.rbox((-.16, 0, -.07), (.17, .13, .07), WHITE, r=.02, at=at); b.box((-.2, .125, -.085), (.15, .145, .085), WHITE, at=at); b.tube([(-.16, 1.105, 0), (-.172, 1.105, 0)], .045, '#0a0c0e', 14, 'pk_gl')
    [b.rbox((-.09, .01, z - .05), (.02, .11, z + .05), DARK, r=.01, at=at) or b.box((-.096, .02, z - .04), (-.09, .1, z + .04), '#5a1512', 'pk_lit', at=at) for z in (-.14, .14)]; add(b, 'lpr')
def signal():                                                                # (two lights, red over green, toward the coming car; the lenses are the game's)
    b = B(); b.box((-.08, 0, -.08), (.08, .015, .08), GREY, 'pk_met'); b.tube([(0, 0, 0), (0, 1.98, 0)], .03, GREY, 10, 'pk_met'); b.rbox((-.07, 1.9, -.1), (.06, 2.34, .1), DARK, r=.03)
    for y in (2.2, 2.03): b.tube([(-.07, y, 0), (-.085, y, 0)], .068, '#15171a', 16); [b.face([(-.085, y + .07 * math.sin(a), .07 * math.cos(a)), (-.085, y + .07 * math.sin(c), .07 * math.cos(c)), (-.17, y + .075 * math.sin(c), .075 * math.cos(c)), (-.17, y + .075 * math.sin(a), .075 * math.cos(a))], DARK) or b.face([(-.17, y + .075 * math.sin(a), .075 * math.cos(a)), (-.17, y + .075 * math.sin(c), .075 * math.cos(c)), (-.085, y + .07 * math.sin(c), .07 * math.cos(c)), (-.085, y + .07 * math.sin(a), .07 * math.cos(a))], DARK) for a, c in [(pi * (k / 8), pi * ((k + 1) / 8)) for k in range(8)]]
    add(b, 'sig'); b = B(); b.lathe([(.06, 0), (.042, .012), (0, .018)], '#ffffff', 16, 'pk_lit'); o = b.ob('lens', M, 60); o.rotation_euler = (0, -pi / 2, 0); bpy.context.view_layer.update(); o.data.transform(o.matrix_world); o.rotation_euler = (0, 0, 0); OB.append(o)
def island():                                                                # (a kerb of concrete 1 m wide and 1 long, the game stretches it; and its rounded nose with yellow and black, a bollard of steel)
    b = B(); b.box((0, -.1, -.5), (1, .15, .5), '#b3b0a7', 'pk_conc', top='#a5a29a'); [b.box((k / 4, .0, e * .5 - .004), (k / 4 + .125, .152, e * .5 + .004), DARK if 0 else YEL) for k in range(4) for e in (-1, 1)]; add(b, 'isl', None)
    b = B(); pr = [(0, .5)] + [(-.45 * math.sin(t), .5 * math.cos(t)) for t in np.linspace(0, pi, 13)[1:-1]] + [(0, -.5)]
    for i, (p, q) in enumerate(zip(pr, pr[1:])): c = YEL if i % 2 == 0 else DARK; b.face([(p[0], -.1, p[1]), (q[0], -.1, q[1]), (q[0], .15, q[1]), (p[0], .15, p[1])], c); b.face([(p[0], -.1, p[1]), (p[0], .15, p[1]), (q[0], .15, q[1]), (q[0], -.1, q[1])], c); b.face([(0, .152, 0), (p[0], .152, p[1]), (q[0], .152, q[1])], c); b.face([(0, .152, 0), (q[0], .152, q[1]), (p[0], .152, p[1])], c)
    add(b, 'nose', None); b = B(); b.tube([(0, 0, 0), (0, .8, 0)], .055, YEL, 14); b.lathe([(.055, .8), (.045, .835), (0, .85)], YEL, 14); [b.tube([(0, y, 0), (0, y + .09, 0)], .0565, DARK, 14, cap=False) for y in (.25, .5)]; b.tube([(0, 0, 0), (0, .02, 0)], .1, GREY, 12, 'pk_met'); add(b, 'boll', 40)
def roof():                                                                  # (over one lane: 1 m wide, 1 long, stretched by the game; 5 m up; its lamps; and its post)
    b = B(); b.box((-.5, 5.0, -.5), (.5, 5.34, .5), '#dfe3e3', top='#c8cccd'); [b.box((-.5 + k / 8, 4.985, -.5), (-.5 + k / 8 + .01, 5.0, .5), '#a9afb1') for k in range(8)]; b.box((-.12, 4.95, -.3), (.12, 4.99, .3), '#fff4dc', 'pk_lit'); b.box((-.506, 5.05, -.5), (-.5, 5.29, .5), BLUE); add(b, 'roof', None)
    b = B(); b.tube([(0, 0, 0), (0, 5.02, 0)], .085, '#c9cecf', 12, 'pk_met'); b.box((-.16, 0, -.16), (.16, .03, .16), GREY, 'pk_met'); b.tube([(0, .03, 0), (0, .9, 0)], .1, YEL, 12); add(b, 'rpost', 40)
def booth(n, w, band):                                                        # (a guard's or cashier's: 1.3 by 2.4 m, glass all round, its roof, a door, an air unit, a desk and a screen inside)
    b = B(); L_ = 1.2; W_ = w / 2; b.box((-L_, 0, -W_), (L_, .95, W_), WHITE); b.box((-L_ - .01, .78, -W_ - .01), (L_ + .01, .95, W_ + .01), band); b.box((-L_, .02, -W_), (L_, .05, W_), DARK)
    for x in (-L_, 0, L_ - .06): [b.box((x, .95, z), (x + .06, 2.25, z + .06), '#c9ced0') for z in (-W_, W_ - .06)]
    for z, s in ((-W_ + .02, -1), (W_ - .02, 1)): q = [(-L_, .95, z), (L_, .95, z), (L_, 2.25, z), (-L_, 2.25, z)]; b.face(q if s > 0 else q[::-1], '#20313a', 'pk_gl')
    for x, s in ((-L_ + .02, -1), (L_ - .02, 1)): q = [(x, .95, W_), (x, .95, -W_), (x, 2.25, -W_), (x, 2.25, W_)]; b.face(q if s > 0 else q[::-1], '#20313a', 'pk_gl')
    b.box((-L_ - .25, 2.25, -W_ - .2), (L_ + .25, 2.42, W_ + .2), '#dfe3e3', top='#b8bdbe'); b.box((-.7, 2.42, -.3), (.1, 2.78, .3), '#d5d8d8'); b.box((-.62, 2.46, .3), (.02, 2.74, .31), DARK); b.box((-.8, 2.225, -.06), (.8, 2.25, .06), '#fff4dc', 'pk_lit'); b.box((-.75, .96, W_ - .35), (.5, 1.0, W_ - .08), '#8d9398'); b.box((-.2, 1.0, W_ - .3), (.15, 1.24, W_ - .27), '#2f5f88', 'pk_lit')
    b.box((L_ - .9, .04, -W_ - .015), (L_ - .1, 2.1, -W_ - .005), '#cdd3d4'); b.box((L_ - .8, 1.05, -W_ - .02), (L_ - .2, 1.95, -W_ - .014), '#20313a', 'pk_gl'); b.box((L_ - .84, 1.0, -W_ - .05), (L_ - .8, 1.12, -W_ - .015), '#70767a', 'pk_met'); add(b, n)
def kiosk():                                                                 # (an automatic pay machine, 1.85 m: its face +x: screen, keys, slots for coins, notes, cards and the ticket, the tray; a light strip and a hood)
    b = B(); b.rbox((-.35, 0, -.42), (.3, .1, .42), DARK, r=.01); b.rbox((-.33, .1, -.4), (.28, 1.86, .4), '#1f5f9c', r=.04); f = lambda z0, y0, z1, y1, c, m='pk', d=0.: b.box((.28 + d, y0, z0), (.29 + d, y1, z1), c, m)
    f(-.36, .55, .36, 1.62, '#dfe3e5'); f(-.3, 1.18, .08, 1.5, DARK, d=.008); f(-.28, 1.2, .06, 1.48, '#3c8ed0', 'pk_lit', .016); [f(-.25, y, -.25 + w, y + .025, '#eef7ff', 'pk_lit', .024) for y, w in ((1.42, .24), (1.37, .18), (1.31, .22), (1.25, .12))]; f(.13, 1.34, .31, 1.48, DARK, d=.008); f(.15, 1.4, .29, 1.412, '#46d06c', 'pk_lit', .016)
    [f(.145 + .055 * (i % 3), 1.06 + .055 * (i // 3), .185 + .055 * (i % 3), 1.1 + .055 * (i // 3), '#aab1b5', 'pk_met', .012) for i in range(12)]; f(-.28, 1.0, -.1, 1.1, DARK, d=.008); f(-.26, 1.045, -.12, 1.055, '#ffd24a', 'pk_lit', .016); f(-.05, .98, .08, 1.12, '#30363b', 'pk_met', .01); f(-.02, 1.04, .05, 1.05, '#0c0d0e', d=.02); f(-.2, .62, .2, .86, DARK, d=.008); f(-.17, .65, .17, .8, '#0b0c0d', d=.012)
    f(-.36, 1.66, .36, 1.82, '#eef4f8', 'pk_lit'); b.box((-.36, 1.86, -.48), (.62, 1.93, .48), DARK); b.box((.1, 1.845, -.3), (.5, 1.86, .3), '#fff4dc', 'pk_lit'); add(b, 'kiosk')
def board(n, H, w, h, y0, two):                                               # (a sign's frame: posts and a box 12 cm deep; its face is the game's, toward -x)
    b = B(); [b.box((-.14, 0, z - .14), (.14, .03, z + .14), GREY, 'pk_met') or b.tube([(0, 0, z), (0, y0 + h - .05, z)], .05, '#b4babd', 12, 'pk_met') for z in ((-w * .36, w * .36) if two else (0,))]; b.rbox((-.07, y0, -w / 2), (.07, y0 + h, w / 2), DARK, r=.02); add(b, n)
def mast():                                                                  # (an open car park's lamp: 9 m, two flat LED heads, a concrete foot with yellow paint)
    b = B(); b.lathe([(.28, -.1), (.28, .75), (.24, .8), (0, .8)], '#b3b0a7', 14, 'pk_conc'); b.lathe([(.283, .25), (.283, .6)], YEL, 14); b.tube([(0, .8, 0), (0, 5, 0), (0, 9, 0)], [.085, .07, .05], '#aab0b3', 10, 'pk_met')
    for e in (-1, 1): b.tube([(0, 8.9, 0), (e * .5, 9.05, 0)], .035, '#aab0b3', 8, 'pk_met'); b.rbox((e * .78 - .36, 9.02, -.15), (e * .78 + .36, 9.1, .15), '#4b5257', r=.03); b.box((e * .78 - .3, 9.008, -.11), (e * .78 + .3, 9.02, .11), '#fff3dc', 'pk_lit')
    b.box((-.1, 1.2, .07), (.1, 1.55, .09), '#8d9398', 'pk_met'); add(b, 'pmast', 40)
def small():
    b = B(); b.prism([(-.075, 0), (.075, 0), (.05, .1), (-.05, .1)], -.9, .9, '#2b2c2e', 'pk_rub'); [b.prism([(-.0765, 0), (.0765, 0), (.051, .1015), (-.051, .1015)], z, z + .14, YEL, 'pk_rub') for z in (-.75, -.35, .2, .6)]; add(b, 'stop', None)
    b = B(); [b.prism([(-.25, 0), (-.2, .035), (.2, .035), (.25, 0)], -2.5 + .5 * k, -2 + .5 * k, YEL if k % 2 else '#232427', 'pk_rub') for k in range(10)]; add(b, 'hump', None)
    b = B(); b.box((-.2, 0, -.2), (.2, .03, .2), '#d8541a'); b.lathe([(.15, .03), (.11, .28), (.08, .45), (.03, .72), (0, .72)], '#e0581c', 14); b.lathe([(.112, .3), (.085, .44)], WHITE, 14); b.lathe([(.07, .52), (.052, .62)], WHITE, 14); add(b, 'cone', 40)
    b = B(); b.rbox((-.12, 2.55, -.55), (.12, 2.95, .55), '#e4e7e7', r=.02); b.box((.121, 2.58, -.5), (.13, 2.92, .5), '#e5b41c', 'pk_lit'); b.tube([(0, 0, 0), (0, 2.55, 0)], .05, '#aab0b3', 10, 'pk_met'); add(b, 'hbar')         # (the height's bar before a house: 2.4 m)
    b = B(); [b.tube([(0, 0, z), (0, 2.9, z)], .07, YEL, 10) for z in (-2.6, 2.6)]; b.tube([(0, 2.9, -2.7), (0, 2.9, 2.7)], .05, GREY, 8, 'pk_met'); [b.tube([(0, 2.88, z), (0, 2.5, z)], .008, DARK, 4) for z in (-2, 2)]; [b.box((-.06, 2.36, -2.25 + .75 * k), (.06, 2.5, -1.5 + .75 * k), RED if k % 2 else WHITE) for k in range(6)]; add(b, 'hgate')
cabinet(); arm(); post('ticket', '#2f6fb0', 'ticket'); post('paypost', '#34383d', 'pay'); post('card', '#7d868b', 'card'); lpr(); signal(); island(); roof(); booth('pbooth', 1.3, BLUE); booth('chkbooth', 1.5, '#3c4a3f'); kiosk(); board('fbrd', 3.2, 1.5, 1.15, 2.1, False); board('totem', 4.6, 2.4, 3.2, 1.5, True); mast(); small()
export(OUT + 'pkit.glb', OB); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); print('pkit', {o.name: tri(o) for o in OB}, os.path.getsize(OUT + 'pkit.glb') // 1024, 'KB', flush=True)
# ================================================================ the houses
def house(G):
    b = B(); H = G['H']; Y = G['y']; n = len(G['dk']); t1 = G['id'] == 't1'; u = np.array(G['u']); v = np.array([-u[1], u[0]]); o = np.array(G['o']); W = lambda s, t: o + u * s + v * t; con = hexc('#b9b5aa'); flo = hexc('#8f8d88'); rot = math.atan2(u[1], u[0]); D = [Polygon(d['o'], d.get('h') or []).buffer(0) for d in G['dk']]
    at = lambda p, y=0: (p[0], y, p[1]); ACC = {'kerem': '#e0762a', 'pardes': '#3f9a57', 't1': '#2f77b8'}[G['id']]
    for k, g in enumerate(D):                                                # the floors: a slab 26 cm thick, its edge beam
        y = G['dk'][k]['y']
        if k == 0: b.poly(g, y, flo, 'pk_floor'); continue
        b.slab(g, y - .26, y, con, 'pk_conc', top=flo, tm='pk_floor', under=1.05)
    DW = [w for w in G['w'] if 0 <= w[6] <= 4]                                # the parapets: a wall, a rail over it; outside, the storeys' bands and upright fins
    for x0, z0, x1, z1, y, _, k in DW:
        a, c = np.array((x0, z0)), np.array((x1, z1)); L = math.dist(a, c); d = (c - a) / L; r = math.atan2(d[1], d[0]); m = (a + c) / 2; inn = np.array([-d[1], d[0]]); inn = inn if D[k].buffer(.01).contains(Point(m + inn * .3)) else -inn; hp = 1.0 if k else .55
        for p, q, col in ((a, c, con),): e0, e1 = p, c; b.box((0, (-.62 if k else -.1), -.09), (L, hp, .09), '#c9c5ba', 'pk_conc', rot=r, at=(*[(a + inn * .09)[0], y, (a + inn * .09)[1]],))
        if k: b.tube([at(a + inn * .09, y + 1.16), at(c + inn * .09, y + 1.16)], .028, '#9ba2a6', 6, 'pk_met', False); [b.box((-.015, hp, -.015), (.015, 1.16, .015), '#9ba2a6', 'pk_met', at=at(a + d * s + inn * .09, y)) for s in np.arange(.4, L, 2.5)]
        if k and L > 6 and not t1:                                           # (the front's fins, a colour a house's, in groups)
            for s in np.arange(1.2, L - .6, .62):
                if int(s // 7.44) % 3 == 0: p = a + d * s - inn * .1; b.box((-.03, -1.95, -.11), (.03, 1.25, .11), ACC if int(s // .62) % 4 == 0 else '#d5d3cb', rot=r, at=at(p, y))
        if t1 and k and L > .8: p = a - inn * .02; b.box((0, .25, -.03), (L, .62, .02), ACC if k % 2 else '#d5d3cb', rot=r, at=at(p, y))
    for k in range(n):                                                       # the columns with their storey's colour and number, drop heads under the floors
        y = G['dk'][k]['y']
        for i, (x, z) in enumerate(G['col']):
            if k == n - 1: continue
            b.box((-.3, 0, -.22), (.3, H - .26, .22), '#c4c0b6', 'pk_conc', rot=rot, at=(x, y, z)); b.box((-.305, .9, -.225), (.305, 1.55, .225), ST[k], rot=rot, at=(x, y, z)); b.box((-.31, .0, -.23), (.31, .22, .23), '#23262a', rot=rot, at=(x, y, z)); b.box((-.31, .22, -.23), (.31, .4, .23), YEL, rot=rot, at=(x, y, z))
            if t1: b.box((-1.1, H - .44, -1.1), (1.1, H - .26, 1.1), con, 'pk_conc', rot=rot, at=(x, y, z)) if D[k + 1].contains(Point(x, z).buffer(1.5)) else None
            if i % 9 == 4: b.box((.3, 1.0, -.2), (.48, 1.75, .2), RED, rot=rot, at=(x, y, z)); b.box((.48, 1.3, -.06), (.485, 1.42, .06), WHITE, rot=rot, at=(x, y, z))      # (a hose's box)
        if k == n - 1: continue
        yc = y + H - .26
        if not t1:                                                            # beams across, tubes of light along the aisles, a sprinklers' pipe
            mid = G['mid']
            for s in np.arange(-67.5, 68, 7.5): w0, w1 = mid - 25.3, mid + 25.3; b.box((-.2, -.34, w0), (.2, 0, w1), '#b4b0a6', 'pk_conc', rot=rot, at=at(W(s, 0), yc))
            for t in (mid - 16, mid, mid + 16):
                for s in np.arange(-63.75, 64, 7.5): p = W(s, t); b.box((-.66, -.1, -.07), (.66, -.0, .07), '#e6e8e8', rot=rot, at=at(p, yc)); b.box((-.62, -.115, -.05), (.62, -.1, .05), '#fbfdff', 'pk_lit', rot=rot, at=at(p, yc))
                b.box((-62, -.42, 1.3), (62, -.36, 1.36), '#a3272a', 'pk_met', rot=rot, at=at(W(0, t), yc))
            for s, t in ((-61, mid - 8), (61, mid + 8)): p = W(s, t); b.box((-.05, -.62, -.55), (.05, -.36, .55), '#138a4a', 'pk_lit', rot=rot, at=at(p, yc)); b.box((-.056, -.56, -.45), (.056, -.5, .1), WHITE, 'pk_lit', rot=rot, at=at(p, yc))
        else:
            lp = [b_ for b_ in G['dk'][k]['b']]
            for i, q in enumerate(lp[::3]): p = np.array(q[:2]) - np.array((math.cos(q[2]), math.sin(q[2]))) * 4.9; b.box((-.66, -.1, -.07), (.66, 0, .07), '#e6e8e8', rot=q[2] + pi / 2, at=at(p, yc)); b.box((-.62, -.115, -.05), (.62, -.1, .05), '#fbfdff', 'pk_lit', rot=q[2] + pi / 2, at=at(p, yc))
    for r in G['ramps']:                                                     # the ramps: a slab, its sides, their stripes; ribs at the steep parts come with the game's floor
        P = r['p']; w = r['w'] / 2; cen = 'c' in r; N_ = []
        for i in range(len(P)): a, c = np.array(P[max(0, i - 1)][:2]), np.array(P[min(len(P) - 1, i + 1)][:2]); d = (c - a) / math.dist(a, c); N_.append(np.array([-d[1], d[0]]))
        for (p, q, n0, n1) in zip(P, P[1:], N_, N_[1:]):
            A = lambda e, dy, p_, n_: (p_[0] + n_[0] * e, p_[2] + dy, p_[1] + n_[1] * e); E0, E1 = w, w
            b.face([A(-w, .0, p, n0), A(-w, 0, q, n1), A(w, 0, q, n1), A(w, 0, p, n0)][::-1], flo * .95, 'pk_floor'); b.face([A(-w, -.26, p, n0), A(-w, -.26, q, n1), A(w, -.26, q, n1), A(w, -.26, p, n0)], con * .8, 'pk_conc')
            if (cen and p[2] == q[2]) or (not cen and p is P[0] and abs(p[2] - Y) < .1): continue      # (level with the storey: open, and so is the first ramp's foot)
            for e in (-1, 1): z0, z1 = e * w, e * (w + .24); b.face([A(z1, -.26, p, n0), A(z1, -.26, q, n1), A(z1, .95, q, n1), A(z1, .95, p, n0)][::(1 if e < 0 else -1)][::-1], hexc('#c9c5ba'), 'pk_conc'); b.face([A(z0, 0, p, n0), A(z0, 0, q, n1), A(z0, .95, q, n1), A(z0, .95, p, n0)][::(-1 if e < 0 else 1)][::-1], hexc('#c9c5ba'), 'pk_conc'); b.face([A(z0, .95, p, n0), A(z0, .95, q, n1), A(z1, .95, q, n1), A(z1, .95, p, n0)][::(1 if e < 0 else -1)][::-1], hexc('#d3cfc4'), 'pk_conc'); b.face([A(z0 - e * .012, .5, p, n0), A(z0 - e * .012, .5, q, n1), A(z0 - e * .012, .68, q, n1), A(z0 - e * .012, .68, p, n0)][::(-1 if e < 0 else 1)][::-1], hexc(YEL))
        if cen:
            c = r['c']; R = c[2]; top = max(p[2] for p in P)
            for a in np.arange(0, 2 * pi, pi / 4): x, z = c[0] + math.cos(a) * (R - w - .45), c[1] + math.sin(a) * (R - w - .45); b.box((-.2, Y - .3, -.2), (.2, top + .9, .2), '#c4c0b6', 'pk_conc', rot=a, at=(x, 0, z))
    if not t1:                                                               # under the flights: columns in pairs, beams at each landing
        for k in range(1, n):
            for e in (-2.2, 2.2): p = W(G['at'][k] + e, G['tr'] + (-2.9 if G['tr'] < 0 else 2.9)); b.box((-.25, Y - .3, -.25), (.25, G['dk'][k]['y'] - .26, .25), '#c4c0b6', 'pk_conc', rot=rot, at=at(p))
        sg = -1 if G['tr'] < 0 else 1; pts = [W(G['at'][0] - 1, 0)]
        for k in range(n):                                                    # (round each landing's end: its outer wall)
            y = G['dk'][k]['y']
            if k: a, c = W(G['at'][k] - 2.9, G['tr'] + sg * 3.15), W(G['at'][k] + 2.9, G['tr'] + sg * 3.15); b.box((0, -.5, -.1), (5.8, 1.0, .1), '#c9c5ba', 'pk_conc', rot=rot, at=at(a, y))
        W_ = G['walk']; w = Polygon(W_['o']); st = Polygon(W_['st']).buffer(-.3); y = W_['y']; b.slab(w, y - .3, y, con, 'pk_conc', top=hexc('#b7aa97'), tm='pk_floor'); b.slab(w.buffer(.06).difference(w.buffer(-.1)), y - .42, y + .06, '#d3cfc4', 'pk_conc')
        for x0, z0, x1, z1, y0, _, k in G['w']:                              # (its glass rail)
            if k != 9: continue
            a, c = np.array((x0, z0)), np.array((x1, z1)); L = math.dist(a, c); d = (c - a) / L; r = math.atan2(d[1], d[0]); b.tube([at(a, y0 + 1.1), at(c, y0 + 1.1)], .03, '#b9c0c3', 6, 'pk_met', False); [b.box((-.02, 0, -.02), (.02, 1.1, .02), '#b9c0c3', 'pk_met', at=at(a + d * s, y0)) for s in np.arange(0, L, 1.6)]; q = [at(a, y0 + .1), at(c, y0 + .1), at(c, y0 + 1.02), at(a, y0 + 1.02)]; b.face(q, '#4f6a72', 'pk_gl'); b.face(q[::-1], '#4f6a72', 'pk_gl')
        m = st.minimum_rotated_rectangle; c = np.array(st.centroid.coords[0]); cs = [np.array(q) for q in Polygon(W_['st']).exterior.coords]; S = [(q - o) @ u for q in cs]; T = [(q - o) @ v for q in cs]; s0, s1 = min(S) + 4, max(S) - 4; t0, t1_ = np.percentile(T, 25), np.percentile(T, 75); t0, t1_ = min(T) + 1.4, max(T) - 1.4
        for s in np.arange(s0, s1, 9.):                                       # (its roof: a light sheet on forked posts, lamps under it, benches and planters; posts below)
            for t in (t0 + 2, t1_ - 2):
                p = W(s, t)
                if not st.contains(Point(p)): continue
                b.box((-.28, Y - .4, -.28), (.28, y - .3, .28), '#c4c0b6', 'pk_conc', rot=rot, at=at(p)); b.tube([at(p, y), at(p, y + 2.4)], .09, '#dfe2e1', 10, 'pk'); [b.tube([at(p, y + 2.35), at(W(s + e * 2.4, t), y + 3.5)], [.07, .045], '#dfe2e1', 8, 'pk') for e in (-1, 1)]
        rf = Polygon([W(s0 - 3, t0 - .6), W(s1 + 3, t0 - .6), W(s1 + 3, t1_ + .6), W(s0 - 3, t1_ + .6)]).intersection(Polygon(W_['st']).buffer(.5)); tm_ = (t0 + t1_) / 2; fn = lambda x, z: y + 3.5 + .5 * math.cos(((np.array((x, z)) - o) @ v - tm_) / max(1, (t1_ - t0) / 2 + .6) * 1.45)
        for i in range(int((s1 - s0 + 6) // 4) + 1):
            for j in range(6): cell = Polygon([W(s0 - 3 + 4 * i + a, t0 - .6 + (t1_ - t0 + 1.2) * (j + e) / 6) for a, e in ((0, 0), (3.9, 0), (3.9, 1), (0, 1))]).intersection(rf); b.poly(cell, 0, '#e9ebe9', 'pk', True, fn); b.poly(cell, 0, '#d9dcda', 'pk', False, lambda x, z: fn(x, z) - .07)
        for s in np.arange(s0 + 4.5, s1, 9.): p = W(s, tm_); b.box((-.7, 3.72, -.08), (.7, 3.82, .08), '#fff4dc', 'pk_lit', rot=rot, at=at(p, y)); b.box((-1.2, 0, -.45), (1.2, .5, .45), '#cfcabd', 'pk_conc', rot=rot, at=at(W(s + 2, tm_ + 2), y)); b.box((-1.1, .46, -.36), (1.1, .52, .36), '#4b3c2c', rot=rot, at=at(W(s + 2, tm_ + 2), y)); [b.box((-1.05, .02, e), (1.05, .46, e + .1), '#8b6a45', rot=rot, at=at(W(s - 2, tm_ - 2), y)) for e in (-.25, -.05, .15)]
        for r in G['stairs']:                                                 # (the stairs)
            a, c = np.array(r['p'][0]), np.array(r['p'][-1]); d = (c - a)[:2]; L = np.hypot(*d); d /= L; nn = np.array([-d[1], d[0]]); m = int(round((a[2] - c[2]) / .165)); ra = math.atan2(d[1], d[0])
            for i in range(m): yy = a[2] - (a[2] - c[2]) * (i + 1) / m + .0; b.box((L * i / m, yy - .3, -1.6), (L * (i + 1) / m + .03, yy + .002, 1.6), '#bdb9ae', 'pk_conc', rot=ra, at=at(a[:2])); b.box((L * (i + 1) / m - .02, yy - .02, -1.6), (L * (i + 1) / m + .035, yy + .006, 1.6), YEL if i in (0, m - 1) else '#8f8b81', rot=ra, at=at(a[:2]))
            for e in (-1.62, 1.62): p0, p1 = a[:2] + nn * e, c[:2] + nn * e; b.tube([at(p0, a[2] + 1.0), at(p1, c[2] + 1.0)], .028, '#b9c0c3', 6, 'pk_met'); [b.tube([at(p0 + d * L * f, a[2] - (a[2] - c[2]) * f - .1), at(p0 + d * L * f, a[2] - (a[2] - c[2]) * f + 1.0)], .018, '#b9c0c3', 6, 'pk_met') for f in np.linspace(.03, .97, 5)]
        for i, t in enumerate(G['tw']):                                       # the towers of lifts and stairs: stone, a tall window, doors and a big number at each storey, the lifts' room on the roof
            g = Polygon(t['p']); top = Y + H * 4 + 3.3; b.side(g, Y - .4, top, hexc('#cfc7b4'), 'pk_conc'); b.slab(g.buffer(.25, join_style='mitre'), top, top + .25, '#dfe2e1', 'pk_conc'); b.side(g.buffer(.02, join_style='mitre'), top - .9, top - .25, hexc(ACC), 'pk'); q = np.array(t['f']); a = t['a']; dirv = np.array((math.cos(a), math.sin(a)))
            r0, r1_, r2, r3 = [np.array(p) for p in t['p']]; md = (r2 + r3) / 2; oo = math.atan2(*(md - q)[::-1]); b.box((-.02, Y + .6, -1.1), (.05, top - 1.4, 1.1), '#27404a', 'pk_gl', rot=oo, at=at(md)); [b.box((.05, yy, -1.1), (.08, yy + .06, 1.1), '#cfd3d2', rot=oo, at=at(md)) for yy in np.arange(Y + .6, top - 1.4, 1.475)]
            for k in range(n):
                y = G['dk'][k]['y']; f = lambda x0, y0, x1, y1, c_, m_='pk', d_=0.: b.box((.02 + d_, y0, x0), (.05 + d_, y1, x1), c_, m_, rot=a, at=at(q, y))
                f(-3.1, 0, 3.1, 2.62, ST[k]); [f(x, .02, x + 1.1, 2.12, '#aeb5b8', 'pk_met', .03) or f(x + .54, .02, x + .56, 2.12, '#3a4045', d_=.065) or f(x + 1.22, 1.0, x + 1.34, 1.3, '#4a5156', 'pk_met', .03) or f(x + 1.25, 1.18, x + 1.31, 1.24, '#ffd24a', 'pk_lit', .065) for x in (-2.7, -1.1)]; f(.9, .02, 1.85, 2.12, '#3f6f55', d_=.03); f(.9, 2.2, 1.85, 2.45, '#19a05a', 'pk_lit', .03); f(-2.7, 2.22, .3, 2.44, '#eef4f8', 'pk_lit', .03)
                x = 2.5; SEG = {0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc'}[k]; L_ = dict(a=(-.22, .8, .22, .9), d=(-.22, 0, .22, .1), g=(-.22, .4, .22, .5), b=(.14, .4, .24, .9), c=(.14, 0, .24, .5), f=(-.24, .4, -.14, .9), e=(-.24, 0, -.14, .5)); [f(x - L_[c_][2], 1.1 + L_[c_][1], x - L_[c_][0], 1.1 + L_[c_][3], WHITE, d_=.03) for c_ in SEG]
    if t1:                                                                   # (its stairs at the two ends, outside the round; lamps and a low hut on the roof)
        pass
    yr = G['dk'][-1]['y']; pts = [W(s, G['mid'] + e * 8) for s in np.arange(-50, 51, 25) for e in (-1, 1)] if not t1 else [c for i, c in enumerate(G['col']) if i % 8 == 3]
    for p in pts: b.tube([at(p, yr), at(p, yr + 5)], .06, '#aab0b3', 8, 'pk_met'); b.box((-.3, .0, -.3), (.3, .45, .3), YEL, at=at(p, yr)); [b.box((e * .6 - .35, 5, -.13), (e * .6 + .35, 5.08, .13), '#4b5257', rot=rot, at=at(p, yr)) or b.box((e * .6 - .3, 4.985, -.1), (e * .6 + .3, 5, .1), '#fff3dc', 'pk_lit', rot=rot, at=at(p, yr)) for e in (-1, 1)]
    for m, p in b.P.items(): p[0] = [(x - o[0], y, z - o[1]) for x, y, z in p[0]]
    return b.ob('pg_' + G['id'], M, None)
def bake(o):                                                                 # (the sky's shade into the vertices: soft, for the game has lamps of its own under the floors)
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; w = bpy.data.worlds.new('A'); sc.world = w; w.light_settings.distance = 5; me = o.data; col = me.color_attributes['Col']; base = np.zeros(len(me.loops) * 4, np.float32); col.data.foreach_get('color', base); ao = me.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ao
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO'); a = np.zeros(len(me.loops) * 4, np.float32); ao.data.foreach_get('color', a); a = a.reshape(-1, 4); b = base.reshape(-1, 4); b[:, :3] *= (.5 + .5 * np.clip(a[:, :1] * 1.3, 0, 1)); col.data.foreach_set('color', b.ravel()); me.color_attributes.remove(ao); me.color_attributes.active_color = me.color_attributes['Col']
HS = []
if '--kit' not in sys.argv:
    for G in J['gar']: o = house(G); bake(o); HS.append(o); export(OUT + 'pg_' + G['id'] + '.glb', [o]); print(o.name, tri(o), 'triangles', os.path.getsize(OUT + 'pg_' + G['id'] + '.glb') // 1024, 'KB', flush=True)
def render():
    from mathutils import Vector as V
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.view_settings.view_transform = 'AgX'; w = bpy.data.worlds.new('S'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .72, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; sun = bpy.data.objects.new('S', bpy.data.lights.new('S', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (.8, .2, -.9); sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_end = 2000; bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 0, -.01)); gp = bpy.context.object; sc.render.image_settings.file_format = 'JPEG'
    def shot(n, p, t, l, W=1400, H=640): sc.render.resolution_x, sc.render.resolution_y = W, H; cam.location = p; cam.data.lens = l; cam.rotation_euler = (V(t) - V(p)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = RD + '/' + n + '.jpg'; bpy.ops.render.render(write_still=True)
    for o in HS: o.hide_render = True
    lay = dict(cab=(0, 0), arm=(0, -.25), ticket=(-2.5, 0), paypost=(-3.4, 0), card=(-4.3, 0), lpr=(-5.2, 0), sig=(1, 0), isl=(-1.2, -.0), nose=(-1.2, 0), boll=(1.7, 0), kiosk=(2.8, 0), fbrd=(4.6, 0), pbooth=(7.2, 0), chkbooth=(10.6, 0), totem=(13.6, 0), stop=(-5, -2), cone=(-3.5, -2), hbar=(15.6, 0), hump=(17, 0), hgate=(20, 0), rpost=(22, 0), roof=(24, 0), pmast=(29, 0))
    for o in OB: o.rotation_euler = (0, 0, -pi / 2 if o.name not in ('isl', 'nose', 'arm') else 0); o.location = (*lay.get(o.name, (0, 50)), 0) if o.name != 'arm' else (0, -.25, .84)
    shot('kit1', (-1.5, -6.2, 1.9), (-1, 0, .95), 34); shot('kit2', (8.5, -10, 2.6), (8.5, 0, 1.6), 30); shot('kit3', (26, -17, 4.5), (26, 0, 3), 28)
    for o in OB: o.hide_render = True
    for o, G in zip(HS, J['gar']): o.hide_render = False; gp.location.z = G['y'] - .1; y = G['y']; shot(o.name + '_air', (-110, -120, y + 75), (0, 0, y + 4), 32); shot(o.name + '_eye', (-70, -62, y + 2.2), (0, 0, y + 6), 26); o.hide_render = True
if RD: os.makedirs(RD, exist_ok=True); render()
