"""The car as a computer sees it close by: CAR=city python car/full.py -> city/assets/car/<car>_full.glb. The real parts of <car>_parts.glb, each thinned by no more than a
fraction of a millimetre outside (more where little shows), and put together by how they are drawn, so that a car of 600 parts takes about 15 draws:
Paint, Solid (every plain material: its colour, metalness and roughness on the points), Glass, Lamps, Dials. Nodes: <car>_body, _doorFL, _doorFR, _doorRL, _doorRR, _gate,
_hood (all in the car's own place, their hinges in the body's extras: joints), _bay (the engine, seen when the bonnet is open), _steer, _wheel (the left front one), _hub (what turns with it but does not spin), _taxi."""
import os, sys, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
from spec import CAR, HATCH
from build import RAW
from materials import M as MT
from lods import read, thin, extras
import pack
NAME = 'hatch' if HATCH else CAR; OUT = os.path.join(HERE, '..', 'city', 'assets', 'car', NAME + '_full.glb')
LAMP = {'L_drl': (1, 0, 0, 0), 'L_low': (0, 1, 0, 0), 'L_high': (0, 1, 0, 1), 'L_tail': (1, 0, 0, 0), 'L_brake': (0, 1, 0, 0), 'L_indL': (0, 0, 1, 0), 'L_indR': (0, 0, 1, 0), 'L_rev': (1, 1, 1, 0), 'reflector_low': (0, .10, 0, 0), 'reflector_high': (0, .10, 0, 1)}   # what shines when: day light or tail, beam or brake, indicator (all: reverse); the last: the high beam only
FACE = {'dial_speed': (0, 0), 'dial_rpm': (1, 0), 'trip': (0, 1), 'screen': (1, 1)}
SKIN = {'grain': 1, 'leather': 2, 'fabric': 3, 'carpet': 4, 'brushed': 5, 'cast': 6}      # the square of skins.jpg (skins.py) + 1, sixteenths; 0: smooth
SKIN_OF = dict(headliner=7, belt=3, foil=6, fins=5, satin=5, alu=5, disc_face=5, spring=0, line=0)
JOINT = {'door_FL_hinge': '_doorFL', 'door_FR_hinge': '_doorFR', 'door_RL_hinge': '_doorRL', 'door_RR_hinge': '_doorRR', 'body/tailgate_hinge': '_gate', 'body/hood_hinge': '_hood'}   # what opens: each its own node, about its hinge
BAY = ('/engine', 'bonnet_strut', 'hood_inner', 'body/bay')                             # seen only under the open bonnet: _bay, its parts thinned far more
UNDER = ('chassis', 'suspension', 'exhaust', 'drivetrain', 'rear_axle', 'rear_links', 'upper_arm', 'lower_arm', 'strut', 'spring', 'damper', 'stabilizer', 'rear_lower', 'rear_knuckle', 'upright', 'frame')
INSIDE = ('trim', 'dash', 'console', 'seat', 'rear_seat', 'third_seat', 'pedals', 'steering', 'belts')
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)])


def slack(name, chain):
    """How far a thinned surface may stray, m."""
    top = name.split('/')[0]
    if top.startswith('wheel_'): return .0005 if 'tyre' not in name and 'tire' not in name else .0009
    if top.startswith(UNDER) or top.startswith('brake_hose'): return .003
    if name.endswith('/housing') or 'speaker' in name: return .0035
    if any(k in name for k in ('side_frame', 'tailgate_inner', 'liner', 'spring', 'gate_seal', 'heater', 'bond', 'door_seal')): return .0025
    if 'brake_disc' in name or '_frit' in name: return .0012
    if name.startswith('door_') and any(k in name for k in ('inner', 'latch', 'regulator', 'beam', 'hinge')): return .0016
    if name.startswith(('body/', 'glass/', 'headlamp', 'taillamp', 'foglamp')) or '/outer' in name or '/handle' in name or 'mirror' in name: return .00045 if 'inner' not in name and 'liner' not in name else .0015
    return .0010


def moves(a): return 'axis' in a[2] or bool(a[2].get('slide'))


def joints(at, mid):
    """Every door, the boot and the bonnet: hinge, axis, how far it opens (a sliding door: which way and how far), game axes."""
    J = {}
    for n, node in JOINT.items():
        if n not in at or not moves(at[n]): continue   # (the van's left side is a fixed panel)
        o, _, x = at[n]; j = dict(p=[round(float(z), 4) for z in o - mid])
        if x.get('slide'): j['slide'] = [round(float(z), 4) for z in x['slide']]
        else: j.update(a=[round(float(z), 4) for z in x['axis']], open=round(float(x['open']), 3))
        J[node[1:]] = j
    return J


def in_gaps(P, mid):
    """The skin's points that look across a shut line at another panel's edge: in the shade (the sun drew them as a pale dashed line between the doors)."""
    from scipy.spatial import cKDTree
    S_ = [p for p in P if p['mat'] in ('paint', 'gloss_black') and (p['name'].startswith('body/') or p['name'].startswith('door_')) and 'mirror' not in p['name'] and 'handle' not in p['name']]
    V = np.vstack([p['v'] for p in S_]) - mid; N = np.vstack([p['n'] for p in S_]); K = cKDTree(V)
    def shade(v, n):
        d, i = K.query(v, 40, distance_upper_bound=.022); ok = np.isfinite(d); i = np.where(ok, i, 0); w = V[i] - v[:, None]; a = np.einsum('ijk,ik->ij', w, n); return (ok & (a > .0006) & (a < .0085) & (np.einsum('ijk,ik->ij', N[i], n) < -.3)).any(1) & (v[:, 1] < V[:, 1].max() - .11)      # (not on the roof: its joints are filled)
    return shade


def main():
    P, at, _ = read(RAW, True); body = np.vstack([p['v'] for p in P if p['name'].startswith('body/') and not any(k in p['name'] for k in ('antenna', 'plate'))]); z0, z1 = body[:, 2].min(), body[:, 2].max(); mid = np.array([0, 0, (z0 + z1) / 2])
    pos = lambda n: at[n][0] - mid; hinge = pos('door_FL_hinge') * [1, 0, 1]; sc = pos([n for n in at if n.startswith('steering/wheel')][0]); wc = pos('wheel_FL'); G = {}; B = {}; before = after = 0; gap = in_gaps(P, mid); dark = spk = 0
    from scipy.spatial import cKDTree
    memo = {}

    def allskin(k):
        if k not in memo: q_ = [p for p in P if p['mat'] == 'paint' and (not k or p['name'].split('/')[0] == k) and 'handle' not in p['name']]; memo[k] = (cKDTree(np.vstack([p['v'] for p in q_]) - mid), np.vstack([p['n'] for p in q_]))
        return memo[k]

    for p in P:
        name, mat, ch = p['name'], p['mat'], p['chain']; mat = 'plastic_sm' if mat == 'gloss_black' and 'window_trim' in name else mat; m = MT[mat] if mat in MT else {}      # (the windows' frames are satin black: glossy ones drew the sky as a pale ragged line seen along the car)
        if name.startswith('handbrake_cable') or any(k in name for k in ('spare_wheel', 'plate/', 'plate_')) and 'exhaust' not in name and 'plate_lamp' not in name or mat in ('plate', 'plate_blue', 'ink'): continue
        bay = ('engine' in ch or name.startswith('engine') or any(k in name for k in BAY)) and 'exhaust' not in name; jt = next((JOINT[c] for c in ch if c in JOINT and moves(at[c])), None)
        if any(c in ('wheel_FR', 'wheel_RL', 'wheel_RR', 'upright_FR') for c in ch) and any(c.startswith('wheel_') for c in ch): continue
        if name.startswith('taxi') and (HATCH or CAR != 'wagon'): continue
        v, n, t, ad, uv = p['v'] - mid, p['n'], p['t'], p['ad'], p['uv']; ext = np.ptp(v, 0).max()
        if np.linalg.norm(np.ptp(v, 0)) < (.045 if bay else .010 if name.startswith(('body', 'door', 'head', 'tail', 'dash', 'glass')) else .022): continue
        before += len(t); node, off = ('_wheel', wc) if 'wheel_FL' in ch else ('_hub', wc) if 'upright_FL' in ch and not name.startswith(('lower_arm', 'upper_arm', 'strut')) else (None, 0) if 'upright_FR' in ch and not name.startswith(('lower_arm', 'upper_arm', 'strut')) else ('_steer', sc) if any(c.startswith('steering/wheel') for c in ch) else (jt, 0) if jt else ('_bay', 0) if bay else ('_taxi', 0) if name.startswith('taxi') else ('_body', 0)
        if node is None: continue
        q = np.unique(np.column_stack([np.round(v * 5e4), np.round(n * 40)]).astype(np.int64), axis=0, return_index=True, return_inverse=True); i, j = q[1], q[2].ravel(); v, n = v[i], n[i]; ad = ad[i]; uv = None if uv is None else uv[i]; t = j[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
        if mat not in FACE and len(t) > 24:
            e = (.004 if bay else slack(name, ch)) / max(ext, 1e-3); t = thin(t, v, n, 0, e, .15 if mat == 'paint' else .04 if mat in ('gloss_black', 'glass', 'glass_tint', 'glass_dark') else .02, 0)
        if not len(t): continue
        inn = name.startswith('trim/') or name.startswith('door') and any(q_ in name for q_ in ('/inner', '/card'))
        if inn or mat in ('paint_in', 'dash_low') and name.startswith(('door', 'body/')):      # (the skin's back and the frames behind it stay 5 mm in: closer they came through the paint as hairlines and specks once each side was thinned on its own)
            sk = allskin(name.split('/')[0]) if not name.startswith('trim/') else allskin(''); d, w = sk[0].query(v); w_ = sk[1][w]; dv = v - sk[0].data[w]; h_ = np.einsum('ij,ij->i', dv, w_); lat = np.linalg.norm(dv - h_[:, None] * w_, axis=1); in_, near = (.015, .06) if 'cargo' in name else (.005, .012); v = np.where(((h_ > -in_) & (h_ < (.03 if inn else .003)) & (lat < near))[:, None], v - w_ * (h_ + in_)[:, None], v)
        u, k = np.unique(t.ravel(), return_inverse=True); t = k.reshape(-1, 3); v, n, ad = v[u], n[u], ad[u]; after += len(t); B[name.split('/')[0] + '/' + (name.split('/') + [''])[1] + ' ' + mat] = B.get(name.split('/')[0] + '/' + (name.split('/') + [''])[1] + ' ' + mat, 0) + len(t); N = len(v); one = np.ones((N, 1))
        kind = 'Paint' if mat == 'paint' else 'Glass' if m.get('glass') else 'Dials' if mat in FACE or m.get('face') else 'Lamps' if mat in LAMP else 'Solid'; a = {}
        if kind == 'Dials' and mat not in FACE: kind = 'Solid'; m = MT['taxi']
        if kind == 'Dials': c, r = FACE[mat]; w = uv[u] + .5; a['TEXCOORD_0'] = np.column_stack([(c + w[:, 0]) / 2, (r + w[:, 1]) / 2])        # flipY off in the game, as every glTF picture
        elif kind == 'Lamps': a['_COL'] = np.tile(np.array(LAMP[mat], float), (N, 1)); a['_MR'] = np.tile(np.r_[np.sqrt(lin(m['c'])), m['m']], (N, 1))
        elif kind == 'Paint': a['_COL'] = np.column_stack([ad[:, 1:2], 0 * one, 0 * one, ad[:, :1]]); q = gap(v, n); dark += int(q.sum())     # (road dust, -, -, shade)
        else: a['_COL'] = np.column_stack([np.tile(np.sqrt(lin('#430508' if mat == 'reflex_red' else m['c'])), (N, 1)), ad[:, :1] if kind == 'Solid' else one * m['op']]); a['_MR'] = np.column_stack([one * m['m'], one * m['r'], one * SKIN_OF.get(mat, SKIN.get(m.get('tex'), 0)) / 16., ad[:, 1:2] if kind == 'Solid' else 0 * one]); a['_COL'][:, :3] = -1 if mat == 'paint_in' else a['_COL'][:, :3]
        if kind == 'Solid' and name.startswith('chassis') and v[:, 1].mean() < .40: a['_COL'][:, 3] = np.minimum(a['_COL'][:, 3], .16)      # (the floor's own parts: no sun comes there; it drew a row of sparks under the sill)
        if kind == 'Paint' and mat == 'paint':      # (a wide flat face keeps its own light where one of its points belongs to a crease or a handle's hollow: that point's normal ran out over the panel as a dark spike)
            e = v[t]; f_ = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); ar = np.linalg.norm(f_, axis=1); lo = np.max([np.linalg.norm(e[:, i] - e[:, i - 1], axis=1) for i in range(3)], 0); f_ = f_ / np.maximum(ar, 1e-12)[:, None]
            c = np.einsum('ijk,ik->ij', n[t], f_); w = (ar / np.maximum(lo, 1e-9) > .004)[:, None] & (c < c.max(1, keepdims=True) - .01) & (c > 0) & (c.max(1) > .96)[:, None]
            sh_, du_ = a['_COL'][t, 3], a['_COL'][t, 0]; w |= (ar / np.maximum(lo, 1e-9) > .008)[:, None] & ((sh_ < .85 * sh_.max(1, keepdims=True)) | (du_ > .12 + du_.min(1, keepdims=True))) & ~q[t]      # (and its shade and its dust likewise)
            if w.any():
                r, k_ = np.nonzero(w); src_ = t[r, k_]; t = t.copy(); t[r, k_] = len(v) + np.arange(len(r)); hh = ar / np.maximum(lo, 1e-9); to = np.full(len(v), -1); o_ = np.argsort(ar[r]); to[src_[o_]] = r[o_]; th = ~w.any(1) & (hh <= .004)
                for ck in range(3):                # (the slivers beside it go with the wide face: left with the crease's normal, each drew a hairline)
                    x_ = np.nonzero(th & (to[np.minimum(t[:, ck], len(to) - 1)] >= 0) & (t[:, ck] < len(to)))[0]; g_ = to[t[x_, ck]]; x_ = x_[(np.einsum('ij,ij->i', f_[x_], f_[g_]) > .96) | (hh[x_] < .0003)]; g_ = to[t[x_, ck]]; r = np.r_[r, x_]; k_ = np.r_[k_, np.full(len(x_), ck)]; src_ = np.r_[src_, t[x_, ck]]; t[x_, ck] = -1 - g_
                neg = t < 0; gi = np.where(neg, -1 - t, np.arange(len(t))[:, None])[r, k_]; t[r, k_] = len(v) + np.arange(len(r)); cr = c[r, k_] < c.max(1)[r] - .01; cr |= r != gi
                v, n, q = np.vstack([v, v[src_]]), np.vstack([n, np.where(cr[:, None], f_[gi], n[src_])]), np.r_[q, q[src_]]; a['_COL'] = np.vstack([a['_COL'], np.column_stack([du_.min(1)[r], a['_COL'][src_, 1:3], sh_.max(1)[r]])]); N = len(v); one = np.ones((N, 1)); spk += len(r)
        if kind == 'Paint' and q.any():      # (a wide face that only touches the line keeps its light: its own copy of the point, or the shade ran out over it as a blot)
            e = v[t]; ar = np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1); lo = np.max([np.linalg.norm(e[:, i] - e[:, i - 1], axis=1) for i in range(3)], 0); w = (ar / np.maximum(lo, 1e-9) > .005) & ~q[t].all(1)
            nw = np.full(N, -1); o = np.unique(t[w][q[t[w]]]); nw[o] = N + np.arange(len(o)); t[w] = np.where(q[t[w]], nw[t[w]], t[w]); v, n = np.vstack([v, v[o]]), np.vstack([n, n[o]]); a['_COL'][:, 3] = np.where(q, np.minimum(a['_COL'][:, 3], .3), a['_COL'][:, 3]); a['_COL'] = np.vstack([a['_COL'], np.column_stack([a['_COL'][o, :3], np.ones(len(o))])])
        if mat == 'paint_in': kind = 'Paint'; a = {'_COL': np.column_stack([0 * one, 0 * one, 0 * one, ad[:, :1] * .8])}
        G.setdefault(NAME + node, {}).setdefault(kind, []).append((v - off, n, t, a))
    L = z1 - z0; X = extras(P, at, mid, L, np.ptp(body[:, 0]), body[:, 1].max(), hinge, sc); X['joints'] = joints(at, mid); raw = RAW.replace('.glb', '_full.glb'); T = save(raw, G, X); pack.pack(raw, OUT)
    if os.environ.get('SAY'): print(sorted(((v, k) for k, v in B.items()), reverse=True)[:int(os.environ['SAY'])])
    print('%d points in the shut lines, %d normals of a crease taken off a wide face' % (dark, spk))
    print('%s: %d triangles of %d; %s; draws %s' % (NAME, after, before, T, {k: len(g) for k, g in G.items()}))


def save(path, G, X):
    buf = bytearray(); views, acc, meshes, nodes = [], [], [], []; order = ['Paint', 'Solid', 'Glass', 'Lamps', 'Dials']; T = {}
    def put(a, ct, ty, target, **k):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=a.nbytes, target=target)); buf.extend(a.tobytes()); acc.append(dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty, **k)); return len(acc) - 1
    for name, g in G.items():
        pr = []
        for kind in order:
            if kind not in g: continue
            L = g[kind]; o = np.cumsum([0] + [len(q[0]) for q in L]); v = np.vstack([q[0] for q in L]).astype(np.float32); n = np.vstack([q[1] for q in L]); n = (n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)).astype(np.float32); t = np.vstack([q[2] + a for q, a in zip(L, o)]); T[name + ' ' + kind] = len(t)
            A = dict(POSITION=put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put(n, 5126, 'VEC3', 34962))
            for k in L[0][3]:
                w = np.vstack([q[3][k] for q in L]); A[k] = put(w.astype(np.float32), 5126, 'VEC2', 34962) if k[0] == 'T' else put(np.round(np.clip(w, 0, 1) * 255).astype(np.uint8), 5121, 'VEC4', 34962, normalized=True)
            pr.append(dict(attributes=A, indices=put(t.astype(np.uint32), 5125, 'SCALAR', 34963)[()] if False else put(t.astype(np.uint32).reshape(-1), 5125, 'SCALAR', 34963), material=order.index(kind)))
        meshes.append(dict(name=name, primitives=pr)); nodes.append(dict(name=name, mesh=len(meshes) - 1, **(dict(extras=X) if name.endswith('_body') else {})))
    while len(buf) % 4: buf.append(0)
    J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=[dict(name=k, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.5)) for k in order], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); j = json.dumps(J).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf); return T


if __name__ == '__main__': main()
