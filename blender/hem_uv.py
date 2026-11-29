"""UVs for the jeans' legs below the body's ankle (dress_character.extend_legs continues each leg down to the
hem as new faces, which the body's UV layout doesn't reach: they had none, every corner at 0, 0).

Blender's denim is drawn by each point's rest position (dress_character.mat_jeans), so it needs no UVs; the game's
copy of it is baked by them (bake_cloth.py). Each leg's band gets its own strip, unwrapped around the leg (from the
inner side, where its seam is least seen) at the jeans' own texel density near the ankle, in free space of the
jeans' layout. All by the rest positions, which are the player's in everyone's jeans (a person's clothes are his,
fitted to them): the strips come out the same for everyone, as the shared atlas needs.

    python blender/hem_uv.py -- a_dressed.blend [b.blend ...]     (fixes the files in place)
dress_character.py calls band_uv() on the jeans it makes.
"""
import math
import numpy as np


def band_uv(ob, log=print):
    me = ob.data
    uvl = me.uv_layers.active
    n = len(me.loops)
    uv = np.empty(n * 2); uvl.data.foreach_get('uv', uv); uv = uv.reshape(n, 2)
    zero = np.all(np.abs(uv) < 1e-7, 1)
    if not zero.any():
        log('hem uv: none missing')
        return None
    rest = np.empty(len(me.vertices) * 3, np.float32); me.attributes['rest'].data.foreach_get('vector', rest)
    rest = rest.reshape(-1, 3).astype(np.float64)
    lv = np.empty(n, np.int64); me.loops.foreach_get('vertex_index', lv)
    ls = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get('loop_start', ls)
    lt = np.empty(len(me.polygons), np.int64); me.polygons.foreach_get('loop_total', lt)
    band = np.array([zero[s:s + t].any() for s, t in zip(ls, lt)])
    # the texel density of the legs just above (UV units per metre)
    a3 = a2 = 0.0
    for f in np.where(~band)[0]:
        idx = np.arange(ls[f], ls[f] + lt[f]); P = rest[lv[idx]]
        if not (0.16 < P[:, 2].mean() < 0.4):
            continue
        U = uv[idx]
        for k in range(1, len(idx) - 1):
            a3 += np.linalg.norm(np.cross(P[k] - P[0], P[k + 1] - P[0])) / 2
            d1, d2 = U[k] - U[0], U[k + 1] - U[0]
            a2 += abs(d1[0] * d2[1] - d1[1] * d2[0]) / 2
    dens = math.sqrt(a2 / a3)
    # the free space: the jeans' own islands, on a 1024 grid, kept 8 texels clear (16 across: the atlas
    # squeezes the jeans to half their width)
    G = 1024
    occ = np.zeros((G, G), bool)
    for f in np.where(~band)[0]:
        U = uv[ls[f]:ls[f] + lt[f]] * G
        x0, y0 = np.floor(U.min(0)).astype(int); x1, y1 = np.ceil(U.max(0)).astype(int)
        occ[max(0, y0):min(G, y1 + 1), max(0, x0):min(G, x1 + 1)] = True
    pad = np.zeros_like(occ)
    for dy in range(-8, 9):
        for dx in range(-16, 17):
            pad |= np.roll(np.roll(occ, dy, 0), dx, 1)
    pad[:8, :] = pad[-8:, :] = True; pad[:, :16] = pad[:, -16:] = True
    out = {}
    for side, sx in (('L', 1.0), ('R', -1.0)):
        faces = [f for f in np.where(band)[0] if rest[lv[ls[f]:ls[f] + lt[f]], 0].mean() * sx > 0]
        verts = np.unique(np.concatenate([lv[ls[f]:ls[f] + lt[f]] for f in faces]))
        c = rest[verts, :2].mean(0)
        r = float(np.linalg.norm(rest[verts, :2] - c, axis=1).mean())
        z0, z1 = rest[verts, 2].min(), rest[verts, 2].max()
        seam = math.atan2(0.0, -sx)                          # (the inner side: toward the other leg)
        def phi(p):
            a = math.atan2(p[1] - c[1], p[0] - c[0]) - seam
            return a % (2 * math.pi)
        w = int(math.ceil((2 * math.pi * r) * dens * G)) + 2; h = int(math.ceil((z1 - z0) * dens * G)) + 2
        spot = None
        for y in range(G - h, -1, -4):                          # (from the top of the layout down)
            for x in range(0, G - w, 4):
                if not pad[y:y + h, x:x + w].any():
                    spot = (x, y); break
            if spot:
                break
        assert spot, 'hem uv: no room for a %d x %d strip' % (w, h)
        x, y = spot
        occ[y:y + h, x:x + w] = True
        pad[max(0, y - 8):y + h + 8, max(0, x - 16):x + w + 16] = True
        for f in faces:
            idx = np.arange(ls[f], ls[f] + lt[f]); P = rest[lv[idx]]
            ph = np.array([phi(p) for p in P])
            if ph.max() - ph.min() > math.pi:                    # (a face across the seam: its low side wraps)
                ph[ph < math.pi] += 2 * math.pi
            uv[idx, 0] = (x + 1) / G + ph * r * dens
            uv[idx, 1] = (y + 1) / G + (P[:, 2] - z0) * dens
        out[side] = dict(faces=len(faces), radius=round(r, 4), z=[round(z0, 4), round(z1, 4)], at=[x / G, y / G], size=[w / G, h / G])
    uvl.data.foreach_set('uv', uv.ravel())
    me.update()
    left = int(sum(np.all(np.abs(uv[ls[f]:ls[f] + lt[f]]) < 1e-7, 1).any() for f in range(len(ls))))
    assert left == 0, left
    log('hem uv: density %.3f /m;' % dens, out)
    return out


if __name__ == '__main__':
    import bpy, sys
    for path in sys.argv[sys.argv.index('--') + 1:]:
        bpy.ops.wm.open_mainfile(filepath=path)
        band_uv(bpy.data.objects['Jeans'], log=lambda *a: print('[hem]', path.split('/')[-1], *a, flush=True))
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_mainfile(filepath=path, compress=True)
