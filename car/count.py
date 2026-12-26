"""The heaviest parts: python car/count.py [system]"""
import pickle, glob, sys, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache'); L = []
for f in glob.glob(H + '/*.pkl'):
    if 'panels' in f or (len(sys.argv) > 1 and sys.argv[1] not in f): continue
    for d in pickle.load(open(f, 'rb')): L.append((sum(len(g[1][2]) for g in d['geo']), d['name']))
print(sum(l[0] for l in L), *['%6d %s' % l for l in sorted(L)[::-1][:28]], sep='\n')
