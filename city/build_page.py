"""Make the published (claude.ai Artifact) page from city/index.html.

    python3 city/build_page.py city/index.html out/index.html

The host wraps the page in its own doctype/head/body, so those are stripped,
and it doesn't serve .glb files, so the page loads each model from
assets/<name>.glb.txt (the .glb as base64). The page may not fetch the Draco
decoder from a CDN either, so publish models without Draco compression:

    npx @gltf-transform/cli copy city/assets/city.glb out/assets/city.glb
    base64 -w0 out/assets/city.glb > out/assets/city.glb.txt
(city.glb decompressed is over the host's 16 MB a file as base64: weld and quantize it instead,
    npx @gltf-transform/cli copy city/assets/city.glb c.glb && npx @gltf-transform/cli weld c.glb w.glb
    npx @gltf-transform/cli quantize w.glb out/assets/city.glb --quantize-position 14 --quantize-normal 10 --quantize-texcoord 12
which three.js reads without a decoder; the game's dequant() turns it back to floats in its own frame.)
(the same for actors.glb, cars.glb, props.glb, beach.glb, palms.glb, shopkit.glb, player.glb, roads.glb, roads_big.glb, bridge.glb, trucks.glb, farm.glb, river.glb, bridges2.glb, country.glb, trees.glb, police.glb, rail.glb and train.glb, and for city/assets/npc/<id>.glb as
assets/npc/<id>.glb.txt), plus city/assets/tex/*.jpg. The city's people load after the
city, outside the loading bar, and their list (city/assets/npc/npcs.json) is put
into the page, as are the shops' label atlas's index (city/assets/tex/labels.json) and their wall-things atlas's
(city/assets/tex/shopwall.json).
"""
import sys, re, os, json
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
for pat in (r'<!doctype html>\s*', r'<html[^>]*>\s*', r'<head>\s*', r'<meta charset="utf-8">\s*', r'<meta name="viewport"[^>]*>\s*',
            r'</head>\s*', r'<body>\s*', r'</body>\s*', r'</html>\s*'):
    s, n = re.subn(pat, '', s, count=1, flags=re.I)
    assert n == 1, pat
# the page is Hebrew, right to left
s = s.replace('<title>Sunset Bay</title>', '<title>Sunset Bay</title>\n<script>document.documentElement.lang="he";document.documentElement.dir="rtl";</script>', 1)
assert '<title>Sunset Bay</title>' in s[:400]
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))

# the page's host doesn't serve .glb files: the models go as base64 text beside
# the page (assets/X.glb.txt), decoded here into the same glTF loader
anchor = "gltfL.setDRACOLoader(draco);"
assert s.count(anchor) == 1
loader = anchor + """
// (published page) the models come as base64 text: decode them and hand them to the glTF loader
function loadB64(url,onLoad,onProgress,onError){
  if(tlvSkip(url,onLoad,onError))return;
  manager.itemStart(url);
  const bad=e=>{(onError||console.error)(e);manager.itemError(url);manager.itemEnd(url);};
  fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();}).then(t=>{
    const bin=atob(t.trim()),b=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)b[i]=bin.charCodeAt(i);
    gltfL.parse(b.buffer,'assets/',g=>{onLoad(g);manager.itemEnd(url);},bad);
  }).catch(bad);
}"""
s = s.replace(anchor, loader, 1)
for m in ('city', 'actors', 'cars', 'props', 'beach', 'palms', 'shopkit', 'player', 'roads', 'roads_big', 'roadside', 'roadside_big', 'airport', 'airport_big', 'airport_gse', 'planes', 'planes2', 'bridge', 'trucks', 'farm', 'river', 'bridges2', 'country', 'town', 'trees', 'police', 'rail', 'train', 'tlvkit', 'tlvlm', 'tlvlmd', 'bus', 'dizengoff', 'dz_shops3'):
    a = "gltfL.load('assets/%s.glb'," % m
    assert s.count(a) == 1, a
    s = s.replace(a, "loadB64('assets/%s.glb'," % m)
# Tel Aviv's street trees, and the streets' things in their two halves
for a, b in (("gltfL.load('assets/tlvtrees.glb',", "loadB64('assets/tlvtrees.glb',"), ("gltfL.load('assets/'+n+'.glb',", "loadB64('assets/'+n+'.glb',")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
left = re.findall(r"gltfL\.load\([^,]*", s)
assert not left, left   # (a model left out here would be missing from the page)
# the street shops (TLVST): base64 too, each fetched when the player comes near, not through the manager
a = "TLVST.L.load(S.o.glb,"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st(S.o.glb,")
a = "TLVST.L.load('assets/tills.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st('assets/tills.glb',")
a = "TLVST.L.load('assets/doors.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st('assets/doors.glb',")
anchor = "const TLVST={"
assert s.count(anchor) == 1
s = s.replace(anchor, """function loadB64st(url,onLoad,onProgress,onError){
  const bad=onError||console.error;
  fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();}).then(t=>{
    const bin=atob(t.trim()),b=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)b[i]=bin.charCodeAt(i);
    TLVST.L.parse(b.buffer,'assets/st/',onLoad,bad);
  }).catch(bad);
}
""" + anchor, 1)
# the people: base64 too, but not through the loading manager (they come after the city is built)
anchor = "const npcL=new THREE.GLTFLoader();"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """
function loadB64npc(url,onLoad,onProgress,onError){
  const bad=onError||console.error;
  fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();}).then(t=>{
    const bin=atob(t.trim()),b=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)b[i]=bin.charCodeAt(i);
    npcL.parse(b.buffer,'assets/npc/',onLoad,bad);
  }).catch(bad);
}""", 1)
a = "npcL.load('assets/npc/'+id+'.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64npc('assets/npc/'+id+'.glb',")
a = "new THREE.FileLoader().load('assets/npc/npcs.json',t=>{try{loadNPCs(JSON.parse(t));}catch(e){console.warn('people',e);}},undefined,e=>console.warn('people',e));"
assert s.count(a) == 1, a
npcs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(src)), 'assets', 'npc', 'npcs.json')))
s = s.replace(a, "loadNPCs(%s);" % json.dumps(npcs, separators=(',', ':')))
# the modular people's skeletons and parts: base64 text
b0 = "const ppBuf=url=>fetch(url).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.arrayBuffer();});"
assert s.count(b0) == 1
s = s.replace(b0, "const ppBuf=url=>fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();}).then(t=>{const n=atob(t.trim()),b=new Uint8Array(n.length);for(let i=0;i<n.length;i++)b[i]=n.charCodeAt(i);return b.buffer;});")
# the label atlas's index: into the page
a = "new THREE.FileLoader(manager).load('assets/tex/labels.json',t=>{try{LABELS=JSON.parse(t);}catch(e){console.warn('labels',e);}},undefined,e=>console.warn('labels',e));"
assert s.count(a) == 1, a
labels = json.load(open(os.path.join(os.path.dirname(os.path.abspath(src)), 'assets', 'tex', 'labels.json')))
s = s.replace(a, "LABELS=%s;" % json.dumps(labels, separators=(',', ':'), ensure_ascii=False))
# the shops' wall-things atlas's index: into the page
a = "new THREE.FileLoader(manager).load('assets/tex/shopwall.json',t=>{try{SHOPWALL=JSON.parse(t);}catch(e){console.warn('shopwall',e);}},undefined,e=>console.warn('shopwall',e));"
assert s.count(a) == 1, a
shopwall = json.load(open(os.path.join(os.path.dirname(os.path.abspath(src)), 'assets', 'tex', 'shopwall.json')))
s = s.replace(a, "SHOPWALL=%s;" % json.dumps(shopwall, separators=(',', ':')))
open(out, 'w', encoding='utf-8').write(s)
print('base64 loaders in;', len(npcs), 'people')
