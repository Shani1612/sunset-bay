"""The car against its drawing: tools/test/bvenv/bin/python tools/test/car_blueprint.py [picture.png] (needs the server on 8765, as car_shots.js)
Four black-on-white pictures by an orthographic camera, 2 mm a pixel, against the drawing's outlines (car/blueprint_lines.json): how much of the
two shapes is common (IoU, 97% wanted) and how far the outlines are from each other (2 cm at most); then the windows, pillars, lamps and shut
lines, part by part, against the drawing's inner lines (3 cm at most). The picture shows what sticks out in red and what is missing in blue."""
import os, sys, json, subprocess, tempfile, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'car')]
import glb_read
J = json.load(open(os.path.join(ROOT, 'car', 'blueprint_lines.json')))['views']; GLB = os.path.join(ROOT, 'city', 'assets', 'car', 'car_parts.glb')
K = 500.; W, H = 2400, 1100; MID = .72                 # pixels a metre; the picture; the height the camera looks at
to = lambda v, p: (np.asarray(p, float) * [K, -K] + [W / 2, H / 2 + (MID * K if v != 'top' else 0)])
AX = dict(side=(0, 2), top=(0, 1), front=(1, 2), rear=(1, 2)); bad = []


def shapes():
    d = tempfile.mkdtemp(); fov = 2 * np.degrees(np.arctan(H / 2 / K / 80)); q = ['%s|{flat:"%s",sil:1,fov:%.6f,view:{dist:80}}' % (v, v, fov) for v in J]
    r = subprocess.run(['node', os.path.join(HERE, 'car_shots.js'), d] + q, env=dict(os.environ, NODE_PATH='/opt/node22/lib/node_modules', W=str(W), H=str(H)), capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-400:])
    out = {}
    for v in J: out[v] = np.asarray(Image.open(os.path.join(d, v + '.jpg')).convert('L')) < 128
    return out


def fill(polys):
    im = Image.new('1', (W, H)); d = ImageDraw.Draw(im)
    for p in polys: d.polygon([tuple(q) for q in p], fill=1)
    return np.asarray(im)


def dist(A, B):
    """How far A's edge goes out of B, and B's out of A, in metres, and where."""
    r = []
    for a, b in ((A, B), (B, A)): e = nd.distance_transform_edt(~b) * a; i = np.unravel_index(e.argmax(), e.shape); r.append((e.max() / K, i))
    return r


def main():
    S = shapes(); P = glb_read.points(GLB); pics = []
    for v in ('side', 'front', 'rear', 'top'):
        O = np.array(J[v]['outline']); B = fill([to(v, O)]); A = S[v]
        if v in ('front', 'rear'): A = A if v == 'rear' else A[:, ::-1]          # (y to the right, as drawn; the car is the same both ways)
        iou = (A & B).sum() / (A | B).sum(); (o, i), (m, j) = dist(nd.binary_fill_holes(A), B)          # (holes: what one sees through the spokes is no part of the outline)
        w = lambda i: '(%.2f, %.2f)' % ((i[1] - W / 2) / K, (H / 2 - i[0]) / K + (MID if v != 'top' else 0)); ok = iou >= .97 and max(o, m) <= .02
        print('%-6s IoU %.2f%%   sticks out %4.1f mm at %s   missing %4.1f mm at %s   %s' % (v, iou * 100, o * 1000, w(i), m * 1000, w(j), 'ok' if ok else 'OUT')); bad.append(not ok)
        if o > .02:                                                              # which parts
            far = nd.distance_transform_edt(~B) / K; q = []
            for n, p in P.items(): z = to(v, p[:, AX[v]]).astype(int).clip(0, [W - 1, H - 1]); e = far[z[:, 1], z[:, 0]].max(); q.append((e, n))
            print('       ', ', '.join('%s %.0f' % (n, e * 1000) for e, n in sorted(q)[::-1][:14] if e > .02))
        C = np.full((H, W, 3), 255, np.uint8); C[A & B] = 214; C[A & ~B] = (225, 25, 25); C[B & ~A] = (30, 70, 230); im = Image.fromarray(C); ImageDraw.Draw(im).line([tuple(q) for q in to(v, np.vstack([O, O[:1]]))], fill=(20, 20, 20), width=2); pics.append(im.crop((100, 80, W - 100, H - 60) if v in ('side', 'top') else (580, 80, W - 580, H - 60)))
    inner(P)
    if len(sys.argv) > 1:
        w = pics[0].size[0] + pics[1].size[0]; h = pics[0].size[1]; im = Image.new('RGB', (w, 2 * h), 'white'); im.paste(pics[0], (0, 0)); im.paste(pics[1], (pics[0].size[0], 0)); im.paste(pics[3], (0, h)); im.paste(pics[2], (pics[0].size[0], h)); im.resize((w // 2, h), 1).save(sys.argv[1])
    print('PASS' if not any(bad) else '%d OUT' % sum(bad)); sys.exit(any(bad))


def inner(P):
    """Each drawn line against the edge of the part it belongs to: every point of the line, how far the part's edge is."""
    M = glb_read.meshes(GLB); L = lambda v, n, f=None: (lambda p: p if f is None else p[f(p)])(dense(np.array(J[v]['lines'][n])))
    def edge(v, names):
        T = [to(v, t[:, :, AX[v]].reshape(-1, 2)).reshape(-1, 3, 2) for n in names for t in [M[n]]]; a = fill(np.vstack(T)); return nd.distance_transform_edt(a ^ nd.binary_erosion(a) ^ True) / K
    low = lambda p: p[:, 1] < .925
    for t, v, names, line, f in (
        ('window line, front door', 'side', ['glass/door_FL'], 'window_inner', lambda p: (p[:, 0] > -.12) & (p[:, 0] < .75)), ('window line, rear door', 'side', ['glass/door_RL'], 'window_inner', lambda p: p[:, 0] < -.42),
        ('windows and frames, outer edge', 'side', ['glass/door_FL', 'glass/door_RL', 'door_FL/window_trim', 'door_RL/window_trim', 'body/window_trim_L', 'glass/quarter_L'], 'window_outer', lambda p: (p[:, 1] > 1.09) | ((p[:, 0] > .82) & (p[:, 1] > .925))),
        ('belt line', 'side', ['glass/door_FL', 'glass/door_RL', 'door_FL/window_trim', 'door_RL/window_trim', 'body/window_trim_L'], 'belt', None),
        ('pillar A (quarter window)', 'side', ['glass/quarter_L'], 'window_nose', lambda p: p[:, 0] > .81), ('pillar B, front edge', 'side', ['glass/door_FL'], 'pillar_b_front', None), ('pillar B, rear edge', 'side', ['glass/door_RL'], 'pillar_b_rear', None),
        ('pillar B, shut line', 'side', ['door_FL/skin', 'glass/door_FL', 'door_FL/window_trim'], 'pillar_b_line', None), ('pillar C (window tip)', 'side', ['glass/door_RL'], 'window_inner', lambda p: p[:, 0] < -1.0), ('pillar C, window surround', 'side', ['glass/rear_window_frit', 'body/tailgate', 'body/spoiler'], 'surround', lambda p: (p[:, 1] > 1.09) & (p[:, 1] < 1.32)),
        ('front door', 'side', ['door_FL/skin', 'glass/door_FL', 'door_FL/window_trim'], 'window_outer', lambda p: (p[:, 0] > -.2) & (p[:, 1] < .90)), ('rear door', 'side', ['door_RL/skin', 'glass/door_RL', 'door_RL/window_trim'], 'window_outer', lambda p: (p[:, 0] < -.3) & (p[:, 1] < 1.08)),
        ('bonnet edge', 'top', ['body/hood'], 'bonnet', None), ('windscreen foot', 'top', ['body/hood'], 'gutter', lambda p: (p[:, 0] > 1.17) & (np.abs(p[:, 1]) < .64)), ('windscreen', 'front', ['glass/windshield', 'glass/windshield_frit'], 'windscreen', lambda p: p[:, 1] < 1.38), ('windscreen, clear part', 'front', ['glass/windshield'], 'glass', lambda p: np.abs(p[:, 0]) > .16),
        ('rear window, surround', 'rear', ['glass/rear_window', 'glass/rear_window_frit'], 'surround', lambda p: p[:, 1] < 1.24), ('rear window, clear part', 'rear', ['glass/rear_window'], 'glass', None), ('tailgate', 'rear', ['body/tailgate', 'taillamp_gate_L/lens', 'taillamp_gate_R/lens', 'glass/rear_window_frit'], 'lamps_lid', lambda p: p[:, 1] < .76),
        ('tail lamp', 'side', ['taillamp_L/lens', 'taillamp_gate_L/lens'], 'tail_lamp', lambda p: (p[:, 0] > -1.75) & (p[:, 1] > .80)), ('head lamp, lower edge', 'side', ['headlamp_L/lens'], 'head_lamp', lambda p: (p[:, 0] < 1.98)), ('head lamp', 'front', ['headlamp_L/lens', 'headlamp_R/lens'], 'grille_and_lamps', lambda p: np.abs(p[:, 0]) > .32),
        ('spoiler edge', 'top', ['body/spoiler'], 'spoiler_edge', lambda p: np.abs(p[:, 1]) < .55), ('mirror', 'side', ['door_FL/mirror_housing'], 'mirror', None), ('front mouth', 'front', ['body/bumper_front'], 'mouth', None)):
        q = to(v, L(v, line, f)).astype(int).clip(0, [W - 1, H - 1]); e = edge(v, names)[q[:, 1], q[:, 0]]; ok = e.max() <= .03; bad.append(not ok); print('  %-32s mean %4.1f mm   most %4.1f mm   %s' % (t, e.mean() * 1000, e.max() * 1000, 'ok' if ok else 'OUT at (%.2f, %.2f)' % tuple(L(v, line, f)[e.argmax()])))


def dense(p, step=.004): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.arange(0, d[-1], step); return np.column_stack([np.interp(s, d, p[:, i]) for i in (0, 1)])


if __name__ == '__main__': main()
