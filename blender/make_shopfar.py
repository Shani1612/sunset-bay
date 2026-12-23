"""The street shops seen from further off: city/assets/tlv/... st/far.json.txt (tools/test/bvenv/bin/python blender/make_shopfar.py [--only 101,102] [--renders DIR]).

Each type of shop (city/assets/st/st_<n>.glb) as one small mesh with its colours in the vertices: what its textures and
its baked light give each face, the room and the goods in it too, so that from across the street it is still a real room and
not a picture. Two sizes: F<n> (a few thousand triangles) and G<n> (a few hundred): [triangles, corners as base64 int16 (1/2000 m), a colour a
triangle as base64 bytes (square roots of linear)]. The colour's fourth byte: 255 where the light is
baked in (inside), 0 outside (lit by the game's sun), 84 the sign board, 171 the awning. In the shop's own frame: x to the right as one faces into it,
y up from its floor, z out to the street. Also where the sign's letters and its board are."""
import bpy, sys, os, re, json, math, base64, numpy as np, time
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(ROOT, 'city', 'assets')
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
RECS = {o['n']: o for o in json.load(open(os.path.join(A, 'tlv', 'street_shops.json.txt')))['shops']}
ONLY = [int(x) for x in arg('--only', ','.join(map(str, sorted(RECS)))).split(',')]; REN = arg('--renders'); T0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
_img = {}; BC = {}                   # (BC: the sign board's own colour, for the copies to be painted over)
PLAIN = re.compile(r'_(floor|ceiling|wall|dado|board|awning|slab|jamb|jambd|nose|frame|shelfw|white|cream|wood|redlam|marble|steel|black|glowsignLit|counter)\w*$')     # (what is drawn as it is, if it's large)


def px(im, full=False):
    if im.name not in _img:
        w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)
        k = 1 if full else max(1, max(w, h) // 256); a = a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, 4).mean((1, 3)); _img[im.name] = a
    return _img[im.name]


def sample(a, uv, wrap=True):
    h, w = a.shape[:2]; u = uv[:, 0] % 1 if wrap else np.clip(uv[:, 0], 0, 0.9999); v = uv[:, 1] % 1 if wrap else np.clip(uv[:, 1], 0, 0.9999)
    return a[np.minimum((v * h).astype(int), h - 1), np.minimum((u * w).astype(int), w - 1)]


def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def one(n):
    o = RECS[n]; before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(A, 'st', 'st_%d.glb' % n))
    obs = [x for x in bpy.data.objects if x not in before]; fx, fz = o['f']; V, F, C, AL, BIG, MC = [], [], [], [], [], {}; nv = 0; info = {}; AW = None
    lmf = os.path.join(A, 'st', 'lm_%d.jpg' % n); LM = lin(px(bpy.data.images.load(lmf), True)[..., :3])
    for ob in obs:
        if ob.type != 'MESH' or 'glass' in ob.name.lower(): continue
        me = ob.data; me.calc_loop_triangles(); M = np.array(ob.matrix_world); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        x, y, z = co[:, 0], co[:, 2], -co[:, 1]; dx, dz = x - o['o'][0], z - o['o'][1]             # (Blender to the game, to the shop's frame)
        P = np.stack([-dx * fz + dz * fx, y - o['y'], -(dx * fx + dz * fz)], 1)
        nt = len(me.loop_triangles); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tv = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get('material_index', mi)
        tl = tl.reshape(-1, 3); tv = tv.reshape(-1, 3); uvs = []
        for l in me.uv_layers: a = np.empty(len(me.loops) * 2, np.float32); l.data.foreach_get('uv', a); uvs.append(a.reshape(-1, 2))
        for k, s in enumerate(ob.material_slots):
            m = s.material; f = np.where(mi == k)[0]
            if not len(f) or 'Glass' in m.name: continue
            nm = m.name.split('.')[0]; pts = P[tv[f]].reshape(-1, 3)
            if nm.endswith('lettersLit'): pts = pts[pts[:, 2] > -0.1]
            if nm.endswith(('lettersLit', '_board_out')) and len(pts): info[nm.split('_')[-1] if 'letters' in nm else 'board'] = [[round(float(v), 3) for v in pts.min(0)], [round(float(v), 3) for v in pts.max(0)]]
            if nm.endswith('lettersLit') or 'apron' in nm: continue
            b = m.node_tree.nodes.get('Principled BSDF'); base = np.array(b.inputs['Base Color'].default_value[:3]); em = np.array(b.inputs['Emission Color'].default_value[:3]) * b.inputs['Emission Strength'].default_value; img = None; q = [b.inputs['Base Color']]; fac = np.ones(3)
            while q:
                i = q.pop()
                for L in i.links:
                    nd = L.from_node
                    if nd.type == 'TEX_IMAGE': img = nd.image
                    else:
                        for j in nd.inputs:
                            if j.type == 'RGBA':
                                q.append(j)
                                if not j.links and nd.type == 'MIX': fac = np.array(j.default_value[:3])
            c = np.tile(base if not b.inputs['Base Color'].links else fac, (len(f), 1)).astype(np.float32); keep = np.ones(len(f), bool)
            if img and uvs:
                uv = uvs[0][tl[f]].mean(1); t = sample(px(img), uv); c = c * lin(t[:, :3]); keep = t[:, 3] > 0.3
            inn = not (nm.endswith('_out') or '_out' in nm); al = 1.0 if inn else 0.33 if nm.endswith('_board_out') else 0.67 if nm.endswith('_awning_out') else 0.0
            if nm.endswith('Lit'): c = np.maximum(c, 0) * 0 + np.clip(np.where(em.max() > 0, em / max(1, em.max()), base), 0, 1) * 0.95; al = 1.0
            elif inn and nm in o['mats'] and len(uvs) > 1: c = np.clip(c * sample(LM, uvs[1][tl[f]].mean(1), False) * 2.0, 0, 1)
            elif inn: c = c * 0.6
            if nm.endswith('_board_out'): BC[n] = [round(float(v), 4) for v in fac]
            if nm.endswith('_awning_out'):       # (its stripes: 96 of the picture's pixels each, a metre to the picture)
                a_ = lin(px(img)[..., :3]).mean(0); n_ = 1024 / 96; ST = [a_[int((i + .5) / n_ * len(a_))] for i in range(10)]; sat = [1 - q.min() / max(q.max(), 1e-3) for q in ST]; Q = P[tv[f]].reshape(-1, 3); x0, x1 = Q[:, 0].min(), Q[:, 0].max(); far = Q[Q[:, 2] > Q[:, 2].max() - 0.02]
                AW = dict(x0=x0, x1=x1, z0=Q[:, 2].min(), z1=Q[:, 2].max(), y2=Q[:, 1].max(), y1=far[:, 1].max(), y0=far[:, 1].min(), ST=ST, mean=a_.mean(0)); info['aw'] = round(float(np.mean([v > 0.36 for v in sat])), 2); continue
            f = f[keep]; c = c[keep]
            V.append(P[tv[f]].reshape(-1, 3)); F.append(np.arange(len(f) * 3).reshape(-1, 3) + nv); nv += len(f) * 3; C.append(np.repeat(c, 3, 0)); AL.append(np.full(len(f) * 3, al)); MC.setdefault(nm, []).append(c); BIG.append(np.full(len(f), bool(PLAIN.search(nm))))
    for ob in obs: bpy.data.objects.remove(ob)
    # (behind it all a plain floor, ceiling, back and sides, so that no gap in the simple one looks through)
    W2, D2, H2 = o['W'] / 2 + 0.03, o['D'] + 0.03, o['h'] + 0.03; mean = lambda k: next((np.concatenate(MC[j]).mean(0) for j in MC if re.search(k, j)), np.array([0.3, 0.27, 0.23]))
    for k, q in (('_floor', [(-W2, .015, .1), (W2, .015, .1), (W2, .015, -D2), (-W2, .015, -D2)]), ('_ceiling', [(-W2, H2, -D2), (W2, H2, -D2), (W2, H2, .02), (-W2, H2, .02)]), ('_wall', [(-W2, 0, -D2), (W2, 0, -D2), (W2, H2, -D2), (-W2, H2, -D2)]),
                 ('_wall', [(-W2, 0, 0), (-W2, 0, -D2), (-W2, H2, -D2), (-W2, H2, 0)]), ('_wall', [(W2, 0, -D2), (W2, 0, 0), (W2, H2, 0), (W2, H2, -D2)])):
        V.append(np.array([q[0], q[1], q[2], q[0], q[2], q[3]], np.float32)); F.append(np.arange(6).reshape(2, 3) + nv); nv += 6; C.append(np.tile(np.clip(mean(k), 0.02, 1), (6, 1))); AL.append(np.full(6, 1.0)); BIG.append(np.full(2, True))
    V = np.concatenate(V); F = np.concatenate(F); C = np.concatenate(C); AL = np.concatenate(AL); out = []
    e1, e2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]; ar = np.linalg.norm(np.cross(e1, e2), axis=1) / 2
    fc = np.concatenate([C[F].mean(1), AL[F[:, 0]][:, None]], 1); T3 = V[F]; cen = T3.mean(1); big = np.concatenate(BIG)
    for tag, cell, most, amin in (('F', (0.36, 0.27, 0.42), 270, 0.05), ('G', (0.85, 0.62, 1.1), 34, 0.35)):
        pl = big & (ar > amin) & (cen[:, 1] < 4.2); tri = [T3[pl]]; col = [fc[pl]]
        # (what's left, the goods and the small things: a box of its strongest colour for every cell they fill)
        r = np.where(~pl & (ar > 1e-6) & (cen[:, 1] < 3.9))[0]; K = np.floor(cen[r] / np.array(cell)).astype(int); u, iv = np.unique(np.concatenate([K, np.round(fc[r, 3:] * 3).astype(int)], 1), axis=0, return_inverse=True); iv = iv.reshape(-1); L = []
        for c in range(len(u)):
            q = r[iv == c]; at = ar[q].sum(); lo = T3[q].min((0, 1)); hi = T3[q].max((0, 1)); mid = (np.array(u[c][:3]) + 0.5) * cell; h = np.array(cell) * 0.62; lo = np.maximum(lo, mid - h); hi = np.minimum(hi, mid + h)
            if (hi - lo).min() < 0 or np.sort(hi - lo)[1] < 0.03: continue
            b_ = (np.sqrt(np.clip(fc[q, :3], 0, 1)) * 5).astype(int) @ np.array([1, 10, 100]); w = np.bincount(b_, ar[q] * (0.12 + fc[q, :3].mean(1))); k = q[b_ == w.argmax()]; L.append((at * min(1.0, np.prod(np.maximum(hi - lo, 0.05)) ** 0.33 * 3), lo, hi, np.append((fc[k, :3] * ar[k][:, None]).sum(0) / ar[k].sum(), u[c][3] / 3)))
        L.sort(key=lambda t: -t[0])
        for _, lo, hi, c in L[:most]:
            X = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)])
            fs = [(1, 5, 7, 1.0), (1, 7, 3, 1.0), (2, 3, 7, 1.12), (2, 7, 6, 1.12)] + ([(0, 1, 3, 0.8), (0, 3, 2, 0.8)] if lo[0] > 0 else [(5, 4, 6, 0.8), (5, 6, 7, 0.8)])
            tri.append(np.array([X[list(f[:3])] for f in fs])); col.append(np.array([np.append(np.clip(c[:3] * f[3], 0, 1), c[3]) for f in fs]))
        if AW:                                    # (the awning: a strip a stripe close up, one colour from afar)
            w_ = 96 / 1024 if tag == 'F' else 99; x = AW['x0']; i = 0
            while x < AW['x1'] - 1e-3:
                xe = min(AW['x1'], x + w_); c_ = AW['ST'][i % 10] if tag == 'F' else AW['mean']; i += 1; A_, B_, C_ = (AW['y2'], AW['z0']), (AW['y1'], AW['z1']), (AW['y0'], AW['z1'])
                for (ya, za), (yb, zb) in ((A_, B_), (B_, C_)): tri.append(np.array([[[x, ya, za], [xe, ya, za], [xe, yb, zb]], [[x, ya, za], [xe, yb, zb], [x, yb, zb]]])); col.append(np.tile(np.append(c_, 0.67), (2, 1)))
                x = xe
        q = np.concatenate(tri); cl = np.concatenate(col); cl[:, :3] = np.sqrt(np.clip(cl[:, :3], 0, 1))
        me = bpy.data.meshes.new(tag + str(n)); me.from_pydata([(p_[0], -p_[2], p_[1]) for p_ in q.reshape(-1, 3).tolist()], [], np.arange(len(q) * 3).reshape(-1, 3).tolist()); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); at.data.foreach_set('color', np.repeat(np.concatenate([cl[:, :3] ** 2, cl[:, 3:]], 1), 3, 0).astype(np.float32).ravel())
        ob = bpy.data.objects.new(tag + str(n), me); bpy.context.scene.collection.objects.link(ob); mt = bpy.data.materials.get('far') or bpy.data.materials.new('far'); me.materials.append(mt); out.append(ob)
        info[tag] = [len(q), base64.b64encode(np.round(np.clip(q, -16, 16) * 2000).astype('<i2').tobytes()).decode(), base64.b64encode(np.round(cl * 255).astype(np.uint8).tobytes()).decode()]
        print('[far %4.0fs]' % (time.time() - T0), ob.name, len(F), 'big', int(pl.sum()), 'boxes', len(L), '->', len(q), flush=True)
    return out, dict(info, W=o['W'], D=o['D'])


J = {}; ALL = []
for n in ONLY: obs, J[n] = one(n); J[n]['bc'] = BC.get(n); ALL += obs
mt = bpy.data.materials['far']; mt.use_nodes = True; nt = mt.node_tree; vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; nt.links.new(vc.outputs[0], nt.nodes['Principled BSDF'].inputs['Base Color'])
OUT = os.path.join(REN or os.path.join(A, 'st'), 'far.json.txt'); J = {**(json.load(open(OUT)) if os.path.exists(OUT) else {}), **J}; json.dump(J, open(OUT, 'w'), separators=(',', ':')); print(os.path.getsize(OUT) / 1e6, 'MB')
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 12; sc.render.resolution_x = 1500; sc.render.resolution_y = 800; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.3
    for i, ob in enumerate(ALL): ob.location.x = (i // 2 % 5) * 8.2 - 16.4; ob.location.z = -(i % 2) * 5.2 - (i // 10) * 10.4
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 35; cam.location = (0, -42, -5); cam.rotation_euler = (math.radians(90), 0, 0); sc.render.filepath = os.path.join(REN, 'far.jpg'); sc.render.image_settings.file_format = 'JPEG'; bpy.ops.render.render(write_still=True)
