#!/usr/bin/env python3
"""Takes what stood between the shopfronts of building A's hall (floors, galleries, stairs, escalators, rails, kiosks, plants,
the roof's glass) off city/assets/dizengoff.glb and dz.json.txt: inside_a.py builds it anew. The shopfronts and the shops stay.
Run once after make_dizengoff.py and strip_dz.py: python3 blender/center/strip_dz_in.py"""
import json, os, struct, numpy as np, shapely
from shapely.geometry import Polygon, Point
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); F = os.path.join(R, 'city', 'assets', 'dizengoff.glb'); D_ = os.path.join(R, 'city', 'assets', 'tlv', 'dz.json.txt')
D = json.load(open(D_))
if 'hall' in D: raise SystemExit('already done')
a, b = [l['ring'] for l in D['levels'] if len(l['ring']) == 58][:2]; H = dict(v0=a[:29], h0=a[29:][::-1], h1=b[:29], v1=b[29:][::-1]); D['hall'] = H      # (points every 3 m along it: the galleries' edges, t = -6.5 and 6.5, and the shopfronts, t = -11 and 11)
def side(P, Q, k): return [[p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k] for p, q in zip(P, Q)]
def cut(P, e=.05):      # (just short of the end walls)
    i = lambda u, v, t: [u[0] + (v[0] - u[0]) * t / 3, u[1] + (v[1] - u[1]) * t / 3]
    return [i(P[0], P[1], e)] + P[1:-1] + [i(P[-1], P[-2], e)]
IN = Polygon(cut(side(H['h0'], H['v0'], .11)) + cut(side(H['h1'], H['v1'], .11))[::-1]).buffer(0); shapely.prepare(IN); print('hall', round(IN.area), 'm2')
raw = open(F, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]
DT = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; d = np.dtype(DT[a['componentType']]); st = v.get('byteStride') or d.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    u = np.frombuffer(B, 'u1', st * (a['count'] - 1) + d.itemsize * c, o); ix = np.arange(a['count'])[:, None] * st + np.arange(d.itemsize * c)[None]; return u[ix].copy().view(d).reshape(-1, c)
new = {}; T0 = T1 = 0
def put(i, arr):
    a = J['accessors'][i]; j = len(J['accessors']); q = {k: v for k, v in a.items() if k not in ('bufferView', 'byteOffset', 'min', 'max')}; q['count'] = len(arr)
    if 'min' in a and len(arr): q['min'], q['max'] = arr.min(0).tolist(), arr.max(0).tolist()
    J['accessors'].append(q); new[j] = arr; return j
for o in J['nodes']:
    if not o.get('name', '').startswith('DZ_') or 'mesh' not in o: continue
    assert 'rotation' not in o and 'scale' not in o, o; T = np.array(o.get('translation', [0, 0, 0])); keep = []
    for p in J['meshes'][o['mesh']]['primitives']:
        P = acc(p['attributes']['POSITION']) + T; I = acc(p['indices']).reshape(-1, 3); C = P[I].mean(1); out = shapely.contains_xy(IN, C[:, 0], C[:, 2]) & (C[:, 1] > -1); T0 += len(I); I = I[~out]; T1 += len(I)
        if not out.any(): keep.append(p); continue
        if not len(I): continue
        used, inv = np.unique(I, return_inverse=True); p['indices'] = put(p['indices'], inv.reshape(-1, 1).astype(DT[J['accessors'][p['indices']]['componentType']]))
        p['attributes'] = {k: put(v, acc(v)[used]) for k, v in p['attributes'].items()}; keep.append(p)
    if keep: J['meshes'][o['mesh']]['primitives'] = keep
    else: o.pop('mesh')
print('triangles', T0, '->', T1)
# (written again with only what is used)
gone = {i for i, o in enumerate(J['nodes']) if o.get('name', '').startswith('DZ_') and 'mesh' not in o and 'children' not in o}; m = {}; [m.setdefault(i, len(m)) for i in range(len(J['nodes'])) if i not in gone]
J['nodes'] = [o for i, o in enumerate(J['nodes']) if i in m]
for o in J['nodes']:
    if 'children' in o: o['children'] = [m[c] for c in o['children'] if c in m]
for s in J['scenes']: s['nodes'] = [m[c] for c in s['nodes'] if c in m]
mm = {}; [mm.setdefault(o['mesh'], len(mm)) for o in J['nodes'] if 'mesh' in o]; J['meshes'] = [J['meshes'][i] for i in mm]
for o in J['nodes']:
    if 'mesh' in o: o['mesh'] = mm[o['mesh']]
blob = bytearray(); BV = []; AC = []; am = {}
def view(by, **k):
    while len(blob) % 4: blob.append(0)
    BV.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(by), **k)); blob.extend(by); return len(BV) - 1
def take(i, target):
    if i in am: return am[i]
    a = {k: v for k, v in J['accessors'][i].items() if k not in ('bufferView', 'byteOffset')}; arr = new[i] if i in new else acc(i); w = arr.dtype.itemsize * arr.shape[1]; k = dict(target=target)
    if target == 34962 and w % 4: pad = np.zeros((len(arr), w + 4 - w % 4), 'u1'); pad[:, :w] = arr.reshape(len(arr), -1).copy().view('u1').reshape(len(arr), w); by = pad.tobytes(); k['byteStride'] = w + 4 - w % 4
    else: by = arr.tobytes()
    a['bufferView'] = view(by, **k); AC.append(a); am[i] = len(AC) - 1; return am[i]
for me in J['meshes']:
    for p in me['primitives']:
        assert 'targets' not in p; p['attributes'] = {k: take(v, 34962) for k, v in p['attributes'].items()}; p['indices'] = take(p['indices'], 34963)
for im in J.get('images', []):
    if 'bufferView' in im: v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = view(B[o:o + v['byteLength']])
assert not J.get('animations') and not J.get('skins'); J['accessors'], J['bufferViews'] = AC, BV
while len(blob) % 4: blob.append(0)
J['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(F, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
# ---- the data: what one stands on, bumps into, walks along there
VOID = Polygon(cut(side(H['v0'], H['h0'], .15)) + cut(side(H['v1'], H['h1'], .15))[::-1]).buffer(0); mid = lambda P: Polygon(P).centroid
def inh(x, z): return IN.contains(Point(x, z))
c = {k: len(D[k]) for k in ('foot', 'levels', 'ramps', 'spots')}
ok = [not (D['y0'][i] < 24 and inh(*mid(f if isinstance(f[0][0], (int, float)) else f[0]).coords[0])) for i, f in enumerate(D['foot'])]
for k in ('foot', 'h', 'y0'): D[k] = [v for v, q in zip(D[k], ok) if q]
D['levels'] = [l for l in D['levels'] if len(l['ring']) != 58 and not inh(*mid(l['ring']).coords[0])]; D['ramps'] = []
D['spots'] = [s for s in D['spots'] if not VOID.contains(Point(s['x'], s['z']))]
D['inst'] = {k: [q for q in v if not inh(q[0], q[2])] for k, v in D['inst'].items()}
N, E = D['walk']['nodes'], D['walk']['edges']; k_ = [not inh(q[0], q[2]) for q in N]; m = {}; [m.setdefault(i, len(m)) for i in range(len(N)) if k_[i]]
D['walk'] = dict(nodes=[q for q, o in zip(N, k_) if o], edges=[[m[a], m[b]] for a, b in E if a in m and b in m], cut=sorted({m[a if a in m else b] for a, b in E if (a in m) != (b in m)}))
json.dump(D, open(D_, 'w'), ensure_ascii=False, separators=(',', ':')); print(c, '->', {k: len(D[k]) for k in c}, 'walk', len(N), '->', len(D['walk']['nodes']), 'cut', len(D['walk']['cut']), os.path.getsize(F) // 1024, 'KB', {k: len(v) for k, v in D['inst'].items()})
