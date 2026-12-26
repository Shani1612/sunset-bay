"""Who keeps the big arrays: python tools/test/heap_who.py FILE.heapsnapshot (SNAP=FILE of mem_phone.js). Each array's bytes go to the path of names that holds it."""
import json, sys, collections
S = json.load(open(sys.argv[1])); M = S['snapshot']['meta']; N, E, T = S['nodes'], S['edges'], S['strings']; nf, ef = M['node_fields'], M['edge_fields']; w, e = len(nf), len(ef)
nt, et = M['node_types'][0], M['edge_types'][0]; I = {k: nf.index(k) for k in ('type', 'name', 'self_size', 'edge_count')}; J = {k: ef.index(k) for k in ('type', 'name_or_index', 'to_node')}
n = len(N) // w; name = lambda i: T[N[i * w + I['name']]]; size = lambda i: N[i * w + I['self_size']]
par = [-1] * n; pe = [''] * n; adj = [0] * (n + 1)
for i in range(n): adj[i + 1] = adj[i] + N[i * w + I['edge_count']]
q = collections.deque([0]); par[0] = 0
while q:
    i = q.popleft()
    for k in range(adj[i], adj[i + 1]):
        t = et[E[k * e + J['type']]]
        if t == 'weak': continue
        j = E[k * e + J['to_node']] // w
        if par[j] < 0: par[j] = i; x = E[k * e + J['name_or_index']]; pe[j] = T[x] if t in ('context', 'property', 'internal', 'shortcut') else '[]'; q.append(j)
C = collections.Counter(); K = collections.Counter()
for i in range(n):
    if size(i) < 20000 or 'ArrayBuffer' not in name(i) and nt[N[i * w + I['type']]] != 'native': continue
    p = []; j = i
    while j and par[j] >= 0 and len(p) < 40: p.append(pe[j] if pe[j] != '[]' else '#'); j = par[j]
    p = [x for x in p[::-1] if not x.isdigit() and x not in ('context', 'elements', 'properties', 'backing_store', 'buffer')]; k = '.'.join(p[-9:]); C[k] += size(i); K[k] += 1
print('%.1f MB in all' % (sum(C.values()) / 1048576))
for k, v in C.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 40): print('%6.1f %4d  %s' % (v / 1048576, K[k], k[:230]))
