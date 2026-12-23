"""Make the published (claude.ai Artifact) page from city/index.html.

    python3 city/build_page.py city/index.html out/index.html

The host wraps the page in its own doctype/head/body, so those are stripped,
and it doesn't serve .glb files, so the page loads each model from
assets/<name>.glb.txt (the .glb, packed with gzip -9 or not, as base64: the page tells which). The page may not fetch the Draco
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
// (published page) a file as base64 text, most of them packed with gzip: its bytes. Browsers without DecompressionStream
// (before Safari 16.4) unpack it with gunz
function gunz(s){let p=10,f=s[3],B=0,n=0,o=0;if(f&4)p+=2+s[p]+(s[p+1]<<8);if(f&8)while(s[p++]);if(f&16)while(s[p++]);if(f&2)p+=2;
  const L=s.length,out=new Uint8Array((s[L-4]|s[L-3]<<8|s[L-2]<<16|s[L-1]<<24)>>>0),bits=k=>{while(n<k){B|=s[p++]<<n;n+=8;}const v=B&((1<<k)-1);B>>>=k;n-=k;return v;},
    tab=l=>{const c=new Uint16Array(16),o=new Uint16Array(16),y=new Uint16Array(l.length);for(const x of l)c[x]++;c[0]=0;for(let i=1;i<16;i++)o[i]=o[i-1]+c[i-1];l.forEach((x,i)=>{if(x)y[o[x]++]=i;});return {c,y};},
    sym=t=>{let c=0,f=0,i=0;for(let l=1;l<16;l++){c|=bits(1);const k=t.c[l];if(c-k<f)return t.y[i+c-f];i+=k;f=(f+k)<<1;c<<=1;}throw new Error('gzip');},
    LB=[3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258],LX=[0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0],
    DB=[1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577],DX=[0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13];
  for(let end=0;!end;){end=bits(1);const k=bits(2);if(k===0){B=0;n=0;const l=s[p]|s[p+1]<<8;p+=4;out.set(s.subarray(p,p+l),o);p+=l;o+=l;continue;}
    let lt,dt;if(k===1){const l=[];for(let i=0;i<288;i++)l.push(i<144?8:i<256?9:i<280?7:8);lt=tab(l);dt=tab(new Array(30).fill(5));}
    else{const a=bits(5)+257,b=bits(5)+1,c=bits(4)+4,q=new Array(19).fill(0),O=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15];for(let i=0;i<c;i++)q[O[i]]=bits(3);const t=tab(q),l=[];
      while(l.length<a+b){const y=sym(t);if(y<16)l.push(y);else{const v=y===16?l[l.length-1]:0;for(let r=y===16?3+bits(2):y===17?3+bits(3):11+bits(7);r--;)l.push(v);}}lt=tab(l.slice(0,a));dt=tab(l.slice(a));}
    for(;;){const y=sym(lt);if(y<256)out[o++]=y;else if(y===256)break;else{let l=LB[y-257]+bits(LX[y-257]);const d=sym(dt),e=DB[d]+bits(DX[d]);while(l--){out[o]=out[o-e];o++;}}}}
  return out;}
function b64File(url){return fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();}).then(t=>{
  const bin=atob(t.trim()),b=new Uint8Array(bin.length);for(let i=0;i<bin.length;i++)b[i]=bin.charCodeAt(i);if(b[0]!==31||b[1]!==139)return b.buffer;
  if(typeof DecompressionStream==='undefined')return gunz(b).buffer;return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();});}
// (published page) the models come as base64 text: decode them and hand them to the glTF loader
function loadB64(url,onLoad,onProgress,onError){
  if(tlvSkip(url,onLoad,onError))return;
  manager.itemStart(url);
  const bad=e=>{(onError||console.error)(e);manager.itemError(url);manager.itemEnd(url);};
  b64File(url).then(b=>{
    gltfL.parse(b,'assets/',g=>{onLoad(g);manager.itemEnd(url);},bad);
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
a = "TLVST.L.load(tp.glb,"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st(tp.glb,")
a = "TLVST.L.load('assets/tills.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st('assets/tills.glb',")
a = "TLVST.L.load('assets/doors.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st('assets/doors.glb',")
a = "TLVST.L.load('assets/cat.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st('assets/cat.glb',")
anchor = "const TLVST={"
assert s.count(anchor) == 1
s = s.replace(anchor, """function loadB64st(url,onLoad,onProgress,onError){
  const bad=onError||console.error;
  b64File(url).then(b=>{
    TLVST.L.parse(b,'assets/st/',onLoad,bad);
  }).catch(bad);
}
""" + anchor, 1)
# the people: base64 too, but not through the loading manager (they come after the city is built)
anchor = "const npcL=new THREE.GLTFLoader();"
assert s.count(anchor) == 1
s = s.replace(anchor, anchor + """
function loadB64npc(url,onLoad,onProgress,onError){
  const bad=onError||console.error;
  b64File(url).then(b=>{
    npcL.parse(b,'assets/npc/',onLoad,bad);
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
s = s.replace(b0, "const ppBuf=b64File;")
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
