"""The Center's outside model in two files: dzout.glb keeps what is seen from the street, dzin.glb takes what is inside (GA, GB, HA, HB: four
fifths of it), which a phone loads only when one comes near.  Run after blender/make_dzout.py has written dzout.glb:

    python3 tools/split_dzout.py
"""
import json, struct, re, os
A = os.path.join(os.path.dirname(__file__), '..', 'city', 'assets')
d = open(A + '/dzout.glb', 'rb').read()
n = struct.unpack('<I', d[12:16])[0]
J = json.loads(d[20:20 + n]); B = d[28 + n:]
inside = lambda N: bool(re.match(r'(GA|GB|HA|HB)', N.get('name', '')))
if not any(inside(N) for N in J['nodes']):
    raise SystemExit('already split')
assert not J.get('images') and not J.get('skins') and not J.get('animations') and all('children' not in N for N in J['nodes'])


def write(path, keep):
    o = {k: v for k, v in J.items() if k not in ('nodes', 'meshes', 'accessors', 'bufferViews', 'buffers', 'scenes', 'materials')}
    nodes, meshes, acc, views, mats, body, am, mm = [], [], [], [], [], bytearray(), {}, {}

    def ac(i):
        if i not in am:
            a = dict(J['accessors'][i]); v = dict(J['bufferViews'][a['bufferView']]); s = v.get('byteOffset', 0)
            while len(body) % 4: body.append(0)
            v['byteOffset'] = len(body); v['buffer'] = 0; body.extend(B[s:s + v['byteLength']])
            views.append(v); a['bufferView'] = len(views) - 1; acc.append(a); am[i] = len(acc) - 1
        return am[i]
    for N in J['nodes']:
        if not keep(N): continue
        N = dict(N)
        if 'mesh' in N:
            M = json.loads(json.dumps(J['meshes'][N['mesh']]))
            for p in M['primitives']:
                p['attributes'] = {k: ac(i) for k, i in p['attributes'].items()}
                if 'indices' in p: p['indices'] = ac(p['indices'])
                if 'material' in p:
                    m = p['material']
                    if m not in mm: mats.append(J['materials'][m]); mm[m] = len(mats) - 1
                    p['material'] = mm[m]
            meshes.append(M); N['mesh'] = len(meshes) - 1
        nodes.append(N)
    while len(body) % 4: body.append(0)
    o.update(nodes=nodes, meshes=meshes, accessors=acc, bufferViews=views, materials=mats, buffers=[{'byteLength': len(body)}],
             scenes=[dict(J['scenes'][0], nodes=list(range(len(nodes))))], scene=0)
    j = json.dumps(o, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(body)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(body), 0x004E4942) + bytes(body))
    print(os.path.basename(path), len(nodes), 'nodes', round(os.path.getsize(path) / 1e6, 1), 'MB')


write(A + '/dzin.glb', inside)
write(A + '/dzout.glb', lambda N: not inside(N))
