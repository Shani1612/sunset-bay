"""Make the page of the map alone (?map=1 of the game) beside a built game (build_page.py):

    python3 city/build_map.py PUB PUBMAP FILES.json

FILES.json: what the page asked for, by tools/test/map_page.js. Every tile of the city goes too, for all the map shows,
in one file (assets/tiles.json.txt), which the page's fetch reads them from.
"""
import json, os, sys, glob, shutil
pub, out, lst = sys.argv[1:4]
want = set()
for f in json.load(open(lst)):
    f = f.removeprefix('city/')
    if f.startswith('assets/'):
        want.add(f + '.txt' if f.endswith('.glb') else f)
want = {f for f in want if not f.startswith('assets/tlv/t_')}
tiles = {os.path.basename(p)[:-9]: json.load(open(p)) for p in sorted(glob.glob(pub + '/assets/tlv/t_*.json.txt'))}
want |= {'assets/tlv/azt.json.txt', 'assets/tlv/towers.json.txt', 'assets/tlv/sky.json.txt', 'assets/towers.glb.txt'}
want.discard('assets/ctrware.glb.txt')
os.makedirs(out + '/assets', exist_ok=True)
json.dump(tiles, open(out + '/assets/tiles.json.txt', 'w'), separators=(',', ':'), ensure_ascii=False)
n = 0
for f in sorted(want):
    a, b = os.path.join(pub, f), os.path.join(out, f)
    if not os.path.exists(a):
        print('missing', f); continue
    os.makedirs(os.path.dirname(b), exist_ok=True)
    if os.path.exists(b): os.remove(b)
    shutil.copyfile(a, b); n += os.path.getsize(b)
s = open(pub + '/index.html', encoding='utf-8').read()
a = '<title>Sunset Bay</title>'
assert a in s
s = s.replace(a, r"""<title>מפת תל אביב</title>
<script>window.SB_MAP=1;
{const F=window.fetch.bind(window),T=F('assets/tiles.json.txt').then(r=>r.json());   // (the city's tiles, all in one file)
  window.fetch=(u,o)=>{const m=/^assets\/tlv\/(t_[^/]+)\.json\.txt$/.exec(u);return m?T.then(t=>({ok:!!t[m[1]],status:t[m[1]]?200:404,json:async()=>t[m[1]]})):F(u,o);};}</script>
<meta name="claude:search" content="A 3D map of central Tel Aviv seen from above: drag, tilt and zoom over the streets, buildings, beach, Dizengoff Square and the Ayalon, with buttons to known places. City map, bird's-eye view, like a 3D atlas.">""", 1)
open(out + '/index.html', 'w', encoding='utf-8').write(s)
print(len(want) + 2, 'files', round(n / 1e6), 'MB')
