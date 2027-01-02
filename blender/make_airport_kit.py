"""What stands along the road to the airport and on its field -> city/assets/airport/kit.glb: lamps, pylons, trees, the boarding bridge, the field's vehicles,
guard posts, a shelter, tanks, light cars for the car parks; and kit's far trees as pictures (one atlas, rendered here from the near models).
tools/test/bvenv/bin/python -B blender/make_airport_kit.py [--renders DIR]    Every thing faces +x; the sizes are in the code (metres)."""
import bpy, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/airport'); from mb import MB, mat, image, export, hexc
KIT = '--kit' in sys.argv; OUT = HERE + '/../city/assets/airport/';      # (--kit: the kit alone, without the trees' pictures)
RD = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None
bpy.ops.wm.read_factory_settings(use_empty=True); pi = math.pi; GAL = '#a8adb0'; M = {}; OB = []
M['ap'] = mat('ap', .62); M['ap_met'] = mat('ap_met', .42, .75); M['ap_gl'] = mat('ap_gl', .08, .2); M['ap_lit'] = mat('ap_lit', .5); M['ap_body'] = mat('ap_body', .32, .15)      # (ap_lit: shines at night; ap_body: takes the instance's colour)
def add(b, n, smooth=40): OB.append(b.ob(n, M, smooth)); return OB[-1]
def lamp(n, h, arm, r):
    b = MB(); b.box((-.22, 0, -.22), (.22, .05, .22), '#8d9194'); b.tube([(0, .05, 0), (0, h * .5, 0), (0, h - .6, 0)], [r, r * .78, r * .55], GAL, 8, 'ap_met'); b.tube([(0, h - .6, 0), (arm * .12, h - .15, 0), (arm * .45, h + .02, 0), (arm, h + .05, 0)], [r * .55, r * .5, r * .42, r * .36], GAL, 6, 'ap_met')
    b.box((arm - .1, h + .0, -.15), (arm + .72, h + .1, .15), '#5f656a'); b.face([(arm, h - .004, -.12), (arm + .66, h - .004, -.12), (arm + .66, h - .004, .12), (arm, h - .004, .12)], '#fff3dc', 'ap_lit'); b.box((-.06, .6, r * .9), (.1, 1.05, r * .9 + .05), '#90959a'); add(b, n)
lamp('lamp12', 12, 1.9, .11); lamp('lamp7', 7, 1.1, .075)
def highmast():                                                              # (an apron's: 25 m, banded red and white, as in the photographs)
    b = MB(); H = 25
    for i in range(5): y0, y1 = H * i / 5, H * (i + 1) / 5; b.tube([(0, y0, 0), (0, y1, 0)], [.34 - .035 * i, .34 - .035 * (i + 1)], '#c8502e' if i % 2 == 0 else '#e6e6e2', 10, 'ap', False)
    b.tube([(0, H, 0), (0, H + 1.2, 0)], .05, '#c8502e', 6)
    for z in (-1.9, 1.9): b.bar((-.5, H - .3, z), (.5, H - .3, z), .12, GAL)
    b.tube([(0, H - .3, -2.2), (0, H - .3, 2.2)], .07, GAL, 6); b.tube([(-2.2, H - .3, 0), (2.2, H - .3, 0)], .07, GAL, 6)
    for k in range(10):
        t = -2 + k % 5; x, z, a = (.25, t, 0) if k < 5 else (-.25, t, pi); c, s = math.cos(a), math.sin(a); b.box((-.1, -.35, -.3), (.22, .25, .3), '#70757a', at=(x + c * .15, H - .25, z), rot=a); q = lambda u, v, w: (x + c * .15 + c * u, H - .25 + v, z + w); f = [q(.225, -.3, -.26), q(.225, -.3, .26), q(.225, .2, .26), q(.225, .2, -.26)]; b.face(f if c < 0 else f[::-1], '#fff0d2', 'ap_lit')
    add(b, 'highmast')
highmast()
def pylon(n, H, W, arms, top):                                                 # (a lattice tower; the line runs along x, its arms along z)
    b = MB(); C = '#9aa0a3'; w = lambda y: W / 2 * (1 - y / (H * .72)) + .75 * min(1, y / (H * .72)) if y < H * .72 else .75 - (.45) * (y - H * .72) / (H * .28); ys = [0]
    while ys[-1] < H - 1.2: ys.append(min(H, ys[-1] + max(1.9, w(ys[-1]) * 1.7)))
    for y0, y1 in zip(ys, ys[1:]):
        a, c = w(y0), w(y1); Q0 = [(-a, y0, -a), (a, y0, -a), (a, y0, a), (-a, y0, a)]; Q1 = [(-c, y1, -c), (c, y1, -c), (c, y1, c), (-c, y1, c)]
        for i in range(4): b.bar(Q0[i], Q1[i], .2 if y0 < H * .6 else .14, C); j = (i + 1) % 4; b.bar(Q0[i], Q1[j], .09, C); b.bar(Q0[j], Q1[i], .09, C); b.bar(Q1[i], Q1[j], .08, C)
    for y, l in arms:
        for s in (-1, 1):
            r = w(y); tip = (0, y + .1, s * l); [b.bar((e * r, y, s * r), tip, .11, C) or b.bar((e * r, y + 1.5, s * r), tip, .09, C) for e in (-1, 1)]; b.bar((0, y, s * r), (0, y + 1.3 * .5, s * (r + l) / 2), .07, C)
            for k in range(6): b.lathe([(.03, -.05 - k * .24), (.13, -.12 - k * .24), (.03, -.2 - k * .24)], '#6a4a3a' if top else '#8fa39c', 6, at=(0, y, s * (l - .1)))
    for e in (-1, 1): [b.box((e * W / 2 - .35, -.6, f * W / 2 - .35), (e * W / 2 + .35, .25, f * W / 2 + .35), '#b5b2a8') for f in (-1, 1)]
    add(b, n, None)
pylon('pylon32', 32, 5.2, [(19.5, 4.2), (23.5, 4.8), (27.5, 3.8)], 0); pylon('pylon46', 46, 8, [(30, 8.5), (38, 7)], 1)
b = MB(); b.tube([(0, 0, 0), (0, 11, 0)], [.16, .11], '#6d5a45', 7); b.box((-.06, 10.1, -1.1), (.06, 10.24, 1.1), '#76624b'); [b.lathe([(.02, 0), (.07, .06), (.07, .16), (.02, .24)], '#5b3a2a', 7, at=(0, 10.24, z)) for z in (-1, 0, 1)]; b.box((-.3, 7.2, .15), (.3, 8.2, .75), '#8d9396'); add(b, 'pole')
def jetbridge():                                                            # (from the pier's face at x 0, floor 4.4 m: a fixed corridor, a round pivot, two telescoping tunnels, the cab at the aircraft's left door, a drive bogie)
    b = MB(); G, D, W = '#b9bfc3', '#6b7278', '#d9dcdd'; f = 4.4; a = (0, 0., 10.); p = (9., 0., 10.); e = (27.5, 0, 5.2)
    b.box((0, f - .35, 8.6), (7.4, f, 11.4), D); b.box((0, f, 8.6), (7.4, f + 2.9, 8.72), G); b.box((0, f, 11.28), (7.4, f + 2.9, 11.4), G); b.box((-.1, f + 2.9, 8.5), (7.5, f + 3.15, 11.5), W)
    for z, s in ((8.58, -1), (11.42, 1)): q = [(.4, f + .9, z), (7, f + .9, z), (7, f + 2.4, z), (.4, f + 2.4, z)]; b.face(q if s > 0 else q[::-1], '#26343c', 'ap_gl'); [b.box((.4 + k * 1.1 - .03, f + .9, z - .03), (.4 + k * 1.1 + .03, f + 2.4, z + .03), W) for k in range(7)]
    b.lathe([(.55, 0), (.55, f - .6), (2.2, f - .35), (2.3, f - .35), (2.3, f + 3), (0, f + 3.25)], G, 20, at=p); b.lathe([(2.31, f + .9), (2.31, f + 2.3)], '#26343c', 20, 'ap_gl', at=p); b.lathe([(1.1, 0), (1.1, .25), (.5, .25)], '#8d9194', 14, at=p)
    d = np.array([e[0] - p[0], e[2] - p[2]]); L = np.hypot(*d); d /= L; r = math.atan2(d[1], d[0])
    for s0, s1, w, h, y in ((1.8, L * .58, 1.45, 2.9, .0), (L * .46, L - 1.6, 1.68, 3.2, -.14)):
        y0 = f + y; b.box((s0, y0 - .3, -w), (s1, y0, w), D, at=(p[0], 0, p[2]), rot=r); b.box((s0, y0 + h - .1, -w - .05), (s1, y0 + h + .1, w + .05), W, at=(p[0], 0, p[2]), rot=r); [b.box((s0, y0, z - .05), (s1, y0 + h, z + .05), G, at=(p[0], 0, p[2]), rot=r) for z in (-w, w)]
        for z in (-w - .055, w + .055):
            n = int((s1 - s0) / .9)
            for k in range(n): x = s0 + .2 + k * (s1 - s0 - .4) / n; b.box((x, y0 + .15, z - .035), (x + .1, y0 + h - .2, z + .035), '#c9ced1', at=(p[0], 0, p[2]), rot=r)
    c = (e[0], 0, e[2]); b.lathe([(1.9, f - .45), (2.05, f - .45), (2.05, f + 2.9), (0, f + 3.15)], G, 18, at=c); b.lathe([(2.06, f + 1), (2.06, f + 2.3)], '#1e2a31', 18, 'ap_gl', at=c, a0=-.4, a1=3.2)
    b.box((-1.7, f - .4, -3.6), (1.7, f - .05, -.6), D, at=c); [b.box((x0, f - .05, -3.5), (x1, f + 2.75, -.8), '#3d4348', at=c) for x0, x1 in ((-1.7, -1.55), (1.55, 1.7))]; b.box((-1.75, f + 2.7, -3.6), (1.75, f + 2.9, -.8), '#3d4348', at=c)      # (the cab's bellows, toward the aircraft)
    w = np.array([p[0], p[2]]) + d * L * .76; q = (w[0], 0, w[1]); b.box((-.3, .75, -2.1), (.3, 1.1, 2.1), '#d8a520', at=q, rot=r); [b.box((-.22, .9, z - .2), (.22, f - .3, z + .2), '#8f969b', at=q, rot=r) for z in (-1.75, 1.75)]
    for z in (-1.1, 1.1): cx, cz = q[0] - math.sin(r) * z, q[2] + math.cos(r) * z; t = np.array([-math.sin(r), 0, math.cos(r)]); [b.tube([np.array((cx, .55, cz)) + t * o - t * .17, np.array((cx, .55, cz)) + t * o + t * .17], .55, '#1c1d1f', 14) for o in (-.25, .25)]
    for k in range(18): b.box((-.14 + 0, .2 + k * .235, 1.9 + k * .0), (.14, .24 + k * .235, 2.9), '#8f969b', at=(q[0] + math.cos(r) * (k * .28 - 2), 0, q[2] + math.sin(r) * (k * .28 - 2)), rot=r)
    add(b, 'jetbridge')
jetbridge()
TY = '#191a1c'
def wheels(b, X, w, r=.42, t=.26):
    for x in X:
        for z in (-w, w): b.tube([(x, r, z - t / 2), (x, r, z + t / 2)], r, TY, 12); b.tube([(x, r, z - t / 2 - .01), (x, r, z + t / 2 + .01)], r * .55, '#9aa0a5', 8)
def cab(b, x0, x1, w, y0, y1, c, rake=.35, m='ap'):                                 # (a lorry's cab: a raked screen, side windows)
    b.prism([(x0, y0), (x1, y0), (x1, y0 + (y1 - y0) * .45), (x1 - rake, y1), (x0, y1)], -w, w, c, m); k = (y1 - y0) * .45; g = '#151c22'
    b.face([(x1 - .02 + .03, y0 + k + .04, w - .1), (x1 - .02 + .03, y0 + k + .04, -w + .1), (x1 - rake + .04, y1 - .12, -w + .1), (x1 - rake + .04, y1 - .12, w - .1)], g, 'ap_gl')
    for s in (1, -1): q = [(x0 + .25, y0 + k, s * (w + .01)), (x1 - .2, y0 + k, s * (w + .01)), (x1 - rake - .08, y1 - .15, s * (w + .01)), (x0 + .25, y1 - .15, s * (w + .01))]; b.face(q if s > 0 else q[::-1], g, 'ap_gl')
    b.face([(x1 + .01, y0 + .15, w * .9), (x1 + .01, y0 + .15, w * .55), (x1 + .01, y0 + .38, w * .55), (x1 + .01, y0 + .38, w * .9)], '#f3eddb', 'ap_lit'); b.face([(x1 + .01, y0 + .15, -w * .55), (x1 + .01, y0 + .15, -w * .9), (x1 + .01, y0 + .38, -w * .9), (x1 + .01, y0 + .38, -w * .55)], '#f3eddb', 'ap_lit')
def carts():                                                                  # (a tow tractor and four carts under orange covers)
    b = MB(); b.box((-1.5, .35, -.75), (1.4, .95, .75), '#e3e4e0'); b.box((-.9, .95, -.7), (-.75, 1.9, .7), '#e3e4e0'); b.box((-.95, 1.85, -.75), (.5, 1.95, .75), '#e3e4e0'); [b.tube([(.45, .95, z), (.45, 1.86, z)], .035, '#555', 5) for z in (-.68, .68)]; b.box((-.7, .95, -.5), (-.1, 1.3, .5), '#2a2c2f'); wheels(b, (-.95, .9), .62, .36, .22)
    for i in range(4):
        x = -4 - i * 3.3; b.box((x - 1.3, .5, -.8), (x + 1.3, .62, .8), '#6e7478'); c = '#d9581f' if i != 2 else '#c9cdc9'; b.prism([(x - 1.25, .62), (x + 1.25, .62), (x + 1.2, 1.75), (x + .7, 1.95), (x - .7, 1.95), (x - 1.2, 1.75)], -.78, .78, c); wheels(b, (x - .85, x + .85), .6, .25, .16); b.bar((x + 1.3, .45, 0), (x + 2.1, .45, 0), .08, '#555')
    add(b, 'gse_carts')
def stairs():
    b = MB(); cab(b, 1.9, 3.5, 1, .55, 2.1, '#eceeec'); b.box((-3.6, .55, -1), (1.9, .95, 1), '#2f5f9e'); wheels(b, (-2.5, 2.6), .85); n = 16
    for k in range(n): x = -3.2 + k * .3; y = 1 + k * .19; b.box((x, y, -.8), (x + .34, y + .05, .8), '#b9bec1')
    for z in (-.85, .85): b.prism([(-3.3, .95), (-3, .95), (1.7, 3.95), (2.9, 3.95), (2.9, 4.1), (1.6, 4.1), (-3.3, 1.15)], z - .05, z + .05, '#e6e8e6'); b.tube([(-3.2, 2, z), (1.6, 5.05, z), (2.9, 5.05, z)], .035, GAL, 5); [b.tube([(-3.2 + k * .8, 1.1 + k * .5, z), (-3.2 + k * .8, 2 + k * .505, z)], .025, GAL, 4) for k in range(7)]
    b.box((1.5, 3.9, -.85), (2.95, 4.02, .85), '#b9bec1'); b.bar((1.2, .95, -.7), (1.2, 3.7, -.7), .16, '#777'); b.bar((1.2, .95, .7), (1.2, 3.7, .7), .16, '#777'); add(b, 'gse_stairs')
def belt():
    b = MB(); b.box((-2.4, .4, -.95), (2.2, .95, .95), '#e7e2d2'); wheels(b, (-1.6, 1.5), .8, .38, .24); b.box((-.6, .95, .3), (.3, 1.3, .9), '#2a2c2f'); b.prism([(-4.1, .75), (-4.1, 1.0), (3.9, 3.0), (3.9, 2.72)], -.5, .5, '#d2b13a'); b.prism([(-4.1, 1.01), (-4.1, 1.05), (3.9, 3.05), (3.9, 3.01)], -.42, .42, '#1d1e20'); b.bar((.8, .95, -.4), (1.4, 2.3, -.4), .1, '#666'); b.bar((.8, .95, .4), (1.4, 2.3, .4), .1, '#666'); add(b, 'gse_belt')
def fuel():
    b = MB(); cab(b, 3.6, 5.3, 1.2, .8, 2.75, '#f0f0ec'); b.box((-5.3, .7, -1.0), (3.6, .95, 1.0), '#3b3e42'); wheels(b, (-4.2, -3.1, 4.3), 1.02, .5, .3); b.tube([(-5.2, 2, 0), (-5.1, 2, 0), (3.1, 2, 0), (3.25, 2, 0)], [.8, 1.06, 1.06, .8], '#eceee9', 18); b.box((-3.9, 3.02, -.35), (1.9, 3.12, .35), '#8a8f92'); b.box((-5.1, 1.0, -1.25), (-3.2, 1.7, -1.05), '#c43b28'); b.box((-2.5, .7, 1.02), (0, 1.4, 1.22), '#c43b28'); add(b, 'gse_fuel')
def cater():
    b = MB(); cab(b, 2.6, 4.2, 1.15, .75, 2.5, '#f0f0ec'); b.box((-4, .7, -1), (2.6, .95, 1), '#3b3e42'); wheels(b, (-3, 3.3), .98, .48, .28); b.box((-4, 1.0, -1.2), (2.3, 3.4, 1.2), '#f2f3f1', top='#d9dbd9'); b.box((-3.9, 2.6, -1.21), (2.2, 2.9, 1.21), '#2c74a8'); b.box((2.3, 3.1, -1.1), (4.1, 3.2, 1.1), '#a9aeb1'); add(b, 'gse_cater')
def push():
    b = MB(); b.prism([(-3.3, .35), (3.3, .35), (3.3, 1.15), (.8, 1.3), (-3.3, 1.3)], -1.25, 1.25, '#e6c12f'); cab(b, -2.9, -1.3, .8, 1.3, 2.35, '#e6c12f', .15); wheels(b, (-2.1, 2.1), 1.1, .58, .36); add(b, 'gse_push')
def gpu():
    b = MB(); b.box((-1.5, .5, -.8), (1.5, 1.75, .8), '#dfe2e0', top='#c5c9c7'); b.box((-1.3, .8, .8), (-.2, 1.5, .82), '#383c40'); wheels(b, (-.9, .9), .7, .3, .2); b.bar((1.5, .5, 0), (2.5, .35, 0), .09, '#555'); add(b, 'gse_gpu')
def abus():                                                                   # (an apron bus: 13.8 m, 3 m wide, low, glass all round)
    b = MB(); b.box((-6.9, .28, -1.5), (6.9, 1.05, 1.5), '#2f6fa3'); b.box((-6.9, 2.5, -1.5), (6.9, 2.95, 1.5), '#eef0ef'); b.box((-6.85, 1.05, -1.46), (6.85, 2.5, 1.46), '#141b21', 'ap_gl'); [b.box((x - .06, 1.05, -1.49), (x + .06, 2.5, 1.49), '#eef0ef') for x in (-6.8, -4.6, -2.3, 0, 2.3, 4.6, 6.8)]; wheels(b, (-4.9, 4.9), 1.28, .46, .3); b.box((-3, 2.95, -.8), (1, 3.15, .8), '#dfe2e2'); [b.face([(6.91, .5, z + .3), (6.91, .5, z - .3), (6.91, .8, z - .3), (6.91, .8, z + .3)], '#f6f0df', 'ap_lit') for z in (-1, 1)]; add(b, 'gse_bus')
for f in (carts, stairs, belt, fuel, cater, push, gpu, abus): f()
def watch():                                                                 # (the field's guard post: four splayed legs, a cabin with sloped glass, as in the photograph)
    b = MB(); [b.bar((sx * 1.9, 0, sz * 1.9), (sx * 1.0, 5, sz * 1.0), .2, '#cfd2cf') for sx in (-1, 1) for sz in (-1, 1)]; [b.bar((sx * 1.55, 2, sz * 1.55), (sx * 1.3, 3.4, -sz * 1.3), .09, '#cfd2cf') for sx in (-1, 1) for sz in (-1, 1)]; b.box((-1.7, 5, -1.7), (1.7, 5.2, 1.7), '#a9ada9'); b.box((-1.3, 5.2, -1.3), (1.3, 6.2, 1.3), '#d6d8d3'); b.lathe([(1.3 * 1.414, 6.2), (1.5 * 1.414, 7.3)], '#1d2a30', 4, 'ap_gl', a0=pi / 4, a1=pi * 2.25); b.box((-1.9, 7.3, -1.9), (1.9, 7.45, 1.9), '#c9ccc7'); [b.bar((x, 5.2, z), (x, 6.2, z), .05, GAL) for x in (-1.65, 0, 1.65) for z in (-1.65, 1.65)]; [b.bar((-1.65, 6.2, z), (1.65, 6.2, z), .05, GAL) for z in (-1.65, 1.65)]; [b.box((-.2, .3 * k, 1.75 - k * .05), (.2, .3 * k + .04, 1.95 - k * .05), GAL) for k in range(1, 17)]; add(b, 'watch')
def booth(): b = MB(); b.box((-1.2, 0, -1), (1.2, .15, 1), '#b5b2a8'); b.box((-1.1, .15, -.9), (1.1, 1.1, .9), '#dfe0da'); b.box((-1.06, 1.1, -.86), (1.06, 2.15, .86), '#1b262c', 'ap_gl'); [b.box((x - .05, 1.1, z - .05), (x + .05, 2.2, z + .05), '#dfe0da') for x in (-1.05, 0, 1.05) for z in (-.85, .85)]; b.box((-1.5, 2.15, -1.3), (1.5, 2.4, 1.3), '#3f6f95'); add(b, 'booth')
def lift():
    b = MB(); b.box((-.2, 0, -.2), (.2, 1.05, .2), '#e2a21c'); [b.bar((.14 * (.3 + k * .55), .9 + .99 * (.3 + k * .55), 0), (.14 * (.3 + k * .55 + .55), .9 + .99 * (.3 + k * .55 + .55), 0), .09, '#d8352a' if k % 2 else '#f2f2ee') for k in range(7)]; add(b, 'lift')      # (its arm up: the way is open)
def shelter():
    b = MB(); [b.box((-.95, 0, z - .05), (-.85, 2.45, z + .05), '#5c6266') for z in (-2, 0, 2)]; b.box((-1.05, 2.42, -2.3), (.65, 2.55, 2.3), '#4a5054', top='#7b8185'); b.box((-.92, .25, -1.95), (-.89, 2.2, 1.95), '#9fb4bd', 'ap_gl'); b.box((-.8, .43, -1.5), (-.4, .5, 1.1), '#8a6a48'); [b.box((-.7, 0, z - .03), (-.5, .43, z + .03), '#5c6266') for z in (-1.2, .8)]; b.box((-.9, .2, 2.0), (.3, 2.1, 2.1), '#e9ebea'); b.box((-.8, .3, 2.1), (.2, 2, 2.11), '#f6f4e8', 'ap_lit'); b.tube([(.5, 0, -2.6), (.5, 2.9, -2.6)], .035, '#5c6266', 6); b.box((.46, 2.3, -2.95), (.54, 2.9, -2.25), '#e7c52e'); add(b, 'shelter')
def water(): b = MB(); b.tube([(0, 0, 0), (0, 21, 0)], [2.1, 1.9], '#c9c4b8', 16); b.lathe([(1.9, 20), (6.2, 24.5), (6.4, 25), (6.4, 30), (5.6, 30.8), (0, 31.6)], '#d5d0c4', 24); b.tube([(0, 31.5, 0), (0, 36, 0)], .05, GAL, 5); add(b, 'wtower')
def tank(): b = MB(); b.lathe([(1, 0), (1, 1.05), (.99, 1.06), (0, 1.16)], '#e4e5e0', 36); [b.lathe([(1.004, y), (1.012, y + .01), (1.004, y + .02)], '#cfd1cc', 36) for y in (.35, .7, 1.0)]; add(b, 'tank')      # (a unit: as wide as its radius says)
def silo(): b = MB(); b.lathe([(.4, .0), (1, .55), (1, 4.2), (.2, 4.7), (0, 4.72)], '#cfd3d4', 18, 'ap_met'); [b.bar((math.cos(a) * .95, 0, math.sin(a) * .95), (math.cos(a) * .95, .9, math.sin(a) * .95), .1, '#8b9195') for a in (0, 1.57, 3.14, 4.71)]; add(b, 'silo')
def sock():
    b = MB(); b.tube([(0, 0, 0), (0, 6, 0)], [.09, .06], '#e9e9e4', 7)
    for i in range(5): b.tube([(.1 + i * .7, 5.85 - i * .07, 0), (.1 + i * .7 + .7, 5.85 - (i + 1) * .07, 0)], [.45 - i * .055, .45 - (i + 1) * .055], '#e0551c' if i % 2 == 0 else '#f0f0ea', 12, 'ap', False)
    add(b, 'sock')
def loc():                                                                   # (the localizer's row of orange masts behind a runway's end)
    b = MB()
    for k in range(-10, 11): z = k * 1.7; b.box((-.5, 0, z - .03), (.5, .1, z + .03), '#aaa'); b.tube([(0, .1, z), (0, 2.1, z)], .03, '#d9531e', 5); b.box((-1.2, 2.05, z - .05), (1.3, 2.17, z + .05), '#d9531e')
    add(b, 'localizer')
def antenna():
    b = MB(); H = 36; w = lambda y: 1.5 * (1 - y / H) + .25
    for i in range(18):
        y0, y1 = i * 2, i * 2 + 2; a, c = w(y0), w(y1); Q = lambda r, y: [(r * math.cos(t), y, r * math.sin(t)) for t in (0, 2.094, 4.189)]; A, B = Q(a, y0), Q(c, y1); C = '#c8442f' if (i // 3) % 2 == 0 else '#e8e8e4'; [b.bar(A[k], B[k], .12, C) or b.bar(A[k], B[(k + 1) % 3], .06, C) or b.bar(B[k], B[(k + 1) % 3], .06, C) for k in range(3)]
    for y, a in ((28, 0), (30, 2), (33, 4), (34.5, 1)): b.tube([(math.cos(a) * .5, y, math.sin(a) * .5), (math.cos(a) * .9, y, math.sin(a) * .9)], .55, '#f0f0ec', 14)
    for a in (.3, 2.4, 4.5): b.box((.45, 31, -.16), (.62, 33, .16), '#e9ebea', rot=a)
    add(b, 'antenna', None)
def radar():                                                                 # (the field's surveillance radar: a lattice tower, the turning dish)
    b = MB(); H = 18
    for i in range(6): y0, y1 = i * 3, i * 3 + 3; Q = [(-2, -2), (2, -2), (2, 2), (-2, 2)]; [b.bar((Q[k][0], y0, Q[k][1]), (Q[k][0], y1, Q[k][1]), .22, '#cfd2cf') or b.bar((Q[k][0], y0, Q[k][1]), (Q[(k + 1) % 4][0], y1, Q[(k + 1) % 4][1]), .1, '#cfd2cf') or b.bar((Q[k][0], y1, Q[k][1]), (Q[(k + 1) % 4][0], y1, Q[(k + 1) % 4][1]), .12, '#cfd2cf') for k in range(4)]
    b.box((-2.8, H, -2.8), (2.8, H + .2, 2.8), '#b0b4b2'); b.tube([(0, H, 0), (0, H + 2, 0)], .5, '#d6d8d4', 12); n = 10
    for k in range(n): t0, t1 = -1 + 2 * k / n, -1 + 2 * (k + 1) / n; g = lambda t, y: (.9 * t * t + .12 * ((y - H - 3.4) ** 2) * .4 + .3, y, t * 3.4); q = [g(t0, H + 2), g(t1, H + 2), g(t1, H + 4.8), g(t0, H + 4.8)]; b.face(q, '#d96a2c'); b.face(q[::-1], '#d96a2c')
    b.tube([(0, H + 2.4, 0), (2.4, H + 2.6, 0)], .08, '#cfd2cf', 6); b.box((2.2, H + 2.5, -.5), (2.6, H + 2.9, .5), '#e8e8e4'); add(b, 'radar', None)
def canopy():                                                                # (a petrol station: a canopy of 22 x 12 m on four columns, four pumps, its kiosk; no brand)
    b = MB(); [b.box((x - .25, 0, z - .25), (x + .25, 5, z + .25), '#e4e6e4') for x in (-7, 7) for z in (-3, 3)]; b.box((-11, 5, -6), (11, 5.9, 6), '#f1f2f0', top='#c9cccb'); b.box((-11.04, 5.15, -6.04), (11.04, 5.5, 6.04), '#1f7a5c'); [b.face([(x - .5, 4.99, z - .5), (x + .5, 4.99, z - .5), (x + .5, 4.99, z + .5), (x - .5, 4.99, z + .5)], '#fffaf0', 'ap_lit') for x in (-8, -3, 3, 8) for z in (-4, 0, 4)]
    for x in (-7, 7):
        b.box((x - 2.6, 0, -.6), (x + 2.6, .15, .6), '#b5b2a8')
        for u in (-1.4, 1.4): b.box((x + u - .45, .15, -.3), (x + u + .45, 1.9, .3), '#f0f1ef'); b.box((x + u - .35, 1.15, -.31), (x + u + .35, 1.65, .31), '#1c262b', 'ap_gl'); b.box((x + u - .46, .5, -.31), (x + u + .46, .8, .31), '#1f7a5c'); [b.tube([(x + u + s * .46, 1.3, 0), (x + u + s * .6, .9, 0), (x + u + s * .5, .5, 0)], .03, '#111', 5) for s in (-1, 1)]
    b.box((-6, 0, 9), (6, 3.6, 15), '#e9ebe8', top='#bfc3c1'); b.box((-5.6, .3, 8.97), (5.6, 2.7, 9.0), '#1b262c', 'ap_gl'); b.box((-6.04, 2.9, 8.95), (6.04, 3.3, 15.04), '#1f7a5c'); b.box((-1, 0, 15), (.1, 2.2, 15.05), '#8d9498'); b.box((2, 1, 15), (4.4, 2, 15.6), '#c9cdcf'); b.box((-5.2, 3.6, 10.2), (-3.4, 4.5, 11.6), '#cfd3d4'); b.box((-6.1, 2.9, 8.9), (6.1, 3.5, 9.0), '#1f7a5c'); [b.box((x - .05, .3, 8.93), (x + .05, 2.7, 9), '#dfe1df') for x in np.linspace(-5.6, 5.6, 8)]; add(b, 'canopy')
def bill():                                                                   # (a roadside hoarding, 12 x 4 m on one mast, its pictures are the game's; lamps under it)
    b = MB(); b.tube([(-.35, -.5, 0), (-.35, 8.2, 0)], [.42, .36], '#8b9195', 12, 'ap_met'); b.box((-.35, 8, -6.1), (.0, 12.2, 6.1), '#c9cccd'); b.box((-.75, 7.5, -6.2), (.75, 7.62, 6.2), '#6f7679', 'ap_met')
    for z in (-4.5, -1.5, 1.5, 4.5): b.bar((0, 7.6, z), (1.5, 7.5, z), .05, '#6f7679', 'ap_met'); b.box((1.35, 7.42, z - .25), (1.6, 7.6, z + .25), '#e9ecec'); b.face([(1.36, 7.61, z - .22), (1.36, 7.61, z + .22), (1.58, 7.61, z + .22), (1.58, 7.61, z - .22)], '#fff3d8', 'ap_lit')
    add(b, 'bill')
def tuft():                                                                   # (dry grass and thistles of the roadsides)
    b = MB(); g = random.Random(5)
    for i in range(46): a = g.uniform(0, 6.28); r = .55 * g.random() ** .7; h = g.uniform(.35, .95); x, z = math.cos(a) * r, math.sin(a) * r; q = g.uniform(0, 6.28); w = g.uniform(.02, .05); lx, lz = x * (1 + h * .7) + g.uniform(-.12, .12), z * (1 + h * .7) + g.uniform(-.12, .12); c = g.choice(['#b9a468', '#c7b47c', '#a8955a', '#8f8f4c', '#d2c190']); b.face([(x - math.cos(q) * w, -.05, z - math.sin(q) * w), (x + math.cos(q) * w, -.05, z + math.sin(q) * w), (lx, h, lz)], c); b.face([(x + math.cos(q) * w, -.05, z + math.sin(q) * w), (x - math.cos(q) * w, -.05, z - math.sin(q) * w), (lx, h, lz)], c)
    add(b, 'tuft')
for f in (watch, booth, lift, shelter, water, tank, silo, sock, loc, antenna, radar, canopy, bill, tuft): f()
def car(n, L, H, hood, cabin, rear, w=.88):                                       # (a light car for the car parks, some 180 triangles: body by a side outline, glass, wheels)
    b = MB(); h = L / 2; by = .32; bl = .86 if H < 1.55 else .98; low = [(-h, by + .1), (-h + .12, by), (h - .1, by), (h, by + .12), (h - .02, bl - .22), (h - .25, bl - .1), (hood, bl), (rear, bl + .02), (-h + .05, bl - .04)]
    b.prism(low, -w, w, '#ffffff', 'ap_body'); R = [(hood, bl), (cabin[1], H), (cabin[0], H), (rear, bl + .02)]; wi, wt = w - .03, w - .2; P = lambda q, z: (q[0], q[1], z)
    for z0, z1, s in ((wi, wt, 1), (-wi, -wt, -1)): q = [P(R[0], z0), P(R[1], z1), P(R[2], z1), P(R[3], z0)]; b.face(q if s < 0 else q[::-1], '#10161a', 'ap_gl')
    b.face([P(R[0], wi), P(R[0], -wi), P(R[1], -wt), P(R[1], wt)], '#141b20', 'ap_gl'); b.face([P(R[2], wt), P(R[2], -wt), P(R[3], -wi), P(R[3], wi)], '#141b20', 'ap_gl'); b.face([(R[1][0], H + .005, wt), (R[1][0], H + .005, -wt), (R[2][0], H + .005, -wt), (R[2][0], H + .005, wt)], '#ffffff', 'ap_body')
    for z in (-1, 1): b.bar((cabin[0] * .35 + cabin[1] * .65 - .25, bl, z * (wi + .01)), (cabin[0] * .35 + cabin[1] * .65 - .2, H, z * (wt + .01)), .09, '#15181a')
    for x in (-L * .31, L * .31): [b.tube([(x, .31, z * (w - .2)), (x, .31, z * (w + .015))], .315, '#17181a', 10) or b.tube([(x, .31, z * (w - .1)), (x, .31, z * (w + .025))], .2, '#a9aeb3', 8) for z in (-1, 1)]
    for z in (-1, 1): b.face([(h - .005, by + .28, z * .5 + .17), (h - .005, by + .28, z * .5 - .17), (h - .03, by + .42, z * .5 - .17), (h - .03, by + .42, z * .5 + .17)], '#e9edf0'); b.face([(-h - .005, by + .3, z * .6 - .14), (-h - .005, by + .3, z * .6 + .14), (-h + .03, by + .5, z * .6 + .14), (-h + .03, by + .5, z * .6 - .14)], '#8e1713')
    b.face([(-h - .012, by + .2, -.26), (-h - .012, by + .2, .26), (-h - .012, by + .31, .26), (-h - .012, by + .31, -.26)], '#e5bf1d'); add(b, n, 30)
car('pcar0', 4.05, 1.47, .95, (-1.35, .2), -1.9); car('pcar1', 4.6, 1.44, 1.05, (-.95, .25), -1.6); car('pcar2', 4.5, 1.68, 1.15, (-1.75, .35), -2.1, .92)
def taxi():                                                                   # (the second car in white with the roof's yellow light)
    car('taxi', 4.6, 1.46, 1.05, (-.95, .25), -1.6); o = OB.pop(); b = MB(); b.box((-.62, 1.45, -.24), (-.4, 1.6, .24), '#e9b91c', 'ap_lit'); q = b.ob('taxi_light', M, 30); bpy.ops.object.select_all(action='DESELECT'); q.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o.name = 'taxi'; OB.append(o)
taxi()
# ---- the trees: a trunk and limbs of tubes, twigs on cards. The twigs are drawn here, leaf by leaf
rg = random.Random(5); S = 512
def blur(a, r):
    for ax in (0, 1): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='edge').astype(np.float64), ax); n = 2 * r + 1; a = (np.take(c, range(n, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - n), ax)) / n
    return a
def leafpic(kind):
    im = Image.new('RGBA', (S, S)); D = ImageDraw.Draw(im); P = []
    def grow(x, y, a, L, w, lev):
        for i in range(12):
            a += rg.uniform(-.1, .1); x2, y2 = x + math.sin(a) * L / 12, y - math.cos(a) * L / 12; D.line([x, y, x2, y2], fill=(96, 82, 62, 255), width=max(1, int(w * (1 - i / 16)))); x, y = x2, y2; P.append((x, y, a))
            if lev < 2 and i > 1 and i % 2 == 0: grow(x, y, a + (1 if i % 4 else -1) * rg.uniform(.5, 1.1), L * rg.uniform(.35, .55) * (1 - i * .03), w * .5, lev + 1)
    grow(S / 2, S * .98, 0, S * .74, 6, 0); rg.shuffle(P); pal = dict(euc=[(92, 110, 74), (112, 128, 88), (74, 92, 62), (134, 142, 104)], oli=[(112, 124, 92), (134, 144, 116), (86, 100, 70), (158, 166, 142)], cit=[(38, 74, 26), (52, 92, 34), (30, 60, 22), (76, 112, 44)], pin=[(62, 84, 44), (76, 98, 52), (48, 70, 36)], cyp=[(40, 62, 36), (52, 74, 42), (32, 52, 30)])[kind]
    dens = dict(euc=520, oli=900, cit=620, pin=1100, cyp=1500)[kind]
    for k in range(dens):
        x, y, a = P[k % len(P)]; x += rg.gauss(0, 9); y += rg.gauss(0, 9)
        if math.hypot(x - S / 2, (y - S * .47)) > S * .47: continue
        c = pal[rg.randrange(len(pal))]; sh = rg.uniform(.95, 1.6) * (.7 + .3 * k / dens); c = tuple(int(min(255, v * sh)) for v in c)
        if kind == 'pin':
            for _ in range(5): b_ = a + rg.uniform(-1, 1); l = rg.uniform(20, 38); D.line([x, y, x + math.sin(b_) * l, y - math.cos(b_) * l], fill=c + (255,), width=2)
            continue
        l, w, hang = dict(euc=(rg.uniform(30, 52), rg.uniform(5, 8), 1), oli=(rg.uniform(17, 27), rg.uniform(4, 6), 0), cit=(rg.uniform(26, 40), rg.uniform(13, 19), 0), cyp=(rg.uniform(10, 20), rg.uniform(5, 8), 0))[kind]; b_ = a + rg.uniform(-1.3, 1.3) if not hang else math.pi + rg.uniform(-.7, .7); u, v = math.sin(b_), -math.cos(b_); D.polygon([(x, y), (x + u * l * .45 - v * w / 2, y + v * l * .45 + u * w / 2), (x + u * l, y + v * l), (x + u * l * .45 + v * w / 2, y + v * l * .45 - u * w / 2)], fill=c + (255,)); D.line([x, y, x + u * l * .9, y + v * l * .9], fill=tuple(min(255, int(q * 1.18)) for q in c) + (255,), width=1)
    if kind == 'cit':
        for k in range(4): x, y, _ = P[k * 7 % len(P)]; r = 15; D.ellipse([x - r, y - r, x + r, y + r], fill=(222, 120, 24, 255)); D.ellipse([x - r * .6, y - r * .7, x + r * .1, y], fill=(240, 152, 52, 255))
    return im
A = Image.new('RGBA', (S * 4, S * 2)); K = ['euc', 'oli', 'cit', 'pin', 'cyp']
for i, k in enumerate(K): A.paste(leafpic(k), (i % 4 * S, i // 4 * S))
def barkpic(c, pale):
    n = np.random.default_rng(3); a = np.ones((S, S)) * .5
    for o in range(5): q = Image.fromarray((n.random((2 ** (o + 2), 2 ** (o + 4))) * 255).astype(np.uint8)).resize((S, S), 3); a += (np.asarray(q) / 255. - .5) / (1.3 ** o)
    a = (a - a.min()) / np.ptp(a); v = (.55 + .6 * a)[..., None] * np.array(c); v = np.where((a[..., None] > .62) & (pale is not None), np.array(pale or c) * (.8 + .3 * a[..., None]), v); return Image.fromarray(np.dstack([v.clip(0, 255), np.full((S, S), 255)]).astype(np.uint8))
A.paste(barkpic((158, 138, 112), (206, 196, 176)), (S, S)); A.paste(barkpic((112, 92, 72), None), (2 * S, S)); a = np.asarray(A).astype(np.float32); al = a[..., 3:] / 255.; num = a[..., :3] * al; den = al.copy()
for r in (3, 9, 25):
    bl = lambda q: blur(q, r)
    B_ = np.stack([bl(num[..., i].astype(np.float32)) for i in range(3)], -1); W_ = bl(den[..., 0].astype(np.float32))[..., None]; num = np.where(den > .02, num, B_); den = np.where(den > .02, den, W_)
rgb = np.where(den > .004, num / np.maximum(den, .004), 70); A = np.concatenate([rgb.clip(0, 255), a[..., 3:]], -1).astype(np.uint8); M['ap_tree'] = mat('ap_tree', .8, 0, True, image('treeatlas', A))
def cell(i, u, v): x, y = i % 4, i // 4; return ((x + .01 + .98 * u) / 4, 1 - (y + 1 - (.01 + .98 * v)) / 2)
def treeob(n, ic, ib, H, trunk, blobs, cards, size, hang, seed, lean=.4):       # (trunk: (radius, height to the fork); blobs: (centre, radii) that the crown fills)
    g = random.Random(seed); b = MB(); r, hf = trunk; top = np.array((g.uniform(-lean, lean), hf, g.uniform(-lean, lean)))
    def limb(P, R, k=6):
        P = [np.array(p, float) for p in P]; s = 0; rows = []
        for i, p in enumerate(P): d = P[min(i + 1, len(P) - 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d); u = np.cross(d, (0, 0, 1)); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u); s += np.linalg.norm(p - P[i - 1]) if i else 0; rows.append(([p + (u * math.cos(2 * pi * q / k) + w * math.sin(2 * pi * q / k)) * R[i] for q in range(k)], s))
        for (A_, s0), (B_, s1) in zip(rows, rows[1:]):
            v0 = (s0 / 2.2) % 1; v1 = min(1, v0 + (s1 - s0) / 2.2)
            for q in range(k): z = (A_[q][1] + 1) / (H * .6); c = np.ones(3) * min(1, .5 + .5 * z) * (1 if A_[q][1] < hf else .8); b.face([A_[q], A_[(q + 1) % k], B_[(q + 1) % k], B_[q]], c, 'ap_tree', [cell(ib, q / k, v0), cell(ib, (q + 1) / k, v0), cell(ib, (q + 1) / k, v1), cell(ib, q / k, v1)])
    limb([(0, -.3, 0), (top[0] * .3, hf * .4, top[2] * .3), top], [r * 1.35, r, r * .8], 8)
    for c, q in blobs: c = np.array(c); limb([top, (top + c) / 2 + np.array((g.uniform(-.3, .3), .2, g.uniform(-.3, .3))), c + np.array((0, q[1] * .4, 0))], [r * .6, r * .38, r * .1], 5)
    vol = [q[0] * q[1] * q[2] for _, q in blobs]; cen = np.mean([c for c, _ in blobs], 0); lo = min(c[1] - q[1] for c, q in blobs)
    for k in range(cards):
        c, q = g.choices(blobs, vol)[0]; d = np.array([g.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d); t = g.uniform(.45, 1) ** .5; p = np.array(c) + d * np.array(q) * t; u = d * .7 + np.array((0, .35 - hang, 0)) + np.array([g.gauss(0, .5) for _ in range(3)]); u /= np.linalg.norm(u); nr = d + np.array([g.gauss(0, .5) for _ in range(3)]); nr -= u * (nr @ u); nr /= np.linalg.norm(nr); sd = np.cross(u, nr); s = size * g.uniform(.75, 1.25); o = p - u * s * .45; f = .42 + .58 * min(1, max(0, t - .35) / .6); f *= .72 + .28 * min(1, (p[1] - lo) / (H - lo) * 1.5); V = [o - sd * s / 2, o + sd * s / 2, o + sd * s / 2 + u * s - nr * s * .12, o - sd * s / 2 + u * s - nr * s * .12]; fl = g.random() < .5; b.face(V, np.ones(3) * f, 'ap_tree', [cell(ic, x if not fl else 1 - x, y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])
    o = b.ob(n, M, None); me = o.data; C = np.array((cen[0], -cen[2], cen[1] - 1)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); N_ = [None] * len(me.loops)
    for p_ in me.polygons:
        leafy = p_.loop_total == 4 and me.uv_layers[0].data[p_.loop_start].uv.y * 2 % 1 >= 0 and p_.area > size * size * .3
        for li in p_.loop_indices: co = np.array(me.vertices[me.loops[li].vertex_index].co); e = co - C if leafy else np.array(p_.normal); N_[li] = tuple(e / (np.linalg.norm(e) + 1e-9))
    me.normals_split_custom_set(N_); OB.append(o); return o
TR = [treeob('euc', 0, 5, 15, (.34, 5), [((1.2, 9, .4), (2.4, 2.6, 2.3)), ((-1.5, 10.5, -.6), (2.2, 2.8, 2.2)), ((.3, 12.8, .5), (2.2, 2.2, 2.1)), ((.2, 8, -1.8), (1.8, 1.8, 1.7))], 230, 2.0, .9, 3), treeob('oli', 1, 6, 5, (.3, 1.5), [((.8, 3.2, .3), (1.7, 1.4, 1.6)), ((-.9, 3.4, -.4), (1.7, 1.4, 1.6))], 150, 1.2, .1, 8, .25), treeob('cit', 2, 6, 3.4, (.1, .7), [((0, 1.9, 0), (1.55, 1.45, 1.55))], 84, 1.1, .1, 4, .08), treeob('pin', 3, 6, 11, (.24, 5), [((.7, 7.4, .3), (2.5, 1.5, 2.3)), ((-.9, 8.7, -.4), (2.3, 1.5, 2.2)), ((.1, 10, .1), (1.7, 1.2, 1.7))], 190, 1.6, 0, 12, .5), treeob('cyp', 4, 6, 11, (.14, .6), [((0, 2.6, 0), (.85, 2.3, .85)), ((0, 5.2, 0), (.8, 2.8, .8)), ((0, 8, 0), (.55, 2.8, .55))], 130, 1.35, -.9, 6, .05)]
treeob('bush', 2, 6, 1.5, (.05, .25), [((.2, .75, .1), (.95, .65, .9)), ((-.4, .6, -.3), (.7, .5, .7))], 34, .85, .05, 11, .05)
import field                                                                # (the vehicles and the shelter: airport/field.py)
for n, f in field.ALL.items():
    o = next(o for o in OB if o.name == n); OB.remove(o); bpy.data.objects.remove(o); o = f().ob(n, M, 42); o.name = n; OB.append(o); o.data.calc_loop_triangles(); print('[field]', n, len(o.data.loop_triangles))
export(OUT + 'kit.glb', OB)
if KIT: sys.exit(0)
for o in OB: print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), end='; ')
print(os.path.getsize(OUT + 'kit.glb') // 1024, 'KB')
# ---- pictures of the trees for afar: 5 x 2 cells of 256 px (fic, jac, pla, euc, pin / cyp, oli, cit, palm, -), front, no light but the sky's
def pictures():
    for o in OB: o.hide_render = True
    far = {}
    for f, N_ in (('tlvtrees.glb', ['Ficus', 'Jacaranda', 'Plane']), ('streetbits.glb', ['Palm1'])):
        bpy.ops.import_scene.gltf(filepath=HERE + '/../city/assets/' + f)
        for o in list(bpy.context.selected_objects): (far.__setitem__(o.name, o) if o.name in N_ else None); o.hide_render = True
    L = [far['Ficus'], far['Jacaranda'], far['Plane'], TR[0], TR[3], TR[4], TR[1], TR[2], far['Palm1']]; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 256; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.
    cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); cam.data.type = 'ORTHO'; sc.collection.objects.link(cam); sc.camera = cam; im = Image.new('RGBA', (1280, 512)); size = []
    for i, o in enumerate(L):
        for q in [o] + list(o.children_recursive): q.hide_render = False
        V = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]); h = V[:, 2].max(); r = np.abs(V[:, :2]).max(); s = max(h, 2 * r) * 1.02; size.append(round(float(s), 2)); cam.data.ortho_scale = s; cam.location = (0, -60, s / 2); cam.rotation_euler = (pi / 2, 0, 0); sc.render.filepath = '/tmp/_t.png'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; bpy.ops.render.render(write_still=True); im.paste(Image.open('/tmp/_t.png'), (i % 5 * 256, i // 5 * 256))
        for q in [o] + list(o.children_recursive): q.hide_render = True
    a = np.asarray(im).astype(np.float32); al = a[..., 3:] / 255; f = (a[..., :3] * al); d = al.copy()                      # (the colour carried on outside the leaves)
    for r in (2, 6, 18): bl = lambda q: blur(q, r); B_ = np.stack([bl(f[..., k]) for k in range(3)], -1); W_ = bl(d[..., 0])[..., None]; f = np.where(d > .05, f, B_); d = np.where(d > .05, d, W_)
    Image.fromarray(np.concatenate([np.where(d > .004, f / np.maximum(d, .004), 60).clip(0, 255), a[..., 3:]], -1).astype(np.uint8)).save(OUT + 'trees.png', optimize=True); print('sizes', size, os.path.getsize(OUT + 'trees.png') // 1024, 'KB')
    if RD: bg = Image.new('RGBA', im.size, '#9ab'); bg.alpha_composite(im); bg.convert('RGB').save(RD + '/trees.jpg')
def sheet():
    sc = bpy.context.scene
    for o in bpy.data.objects: o.hide_render = True
    S_ = [o for o in OB]; x = 0; row = 0
    for o in S_:
        V = np.array([v.co[:] for v in o.data.vertices]); w = np.ptp(V[:, 0]) + 2
        if x + w > 90: x = 0; row += 1
        o.location = (x - V[:, 0].min(), 16 * row, 0); x += w; o.hide_render = False
    sun = bpy.data.objects.new('S', bpy.data.lights.new('S', 'SUN')); sun.data.energy = 3.5; sun.rotation_euler = (.8, 0, .6); sc.collection.objects.link(sun); sc.world.node_tree.nodes['Background'].inputs[1].default_value = .6; bpy.ops.mesh.primitive_plane_add(size=400, location=(40, 20, -.35)); sc.render.film_transparent = False; cam = sc.camera; cam.data.type = 'PERSP'; cam.data.lens = 34; cam.location = (44, -52, 34); cam.rotation_euler = (math.radians(62), 0, 0); sc.render.resolution_x, sc.render.resolution_y = 1700, 950; sc.cycles.samples = 16; sc.render.image_settings.file_format = 'JPEG'; sc.render.filepath = RD + '/kit.jpg'; bpy.ops.render.render(write_still=True)
pictures()
if RD: sheet()
