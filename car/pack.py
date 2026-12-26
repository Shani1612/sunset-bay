"""pack(raw, out): the same file, its geometry packed with Draco (a fifth of the size: positions to 0.1 mm). unpack(path): a plain copy to read, when car/.cache has none."""
import os, subprocess, tempfile
CLI = ['npx', '--yes', '@gltf-transform/cli']


def pack(raw, out):
    r = subprocess.run(CLI + ['draco', raw, out, '--quantize-position', '16', '--quantize-normal', '14', '--quantize-texcoord', '12', '--quantize-generic', '8'], capture_output=True, text=True)
    if r.returncode: raise SystemExit('packing failed: ' + (r.stderr or r.stdout)[-400:])
    print('%s: %.1f MB' % (os.path.relpath(out), os.path.getsize(out) / 1e6))


def unpack(path):
    out = os.path.join(tempfile.mkdtemp(), 'parts.glb'); subprocess.run(CLI + ['copy', path, out], check=True, capture_output=True); return out
