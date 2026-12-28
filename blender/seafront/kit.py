"""The seafront kit's shapes, in the game's axes (x, y up, z): bevelled boxes and beams, tubes with rounded bends, turned pieces, sewn cloth.
Every part has a colour and a material number `mt` (city/beach/beach.js, BchKit): -1 paint, -2 bare metal, -3 dark glass, -4 plastic and rubber,
3 concrete, 4 timber, 11 plaster, 12 cloth, 13 leaves, 14 palm bark. LO: the same thing for far away (no bevels, few sides)."""
import math
import numpy as np
LO = False
def lin(h):
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
V = lambda *a: np.array(a, float)
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) or 1)
def h01(*a): return (math.sin(sum(x * k for x, k in zip(a, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1
def rot(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis], float)

class Kit:
    def __init__(s): s.P, s.N, s.C, s.M, s.F, s.X = [], [], [], [], [], []; s.n = 0
    # a frame for what is made inside `with K.at(...)`
    def at(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, k=1): return _At(s, rot('y', ry) @ rot('x', rx) @ rot('z', rz) * k, V(x, y, z))
    def add(s, P, N, F, k, C=None):
        P = np.asarray(P, float).reshape(-1, 3); N = np.asarray(N, float).reshape(-1, 3)
        F = [f if np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[1]]) @ (N[list(f)].sum(0)) >= 0 else tuple(f[::-1]) for f in F]
        for R, T in reversed(s.X): P = P @ R.T + T; N = N @ R.T
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        s.P.append(P); s.N.append(N); s.C.append(np.tile(k[0], (len(P), 1)) if C is None else np.asarray(C, float)); s.M.append(np.full(len(P), k[1], float))
        s.F += [tuple(i + s.n for i in f) for f in F]; s.n += len(P)
    def smooth(s, P, F, k, C=None):     # (normals from the faces, shared at the corners)
        P = np.asarray(P, float).reshape(-1, 3); N = np.zeros_like(P)
        for f in F:
            for i in range(1, len(f) - 1):
                n = np.cross(P[f[i]] - P[f[0]], P[f[i + 1]] - P[f[0]])
                for j in (f[0], f[i], f[i + 1]): N[j] += n
        s.add(P, N, F, k, C)
    def flat(s, pts, k):                # (one flat face)
        P = np.array(pts, float); n = np.cross(P[1] - P[0], P[2] - P[0]); s.add(P, np.tile(n, (len(P), 1)), [tuple(range(len(P)))], k)
    def box(s, x0, x1, y0, y1, z0, z1, k, b=.008):
        c = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); h = np.abs(V(x1 - x0, y1 - y0, z1 - z0)) / 2; s.obox(c, np.eye(3), h, k, b)
    def obox(s, c, A, h, k, b=.008):    # (centre, axes as columns, half sizes; its edges rounded by b)
        P, N, F, ix = [], [], [], {}; b = 0 if LO else min(b, min(h) * .45)
        for a in range(3):
            for sg in (1, -1):
                q = [(1, 1), (-1, 1), (-1, -1), (1, -1)]; q = q if sg > 0 else q[::-1]; f = []
                for u, v in q:
                    p = [0., 0., 0.]; p[a] = sg * h[a]; p[(a + 1) % 3] = u * (h[(a + 1) % 3] - b); p[(a + 2) % 3] = v * (h[(a + 2) % 3] - b); n = [0., 0., 0.]; n[a] = sg
                    ss = [0, 0, 0]; ss[a] = sg; ss[(a + 1) % 3] = u; ss[(a + 2) % 3] = v; ix[(a, *ss)] = len(P); f.append(len(P)); P.append(p); N.append(n)
                F.append(tuple(f))
        if b:
            for a in range(3):          # (the edges along a, then the corners)
                u, v = (a + 1) % 3, (a + 2) % 3
                for i in (1, -1):
                    for j in (1, -1):
                        g = lambda t, w: ix[(w, *[t if d == a else i if d == u else j for d in range(3)])]
                        f = (g(1, u), g(1, v), g(-1, v), g(-1, u)); F.append(f if i * j < 0 else f[::-1])
            for i in (1, -1):
                for j in (1, -1):
                    for l in (1, -1): f = tuple(ix[(a, i, j, l)] for a in range(3)); F.append(f if i * j * l > 0 else f[::-1])
        P = np.array(P) @ np.asarray(A, float).T + c; N = np.array(N) @ np.asarray(A, float).T; s.add(P, N, F, k)
    def beam(s, a, b, w, h, k, bv=.006, up=(0, 1, 0)):      # (a bar of w across and h deep, from a to b)
        a, b = V(*a), V(*b); d = unit(b - a); u = np.asarray(up, float); u = V(1, 0, 0) if abs(d @ u) > .98 else u; x = unit(np.cross(u, d)); y = np.cross(d, x)
        s.obox((a + b) / 2, np.stack([x, y, d], 1), (w / 2, h / 2, np.linalg.norm(b - a) / 2), k, bv)
    def tube(s, L, r, k, n=10, bend=0, caps=True, close=False):    # (through the points L; r one or one each; bend: how far from a corner its bend begins)
        L = [V(*p) for p in L]; R = [r] * len(L) if np.isscalar(r) else list(r)
        if LO: n = max(3, n // 3); bend = 0
        if bend and len(L) > 2:
            Q, S = [L[0]], [R[0]]
            for i in range(1, len(L) - 1):
                a, p, c = L[i - 1], L[i], L[i + 1]; e = min(bend, np.linalg.norm(a - p) * .48, np.linalg.norm(c - p) * .48); A, B = p + unit(a - p) * e, p + unit(c - p) * e
                for t in np.linspace(0, 1, 5): Q.append(A * (1 - t) ** 2 + 2 * p * t * (1 - t) + B * t * t); S.append(R[i])
            L, R = Q + [L[-1]], S + [R[-1]]
        m = len(L); T = [unit((L[(i + 1) % m] if close or i + 1 < m else L[i]) - (L[i - 1] if close or i else L[0])) for i in range(m)]
        u = unit(np.cross(T[0], V(0, 1, 0) if abs(T[0][1]) < .9 else V(1, 0, 0))); P, N = [], []
        for i in range(m):
            u = unit(u - T[i] * (u @ T[i])); w = np.cross(T[i], u)
            for j in range(n): a = j / n * math.tau; d = u * math.cos(a) + w * math.sin(a); P.append(L[i] + d * R[i]); N.append(d)
        F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m if close else m - 1) for j in range(n)]
        s.add(P, N, F, k)
        if caps and not close and not LO:
            for e, sg in ((0, -1), (m - 1, 1)):
                f = tuple(range(n)); s.add(P[e * n:e * n + n], [T[e] * sg] * n, [f if sg > 0 else f[::-1]], k)
    def ring(s, c, R, r, k, ax='y', n=28, m=8):
        n = n // 3 if LO else n; q = lambda a: {'y': (math.sin(a) * R, 0, math.cos(a) * R), 'z': (math.sin(a) * R, math.cos(a) * R, 0), 'x': (0, math.cos(a) * R, math.sin(a) * R)}[ax]
        s.tube([V(*c) + V(*q(i / n * math.tau)) for i in range(n)], r, k, m, close=True)
    def lathe(s, x, z, L, k, n=20, y=0):       # (turned: L the radius and the height, from below; a corner sharper than 35 degrees stays sharp)
        n = max(6, n // 3) if LO else n
        for i in range(len(L) - 1):
            (r0, y0), (r1, y1) = L[i], L[i + 1]; d = V(r1 - r0, y1 - y0); nn = unit(V(d[1], -d[0])); e = []
            for q, o in ((i - 1, 0), (i + 1, 1)):
                m = nn
                if 0 <= q < len(L) - 1:
                    f = V(L[q + 1][0] - L[q][0], L[q + 1][1] - L[q][1]); f = unit(V(f[1], -f[0]))
                    if f @ nn > .82: m = unit(nn + f)
                e.append(m)
            P, N = [], []
            for (r, h), m in (((r0, y0), e[0]), ((r1, y1), e[1])):
                for j in range(n): a = j / n * math.tau; P.append((x + math.sin(a) * r, y + h, z + math.cos(a) * r)); N.append((math.sin(a) * m[0], m[1], math.cos(a) * m[0]))
            s.add(P, N, [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)], k)
    def sheet(s, f, nu, nv, k, col=None):      # (a surface f(u, v), u and v from 0 to 1; col(u, v) its shade)
        if LO: nu, nv = max(2, nu // 3), max(2, nv // 3)
        P = [f(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]; w = nv + 1
        C = None if col is None else [np.array(k[0]) * col(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1)]
        s.smooth(P, [(i * w + j, i * w + j + 1, (i + 1) * w + j + 1, (i + 1) * w + j) for i in range(nu) for j in range(nv)], k, C)
class _At:
    def __init__(s, K, R, T): s.K, s.R, s.T = K, R, T
    def __enter__(s): s.K.X.append((s.R, s.T))
    def __exit__(s, *a): s.K.X.pop()
