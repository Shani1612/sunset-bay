"""A plain .glb's colours, normals and material numbers in bytes instead of floats (its places stay as they are): glb_bytes.py IN OUT"""
import json, struct, sys
import numpy as np
b = open(sys.argv[1], 'rb').read(); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(b[20:20 + n]); B = b[20 + n + 8:]; W = {}
D = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1', 5120: 'i1'}; K = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
for m in j['meshes']:
    for p in m['primitives']:
        for k, a in p['attributes'].items(): W[a] = k
out = bytearray(); V = []
for i, a in enumerate(j['accessors']):
    v = j['bufferViews'][a['bufferView']]; w = K[a['type']]; assert not v.get('byteStride')
    x = np.frombuffer(B, D[a['componentType']], a['count'] * w, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w); k = W.get(i, ''); y = x; s = 0
    if k.startswith('COLOR'):
        if x.dtype.kind == 'f': c = np.clip(x, 0, 1)
        else: c = x / np.iinfo(x.dtype).max
        # (kept as its root: the dark shades need the steps; the game squares it back)
        y = np.zeros((len(x), 4), 'u1'); y[:, 3] = 255; y[:, :3] = np.round(np.sqrt(c[:, :3]) * 255); a.update(componentType=5121, type='VEC4', normalized=True)
    elif k == 'NORMAL': y = np.zeros((len(x), 4), 'i1'); y[:, :3] = np.round(x * 127); a.update(componentType=5120, normalized=True); s = 4; [a.pop(q, 0) for q in ('min', 'max')]
    elif k.startswith('_'): y = np.zeros((len(x), 4), 'i1'); y[:, 0] = np.round(x[:, 0]); a.update(componentType=5120); s = 4; [a.pop(q, 0) for q in ('min', 'max')]
    while len(out) % 4: out.append(0)
    q = {'buffer': 0, 'byteOffset': len(out), 'byteLength': y.nbytes}; q.update({f: v[f] for f in ('target',) if f in v}); q.update({'byteStride': s} if s else {}); out += y.tobytes(); a['bufferView'] = len(V); a.pop('byteOffset', 0); V.append(q)
while len(out) % 4: out.append(0)
j['bufferViews'] = V; j['buffers'] = [{'byteLength': len(out)}]; J = json.dumps(j, separators=(',', ':')).encode(); J += b' ' * (-len(J) % 4)
open(sys.argv[2], 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(out)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(out), b'BIN\0') + out)
