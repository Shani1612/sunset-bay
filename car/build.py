"""Builds the car.   python car/build.py [system ...]     (what changed since last time, and the systems named; 'all': everything)
Each system (car/<system>.py) is built on its own, several at a time, and kept in car/.cache; then all of them are
written to city/assets/car/car_parts.glb, one node a part, with its parent, pivot and motion in the node's extras."""
import sys, os, json, struct, pickle, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from spec import C as SP, CAR, HATCH
SYSTEMS = ['chassis', 'suspension', 'wheels', 'brakes', 'engine', 'drivetrain', 'exhaust', 'body', 'doors.F', 'doors.R', 'doors.S', 'glass', 'interior.D', 'interior.S', 'interior.L', 'interior.C', 'lights']
BODY = ('body', 'doors', 'glass', 'interior', 'lights')                   # built where they stand
if not HATCH:                                           # the other cars: the same systems set in place by fit.py, and those built in the car's own frame
    own = ['coach.' + k for k in ('door_F', 'door_R', 'frames', 'lamps', 'shell', 'glass')] + (['truck'] if SP['frame'] == 'ladder' else ['rear'] if SP['rear'] != 'beam' else []) + (['drive'] if SP['engine']['lay'] == 'long' else [])
    SYSTEMS = ['chassis', 'suspension', 'wheels', 'brakes', 'engine'] + (['drivetrain'] if SP['engine']['lay'] == 'cross' else []) + (['exhaust'] if SP['frame'] != 'ladder' else []) + ['interior.F']; SYSTEMS = own[:2] + ['cabin', 'interior.D'] + own[2:] + SYSTEMS; BODY = ('coach', 'cabin', 'truck', 'rear', 'drive')
CACHE = os.path.join(HERE, '.cache', *([] if HATCH else [CAR])); FILE = 'car_parts.glb' if HATCH else CAR + '_parts.glb'; OUT = os.path.join(HERE, '..', 'city', 'assets', 'car'); RAW = os.path.join(CACHE, 'parts.glb')          # (the full file; the one in city/assets is the same, packed)


def key(s):
    import hashlib; m = s.split('.')[0]
    if m in ('coach', 'cabin'):                             # only what this part of coach.py is made with
        q = open(os.path.join(HERE, 'coach.py')).read().split('# -------'); q = [z for z in q if z.strip('- ').strip()]; w = s.partition('.')[2]; w = 'doors' if w.startswith(('door', 'frames')) or m == 'cabin' else w
        named = lambda z: z.strip('- ').split('\n')[0]; own = {'shell': 'the shell', 'doors': 'doors', 'glass': 'glass', 'lamps': 'lamps'}; h = ''.join(z for z in q if named(z) not in own.values() or named(z) == own[w]).encode()
        return hashlib.md5(h + b''.join(open(os.path.join(HERE, f), 'rb').read().split(b'\n# the front' if f.endswith('lines.py') and w != 'shell' else b'\0\0')[0] for f in ('kit.py', 'surf.py', 'hull.py', CAR + '/spec.py', CAR + '/lines.py') + (('lamps.py', 'coach_lamp.py', CAR + '/lamp.py') if w == 'lamps' else ()) + (('cabin.py', 'interior.py') if m == 'cabin' else ()) + (('face.py', CAR + '/face.py') if w == 'shell' else ()))).hexdigest()
    if not HATCH: h = [os.path.join(HERE, CAR, 'spec.py')] + ([os.path.join(HERE, CAR, 'blueprint_lines.json'), os.path.join(HERE, 'coach.py')] if m in ('coach', 'cabin') else []); return hashlib.md5(b''.join(open(q, 'rb').read() for q in [os.path.join(HERE, f + '.py') for f in (m, 'kit', 'surf', 'pts')] + h)).hexdigest()
    return hashlib.md5(b''.join(open(os.path.join(HERE, f + '.py'), 'rb').read() for f in [m, 'kit', 'surf'] + (['lamps', 'coach_lamp', 'hatch_lamp'] if m == 'lights' else []) + (['chassis', 'doors'] if m == 'interior' else []) + (['face'] if m == 'body' else []) + (['skin', 'shape', 'panels', 'lines'] if 'skin' in open(os.path.join(HERE, m + '.py')).read() else []))).hexdigest()


def one(name):
    import importlib, kit
    t = time.time(); k0 = key(name); c = kit.Car(); m, _, a = name.partition('.'); importlib.import_module(m).build(*([c, a] if a else [c])); D = []
    for n in c.order:
        d = c.nodes[n]; by = {}
        for m, g in d['geo']: by.setdefault(m, []).append(g)
        D.append(dict(d, geo=[(m, kit.corners(kit.join(g))) for m, g in by.items()]))
    pickle.dump(D, open(os.path.join(CACHE, name + '.pkl'), 'wb')); open(os.path.join(CACHE, name + '.key'), 'w').write(k0); print('%-11s %3d parts %7d triangles %5.1f s' % (name, sum(1 for d in D if d['geo']), sum(len(q[1][2]) for d in D for q in d['geo']), time.time() - t), flush=True)


def tuck(p):
    """The drawing's car stands a few cm higher over the road than the floor was built: what hangs lowest goes up to the drawn underside, fading to nothing at the height of the sills (in the boot, of the boot's floor)."""
    import lines as LN
    x, z = p[..., 0], p[..., 2]; u = LN.under(np.atleast_1d(x)).reshape(np.shape(x)) + .002; b = np.interp(x, [-1.62, -1.2], [.204, .143]); T = np.interp(x, [-1.62, -1.2], [.50, .33]); q = p.copy(); k = np.clip((x - 1.80) / .06, 0, 1) * np.clip((z - .60) / .1, 0, 1) * np.clip((np.abs(q[..., 1]) - .25) / .35, 0, 1) ** 2; q[..., 1] *= 1 - .13 * k; ze = .05 * k; q[..., 0] = np.where(x < -1.6, -1.6 + (x + 1.6) * .89, x) - .03 * k; q[..., 2] = np.where(z < T, u + (z - b) * (T - u) / (T - b), z) - ze; return q


def wheelbase(d, sy=''):
    """The chassis was built with the axles at +-1.325 and the body with the drawing's +-1.320: everything out from x = +-1 moves 5 mm in, what is between comes with it."""
    import lines as LN; s = d['name']; tuck_ = s.startswith(('chassis/', 'exhaust/')) or sy == 'interior'; ty = s.endswith('/tire')
    def f(p):
        p = np.asarray(p, float) - (0 if sy else np.asarray(np.clip(np.asarray(p, float)[..., :1], -1, 1) * .005) * [1, 0, 0])
        if tuck_: p = tuck(p)
        if ty: y = np.abs(p[..., 1]); p[..., 1] = np.sign(p[..., 1]) * (y - .013 * np.clip((.79 - y) / .07, 0, 1))            # drawn 1.3 cm wider, inwards
        return p
    x = {k: f(v) if k in ('a', 'b') and not isinstance(v, str) else v for k, v in d['x'].items()}; return dict(d, pivot=None if d['pivot'] is None else f(d['pivot']), x=x, geo=[(m, (f(v), n, t)) for m, (v, n, t) in d['geo']])


# on a ladder frame truck.py brings the frame, the front arms, the rack, the tank and the spare; of the unit body's the floor and the bay stay
FRAME_HAS = dict(chassis=tuple('chassis/' + k for k in ('front_rail', 'rear_rail', 'jack_point', 'crossmember', 'bumper_beam_front', 'engine_mount', 'heat_shield', 'undertray', 'fuel_tank', 'fuel_pump', 'spare_wheel', 'strut_tower', 'filler_neck', 'fuel_cap', 'charcoal', 'brake_line_R', 'brake_line_F', 'fuel_line', 'line_clip', 'drain_plug')), suspension=('strut_', 'upright_', 'lower_arm_', 'stabilizer', 'suspension/', 'rear_', 'steering/rack', 'steering/boot', 'steering/tie', 'steering/intermediate', 'steering/u_joint_lower', 'spring_', 'damper_'))


def settle(N):
    """Another car's parts: each system set into place, without the parts this car has not got."""
    import fit; R = {}; drop = tuple(SP.get('drop', ())); r = {}
    for s, D in N.items():
        for d in D: r[d['name']] = d
    def root(d):
        while d['parent'] in r: d = r[d['parent']]
        return d['name']
    for s, D in N.items():
        no = drop + (FRAME_HAS.get(s, ()) if SP['frame'] == 'ladder' else ()); D = [dict(d, root=root(d)) for d in D if not (no and d['name'].startswith(no))]
        for d in (D if s.split('.')[0] in BODY else fit.place(D)): R[d['name']] = d
    for n, m in dict({'chassis/bumper_beam_front': 'steel_black'}, **SP.get('mats', {})).items():
        if n in R: R[n] = dict(R[n], geo=[(m, q) for _, q in R[n]['geo']])
    for p, v in SP.get('move', {}).items():                 # a last hand: these parts (with what rides on them) a little further
        for n, d in R.items():
            if n.startswith(p): R[n] = dict(d, pivot=None if d['pivot'] is None else d['pivot'] + np.array(v), geo=[(m, (q[0] + np.array(v), q[1], q[2])) for m, q in d['geo']])
    clear(R)
    gone = [n for n, d in R.items() if d['parent'] != 'car' and d['parent'] not in R]
    if gone: raise SystemExit('no parent: ' + ', '.join('%s (%s)' % (n, R[n]['parent']) for n in gone[:12]))
    return R


def clear(R):
    """Nothing else stands inside a lamp's housing."""
    import surf
    def lid(d):                                          # does it move with the back door?
        while d['parent'] in R and 'tailgate' not in d['parent']: d = R[d['parent']]
        return 'tailgate' in d['parent']
    for (U, D, Q, f, depth), own in [(d['x']['_keep'], lid(d)) for d in R.values() if '_keep' in d['x']]:
        lo, hi = Q.min(0) - .004, Q.max(0) + .004
        for n, d in list(R.items()):
            if n.startswith(('headlamp', 'taillamp', 'body/', 'glass', 'trim', 'taxi')) and not n.endswith(('_inner', '_seal')): continue
            if n == 'body/tailgate_inner' and not own: continue      # (the body's lamp stays behind when the boot opens: no hole for it in the lid's lining)
            G, cut, rim = [], False, -.012 if n == 'body/tailgate_inner' else .004      # (the lining goes on to the housing's own wall)
            for m, (v, nn, t) in d['geo']:
                u, z = v @ U, v[:, 2]; k = (u > lo[0]) & (u < hi[0]) & (z > lo[1]) & (z < hi[1])
                if k.any(): b = f.ev(u[k], z[k]) - v[k] @ D; k[k] = (b > -.02) & (b < depth + .008) & (surf.poly_sd(Q, np.column_stack([u[k], z[k]])) < rim)
                if k.any(): t = t[~k[t].any(1)]; cut = True
                if len(t): G.append((m, (v, nn, t)))
            if cut: R[n] = dict(d, geo=G)


def load():
    N = {}
    if not HATCH: return settle({s: pickle.load(open(os.path.join(CACHE, s + '.pkl'), 'rb')) for s in SYSTEMS if os.path.exists(os.path.join(CACHE, s + '.pkl'))})
    for s in SYSTEMS:
        p = os.path.join(CACHE, s + '.pkl')
        if os.path.exists(p):
            for d in pickle.load(open(p, 'rb')): N[d['name']] = d if s.split('.')[0] in BODY and s[:8] != 'interior' else wheelbase(d, s.split('.')[0])
    clear(N); return N


def quat_y(d):
    """The shortest turn that takes +y to the unit vector d (as three.js's setFromUnitVectors)."""
    r = 1 + d[1]
    q = np.array([0, 0, 1, 0.]) if r < 1e-9 else np.array([d[2], 0, -d[0], r]); return q / np.linalg.norm(q)


def qmat(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def frames(N):
    """Every node's place in the car at rest, in the file's axes: (origin, turn)."""
    from kit import AX
    F = {'car': (np.zeros(3), np.array([0, 0, 0, 1.]))}
    def f(n):
        if n in F: return F[n]
        d = N[n]; po, pq = f(d['parent']); x = d['x']
        if 'a' in x and 'b' in x and 'arm' not in x:
            a, b = AX @ np.array(x['a'], float), AX @ np.array(x['b'], float); F[n] = (a, quat_y((b - a) / np.linalg.norm(b - a)))
        else: F[n] = (po if d['pivot'] is None else AX @ d['pivot'], pq if d['pivot'] is None else np.array([0, 0, 0, 1.]))
        return F[n]
    for n in N: f(n)
    return F


def dust(v, n, m, seed=0):
    """How much road dust lies on a point: from below, low down, and in patches."""
    k = m.get('dirt', 0); x, y, z = v.T
    if not k: return np.zeros(len(v))
    w = .5 + .22 * np.sin(x * 5.1 + 1.7 * np.sin(z * 3.3)) * np.sin(z * 3.7 + 1.3 * np.sin(x * 4.1)) + .06 * np.sin(x * 21 + z * 13) * np.sin(z * 19 - y * 17)
    return np.clip(k * (.30 + .75 * w) * (.55 + .45 * np.clip(-n[:, 1], 0, 1)) * np.clip(1.25 - y * 1.3, 0, 1), 0, 1)


def meta():
    """What the rig and the viewer have to know of a car beside its parts."""
    from pts import XF, XR, YF, YR, RW
    return dict(car=CAR, kind=SP['kind'], L=round(XF - XR, 4), track=round(YF + YR, 4), ratio=SP.get('ratio', 15.2), r=RW, x=round((XF + XR) / 2, 4))


def write(path, N, ao=None):
    from kit import AX, G
    from materials import M
    F = frames(N); names = list(N); idx = {n: i + 1 for i, n in enumerate(names)}; mats = []; mi = {}; buf = bytearray(); seen = {}; views, acc, meshes, nodes = [], [], [], [dict(name='car', children=[], **({} if HATCH else dict(extras=dict(meta=meta()))))]
    def put(a, target, ct, ty, norm=False, mm=False):
        key = (a.tobytes(), ct, ty)
        if key in seen: return seen[key]                       # (the four wheels share theirs)
        while len(buf) % 4: buf.append(0)
        b = a.tobytes(); st = a.shape[1] * a.itemsize if a.ndim > 1 else 0; v = dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=target); buf.extend(b); views.append(v); q = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
        if norm: q['normalized'] = True
        if mm: q['min'] = [float(z) for z in a.min(0)]; q['max'] = [float(z) for z in a.max(0)]
        acc.append(q); seen[key] = len(acc) - 1; return seen[key]
    def srgb(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return [round(float(q), 4) for q in np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)]
    tot = 0
    for n in names:
        d = N[n]; o, q = F[n]; po, pq = F[d['parent']]; R = qmat(q); PR = qmat(pq); nd = dict(name=n); lp = PR.T @ (o - po); lq = quat_mul(conj(pq), q)
        if np.abs(lp).max() > 1e-7: nd['translation'] = [round(float(z), 6) for z in lp]
        if abs(lq[3]) < 1 - 1e-9: nd['rotation'] = [round(float(z), 7) for z in lq]
        x = {}
        for k, v in d['x'].items():
            if k[0] == '_': continue
            if k == 'dirt': continue
            x[k] = G(v) if k in ('a', 'b', 'axis', 'king', 'slide') and not isinstance(v, str) else v
        x['sys'] = d['sys']; x['p'] = [round(float(z), 5) for z in o]
        if d.get('out') is not None: x['out'] = G(d['out'])
        nd['extras'] = x
        if d['geo']:
            pr = []
            for m, (v, nn, t) in d['geo']:
                if m not in mi:
                    q_ = M[m]; mi[m] = len(mats); mt = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=srgb(q_['c']) + [q_.get('op', 1)], metallicFactor=q_['m'], roughnessFactor=q_['r']), extras={k: z for k, z in q_.items() if k not in 'cmr'})
                    if 'op' in q_: mt['alphaMode'] = 'BLEND'
                    mats.append(mt)
                V = v @ AX.T; NN = nn @ AX.T; q_ = M[m]; md = dict(q_)
                if 'dirt' in d['x'] : md['dirt'] = d['x']['dirt']
                at = {}; L = ((V - o) @ R).astype(np.float32); LN = NN @ R; at['POSITION'] = put(L, 34962, 5126, 'VEC3', mm=True)
                fine = 'cc' in q_ or 'glass' in q_; n8 = np.zeros((len(L), 4), np.int16 if fine else np.int8); n8[:, :3] = np.round(LN / np.maximum(np.linalg.norm(LN, axis=1, keepdims=True), 1e-9) * (32767 if fine else 127)); w = put(n8, 34962, 5122 if fine else 5120, 'VEC3', True); views[acc[w]['bufferView']]['byteStride'] = 8 if fine else 4; at['NORMAL'] = w
                ad = np.full((len(L), 4), 255, np.uint8); ad[:, 0] = round(255 * q_.get('ao', 1)); ad[:, 1] = np.round(dust(V, NN, md) * 255); ad[:, 2] = np.round(255 * q_.get('rust', 0)); 
                if ao is not None and (n, m) in ao: ad[:, 0] = ao[(n, m)]
                at['_AD'] = put(ad, 34962, 5121, 'VEC4', True)
                if 'tex' in q_:                                      # box mapping, in metres over the texture's size
                    w = np.argmax(np.abs(LN), 1); uv = np.where((w == 0)[:, None], L[:, [2, 1]], np.where((w == 1)[:, None], L[:, [0, 2]], L[:, [0, 1]])) / q_['ts']; at['TEXCOORD_0'] = put(uv.astype(np.float32), 34962, 5126, 'VEC2')
                big = len(L) > 65535; pr.append(dict(attributes=at, indices=put(t.ravel().astype(np.uint32 if big else np.uint16), 34963, 5125 if big else 5123, 'SCALAR'), material=mi[m])); tot += len(t)
            nd['mesh'] = len(meshes); meshes.append(dict(primitives=pr))
        nodes.append(nd)
    for n in names: p = N[n]['parent']; nodes[0 if p == 'car' else idx[p]].setdefault('children', []).append(idx[n])
    while len(buf) % 4: buf.append(0)
    J = dict(asset=dict(version='2.0'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=[0])], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
    print('%s: %d parts, %d triangles, %.1f MB' % (os.path.relpath(path), sum(1 for d in N.values() if d['geo']), tot, os.path.getsize(path) / 1e6))


def conj(q): return np.array([-q[0], -q[1], -q[2], q[3]])
def quat_mul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b; return np.array([ax * bw + aw * bx + ay * bz - az * by, ay * bw + aw * by + az * bx - ax * bz, az * bw + aw * bz + ax * by - ay * bx, aw * bw - ax * bx - ay * by - az * bz])


if __name__ == '__main__':
    os.makedirs(CACHE, exist_ok=True); a = sys.argv[1:]
    if a and a[0] == '--one': one(a[1]); sys.exit()
    if HATCH: import panels; panels.get()
    else: import coach; coach.pieces()                       # (once, before the several that need it)
    old = lambda s: not os.path.exists(os.path.join(CACHE, s + '.key')) or open(os.path.join(CACHE, s + '.key')).read() != key(s); todo = [s for s in SYSTEMS if os.path.exists(os.path.join(HERE, s.split('.')[0] + '.py')) and (old(s) or s in a or 'all' in a)]; env = dict(os.environ, OMP_NUM_THREADS='1'); run = []; bad = 0
    while todo or run:
        while todo and len(run) < 4: run.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), '--one', todo.pop(0)], env=env))
        for p in run[:]:
            if p.poll() is not None: run.remove(p); bad += p.returncode != 0
        time.sleep(.1)
    if bad: sys.exit('%d systems failed' % bad)
    write(RAW, load())
    from pack import pack; pack(RAW, os.path.join(OUT, FILE))
