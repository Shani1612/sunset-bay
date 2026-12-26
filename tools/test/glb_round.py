"""A plain .glb (no Draco) made to pack well: positions rounded to 2^-13 m (0.12 mm), normals to 1/1024 (coarser ones ripple the street in the paint), uv to 1/4096; the numbers stay floats, so nothing
that reads them changes. glb_round.py IN OUT"""
import json, struct, sys
import numpy as np
STEP = {'POSITION': 13, 'NORMAL': 10, 'TEXCOORD_0': 12}
b = bytearray(open(sys.argv[1], 'rb').read()); n = struct.unpack_from('<I', b, 12)[0]; j = json.loads(bytes(b[20:20 + n])); at = 28 + n; done = set()
for m in j['meshes']:
    for p in m['primitives']:
        for k, i in p['attributes'].items():
            a = j['accessors'][i]
            if k not in STEP or i in done or a['componentType'] != 5126: continue
            done.add(i); v = j['bufferViews'][a['bufferView']]; c = {'VEC2': 2, 'VEC3': 3}[a['type']]; o = at + v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 4 * c)
            x = np.ndarray((a['count'], c), '<f4', b, o, (s, 4)); q = 2. ** STEP[k]; x[:] = np.round(x * q) / q + 0.
open(sys.argv[2], 'wb').write(b)
