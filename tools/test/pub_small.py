"""The published page made smaller, nothing in it looking different (a version holds 256 MB and 512 files). Run after pub.sh: pub_small.py PUB  (numpy, zopfli, npx)
 1. the models that are mostly geometry go with Draco (as the game on the computer has them; the page carries the decoder: assets/draco.txt)
 2. the airport's squares: 4 x 4 in a file, a line each, low bytes first and high bytes after them, zopfli, denser letters; its models with Draco
 3. everything else that is gzip: zopfli, denser letters
Keeps what it has done in PUB/../small (by the source's hash), so that a second run is quick."""
import base64, glob, gzip, hashlib, json, os, struct, subprocess, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
import numpy as np, zopfli.gzip as zg
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D); R = os.path.join(D, '../..'); CA = os.path.join(R, 'city/assets')
from b91 import enc, A
PUB = os.path.abspath(sys.argv[1]); KEEP = os.path.join(os.path.dirname(PUB), 'small'); os.makedirs(KEEP, exist_ok=True)
V = np.zeros(128, np.int64); V[A] = np.arange(len(A))
def dec(t):
    if t[:1] != b'~': return base64.b64decode(t)
    e = t.index(b':'); n = int(t[1:e]); x = np.frombuffer(t[e + 1:], np.uint8); v = V[x[0::2]] + V[x[1::2]] * 91
    return np.packbits(((v[:, None] >> np.arange(12, -1, -1)) & 1).astype(np.uint8).ravel())[:n].tobytes()
def kept(tag, b, f):
    p = os.path.join(KEEP, tag + hashlib.md5(b).hexdigest())
    if not os.path.exists(p): o = f(b); open(p + '.n', 'wb').write(o); os.rename(p + '.n', p)
    return open(p, 'rb').read()
def zop(b): return enc(zg.compress(b, numiterations=5))
def draco(b):
    if b'KHR_draco' in b: return enc(min(gzip.compress(b, 9, mtime=0), b, key=len))
    with tempfile.TemporaryDirectory() as t:
        open(t + '/a.glb', 'wb').write(b)
        subprocess.run(['npx', '--yes', '@gltf-transform/cli', 'draco', '--method', 'edgebreaker', '--quantize-position', '16', '--quantize-normal', '10', '--quantize-texcoord', '14', '--quantize-color', '8', '--quantize-generic', '12', t + '/a.glb', t + '/b.glb'], check=True, capture_output=True)
        c = open(t + '/b.glb', 'rb').read()
    assert b'KHR_draco' in c; return enc(min(gzip.compress(c, 9, mtime=0), c, key=len))
def model(a): src, dst = a; b = open(src, 'rb').read(); o = kept('d', b, draco); open(dst, 'wb').write(o) if dst else 0; return o
def planes(t):
    b = gzip.decompress(base64.b64decode(t)); n = 4 + struct.unpack('<I', b[:4])[0]; x = np.frombuffer(b[n:], np.uint8); m = len(x) // 2 * 2
    return zop(b[:n] + x[:m:2].tobytes() + x[1:m:2].tobytes() + x[m:].tobytes())
def square(p): return os.path.basename(p)[2:-4], kept('s', open(p, 'rb').read(), planes).decode()
def rest(p):
    t = open(p, 'rb').read().strip()
    if t[:1] != b'~' and t[:4] != b'H4sI': return 0
    b = dec(t)
    if b[:2] != b'\x1f\x8b': return 0
    o = kept('z', gzip.decompress(b), zop); return open(p, 'wb').write(o) - len(t) if len(o) < len(t) else 0
GEO = ['azn', 'towers', 'azrieli', 'dzin', 'ctrware', 'dzout', 'seafront'] + ['car/%s_full' % k for k in 'hatch city sedan wagon cross suv pickup van coupe'.split()]
if __name__ == '__main__':
    a = PUB + '/assets'; os.makedirs(a + '/airport', exist_ok=True); done = set()
    with ProcessPoolExecutor(4) as ex:
        J = [('%s/%s.glb' % (CA, m), '%s/%s.glb.txt' % (a, m)) for m in GEO] + [(g, '%s/airport/%s.txt' % (a, os.path.basename(g))) for g in glob.glob(CA + '/airport/*.glb')]
        list(ex.map(model, J)); done |= {d for _, d in J}
        K = 'hatch city sedan wagon cross suv pickup van coupe'.split(); M = list(ex.map(model, [('%s/car/%s.glb' % (CA, k), None) for k in K])); sk = base64.b64encode(open(CA + '/car/skins.jpg', 'rb').read())
        open(a + '/car/light.txt', 'wb').write(b'\n' + b''.join(k.encode() + b' ' + m + b'\n' for k, m in zip(K, M)) + b'skins ' + sk + b'\n'); print('models done', flush=True)
        for f in glob.glob(a + '/airport/c_*') + glob.glob(a + '/airport/p_*'): os.remove(f)
        packs = {}
        for k, t in ex.map(square, sorted(glob.glob(CA + '/airport/c_*.txt'))): i, j = map(int, k.split('_')); packs.setdefault((i // 4, j // 4), []).append(k + ' ' + t)
        for (i, j), l in packs.items(): open('%s/airport/p_%d_%d.txt' % (a, i, j), 'w').write('\n' + '\n'.join(l) + '\n')
        print('squares done', len(packs), flush=True)
        for n in ('index', 'blds'): open('%s/airport/%s.json.txt' % (a, n), 'wb').write(kept('z', open('%s/airport/%s.json.txt' % (CA, n), 'rb').read(), zop))
        open(a + '/airport/trees.png.txt', 'wb').write(base64.b64encode(open(CA + '/airport/trees.png', 'rb').read()))
        open(a + '/draco.txt', 'wb').write(kept('z', open(D + '/three/package/examples/js/libs/draco/draco_decoder.js', 'rb').read(), zop))
        print('the rest', sum(ex.map(rest, sorted(p for p in glob.glob(a + '/**/*.txt', recursive=True) if p not in done), chunksize=1)) / 2**20)
    F = [os.path.join(d, f) for d, _, fs in os.walk(PUB) for f in fs]; print(len(F), 'files', sum(map(os.path.getsize, F)) / 2**20, 'MB')
