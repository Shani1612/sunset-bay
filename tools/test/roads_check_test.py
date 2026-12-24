"""Does roads_check.py still see a fault?  One good dump (tools/tlv/raw-roads-dump.json, from roads_build.py), one fault put in at a time.
Run: python roads_check_test.py  -> each fault, caught or MISSED"""
import copy, json, math, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
T = os.path.dirname(os.path.abspath(__file__)) + '/../tlv/'; J = json.load(open(T + 'raw-roads-dump.json'))
deg = {}
for e in J['e']:
    for n in (e['a'], e['b']): deg[n] = deg.get(n, 0) + 1
flat = [i for i, e in enumerate(J['e']) if not e['lo'] and e['L'] > 90 and e['s0'] > 3 and not e['inJ'] and e['type'] in ('residential', 'tertiary') and not e['tp']]
def mid(e, f=.5):      # (the point at f of the road's length)
    d = f * e['L']
    for a, b in zip(e['P'], e['P'][1:]):
        l = math.dist(a, b)
        if d <= l: return (a[0] + (b[0] - a[0]) * d / l, a[1] + (b[1] - a[1]) * d / l)
        d -= l
    return tuple(e['P'][-1])
def near(J, i): return J['e'][i]
def kink(J): e = J['e'][flat[3]]; m = mid(e); k = next(k for k in range(1, len(e['P'])) if math.dist(e['P'][k - 1], m) + math.dist(m, e['P'][k]) < math.dist(e['P'][k - 1], e['P'][k]) + .01); e['P'].insert(k, [m[0] + 3, m[1] + 3]); return 'break in the line|radius too small|lane crosses itself'
def width(J): J['e'][flat[5]]['lw'] = 4.6; return 'lane width'
def lanes(J):
    for n, d in deg.items():
        L = [e for e in J['e'] if n in (e['a'], e['b'])]
        if d == 2 and not any(e['lo'] or e['tp'] or e['inJ'] for e in L) and L[0]['one'] and L[1]['one'] and L[0]['L'] > 40 < L[1]['L'] and (L[0]['b'] == n) != (L[1]['b'] == n) and L[0]['type'] == L[1]['type'] == 'residential':
            e = L[0]; e['lf'] += 1; e['LW'] += 3.3; e['hl'] += 1.65; e['hr'] += 1.65; return 'lanes change without a taper'
def mark(J): i = next(i for i in flat if deg[J['e'][i]['a']] > 3); e = J['e'][i]; p, q = e['P'][0], mid(e, .1); J['mk'].append([0, -1, .1, [[2 * p[0] - q[0], 2 * p[1] - q[1]], q]]); return 'marking across a junction'
def stray(J): K = {J['e'][i]['k'] for i in flat}; k = next(m for m in J['mk'] if m[1] in K and m[0] == 0 and len(m[3]) > 1); k[3] = [[x + 1.2, z + 1.2] for x, z in k[3]]; return 'marking not on its lane|marking off the road'
def join(J): e = J['e'][flat[9]]; e['s0'] += 6; return 'unclean join'
def height(J): e = next(e for e in J['e'] if e['lo'] and e['type'] == 'motorway' and e['L'] > 100); e['y'][len(e['y']) // 2] += .4; return 'grade breaks|too steep|height jumps'
def run(f):
    K = copy.deepcopy(J); want = f(K); p = tempfile.mktemp('.json'); o = tempfile.mktemp('.json'); json.dump(K, open(p, 'w')); subprocess.run([sys.executable, '-B', T + 'roads_check.py', p, '-t', '-o', o], capture_output=True)
    F = json.load(open(o)); os.remove(p); os.remove(o); return f.__name__, any(k in want for k, v in F.items() if v), {k: len(v) for k, v in F.items() if v}
bad = 0
with ThreadPoolExecutor(3) as X:
    for n, ok, F in X.map(run, [f for f in (kink, width, lanes, mark, stray, join, height) if len(sys.argv) < 2 or f.__name__ in sys.argv]): print('caught' if ok else 'MISSED', n, F); bad += not ok
sys.exit(bad)
