"""Tel Aviv's landmarks, standing exactly where they are and as big as they are: their outlines and heights come from
OpenStreetMap (tools/tlv/landmarks.json, made by tools/tlv/fetch-landmarks.mjs), in the game's metres. Built here in
Blender (propkit for the detailed pieces), after the descriptions of the real ones. All shapes are this script's own.

    python blender/make_tlvlandmarks.py [--renders DIR] [--size 2048]

Writes:
  city/assets/tlvlm.glb       the towers, in place: the Azrieli Center (the round, triangular and square towers on the
                              mall) and the Shalom Meir Tower. Their facades are tiling textures made here (numpy),
                              with a lit-window texture as the emissive map (the game turns it up at night)
  city/assets/tlvlmd.glb      the detailed pieces, one baked atlas: the Jaffa Clock Tower and the Fire and Water
                              Fountain of Dizengoff Square in place, and the promenade's pieces at the origin
                              (Pergola, Bench, Lamp) for the game to instance
  city/assets/tlv/lm.json.txt the promenade's placements, the OSM buildings the models replace, and the footprints
                              for collision of the ones outside the map's area

Blender axes: x east (the game's x), y north (minus the game's z), z up. glTF turns that into the game's axes.
"""
import bpy, bmesh, sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import propkit as K
from propkit import Build, RX, RY, RZ
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'city', 'assets')
RENDERS = os.path.abspath(A[A.index('--renders') + 1]) if '--renders' in A else None
SIZE = int(A[A.index('--size') + 1]) if '--size' in A else 2048
LM = json.load(open(os.path.join(HERE, '..', 'tools', 'tlv', 'landmarks.json')))['items']
rng = np.random.default_rng(7)

K.SPEC['limestone'] = ('#d6c29a', 0.88, 0.0, 'concrete')
K.SPEC['limestone_dk'] = ('#bea77c', 0.9, 0.0, 'concrete')
K.SPEC['copper_green'] = ('#5e9480', 0.55, 0.3, 'paint')
K.SPEC['copper_dk'] = ('#3f6c5b', 0.6, 0.3, 'paint')
K.SPEC['clock_face'] = ('#f1ede2', 0.5, 0.0, 'plain')
K.SPEC['mosaic_blue'] = ('#263f63', 0.2, 0.0, 'plain')
K.SPEC['mosaic_amber'] = ('#7a5530', 0.2, 0.0, 'plain')
K.SPEC['water_pool'] = ('#3f7f99', 0.08, 0.0, 'plain')
K.SPEC['pool_tile'] = ('#9fc6d2', 0.4, 0.0, 'plain')
K.SPEC['paint_purple'] = ('#6a3c96', 0.45, 0.0, 'paint')
K.SPEC['paint_lime'] = ('#7fb239', 0.45, 0.0, 'paint')
K.SPEC['paint_cyan'] = ('#1f9ac0', 0.45, 0.0, 'paint')


def log(*a):
    print('[lm]', *a, flush=True)


def W(p, y=0.0):
    """game (x, z) -> Blender (x, y, z)"""
    return Vector((p[0], -p[1], y))


def ring_ccw(P):
    """the outline in Blender's x, y, counter-clockwise (outward normals for walls built a->b), no repeat at the end"""
    Q = [(p[0], -p[1]) for p in P]
    if len(Q) > 1 and abs(Q[0][0] - Q[-1][0]) < 1e-6 and abs(Q[0][1] - Q[-1][1]) < 1e-6:
        Q = Q[:-1]
    a = sum(Q[i - 1][0] * Q[i][1] - Q[i][0] * Q[i - 1][1] for i in range(len(Q))) / 2
    return Q if a > 0 else Q[::-1]


def centroid(Q):
    a = cx = cy = 0.0
    for i in range(len(Q)):
        x0, y0 = Q[i - 1]; x1, y1 = Q[i]
        c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    a /= 2
    return (cx / (6 * a), cy / (6 * a)) if abs(a) > 1e-9 else (sum(p[0] for p in Q) / len(Q), sum(p[1] for p in Q) / len(Q))


def inset(Q, d):
    """the outline moved in by d (simple miter; fine for these convex-ish shapes)"""
    n = len(Q); O = []
    for k in range(n):
        p, q, r = Q[k - 1], Q[k], Q[(k + 1) % n]
        e1 = Vector((q[0] - p[0], q[1] - p[1])).normalized(); e2 = Vector((r[0] - q[0], r[1] - q[1])).normalized()
        n1 = Vector((-e1.y, e1.x)); n2 = Vector((-e2.y, e2.x))           # (inward for a ccw ring)
        m = (n1 + n2); m = m.normalized() if m.length > 1e-6 else n1
        c = max(0.3, m.dot(n1))
        O.append((q[0] + m.x * d / c, q[1] + m.y * d / c))
    return O


# ---------------------------------------------------------------- facade textures (numpy, display sRGB values)
def image(name, arr, srgb=True):
    h, w = arr.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'   # (before the pixels: setting it after clears them)
    a = np.ones((h, w, 4), np.float32); a[..., :3] = np.clip(arr[::-1], 0, 1)
    im.pixels.foreach_set(a.ravel()); im.update()
    im.pack()
    return im


def grid_tex(cols, floors, px_mod, px_floor, cell):
    """a facade tile of cols modules x floors storeys: cell(u, v, i, j) -> (colour, light) per pixel row block,
    u, v in metres-fraction (0..1 across the module, 0..1 up the storey), i, j the module and storey"""
    H, Wd = floors * px_floor, cols * px_mod
    col = np.zeros((H, Wd, 3), np.float32); lit = np.zeros((H, Wd, 3), np.float32)
    u = (np.arange(px_mod) + 0.5) / px_mod; v = (np.arange(px_floor) + 0.5) / px_floor
    U, V = np.meshgrid(u, v)
    V = V[::-1]                                        # (row 0 at the top of the storey)
    for j in range(floors):
        for i in range(cols):
            c, l = cell(U, V, i, j)
            r0 = (floors - 1 - j) * px_floor
            col[r0:r0 + px_floor, i * px_mod:(i + 1) * px_mod] = c
            lit[r0:r0 + px_floor, i * px_mod:(i + 1) * px_mod] = l
    return col, lit


def C(h):
    h = h.lstrip('#'); return np.array([int(h[k:k + 2], 16) / 255 for k in (0, 2, 4)], np.float32)


def tex_azrieli():
    """the Azrieli towers' curtain wall: blue-grey reflective vision glass in 1.5 m modules, a silver spandrel at the
    floor, light mullions; storey 3.75 m. Lit windows: about a third, warm white"""
    glass_t, glass_b, spand, mull = C('#9aaebf'), C('#6f8597'), C('#8f9ba5'), C('#d3d8dc')   # (photos: silver-grey, sky in the glass)
    def cell(U, V, i, j):
        k = rng.uniform(-0.05, 0.05)
        g = glass_b[None, None] * (1 - V[..., None]) + glass_t[None, None] * V[..., None]
        g = g * (1 + k) + 0.10 * np.clip(V - 0.55, 0, 1)[..., None]           # (the sky in the top of the pane)
        c = np.where((V < 0.25)[..., None], spand[None, None] * (1 + 0.5 * k), g)
        m = (U < 0.04) | (U > 0.96) | (np.abs(V - 0.25) < 0.015) | (V > 0.98)
        c = np.where(m[..., None], mull[None, None], c)
        on = rng.random() < 0.25
        l = np.where(((V >= 0.28) & ~m)[..., None], (C('#ffe2b0') * (0.75 + 0.25 * rng.random()) if on else 0) * np.ones(3), 0)
        return c, l
    return grid_tex(8, 4, 128, 256, cell)


def tex_mall():
    """the Azrieli mall: white cladding panels, a dark glass ribbon a storey (5 m)"""
    pan, joint, glass = C('#e8e7e2'), C('#bdbcb6'), C('#2c3a44')
    def cell(U, V, i, j):
        c = np.ones(U.shape + (3,)) * pan * (1 + rng.uniform(-0.02, 0.02))
        c = np.where(((np.abs(V - 0.5) < 0.006) | (U < 0.01))[..., None], joint, c)
        rib = (V > 0.22) & (V < 0.52)
        c = np.where(rib[..., None], glass * (1 + 0.15 * V[..., None]), c)
        c = np.where((rib & (U < 0.02))[..., None], joint, c)
        l = np.where(rib[..., None], C('#ffe9c4') * 0.8 if rng.random() < 0.6 else 0, 0) * np.ones(3)
        return c, l
    return grid_tex(8, 2, 128, 256, cell)


def tex_shalom(solid=False):
    """the Shalom Meir Tower: cream mosaic tiles (its facade was made for it in Italy), a dark window band a storey
    with aluminium frames, 1.6 m modules, storey 3.6 m. The narrow ends: the tiles alone"""
    tile, glass, frame = C('#e7dcc3'), C('#29323a'), C('#a9adae')
    def cell(U, V, i, j):
        n = rng.uniform(-0.025, 0.025, U.shape)
        c = tile[None, None] * (1 + n[..., None] * 0.6)
        gl = (np.abs((U * 16) % 1 - 0.5) > 0.46) | (np.abs((V * 30) % 1 - 0.5) > 0.46)      # (the tile joints)
        c = np.where(gl[..., None], tile * 0.86, c)
        if solid:
            return c, np.zeros(U.shape + (3,))
        win = (V > 0.30) & (V < 0.90)
        c = np.where(win[..., None], glass[None, None] * (1 + 0.2 * V[..., None]), c)
        fr = win & ((U < 0.03) | (U > 0.97) | (np.abs(U - 0.5) < 0.012) | (np.abs(V - 0.31) < 0.01) | (np.abs(V - 0.89) < 0.01))
        c = np.where(fr[..., None], frame, c)
        on = rng.random() < 0.35
        l = np.where((win & ~fr)[..., None], (C('#fff0d0') * 0.85 if on else 0) * np.ones(3), 0)
        return c, l
    return grid_tex(8, 4, 128, 256, cell)


def tex_plain(hexc, noise=0.04, n=256):
    a = np.ones((n, n, 3), np.float32) * C(hexc)
    return a * (1 + rng.uniform(-noise, noise, (n, n, 1)))


def facade_mat(name, col, lit=None, rough=0.35, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = image(name + '_c', col)
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if lit is not None and lit.max() > 0:
        e = nt.nodes.new('ShaderNodeTexImage'); e.image = image(name + '_e', lit)
        nt.links.new(e.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.0
    return m


# ---------------------------------------------------------------- massing: an outline extruded, uv in modules
class Mass:
    def __init__(self, name):
        self.name = name; self.bm = bmesh.new(); self.mats = []; self.uv = self.bm.loops.layers.uv.new('UVMap')

    def mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def walls(self, Q, z0, z1, mat, umod, vmod, smooth=False, v0=None):
        """walls round the ccw outline Q from z0 to z1; u: metres along / umod, v: (z - v0) / vmod"""
        v0 = z0 if v0 is None else v0
        k = self.mi(mat); s = 0.0
        n = len(Q)
        for i in range(n):
            a, b = Q[i], Q[(i + 1) % n]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 1e-4:
                continue
            vs = [self.bm.verts.new((a[0], a[1], z0)), self.bm.verts.new((b[0], b[1], z0)),
                  self.bm.verts.new((b[0], b[1], z1)), self.bm.verts.new((a[0], a[1], z1))]
            f = self.bm.faces.new(vs); f.material_index = k; f.smooth = smooth
            us = [s / umod, (s + L) / umod, (s + L) / umod, s / umod]
            vv = [(z0 - v0) / vmod, (z0 - v0) / vmod, (z1 - v0) / vmod, (z1 - v0) / vmod]
            for lp, u, v in zip(f.loops, us, vv):
                lp[self.uv].uv = (u, v)
            s += L

    def cap(self, Q, z, mat, up=True, mod=8.0):
        k = self.mi(mat)
        vs = [self.bm.verts.new((p[0], p[1], z)) for p in (Q if up else Q[::-1])]
        f = self.bm.faces.new(vs); f.material_index = k
        for lp in f.loops:
            lp[self.uv].uv = (lp.vert.co.x / mod, lp.vert.co.y / mod)

    def box(self, c, size, mat, rot=0.0, bottom=False):
        """a box centred at c (x, y) from z c[2], size (x, y, z), turned rot about z"""
        hx, hy = size[0] / 2, size[1] / 2
        cs, sn = math.cos(rot), math.sin(rot)
        Q = [(c[0] + x * cs - y * sn, c[1] + x * sn + y * cs) for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy))]
        self.walls(Q, c[2], c[2] + size[2], mat, 4.0, 4.0)
        self.cap(Q, c[2] + size[2], mat)
        if bottom:
            self.cap(Q, c[2], mat, up=False)

    def done(self):
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        me = bpy.data.meshes.new(self.name); self.bm.to_mesh(me); self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob)
        return ob


def item(key, name):
    for it in LM[key]:
        if it['name'] == name:
            return it
    raise KeyError(name)


def build_towers():
    gA, lA = tex_azrieli(); gM, lM = tex_mall(); gS, lS = tex_shalom(); gS2, _ = tex_shalom(True)
    mGlass = facade_mat('lm_azr_glass', gA, lA, rough=0.18, metal=0.45)
    mMall = facade_mat('lm_azr_mall', gM, lM, rough=0.6)
    mShal = facade_mat('lm_shalom', gS, lS, rough=0.5)
    mShal2 = facade_mat('lm_shalom_end', gS2, None, rough=0.6)
    mRoof = facade_mat('lm_roof', tex_plain('#a4a29c', 0.08), None, rough=0.9)
    mCrown = facade_mat('lm_crown', tex_plain('#d9dcdd', 0.03), None, rough=0.4, metal=0.3)
    mDark = facade_mat('lm_plant', tex_plain('#5b5f62', 0.06), None, rough=0.7)
    obs = []
    # ---- Azrieli: the mall (5 storeys, 24 m) and the three towers on it
    mall = ring_ccw(item('azrieli', 'Azrieli Mall')['p'])
    M = Mass('LM_azrieli')
    M.walls(mall, 0, 24, mMall, 16.0, 10.0); M.cap(mall, 24, mRoof)
    for nm in ('Azrieli Circular', 'Azrieli Triangular', 'Azrieli Square'):
        it = item('azrieli', nm); Q = ring_ccw(it['p']); H = it['h']; round_ = nm.endswith('Circular')
        crown = 1.6                                         # (photos: the grid runs to a flat top)
        M.walls(Q, 0, H - crown, mGlass, 12.0, 15.0, smooth=round_)
        I = inset(Q, 0.6)
        M.walls(Q, H - crown, H - crown + 1.2, mCrown, 8, 8, smooth=round_)              # (the band under the crown)
        M.walls(I, H - crown + 1.2, H, mCrown if not round_ else mGlass, 12.0, 15.0, smooth=round_, v0=0)
        M.cap(I, H, mRoof)
        I2 = inset(Q, 0.9)
        M.walls(I2, H - 0.2, H + 1.1, mCrown, 8, 8, smooth=round_)                         # (the parapet)
        c = centroid(Q)
        if False:                                          # (no fins: the photos show a plain top)
            R = sum(math.hypot(p[0] - c[0], p[1] - c[1]) for p in Q) / len(Q)
            for k in range(36):
                a = 2 * math.pi * k / 36
                M.box((c[0] + (R + 0.25) * math.cos(a), c[1] + (R + 0.25) * math.sin(a), H - crown + 1.2), (0.5, 0.18, crown - 1.2), mCrown, a)
        M.box((c[0], c[1], H), (9, 7, 4.5), mDark, 0.3)                                      # (the plant room)
        M.box((c[0] + 3, c[1] - 2, H + 4.5), (3, 3, 2.5), mDark, 0.3)
    obs.append(M.done())
    # ---- Shalom Meir: the long faces windowed, the narrow ends tiled; a plant floor and a mast on the roof
    it = item('shalom', 'Shalom Meir Tower'); Q = ring_ccw(it['p']); H = it['h']
    S = Mass('LM_shalom')
    n = len(Q)
    for i in range(n):
        a, b = Q[i], Q[(i + 1) % n]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        S.walls([a, b], 0, H - 11.0, mShal if L > 40 else mShal2, 12.8, 14.4)
    # (walls() closes the loop: a two-point "outline" gives the face a->b and its back b->a, harmless inside)
    # the top, as in photos: a blank cream band (where the name sign is), a glazed storey set back, a thin roof slab
    mTop = facade_mat('lm_shalom_top', tex_plain('#2f3d47', 0.05), None, rough=0.15, metal=0.4)
    I = inset(Q, 0.6)
    S.walls(Q, H - 11.0, H - 6.0, mShal2, 12.8, 14.4)
    S.cap(Q, H - 6.0, mRoof)
    S.walls(I, H - 6.0, H - 1.2, mTop, 3.0, 4.8)
    c = centroid(Q); ang = math.atan2(Q[1][1] - Q[0][1], Q[1][0] - Q[0][0])
    e = [math.hypot(Q[(i + 1) % n][0] - Q[i][0], Q[(i + 1) % n][1] - Q[i][1]) for i in range(n)]
    S.box((c[0], c[1], H - 1.2), (e[0] + 1.2, e[1] + 1.2, 1.2), mCrown, ang, bottom=True)                    # (the roof slab)
    S.box((c[0], c[1], H), (20, 10, 5), mDark, math.atan2(Q[1][1] - Q[0][1], Q[1][0] - Q[0][0]))
    S.box((c[0], c[1], H + 5), (0.7, 0.7, 12), mCrown)                                         # (the mast, to 142 m)
    obs.append(S.done())
    # ---- the Jaffa clock tower's square: limestone pavers round it (the map's data ends north of Jaffa: no ground)
    it = item('jaffaclock', 'Jaffa Clock Tower'); Q = ring_ccw(it['p']); c = centroid(Q)
    a = math.atan2(Q[1][1] - Q[0][1], Q[1][0] - Q[0][0]); cs, sn = math.cos(a), math.sin(a)
    sq = [(c[0] + x * cs - y * sn, c[1] + x * sn + y * cs) for x, y in ((-25, -25), (25, -25), (25, 25), (-25, 25))]
    pav = np.ones((512, 512, 3), np.float32) * C('#cbbd9e')
    yy, xx = np.mgrid[0:512, 0:512]
    rows = yy // 64; off = (rows % 2) * 48
    pav *= (1 + rng.uniform(-0.06, 0.06, (8, 6, 1)).repeat(64, 0).repeat(96, 1)[:512, :512][..., :1] * 0 + rng.uniform(-0.03, 0.03, (512, 512, 1)))
    j = ((yy % 64) < 3) | (((xx + off) % 96) < 3)
    pav[j] *= 0.78
    mPav = facade_mat('lm_jaffa_pavers', pav, None, rough=0.85)
    P = Mass('LM_jaffasquare')
    P.cap(sq, 0.06, mPav, mod=4.0)
    P.walls(sq, -0.6, 0.06, mPav, 4.0, 4.0)
    obs.append(P.done())
    return obs


# ---------------------------------------------------------------- the detailed pieces (propkit, one atlas)
def arch_poly(w, h, n=10):
    """an arched opening, w wide, h tall to the crown (a round arch on top)"""
    r = w / 2; P = [(-r, 0), (r, 0)]
    for k in range(n + 1):
        a = math.pi * k / n
        P.append((r * math.cos(a), h - r + r * math.sin(a)))
    return P


def clock_tower():
    """the Jaffa Clock Tower (1903), as in photos: a slender square shaft of warm limestone in three storeys, each a
    little narrower, with corner quoins and a cornice; one tall narrow arched window a face (dark glass behind iron
    tracery; the 1966 mosaics), the door on the street side; on top a green copper roof with a gable on each face, a
    clock in each gable, and a small green lantern under a pointed spire"""
    it = item('jaffaclock', 'Jaffa Clock Tower'); Q = ring_ccw(it['p']); H = it['h']
    c = centroid(Q); ang = math.atan2(Q[1][1] - Q[0][1], Q[1][0] - Q[0][0])
    side = sum(math.hypot(Q[(i + 1) % len(Q)][0] - Q[i][0], Q[(i + 1) % len(Q)][1] - Q[i][1]) for i in range(len(Q))) / len(Q)
    s = side / 6.2                                          # (scaled to its real outline)
    B = Build('LM_jaffaclock')
    B.box((6.7 * s, 6.7 * s, 0.6), 'limestone_dk', bevel=0.04)
    zt = H - 0.4                                            # (the shaft's top cornice ends at the outline's height)
    levels = [(0.6, 7.0, 6.2), (7.35, 13.0, 5.75), (13.35, zt, 5.35)]
    for li, (z0, z1, w) in enumerate(levels):
        w *= s
        B.box((w, w, z1 - z0), 'limestone', at=(0, 0, z0), bevel=0.03)
        for cx, cy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                                # (corner quoins)
            B.box((0.6 * s, 0.6 * s, z1 - z0), 'limestone_dk', at=(cx * (w / 2 - 0.22 * s), cy * (w / 2 - 0.22 * s), z0), bevel=0.03)
        B.box((w + 0.55 * s, w + 0.55 * s, 0.35), 'limestone_dk', at=(0, 0, z1), bevel=0.08)  # (the cornice)
        B.box((w + 0.3 * s, w + 0.3 * s, 0.14), 'limestone', at=(0, 0, z1 - 0.14), bevel=0.03)
        for f in range(4):                                  # (each face)
            rot = RZ(90 * f)
            def P(x, y, z):
                v = rot @ Vector((x, y, z)); return (v.x, v.y, v.z)
            if li == 0 and f == 0:                          # (the door, a plaque above it)
                aw, ah, zb, key = 1.5 * s, 3.6, z0 + 0.1, 'wood'
                B.box((1.3 * s, 0.1, 0.9), 'limestone_dk', at=P(0, -w / 2 - 0.03, z0 + 4.4), rot=rot, bevel=0.02)
            elif li == 0:
                aw, ah, zb, key = 1.3 * s, 3.8, z0 + 1.3, 'mosaic_blue'
            elif li == 1:
                aw, ah, zb, key = 1.35 * s, 3.9, z0 + 0.8, 'mosaic_blue' if f % 2 else 'mosaic_amber'
                B.box((0.7 * s, 0.1, 0.55), 'limestone_dk', at=P(0, -w / 2 - 0.03, z0 + 4.95), rot=rot, bevel=0.02)
            else:
                aw, ah, zb, key = 1.25 * s, 3.0, z0 + 0.7, 'mosaic_blue'
            B.prism(arch_poly(aw, ah), 0.12, key, axis='y', at=P(0, -w / 2 - 0.02, zb), rot=rot)
            B.prism(arch_poly(aw + 0.45 * s, ah + 0.25), 0.08, 'limestone_dk', axis='y', at=P(0, -w / 2 + 0.03, zb - 0.12), rot=rot)
            for k in range(1, 4):                           # (the iron tracery: thin bars across the glass)
                B.box((aw * 0.92, 0.05, 0.04), 'iron', at=P(0, -w / 2 - 0.1, zb + ah * k / 4.3), rot=rot)
            B.box((0.04, 0.05, ah - 0.3), 'iron', at=P(0, -w / 2 - 0.1, zb + 0.1), rot=rot)
    # the roof: green copper, a gable on each face over the top cornice, a clock in each gable
    zr = zt + 0.35; w = 5.35 * s + 0.35; gh = 3.7
    tri = [(-w / 2, 0), (w / 2, 0), (0, gh)]
    B.prism(tri, w, 'copper_green', axis='y', at=(0, 0, zr))
    B.prism(tri, w, 'copper_green', axis='y', at=(0, 0, zr), rot=RZ(90))
    B.cyl(w * 0.71, 0.05, gh, 'copper_green', at=(0, 0, zr), segs=4, rot=RZ(45))
    for f in range(4):
        rot = RZ(90 * f)
        def P(x, y, z):
            v = rot @ Vector((x, y, z)); return (v.x, v.y, v.z)
        B.prism([(-w / 2 - 0.1, -0.05), (w / 2 + 0.1, -0.05), (0, gh + 0.1)], 0.1, 'copper_dk', axis='y', at=P(0, -w / 2 - 0.02, zr), rot=rot)
        zc = zr + 1.35; R = 0.8
        B.cyl(R + 0.1, R + 0.1, 0.1, 'limestone', at=P(0, -w / 2 - 0.1, zc), rot=rot @ RX(90), segs=36)
        B.cyl(R, R, 0.1, 'clock_face', at=P(0, -w / 2 - 0.16, zc), rot=rot @ RX(90), segs=36)
        for t in range(12):
            a = 2 * math.pi * t / 12
            B.box((0.05, 0.04, 0.15 if t % 3 == 0 else 0.09), 'paint_black', at=P(math.sin(a) * R * 0.82, -w / 2 - 0.21, zc + math.cos(a) * R * 0.82 - 0.045), rot=rot @ RY(-math.degrees(a)))
        B.box((0.06, 0.04, R * 0.5), 'paint_black', at=P(0, -w / 2 - 0.24, zc), rot=rot @ RY(-60))
        B.box((0.045, 0.04, R * 0.75), 'paint_black', at=P(0, -w / 2 - 0.25, zc), rot=rot @ RY(0))
    # the lantern: a small green box with arched openings, a pointed spire, a ball and a rod
    zl = zr + gh - 0.7; lw = 1.5
    B.box((lw, lw, 1.7), 'copper_green', at=(0, 0, zl), bevel=0.03)
    for f in range(4):
        rot = RZ(90 * f); v = rot @ Vector((0, -lw / 2 - 0.02, zl + 0.3))
        B.prism(arch_poly(0.6, 1.0), 0.06, 'glass_dark', axis='y', at=(v.x, v.y, v.z), rot=rot)
    B.box((lw + 0.3, lw + 0.3, 0.15), 'copper_dk', at=(0, 0, zl + 1.7), bevel=0.03)
    B.cyl(1.0, 0.03, 2.8, 'copper_green', at=(0, 0, zl + 1.85), segs=4, rot=RZ(45))
    B.ball(0.16, 'copper_dk', at=(0, 0, zl + 4.7), sub=2)
    B.cyl(0.035, 0.03, 0.8, 'iron', at=(0, 0, zl + 4.6), segs=8)
    ob = B.done()
    ob.rotation_euler = (0, 0, ang); ob.location = (c[0], c[1], 0)
    return ob


def fountain():
    """the Fire and Water Fountain (Yaacov Agam, 1986) in its round pool at the middle of Dizengoff Square: a stack of
    great toothed rings on a steel column, each painted in bands of colour, a fire cup on top"""
    it = item('dizengoff', 'Fire and Water Fountain'); Q = ring_ccw(it['p']); c = centroid(Q)
    R = sum(math.hypot(p[0] - c[0], p[1] - c[1]) for p in Q) / len(Q)
    B = Build('LM_fountain')
    B.lathe([(0, 0), (R, 0), (R, 0.5), (R - 0.45, 0.5), (R - 0.45, 0.1), (0, 0.1)], 'terrazzo', segs=64)     # (the rim)
    B.cyl(R - 0.46, R - 0.46, 0.02, 'pool_tile', at=(0, 0, 0.1), segs=64)                                      # (the pool's floor)
    B.cyl(R - 0.47, R - 0.47, 0.02, 'water_pool', at=(0, 0, 0.34), segs=64)
    B.cyl(1.3, 1.1, 0.7, 'concrete_dark', at=(0, 0, 0.3), segs=24, bevel=0.05)
    B.cyl(0.32, 0.32, 7.6, 'steel', at=(0, 0, 1.0), segs=20)
    cols = ['paint_red', 'paint_orange', 'paint_yellow', 'paint_lime', 'paint_green', 'paint_cyan', 'paint_blue', 'paint_purple']
    for d, (z, r, hgt) in enumerate(((1.15, 2.4, 1.05), (2.45, 2.05, 1.0), (3.7, 1.75, 0.95), (4.9, 1.45, 0.9), (6.05, 1.15, 0.8))):
        nsec, teeth = 16, 3
        for k in range(nsec):
            a0 = 2 * math.pi * k / nsec; a1 = 2 * math.pi * (k + 1) / nsec
            P = [(0.0, 0.0)]
            m = teeth * 4
            for t in range(m + 1):
                a = a0 + (a1 - a0) * t / m
                rr = r + (0.16 if (t % 4) in (1, 2) else 0.0)                                   # (the gear's teeth)
                P.append((rr * math.cos(a), rr * math.sin(a)))
            B.prism(P, hgt, cols[(k + d * 3) % len(cols)], axis='z', at=(0, 0, z + hgt / 2))
        B.cyl(r * 0.55, r * 0.55, hgt + 0.06, 'paint_white', at=(0, 0, z - 0.03), segs=32)
    B.lathe([(0, 0), (0.3, 0), (0.55, 0.35), (0.6, 0.42), (0, 0.3)], 'chrome', segs=24, at=(0, 0, 8.6))
    for k in range(8):                                     # (the water jets' nozzles round the rim)
        a = 2 * math.pi * k / 8
        B.cyl(0.08, 0.06, 0.25, 'steel', at=((R - 1.0) * math.cos(a), (R - 1.0) * math.sin(a), 0.3), segs=8)
    ob = B.done(); ob.location = (c[0], c[1], 0)
    return ob


def pergola():
    """one of the promenade's big pergolas (about 130 m2): white steel columns, deep beams, timber slats above"""
    B = Build('Pergola')
    for x in (-5.6, 0, 5.6):
        for y in (-4.6, 4.6):
            B.box((0.3, 0.3, 3.6), 'paint_white', at=(x, y, 0), bevel=0.02)
    for y in (-4.6, 4.6):
        B.box((11.8, 0.3, 0.45), 'paint_white', at=(0, y, 3.6), bevel=0.02)
    for x in (-5.6, 0, 5.6):
        B.box((0.25, 9.8, 0.35), 'paint_white', at=(x, 0, 3.7), bevel=0.02)
    for k in range(40):
        B.box((11.8, 0.09, 0.14), 'wood_light', at=(0, -4.75 + k * 0.245, 4.05))
    for x in (-5.6, 0, 5.6):
        for y in (-4.6, 4.6):
            B.box((0.6, 0.6, 0.1), 'concrete', at=(x, y, 0))
    return B.done()


def bench():
    """a promenade bench: a concrete block, a timber seat and back"""
    B = Build('Bench')
    B.box((2.0, 0.55, 0.38), 'concrete', bevel=0.04)
    for k in range(5):
        B.box((2.1, 0.1, 0.05), 'wood', at=(0, -0.22 + k * 0.11, 0.38), bevel=0.01)
    for k in range(3):
        B.box((2.1, 0.05, 0.1), 'wood', at=(0, 0.3, 0.55 + k * 0.14), rot=RX(-12), bevel=0.01)
    for x in (-0.85, 0.85):
        B.box((0.08, 0.08, 0.5), 'steel', at=(x, 0.32, 0.38), rot=RX(-12))
    return B.done()


def lamp():
    """a promenade lamp: a slim grey pole, 7 m, a long head toward the walk"""
    B = Build('Lamp')
    B.cyl(0.2, 0.2, 0.3, 'concrete_dark', segs=12)
    B.cyl(0.09, 0.06, 7.0, 'paint_grey', at=(0, 0, 0.3), segs=12)
    B.box((0.25, 1.1, 0.12), 'paint_grey', at=(0, -0.45, 7.2), bevel=0.03)
    B.box((0.18, 0.7, 0.03), 'emit_warm', at=(0, -0.6, 7.18))
    return B.done()


# ---------------------------------------------------------------- the promenade's placements
def promenade_places():
    """along the promenade's ways: a lamp every 26 m on the sea side, a bench every 34 m on the land side facing the
    sea, a pergola every 160 m on the sea side (the game's x: the sea lies west, toward -x)"""
    P = []
    for it in LM['promenade']:
        pts = it['p']
        if len(pts) < 2 or it['tags'].get('highway') != 'pedestrian':
            continue
        acc = {'lamp': 13.0, 'bench': 20.0, 'perg': 70.0}
        for k in range(1, len(pts)):
            a, b = pts[k - 1], pts[k]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.5:
                continue
            ux, uz = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            nx, nz = -uz, ux                                   # (a normal; turned to point at the sea, -x)
            if nx > 0:
                nx, nz = -nx, -nz
            s = 0.0
            while True:
                step = min(acc.values())
                if s + step > L:
                    for kk in acc:
                        acc[kk] -= L - s
                    break
                s += step
                for kk in acc:
                    acc[kk] -= step
                x, z = a[0] + ux * s, a[1] + uz * s
                yaw_sea = math.atan2(-nz, nx)                   # (the piece's front, Blender -y, turned to the sea)
                for kk in list(acc):
                    if acc[kk] > 1e-6:
                        continue
                    if kk == 'lamp':
                        P.append(['Lamp', round(x + nx * 3.5, 2), round(z + nz * 3.5, 2), round(math.atan2(nz, -nx) + math.pi, 3)]); acc[kk] = 26.0
                    elif kk == 'bench':
                        P.append(['Bench', round(x - nx * 2.5, 2), round(z - nz * 2.5, 2), round(yaw_sea, 3)]); acc[kk] = 34.0
                    else:
                        P.append(['Pergola', round(x + nx * 9.0, 2), round(z + nz * 9.0, 2), round(math.atan2(uz, ux), 3)]); acc[kk] = 160.0
    return P


# ---------------------------------------------------------------- renders
def render_views(obs, name, views):
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 640, 640
    sc.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.62, 0.72, 0.85, 1)
    if 'Sun' not in bpy.data.objects:
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); sun.data.energy = 3.2
        sun.rotation_euler = (math.radians(45), 0, math.radians(-35)); sc.collection.objects.link(sun)
    night = name.endswith('_night')
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.02, 0.03, 0.06, 1) if night else (0.62, 0.72, 0.85, 1)
    bpy.data.objects['Sun'].data.energy = 0.05 if night else 3.2
    for m in bpy.data.materials:
        if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and m.name.startswith('lm_') and m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].is_linked:
            m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 2.0 if night else 0.0
    show = set(obs)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            o.hide_render = o not in show
    lo = Vector((1e9, 1e9, 1e9)); hi = -lo
    for o in obs:
        for v in o.bound_box:
            p = o.matrix_world @ Vector(v); lo = Vector(map(min, lo, p)); hi = Vector(map(max, hi, p))
    ctr = (lo + hi) / 2; ext = (hi - lo).length
    for vi, (az, el, zoom, tz) in enumerate(views):
        cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam
        cam.data.lens = 35; cam.data.clip_end = 5000
        tgt = Vector((ctr.x, ctr.y, lo.z + (hi.z - lo.z) * tz))
        d = ext * zoom
        cam.location = tgt + Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))) * d
        cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
        sc.render.filepath = os.path.join(RENDERS, '%s_%d.png' % (name, vi)); sc.render.image_settings.file_format = 'PNG'
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)


def export(obs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_extras=True, export_yup=True,
                              export_apply=True, export_materials='EXPORT', export_animations=False,
                              export_image_format='JPEG', export_jpeg_quality=86, export_draco_mesh_compression_enable=False)
    log('wrote', path, os.path.getsize(path))


def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    towers = build_towers()
    export(towers, os.path.join(OUT, 'tlvlm.glb'))
    det = [clock_tower(), fountain(), pergola(), bench(), lamp()]
    for o in det[2:]:
        o.location = (0, 0, 0)
    K.bake_and_export(det, os.path.join(OUT, 'tlvlmd.glb'), size=SIZE, name='TlvLandmarks', samples=24)
    places = promenade_places()
    hide = [LM['shalom'][0]['id'], item('dizengoff', 'Fire and Water Fountain')['id'],
            'w1019049235']                                  # (the fountain's sculpture has its own outline, 9 m: our model stands there)
    foot = {k: [[round(p[0], 2), round(p[1], 2)] for p in item(*kn)['p']] for k, kn in
            (('azr_c', ('azrieli', 'Azrieli Circular')), ('azr_t', ('azrieli', 'Azrieli Triangular')),
             ('azr_s', ('azrieli', 'Azrieli Square')), ('azr_m', ('azrieli', 'Azrieli Mall')),
             ('clock', ('jaffaclock', 'Jaffa Clock Tower')))}
    hts = {'azr_c': 187, 'azr_t': 169, 'azr_s': 154, 'azr_m': 24, 'clock': item('jaffaclock', 'Jaffa Clock Tower')['h']}
    json.dump({'attribution': '© OpenStreetMap contributors (ODbL)', 'hide': hide, 'places': places, 'foot': foot, 'h': hts},
              open(os.path.join(OUT, 'tlv', 'lm.json.txt'), 'w'), separators=(',', ':'))
    rep = {o.name: tris(o) for o in towers + det}
    rep['places'] = {k: sum(1 for p in places if p[0] == k) for k in ('Lamp', 'Bench', 'Pergola')}
    log('report', json.dumps(rep))
    json.dump(rep, open(os.path.join(OUT, 'tlvlm_report.json'), 'w'), indent=1)
    if RENDERS:
        os.makedirs(RENDERS, exist_ok=True)
        render_views([towers[0]], 'azrieli', [(-60, 12, 0.75, 0.45), (30, 25, 0.8, 0.5), (200, 6, 0.6, 0.6)])
        render_views([towers[0]], 'azrieli_night', [(-60, 8, 0.75, 0.45)])
        render_views([towers[1]], 'shalom', [(-70, 10, 0.9, 0.45), (20, 20, 0.9, 0.5), (160, 35, 1.0, 0.6)])
        render_views([det[0]], 'clock', [(-80, 8, 1.6, 0.45), (10, 20, 1.7, 0.5), (130, 2, 1.4, 0.75)])
        render_views([det[1]], 'fountain', [(-70, 15, 1.0, 0.3), (40, 35, 1.1, 0.3), (160, 5, 0.8, 0.45)])
        for o, nm in ((det[2], 'pergola'), (det[3], 'bench'), (det[4], 'lamp')):
            render_views([o], nm, [(-60, 20, 1.3, 0.4)])


main()
