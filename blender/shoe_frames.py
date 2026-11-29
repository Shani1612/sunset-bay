"""The sneakers' pattern frames, for the game's copy of dress_character.py's shoe material.

    python blender/shoe_frames.py -- out.json id=path/to/dressed.blend [id=...]

dress_character.mat_shoe / mat_sole draw the sneaker (the suede toe cap, eyestay and heel, the stitching, the
perforations, the sole's stripe) from each vertex's rest position and its place in its foot's frame:
fw (along the foot, from the ankle), lat (outward), col (from the collar). The game works them out again from
the same rest positions (the .glb keeps them) and these frames: per foot the ankle centre c, the forward and
outward directions, the collar's front (mat_shoe's 'front'), and the sole's bottom and the upper's floor (in
Blender's coordinates, z up: the game's (x, y, z) is Blender's (x, -z, y + lift), the person stood on the ground). Each frame is fitted to the
attributes dress_character stored on the shoe, and checked against them.
"""
import bpy, sys, json
import numpy as np

A = sys.argv[sys.argv.index('--') + 1:]
out = {}
for item in A[1:]:
    pid, path = item.split('=', 1)
    bpy.ops.wm.open_mainfile(filepath=path)
    rec = {}
    for s in 'LR':
        up = bpy.data.objects['Shoe_' + s]; me = up.data
        n = len(me.vertices)
        def attr(name, k=1):
            a = me.attributes[name]; v = np.empty(n * k, np.float32)
            a.data.foreach_get('vector' if k == 3 else 'value', v)
            return v.reshape(n, k) if k == 3 else v
        rest = attr('rest', 3).astype(np.float64); fw = attr('fw').astype(np.float64); lat = attr('lat').astype(np.float64)
        co = np.empty(n * 3); me.vertices.foreach_get('co', co); co = co.reshape(n, 3)
        moved = float(np.abs(co - rest).max())
        # fw = (p - c) . f  ->  fw = p . f - c . f : a linear fit in (x, y, 1)
        X = np.c_[rest[:, :2], np.ones(n)]
        sf = np.linalg.lstsq(X, fw, rcond=None)[0]; sl = np.linalg.lstsq(X, lat, rcond=None)[0]
        f, l = sf[:2], sl[:2]
        # c: where both are 0
        c = np.linalg.solve(np.array([f, l]), -np.array([sf[2], sl[2]]))
        err = max(float(np.abs(X @ sf - fw).max()), float(np.abs(X @ sl - lat).max()))
        assert err < 1e-4 and abs(np.linalg.norm(f) - 1) < 1e-4 and abs(np.linalg.norm(l) - 1) < 1e-4, (pid, s, err)
        # the collar: the upper's highest boundary loop (dress_character: 'front' is its farthest point forward)
        edges = {}
        for e in me.edges:
            k = tuple(sorted(e.vertices)); edges[k] = 0
        for p in me.polygons:
            for k in p.edge_keys:
                edges[tuple(sorted(k))] = edges.get(tuple(sorted(k)), 0) + 1
        bverts = sorted({v for k, c_ in edges.items() if c_ == 1 for v in k})
        # loops of the boundary
        adj = {}
        for k, c_ in edges.items():
            if c_ == 1:
                a, b = k; adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
        seen, loops = set(), []
        for v in bverts:
            if v in seen:
                continue
            loop, stack = [], [v]
            while stack:
                x = stack.pop()
                if x in seen:
                    continue
                seen.add(x); loop.append(x); stack.extend(adj[x])
            loops.append(loop)
        collar = max(loops, key=lambda L: rest[L, 2].mean())
        front = float(((rest[collar, :2] - c) @ f).max())
        # the collar's height around the ankle (24 directions, from forward toward outward): the game's 'col' is
        # the height under it (the stitch 6 mm below the edge; near the edge the two agree)
        P = rest[collar]; ang = np.arctan2((P[:, :2] - c) @ l, (P[:, :2] - c) @ f)
        o = np.argsort(ang); ang, hz = ang[o], P[o, 2]
        A24 = np.linspace(-np.pi, np.pi, 24, endpoint=False)
        H24 = np.interp(A24, np.r_[ang - 2 * np.pi, ang, ang + 2 * np.pi], np.r_[hz, hz, hz])
        # the collar's stitch is 6 mm from its edge (col = 0.006): the height under the collar there
        colv = attr('col'); at = np.abs(colv - 0.006) < 0.001
        a = np.arctan2((rest[at, :2] - c) @ l, (rest[at, :2] - c) @ f)
        hcol = np.interp(a, np.r_[A24, A24[0] + 2 * np.pi], np.r_[H24, H24[0]]) - rest[at, 2]
        rec[s] = dict(c=[round(float(v), 5) for v in c], f=[round(float(v), 6) for v in f], l=[round(float(v), 6) for v in l],
                      front=round(front, 5), collar=[round(float(v), 4) for v in H24],
                      col_stitch=round(float(np.median(hcol)), 4), col_spread_mm=round(float(np.percentile(np.abs(hcol - np.median(hcol)), 90)) * 1000, 2),
                      moved_mm=round(moved * 1000, 3))
        # a person's shoe is the player's, fitted to their foot: its rest positions (which the material draws by)
        # are the player's. The game has the fitted positions: per foot a quadratic map back to the rest ones
        # (fitted over the upper and the sole; about the foot's centre, in decimetres), and how far it is off
        P0, P1 = [rest], [co]
        sole = bpy.data.objects['Sole_' + s]
        m = len(sole.data.vertices); r = np.empty(m * 3, np.float32); sole.data.attributes['rest'].data.foreach_get('vector', r)
        q = np.empty(m * 3); sole.data.vertices.foreach_get('co', q)
        P0.append(r.reshape(m, 3).astype(np.float64)); P1.append(q.reshape(m, 3))
        rec[s]['sole_bottom'] = round(float(r.reshape(m, 3)[:, 2].min()), 5)
        P0, P1 = np.vstack(P0), np.vstack(P1)
        ctr = P1.mean(0); x, y, z = ((P1 - ctr) * 10).T
        F = np.stack([np.ones(len(x)), x, y, z, x * x, y * y, z * z, x * y, y * z, z * x], 1)
        Q = np.linalg.lstsq(F, P0, rcond=None)[0]                  # rest = F @ Q
        res = np.linalg.norm(F @ Q - P0, axis=1)
        rec[s]['fit'] = dict(at=[round(float(v), 5) for v in ctr], q=[[round(float(v), 6) for v in row] for row in Q],
                             err_mm=[round(float(np.percentile(res, 90)) * 1000, 2), round(float(res.max()) * 1000, 2)])
    rec['sole_bottom'] = round(min(rec['L']['sole_bottom'], rec['R']['sole_bottom']), 5)
    rec['floor'] = round(rec['sole_bottom'] + 0.018, 5)       # dress_character: SHOE_FLOOR = SOLE_BOTTOM + 0.018
    # export_player.py stands the person on the ground (their soles' lowest point at 0): the game's heights are
    # Blender's plus this
    rec['lift'] = round(-min(min(v.co.z for v in bpy.data.objects['Sole_' + s].data.vertices) for s in 'LR'), 5)
    out[pid] = rec
    print('[shoes]', pid, json.dumps({k: (v if k not in 'LR' else {kk: vv for kk, vv in v.items() if kk not in ('collar', 'fit')} | {'err': v['fit']['err_mm']}) for k, v in rec.items()}), flush=True)
# (the frames are the player's, from the rest positions: the same for everyone)
ref = next(iter(out.values()))
for pid, rec in out.items():
    for s in 'LR':
        for k in ('c', 'f', 'l', 'front', 'collar'):
            assert np.allclose(rec[s][k], ref[s][k], atol=2e-4), (pid, s, k)
json.dump(out, open(A[0], 'w'), indent=1, sort_keys=True)
