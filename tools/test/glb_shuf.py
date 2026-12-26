"""A plain .glb made to pack smaller, losing nothing: each buffer view's bytes sorted by their place in an element (all the first bytes, all the second...), index lists as
steps. The published page turns it back (unshuf in city/build_page.py); a 3 in the header's version marks it. glb_shuf.py < IN(.glb or its gzip) > OUT(gzip, base64)"""
import base64, gzip, json, struct, sys
import numpy as np
CS = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}
def views(b):
    n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(bytes(b[20:20 + n])); K = {}
    for a in j['accessors']:
        if 'bufferView' in a: K[a['bufferView']] = (CS[a['componentType']], NC[a['type']])
    for i, v in enumerate(j['bufferViews']):
        if i not in K or v.get('extensions'): continue
        c, w = K[i]; s = v.get('byteStride') or c * w; m = v['byteLength'] // s
        if m > 1: yield 28 + n + v.get('byteOffset', 0), m, s, (c if w == 1 and c > 1 and s == c else 0)
def shuf(b, back=False):
    o = bytearray(b); o[4] = 2 if back else 3
    for at, m, s, d in views(b):
        x = np.frombuffer(b, 'u1', m * s, at)
        if back:
            x = x.reshape(s, m).T.copy()
            if d: x = np.cumsum(x.reshape(-1).view('<u%d' % d), dtype='<u%d' % d).view('u1')
        else:
            if d: y = x.view('<u%d' % d).copy(); y[1:] -= y[:-1].copy(); x = y.view('u1')
            x = x.reshape(m, s).T
        o[at:at + m * s] = x.tobytes()
    return bytes(o)
if __name__ == '__main__':
    b = sys.stdin.buffer.read(); b = gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b
    if b[4] == 2: q = shuf(b); assert shuf(q, True) == b; b = q
    sys.stdout.buffer.write(base64.b64encode(gzip.compress(b, 9, mtime=0)))
