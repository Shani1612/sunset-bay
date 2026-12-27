"""The game's three levels of a car: CAR=city python car/lods.py -> city/assets/car/<car>.glb, the nodes the game knows: <car>_body (the near level:
the body with its cabin), _door (the driver's), _wheel (the left front one), _steer, _lod0, _lod1 and _lod2 (the whole car, wheels too: a computer's middle distance, and two farther ones).
The outside is the same surface the real panels are cut from, on a coarse net, cut again along the same lines of the drawing: no cracks, and windows and lamps
stay where they are drawn. The cabin, mirrors, lamps' insides are the real parts with fewer triangles; the wheels are made simple, to the car's own sizes. What nothing sees (engine, floor, suspension) is left out. Then car/phone.py, for the phone's."""
import os, sys, json, struct, io, numpy as np, pyfqmr
from scipy.spatial import cKDTree
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
import meshoptimizer as MO, surf, lamp_pics as LP; from surf import _chunks
from spec import C as SP, CAR, HATCH
from build import RAW
from game import GAME
OUT = os.path.join(HERE, '..', 'city', 'assets', 'car', (CAR if not HATCH else 'hatch') + '.glb'); PLAIN = RAW.replace('.glb', '_game.glb')
# the parts kept in the near level, and how many triangles each may have; the first that fits holds
KEEP = [*((k, 0) for k in ('face_net', 'face_grid', 'face_comb', 'face_ribs', 'face_bars', 'face_wings_', 'fog_led')), ('body/face_', 200), ('body/back_', 60), ('seat_L/cushion', 260), ('seat_L/backrest', 300), ('seat_L/headrest', 110), ('seat_R/cushion', 260), ('seat_R/backrest', 300), ('seat_R/headrest', 110), ('rear_seat/cushion', 260), ('rear_seat/backrest', 170), ('rear_seat/headrest', 70), ('third_seat', 150),
        ('trim/pillars', 230), ('trim/headliner', 300), ('trim/side_lower', 130), ('trim/boot', 140), ('trim/cargo', 200), ('trim/bulkhead', 120), ('trim/parcel', 40), ('trim/visor', 24), ('trim/mirror', 60), ('trim/tailgate_card', 80), ('trim/carpet', 130), ('trim/toe', 40), ('trim/', 0),
        ('dash/top', 560), ('dash/lower', 480), ('dash/strip', 70), ('dash/vent', 60), ('dash/cluster_glass', 0), ('dash/cluster', 20), ('dash/dial_ring', 0), ('dash/dial', 40), ('dash/screen', 24), ('dash/climate_knob', 36), ('dash/climate', 16), ('dash/meter', 60), ('dash/', 0),
        ('console/body', 340), ('console/selector_lever', 100), ('console/selector_gaiter', 80), ('console/armrest', 80), ('console/handbrake', 40), ('console/', 0), ('pedals/bracket', 0), ('pedals/', 60),
        ('steering/wheel/rim', 460), ('steering/wheel/hub', 170), ('steering/wheel/airbag', 90), ('steering/wheel/', 60), ('steering/column_shroud', 70), ('steering/stalk', 24), ('steering/', 0), ('belts/webbing', 16), ('belts/', 0),
        ('door_FL/inner', 520), ('door_FL/card_cloth', 60), ('door_FL/card_lever', 50), ('door_FL/card_speaker', 110), ('door_FL/card_pull', 60), ('door_FL/card_switches', 40), ('door_FL/card', 420), ('door_FR/card', 170), ('door_RL/card', 170), ('door_RR/card', 170), ('body/side_frame_L', 420), ('body/aperture_seal_F_L', 260),
        ('mirror_housing', 280), ('mirror_glass', 20), ('mirror_indicator', 36), ('mirror_arm', 50), ('/handle', 90), ('door_', 0), ('body/wiper', 90), ('body/antenna', 30), ('taxi', 220), ('brake_lamp_high', 40), ('body/liner', 0), ('roof_rail', 90), ('step', 110), ('sports_bar', 160), ('body/bed_side', 170), ('body/bed_inner', 620), ('body/bed_hooks', 0), ('body/bed_stay', 0), ('body/bed', 220), ('body/bumper_tread', 160), ('body/bumper_low', 70), ('body/bumper_rear', 4200 if SP.get('coach', {}).get('step_bumper') else 0), ('barn_', 60), ('slide_rail', 24), ('body/diffuser', 90), ('body/tailgate_handle', 30), ('body/cladding', 0)]
GLASS = ('glass', 'glass_tint', 'glass_clear', 'glass_dark', 'lens'); F_WIN = ('wglass', 'rglass', 'GF', 'GR', 'GX', 'GQ', 'GS'); F_DARK = dict(trim='plastic_sm', sun='gloss_black', mouth='mesh', ugrille='mesh', fog='mesh', vent='mesh', strip='gloss_black', valance='plastic', lipf='plastic', clad='plastic', bar='gloss_black', cowl='plastic', reflector='refl')


def read(path, more=False):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; P = []; up = {}; at = {}
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; t = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a['componentType']]; k = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)[a['type']]; st = v.get('byteStride') or k * np.dtype(t).itemsize; q = np.frombuffer(B, np.uint8, st * a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], st)[:, :k * np.dtype(t).itemsize].copy().view(t).reshape(a['count'], k); return q / {5120: 127., 5122: 32767.}[a['componentType']] if a.get('normalized') and a['componentType'] in (5120, 5122) else q
    def rot(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    def go(i, R, o, chain):
        d = J['nodes'][i]; o = o + R @ np.array(d.get('translation', (0, 0, 0)), float); R = R @ rot(d.get('rotation', (0, 0, 0, 1))); chain = chain + (d['name'],); at[d['name']] = (o, R, d.get('extras', {}))
        if 'mesh' in d:
            for p in J['meshes'][d['mesh']]['primitives']: a = p['attributes']; P.append(dict(name=d['name'], chain=chain, mat=J['materials'][p['material']]['name'], v=acc(a['POSITION'])[:, :3] @ R.T + o, n=acc(a['NORMAL'])[:, :3] @ R.T, t=acc(p['indices']).reshape(-1, 3).astype(int), **(dict(ad=np.minimum(acc(a['_AD']) / (255. if acc(a['_AD']).max() > 1.01 else 1.), 1.), uv=acc(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else None) if more else {})))
        for c in d.get('children', []): go(c, R, o, chain)
    go(0, np.eye(3), np.zeros(3), ()); M = {m['name']: m for m in J['materials']}; return P, at, M


bad = []; BC = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6


def lean(v, t, n0, target, tuck=None):
    """Fewer triangles for one part; each corner takes the normal of the surface it had there."""
    q = np.round(v / 2e-5).astype(np.int64); _, i, j = np.unique(q, axis=0, return_index=True, return_inverse=True); j = j.ravel(); W, F = v[i], j[t]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
    for ag, bo in ((4, True), (7, True), (7, False)):
        if len(F) > target * 1.15: s = pyfqmr.Simplify(); s.setMesh(W, F.astype(np.int32)); s.simplify_mesh(target_count=int(target), aggressiveness=ag, preserve_border=bo, max_iterations=150, verbose=False); a, f, _ = s.getMesh(); W, F = np.asarray(a, float), np.asarray(f, int)
    if not len(F): return None
    if tuck is not None:
        W = tuck(W, F); F = F[~bad.pop()]
        if not len(F): return None
    return corners(W, F, v, n0)


def corners(W, F, V0, N0):
    q = W[F]; g = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); a = np.linalg.norm(g, axis=1); ok = a > 1e-10; F, g = F[ok], g[ok] / a[ok, None]
    if not len(F): return None
    d, i = cKDTree(V0).query(W, 8, workers=-1); c = F.ravel(); fn = np.repeat(g, 3, 0); s = np.einsum('ijk,ik->ij', N0[i[c]], fn) - 25 * (d[c] - d[c, :1]); b = s.argmax(1); n = N0[i[c, b]]; low = np.einsum('ij,ij->i', n, fn) < .35; n[low] = fn[low]; return pack_(W[c], n)


def pack_(P, n):
    """Corners (3 a triangle) to an indexed mesh."""
    key = np.column_stack([np.round(P * 2e4), np.round(n * 24)]).astype(np.int64); _, i0, j = np.unique(key, axis=0, return_index=True, return_inverse=True); return P[i0], n[i0], j.ravel().reshape(-1, 3)


# ---------------------------------------------------------------- the outside
if HATCH: import panels as K, shape; F_ = shape.body; BOX = ((-2.18, -.03, .10), (2.29, .95, 1.50)); nm = lambda p: K.nm(F_, p)
else: import coach as K; F_ = K.F_; BOX = ((K.XT - .04, -.03, .06), (K.XN + .04, K.W2 + .05, K.HIGH + .05)); nm = K.nm
WHOLE = K.WHOLE


def net(h, gaps, only=None):
    """The left half of the outside on a net of h: {(panel, feature): (v, n, t)}. With gaps, the shut lines are strips of their own ('gap')."""
    v, t = surf.mesh(F_, *BOX, h, 4); tag = np.zeros(len(t), int); v[np.abs(v[:, 1]) < h * .12, 1] = 0; v, t, tag, s = surf.split(v, t, tag, v[:, 1] + 0.); v, t, _ = surf.compact(v, t[s > 0]); v[:, 1] = np.maximum(v[:, 1], 0); tag = np.zeros(len(t), int); n = nm(v); snap = h * .16
    PF = [('F', f) for f in K.FEATURES if only is None or f[0] in only] + [('P', p) for p in K.PANELS]; G = .0022
    for k, (name, phi, where, g) in PF[::-1]:
        if not gaps and k == 'P' and name not in ('under', 'arch', 'gate', 'sill'): continue
        for l in ((-G, G) if gaps and k == 'P' and g else (0.,)):
            w = where(v, n); val = np.full(len(v), 9.); w.any() and val.__setitem__(w, _chunks(phi, v[w], 20000)); ph = val - l
            for _ in range(2):                                # curved lines: the points nearest the line move on to it, so that the cut makes no slivers
                m = w & (np.abs(ph) < snap) & (np.abs(ph) > 1e-6) & (v[:, 1] > 1e-6)
                if not m.any() or l > 0: break
                e = .001; gr = np.column_stack([phi(v[m] + d) - phi(v[m] - d) for d in np.eye(3) * e]) / (2 * e); nn = n[m]; gr -= nn * (gr * nn).sum(1)[:, None]; g2 = (gr * gr).sum(1); mv = -gr * (ph[m] / np.maximum(g2, .2))[:, None]; L = np.linalg.norm(mv, axis=1); mv *= np.minimum(1, h * .3 / np.maximum(L, 1e-9))[:, None]; v[m] += mv; val[m] = phi(v[m]); ph = val - l
            ph[np.abs(ph) < 1.5e-4] = 1.5e-4 if l >= 0 else -1.5e-4; v, t, tag, _ = surf.split(v, t, tag, ph, (val < 8)[t].all(1)); len(n) < len(v) and (n := np.vstack([n, nm(v[len(n):])]))
    v, t, tag = surf.weld(v, t, tag, eps=1e-5); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; n = nm(v); c = v[t].mean(1); nc = n[t].mean(1); lab = np.full(len(t), '', object); done = np.zeros(len(t), bool); pan = np.full(len(t), '', object); pd = done.copy(); gap = done.copy()
    for k, (name, phi, where, g) in PF:
        w = where(c, nc); ph = np.full(len(c), 9.); w.any() and ph.__setitem__(w, _chunks(phi, c[w], 20000))
        if k == 'F': hit = ~done & (ph < 0); lab[hit] = name; done |= hit
        else: hit = ~pd & (ph < G); pan[hit] = name; pd |= hit; gaps and g and gap.__setitem__(hit & (ph > -G), True)
    gap &= ~np.isin(lab, WHOLE); lab[gap] = 'gap'; return v, n, t, pan, lab


import ctypes as C_; from meshoptimizer.simplifier import lib as ML
_z, _p = C_.c_size_t, C_.c_void_p; ML.meshopt_simplifyWithAttributes.argtypes = [_p, _p, _z, _p, _z, _z, _p, _z, _p, _z, _p, _z, C_.c_float, C_.c_uint, _p]; ML.meshopt_simplifyWithAttributes.restype = _z


def thin(f, a, m, target, err, w=.35, opt=0):
    """meshoptimizer: the triangles f of the points a (normals m) that are left."""
    f, a, m, w = f.ravel().astype(np.uint32), np.ascontiguousarray(a, np.float32), np.ascontiguousarray(m, np.float32), np.full(3, w, np.float32); out = np.zeros(len(f), np.uint32)
    c = ML.meshopt_simplifyWithAttributes(out.ctypes.data, f.ctypes.data, len(f), a.ctypes.data, len(a), 12, m.ctypes.data, 12, w.ctypes.data, 3, None, int(target) * 3, err, opt, None); return out[:c].reshape(-1, 3).astype(int)


def slim(v, n, t, mat, target, err=.02):
    """Thins the whole surface at once: the colours' edges are seams that both sides keep, so no cracks. Only points of the real surface remain, with their own normals."""
    names = sorted(set(mat)); k = np.searchsorted(names, mat); key = t * len(names) + k[:, None]; u, j = np.unique(key.ravel(), return_inverse=True); src = u // len(names); f = j.reshape(-1, 3); a, m = v[src], n[src]
    f = thin(f, a, m, target, err); q = u[f[:, 0]] % len(names)
    return {names[i]: (a, m, f[q == i]) for i in range(len(names)) if (q == i).any()}


# ---------------------------------------------------------------- the wheels
def wheel(seg, level):
    """[(material, points, normals, triangles)]: the left wheel about its centre, its axle along x."""
    T = SP['tyre']; R, w, r = T['r'], T['half'], T['rim']; st = SP['rim']['style']; out = []; a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    def lathe(prof, mat, sharp=True):
        P = np.array(prof, float); q = []; nn = []; d = np.diff(P, axis=0); en = np.column_stack([-d[:, 1], d[:, 0]]) / np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
        vn = np.vstack([en[:1], en[1:] + en[:-1], en[-1:]]); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
        for i in range(len(d)):
            e0, e1 = (en[i], en[i]) if sharp else (vn[i], vn[i + 1])
            for j in range(seg):
                A, B = a[j], a[j] + 2 * np.pi / seg; p = lambda k, z: (P[k, 0], P[k, 1] * np.cos(z), P[k, 1] * np.sin(z)); m = lambda e, z: (e[0], e[1] * np.cos(z), e[1] * np.sin(z)); f = [((i, A, e0), (i + 1, A, e1), (i + 1, B, e1)), ((i, A, e0), (i + 1, B, e1), (i, B, e0))]
                for tr in f:
                    if len({p(k, z) for k, z, _ in tr}) == 3 and min(np.ptp([p(k, z) for k, z, _ in tr], 0).max(), 1) > 1e-6: q += [p(k, z) for k, z, _ in tr]; nn += [m(e, z) for _, z, e in tr]
        q, nn = np.array(q), np.array(nn); T_ = q.reshape(-1, 3, 3); g = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); A_ = np.linalg.norm(g, axis=1); ok = A_ > 1e-12; bad = (g * nn.reshape(-1, 3, 3).mean(1)).sum(1) < 0; T_[bad] = T_[bad][:, ::-1]; N_ = nn.reshape(-1, 3, 3); N_[bad] = N_[bad][:, ::-1]; out.append((mat,) + pack_(T_[ok].reshape(-1, 3), N_[ok].reshape(-1, 3)))
    mm = (R + r) / 2; rm = SP['rim'].get('mat', 'alloy'); ri = SP['rim'].get('inner', rm)
    if level == 0: lathe([(w * .84, r), (w * .98, r + .012), (w, mm), (w * .93, R - .014), (w * .74, R - .001), (w * .02, R), (-w * .74, R - .001), (-w * .93, R - .014), (-w, mm), (-w * .84, r)][::1], 'rubber', False); lathe([(-w * .8, r * .90), (w * .30, r * .90), (w * .74, r * .945), (w * .86, r * 1.0), (w * .88, r * 1.045)], ri, False); lathe([(w * .80, r * .972), (w * .86, r * 1.0), (w * .885, r * 1.045)], rm, False) if ri != rm else None; lathe([(-.012, 0), (-.012, r * .9)], 'steel_black'); lathe([(.004, .0), (.004, min(SP['brake']['front'][0], r * .86))], 'disc_face')
    elif level == 1: lathe([(w * .86, r), (w, mm), (w * .84, R - .004), (-w * .84, R - .004)], 'rubber'); lathe([(w * .84, r * 1.03), (w * .55, r * .90)], rm); lathe([(w * .30, r * .92), (w * .30, 0)], 'steel_black')
    else: lathe([(w * .9, r * .97), (w * .95, R - .003), (-w * .8, R - .003)], 'rubber'); lathe([(w * .85, r), (w * .60, 0)], rm if ri == rm else 'alloy_dark'); return out
    spk = []; n = dict(five=10, twin=10, star=5, ten=10, six=6, mesh=16, steel=0)[st]; q = []; pair = st in ('twin', 'five')
    if n == 0: lathe([(w * .60, 0), (w * .60, r * .34), (w * .25, r * .62), (w * .40, r * .80), (w * .55, r * .92)], rm, False)
    for i in range(n):
        c = (i // 2) * 2 * np.pi / 5 + (.17 if i % 2 else -.17) * (1 if st == 'twin' else .82) if pair else i * 2 * np.pi / n; wa, wb = {5: (.030, .044), 6: (.028, .038), 10: (.013, .018), 16: (.009, .010)}[n]; wa, wb = wa * r / .2032, wb * r / .2032; ra, rm_, rb = r * .16, r * .60, r * .965; xs = [w * .50, w * .66, w * .80]; ws = [wa, (wa + wb) / 2, wb]; rr = [ra, rm_, rb]
        k = range(2) if level == 0 else [0, 1]; e = np.array([np.cos(c), np.sin(c)]); s = np.array([-np.sin(c), np.cos(c)]); f = lambda j, side, x: np.r_[x, e * rr[j] + s * ws[j] * side]
        for j in k:
            q += [f(j, -1, xs[j]), f(j + 1, -1, xs[j + 1]), f(j + 1, 1, xs[j + 1]), f(j, -1, xs[j]), f(j + 1, 1, xs[j + 1]), f(j, 1, xs[j])]
            if level == 0:                                       # (rounded, as cast ones are; q holds the sides only)
                q = q[:-6]; u = np.array([-1, -.72, -.3, .3, .72, 1]); hx = np.array([-.012, -.003, .001, .001, -.003, -.012]) * r / .2; ang = np.array([-1.1, -.6, -.15, .15, .6, 1.1]); pt = lambda jj, z: np.r_[xs[jj] + hx[z], e * rr[jj] + s * ws[jj] * u[z]]; nr = lambda z: np.r_[np.cos(ang[z]), s * np.sin(ang[z])]
                for z in range(5): X_ = np.array([pt(j, z), pt(j + 1, z), pt(j + 1, z + 1), pt(j, z), pt(j + 1, z + 1), pt(j, z + 1)]); NN = np.array([nr(z), nr(z), nr(z + 1), nr(z), nr(z + 1), nr(z + 1)]); X_, NN = (X_, NN) if np.cross(X_[1] - X_[0], X_[2] - X_[0])[0] > 0 else (X_[[0, 2, 1, 3, 5, 4]], NN[[0, 2, 1, 3, 5, 4]]); spk.append((X_, NN))
                for sd in (1, -1): p = [f(j, sd, xs[j]), f(j + 1, sd, xs[j + 1]), f(j + 1, sd, xs[j + 1] - .03), f(j, sd, xs[j] - .03)]; p = p if sd > 0 else p[::-1]; q += [p[0], p[2], p[1], p[0], p[3], p[2]][:: 1]
    if q:
        T_ = np.array(q).reshape(-1, 3, 3); g = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); fr = np.abs(g[:, 0]) > .6; fl = fr & (g[:, 0] < 0); T_[fl] = T_[fl][:, ::-1]; g[fl] *= -1; out.append((rm,) + pack_(T_.reshape(-1, 3), np.repeat(g, 3, 0)))
    if spk: out.append((rm,) + pack_(np.vstack([x for x, _ in spk]), np.vstack([x for _, x in spk])))
    if level == 0:                                                          # the bolts in their ring, and the valve's side of the tyre: two fine ribs that catch the light
        for i in range(5):
            c = (i + .5) * 2 * np.pi / 5; o = np.array([np.cos(c), np.sin(c)]) * r * .26; k6 = np.arange(6) * np.pi / 3; ring = np.column_stack([np.full(6, w * .62), o[0] + .0085 * np.cos(k6), o[1] + .0085 * np.sin(k6)]); back = ring - [.03, 0, 0]; T_ = []; N_ = []
            for j in range(6): b = (j + 1) % 6; z = np.r_[0, np.cos(k6[j] + .52), np.sin(k6[j] + .52)]; T_ += [ring[j], ring[b], [w * .62, *o], ring[j], back[j], back[b], ring[j], back[b], ring[b]]; N_ += [[1, 0, 0]] * 3 + [z] * 6
            T_ = np.array(T_, float).reshape(-1, 3, 3); N_ = np.array(N_, float).reshape(-1, 3, 3); fl = (np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]) * N_[:, 0]).sum(1) < 0; T_[fl] = T_[fl][:, ::-1]; out.append(('steel', ) + pack_(T_.reshape(-1, 3), N_.reshape(-1, 3)))
        for q0 in (.30, .72): z = r + (R - r) * q0; lathe([(w * (.985 if q0 < .5 else .965), z - .0035), (w * 1.02, z - .001), (w * 1.02, z + .001), (w * (.985 if q0 < .5 else .965), z + .0035)], 'rubber')
    s0 = seg; seg = 12; a = np.linspace(0, 2 * np.pi, seg, endpoint=False); lathe([(w * .62, 0), (w * .58, r * .13), (w * .44, r * .20)], 'gloss_black' if level == 0 else rm, False)
    return out


def main():
    P, at, M = read(RAW); body = np.vstack([p['v'] for p in P if p['name'].startswith('body/') and not any(k in p['name'] for k in ('antenna', 'plate'))]); z0, z1 = body[:, 2].min(), body[:, 2].max(); mid = np.array([0, 0, (z0 + z1) / 2]); L = z1 - z0; HI = body[:, 1].max(); WI = np.ptp(body[:, 0]); AXI = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], float)          # the car's own axes to the file's
    open_ = [1]; cells = []; G = {}; KN = CAR if not HATCH else 'hatch'; pos = lambda n: at[n][0] - mid; hinge = pos('door_FL_hinge') * [1, 0, 1]; sw = [n for n in at if n.startswith('steering/wheel')][0]; sc = pos(sw); wc = pos('wheel_FL'); lampc = {'drl': 0, 'tail': 1, 'brake': 2, 'indL': 3, 'indR': 4, 'rev': 5}
    def cell(m):
        if m not in cells: cells.append(m)
        return cells.index(m)
    same = {'tire_mark': 'rubber', 'thread': 'fabric_acc', 'dial_speed': 'screen', 'dial_rpm': 'screen', 'trip': 'screen', 'needle': 'screen', 'label': 'plastic_sm', 'paint_in': 'paint_in', 'refl': 'refl', 'yellow_sign': 'yellow_sign'}
    def add(node, mat, m, off=0.):
        """A piece of mesh in a node, by the colour it has; (points, normals, triangles) in the file's axes."""
        if m is None or not len(m[2]): return
        v, n, t = m; mat = 'paint' if mat == 'paint_in' else mat          # (the bare insides wear the car's own colour: they were red in every van)
        if open_ and node in ('_body', '_lod0', '_lod1', '_lod2'):          # (nothing crosses the wheels' openings: a sliver of the thinned skin did)
            q = np.einsum('kj,tjc->tkc', BC, v[t]); c = np.zeros(len(t), bool)
            for w in (wc, pos('wheel_RL')): c |= ((np.abs(q[..., 0]) > wc[0] - .02) & (np.hypot(q[..., 1] - w[1], q[..., 2] - w[2]) < SP['tyre']['r'] * .93)).any(1)
            t = t[~c]
            if not len(t): return
        k, u = ('paint', (0, 0)) if mat == 'paint' else ('glass', (0, 0)) if mat in GLASS else ('plate', (0, 0)) if mat == 'plate' else ('lamps', LP.CELLUV(lampc.get(mat[2:], 6))) if mat[:2] == 'L_' and mat[2:] not in ('dome', 'plate') else ('lamps', LP.CELLUV(7)) if mat == 'refl' else ('trim', None)
        if u is None: c = cell(same.get(mat, mat)); u = ((c % 8 + .5) / 8, (c // 8 + .5) / 8)
        G.setdefault(KN + node, {}).setdefault(k, []).append((v - off, n, t, np.tile(u, (len(v), 1))))
    LS = LP.sheets(KN, os.path.dirname(RAW), HATCH); lamps_ = [LS[2][k] for k in LS[2]]
    def lampskin(node, X, N0, side):
        """The lamps' own faces, each lamp with its picture on it."""
        q = X.reshape(-1, 3, 3) * [side, 1, 1] + mid; q = np.stack([q[..., 2], q[..., 0], q[..., 1]], -1); c = q.mean(1); n0 = N0.reshape(-1, 3, 3).mean(1) * [side, 1, 1]; D = np.stack([surf.poly_sd(l[2], np.column_stack([c @ l[0], c[:, 2]])) + np.abs(c @ l[1] - l[3].ev(c @ l[0], c[:, 2])) + .03 * (1 - np.column_stack([n0[:, 2], n0[:, 0], n0[:, 1]]) @ l[1]) for l in lamps_]); w = D.argmin(0)
        for i, l in enumerate(lamps_):
            if not (w == i).any(): continue
            v, n, t = pack_(X.reshape(-1, 3, 3)[w == i].reshape(-1, 3), N0.reshape(-1, 3, 3)[w == i].reshape(-1, 3)); p = v * [side, 1, 1] + mid; G.setdefault(KN + node, {}).setdefault('lamps', []).append((v, n, t, LP.place(np.column_stack([p[:, 2], p[:, 0], p[:, 1]]), [l])))
    def tuck(W, T):
        """A part that was under the outside stays under it: its corners, and (a few turns) the middles of its triangles and edges."""
        X = np.column_stack([W[:, 2] + mid[2], W[:, 0], W[:, 1]]); f = _chunks(F_, X, 40000); m = (f > -.012) & (f < .06)
        if m.any(): X[m] -= nm(X[m]) * (f[m] + .012)[:, None]
        B = np.array([[1, 1, 1], [1.5, 1.5, 0], [0, 1.5, 1.5], [1.5, 0, 1.5], [2, .5, .5], [.5, 2, .5], [.5, .5, 2]]) / 3
        for _ in range(5):
            P_ = np.einsum('kj,tjc->tkc', B, X[T]).reshape(-1, 3); f = _chunks(F_, P_, 40000); b = f > -.008
            if not b.any(): break
            d = np.zeros((len(P_), 3)); d[b] = nm(P_[b]) * (np.minimum(f[b], .05) + .012)[:, None]; d = d.reshape(len(T), -1, 3); k = np.linalg.norm(d, axis=2).argmax(1); d = d[np.arange(len(T)), k]; h = np.linalg.norm(d, axis=1); V = np.zeros((len(X), 3)); H = np.zeros(len(X))
            for c in range(3):
                o = np.argsort(h); better = h[o] > 0; q = T[o, c]; up = np.zeros(len(X)); vec = np.zeros((len(X), 3)); up[q[better]] = h[o][better]; vec[q[better]] = d[o][better]; m = up > H; H[m] = up[m]; V[m] = vec[m]
            X -= V
        # (what still comes through, a chip on a door, goes)
        f = _chunks(F_, np.einsum('kj,tjc->tkc', BC, X[T]).reshape(-1, 3), 40000).reshape(len(T), -1).max(1); bad.append(f > -.003)
        return np.column_stack([X[:, 1], X[:, 2], X[:, 0]]) - mid
    BRIGHT = ('satin', 'satin_dark', 'chrome'); br = [(np.einsum('kj,tjc->tkc', BC, p['v'][p['t']]).reshape(-1, 3) - mid, p['mat']) for p in P if p['name'].startswith(('body/face_', 'body/back_')) and p['mat'] in BRIGHT]
    from scipy.spatial import cKDTree
    brt = cKDTree(np.vstack([q for q, _ in br])) if br else None; brm = np.concatenate([[m] * len(q) for q, m in br]) if br else None
    by = {}
    for p in P: by.setdefault((p['name'], p['mat']), []).append(p)
    CO = SP.get('coach', {}); smat = dict(sill=CO.get('sill_mat', 'paint'), spoiler=CO.get('spoiler_mat', 'paint'), under='undertray', fbump=CO.get('bumper', 'paint'), rbump=CO.get('rbumper', CO.get('bumper', 'paint')))
    if not HATCH: F_DARK['trim'] = 'plastic_sm' if K.PAINT_TRIM == 'gloss_black' else K.PAINT_TRIM
    def lips(q, cm, mat, node, k):
        """The folded edge round each wheel's opening: a clean curve over the net's cut, which is a row of small teeth."""
        for z in (wc[2], pos('wheel_RL')[2]):
            c = np.array([z + mid[2], wc[1] + mid[1]]); d = q[:, [0, 2]] - c; r = np.hypot(*d.T); a = np.arctan2(d[:, 1], d[:, 0]); g = (r < SP['tyre']['r'] + .16) & (r > SP['tyre']['r'] * .9) & (a > -.5) & (q[:, 1] > .5)
            if g.sum() < 12: continue
            r, a = r[g], a[g]; w = np.ones(len(r))
            for _ in range(4): P_ = np.polyfit(a, r, 6, w=w); w = 1 / (1 + (np.abs(np.polyval(P_, a) - r) / .006) ** 2)
            A_ = np.linspace(np.quantile(a, .01), np.quantile(a, .99), k); r0 = np.polyval(P_, A_)
            def on(rr):
                x, y = c[0] + rr * np.cos(A_), c[1] + rr * np.sin(A_); Y = np.linspace(BOX[1][1], .5, 90); D = np.array([_chunks(F_, np.column_stack([x, 0 * x + u, y]), 40000) for u in Y]); j = (D < 0).argmax(0); ok = (D < 0).any(0) & (j > 0); j = np.maximum(j, 1); m = np.arange(k); d0, d1 = D[j - 1, m], D[j, m]
                return np.column_stack([x, np.where(ok, Y[j - 1] + (Y[j] - Y[j - 1]) * d0 / np.maximum(d0 - d1, 1e-9), np.nan), y])
            a0, a1 = on(r0 + .020), on(r0 + .010); a2 = a1.copy(); a2[:, [0, 2]] = c + (r0 - .006)[:, None] * np.column_stack([np.cos(A_), np.sin(A_)]); a2[:, 1] += np.clip((a1 - a0)[:, 1], -.006, .006); a3 = a2 - [0, .035, 0]
            n0 = nm(np.nan_to_num(a0)); n1 = nm(np.nan_to_num(a1)); n0, n1 = [x / np.linalg.norm(x, axis=1, keepdims=True) for x in (n0, n1)]; a0 = a0 + n0 * .0008; a1 = a1 + n1 * .003; a2 = a2 + n1 * .002; nf = -np.column_stack([np.cos(A_), 0 * A_, np.sin(A_)]); n2 = n1 + nf * .8; n2 /= np.linalg.norm(n2, axis=1, keepdims=True)
            for j in range(k - 1):
                if not np.isfinite(np.vstack([a0, a1])[[j, j + 1, k + j, k + j + 1]]).all(): continue
                m = mat[np.linalg.norm(cm - (a0[j] + a0[j + 1]) / 2, axis=1).argmin()]; m = 'seal' if m in ('lamp', 'well') else m
                for u, w_, nu, nw in ((a0, a1, n0, n1), (a1, a2, n1, n2), (a2, a3, nf, nf)):
                    X = np.array([u[j], u[j + 1], w_[j + 1], u[j], w_[j + 1], w_[j]]); N_ = np.array([nu[j], nu[j + 1], nw[j + 1], nu[j], nw[j + 1], nw[j]]); T_ = np.arange(6).reshape(2, 3); T_ = T_[:, ::-1] if (np.cross(X[1] - X[0], X[2] - X[0]) * N_.mean(0)).sum() < 0 else T_
                    for sd in (1, -1): lip.append((node, m, np.column_stack([X[:, 1] * sd, X[:, 2], X[:, 0]]) - mid * [1, 1, 1], np.column_stack([N_[:, 1] * sd, N_[:, 2], N_[:, 0]]), T_ if sd > 0 else T_[:, ::-1]))
    lip = []
    def outside(h, gaps, target, node, near):
        only = None if node != '_lod2' else F_WIN + ('mouth', 'ugrille', 'head', 'tail', 'trim', 'cowl', 'clad'); v, n, t, pan, lab = net(h, gaps, only); w0 = pan == 'arch'; rim_ = v[np.intersect1d(t[w0], t[~w0])]; f3 = lambda p: np.column_stack([p[:, 1], p[:, 2], p[:, 0]]); keep = (pan != 'arch') if near else ((pan != 'under') | (n[t].mean(1)[:, 2] > -.7)) & (pan != 'arch'); keep |= np.isin(lab, F_WIN); keep &= (pan != 'bedtop') if node != '_lod2' else True; keep &= (pan != 'rbump') if CO.get('step_bumper') and node != '_lod2' else True; dark = np.array([]); v, n, t, pan, lab = v, n, t[keep], pan[keep], lab[keep]; c = f3(v[t].mean(1)) - mid; mat = np.array([smat.get(p, 'paint') if p not in ('RD', 'FD') or 1 else 'paint' for p in pan], object)
        well = (pan == 'arch') & ~np.isin(lab, F_WIN); mat[well] = 'well'
        for f in set(lab):
            s = (lab == f) & ~well
            if f == '' or not s.any(): continue
            if f == 'gap': mat[s] = 'seal'
            elif f in F_WIN: mat[s] = 'glass' if near else 'window'
            elif f in ('head', 'tail'): mat[s] = 'lamp'
            else: mat[s] = CO.get('clad_mat', F_DARK.get(f, 'plastic')) if f == 'clad' else F_DARK.get(f, 'plastic')
        if node in ('_body', '_lod0'): lips(rim_, v[t].mean(1), mat, node, 34 if near else 22)
        if brt is not None and node != '_lod2':          # (the bright frames and bars of the nose and the tail: the skin itself wears their metal. as parts they lay under it, and came out only when the whole model did)
            d, i = brt.query(c, distance_upper_bound=.011); k = np.isfinite(d) & np.isin(mat, ('gloss_black', 'plastic', 'plastic_sm', 'paint', 'undertray')); mat[k] = brm[i[k]]
        door = pan == 'FD' if near else np.zeros(len(t), bool); half = slim(v, n, t, np.array(['%s|%s' % ('d' if d else 'b', m) for d, m in zip(door, mat)]), target)
        for key, (x, k, f) in half.items():
            d, m = key.split('|')
            for side in (1, -1):
                X = f3(x) - mid; N0 = f3(k)
                if m == 'well': X[:, 0] -= .17
                X[:, 0] *= side; N0[:, 0] *= side; g = f if side > 0 else f[:, ::-1]; dn = d == 'd' and side > 0; lampskin(node, X[g].reshape(-1, 3), N0[g].reshape(-1, 3), side) if m == 'lamp' else add('_door' if dn else node, 'L_indR' if side < 0 and m == 'L_indL' else m, pack_(X[g].reshape(-1, 3), N0[g].reshape(-1, 3)), hinge if dn else 0.)
    outside(.013, True, 14000, '_body', True); outside(.013, True, 8200, '_lod0', False); outside(.015, False, 4200, '_lod1', False); outside(.022, False, 1300, '_lod2', False)
    slats(add, cell, mid); hull = lambda: np.vstack([np.einsum('kj,tjc->tkc', BC, q[0][q[2]]).reshape(-1, 3) for k in ('paint', 'trim') for q in G[KN + '_body'].get(k, [])])
    # the parts
    plates = []
    for (name, mat), L_ in by.items():
        if name.endswith('plate_rear_holder') or name.endswith('plate_front_holder') or mat in ('lens', 'lens_red', 'bulb', 'white_pl', 'glass_clear', 'plate_blue', 'ink', 'bolt', 'thread') or name.startswith(('glass/', 'engine', 'chassis')) or any(c.startswith(('wheel_', 'engine')) for c in L_[0]['chain']): continue
        if mat == 'plate' and 'plate' in name:
            plates.append(L_); continue
        b = next((b for k, b in KEEP if k in name), 0)
        if isinstance(b, dict): b = next(x for k, x in b.items() if name.endswith(k))
        if not b: continue
        allt = sum(len(p['t']) for (n2, _), q in by.items() if n2 == name for p in q); node = '_steer' if 'steering/wheel' in L_[0]['chain'] else '_door' if 'door_FL_hinge' in L_[0]['chain'] else '_taxi' if name.startswith('taxi') else '_body'; off = sc if node == '_steer' else hinge if node == '_door' else 0.
        if name.startswith(('body/face_', 'body/back_')) and mat in BRIGHT: continue
        for p in L_:
            if os.environ.get('SAY'): print(name, mat, len(p['t']), b)
            X = p['v'] - mid; o = _chunks(F_, np.column_stack([p['v'][:, 2], p['v'][:, 0], p['v'][:, 1]])[::max(1, len(X) // 400)], 40000).max() < .012 or any(k in name for k in ('/inner', 'side_frame', '/card', 'aperture_seal')); o = o and not ('body/bumper_' in name and CO.get('step_bumper')); add(node, 'L_indR' if mat == 'L_indR' else mat, lean(X, p['t'], p['n'], max(8, b * (len(p['t']) / allt) ** .8), tuck if o else None), off)
        if ('mirror_housing' in name or 'roof_rail' in name or 'taxi' in name or 'sports_bar' in name or 'body/bed' in name or 'body/bumper_rear' in name or 'step' in name) and mat not in GLASS:
            for lv, k in (('_lod0', 1.), ('_lod1', .5), ('_lod2', .09)): lv == '_lod0' and 'taxi' in name or [add(lv if 'taxi' not in name else '_taxi1', mat, lean(p['v'] - mid, p['t'], p['n'], max(8, b * k * len(p['t']) / allt))) for p in L_]
    open_.clear()
    for key in sorted({q[:2] for q in lip}): q = [x for x in lip if x[:2] == key]; o = np.arange(len(q)) * 6; add(*key, pack_(*[np.vstack([x[i][np.asarray(x[4]).ravel()] for x in q]) for i in (2, 3)]))
    for L_ in plates:                                      # (last: in front of whatever stands there)
        q = np.vstack([p['v'] for p in L_]) - mid; a, b = q.min(0), q.max(0); sg = 1 if q[:, 2].mean() > 0 else -1; z = b[2] if sg > 0 else a[2]; Hu = hull(); h = Hu[(np.abs(Hu[:, :2] - (a[:2] + b[:2]) / 2) < (b[:2] - a[:2]) / 2 + .01).all(1) & (Hu[:, 2] * sg > 0) & (np.abs(Hu[:, 2] - z) < .05)][:, 2]; z = sg * max(z * sg, (h * sg).max() if len(h) else -9); [add(nn_, 'plate', (np.array([[a[0], a[1], z], [b[0], a[1], z], [b[0], b[1], z], [a[0], b[1], z]]) + [0, 0, sg * off_], np.tile([0, 0, float(sg)], (4, 1)), np.array([[0, 1, 2], [0, 2, 3]] if sg > 0 else [[0, 2, 1], [0, 3, 2]]))) for nn_, off_ in (('_body', 0), ('_lod0', .014), ('_lod1', .020))]
    for lv, seg, l in (('_wheel', 26, 0), ('_lod0', 20, 0), ('_lod1', 14, 1), ('_lod2', 9, 2)):
        for m, v, n, t in wheel(seg, l):
            if lv == '_wheel': add(lv, m, (v, n, t)); continue
            for x in (1, -1):
                for z in (wc[2], pos('wheel_RL')[2]): add(lv, m, (v * [x, 1, 1] + [x * wc[0], wc[1], z], n * [x, 1, 1], t if x > 0 else t[:, ::-1]))
    for lv, k in (('_body', 26), ('_lod0', 18), ('_lod1', 14), ('_lod2', 9)):                 # the wheel wells
        for z in (wc[2], pos('wheel_RL')[2]):
            r = SP['tyre']['r'] + .085; a = np.linspace(-.35, np.pi + .35, k); x0, x1 = WI / 2 - .055, wc[0] - SP['tyre']['half'] - .05; e = np.column_stack([0 * a, wc[1] + r * np.sin(a), z + r * np.cos(a)]); V = np.vstack([e + [x0, 0, 0], e + [x1, 0, 0], [[x1, wc[1], z]]]); j = np.arange(k - 1)
            F = np.vstack([np.column_stack([j, j + 1, j + k]), np.column_stack([j + 1, j + k + 1, j + k]), np.column_stack([j + k, j + k + 1, 0 * j + 2 * k])])
            for x in (1, -1): add(lv, 'well', (V * [x, 1, 1], np.tile([float(x), 0, 0], (len(V), 1)), F if x > 0 else F[:, ::-1]))
    if os.environ.get('SAY'): print({(n, k): [len(q[2]) for q in L_] for n, g in G.items() for k, L_ in g.items()})
    R = {}; T = {}
    for nn in ('_body', '_door', '_wheel', '_steer', '_lod0', '_lod1', '_lod2') + (('_taxi', '_taxi1') if CAR == 'wagon' and not HATCH else ()):
        g = R[KN + nn] = {}
        for k, L_ in G[KN + nn].items(): o = np.cumsum([0] + [len(q[0]) for q in L_]); g[k] = [np.vstack([q[0] for q in L_]), np.vstack([q[1] for q in L_]), np.vstack([q[2] + a for q, a in zip(L_, o)]), np.vstack([q[3] for q in L_])]
        T[nn] = sum(len(q[2]) for q in g.values())
    def png(a): f = io.BytesIO(); Image.fromarray(a).save(f, 'PNG'); return f.getvalue()
    from materials import M as MT
    assert len(cells) <= 64; col = np.zeros((64, 64, 3), np.uint8); mr = np.zeros((64, 64, 3), np.uint8); own = dict(well=('#050505', 0, .95), mesh=('#070808', 0, .9), window=('#1d2224', 0, .08), refl=('#560a0d', 0, .2))
    for i, m in enumerate(cells):
        h, me, ro = own.get(m) or ((MT[m]['c'], MT[m]['m'], MT[m]['r']) if m in MT else own['mesh']); h = '#0b1216' if m == 'screen' else h; r, c = i // 8 * 8, i % 8 * 8; col[r:r + 8, c:c + 8] = [int(h[q:q + 2], 16) for q in (1, 3, 5)]; mr[r:r + 8, c:c + 8] = (255, round(255 * max(ro, .06)), round(255 * me))
    for nn in ('_lod0', '_lod1', '_lod2', '_taxi1'):                          # one draw: every part in one mesh, its colour on its points (sRGB; the paint: white, w 1), metalness, roughness and what it is (1: a lamp)
        if KN + nn not in R: continue
        g = R[KN + nn]; V = []; o = 0
        for k, (v, n, t, uv) in g.items():
            N = len(v); C = np.zeros((N, 4), np.uint8); Q = np.zeros((N, 4), np.uint8); Q[:] = (115, 82, 0, 0); C[:] = (255, 255, 255, 255)
            if k == 'glass': C[:] = (10, 13, 15, 0); Q[:] = (0, 15, 0, 0)
            elif k == 'plate': C[:] = (240, 190, 0, 0); Q[:] = (0, 102, 0, 0)
            elif k == 'lamps': C[:, 3] = 0; Q[:] = (0, 18, 255, 0)
            elif k == 'trim': i, j = (uv[:, 1] * 64).astype(int), (uv[:, 0] * 64).astype(int); C[:, :3] = col[i, j]; C[:, 3] = 0; Q[:, 0] = mr[i, j, 2]; Q[:, 1] = mr[i, j, 1]
            V.append((v, n, t + o, uv if k == 'lamps' else np.tile(LP.CELLUV(6), (N, 1)), C, Q)); o += N
        R[KN + nn] = dict(far=[np.vstack([q[i] for q in V]) for i in range(6)])
    X = extras(P, at, mid, L, WI, HI, hinge, sc); write(R, X, [png(col), png(mr), LS[0], LS[1]]); near = T['_body'] + T['_door'] + 4 * T['_wheel'] + T['_steer']
    print('%s: near %d (body %d, door %d, 4 wheels %d, steering %d), middle %d and %d, far %d triangles; meshes near %d, middle %d, far %d; %.2f MB' % (KN, near, T['_body'], T['_door'], 4 * T['_wheel'], T['_steer'], T['_lod0'], T['_lod1'], T['_lod2'], sum(len(R[KN + s]) * (4 if s == '_wheel' else 1) for s in ('_body', '_door', '_wheel', '_steer')), len(R[KN + '_lod1']), len(R[KN + '_lod2']), os.path.getsize(PLAIN) / 1e6)); json.dump(dict(near=near, middle=T['_lod1'], far=T['_lod2'], meshes=[sum(len(R[KN + s]) * (4 if s == '_wheel' else 1) for s in ('_body', '_door', '_wheel', '_steer')), len(R[KN + '_lod1']), len(R[KN + '_lod2'])]), open(os.path.join(os.path.dirname(RAW), 'lods.json'), 'w'))


def slats(add, cell, mid):
    """Bars across the grilles, over the dark behind them."""
    for f in ('mouth', 'ugrille'):
        F = [q for q in K.FEATURES if q[0] == f]
        if not F: continue
        _, phi, where, _ = F[0]; y = np.linspace(-.95, .95, 191)
        def front(y, z):
            x = np.full(len(y), BOX[1][0]); a = x - .9; b = x.copy()          # the outside there, looked for from the front
            X = np.linspace(BOX[1][0], BOX[1][0] - .8, 60); D = np.array([_chunks(F_, np.column_stack([np.full(len(y), q), np.abs(y), z]), 40000) for q in X]); i = (D < 0).argmax(0); ok = (D < 0).any(0); i = np.maximum(i, 1); d0, d1 = D[i - 1, np.arange(len(y))], D[i, np.arange(len(y))]; return np.where(ok, X[i - 1] + (X[i] - X[i - 1]) * d0 / np.maximum(d0 - d1, 1e-9), np.nan)
        for z in np.arange(.16, 1.3, .030):
            zz = np.full(len(y), z); x = front(y, zz); p = np.column_stack([x, y, zz]); k = np.isfinite(x)
            if not k.any(): continue
            d = np.full(len(y), 9.); q = p[k] * [1, 1, 1]; q[:, 1] = np.abs(q[:, 1]); d[k] = phi(q); m = d < -.008; e = np.flatnonzero(np.diff(np.r_[0, m, 0])).reshape(-1, 2)
            for a, b in e:
                if b - a < 6: continue
                i = np.unique(np.linspace(a, b - 1, 11).astype(int)); c = p[i]; v = []; t = []
                for r, (dx, dz) in enumerate(((-.012, .0075), (.007, .0040), (.007, -.0040), (-.012, -.0075))): v.append(np.column_stack([c[:, 1], c[:, 2] + dz, c[:, 0] + dx]) - mid)
                n = len(i); V = np.vstack(v); N = np.vstack([np.tile(u, (n, 1)) for u in ((0, .9, .44), (0, .3, .95), (0, -.3, .95), (0, -.9, .44))])
                for r in range(3): j = np.arange(n - 1); t += [np.column_stack([r * n + j, (r + 1) * n + j, (r + 1) * n + j + 1]), np.column_stack([r * n + j, (r + 1) * n + j + 1, r * n + j + 1])]
                add('_body', 'grille', (V, N, np.vstack(t)))


def extras(P, at, mid, L, WI, HI, hinge, sc):
    """The measures the game drives by (game axes: x the car's left, y up, z forward)."""
    f, r = at['wheel_FL'][0] - mid, at['wheel_RL'][0] - mid; e = dict(wheels_front=f[2], wheels_rear=r[2], track=(f[0] + r[0]) / 2, wheel_r=SP['tyre']['r'], half_width=WI / 2, length=L, seat=[sc[0], sc[1] - .50, sc[2] - .30], door_hinge=list(hinge), door_open=1.13, steer_c=list(sc), high=HI); q = at[[n for n in at if n.startswith('steering/wheel')][0]]; a = np.array(q[2].get('axis', (0, .35, -.94)), float); a = q[1] @ a; a = a * (-1 if a[2] > 0 else 1); e['steer_n'] = list(a / np.linalg.norm(a)); e.update(GAME[CAR if not HATCH else 'hatch']); return {k: [round(float(z), 4) for z in v] if isinstance(v, (list, tuple)) else round(float(v), 4) if isinstance(v, (float, np.floating)) else v for k, v in e.items()}


def write(G, X, pics):
    buf = bytearray(); views, acc, meshes, nodes = [], [], [], []; order = ('paint', 'glass', 'trim', 'lamps', 'plate', 'far')
    def raw(b, **k):
        while len(buf) % 4: buf.append(0)
        views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), **k)); buf.extend(b); return len(views) - 1
    def put(a, ct, ty, target, **k): acc.append(dict(bufferView=raw(a.tobytes(), target=target), componentType=ct, count=len(a), type=ty, **k)); return len(acc) - 1
    for n, g in G.items():
        pr = []
        for k in order:
            if k not in g: continue
            v, nn, t, uv = g[k][:4]; v = v.astype(np.float32); at = dict(POSITION=put(v, 5126, 'VEC3', 34962, min=v.min(0).tolist(), max=v.max(0).tolist()), NORMAL=put((nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype(np.float32), 5126, 'VEC3', 34962), TEXCOORD_0=put(uv.astype(np.float32), 5126, 'VEC2', 34962)); at.update({} if k != 'far' else dict(_COL=put(g[k][4], 5121, 'VEC4', 34962, normalized=True), _MR=put(g[k][5], 5121, 'VEC4', 34962, normalized=True))); big = len(v) > 65535; pr.append(dict(attributes=at, indices=put(t.ravel().astype(np.uint32 if big else np.uint16), 5125 if big else 5123, 'SCALAR', 34963), material=order.index(k)))
        meshes.append(dict(name=n, primitives=pr)); nodes.append(dict(name=n, mesh=len(meshes) - 1, **(dict(extras=X) if n.endswith('_body') else {})))
    im = [dict(bufferView=raw(p), mimeType='image/jpeg' if p[:2] == b'\xff\xd8' else 'image/png') for p in pics]; pb = lambda **k: dict(pbrMetallicRoughness=k, doubleSided=True); mats = [dict(name='Paint', **pb(baseColorFactor=[.32, .011, .014, 1], metallicFactor=.45, roughnessFactor=.32)), dict(name='Glass', alphaMode='BLEND', **pb(baseColorFactor=[.004, .0065, .008, .55], metallicFactor=0, roughnessFactor=.05)), dict(name='Trim', **pb(baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1))), dict(name='Lamps', emissiveTexture=dict(index=3), **pb(baseColorTexture=dict(index=2), metallicFactor=0, roughnessFactor=.07)), dict(name='Plate', **pb(baseColorFactor=[.888, .54, 0, 1], metallicFactor=0, roughnessFactor=.4)), dict(name='Far', **pb(metallicFactor=0, roughnessFactor=.4))]
    while len(buf) % 4: buf.append(0)
    J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, images=im, textures=[dict(source=i, sampler=int(i > 1)) for i in range(4)], samplers=[dict(magFilter=9728, minFilter=9728), dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(buf))]); j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
    open(PLAIN, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)


if __name__ == '__main__': import pack; main(); pack.pack(PLAIN, OUT)
