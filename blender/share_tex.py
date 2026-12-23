"""The shops' textures, once for all of them: takes the pictures that several shops use out of a .glb and leaves an address
in their place (tex/<name>.jpg, beside the .glb). The game keeps one copy in memory (index.html, 'SHTEX').
  python3 blender/share_tex.py city/assets/st/st_101.glb ..."""
import json, os, re, struct, sys, hashlib


def share(path, folder='tex'):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); p = 20 + n; m = struct.unpack('<I', b[p:p + 4])[0]; B = b[p + 8:p + 8 + m]
    d = os.path.join(os.path.dirname(path), folder); os.makedirs(d, exist_ok=True); drop = set(); bv = j['bufferViews']; got = 0
    for i in j.get('images', []):
        if 'bufferView' not in i or re.search(r'_\d{2,3}(\.|$)|^plain_|^dn', i.get('name', '')):
            continue                                              # (this shop's own: its signs, its flat colours)
        v = bv[i['bufferView']]; o = v.get('byteOffset', 0); D = B[o:o + v['byteLength']]; ext = 'png' if D[:4] == b'\x89PNG' else 'jpg'
        f = os.path.join(d, i['name'] + '.' + ext); drop.add(i['bufferView']); got += len(D)
        if not os.path.exists(f) or hashlib.md5(open(f, 'rb').read()).digest() != hashlib.md5(D).digest():
            open(f, 'wb').write(D)
        del i['bufferView']; i.pop('mimeType', None); i['uri'] = folder + '/' + i['name'] + '.' + ext
    out = bytearray(); at = {}; N = []
    for k, v in enumerate(bv):
        if k in drop:
            continue
        while len(out) % 4: out.append(0)
        o = v.get('byteOffset', 0); at[k] = len(N); q = dict(v); q['byteOffset'] = len(out); out += B[o:o + v['byteLength']]; N.append(q)
    while len(out) % 4: out.append(0)
    j['bufferViews'] = N; j['buffers'] = [{'byteLength': len(out)}]
    for a in j['accessors']:
        if 'bufferView' in a: a['bufferView'] = at[a['bufferView']]
    for i in j.get('images', []):
        if 'bufferView' in i: i['bufferView'] = at[i['bufferView']]
    J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(out)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out))
    print(os.path.basename(path), '%.2f -> %.2f MB, pictures shared %.2f' % (len(b) / 1e6, os.path.getsize(path) / 1e6, got / 1e6))


def slim(path):
    """normals as bytes, texture places inside the picture and in the lightmap as 16-bit numbers (KHR_mesh_quantization): a
    third off the file, nothing to see"""
    import numpy as np
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); p = 20 + n; m = struct.unpack('<I', b[p:p + 4])[0]; B = b[p + 8:p + 8 + m]
    if 'KHR_mesh_quantization' in j.get('extensionsUsed', []): return
    new = {}
    for me in j['meshes']:
        for pr in me['primitives']:
            for k, a in pr['attributes'].items():
                A = j['accessors'][a]
                if a in new or A['componentType'] != 5126 or not (k == 'NORMAL' or k.startswith('TEXCOORD')): continue
                v = j['bufferViews'][A['bufferView']]; w = 3 if A['type'] == 'VEC3' else 2; assert v.get('byteStride', 4 * w) == 4 * w
                q = np.frombuffer(B, '<f4', A['count'] * w, v.get('byteOffset', 0) + A.get('byteOffset', 0)).reshape(-1, w)
                if k == 'NORMAL': c = np.zeros((len(q), 4), np.int8); c[:, :3] = np.round(np.clip(q, -1, 1) * 127); new[a] = (c.tobytes(), 5120, 4)
                elif q.min() >= -1e-4 and q.max() <= 1.0001: new[a] = (np.round(np.clip(q, 0, 1) * 65535).astype('<u2').tobytes(), 5123, 4)
    out = bytearray(); N = []; own = {j['accessors'][a]['bufferView']: a for a in new}
    for k, v in enumerate(j['bufferViews']):
        while len(out) % 4: out.append(0)
        o = v.get('byteOffset', 0); D = B[o:o + v['byteLength']]; q = dict(v)
        if k in own: D, ct, st = new[own[k]]; A = j['accessors'][own[k]]; A['componentType'] = ct; A['normalized'] = True; A.pop('min', None); A.pop('max', None); A['byteOffset'] = 0; q['byteStride'] = st
        q['byteOffset'] = len(out); q['byteLength'] = len(D); out += D; N.append(q)
    while len(out) % 4: out.append(0)
    j['bufferViews'] = N; j['buffers'] = [{'byteLength': len(out)}]
    for f in ('extensionsUsed', 'extensionsRequired'): j[f] = j.get(f, []) + ['KHR_mesh_quantization']
    J = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); J += b' ' * (-len(J) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(J) + len(out)) + struct.pack('<I4s', len(J), b'JSON') + J + struct.pack('<I4s', len(out), b'BIN\0') + bytes(out))
    print(os.path.basename(path), 'slim %.2f -> %.2f MB' % (len(b) / 1e6, os.path.getsize(path) / 1e6))


if __name__ == '__main__':
    for f in sys.argv[1:]:
        share(f); slim(f)
