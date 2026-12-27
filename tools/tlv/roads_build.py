"""Step 2 of the road system (ROADS_RULES.md): the surface and the markings of every street as one drawing, from the smooth lines and
profiles of roads_align.py. The asphalt is one shape: the streets' bands, their tapers and the corners' curves together; the pavements, kerbs,
islands and dropped kerbs follow from it, and the markings from each road's line and lanes. Nothing is drawn by hand.
Out: city/assets/tlv/roads.json.txt (lines, profiles, where each road ends before its junctions: s0, s1) and azr.json.txt (the drawing, for
azSurf() in city/index.html).  Run: python (shapely 2.1+, scipy) tools/tlv/roads_build.py [-v]"""
import ast, hashlib, os, pickle, re, sys, types
D_ = os.path.dirname(os.path.abspath(__file__)); SRC_ = open(D_ + '/roads_steps.py').read(); compile(SRC_, 'roads_steps.py', 'exec'); TREE_ = ast.parse(SRC_); sys.path.insert(0, D_)
MK_ = [(1, 'start')] + [(SRC_[:m.start()].count('\n') + 1, m.group(1)) for m in re.finditer(r'^# @step (\w+)', SRC_, re.M)]
NOT_ = {'SRC_', 'TREE_', 'MK_', 'SEC_', 'LN_', 'KEY_', 'NOT_', 'DRV_I', 'at_', 'G_', 'keep_', 'D_', 'p_', 'h_'}
def files_():                                      # (what the steps read)
    o = [D_ + '/' + f for f in ('roads_src.json.gz', 'osm_ref.py', 'osm_ref.json.gz', 'roads_align.py', 'road_rules.py', 'survey.py', 'survey/hashalom.json', 'osm_restr.json', '../../data/tlv_road_overrides.json', 'raw-az-bl.json', 'raw-az-segment.pkl')] + [D_ + '/../../city/assets/tlv/az.json.txt', D_ + '/../../city/assets/tlv/index.json.txt']
    return b''.join(hashlib.md5(open(f, 'rb').read()).digest() for f in o if os.path.exists(f))
SEC_ = [[n for n in TREE_.body if a <= n.lineno < (MK_[i + 1][0] if i + 1 < len(MK_) else 1 << 30)] for i, (a, _) in enumerate(MK_)]
LN_ = SRC_.split('\n'); KEY_ = []; h_ = hashlib.md5(files_())
for i, (a, _) in enumerate(MK_): h_.update('\n'.join(LN_[a - 1:MK_[i + 1][0] - 1 if i + 1 < len(MK_) else None]).encode()); h_.update(open(D_ + '/zebra_seen.json.gz', 'rb').read() + open(D_ + '/paint/islands.json', 'rb').read() + (open(D_ + '/cross_drop.json', 'rb').read() if os.path.exists(D_ + '/cross_drop.json') else b'') if MK_[i][1] == 'cross' else open(D_ + '/paint/hashalom.json', 'rb').read() if MK_[i][1] == 'marks' else b''); KEY_.append(h_.hexdigest())
CF_ = lambda i: D_ + '/raw-cache-%s.pkl' % MK_[i][1]
def light_(n): return isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.Import, ast.ImportFrom)) or isinstance(n, ast.Assign) and isinstance(n.value, ast.Lambda) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, 'id', '') == 'prepare'
def exec_(nodes): exec(compile(ast.Module(nodes, []), D_ + '/roads_steps.py', 'exec'), globals())
def save_(i, v):
    with open(CF_(i) + '.new', 'wb') as f: pickle.dump(KEY_[i], f); pickle.dump(v, f, protocol=5)
    os.replace(CF_(i) + '.new', CF_(i))
def load_():                                       # (the last step whose sources are as they were: the build goes on from there)
    for i in range(len(MK_) - 2, 0, -1):
        if os.path.exists(CF_(i)):
            with open(CF_(i), 'rb') as f:
                if pickle.load(f) == KEY_[i]: return i, pickle.load(f)
    return 0, {}
if __name__ == '__main__':
    exec_(SEC_[0]); at_, G_ = load_(); globals().update(G_); del G_
    for DRV_I in range(1, at_ + 1): exec_([n for n in SEC_[DRV_I] if light_(n)])
    say('from', MK_[at_][1], 'on')
    for DRV_I in range(at_ + 1, len(MK_)):
        exec_(SEC_[DRV_I])
        if DRV_I < len(MK_) - 1:
            keep_ = {k: v for k, v in globals().items() if k not in NOT_ and not k.startswith('__') and not callable(v) and not isinstance(v, (types.ModuleType, ThreadPoolExecutor)) and k not in ('t0',)}
            save_(DRV_I, keep_)
            say('step', MK_[DRV_I][1], 'kept', os.path.getsize(CF_(DRV_I)) >> 20, 'MB')
