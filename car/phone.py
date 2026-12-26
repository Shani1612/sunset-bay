"""The phone's cars: python car/phone.py [name ...] -> city/assets/car/<car>_m.glb. The light model's near level with a third of its triangles
(one pass over the whole body, so the colours' and lamps' edges stay closed); the far levels as they are."""
import os, sys, json, struct, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]; os.environ.setdefault('CAR', 'hatch')
import pack
from lods import thin
DIR = os.path.join(HERE, '..', 'city', 'assets', 'car'); GOAL = {'_body': 17000, '_door': 1100, '_wheel': 420, '_steer': 260, '_lod1': 6000}
T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)


def small(k):
    b = open(pack.unpack(os.path.join(DIR, k + '.glb')), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; buf = bytearray(); views, acc = [], []; say = {}
    def get(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = np.dtype(T[a['componentType']]); c = N[a['type']]; return np.ndarray((a['count'], c), t, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride') or c * t.itemsize, t.itemsize)).copy()
    def raw(q, **e):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(q), **e)); buf.extend(q); return len(views) - 1
    def put(a, ct, ty, target, **e): acc.append(dict(bufferView=raw(a.tobytes(), target=target), componentType=ct, count=len(a), type=ty, **e)); return len(acc) - 1
    drop = [i for i, m in enumerate(J['meshes']) if m['name'].endswith('_lod0')]            # (the computers' own level)
    for i in drop[::-1]:
        q = [j for j, d in enumerate(J['nodes']) if d.get('mesh') == i][0]; del J['nodes'][q], J['meshes'][i]
        for d in J['nodes']: d['mesh'] -= d['mesh'] > i
        J['scenes'][0]['nodes'] = list(range(len(J['nodes'])))
    for m in J['meshes']:
        name = m['name'].replace(k, '', 1); P = [({a: get(i) for a, i in p['attributes'].items()}, get(p['indices']).reshape(-1, 3).astype(int)) for p in m['primitives']]; o = np.cumsum([0] + [len(a['POSITION']) for a, _ in P])
        f = np.vstack([t + q for (_, t), q in zip(P, o)]); was = len(f)
        if name in GOAL and was > GOAL[name]: f = thin(f, np.vstack([a['POSITION'] for a, _ in P]), np.vstack([a['NORMAL'] for a, _ in P]), GOAL[name], .05, .25)
        say[name] = '%d>%d' % (was, len(f)); src = np.searchsorted(o, f[:, 0], 'right') - 1; keep = []
        for i, (p, (a, _)) in enumerate(zip(m['primitives'], P)):
            t = f[src == i] - o[i]
            if not len(t): continue
            u, j = np.unique(t.ravel(), return_inverse=True); j = j.ravel(); at = {}
            for nm, x in a.items(): x = x[u]; A = J['accessors'][p['attributes'][nm]]; at[nm] = put(x, A['componentType'], A['type'], 34962, **(dict(normalized=True) if A.get('normalized') else {}), **(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if nm == 'POSITION' else {}))
            big = len(u) > 65535; keep.append({**p, 'attributes': at, 'indices': put(j.astype(np.uint32 if big else np.uint16), 5125 if big else 5123, 'SCALAR', 34963)})
        m['primitives'] = keep
    for im in J['images']: v = J['bufferViews'][im['bufferView']]; q = v.get('byteOffset', 0); im['bufferView'] = raw(B[q:q + v['byteLength']])
    while len(buf) % 4: buf.append(0)
    J.update(accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); out = os.path.join(DIR, k + '_m.glb'); tmp = out + '.tmp.glb'
    open(tmp, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf); pack.pack(tmp, out); os.remove(tmp); print(k, say)


if __name__ == '__main__':
    for k in sys.argv[1:] or 'hatch city sedan wagon cross suv pickup van coupe'.split(): small(k)
