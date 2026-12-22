"""New fingers for the people's models (city/assets/player.glb, npc/*.glb): python3 fix_hands.py [ids]. The scans' fingers are
fused in places, so their bones pulled at each other's skin. In the near model (LOD0) of each: the old fingers are folded
back to the web between the knuckles, and four new ones made round the same 12 bones a hand (index, middle, ring, pinky
x 3; the scan's own thumb and its 3 bones stay): rings of skin, close together at the joints, each with a clean weight
from one bone to the next over the joint's width; creases, pads and a nail. The skin's colour from the hand's back.
The file is edited in place (accessors only: clips, materials and the other levels stay byte for byte)."""
import json, struct, sys, os, io, glob, math
import numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'city', 'assets')
CT = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}
FING = ['index', 'middle', 'ring', 'pinky']
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
nz = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


class Glb:
    def __init__(s, f):
        d = open(f, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; s.j = json.loads(d[20:20 + n]); s.b = bytearray(d[28 + n:])
    def raw(s, i):
        a = s.j['accessors'][i]; n = NC[a['type']]; t = CT[a['componentType']]
        if 'bufferView' not in a: return np.zeros((a['count'], n), t)
        v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); w = np.dtype(t).itemsize * n; st = v.get('byteStride', 0) or w
        return np.frombuffer(bytes(s.b[o:o + st * (a['count'] - 1) + w]) + b'\0' * (st - w), 'u1').reshape(a['count'], st)[:, :w].copy().view(t).reshape(-1, n)
    def fl(s, i):
        r = s.raw(i).astype(float); a = s.j['accessors'][i]
        return r / {5121: 255., 5123: 65535., 5120: 127., 5122: 32767.}[a['componentType']] if a.get('normalized') else r
    def put(s, i, arr, target=34962):
        """the accessor's data anew, at the end of the buffer"""
        a = s.j['accessors'][i]; t = CT[a['componentType']]
        if a.get('normalized'):
            k = {5121: 255, 5123: 65535, 5120: 127, 5122: 32767}[a['componentType']]; arr = np.round(np.asarray(arr) * k)
            if a['type'] == 'VEC4' and a['componentType'] in (5121, 5123) and a.get('_w'): arr[np.arange(len(arr)), arr.argmax(1)] += k - arr.sum(1)
        arr = np.asarray(arr).astype(t); by = arr.tobytes(); n = arr.shape[1]; w = arr.itemsize * n; pad = -w % 4
        if pad and target == 34962: by = np.concatenate([arr.view('u1').reshape(len(arr), w), np.zeros((len(arr), pad), 'u1')], 1).tobytes()
        while len(s.b) % 4: s.b += b'\0'
        v = {'buffer': 0, 'byteOffset': len(s.b), 'byteLength': len(by), 'target': target}
        if pad and target == 34962: v['byteStride'] = w + pad
        s.b += by; s.j['bufferViews'].append(v); a['bufferView'] = len(s.j['bufferViews']) - 1; a.pop('byteOffset', None); a['count'] = len(arr)
        if 'min' in a: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    def save(s, f):
        # (the views nothing uses any more dropped from the buffer)
        used = sorted({x for a in s.j['accessors'] for x in [a.get('bufferView')] + ([a['sparse']['indices']['bufferView'], a['sparse']['values']['bufferView']] if 'sparse' in a else []) if x is not None} | {i['bufferView'] for i in s.j.get('images', []) if 'bufferView' in i})
        nb = bytearray(); mp = {}; V = []
        for k in used:
            v = dict(s.j['bufferViews'][k]); o = v.get('byteOffset', 0)
            while len(nb) % 4: nb += b'\0'
            v['byteOffset'] = len(nb); nb += s.b[o:o + v['byteLength']]; mp[k] = len(V); V.append(v)
        for a in s.j['accessors']:
            a.pop('_w', None)
            if 'bufferView' in a: a['bufferView'] = mp[a['bufferView']]
            if 'sparse' in a:
                for q in ('indices', 'values'): a['sparse'][q]['bufferView'] = mp[a['sparse'][q]['bufferView']]
        for i in s.j.get('images', []):
            if 'bufferView' in i: i['bufferView'] = mp[i['bufferView']]
        while len(nb) % 4: nb += b'\0'
        s.j['bufferViews'] = V; s.j['buffers'][0]['byteLength'] = len(nb); J = json.dumps(s.j, separators=(',', ':'), ensure_ascii=False).encode()
        J += b' ' * (-len(J) % 4)
        open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(nb)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(nb), b'BIN\0') + nb)


NS = 12
def finger(H, r0, nail):
    """rings of skin round a finger. H: 4 points (the 3 joints and the tip), d: the dorsal way, r0: its half width at the
    knuckle. -> positions, faces, weights over (hand, 01, 02, 03), the vertices of the nail"""
    J, D = H; L = [np.linalg.norm(J[k + 1] - J[k]) for k in range(3)]; S = np.cumsum([0] + L); tot = S[3]
    r1, r2, r3 = r0 * .93, r0 * .85, r0 * .74; jw = r0 * .95
    ts = [-.9 * r0, -.3 * r0, .1 * L[0], .3 * L[0], .52 * L[0], .72 * L[0]] + [S[1] + jw * q for q in (-1, -.6, -.28, 0, .28, .6, 1)] + [S[1] + L[1] * .5] + [S[2] + jw * .85 * q for q in (-1, -.55, 0, .55, 1)]
    e = tot - r3 * .95; ts += [S[2] + (e - S[2]) * .72] + [e + r3 * .95 * math.sin(a) for a in np.radians([0, 25, 47, 66, 80])]
    ts = np.array(sorted(ts)); P = []; W = []; nailv = []; radii = []
    for i, t in enumerate(ts):
        k = 0 if t < S[1] else 1 if t < S[2] else 2; q = J[k] + (J[k + 1] - J[k]) * ((t - S[k]) / L[k]); ax = nz(J[k + 1] - J[k])
        d = D[k]; w = np.cross(ax, d)
        r = np.interp(t, [0, .3 * L[0], .6 * L[0], S[1], S[2], e], [r0 * 1.12, r0 * 1.09, r0 * 1.0, r1, r2, r3])
        cap = max(0., (t - e) / (r3 * .95)); r *= math.sqrt(max(.03, 1 - min(1, cap) ** 2 * .985))
        kn = math.exp(-((t - S[1]) / (jw * .75)) ** 2); dn = math.exp(-((t - S[2]) / (jw * .7)) ** 2)     # (at a joint: fuller on the back, a crease inside)
        cr = math.exp(-((t - S[1]) / (jw * .22)) ** 2) + .8 * math.exp(-((t - S[2]) / (jw * .2)) ** 2)
        pad = math.exp(-((t - (S[2] + (tot - S[2]) * .55)) / (.3 * (tot - S[2]))) ** 2) * .13 + math.exp(-((t - S[1] - L[1] * .5) / (.28 * L[1])) ** 2) * .05
        for a in range(NS):
            th = 2 * math.pi * (a + .5) / NS; c, s = math.cos(th), math.sin(th)       # (c: to the back, s: across)
            rr = r * (1 + (.075 * kn + .05 * dn) * max(0, c) ** 2 + (pad - .085 * cr) * max(0, -c) ** 1.5); f = .93 if c > 0 else .98
            if nail and S[2] + (tot - S[2]) * .42 < t < tot - r3 * .12 and c > .8: rr *= .97
            P.append(q + d * c * rr * f + w * s * rr)
            if nail and S[2] + (tot - S[2]) * .42 < t < tot - r3 * .05 and c > .8: nailv.append(len(P) - 1)
        w1 = float(sst(-.8 * r0, .55 * L[0], t)); w2 = float(sst(S[1] - jw, S[1] + jw, t)); w3 = float(sst(S[2] - jw * .85, S[2] + jw * .85, t))
        W += [[1 - w1, w1 * (1 - w2), w2 * (1 - w3), w3]] * NS
    F = []
    for i in range(len(ts) - 1):
        for a in range(NS): b = (a + 1) % NS; F += [(i * NS + a, i * NS + b, (i + 1) * NS + b), (i * NS + a, (i + 1) * NS + b, (i + 1) * NS + a)]
    n = len(P); P.append(J[3] + (J[3] - J[2]) * 0); W.append([0, 0, 0, 1]); F += [((len(ts) - 1) * NS + a, (len(ts) - 1) * NS + (a + 1) % NS, n) for a in range(NS)]
    return np.array(P), np.array(F), np.array(W), set(nailv), ts


def main(f):
    g = Glb(f); j = g.j; name = os.path.basename(f)
    if (j['asset'].get('extras') or {}).get('hands'): print(name, 'done before'); return
    nm = [n.get('name', '') for n in j['nodes']]; nd = next(n for n in j['nodes'] if n.get('name') == 'LOD0_Body' and 'skin' in n) if 'LOD0_Body' in nm else None
    sk = j['skins'][nd['skin']]; JN = [nm[k] for k in sk['joints']]; B = np.linalg.inv(g.fl(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1))
    best = None
    for p in j['meshes'][nd['mesh']]['primitives']:
        A = p['attributes']; I = g.raw(A['JOINTS_0']).astype(int); W = g.fl(A['WEIGHTS_0']); ids = [k for k, x in enumerate(JN) if x[:5] in ('index', 'middl', 'ring0', 'pinky')]
        m = (np.where(np.isin(I, ids), W, 0).sum(1) > .5).sum()
        if best is None or m > best[0]: best = (m, p)
    p = best[1]; A = p['attributes']; P = g.fl(A['POSITION']); N = g.fl(A['NORMAL']); UV = g.fl(A['TEXCOORD_0']); I = g.raw(A['JOINTS_0']).astype(int); W = g.fl(A['WEIGHTS_0']); T = g.raw(p['indices']).reshape(-1, 3).astype(int)
    mt = j['materials'][p['material']]; ti = mt.get('pbrMetallicRoughness', {}).get('baseColorTexture'); img = None
    if ti:
        tx = j['textures'][ti['index']]; src = tx.get('source', (tx.get('extensions') or {}).get('EXT_texture_webp', {}).get('source')); v = j['bufferViews'][j['images'][src]['bufferView']]; o = v.get('byteOffset', 0)
        img = np.asarray(Image.open(io.BytesIO(bytes(g.b[o:o + v['byteLength']]))).convert('RGB')).astype(float)
    col = lambda uv: img[np.clip((np.mod(uv[:, 1], 1) * img.shape[0]).astype(int), 0, img.shape[0] - 1), np.clip((np.mod(uv[:, 0], 1) * img.shape[1]).astype(int), 0, img.shape[1] - 1)]
    jn = lambda n: JN.index(n); hw = lambda n: np.where(I == jn(n), W, 0).sum(1)
    aP, aN, aUV, aI, aW, aT = [], [], [], [], [], []; base = len(P); rep = []
    P2, W2, I2 = P.copy(), W.copy(), I.copy()
    for sd in 'LR':
        hb = jn('hand_' + sd); hp = B[hb][:3, 3]; FJ = []
        for fn in FING:
            b = [jn('%s0%d_%s' % (fn, k, sd)) for k in (1, 2, 3)]; J3 = [B[k][:3, 3] for k in b]
            own = np.where(np.isin(I, b), W, 0).sum(1) > .5; ax = nz(J3[2] - J3[1]); L2 = np.linalg.norm(J3[2] - J3[1])
            tip = np.percentile((P[own] - J3[2]) @ ax, 99) if own.sum() > 5 else L2 * .9; tip = float(np.clip(tip, .8 * L2, 1.25 * L2))
            J4 = J3 + [J3[2] + ax * tip]; D = []
            for k in range(3):
                a = nz(J4[k + 1] - J4[k]); x = B[b[k]][:3, 0]; d = -np.cross(x, a); d = nz(d - a * (d @ a)); D.append(d)      # (they close by turning about their own +x, as in the clips: this is the back)
            FJ.append((b, J4, D))
        K = np.array([q[1][0] for q in FJ]); sp = np.linalg.norm(np.diff(K, axis=0), axis=1); s0 = float(np.median(sp))
        # (the knuckles' real width: across the skin at them; a finger's share of it)
        a0 = nz(FJ[1][1][1] - FJ[1][1][0]); x0 = K[0] - K[3]; x0 = nz(x0 - a0 * (x0 @ a0)); hm = np.where(np.isin(I, [hb] + [k for q in FJ for k in q[0]]), W, 0).sum(1) > .8
        Lm = np.linalg.norm(FJ[1][1][3] - K[1]); qd = P - K.mean(0); bnd = hm & (np.abs(qd @ a0) < .16 * Lm); wd = np.percentile(qd[bnd] @ x0, 97) - np.percentile(qd[bnd] @ x0, 3)
        s0 = float(np.clip(wd / 4.05, .235 * Lm, .30 * Lm))
        # the old fingers folded back to the web, and weighted anew
        s4 = np.zeros(len(P))
        for b, _, _ in FJ: s4 += np.where(np.isin(I, b), W, 0).sum(1)
        th = [jn('thumb0%d_%s' % (k, sd)) for k in (1, 2, 3)]; tw = np.where(np.isin(I, th), W, 0).sum(1); sel = np.where((s4 > .02) & (tw < .5))[0]
        for i in sel:
            q = P[i]; c = []
            for k, (b, J4, D) in enumerate(FJ):
                a = nz(J4[1] - J4[0]); t = (q - J4[0]) @ a; lat = np.linalg.norm(q - J4[0] - a * t)
                # (the lateral distance to the whole finger: they fan out)
                if t > np.linalg.norm(J4[1] - J4[0]): a2 = nz(J4[3] - J4[1]); t2 = (q - J4[1]) @ a2; lat = np.linalg.norm(q - J4[1] - a2 * t2)
                c.append((lat, k, t, a))
            c.sort(key=lambda x: x[0]); lat, k, t, a = c[0]; b, J4, D = FJ[k]; L0 = np.linalg.norm(J4[1] - J4[0]); web = .1 * L0
            if s4[i] > .3 and t > web:
                r = q - J4[0] - a * t if t < L0 else q - J4[1] - nz(J4[3] - J4[1]) * ((q - J4[1]) @ nz(J4[3] - J4[1]))
                rl = np.linalg.norm(r); lim = s0 * .47; r = r * min(1, lim / (rl + 1e-9)); u = min(1, (t - web) / L0)
                P2[i] = J4[0] + a * (web - .0 * u) + r * (1 - .55 * u); t = web
            elif s4[i] > .3 and t > web - .55 * s0:      # (the skin before it drawn in round the finger's root)
                r = q - J4[0] - a * t; rl = np.linalg.norm(r); u = float(sst(web - .55 * s0, web, t)); P2[i] = q - r * (u * (1 - min(1, s0 * .5 / (rl + 1e-9))))
            w1 = float(sst(-.4 * s0, .55 * L0, t)); d2, k2 = c[1][0], c[1][1]; mix = .5 * max(0., 1 - max(0., d2 - lat) / (s0 * .45))
            w1 = w1 if s4[i] > .15 else min(w1, s4[i]); I2[i] = [hb, b[0], FJ[k2][0][0], hb]; W2[i] = [1 - w1, w1 * (1 - mix), w1 * mix, 0]
        # the thumb: its own bones and the hand's only
        for i in np.where(tw > .02)[0]:
            keep = np.isin(I[i], th + [hb]); ww = np.where(keep, W[i], 0)
            if tw[i] > .5 and ww.sum() > .3: W2[i] = ww / ww.sum(); I2[i] = np.where(keep, I[i], hb)
        # the colour: a patch of the hand's back near the knuckles, as the skin round the fingers' roots
        a0 = nz(FJ[1][1][1] - FJ[1][1][0]); d0 = FJ[1][2][0]; tt = (P - K.mean(0)) @ a0; near = (np.linalg.norm(P - K.mean(0), axis=1) < 3.2 * s0) & (hw('hand_' + sd) + s4 > .7)
        tri = [t for t in T if near[t].all() and (N[t].mean(0) @ d0) > .55 and tt[t].max() < .2 * s0 and np.ptp(UV[t], axis=0).max() < .08]
        if img is not None and tri:
            C = col(np.array([UV[t].mean(0) for t in tri])); med = np.median(C, 0); ar = np.array([abs(np.linalg.det([UV[t[1]] - UV[t[0]], UV[t[2]] - UV[t[0]]])) for t in tri])
            t0 = tri[int(np.argmin(np.linalg.norm(C - med, axis=1) - 14 * np.sqrt(ar / ar.max())))]
        else: t0 = tri[0] if tri else T[0]
        uvt = UV[t0]; cen = uvt.mean(0)
        fv = np.where(s4 > .5)[0]; nuv = cen
        if img is not None and len(fv): C = col(UV[fv]); lum = C @ [.3, .59, .11]; nuv = UV[fv[np.argsort(lum)[int(len(lum) * .93)]]]
        for k, (b, J4, D) in enumerate(FJ):
            r0 = s0 * [.475, .485, .46, .40][k]; Q, F, w4, nail, ts = finger((J4, D), r0, True)
            # (for the game: the ball of the fingertip, in the last bone's own frame, and its radius)
            rb = r0 * .74 * .93; cb = np.linalg.inv(B[b[2]]) @ np.append(J4[3] - nz(J4[3] - J4[2]) * rb, 1); nn = j['nodes'][sk['joints'][b[2]]]
            nn.setdefault('extras', {}).update(tip=[round(float(x), 5) for x in cb[:3]], tipR=round(rb, 5))
            o = base + sum(len(x) for x in aP)
            # (faces out: the winding the old mesh has)
            fn = np.zeros_like(Q); cr = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); ctr = np.zeros_like(Q)
            mid = Q[F].mean(1); axp = np.array([J4[0] + nz(J4[3] - J4[0]) * ((m - J4[0]) @ nz(J4[3] - J4[0])) for m in mid])
            if ((mid - axp) * cr).sum() < 0: F = F[:, ::-1]; cr = -cr
            for c_ in range(3): np.add.at(fn, F[:, c_], cr)
            fn = nz(fn); ix = np.arange(len(Q)); ang = (ix % NS) / NS * 2 * math.pi; al = (ix // NS) / len(ts)
            uv = cen + (uvt[0] - cen) * (.42 * np.sin(ang))[:, None] + (uvt[1] - cen) * (.42 * (al * 2 - 1))[:, None]
            # (the nail: its own faces, on the lightest skin)
            nf = np.array([all(int(q) in nail for q in t) for t in F]); vs = sorted({int(q) for t in F[nf] for q in t}); mp = {v: len(Q) + i for i, v in enumerate(vs)}
            F = np.array([[mp[int(q)] for q in t] if n_ else t for t, n_ in zip(F, nf)])
            Q = np.concatenate([Q, Q[vs] + fn[vs] * r0 * .02]); fn = np.concatenate([fn, fn[vs]]); w4 = np.concatenate([w4, w4[vs]]); uv = np.concatenate([uv, np.repeat(nuv[None], len(vs), 0)])
            aP.append(Q); aN.append(fn); aUV.append(uv); aI.append(np.repeat([[hb] + b], len(Q), 0)); aW.append(w4); aT.append(F + o)
        rep.append((sd, len(sel), round(s0 * 1000, 1), [round(float(np.linalg.norm(x[1][3] - x[1][0])) * 1000) for x in FJ]))
    n = sum(len(x) for x in aP); ext = {'POSITION': aP, 'NORMAL': aN, 'TEXCOORD_0': aUV, 'JOINTS_0': aI, 'WEIGHTS_0': aW}
    # the folded skin's normals again
    ch = np.where(np.abs(P2 - P).max(1) > 1e-6)[0]; cr = np.cross(P2[T[:, 1]] - P2[T[:, 0]], P2[T[:, 2]] - P2[T[:, 0]]); fn = np.zeros_like(P)
    for c_ in range(3): np.add.at(fn, T[:, c_], cr)
    ok = np.linalg.norm(fn[ch], axis=1) > 1e-12; N2 = N.copy(); N2[ch[ok]] = nz(fn[ch[ok]])
    # (an accessor another primitive uses too is copied first)
    use = {}
    for m in j['meshes']:
        for q in m['primitives']:
            for x in list(q['attributes'].values()) + [y for t in q.get('targets', []) for y in t.values()] + [q['indices']]: use[x] = use.get(x, 0) + 1
    def own(i):
        if use[i] > 1: use[i] -= 1; j['accessors'].append(json.loads(json.dumps(j['accessors'][i]))); return len(j['accessors']) - 1
        return i
    cur = {'POSITION': P2, 'NORMAL': N2, 'TEXCOORD_0': UV, 'JOINTS_0': I2, 'WEIGHTS_0': W2}
    for k in list(A):
        A[k] = own(A[k]); a = j['accessors'][A[k]]
        if k == 'WEIGHTS_0': a['_w'] = 1
        if k in cur: g.put(A[k], np.concatenate([cur[k]] + ext[k]))
        else:
            old = g.fl(A[k]); g.put(A[k], np.concatenate([old, np.repeat(old[np.argmax(hw('hand_R'))][None], n, 0)]))
    for t in p.get('targets', []):
        for k in t:
            t[k] = own(t[k]); a = j['accessors'][t[k]]
            if 'sparse' in a and 'bufferView' not in a: a['count'] = base + n
            elif 'sparse' in a: sp_ = a.pop('sparse'); g.put(t[k], np.concatenate([g.fl(t[k]), np.zeros((n, 3))])); a['sparse'] = sp_
            else: g.put(t[k], np.concatenate([g.fl(t[k]), np.zeros((n, 3))]))
    p['indices'] = own(p['indices']); ia = j['accessors'][p['indices']]
    if base + n > 65535: ia['componentType'] = 5125
    g.put(p['indices'], np.concatenate([T] + aT).reshape(-1, 1), 34963)
    j['asset'].setdefault('extras', {})['hands'] = 1; g.save(f); print(name, rep, '+%d vertices' % n, os.path.getsize(f) // 1024, 'KB')


ids = sys.argv[1:] or ['player'] + sorted(os.path.basename(x)[:-4] for x in glob.glob(R + '/npc/*.glb'))
for i in ids: main(os.path.join(R, 'player.glb' if i == 'player' else 'npc/%s.glb' % i))
