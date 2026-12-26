"""The levels of a bus as the game draws it.   python bus/lods.py bus12   -> city/assets/bus/<bus>_lod0|1|2.glb.gz
0: every part that can be seen, put together by how it is drawn (Solid, Glass, Lamps, LampsG, Signs) and by what moves: the doors' leaves, the wheels, the steering wheel, the wipers.
1: no underside, hardly any inside, dark windows that shine at night; the doors still open and the wheels turn.   2: one piece, a few thousand triangles, the signs still a picture.
With every door shut one mesh (<bus>_doors_shut) stands for all the leaves. Colours, metalness, roughness and lamps sit on the points: _COL, _MR."""
import sys, os, json, struct, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import make, numpy as np
from make import CACHE, OUT, squeeze
from kit import AX, G as GA
from materials import M
from build import frames, qmat, quat_mul, conj, dust
import importlib.util as iu; _s = iu.spec_from_file_location("car_lods", os.path.join(HERE, "..", "car", "lods.py")); _m = iu.module_from_spec(_s); _s.loader.exec_module(_m); thin = _m.thin      # (the cars' file of the same name)

ORDER = ['Solid', 'Glass', 'Lamps', 'LampsG', 'Signs', 'Bellows']
LAMPS = ['drl', 'low', 'high', 'tail', 'brake', 'indL', 'indR', 'reverse', 'dome', 'door', 'sign', 'gauge']
ATLAS = (1024, 640); CELL = dict(sign_front=(0, 0, 1024, 170), sign_side=(0, 176, 768, 160), sign_rear=(776, 176, 240, 120), plate=(0, 344, 416, 88), hazard=(424, 344, 352, 88), sign_next=(784, 304, 240, 135), bus_dials=(0, 440, 420, 200), validator=(430, 440, 137, 190))
SIZE = dict(plate=(.52, .11), hazard=(.50, .125), bus_dials=(.42, .20 * np.cos(np.radians(38))), validator=(.13, .18)); FLIP = {'sign_rear', 'sign_next', 'plate_b', 'validator_b', 'bus_dials'}
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)])
MOVE = ('hinge', 'steer', 'wheel', 'wipe', 'spin', 'bend')
SHOWN = ('floor', 'ceiling', 'wall_', 'engine_tower', 'rear_wall', 'driver_partition', 'dashboard', 'seat_')     # what level 1 keeps of the inside: seen through an open door


TOP = {}; VAN = []


def keep(n, d, lv, ext):
    s = d['sys']
    if s == 'engine': return False                       # behind closed lids
    if lv == 0: return ext > .02
    if s in ('chassis',) or s == 'axles': return 'brake_disc' not in n and 'mud_flap' in n and lv == 1
    if lv == 2 and (n in ('floor', 'ceiling') or n.startswith('wheel_box')): return True
    if s == 'interior': return lv == 1 and n.startswith(SHOWN) and 'seat_leg' not in n and not re.search('hatch|floor_plate', n)
    if any(k in n for k in ('fog_lamp', 'tail_top')) and lv == 2 and not VAN: return n.startswith('fog') is False
    if any(k in n for k in ('_valve', '_nut_', 'inner_rim', 'aerial', 'plate_lamp')): return False
    if lv == 2 and (n.startswith('tail_cluster') or re.search('^door_[a-z]+_frame$', n)): return True
    if lv == 2: return ext > .16 and not re.search('seal|(?<!cant)rail|_button|sill|_lamp$|post_tube|vent|frame$|inner_tyre|ramp|^door_\\w+_engine$|wiper|fan|grille_\\d|marker', n)
    return ext > .05 and not re.search('ramp|^door_\\w+_engine$|nozzle', n)


def slack(n, d, lv):
    if lv == 0: return .0006 if 'tyre' in n else .0012 if d['sys'] in ('chassis', 'axles') else .0009 if d['sys'] == 'interior' else .0004
    if lv == 1: return .022 if d['sys'] == 'interior' else .006 if 'tyre' in n else .003
    return .022 if 'tyre' in n or 'rim' in n or 'hub_cap' in n else .004 if 'wheel_arch' in n else .003 if re.search('cantrail|roof_skin|bellows_frame', n) else .008


def tyre(V, o, k):
    """A tyre turned from its own sizes, without the tread."""
    q = V - o; r = np.hypot(q[:, 1], q[:, 2]); a, b, R0, R = q[:, 0].min(), q[:, 0].max(), r.min(), r.max(); c = (R - R0) * .16
    P = [(b, R0, 1, 0), (b, R - c * 1.6, 1, .1), (b - c * .5, R - c * .4, .7, .7), (b - c * 1.6, R, .1, 1), (a + c * 1.6, R, -.1, 1), (a + c * .5, R - c * .4, -.7, .7), (a, R - c * 1.6, -1, .1), (a, R0, -1, 0)]; n = len(P); w = np.arange(k + 1) * 2 * np.pi / k
    v = np.array([(x, r_ * np.cos(t), r_ * np.sin(t)) for t in w for x, r_, _, _ in P]) + o; m = np.array([(i, j * np.cos(t), j * np.sin(t)) for t in w for _, _, i, j in P]); f = [(i * n + j, i * n + j + 1, (i + 1) * n + j) for i in range(k) for j in range(n - 1)] + [(i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(k) for j in range(n - 1)]; f = np.array(f)
    e = v[f]; g = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); s = (g * m[f].mean(1)).sum(1) < 0; f[s] = f[s][:, ::-1]; return v, m, f


def build(name, lv, S, N):
    VAN[:] = [1] if S.get('van') else []; p = S['prefix'] + '_'; F = frames(N); mov = [n for n in N if any(k in N[n]['x'] for k in MOVE)] if lv < 2 else []; base = [p + 'chassis', p + 'body'] + [n for n in N if re.search(r'axle_\w+$', n) and N[n]['parent'] in ('car', p + 'rear_section')] + [p + q for q in ('rear_section', 'rear_chassis', 'rear_body', 'bellows') if p + q in N]
    if lv == 1: mov = [n for n in mov if 'steering_wheel' not in n and 'wiper' not in n and 'ramp' not in n]
    nodes = [n for n in N if n in mov or n in base]; near = {}
    def up(n):
        while n != 'car' and n not in nodes: n = N[n]['parent']
        return n
    def face(n):
        while n != 'car' and 'face' not in N[n]['x']: n = N[n]['parent']
        return N[n]['x']['face'] if n != 'car' else None
    G = {}; tris = 0; glass = np.vstack([v @ AX.T for n in N if N[n]['sys'] == 'glass' and 'mirror' not in n and 'wiper' not in n for m, (v, _, t) in N[n]['geo']]); edge = dict(sign_side=glass[:, 0].min() - .006, sign_rear=glass[:, 2].min() - .006)
    for n, d in N.items():
        home = up(n)
        gs = d['geo']
        if n == p + 'bellows' and lv:                    # the folds, fewer of them
            import joint, kit; e = joint.bellows(S['joint'], 10 if lv == 1 else 6, 4 if lv == 1 else 3, 2); gs = [(m, kit.corners(z)) for m, z in list(zip(('bellows', 'bellows_dk'), e))[:3 - lv]]
        for m, (v, nn, t) in gs:
            q = M[m]; V, NN = v @ AX.T, nn @ AX.T; ext = np.ptp(V, 0).max()
            if not keep(n[len(p):], d, lv, ext): continue
            k = np.unique(np.column_stack([np.round(V * 2e4), np.round(NN * 30)]).astype(np.int64), axis=0, return_index=True, return_inverse=True); i, j = k[1], k[2].ravel(); V, NN = V[i], NN[i]; t = j[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
            if lv and n.endswith('_tyre'): V, NN, t = tyre(V, F[n][0], 32 if lv == 1 else 18)
            elif len(t) > 12 and 'bellows' not in m: t = thin(t, V, NN, 0, slack(n, d, lv) / max(ext, 1e-3), .02 if lv == 0 else .008 if lv == 1 else .001, 0)
            if not len(t): continue
            if lv and m in ('sign_side', 'sign_rear'): V = V.copy(); k = 0 if m == 'sign_side' else 2; V[:, k] += edge[m] - V[:, k].min()     # (out to the dark glass, which would hide it)
            if lv and VAN and m == 'sign_front':             # (laid on the raked glass, bent as it is)
                from scipy.interpolate import griddata; g = np.vstack([v_ @ AX.T for m_, (v_, _, _) in N[p + 'windscreen']['geo']]); lo, hi = V.min(0), V.max(0); X, Y = [z.ravel() for z in np.meshgrid(np.linspace(lo[0], hi[0], 13), np.linspace(lo[1], hi[1], 3))]; V = np.column_stack([X, Y, griddata(g[:, :2], g[:, 2], (X, Y)) + .014]); NN = np.tile([0, 0, 1.], (39, 1)); t = np.array([q_ for r_ in range(2) for c_ in range(12) for a_ in [r_ * 13 + c_] for q_ in ((a_, a_ + 1, a_ + 14), (a_, a_ + 14, a_ + 13))])
            u, j = np.unique(t.ravel(), return_inverse=True); V, NN, t = V[u], NN[u], j.reshape(-1, 3); o, r = F[n]; R = qmat(r); one = np.ones((len(V), 1)); a = {}; tris += len(t); TOP[(lv, re.sub(r'\d+', '#', n[len(p):]))] = TOP.get((lv, re.sub(r'\d+', '#', n[len(p):])), 0) + len(t); fc = q.get('face'); lm = q.get('lamp')
            if fc:
                k0 = fc.replace('_b', '') if fc not in ('bus_dials',) else fc; w, h = SIZE.get(k0) or face(n); L = (V - o) @ R; LN = NN @ R; x = np.argmax(np.abs(LN), 1); uv = np.where((x == 0)[:, None], L[:, [2, 1]], np.where((x == 1)[:, None], L[:, [0, 2]], L[:, [0, 1]])); uv = .5 + uv * np.array([-1 if fc in FLIP else 1, 1]) / (w, h); c = CELL[k0]; uv = np.clip(uv, 0, 1)
                kind = 'Signs'; a['TEXCOORD_0'] = np.column_stack([(c[0] + uv[:, 0] * c[2]) / ATLAS[0], 1 - (c[1] + (1 - uv[:, 1]) * c[3]) / ATLAS[1]]); a['_MR'] = np.tile([1. if lm else 0., .4, 0, 0], (len(V), 1))
            elif lm in LAMPS:
                kind = 'LampsG' if q.get('glass') and lv == 0 else 'Lamps'; a['_COL'] = np.tile(np.r_[np.sqrt(lin(q['c'])), (LAMPS.index(lm) + .5) / 16], (len(V), 1)); a['_MR'] = np.tile(np.r_[np.sqrt(lin(q['em'])), q.get('k', 1) * (1 if kind == 'LampsG' or lv == 0 else .8)], (len(V), 1))
            else:
                g = q.get('glass'); dark = g and lv and d['sys'] in ('glass', 'doors') and 'sign' not in n; kind = 'Glass' if g and not dark else 'Solid'
                if g and lv and not dark: kind = 'Solid' if 'sign' in n else kind
                if lv and VAN and 'sign_front' in n: continue
                if g and lv and 'sign' in n: continue     # (the sign's own picture stands behind it)
                if g and lv and d['sys'] == 'lights': continue
                md = dict(q); 
                if 'dirt' in d['x']: md['dirt'] = d['x']['dirt']
                b, r_, me = ('#0b0f10', .06, 0) if dark else (q['c'], q['r'], q['m']); inside = .55 if m == 'ceiling' else .30 if m == 'pole' else .40 if d['sys'] == 'interior' else 0
                a['_COL'] = np.column_stack([np.tile(np.sqrt(lin(b)), (len(V), 1)), one * (q['op'] if kind == 'Glass' else q.get('ao', 1))]); a['_MR'] = np.column_stack([one * me, one * r_, one * (1. if dark else inside), dust(V, NN, md)[:, None]])     # (z 1: a dark window, lit from within at night)
            if 'bellows' in m: kind = 'Bellows'
            G.setdefault(home, {}).setdefault(kind, []).append((V, NN, t, a))
    # every leaf where it stands shut, once more in one piece
    if lv < 2:
        def rear(n):
            while n != 'car' and n != p + 'rear_section': n = N[n]['parent']
            return n != 'car'
        for part in (0, 1):
            S_ = {}
            for h in [h for h in G if h in N and N[h]['x'].get('hinge') and N[h]['x']['hinge'] != 'ramp' and rear(h) == bool(part)]:
                for k, L in G[h].items(): S_.setdefault(k, []).extend(L)
            if S_: G[p + ('rear_doors_shut' if part else 'doors_shut')] = S_
    path = os.path.join(CACHE, '%s_lod%d.glb' % (name, lv)); draws = save(path, G, S, N, F, nodes, p); squeeze(path, os.path.join(OUT, '%s_lod%d.glb.gz' % (name, lv))); print('%s level %d: %d triangles, %d draws with the doors shut' % (name, lv, tris, draws))


def save(path, G, S, N, F, nodes, p):
    buf = bytearray(); views, acc, meshes, out = [], [], [], []; ids = {n: i + 1 for i, n in enumerate(nodes)}; seen = {}
    def put(a, ct, ty, target, **k):
        key = (a.tobytes(), ty, ct)
        if key in seen: return seen[key]
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target)); buf.extend(a.tobytes()); acc.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty, **k)); seen[key] = len(acc) - 1; return seen[key]
    def mesh(n, o, R):
        pr = []
        for kind in ORDER:
            L = G.get(n, {}).get(kind)
            if not L: continue
            c = np.cumsum([0] + [len(q[0]) for q in L]); v = ((np.vstack([q[0] for q in L]) - o) @ R).astype(np.float32); m = np.vstack([q[1] for q in L]) @ R; m = m / np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); t = np.vstack([q[2] + a for q, a in zip(L, c)]); n16 = np.zeros((len(v), 4), np.int16); n16[:, :3] = np.round(m * 32767)
            A = dict(POSITION=put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(n16, 5122, 'VEC3', 34962, normalized=True)); views[acc[A['NORMAL']]['bufferView']]['byteStride'] = 8
            for k in L[0][3]:
                w = np.vstack([q[3][k] for q in L]); A[k] = put(w.astype(np.float32), 5126, 'VEC2', 34962) if k[0] == 'T' else put(np.round(np.clip(w, 0, 1) * 255).astype(np.uint8), 5121, 'VEC4', 34962, normalized=True)
            big = len(v) > 65535; pr.append(dict(attributes=A, indices=put(t.ravel().astype(np.uint32 if big else np.uint16), 5125 if big else 5123, 'SCALAR', 34963), material=ORDER.index(kind)))
        if pr: meshes.append(dict(name=n, primitives=pr)); return dict(mesh=len(meshes) - 1)
        return {}
    root = dict(name='car', children=[], extras=dict(meta=dict(kind=S['kind'], L=S['L'], track=S['track'], ratio=18, r=S['wheel'][0], floor=S['floor'], prefix=S['prefix'], length=S['length'], artic=S.get('artic'), doors=[dict(n=d['n'], side=d['side'], x0=d['x0'], x1=d['x1']) for d in S['doors']], driver=[S['inside']['driver'][k] for k in 'xyz']))); out.append(root); par = {}
    for n in nodes:
        q = N[n]['parent']
        while q != 'car' and q not in nodes: q = N[q]['parent']
        o, r = F[n]; po, pr = F[q]; nd = dict(name=n, translation=[float(z) for z in qmat(pr).T @ (o - po)], rotation=[float(z) for z in quat_mul(conj(pr), r)]); x = {k: (GA(v) if k in ('a', 'b', 'axis', 'king', 'slide') and not isinstance(v, str) else v) for k, v in N[n]['x'].items() if k[0] != '_' and k != 'dirt'}; x['sys'] = N[n]['sys']; x['p'] = [float(z) for z in o]; nd['extras'] = x; nd.update(mesh(n, o, qmat(r))); out.append(nd); par[n] = q
    for sh, bd in ((p + 'doors_shut', p + 'body'), (p + 'rear_doors_shut', p + 'rear_body')):
        if sh in G: o, r = F[bd]; out.append(dict(name=sh, extras=dict(sys='doors', p=[float(z) for z in o]), **mesh(sh, o, qmat(r)))); out[ids[bd]].setdefault('children', []).append(len(out) - 1)
    for n in nodes: out[0 if par[n] == 'car' else ids[par[n]]].setdefault('children', []).append(ids[n])
    while len(buf) % 4: buf.append(0)
    J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=out, meshes=meshes, materials=[dict(name=k, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.5), **(dict(alphaMode='BLEND') if k in ('Glass', 'LampsG') else {})) for k in ORDER], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); j = json.dumps(J, default=float).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
    return sum(len(m['primitives']) for m in meshes if not re.search(r'door_', m['name'].replace('doors_shut', '')))


if __name__ == '__main__':
    for b in [a for a in sys.argv[1:] if a[0] != '-']:
        S, N = make.parts(b, 1)
        for lv in (0, 1, 2): build(b, lv, S, N)
        if '--say' in sys.argv: print([sorted(((v, k[1]) for k, v in TOP.items() if k[0] == lv), reverse=True)[:22] for lv in (1, 2)])
