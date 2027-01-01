"""The four guns (city/assets/guns/<name>.glb): a pistol, a rifle, a pump shotgun and a submachine gun, each built one to one from
photographs of a real type (no maker's names or marks on them). blender/guns/kit.py holds the tools, blender/guns/<name>.py each gun.
Run: tools/test/bvenv/bin/python blender/make_guns.py pistol [--clay] [--renders DIR] [--ref PHOTO] [--nobake] [--size 2048]
Parts: body, barrel, slide|bolt|pump, sights, trigger, mag, and 'far', one light mesh. In the file: metres, the muzzle along +x, up +y."""
import sys, os, json, importlib, time
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, 'guns'))
import kit, bpy
from mathutils import Vector
A = sys.argv[1:]; name = A[0]; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d
t0 = time.time(); kit.reset(); mod = importlib.import_module(name); parts, meta = mod.build(); obs = [kit.finish(o, n) for n, o in parts]
L = [min((o.matrix_world @ v.co)[i] for o in obs for v in o.data.vertices) for i in range(3)]; U = [max((o.matrix_world @ v.co)[i] for o in obs for v in o.data.vertices) for i in range(3)]
print(name, 'mm', [round(b - a, 1) for a, b in zip(L, U)], 'tris', {o.name: kit.tri_count(o) for o in obs}, 'sum', sum(map(kit.tri_count, obs)), '%.0fs' % (time.time() - t0), flush=True)
R = opt('--renders'); baked = False


def pictures(tag):
    os.makedirs(R, exist_ok=True); V = mod.V; d = V.d; W = 1400; k = W / 1400; ow = 1400 / V.S
    Hh = int(opt('--h', '940')); cx = V.x(700); cz = V.z(Hh / 2)
    views = dict(side=(ow, W, Hh, (cx, -3000 * d, cz), (cx, 0, cz)), other=(ow, W, Hh, (cx, 3000 * d, cz), (cx, 0, cz)))
    c = [(a + b) / 2 for a, b in zip(L, U)]; s = U[2] - L[2]; sp = max(U[0] - L[0], s)
    views['front'] = (s * 1.15, 620, 620, (c[0] + 3000, 0, c[2]), (c[0], 0, c[2])); views['top'] = ((U[0] - L[0]) * 1.06, W, 400, (c[0], 0, c[2] + 3000), (c[0], 0, c[2]))
    a = sp * 2.0; views['three'] = (0, 1400, 900, (c[0] + a * .75, a * .95 * -d, c[2] + a * .42), tuple(c)); views['rear'] = (0, 1400, 900, (c[0] - a * .8, a * .9 * -d, c[2] + a * .5), tuple(c))
    for n in opt('--views', 'side,front,top,three').split(','):
        o, w, h, cam, look = views[n]; kit.studio(o, w, h, cam, look, samples=int(opt('--spp', '16'))); kit.shot('%s/%s_%s_%s.png' % (R, name, tag, n))


if '--nobake' in A or '--clay' in A:
    if R: pictures('raw')
else:
    size = int(opt('--size', '2048')); kit.unwrap(obs, size, {}); kit.bake(obs, 'gun_' + name, size, aux=size // 2); print('baked %.0fs' % (time.time() - t0), flush=True)
    if R: pictures('baked')
    far = kit.low(obs, 'far', int(opt('--far', '900'))); print('far', kit.tri_count(far)); out = os.path.join(H, '..', 'city', 'assets', 'guns'); os.makedirs(out, exist_ok=True)
    g = lambda p: [round(p[0] / 1000, 5), round(p[2] / 1000, 5), round(-p[1] / 1000, 5)]      # (to the file's axes)
    obs[0]['gun'] = json.dumps({k: (g(v) if isinstance(v, tuple) and k != 'magdir' else [v[0], v[2], -v[1]] if isinstance(v, tuple) else v / 1000 if isinstance(v, (int, float)) else v) for k, v in meta.items()})
    kit.export(obs + [far], os.path.join(out, name + '.glb')); print('size', os.path.getsize(os.path.join(out, name + '.glb')), '%.0fs' % (time.time() - t0))
