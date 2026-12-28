# Sunset Bay: the prints feet leave in the beach's sand. A sole is pressed into a finely divided sheet of sand, which is
# modelled as it gives: in dry sand the walls slump and a loose lip is pushed up round the edge and behind the toes; in
# wet sand they stand steep and the sole's tread is left in the bottom. Two shapes of each. Cycles bakes the relief to one picture:
# red, green the surface's slope (across, along the foot), blue the shade in the hollow.
#   tools/test/bvenv/bin/python blender/make_footprints.py [--renders DIR]
# Writes city/assets/beach/steps.jpg (4 across: dry, dry, wet, wet; a patch 0.24 x 0.44 m, the toes up)
import bpy, sys, os, numpy as np
from PIL import Image
W, L = .24, .44; NX, NY = 240, 440; PX, PY = 256, 512
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets', 'beach', 'steps.jpg')
rd = sys.argv[sys.argv.index('--renders') + 1] if '--renders' in sys.argv else None

def noise(rng, step):
    """smooth noise over the patch, one value every `step` metres"""
    gx, gy = int(W / step) + 3, int(L / step) + 3; g = rng.random((gy, gx)) * 2 - 1
    x = np.linspace(0, W / step, NX + 1); y = np.linspace(0, L / step, NY + 1); i = x.astype(int); j = y.astype(int); f = x - i; h = y - j; f = f * f * (3 - 2 * f); h = (h * h * (3 - 2 * h))[:, None]
    return (g[np.ix_(j, i)] * (1 - f) + g[np.ix_(j, i + 1)] * f) * (1 - h) + (g[np.ix_(j + 1, i)] * (1 - f) + g[np.ix_(j + 1, i + 1)] * f) * h

def sheet(wet, seed):
    rng = np.random.default_rng(seed); x = np.linspace(-W / 2, W / 2, NX + 1)[None, :]; y = np.linspace(-L / 2, L / 2, NY + 1)[:, None]
    # the sole: its middle line and half width along the foot (t 0 the heel, 1 the toe), a right foot's
    t = (y + .145) / .29; T = np.array([0, .04, .12, .25, .42, .55, .68, .80, .90, .96, 1.0])
    s = np.linspace(0, 1, 801); K = np.exp(-(np.linspace(-3, 3, 61)) ** 2 / 2); K /= K.sum(); sm = lambda v: np.convolve(np.pad(v, 30, mode='edge'), K, 'valid')
    H = sm(np.interp(s, T, [.012, .024, .032, .034, .029, .036, .046, .0465, .037, .026, .012])) * np.minimum(1, np.minimum(s, 1 - s) / .05) ** .5; M = sm(np.interp(s, T, [.002, .002, .001, 0, .004, .006, .003, -.002, -.007, -.009, -.010]))
    hw = np.interp(t, s, H); mid = np.interp(t, s, M)
    k = .012 if not wet else .003; warp = noise(rng, .02) * (.0045 if not wet else .0012) + noise(rng, .007) * (.0022 if not wet else .0005)
    # (how far outside the sole's edge a point is, found from the outline itself)
    ox = np.concatenate([M + q * H for q in (1, -1)]); oy = np.concatenate([s, s]) * .29 - .145
    X, Y = np.meshgrid(x[0], y[:, 0]); d = np.full(X.shape, 9.0)
    for a, b in zip(ox, oy): np.minimum(d, (X - a) ** 2 + (Y - b) ** 2, out=d)
    d = np.sqrt(d); d = np.where((np.abs(X - mid) < hw) & (t > 0) & (t < 1), -d, d) + warp
    deep = np.interp(t, [0, .12, .4, .5, .72, .9, 1.0], [.95, 1.0, .62, .60, 1.0, 1.05, .85]) * (.021 if not wet else .011); slope = .017 if not wet else .0045
    e = np.clip((slope * .35 - d) / slope, 0, 1); z = -deep * e * e * (3 - 2 * e)
    # the lip pushed up round it, more behind the toes' push and on the outside
    lip = np.exp(-((d - slope * .75) / (.013 if not wet else .005)) ** 2) * (d > -slope); z += lip * (.0055 if not wet else .0020) * (1 + .55 * noise(rng, .035)) * (1 + .5 * np.exp(-((t - 1.03) / .10) ** 2))
    if not wet:
        # (the ball digs in and throws a ridge back across the hollow; crumbs of sand fall in)
        z += .0050 * np.exp(-((t - .56 - .5 * X) / .055) ** 2) * (d < 0) * np.clip(-d / .015, 0, 1)
        z += noise(rng, .010) * .0011 + noise(rng, .004) * .0007
        for _ in range(130):
            a, b, r = rng.uniform(-.09, .09), rng.uniform(-.19, .19), rng.uniform(.0015, .0045); q = (X - a) ** 2 + (Y - b) ** 2; z += r * .55 * np.exp(-q / (r * r)) * np.exp(-(np.abs(d) / .03) ** 2)
    else:
        # (the tread: bars across the ball and heel in a shallow chevron, a groove round the rim, a plain arch)
        v = np.abs(((Y + .55 * np.abs(X - mid)) / .0125) % 1 - .5) * 2; bar = np.clip((v - .38) * 5, 0, 1); on = (d < -.007) * (np.clip((np.abs(t - .45) - .10) * 25, 0, 1)); z += .0032 * (1 - bar) * on
        z += .0022 * np.exp(-((d + .0055) / .0014) ** 2) + noise(rng, .012) * .0006 + noise(rng, .004) * .0003
    # (the sand round it is the beach's own: the loose grains only close to the print; flat at the patch's edge)
    z *= np.exp(-np.clip(d - .012, 0, None) / (.016 if not wet else .010))
    m = np.minimum(np.minimum(X + W / 2, W / 2 - X), np.minimum(Y + L / 2, L / 2 - Y)) / .022; m = np.clip(m, 0, 1); return X, Y, z * m * m * (3 - 2 * m)

sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48
out = np.zeros((PY, PX * 4, 3), np.float32)
for n, (wet, seed) in enumerate([(0, 3), (0, 11), (1, 5), (1, 17)]):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    X, Y, Z = sheet(wet, seed); V = np.stack([X, Y, Z], -1).reshape(-1, 3); a = (np.arange(NY)[:, None] * (NX + 1) + np.arange(NX)).ravel(); F = np.stack([a, a + 1, a + NX + 2, a + NX + 1], 1)
    me = bpy.data.meshes.new('sand'); me.from_pydata(V.tolist(), [], F.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(F)); hi = bpy.data.objects.new('sand', me); sc.collection.objects.link(hi)
    h = .04; lm = bpy.data.meshes.new('low'); lm.from_pydata([(-W / 2, -L / 2, 0), (W / 2, -L / 2, 0), (W / 2, L / 2, 0), (-W / 2, L / 2, 0)], [], [(0, 1, 2, 3)]); uv = lm.uv_layers.new(); [setattr(uv.data[i], 'uv', c) for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)])]
    lo = bpy.data.objects.new('low', lm); sc.collection.objects.link(lo); mt = bpy.data.materials.new('m'); mt.use_nodes = True; lm.materials.append(mt); me.materials.append(bpy.data.materials.new('s'))
    im = bpy.data.images.new('b', PX, PY, float_buffer=True, is_data=True); nd = mt.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; mt.node_tree.nodes.active = nd
    for o in sc.objects: o.select_set(True)
    bpy.context.view_layer.objects.active = lo; G = {}
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = .10
    for ty in ('NORMAL', 'AO'):
        bpy.ops.object.bake(type=ty, use_selected_to_active=True, cage_extrusion=h, max_ray_distance=.12, margin=0); p = np.empty(PX * PY * 4, np.float32); im.pixels.foreach_get(p); G[ty] = p.reshape(PY, PX, 4)[::-1, :, :3]
    c = np.stack([G['NORMAL'][..., 0], G['NORMAL'][..., 1], G['AO'][..., 0]], -1); print('print', n, 'normal', c[..., :2].min(), c[..., :2].max(), 'shade', c[..., 2].min(), c[..., 2].max(), 'edge', c[0, 0])
    out[:, n * PX:(n + 1) * PX] = c
im = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)); im.save(R, quality=90, optimize=True, subsampling=0); print(R, os.path.getsize(R) // 1024, 'KB')
if rd:
    n = np.stack([out[..., 0] * 2 - 1, out[..., 1] * 2 - 1], -1); z = np.sqrt(np.clip(1 - (n ** 2).sum(-1), 0, 1)); l = np.array([-.62, .45, .64]); s = np.clip(n[..., 0] * l[0] + n[..., 1] * l[1] + z * l[2], 0, None) * .8 + .35 * out[..., 2]
    Image.fromarray((np.clip(s[..., None] * np.array([.86, .76, .60]), 0, 1) ** (1 / 1.6) * 235).astype(np.uint8)).save(os.path.join(rd, 'steps.png'))
