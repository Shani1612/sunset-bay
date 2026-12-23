#!/usr/bin/env python3
"""Takes the old outside (facade, roof, paving, street windows, street props) off city/assets/dizengoff.glb: the outside is
dzout.glb now. The inside's meshes stay byte for byte. Run once after make_dizengoff.py: python3 blender/center/strip_dz.py"""
import json, os, struct, numpy as np
from shapely.geometry import Polygon, Point
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); F = os.path.join(R, 'city', 'assets', 'dizengoff.glb')
b = open(F, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:])
OUTS = {'DZ_fac', 'DZ_roof', 'DZ_pave', 'DZ_shop', 'DZ_int'}
IN = Polygon([(41, 274.8), (69.6, 257.2), (75.7, 253.4), (95, 281.5), (100.5, 283), (102, 288), (113, 302.8), (125, 316), (114, 326.5), (146.4, 335.2), (147, 340.4), (109, 331.5), (90, 342), (80, 334)])
def acc(i):
    a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; c = {'SCALAR': 1, 'VEC3': 3}[a['type']]; d = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4'}[a['componentType']]); st = v.get('byteStride') or d.itemsize * c; o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return np.stack([np.frombuffer(B, d, 1 if c == 1 else c, o + k * st) for k in range(a['count'])]) if st != d.itemsize * c else np.frombuffer(B, d, a['count'] * c, o).reshape(-1, c)
keep = []
for i, o in enumerate(J['nodes']):
    if o.get('name') in OUTS: o.pop('mesh', None); continue
    keep.append(i)
    if o.get('name') == 'DZ_props':
        T = np.array(o.get('translation', [0, 0, 0]))
        for p in J['meshes'][o['mesh']]['primitives']:
            P = acc(p['attributes']['POSITION']) + T; I = acc(p['indices']).reshape(-1, 3).copy(); C = P[I].mean(1); ok = np.array([IN.contains(Point(c[0], c[2])) for c in C]); I = I[ok]; a = J['accessors'][p['indices']]; v = J['bufferViews'][a['bufferView']]
            d = '<u2' if a['componentType'] == 5123 else '<u4'; raw = I.astype(d).tobytes(); s = v.get('byteOffset', 0) + a.get('byteOffset', 0); B[s:s + len(raw)] = raw; a['count'] = I.size; print('props', len(ok), '->', len(I))
idx = {k: i for i, k in enumerate(keep)}; top = J['scenes'][0]['nodes']; drop = {i for i in range(len(J['nodes'])) if i not in idx}
J['scenes'][0]['nodes'] = [i for i in top if i not in drop]
for o in J['nodes']:
    if 'children' in o: o['children'] = [c for c in o['children'] if c not in drop]
    if not o.get('children', 1): o.pop('children')
js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(F + '.tmp.glb', 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(B)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(B), b'BIN\0') + B)
