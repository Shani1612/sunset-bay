"""Meshes written straight to a .glb (no Blender): faces are gathered by zone and material, with metre-scaled UVs and
a colour a vertex, and each zone+material becomes one node. Used by blender/center/make_outside.py."""
import json, math, struct
import numpy as np


def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    l = math.sqrt(dot(a, a)) or 1e-9; return (a[0] / l, a[1] / l, a[2] / l)


class Kit:
    def __init__(self): self.g = {}; self.zone = 'z'; self.dy = 0

    def buf(self, mat): return self.g.setdefault((self.zone, mat), dict(p=[], n=[], uv=[], c=[], i=[]))

    def face(self, mat, pts, want=None, uv=None, col=(1, 1, 1), nrm=None):
        """a convex polygon; want: the side it is seen from; col: one colour or one a vertex; nrm: smooth normals a vertex"""
        if self.dy: pts = [(p[0], p[1] + self.dy, p[2]) for p in pts]
        n = (0, 0, 0)
        for k in range(1, len(pts) - 1):
            m = cross(sub(pts[k], pts[0]), sub(pts[k + 1], pts[0])); n = (n[0] + m[0], n[1] + m[1], n[2] + m[2])
        if dot(n, n) < 1e-14: return
        n = unit(n); order = list(range(len(pts)))
        if want is not None and dot(n, want) < 0: order.reverse(); n = (-n[0], -n[1], -n[2])
        if uv is None:
            if abs(n[1]) > 0.7: uv = [(p[0], -p[2]) for p in pts]
            else:
                t = unit((n[2], 0, -n[0])); uv = [(p[0] * t[0] + p[2] * t[2], p[1]) for p in pts]
        B = self.buf(mat); b = len(B['p']); many = isinstance(col[0], (tuple, list))
        for k in order:
            B['p'].append(pts[k]); B['n'].append(nrm[k] if nrm else n); B['uv'].append(uv[k]); B['c'].append(col[k] if many else col)
        for k in range(1, len(pts) - 1): B['i'] += [b, b + k, b + k + 1]

    def box(self, mat, c, d, size, col=(1, 1, 1), skip='', pitch=0.0):
        """c the middle, d its long side's direction in plan, size (along, up, across)"""
        dx, dz = d; l = math.hypot(dx, dz) or 1; X = (dx / l, 0, dz / l); Z = (-X[2], 0, X[0]); Y = (0, 1, 0)
        if pitch:
            cs, sn = math.cos(pitch), math.sin(pitch); X, Y = (X[0] * cs, sn, X[2] * cs), (-X[0] * sn, cs, -X[2] * sn)
        a, h, w = size[0] / 2, size[1] / 2, size[2] / 2
        P = lambda i, j, k: tuple(c[q] + X[q] * a * i + Y[q] * h * j + Z[q] * w * k for q in range(3))
        for ax, s in (('x', 1), ('x', -1), ('y', 1), ('y', -1), ('z', 1), ('z', -1)):
            if ax + ('+' if s > 0 else '-') in skip.split(): continue
            if ax == 'x': q = [P(s, -1, -1), P(s, 1, -1), P(s, 1, 1), P(s, -1, 1)]; w_ = tuple(v * s for v in X)
            elif ax == 'y': q = [P(-1, s, -1), P(1, s, -1), P(1, s, 1), P(-1, s, 1)]; w_ = tuple(v * s for v in Y)
            else: q = [P(-1, -1, s), P(1, -1, s), P(1, 1, s), P(-1, 1, s)]; w_ = tuple(v * s for v in Z)
            self.face(mat, q, w_, col=col)

    def tube(self, mat, a, b, r, col=(1, 1, 1), seg=8, r2=None, caps=False):
        r2 = r if r2 is None else r2; d = unit(sub(b, a)); u = unit(cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0))); v = cross(d, u)
        ring = [(math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        N = [tuple(u[q] * c + v[q] * s for q in range(3)) for c, s in ring]
        A = [tuple(a[q] + n[q] * r for q in range(3)) for n in N]; B = [tuple(b[q] + n[q] * r2 for q in range(3)) for n in N]
        for k in range(seg):
            m = (k + 1) % seg; w = tuple(N[k][q] + N[m][q] for q in range(3)); self.face(mat, [A[k], A[m], B[m], B[k]], w, col=col, nrm=[N[k], N[m], N[m], N[k]])
        if caps: self.face(mat, B, d, col=col); self.face(mat, A, tuple(-x for x in d), col=col)

    def lathe(self, mat, x, z, prof, seg=24, col=(1, 1, 1), a0=0.0, a1=2 * math.pi, inside=False):
        """prof [(r, y)...] from the bottom up, turned about (x, z)"""
        sg = -1 if inside else 1
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            L = math.hypot(r1 - r0, y1 - y0) or 1; nr, ny = sg * (y1 - y0) / L, sg * -(r1 - r0) / L
            for k in range(seg):
                a, b = a0 + (a1 - a0) * k / seg, a0 + (a1 - a0) * (k + 1) / seg; ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
                q = [(x + ca * r0, y0, z + sa * r0), (x + cb * r0, y0, z + sb * r0), (x + cb * r1, y1, z + sb * r1), (x + ca * r1, y1, z + sa * r1)]
                nn = [(ca * nr, ny, sa * nr), (cb * nr, ny, sb * nr), (cb * nr, ny, sb * nr), (ca * nr, ny, sa * nr)]; R = max(r0, r1)
                self.face(mat, q, tuple(nn[0][i] + nn[1][i] for i in range(3)), uv=[(a * R, y0), (b * R, y0), (b * R, y1), (a * R, y1)], col=col, nrm=nn)

    def tris(self): return sum(len(b['i']) for b in self.g.values()) // 3

    def save(self, path, mats):
        """mats: {name: glTF material dict}"""
        J = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[]); names = {}; blob = bytearray()

        def acc(a, typ, ct, target, mm=False, norm=False):
            while len(blob) % 4: blob.append(0)
            J['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=a.nbytes, target=target)); blob.extend(a.tobytes())
            d = dict(bufferView=len(J['bufferViews']) - 1, componentType=ct, count=len(a), type=typ)
            if norm: d['normalized'] = True
            if mm: d['min'] = a.min(0).tolist(); d['max'] = a.max(0).tolist()
            J['accessors'].append(d); return len(J['accessors']) - 1
        for (zone, mat), b in sorted(self.g.items()):
            if mat not in names: names[mat] = len(J['materials']); J['materials'].append(dict(name=mat, **mats.get(mat, {})))
            P = np.array(b['p'], '<f4'); N = np.array(b['n'], '<f4'); U = np.array(b['uv'], '<f4'); U[:, 1] = 1 - U[:, 1] if mat.startswith(('ctr_sign', 'ctr_ware')) else -U[:, 1]
            C = np.ones((len(P), 4)); C[:, :3] = np.clip(np.array(b['c']), 0, 1); C = (C * 255 + 0.5).astype('u1')
            key = np.concatenate([np.round(P, 3), np.round(N, 2), np.round(U, 4), C.astype('<f4')], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
            I = inv.reshape(-1)[np.array(b['i'])]; P, N, U, C = P[first], N[first], U[first], C[first]
            nb = np.zeros((len(N), 4), 'i1'); nb[:, :3] = np.round(N * 127)
            pr = dict(attributes=dict(POSITION=acc(P, 'VEC3', 5126, 34962, True), NORMAL=acc(nb, 'VEC3', 5120, 34962, norm=True), TEXCOORD_0=acc(U, 'VEC2', 5126, 34962), COLOR_0=acc(C, 'VEC4', 5121, 34962, norm=True)),
                      indices=acc(I.astype('<u2') if len(P) < 65536 else I.astype('<u4'), 'SCALAR', 5123 if len(P) < 65536 else 5125, 34963), material=names[mat])
            J['bufferViews'][J['accessors'][pr['attributes']['NORMAL']]['bufferView']]['byteStride'] = 4
            J['meshes'].append(dict(primitives=[pr])); J['nodes'].append(dict(name=zone + '__' + mat, mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
        while len(blob) % 4: blob.append(0)
        J['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(blob))); f.write(struct.pack('<I4s', len(js), b'JSON')); f.write(js); f.write(struct.pack('<I4s', len(blob), b'BIN\0')); f.write(blob)
