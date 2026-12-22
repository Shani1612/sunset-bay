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


if __name__ == '__main__':
    for f in sys.argv[1:]:
        share(f)
