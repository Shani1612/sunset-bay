#!/usr/bin/env python3
# swimwear for the street people, cut from their own bodies in city/assets/people/parts.bin (so that it fits every build and moves with the skin):
# women: a one-piece, a bikini top and briefs; men: swimming trunks, from the shorts' cut. Each plain and with the shirt atlas's printed flowers.
# Run: python blender/people/swim.py   (numpy; run again it starts from the parts without them)
import json, struct, os, numpy as np
F_ = os.path.dirname(os.path.abspath(__file__)) + '/../../city/assets/people/parts.bin'
raw = open(F_, 'rb').read(); n = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n]); buf = bytearray(raw[4 + n:])
if H.get('swim'): buf = buf[:H['swim']]
NEW = ('onepiece', 'onepieceF', 'bikini', 'bikiniF', 'briefs', 'briefsF', 'trunks', 'trunksF')
for s in 'MF':
    for k in NEW: H[s]['parts'].pop(k, None)
H['swim'] = len(buf); CW = dict(jersey=(0, .13), poplin=(2, .14)); PLAIN, FLOWER = (.4515, .285, .045, .19), (.75, .75, .25, .25)      # (in the atlas: a blank piece of the trousers' tile; the flowered shirt's tile)
def get(t, o, k): return np.frombuffer(bytes(buf[o:o + k * np.dtype(t).itemsize]), t).copy()
def put(a):
    while len(buf) % 4: buf.append(0)
    k = np.ascontiguousarray(a).tobytes()
    if k in SEEN: return SEEN[k]
    SEEN[k] = o = len(buf); buf.extend(k); return o
SEEN = {}       # (the flowered one is the plain one with other places in the picture)
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def nor(P, F):
    N = np.zeros_like(P); c = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    for i in range(3): np.add.at(N, F[:, i], c)
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
class Mesh:
    def __init__(s, X, e):     # (one vertex a place: the body's are doubled along its picture's seams)
        nv = e['nv']; P = get('<i2', e['P'], nv * 3).reshape(-1, 3); u, ix, inv = np.unique(P, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
        s.P = u / 16000.; s.F = inv[get('<u2', e['I'], e['nf'] * 3).reshape(-1, 3)]; S, W = get('u1', e['S'], nv * 4).reshape(-1, 4)[ix], get('u1', e['W'], nv * 4).reshape(-1, 4)[ix]
        s.W = np.zeros((len(u), len(X['bones']))); [np.add.at(s.W, (np.arange(len(u)), S[:, j]), W[:, j] / 255.) for j in range(4)]
        s.D = np.stack([get('i1', o, nv * 3).reshape(-1, 3)[ix] * d if o else np.zeros((len(u), 3)) for o, d in zip(e['D'], e['ds'])]); s.f0 = s.F
    def clip(s, f):            # (what has f > 0, the triangles cut along it)
        P, W, D, mk, F = list(s.P), list(s.W), list(s.D.transpose(1, 0, 2)), {}, []
        def cut(a, b):
            k = (min(a, b), max(a, b))
            if k not in mk: a, b = k; w = np.clip(f[a] / (f[a] - f[b]), .02, .98); mk[k] = len(P); P.append(P[a] * (1 - w) + P[b] * w); W.append(W[a] * (1 - w) + W[b] * w); D.append(D[a] * (1 - w) + D[b] * w)
            return mk[k]
        for q in s.F:
            o = []
            for i in range(3):
                a, b = q[i], q[(i + 1) % 3]
                if f[a] > 0: o.append(a)
                if (f[a] > 0) != (f[b] > 0): o.append(cut(a, b))
            F += [[o[0], o[i], o[i + 1]] for i in range(1, len(o) - 1)]
        F = np.array(F); us, inv = np.unique(F, return_inverse=True); s.P, s.W, s.D, s.F = np.array(P)[us], np.array(W)[us], np.array(D)[us].transpose(1, 0, 2), inv.reshape(-1, 3); return s
    def edge(s):
        E = {}
        for a, b, c in s.F:
            for p, q in ((a, b), (b, c), (c, a)): k = (min(p, q), max(p, q)); E[k] = None if k in E else (p, q)
        return [v for v in E.values() if v]
    def soften(s, k):          # (cloth spans the hollows; its edge is drawn smooth along itself)
        nb = [set() for _ in s.P]; ed = s.edge(); eb = {}
        for q in s.F:
            for i in q: nb[i].update(q)
        for a, b in ed: eb.setdefault(a, []).append(b); eb.setdefault(b, []).append(a)
        for _ in range(k):
            M = np.array([s.P[eb[i] if i in eb else list(nb[i])].mean(0) for i in range(len(s.P))]); s.P += (M - s.P) * .5
        return s
    def out(s, d, rim):        # (off the skin, and the cloth's thickness turned in at the edge)
        s.P = s.P + nor(s.P, s.F) * (d if np.isscalar(d) else d[:, None]); N = nor(s.P, s.F); ed = s.edge(); vs = sorted({i for e in ed for i in e}); n0 = len(s.P); ix = {v: n0 + i for i, v in enumerate(vs)}
        s.P = np.concatenate([s.P, s.P[vs] - N[vs] * rim]); s.W = np.concatenate([s.W, s.W[vs]]); s.D = np.concatenate([s.D, s.D[:, vs]], 1); s.F = np.concatenate([s.F, np.array([t for a, b in ed for t in ((b, a, ix[a]), (b, ix[a], ix[b]))])]); return s
def save(X, name, kind, bit, L):     # L: a mesh for each distance
    for suf, tl in (('', PLAIN), ('F', FLOWER)):
        lod = []
        for m in L:
            c = np.array([0, 0, m.P[:, 2].mean()]); a = np.arctan2(m.P[:, 0], m.P[:, 2] - c[2]); t = a[m.F]; t = np.where(t - t[:, :1] > np.pi, t - 2 * np.pi, np.where(t - t[:, :1] < -np.pi, t + 2 * np.pi, t))
            y1 = m.P[:, 1].max(); r = .148; U = np.stack([np.clip(.5 + t * r, .004, .996), np.clip((y1 - m.P[:, 1][m.F]) * .95 + .03, .004, .996)], -1); uq = np.round(U * 65535).astype(int).reshape(-1, 2); un, inv = np.unique(np.concatenate([m.F.reshape(-1, 1), uq], 1), axis=0, return_inverse=True); vi = un[:, 0]; ix = inv.reshape(-1, 3); U = np.array(tl[:2]) + U * np.array(tl[2:])
            A3 = np.linalg.norm(np.cross(m.P[m.F[:, 1]] - m.P[m.F[:, 0]], m.P[m.F[:, 2]] - m.P[m.F[:, 0]]), axis=1); e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); g = au > 1e-12
            cell, cw = CW['jersey' if kind == 'top' or name == 'briefs' else 'poplin']; w4 = np.argsort(-m.W, 1)[:, :4]; ww = np.take_along_axis(m.W, w4, 1); ww /= ww.sum(1, keepdims=True); wq = np.floor(ww * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); N = nor(m.P, m.F)
            e = dict(nv=len(vi), nf=len(ix), P=put((m.P[vi] * 16000).round().astype('<i2')), N=put((N[vi] * 127).round().astype('i1')), U=put(np.round((np.array(tl[:2]) + un[:, 1:] / 65535 * np.array(tl[2:])) * 65535).astype('<u2')), I=put(ix.astype('<u2')), S=put(w4[vi].astype('u1')), W=put(wq[vi].astype('u1')), B=0, rep=round(min(250., float(np.sqrt(np.median(A3[g] / au[g]))) / cw), 2), D=[], ds=[])
            for d in m.D:
                q = float(abs(d).max())
                if q < 4e-4: e['D'].append(0); e['ds'].append(0)
                else: e['D'].append(put((d[vi] / q * 127).round().astype('i1'))); e['ds'].append(q / 127)
            lod.append(e)
        X['parts'][name + suf] = dict(kind=kind, bit=bit, cell=cell, lod=lod); print(name + suf, [(e['nv'], e['nf'], e['rep']) for e in lod])
def hide(X, bit, fs):          # (the skin wholly under it)
    for e, f in zip(X['parts']['body']['lod'], fs):
        P = get('<i2', e['P'], e['nv'] * 3).reshape(-1, 3) / 16000.; I = get('<u2', e['I'], e['nf'] * 3).reshape(-1, 3); B = get('<u4', e['B'], e['nf']) & ~np.uint32(1 << bit); h = f(P, e)[I].min(1) > .010
        B[h] |= np.uint32(1 << bit); buf[e['B']:e['B'] + 4 * e['nf']] = B.astype('<u4').tobytes(); print('  hides', int(h.sum()), 'of', e['nf'])
# ---- the women's: lengths in metres on the body as it stands (1.75 m; the hips' joints at 0.90, the bust at about 1.27)
X = H['F']; armb = [i for i, b in enumerate(X['bones']) if b[:8] in ('upperarm', 'lowerarm') or b[:4] in ('hand', 'inde', 'midd', 'ring', 'pink', 'thum')]
arm = lambda W: W[:, armb].sum(1)
def body(P, W, top, back, low):      # (top: the neckline's height in front; back: behind; low: the lower edge, None: down to the legs)
    x, y, z = abs(P[:, 0]), P[:, 1], P[:, 2]; fr = sm(-.02, .05, z - .02); q = np.clip(x / .078, 0, 1)
    nk = top + .10 * q ** 3; bk = back + .16 * q ** 4; t = nk * fr + bk * (1 - fr); t = np.where(x > .078, 9., t); side = np.interp(x, [.112, .125, .15, .19], [1.52, 1.335, 1.262, 1.205]); t = np.minimum(t, np.where(x > .112, side, 9.))
    f = np.minimum(t - y, (.45 - arm(W)) * .25)
    if low is None:
        s = np.clip((x - .036) / .125, 0, 1.3); leg = .796 + (.150 * s ** .85) * fr + (.105 * s ** 1.5) * (1 - fr); f = np.minimum(f, y - leg)
    else: f = np.minimum(f, y - low)
    return f
def brief(P, W):
    x, y, z = abs(P[:, 0]), P[:, 1], P[:, 2]; fr = sm(-.02, .05, z - .02); s = np.clip((x - .036) / .125, 0, 1.3); leg = .796 + (.120 * s ** .85) * fr + (.080 * s ** 1.5) * (1 - fr)
    return np.minimum(np.minimum(.975 + .012 * (1 - fr) - .012 * np.exp(-(x / .06) ** 2) * fr - y, y - leg), (.45 - arm(W)) * .25)
bod = [Mesh(X, e) for e in X['parts']['body']['lod']]
if __name__ == '__main__':
    z = bod[0].P[(abs(bod[0].P[:, 0]) < .12)]; b = z[z[:, 2].argmax()]; print('bust', b.round(3))
def cutter(fn): return lambda P, e: fn(P, (lambda S, W: (lambda R: ([np.add.at(R, (np.arange(len(P)), S[:, j]), W[:, j] / 255.) for j in range(4)], R)[1])(np.zeros((len(P), len(X['bones'])))))(get('u1', e['S'], e['nv'] * 4).reshape(-1, 4), get('u1', e['W'], e['nv'] * 4).reshape(-1, 4)))
for name, kind, bit, fn in (('onepiece', 'top', 27, lambda P, W: body(P, W, 1.262, 1.16, None)), ('bikini', 'top', 28, lambda P, W: body(P, W, 1.268, 1.205, 1.145)), ('briefs', 'bottom', 29, brief)):
    L = []
    for i, e in enumerate(X['parts']['body']['lod']): m = Mesh(X, e); m.clip(fn(m.P, m.W)).soften(5 if not i else 1).out(.0045, .004); L.append(m)
    save(X, name, kind, bit, L); hide(X, bit, [cutter(fn)] * 2)
# ---- the men's trunks: the shorts, cut higher over the knee
X = H['M']; CUT = .695; L = []
for i, e in enumerate(X['parts']['shorts']['lod']): m = Mesh(X, e); m.clip(m.P[:, 1] - CUT).out(.001, .004); L.append(m)
save(X, 'trunks', 'bottom', 21, L); sb = X['parts']['shorts']['bit']
for e in X['parts']['body']['lod']:
    P = get('<i2', e['P'], e['nv'] * 3).reshape(-1, 3) / 16000.; I = get('<u2', e['I'], e['nf'] * 3).reshape(-1, 3); B = get('<u4', e['B'], e['nf']) & ~np.uint32(1 << 21); h = ((B >> sb) & 1 == 1) & (P[:, 1][I].min(1) > CUT + .012); B[h] |= np.uint32(1 << 21); buf[e['B']:e['B'] + 4 * e['nf']] = B.astype('<u4').tobytes(); print('  hides', int(h.sum()))
j = json.dumps(H, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); open(F_, 'wb').write(struct.pack('<I', len(j)) + j + bytes(buf)); print('parts.bin', round((len(j) + len(buf)) / 1e6, 2), 'MB, was', round(len(raw) / 1e6, 2))
