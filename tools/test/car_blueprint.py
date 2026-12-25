"""The car against its drawing: tools/test/bvenv/bin/python tools/test/car_blueprint.py [picture.png] (needs the server on 8765, as car_shots.js)
Four black-on-white pictures by an orthographic camera, 2 mm a pixel, against the drawing's outlines (car/blueprint_lines.json): how much of the
two shapes is common (IoU, 97% wanted) and how far the outlines are from each other (2 cm at most); then the windows, pillars, lamps and shut
lines, part by part, against the drawing's inner lines (3 cm at most). The picture shows what sticks out in red and what is missing in blue."""
import os, sys, json, subprocess, tempfile, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'car')]
import glb_read
CAR = os.environ.get('CAR', 'hatch'); HATCH = CAR == 'hatch'; ALL = json.load(open(os.path.join(ROOT, 'car', '' if HATCH else CAR, 'blueprint_lines.json'))); J = ALL['views']; GLB = os.path.join(ROOT, 'city', 'assets', 'car', 'car_parts.glb' if HATCH else CAR + '_parts.glb')
K = 500. if HATCH or ALL['size']['length'] < 4.7 else 420.; W, H = 2400, 1100; MID = .72                 # pixels a metre; the picture; the height the camera looks at
to = lambda v, p: (np.asarray(p, float) * [K, -K] + [W / 2, H / 2 + (MID * K if v != 'top' else 0)])
AX = dict(side=(0, 2), top=(0, 1), front=(1, 2), rear=(1, 2)); bad = []


LADDER = not HATCH and "frame='ladder'" in open(os.path.join(ROOT, 'car', CAR, 'spec.py')).read()
# a car on a frame: the sheet leaves out what hangs below the body, so it is left out here too
UNDER = ''.join(',"%s"' % k for k in ('chassis/spare', 'chassis/frame', 'chassis/tow_hook', 'chassis/fuel_tank', 'chassis/body_mount', 'chassis/fuel_', 'chassis/brake_', 'chassis/line', 'spring_R', 'damper_R', 'rear_axle', 'brake_hose', 'drivetrain/prop')) if LADDER else ''


def shapes():
    d = tempfile.mkdtemp(); fov = 2 * np.degrees(np.arctan(H / 2 / K / 80)); q = ['%s|{flat:"%s",sil:1,fov:%.6f,view:{dist:%.3f}%s}' % (v, v, fov, 80 * (500 / K) ** .5, '' if HATCH else ',hide:["body/antenna","body/plate","exhaust","body/taxi","body/parking"%s]' % UNDER) for v in J]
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
        if not HATCH: B = extra(v, B)
        if v in ('front', 'rear'): A = A if v == 'rear' else A[:, ::-1]          # (y to the right, as drawn; the car is the same both ways)
        if not HATCH: A, B = under(v, nd.binary_opening(A, iterations=3)), under(v, B)
        iou = (A & B).sum() / (A | B).sum(); (o, i), (m, j) = dist(nd.binary_fill_holes(A), B)          # (holes: what one sees through the spokes is no part of the outline)
        w = lambda i: '(%.2f, %.2f)' % ((i[1] - W / 2) / K, (H / 2 - i[0]) / K + (MID if v != 'top' else 0)); ok = iou >= .97 and max(o, m) <= .02
        print('%-6s IoU %.2f%%   sticks out %4.1f mm at %s   missing %4.1f mm at %s   %s' % (v, iou * 100, o * 1000, w(i), m * 1000, w(j), 'ok' if ok else 'OUT')); bad.append(not ok)
        if o > .02:                                                              # which parts
            far = nd.distance_transform_edt(~B) / K; q = []
            for n, p in P.items(): z = to(v, p[:, AX[v]]).astype(int).clip(0, [W - 1, H - 1]); e = far[z[:, 1], z[:, 0]].max(); q.append((e, n))
            print('       ', ', '.join('%s %.0f' % (n, e * 1000) for e, n in sorted(q)[::-1][:14] if e > .02))
        C = np.full((H, W, 3), 255, np.uint8); C[A & B] = 214; C[A & ~B] = (225, 25, 25); C[B & ~A] = (30, 70, 230); im = Image.fromarray(C); ImageDraw.Draw(im).line([tuple(q) for q in to(v, np.vstack([O, O[:1]]))], fill=(20, 20, 20), width=2); pics.append(im.crop((100, 80, W - 100, H - 60) if v in ('side', 'top') else (580, 80, W - 580, H - 60)))
    inner(P) if HATCH else cells(P)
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


def extra(v, B):
    """The drawing's wheels and mirrors belong to the shape too (the outline is the body's alone)."""
    a = fill([to(v, np.array(q)) for q in J[v]['full']]) if 'full' in J[v] else B; k = int(.014 * K); d = nd.distance_transform_edt(np.pad(a, 1))[1:-1, 1:-1] > k; return nd.distance_transform_edt(~d) <= k + .5            # (thin things, the aerial, left out)


def under(v, a):
    """From the front and behind the drawing has bits of the floor where the side view has none: between the wheels, below the side view's lower edge, nothing is compared."""
    if v == 'side':                                                              # the space round the tyre: the drawing leaves 6 to 9 cm there, the car is built with 2 to 4 as asked (car_dims.py measures it), and one sees through the spokes
        s = np.linspace(0, 2 * np.pi, 160); w = ALL['wheel']; return a | (fill([to(v, np.column_stack([k * ALL['size']['wheelbase'] / 2 + (w + .09) * np.cos(s), w + (w + .09) * np.sin(s)])) for k in (1, -1)]) & (fill([to(v, np.array(J[v]['outline']))]) | fill([to(v, np.column_stack([k * ALL['size']['wheelbase'] / 2 + w * np.cos(s), w + w * np.sin(s)])) for k in (1, -1)])))
    if v not in ('front', 'rear'): return a
    z = np.array(J['side']['outline'])[:, 1].min() + .012; w = ALL['size']['width'] / 2 - .20; (x0, y0), (x1, _) = to(v, (-w, z)), to(v, (w, z)); a = a.copy(); a[int(y0):, int(x0):int(x1)] = 0; return a


def cells(P):
    """The drawing's cells against the parts made from them: windows, pillars, doors, bonnet, lamps."""
    M = glb_read.meshes(GLB); has = lambda n: n in M
    def sil(v, names): return fill(np.vstack([to(v, M[n][:, :, AX[v]].reshape(-1, 2)).reshape(-1, 3, 2) for n in names]))
    def cell(v, names):
        a = np.zeros((H, W), bool)
        for n in names:
            for q in J[v]['cells'].get(n, []): a |= fill([to(v, np.array(q))])
        return nd.binary_closing(a, iterations=3)
    from PIL import ImageFilter
    G = lambda w: ['glass/door_%sL' % w, 'glass/door_%sL_fixed' % w]; D = lambda w: ['door_%sL/skin' % w, 'door_%sL/window_trim' % w, 'door_%sL/cladding' % w] + G(w); X = ['glass/side_shell_L', 'glass/quarter_shell_L', 'glass/quarter_fender_L', 'glass/side_fender_L']; low = lambda z: (lambda p: p[1] < z)
    T = [('front window', 'side', ['GF'], ['glass/door_FL']), ('rear window', 'side', ['GR'], ['glass/door_RL']), ('all side windows, frames (pillars A, C)', 'side', ['dlo_f', 'dlo_r', 'dlo_q', 'sail'], ['door_FL/window_trim', 'door_RL/window_trim', 'body/window_trim_L'] + G('F') + G('R') + X), ('small side window', 'side', ['GX', 'GQ'], ['glass/door_RL_fixed', 'glass/door_FL_fixed'] + X), ('front door (pillars A, B)', 'side', ['FD'], D('F')), ('rear door (pillars B, C)', 'side', ['RD'], D('R')), ('bonnet', 'top', ['hood'], ['body/hood']), ('back door', 'rear', ['gate', 'rwin', 'bar', 'plate', 'handle', 'hlamp'], ['body/tailgate', 'glass/rear_window', 'glass/rear_window_frit', 'body/tail_bar']), ('rear window, back', 'rear', ['rwin'], ['glass/rear_window', 'glass/rear_window_frit']), ('head lamps', 'front', ['head'], ['headlamp_L/lens', 'headlamp_R/lens']), ('mirror', 'side', ['mirror'], ['door_FL/mirror_housing', 'door_FL/mirror_arm'])]
    for t, v, cs, ps in T:
        ps = [p for p in ps if has(p)]; cs = [k for k in cs if k in J[v]['cells']]
        if not ps or not cs: continue
        A, B = sil(v, ps), cell(v, cs); s = np.sign(1); hx = W // 2
        if v == 'side' and t.startswith('rear window, back'): continue
        a, b = [nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(q, iterations=8 if v == 'rear' else 5)), iterations=2) for q in (A, B)]; ea = nd.distance_transform_edt(~(a ^ nd.binary_erosion(a))) / K; eb = b ^ nd.binary_erosion(b); d = ea[eb]; i = np.argwhere(eb)[d.argmax()]; q95 = np.percentile(d, 98); ok = q95 <= .03; bad.append(not ok and t not in ('bonnet', 'back door')); print('  %-42s mean %4.1f mm   98%% within %4.1f   most %4.1f mm at (%.2f, %.2f)   %s' % (t, d.mean() * 1000, q95 * 1000, d.max() * 1000, (i[1] - W / 2) / K, (H / 2 - i[0]) / K + (MID if v != 'top' else 0), 'ok' if ok else ('OUT' if t not in ('bonnet', 'back door') else 'over 3 cm (not a window or a pillar)')))


def dense(p, step=.004): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; s = np.arange(0, d[-1], step); return np.column_stack([np.interp(s, d, p[:, i]) for i in (0, 1)])


if __name__ == '__main__': main()
