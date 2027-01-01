"""How each gun is held: where the two hands stand on it and how every finger joint is turned, found by closing the game's own hands (their real skin) on
the gun's real shape until the skin touches and does not go in, and written into the gun's file (city/assets/guns/<name>.glb): the nodes socket_R and
socket_L (the wrist's place and turn in the gun) with the finger joints in their extras. Nothing else of the file changes, the gun least of all.
Run: tools/test/bvenv/bin/python blender/guns/hold.py pistol [--dry OUT.json]
A hand's own frame: h from the wrist to the middle knuckle, a from the little finger's side to the first finger's, m out of the palm."""
import sys, os, json, struct, time
import warnings; warnings.filterwarnings('ignore')
import numpy as np, bpy
from scipy.ndimage import distance_transform_edt, map_coordinates
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
R0 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); AS = os.path.join(R0, 'city', 'assets')
NAMES = ['index', 'middle', 'ring', 'pinky', 'thumb']; un = lambda v: v / np.linalg.norm(v)
RIGS = {'hero': 'player.glb', 'npc': 'npc/p_pol1.glb'}


def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=path); return list(bpy.data.objects)


class Hand:
    """the skin of one hand in its own frame (metres, the wrist at 0), its joints, and which joint moves which point"""
    def __init__(s, path, side):
        s.hero = path.endswith('player.glb'); obs = load(path); arm = [o for o in obs if o.type == 'ARMATURE'][0]; B = arm.data.bones; W = np.array(arm.matrix_world)
        P = lambda n: (W @ np.append(np.array(B[n + side].head_local), 1))[:3]; s.w0 = P('hand')
        h = un(P('middle01') - s.w0); a = P('index01') - P('pinky01'); a = un(a - h * a.dot(h)); m = np.cross(a, h)
        if (P('thumb03') - s.w0).dot(m) < 0: m = -m
        s.F = np.stack([h, a, m]); s.det = round(np.linalg.det(s.F)); J = lambda v: s.F @ (v - s.w0)      # (to h, a, m)
        s.J = {(f, k): J(P('%s0%d' % (f, k + 1))) for f in NAMES for k in range(3)}; s.len = np.linalg.norm(P('middle01') - s.w0)
        o = max((o for o in obs if o.type == 'MESH' and ('skin' in o.name or 'LOD0_Body' in o.name)), key=lambda o: len(o.data.vertices)); g = {v.index: v.name for v in o.vertex_groups}
        bones = ['hand'] + [(f, k) for f in NAMES for k in range(3)]; ix = {('hand' if n == 'hand' else '%s0%d' % (n[0], n[1] + 1)) + side: i for i, n in enumerate(bones)}; M = np.array(o.matrix_world)
        V = []; WG = []; keep = {}
        for v in o.data.vertices:
            w = np.zeros(16); t = 0
            for q in v.groups:
                t += q.weight
                if g[q.group] in ix: w[ix[g[q.group]]] += q.weight
            if t and w.sum() / t > .5: keep[v.index] = len(V); V.append(J((M @ np.append(np.array(v.co), 1))[:3])); WG.append(w / w.sum())
        s.V = np.array(V); s.W = np.array(WG); s.T = np.array([[keep[i] for i in t.vertices] for t in (o.data.calc_loop_triangles() or o.data.loop_triangles) if all(i in keep for i in t.vertices)])
        u, inv = np.unique(np.round(s.V, 5), axis=0, return_inverse=True); inv = inv.ravel(); W2 = np.zeros((len(u), 16)); W2[inv] = s.W; s.V = u; s.W = W2; s.T = inv[s.T]      # (one point where the seams doubled it)
        N = np.zeros_like(u); tn = np.cross(u[s.T[:, 1]] - u[s.T[:, 0]], u[s.T[:, 2]] - u[s.T[:, 0]])
        for c in range(3): np.add.at(N, s.T[:, c], tn)
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; s.N = N if ((u - u.mean(0)) * N).sum() > 0 else -N; s.own = s.W.argmax(1)
        s.bones = bones; s.ax = {}; print({f: [round(float(s.J[f, k][0]), 3) for k in range(3)] + [round(float(s.V[s.own == bones.index((f, 2))][:, 0].max()), 3)] for f in NAMES})
        for f in NAMES:
            for k in range(3):
                p = s.J[f, k]; q = s.J[f, k + 1] if k < 2 else p + (p - s.J[f, 1]); d = un(q - p)
                # bending closes the finger toward the palm; the thumb's tip comes across it
                t = np.array([0, 0, 1.]) if f != 'thumb' else np.array([.25, -.85, .45]); s.ax[f, k] = un(np.cross(d, t - d * t.dot(d)))
        # the pads: the palm side of each finger's last two bones; the palm itself; the web of the thumb
        s.pad = {}
        for i, b in enumerate(bones[1:], 1):
            ax = s.ax[b]; q = s.J[b[0], 2]; d = un(q - s.J[b[0], 1]); pn = np.cross(ax, d); sel = (s.own == i) & (s.N @ pn > .55); s.pad[b] = np.where(sel)[0]
        L = s.len; s.palm = np.where((s.own == 0) & (s.N[:, 2] > .6) & (s.V[:, 0] > .04) & (s.V[:, 0] < .118))[0]
        web = (s.J['thumb', 1] + s.J['index', 0]) / 2; s.web = np.argsort(np.linalg.norm(s.V - web, axis=1))[:10]
        print(path, side, 'points', len(s.V), 'length %.3f' % L, 'pads', {k[0][0] + str(k[1]): len(v) for k, v in s.pad.items()}, 'palm', len(s.palm), flush=True)

    def pose(s, X):
        """the sixteen turns and places for finger angles X (5 fingers x 4: bend 1, bend 2, bend 3, spread; the thumb: bend, bend, bend, across, roll)"""
        RR = np.zeros((16, 3, 3)); TT = np.zeros((16, 3)); RR[0] = np.eye(3)
        for fi, f in enumerate(NAMES):
            x = X[fi * 4:fi * 4 + 4] if f != 'thumb' else X[16:21]; R = np.eye(3); p = s.J[f, 0].copy()
            for k in range(3):
                j = s.J[f, k]
                if k == 0:
                    d = un(s.J[f, 1] - j)
                    R = Ro.from_rotvec(np.array([0, 0, 1.]) * x[3]).as_matrix() if f != 'thumb' else Ro.from_rotvec(np.cross(s.ax[f, 0], d) * x[3]).as_matrix() @ Ro.from_rotvec(d * x[4]).as_matrix()
                else: p = R @ (j - s.J[f, k - 1]) + p
                R = R @ Ro.from_rotvec(s.ax[f, k] * x[k]).as_matrix(); i = 1 + fi * 3 + k; RR[i] = R; TT[i] = p - R @ j
        return RR, TT

    def skin(s, RR, TT, idx=slice(None)):
        V = s.V[idx]; return np.einsum('vb,bvi->vi', s.W[idx], np.einsum('bij,vj->bvi', RR, V) + TT[:, None])


class Field:
    """signed distance to a solid on a grid (mm-fine), from triangles"""
    def __init__(s, lo, hi, step=.00125): s.lo = np.array(lo); s.st = step; s.n = np.ceil((np.array(hi) - s.lo) / step).astype(int); s.d = np.full(s.n, 9., np.float32)
    def solid(s, *a, **k):
        import hashlib; h = hashlib.md5(a[0].tobytes() + a[1].tobytes() + str((s.lo, s.n, s.st, a[2:], k)).encode()).hexdigest(); p = os.path.join(os.environ.get('TMPDIR', '/tmp'), 'vox_' + h + '.npy')
        if os.path.exists(p): return np.load(p)
        o = s.solid_(*a, **k); np.save(p, o); return o
    def solid_(s, V, T, axis=2, fill=True):
        """the solid between the outermost faces seen along an axis (guns are like that from the side); parity instead with fill=False"""
        o = [i for i in range(3) if i != axis]; A = (V[T][:, :, o] - s.lo[o]) / s.st; Z = (V[T][:, :, axis] - s.lo[axis]) / s.st; n = s.n[o]; lo = np.full(n, 1e9); hi = np.full(n, -1e9); hits = []
        for (a, b, c), z in zip(A, Z):
            x0, y0 = np.maximum(0, np.ceil(np.minimum(np.minimum(a, b), c) - 1e-6).astype(int)); x1, y1 = np.minimum(n - 1, np.floor(np.maximum(np.maximum(a, b), c) + 1e-6).astype(int)); D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if x1 < x0 or y1 < y0 or abs(D) < 1e-9: continue
            X, Y = np.mgrid[x0:x1 + 1, y0:y1 + 1]; u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; v = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D; k = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); h = z[0] + u * (z[1] - z[0]) + v * (z[2] - z[0])
            if fill: sl = (slice(x0, x1 + 1), slice(y0, y1 + 1)); lo[sl] = np.where(k, np.minimum(lo[sl], h), lo[sl]); hi[sl] = np.where(k, np.maximum(hi[sl], h), hi[sl])
            else: hits.append((X[k], Y[k], h[k]))
        K = np.arange(s.n[axis])
        if fill: occ = (K >= lo[..., None]) & (K <= hi[..., None])
        else:
            occ = np.zeros((*n, len(K)), bool)
            for X, Y, H in hits: occ[X, Y] ^= K[None] > H[:, None]
        return np.moveaxis(occ, 2, axis)
    def add(s, occ): d = distance_transform_edt(~occ) - distance_transform_edt(occ); s.d = np.minimum(s.d, (d * s.st).astype(np.float32)); return s
    def at(s, P): return map_coordinates(s.d, ((P - s.lo) / s.st).T, order=1, mode='nearest')


def gun(name):
    obs = load(os.path.join(AS, 'guns', name + '.glb')); parts = {}; info = None
    for o in obs:
        if o.get('gun'): info = json.loads(o['gun'])
        if o.type != 'MESH' or o.name in ('far', 'Icosphere'): continue
        M = np.array(o.matrix_world); V = np.array([(M @ np.append(np.array(v.co), 1))[:3] for v in o.data.vertices]); o.data.calc_loop_triangles(); parts[o.name] = (np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1), np.array([t.vertices[:] for t in o.data.loop_triangles]))
    return parts, info


D_, U_, R_ = np.eye(3)      # (the gun's axes: the muzzle, up, the shooter's right)
def frame(H, A, det):
    h = un(np.array(H, float)); a = np.array(A, float); a = un(a - h * a.dot(h)); m = np.cross(h, a) * det; return np.stack([h, a, m])      # rows: h, a, m in the gun


def solve(H, F, fr, c, X0, want, free, lim_w=1., wr=1., log=''):
    """the hand H on the field F: from the frame fr with the palm's point c=(in the gun, in the hand), finger angles X0; want: [(points, target distance, weight, gun point or None)]"""
    full = X0.copy(); ids = np.unique(np.concatenate([np.arange(0, len(H.V), 2)] + [np.atleast_1d(w[0]) for w in want if w[0] is not None])); pos = {v: i for i, v in enumerate(ids)}; W = [(np.array([pos[i] for i in np.atleast_1d(w[0])]), *w[1:]) for w in want]
    lo = np.array([[-.25, -.1, -.1, -.10]] * 4 + [[-.5, -.5, -.3, -.9, -.8]], dtype=object); LO = np.concatenate([np.array(l, float) for l in lo]); HI = np.concatenate([[1.55, 1.75, 1.15, .10]] * 4 + [[.9, .9, .9, .9, .8]])
    def parts(x): X = full.copy(); X[free] = x[6:]; return X, x[:3], x[3:6]
    def place(x):
        X, t, r = parts(x); RR, TT = H.pose(X); V = H.skin(RR, TT, ids) - c[1]; Q = Ro.from_rotvec(r).as_matrix() @ fr.T; return X, V @ Q.T + c[0] + t
    def res(x):
        X, P = place(x); d = F.at(P); r = [np.minimum(0, d + .0006) * 1000 * 1.1]
        for ix, dist, w, pt in W:
            if pt is None: dd = np.sort(d[ix])[:max(3, len(ix) // 3)]; r.append(np.maximum(0, dd - dist) * 1000 * w / np.sqrt(len(dd)) * 1.6)
            else: r.append((P[ix].mean(0) - pt) * 1000 * w)
        r.append(np.minimum(0, X - LO) * 40 * lim_w); r.append(np.maximum(0, X - HI) * 40 * lim_w); k = X - X0; r.append(k * .9); r.append(X[3:16:4] * 14); r.append((X[2:16:4] - .55 * X[1:16:4]) * 2.2); r.append(x[:3] * 1000 * .05 * wr); r.append(x[3:6] * 5 * wr); return np.concatenate(r)
    x = np.concatenate([np.zeros(6), X0[free]]); s = least_squares(res, x, x_scale=np.concatenate([[.004] * 3, [.06] * 3, [.12] * len(free)]), max_nfev=45, diff_step=1e-3, loss='soft_l1', f_scale=3.)
    X, t, r = parts(s.x); RR, TT = H.pose(X); Q = Ro.from_rotvec(r).as_matrix() @ fr.T; w = Q @ (-c[1]) + c[0] + t; P = H.skin(RR, TT) @ Q.T + w; d = F.at(P)
    print('  %-10s %4.0f deepest %.1f mm, %d points over 2 mm, moved %.0f mm %.0f deg; pads from the gun: %s' % (log, s.cost, -d.min() * 1000, (d < -.002).sum(), np.linalg.norm(t) * 1000, np.degrees(np.linalg.norm(r)), ' '.join('%s%.0f' % (f[0], max(0, d[H.pad[f, 2]].min() * 1000)) for f in NAMES)), flush=True)
    return dict(X=X, Q=Q, w=w, P=P, cost=s.cost)


def pack(H, S):
    """for the file: the wrist (in the gun, per hand length from the palm), the frame, and every joint's turn from its parent in the hand's frame"""
    RR, _ = H.pose(S['X']); q = []
    for f in range(5):
        for k in range(3): i = 1 + f * 3 + k; A = RR[i] if k == 0 else RR[i - 1].T @ RR[i]; q.append([round(float(v), 3) for v in Ro.from_matrix(A).as_quat()])
    return q


def run(name, out=None):
    t0 = time.time(); import importlib; parts, info = gun(name); allv = np.concatenate([p[0] for p in parts.values()]); cfg = importlib.import_module('holds').HOLDS[name]; res = {}
    lo = [-.22, -.17, -.12]; hi = [.50, .20, .12]; F = Field(lo, hi); occ = np.zeros(F.n, bool)
    for n, (V, T) in parts.items():
        if name == 'shotgun' and n == 'mag': continue
        if n != 'trigger': occ |= F.solid(V, T)
    F.add(occ); tr = parts['trigger'][0]; face = np.array([tr[:, 0].max() - .002, tr[:, 1].min() * .55 + tr[:, 1].max() * .45, 0.]); print(name, 'trigger', face.round(4), '%.0fs' % (time.time() - t0), flush=True)
    for rig, f in RIGS.items():
        R = Hand(os.path.join(AS, f), '_R'); L = Hand(os.path.join(AS, f), '_L'); k = R.len / .122; r = res[rig] = {}
        S = cfg['R'](R, F, face, k); r['R'] = S[0]; r['R_trig'] = S[1]
        G = F
        if name == 'pistol':      # (the other hand holds this one too)
            G = Field(lo, hi, .0016); o2 = np.zeros(G.n, bool)
            for n, (V, T) in parts.items():
                if n != 'trigger': o2 |= G.solid(V, T)
            G.add(o2); E = G.solid(S[0]['P'], R.T, fill=False); E = E & (distance_transform_edt(E) >= 0); G.add(E)
        r['L'] = cfg['L'](L, G, face, k)
        if 'mag' in parts and name != 'shotgun':
            V, T = parts['mag']; Mf = Field(V.min(0) - .07, V.max(0) + .07); Mf.add(Mf.solid(V, T)); r['mag'] = cfg['mag'](L, Mf, V, k)
        r['_h'] = (R, L)
    def sock(H, S): return {'p': [round(float(v), 5) for v in S['w']], 'h': [round(float(v), 4) for v in S['Q'][:, 0]], 'a': [round(float(v), 4) for v in S['Q'][:, 1]], 'f': pack(H, S)}
    J = {rig: {n: sock(r['_h'][0 if n[0] == 'R' else 1], S) for n, S in r.items() if n != '_h'} | {'len': round(r['_h'][0].len, 4)} for rig, r in res.items()}
    if '--pic' in sys.argv:
        for rig, r in res.items():
            G = [p for n, p in parts.items()]; S = (224, 172, 138); S2 = (196, 140, 110); H = lambda *k: [(r[q]['P'], r['_h'][0 if q[0] == 'R' else 1].T, S if q[0] == 'R' else S2) for q in k]; o = sys.argv[sys.argv.index('--pic') + 1] + '_%s_%s' % (name, rig); l = np.array(r['L']['P'].mean(0)); z = np.array([.02, .0, 0])
            picture(o + '.png', G, H('R'), [((.1, .15, 1), .24, z), ((.3, .2, -1), .24, z), ((1, .15, .35), .24, z)]); picture(o + '_L.png', G, H('R_trig', 'L'), [((.15, .1, 1), .27, (l + z) / 2), ((-.1, .1, -1), .27, (l + z) / 2), ((1, .25, .2), .24, l), ((0, -1, .2), .27, l)])
            if 'mag' in r: picture(o + '_M.png', [parts['mag']], H('mag'), [((.15, .1, 1), .24, r['mag']['P'].mean(0)), ((-.1, .1, -1), .24, r['mag']['P'].mean(0))])
    if out: json.dump(J, open(out, 'w'))
    else: write(name, J)
    print(name, 'done %.0fs' % (time.time() - t0))


def picture(out, parts, hands, views, px=430, ext=.27):
    """a quick look: the gun grey, the hands in the skin's colour, from a few sides"""
    from PIL import Image
    sh = []
    for o, r, at in views:
        o = un(np.array(o, float)); u = np.array([0, 1., 0]) if abs(o[1]) < .9 else np.array([1., 0, 0]); rt = un(np.cross(u, o)); u = np.cross(o, rt); img = np.full((px, px, 3), 225, np.uint8); zb = np.full((px, px), -1e9); li = un(o + .5 * u + .35 * rt)
        for V, T, col in [(*q, (70, 72, 78)) for q in parts] + hands:
            Q = np.stack([(V - at) @ rt, (V - at) @ u, (V - at) @ o], 1); q = Q[T]; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; L = .30 + .7 * np.abs(n @ li); xy = np.stack([(q[..., 0] / r + .5) * px, (.5 - q[..., 1] / r) * px], -1)
            for a, z, l in zip(xy, q[..., 2], L):
                x0, y0 = np.maximum(0, np.floor(a.min(0))).astype(int); x1, y1 = np.minimum(px - 1, np.ceil(a.max(0))).astype(int)
                if x1 < x0 or y1 < y0: continue
                D = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
                if abs(D) < 1e-9: continue
                Y, X = np.mgrid[y0:y1 + 1, x0:x1 + 1]; uu = ((X - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (Y - a[0, 1])) / D; vv = ((a[1, 0] - a[0, 0]) * (Y - a[0, 1]) - (X - a[0, 0]) * (a[1, 1] - a[0, 1])) / D; zz = z[0] + uu * (z[1] - z[0]) + vv * (z[2] - z[0]); k = (uu >= 0) & (vv >= 0) & (uu + vv <= 1) & (zz > zb[y0:y1 + 1, x0:x1 + 1]); zb[y0:y1 + 1, x0:x1 + 1][k] = zz[k]; img[y0:y1 + 1, x0:x1 + 1][k] = np.clip(np.array(col) * l, 0, 255)
        sh.append(img)
    Image.fromarray(np.concatenate(sh, 1)).save(out)


def write(name, J):
    """only the JSON part of the file changes: the two sockets as nodes, the fingers in their extras"""
    p = os.path.join(AS, 'guns', name + '.glb'); b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); rest = b[20 + n:]; sc = j['scenes'][j.get('scene', 0)]; old = [i for i, o in enumerate(j['nodes']) if o.get('name', '').startswith('socket_')]
    if old: assert old == list(range(min(old), len(j['nodes']))); j['nodes'] = j['nodes'][:min(old)]; sc['nodes'] = [i for i in sc['nodes'] if i not in old]
    for s in 'RL':
        q = J['hero'][s]; h, a = np.array(q['h']), np.array(q['a']); M = np.stack([h, a, np.cross(h, a)], 1); ex = {'rigs': {r: {'len': v['len'], **{k: v[k] for k in v if k[0] == s or s == 'L' and k == 'mag'}} for r, v in J.items()}}
        sc['nodes'].append(len(j['nodes'])); j['nodes'].append({'name': 'socket_' + s, 'translation': q['p'], 'rotation': [round(float(v), 5) for v in Ro.from_matrix(M).as_quat()], 'extras': {'hold': json.dumps(ex, separators=(',', ':'))}})
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); open(p, 'wb').write(struct.pack('<III', 0x46546C67, 2, 20 + len(t) + len(rest)) + struct.pack('<II', len(t), 0x4E4F534A) + t + rest); print('written', p)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); A = sys.argv[1:]
    if '--write' in A: write(A[0], json.load(open(A[A.index('--write') + 1]))); sys.exit()      # (a result kept from --dry)
    run(A[0], A[A.index('--dry') + 1] if '--dry' in A else None)
