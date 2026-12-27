"""zebra_seen.json.gz out of the readings of two pictures (zebra.py): the newer one says what is painted wherever the street is in plain view in it,
the older one only where a tree or deep shade hides it there (streets were dug up in 2023, with crossings that are gone since).
Run: python tools/tlv/zebra_merge.py NEW.json.gz OLD.json.gz"""
import gzip, json, os, sys
from shapely import STRtree, Point
A, B = (json.load(gzip.open(f)) for f in sys.argv[1:3]); see, hid = STRtree([Point(p) for p in A['see']]), STRtree([Point(p) for p in A['hid']])
def old(p):                                        # (is the place hidden in the newer picture?)
    p = Point(p[:2]); h, s = (len(t.query(p, predicate='dwithin', distance=7)) for t in (hid, see)); return h > s
out = dict(attribution=A['attribution'] + '; where hidden: ' + B['attribution'].split(', ')[-1])
for k in ('seen', 'weak'):
    T = STRtree([Point(q[:2]) for q in A['seen']]); out[k] = A[k] + [q for q in B[k] if old(q) and not len(T.query(Point(q[:2]), predicate='dwithin', distance=5))]
bs, bh = STRtree([Point(p) for p in B['see']]), {tuple(p) for p in B['hid']}
gone = {tuple(p) for p in A['hid'] if len(bs.query(Point(p), predicate='dwithin', distance=1.5))}      # (hidden now, in plain view then: the older picture answers)
out['hid'] = [p for p in A['hid'] if tuple(p) not in gone]; out['see'] = sorted(A['see'] + [list(p) for p in gone])
with gzip.GzipFile(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zebra_seen.json.gz'), 'wb', mtime=0) as f: f.write(json.dumps(out, separators=(',', ':')).encode())
print({k: len(v) for k, v in out.items() if k != 'attribution'}, 'was', {k: len(B[k]) for k in ('seen', 'weak', 'hid', 'see')})
