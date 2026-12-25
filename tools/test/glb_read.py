"""points(path) -> {node: its points in the car's own axes (x forward, y left, z up)}, at rest."""
import json, os, struct, sys, numpy as np
_R = {}


def raw(path):
    """A car's file is packed; the plain one is in car/.cache after a build, or is unpacked here."""
    if path not in _R:
        n = os.path.basename(path); c = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'car'); q = os.path.join(c, '.cache', *([] if n == 'car_parts.glb' else [n[:-10]]), 'parts.glb')
        if not n.endswith('_parts.glb'): q = path
        elif not os.path.exists(q) or os.path.getmtime(q) > os.path.getmtime(path) + 60: sys.path.insert(0, c); import pack; q = pack.unpack(path)
        _R[path] = q
    return _R[path]


def points(path):
    b = open(raw(path), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = {}
    def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def go(i, R, o):
        d = J['nodes'][i]; o = o + R @ np.array(d.get('translation', (0, 0, 0)), float); R = R @ quat(d.get('rotation', (0, 0, 0, 1)))
        if 'mesh' in d:
            v = [np.frombuffer(B, np.float32, a['count'] * 3, J['bufferViews'][a['bufferView']].get('byteOffset', 0)).reshape(-1, 3) for a in (J['accessors'][p['attributes']['POSITION']] for p in J['meshes'][d['mesh']]['primitives'])]
            p = np.vstack(v) @ R.T + o; out[d['name']] = p[:, [2, 0, 1]]
        for c in d.get('children', []): go(c, R, o)
    go(0, np.eye(3), np.zeros(3)); return out


def meshes(path):
    """{node: its triangles (n, 3, 3)}, in the same axes."""
    b = open(raw(path), 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; P = points(path); out = {}
    for d in J['nodes']:
        if 'mesh' not in d: continue
        t = []; k = 0
        for p in J['meshes'][d['mesh']]['primitives']: a = J['accessors'][p['indices']]; i = np.frombuffer(B, np.uint32 if a['componentType'] == 5125 else np.uint16, a['count'], J['bufferViews'][a['bufferView']].get('byteOffset', 0)).astype(int); t.append(i.reshape(-1, 3) + k); k += J['accessors'][p['attributes']['POSITION']]['count']
        out[d['name']] = P[d['name']][np.vstack(t)]
    return out
