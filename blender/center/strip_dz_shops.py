#!/usr/bin/env python3
"""Takes building A's old plain shops, their fronts, glass, signs and partition walls off city/assets/dizengoff.glb (and what only they
used of its pictures): inside_a.py makes shops one walks into in their places. Around the three detailed shops (dz_shops3.glb) the old
walls stay. Run once, after strip_dz_in.py: python3 blender/center/strip_dz_shops.py [OUT_DIR]"""
import json, os, re, struct, sys, numpy as np, shapely
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'city', 'assets'); O = sys.argv[1] if len(sys.argv) > 1 else R; F = os.path.join(R, 'dizengoff.glb'); D = json.load(open(os.path.join(R, 'tlv', 'dz.json.txt')))
if D.get('bare'): raise SystemExit('already done')
raw = open(F, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; J = json.loads(raw[20:20 + n]); B = raw[28 + n:]
KEEP = unary_union([Polygon(o['rect']).buffer(.75, join_style=2) for o in json.load(open(os.path.join(R, 'tlv', 'dz_shops3.json.txt')))['shops']]); shapely.prepare(KEEP)
DT = {5120: '<i1', 5121: '<u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = NC[a['type']]; d = np.dtype(DT[a['componentType']]); st = v.get('byteStride') or d.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    u = np.frombuffer(B, 'u1', st * (a['count'] - 1) + d.itemsize * c, o); ix = np.arange(a['count'])[:, None] * st + np.arange(d.itemsize * c)[None]; return u[ix].copy().view(d).reshape(-1, c)
blob = bytearray(); BV = []; AC = []; memo = {}; T = [0, 0]
def view(by, **k):
    while len(blob) % 4: blob.append(0)
    BV.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(by), **k)); blob.extend(by); return len(BV) - 1
def put(i, arr, target):
    a = {k: v for k, v in J['accessors'][i].items() if k not in ('bufferView', 'byteOffset', 'min', 'max')}; a['count'] = len(arr)
    if 'min' in J['accessors'][i]: a['min'], a['max'] = arr.min(0).tolist(), arr.max(0).tolist()
    w = arr.dtype.itemsize * arr.shape[1]; k = dict(target=target); by = arr.tobytes()
    if target == 34962 and w % 4: pad = np.zeros((len(arr), w + 4 - w % 4), 'u1'); pad[:, :w] = np.frombuffer(by, 'u1').reshape(len(arr), w); by = pad.tobytes(); k['byteStride'] = w + 4 - w % 4
    a['bufferView'] = view(by, **k); AC.append(a); return len(AC) - 1
nodes = []; meshes = []; kids = {c for o in J['nodes'] for c in o.get('children', [])}; assert not kids, 'flat scene expected'
for o in J['nodes']:
    nm = o.get('name', '')
    if re.match('SHOPIN_|SHOPFAR_', nm): continue
    if 'mesh' in o:
        part = re.match('DZ_(glass|int|shop|signs)', nm); ps = []
        for p in J['meshes'][o['mesh']]['primitives']:
            q = dict(p); I = acc(p['indices']).reshape(-1, 3); at = {k: acc(v) for k, v in p['attributes'].items()}; T[0] += len(I)
            if part:
                C = (at['POSITION'] + np.array(o.get('translation', [0, 0, 0])))[I].mean(1); I = I[shapely.contains_xy(KEEP, C[:, 0], C[:, 2]) & (C[:, 1] < 5.1)]
                if not len(I): continue
            used, inv = np.unique(I, return_inverse=True); T[1] += len(I); q['indices'] = put(p['indices'], inv.reshape(-1, 1).astype(DT[J['accessors'][p['indices']]['componentType']]), 34963); q['attributes'] = {k: put(p['attributes'][k], v[used], 34962) for k, v in at.items()}; ps.append(q)
        if not ps: continue
        meshes.append(dict(J['meshes'][o['mesh']], primitives=ps)); o['mesh'] = len(meshes) - 1
    nodes.append(o)
def prune(key, users):      # (only what is still used, numbered again)
    use = sorted({u[k] for u, k in users}); m = {a: b for b, a in enumerate(use)}
    for u, k in users: u[k] = m[u[k]]
    J[key] = [J[key][i] for i in use]
prune('materials', [(p, 'material') for m in meshes for p in m['primitives']])
def slots(m, out): [out.append((v, 'index')) if isinstance(v, dict) and 'index' in v and k.endswith('exture') else isinstance(v, dict) and slots(v, out) for k, v in m.items()]; return out
prune('textures', [s for m in J['materials'] for s in slots(m, [])]); prune('images', [(t, 'source') for t in J['textures']])
for im in J['images']: v = J['bufferViews'][im['bufferView']]; o = v.get('byteOffset', 0); im['bufferView'] = view(B[o:o + v['byteLength']])
J['nodes'], J['meshes'], J['accessors'], J['bufferViews'] = nodes, meshes, AC, BV
for s in J['scenes']: s['nodes'] = list(range(len(nodes)))
while len(blob) % 4: blob.append(0)
J['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
os.makedirs(os.path.join(O, 'tlv'), exist_ok=True); open(os.path.join(O, 'dizengoff.glb'), 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(blob), b'BIN\0') + blob)
# ---- the data: the old shops' places to stand go (their floors stay: the new shops are on them)
HL = D['hall']; ST = unary_union([Polygon(HL['h0'] + [[2.1 * h[0] - 1.1 * v[0], 2.1 * h[1] - 1.1 * v[1]] for h, v in zip(HL['h0'], HL['v0'])][::-1]).buffer(0), Polygon(HL['h1'] + [[2.1 * h[0] - 1.1 * v[0], 2.1 * h[1] - 1.1 * v[1]] for h, v in zip(HL['h1'], HL['v1'])][::-1]).buffer(0)])
n0 = len(D['spots']); D['spots'] = [s for s in D['spots'] if not ST.contains(Point(s['x'], s['z'])) or KEEP.contains(Point(s['x'], s['z'])) and s['y'] < 1]; D['bare'] = 1
W_ = D['walk']; top = {i for i, q in enumerate(W_['nodes']) if q[1] > 12}; W_['edges'] = [e for e in W_['edges'] if e[0] not in top and e[1] not in top]; D['spots'] = [s for s in D['spots'] if s['y'] < 12]; D['shops'] = [s for s in D['shops'] if s['y'] < 12]      # (the plans have no floor there)
json.dump(D, open(os.path.join(O, 'tlv', 'dz.json.txt'), 'w'), ensure_ascii=False, separators=(',', ':')); print('triangles', T, 'spots', n0, len(D['spots']), len(raw) // 1024, '->', len(blob) // 1024, 'KB', [i.get('name') for i in J['images']])
