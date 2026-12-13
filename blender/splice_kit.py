"""Put modules baked on their own (make_shopkit.py --only=Name --out=part.glb) into the shop kit in place of theirs.

    python3 splice_kit.py part.glb [Name,Name]       (default: every module in part.glb but the first, the light's unit)

A module not in the kit yet is added to it. Both files must have the same light unit (KitInfo light_unit) and materials; the kit's binary is rebuilt, one buffer
view per accessor, so nothing of the old modules is left behind. Plain Python: no Blender."""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, '..', 'city', 'assets', 'shopkit.glb')
SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
NCOMP = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def load(p):
    b = open(p, 'rb').read()
    magic, ver, total = struct.unpack('<III', b[:12])
    assert magic == 0x46546C67 and ver == 2, p
    jl, jt = struct.unpack('<II', b[12:20])
    J = json.loads(b[20:20 + jl])
    o = 20 + jl
    bl, bt = struct.unpack('<II', b[o:o + 8])
    return J, b[o + 8:o + 8 + bl]


def acc_bytes(J, B, i):
    a = J['accessors'][i]
    v = J['bufferViews'][a['bufferView']]
    n = a['count'] * NCOMP[a['type']] * SIZE[a['componentType']]
    assert v.get('byteStride') in (None, NCOMP[a['type']] * SIZE[a['componentType']]), 'interleaved data'
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    return B[o:o + n], v.get('target')


def main():
    part = sys.argv[1]
    K, KB = load(KIT)
    P, PB = load(part)
    info = lambda J: next(n for n in J['nodes'] if n.get('name') == 'KitInfo')['extras']
    assert abs(float(info(K)['light_unit']) - float(info(P)['light_unit'])) < 1e-6, 'the light units differ'
    pn = [n for n in P['nodes'] if 'mesh' in n]
    names = sys.argv[2].split(',') if len(sys.argv) > 2 else [n['name'] for n in pn[1:]]
    mat = {i: next(j for j, m in enumerate(K['materials']) if m['name'] == mm['name']) for i, mm in enumerate(P['materials'])}
    # the data of every accessor, the spliced modules' from the part
    data = [acc_bytes(K, KB, i) for i in range(len(K['accessors']))]
    for name in names:
        src = next(n for n in pn if n['name'] == name)
        dst = next((n for n in K['nodes'] if n.get('name') == name), None)
        if dst is None:                     # (a new module: a node and a mesh of its own, in the scene)
            K['meshes'].append({'name': name, 'primitives': []})
            dst = {'name': name, 'mesh': len(K['meshes']) - 1}
            K['nodes'].append(dst)
            K['scenes'][K.get('scene', 0)]['nodes'].append(len(K['nodes']) - 1)
        prims = []
        for p in P['meshes'][src['mesh']]['primitives']:
            q = dict(p)
            remap = {}
            for i in list(p['attributes'].values()) + ([p['indices']] if 'indices' in p else []):
                a = dict(P['accessors'][i])
                K['accessors'].append(a)
                data.append(acc_bytes(P, PB, i))
                remap[i] = len(K['accessors']) - 1
            q['attributes'] = {k: remap[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                q['indices'] = remap[p['indices']]
            if 'material' in p:
                q['material'] = mat[p['material']]
            prims.append(q)
        K['meshes'][dst['mesh']]['primitives'] = prims
        for k in ('extras', 'translation', 'rotation', 'scale'):
            if k in src:
                dst[k] = src[k]
            else:
                dst.pop(k, None)
        print('spliced', name, sum(K['accessors'][p['attributes']['POSITION']]['count'] for p in prims), 'vertices')
    # the accessors still used, packed anew
    used = sorted({i for m in K['meshes'] for p in m['primitives'] for i in list(p['attributes'].values()) + ([p['indices']] if 'indices' in p else [])})
    newi = {i: k for k, i in enumerate(used)}
    acc, views, blob = [], [], bytearray()
    for i in used:
        a = dict(K['accessors'][i])
        b, target = data[i]
        while len(blob) % 4:
            blob.append(0)
        v = {'buffer': 0, 'byteLength': len(b), 'byteOffset': len(blob)}
        if target:
            v['target'] = target
        a['bufferView'] = len(views)
        a.pop('byteOffset', None)
        views.append(v)
        acc.append(a)
        blob += b
    for m in K['meshes']:
        for p in m['primitives']:
            p['attributes'] = {k: newi[v] for k, v in p['attributes'].items()}
            if 'indices' in p:
                p['indices'] = newi[p['indices']]
    while len(blob) % 4:
        blob.append(0)
    K['accessors'], K['bufferViews'] = acc, views
    K['buffers'] = [{'byteLength': len(blob)}]
    js = json.dumps(K, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + \
        struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    open(KIT, 'wb').write(out)
    print('wrote', KIT, len(out) // 1024, 'KB')


if __name__ == '__main__':
    main()
