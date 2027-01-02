"""Make the published (claude.ai Artifact) page from city/index.html.

    python3 city/build_page.py city/index.html out/index.html

The host wraps the page in its own doctype/head/body, so those are stripped, and it doesn't serve .glb files, so the
page loads each model from assets/<name>.glb.txt (the .glb, packed with gzip -9 or not, as base64: the page tells
which). The page may not fetch the Draco decoder from a CDN either, so the models go without Draco compression:

    npx @gltf-transform/cli copy city/assets/X.glb out/assets/X.glb

(the people, assets/npc and assets/people, have none: base64 as they are), plus the .json.txt, .jpg and .png files
as they are. The people's list (city/assets/npc/npcs.json) is put into the page.
"""
import base64, sys, re, os, json
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8').read()
for pat in (r'<!doctype html>\s*', r'<html[^>]*>\s*', r'<head>\s*', r'<meta charset="utf-8">\s*', r'<meta name="viewport"[^>]*>\s*',
            r'</head>\s*', r'<body>\s*', r'</body>\s*', r'</html>\s*'):
    s, n = re.subn(pat, '', s, count=1, flags=re.I)
    assert n == 1, pat
# the page is Hebrew, right to left
s = s.replace('<title>Sunset Bay</title>', '<title>Sunset Bay</title>\n<meta name="claude:search" content="A browser 3D open-world game in Hebrew, set in a real-scale Tel Aviv: walk, drive cars, ride jet skis, go into shops and the mall, and play with others. Free robbery of shops with guns, and police with wanted stars, in the manner of GTA-like city games. Works on a computer and on a phone.">\n<script>document.documentElement.lang="he";document.documentElement.dir="rtl";</script>', 1)
assert '<title>Sunset Bay</title>' in s[:400]
open(out, 'w', encoding='utf-8').write(s)
print('ok', len(s))

# the page's host doesn't serve .glb files: the models go as base64 text beside
# the page (assets/X.glb.txt), decoded here into the same glTF loader
anchor = "gltfL.setDRACOLoader(draco);"
assert s.count(anchor) == 1
loader = anchor + """
// (the geometry of the big models is packed with Draco: its decoder comes as the page's own text, tools/test/pub_small.py)
draco.setDecoderConfig({type:'js'});draco._loadLibrary=()=>b64File('assets/draco').then(b=>new TextDecoder().decode(b));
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
// (base64 to bytes, half a megabyte at a time, a pause after each: a big model decoded in one go froze the game)
async function b64Bytes(t){if(t[0]==='~'){      // (tools/test/b91.py's denser letters: 13 bits in every two)
    const e=t.indexOf(':'),N=+t.slice(1,e),b=new Uint8Array(N),V=new Uint8Array(128);let v=0;for(let c=33;c<127;c++)if(c!==34&&c!==60&&c!==92)V[c]=v++;
    let o=0,q=0,w=0;for(let i=e+1;i<t.length;i+=2){q=(q<<13)|(V[t.charCodeAt(i)]+V[t.charCodeAt(i+1)]*91);w+=13;while(w>=8&&o<N){w-=8;b[o++]=(q>>w)&255;}q&=(1<<w)-1;if((i-e-1)%1048576===1048574)await new Promise(r=>setTimeout(r,0));}
    return b;}
  const n=t.length,b=new Uint8Array((n>>2)*3-(t.endsWith('==')?2:t.endsWith('=')?1:0)),S=1<<19;let o=0;
  for(let i=0;i<n;i+=S){const c=t.slice(i,i+S);if(Uint8Array.fromBase64){const p=Uint8Array.fromBase64(c);b.set(p,o);o+=p.length;}else{const d=atob(c);for(let k=0;k<d.length;k++)b[o++]=d.charCodeAt(k);}
    if(i+S<n)await new Promise(r=>setTimeout(r,0));}
  return b;}
// (a model packed by tools/test/glb_shuf.py, a 3 in its header: its bytes put back in their order)
function unshuf(B){const h=new Uint8Array(B);if(h[0]!==103||h[4]!==3)return B;h[4]=2;const n=new DataView(B).getUint32(12,true),j=JSON.parse(new TextDecoder().decode(h.subarray(20,20+n))),K={},
  CS={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4},NC={SCALAR:1,VEC2:2,VEC3:3,VEC4:4,MAT2:4,MAT3:9,MAT4:16};
  for(const a of j.accessors)if(a.bufferView!==undefined)K[a.bufferView]=[CS[a.componentType],NC[a.type]];
  j.bufferViews.forEach((v,i)=>{if(!K[i]||v.extensions)return;const [c,w]=K[i],s=v.byteStride||c*w,m=Math.floor(v.byteLength/s);if(m<2)return;const at=28+n+(v.byteOffset||0),x=h.slice(at,at+m*s);
    for(let k=0;k<s;k++)for(let q=0,p=k*m,o=at+k;q<m;q++,p++,o+=s)h[o]=x[p];
    if(w===1&&c>1&&s===c){const d=new DataView(B,at,m*s);let t=0;if(c===2)for(let q=0;q<m;q++){t=t+d.getUint16(q*2,true)&65535;d.setUint16(q*2,t,true);}else for(let q=0;q<m;q++){t=t+d.getUint32(q*4,true)>>>0;d.setUint32(q*4,t,true);}}});
  return B;}
// (the nine cars' light models come together in one file, a line each: the page may hold 512 files)
let carPack=null;   // (a phone's own file: the lighter models)
function carText(k){carPack=carPack||fetch(MOBILE?'assets/car/phone.txt':'assets/car/light.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' cars');return r.text();});
  return carPack.then(t=>{const i=t.indexOf('\\n'+k+' ');if(i<0)throw new Error('car '+k);const e=t.indexOf('\\n',i+1);return t.slice(i+k.length+2,e);});}
function b64File(url){const car=/^assets\\/car\\/([a-z]+)(?:_m)?\\.glb$/.exec(url);return (car?carText(car[1]):fetch(url+'.txt').then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+url);return r.text();})).then(t=>{
  return b64Bytes(t.trim());}).then(b=>{if(b[0]!==31||b[1]!==139)return b.buffer;
  if(typeof DecompressionStream==='undefined')return gunz(b).buffer;return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();}).then(unshuf);}
// (published page) the models come as base64 text: decode them and hand them to the glTF loader
function loadB64(url,onLoad,onProgress,onError){
  manager.itemStart(url);
  const bad=e=>{(onError||console.error)(e);manager.itemError(url);manager.itemEnd(url);};
  b64File(url).then(b=>{
    gltfL.parse(b,'assets/',g=>{onLoad(g);manager.itemEnd(url);},bad);
  }).catch(bad);
}"""
s = s.replace(anchor, loader, 1)
for m in ('streetbits', 'signals', 'beach', 'seafront', 'ride', 'carmel', 'player', 'tlvkit', 'tlvlm', 'tlvlmd', 'dzsq'):
    a = "gltfL.load('assets/%s.glb'," % m
    assert s.count(a) == 1, a
    s = s.replace(a, "loadB64('assets/%s.glb'," % m)
# Tel Aviv's street trees, and the streets' things in their two halves
for a, b in (("gltfL.load('assets/tlvtrees.glb',", "loadB64('assets/tlvtrees.glb',"), ("gltfL.load('assets/'+n+'.glb',", "loadB64('assets/'+n+'.glb',")):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
a = "gltfL.load('assets/car/'+k+(MOBILE?'_m':'')+'.glb',"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64('assets/car/'+k+(MOBILE?'_m':'')+'.glb',")
a = "i.src='assets/car/skins.jpg';"
assert s.count(a) == 1, a
s = s.replace(a, "carText('skins').then(t=>{i.src='data:image/jpeg;base64,'+t;}).catch(e=>console.warn('skins',e));")
a = "'assets/car/dials.png'"
assert s.count(a) == 1, a
s = s.replace(a, "'data:image/png;base64,%s'" % base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(src)), 'assets', 'car', 'dials.png'), 'rb').read()).decode())
# the data files are gzipped (as base64) in the published page: fetch gives them back unpacked
a = "const $=id=>document.getElementById(id);\n"
assert s.count(a) == 1, a
s = s.replace(a, a + '''(()=>{const get=window.fetch.bind(window);window.fetch=(u,o)=>{const p=get(u,o);if(typeof u!=='string'||!/^assets\\/.*(\\.json\\.txt|\\/tiles\\.txt)$/.test(u))return p;
  return p.then(r=>!r.ok?r:r.text().then(t=>{if(!/^(H4sI|~\\d+:)/.test(t))return new Response(t);return b64Bytes(t.trim()).then(b=>
    typeof DecompressionStream==='undefined'?new Response(gunz(b)):new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))));}));};})();
''')
# the graphics' code goes into the page
a = '<script src="graphics/gfx.js"></script>'
assert s.count(a) == 1, a
t = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'graphics', 'gfx.js'), encoding='utf-8').read()
assert '</script' not in t
s = s.replace(a, '<script>\n' + t + '\n</script>')
a = '<script src="beach/beach.js"></script>'
assert s.count(a) == 1, a
t = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'beach', 'beach.js'), encoding='utf-8').read()
assert '</script' not in t
s = s.replace(a, '<script>\n' + t + '\n</script>')
a = '<script src="beach/ride.js"></script>'
assert s.count(a) == 1, a
t = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'beach', 'ride.js'), encoding='utf-8').read()
assert '</script' not in t
s = s.replace(a, '<script>\n' + t + '\n</script>')
a = '<script src="carmel/carmel.js"></script>'
assert s.count(a) == 1, a
t = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'carmel', 'carmel.js'), encoding='utf-8').read()
assert '</script' not in t
s = s.replace(a, '<script>\n' + t + '\n</script>')
# the airport: its code goes into the page, its models and its one picture come as base64 text
a = '<script src="studio_models.js"></script>\n'      # (the models' studio is for the work here only: it reads the plain files)
assert s.count(a) == 1, a
s = s.replace(a, '')
for n in ('airport', 'map', 'stuff', 'studio', 'parking', 'studio_parking'):
    a = '<script src="airport/%s.js"></script>' % n
    assert s.count(a) == 1, a
    t = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'airport', n + '.js'), encoding='utf-8').read()
    assert '</script' not in t
    if n == 'airport':      # (its squares come sixteen in a file, a line each, the low bytes before the high ones: tools/test/pub_small.py)
        i = t.index('async function load(c){'); j = t.index('\n', i); q = """const PK=new Map();
async function load(c){const k=(c.i>>2)+'_'+(c.j>>2);let p=PK.get(k);if(p)PK.delete(k);else p=fetch('assets/airport/p_'+k+'.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.text();});PK.set(k,p);p.catch(()=>PK.delete(k));if(PK.size>6)PK.delete(PK.keys().next().value);
  const t=await p,h='\\n'+c.i+'_'+c.j+' ',i=t.indexOf(h);if(i<0)throw new Error('square '+h);const B=await G.gunzip(await G.b64Bytes(t.slice(i+h.length,t.indexOf('\\n',i+1)))),u=new Uint8Array(B),o=4+new Uint32Array(B,0,1)[0],m=(u.length-o)>>1,x=u.slice(o,o+2*m);
  for(let q=0,w=o;q<m;q++){u[w++]=x[q];u[w++]=x[m+q];}return B;}"""
        assert 'G.gunzip(u)' in t[i:j]; t = t[:i] + q + t[j:]
    if n == 'map':          # (the map's file may come packed denser)
        i = t.index("fetch('assets/airport/map.txt')"); j = t.index('return G.gunzip(u);})', i) + len('return G.gunzip(u);})'); t = t[:i] + "G.dev('b64File')('assets/airport/map')" + t[j:]
    s = s.replace(a, '<script>\n' + t + '\n</script>')
a = "kit:u=>new Promise((a,b)=>gltfA(u,a,b)),pic:u=>Promise.resolve(u),"
assert s.count(a) == 1, a
s = s.replace(a, "b64Bytes,kit:u=>new Promise((a,b)=>loadB64st(u,a,null,b)),pic:u=>fetch(u+'.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.text();}).then(t=>'data:image/png;base64,'+t.trim()),")
# guns, the police and the robberies: their code goes into the page, and the guns come as base64 text too
i = s.index("<script>if(!/[?&]rob=0/"); j = s.index("</script>\n", i); t = ''
for n in re.findall(r'src="rob/(\w+)\.js"', s[i:j]):
    c = open(os.path.join(os.path.dirname(os.path.abspath(src)), 'rob', n + '.js'), encoding='utf-8').read()
    assert '</script' not in c
    if n == 'guns':
        assert c.count("L.load('assets/guns/'") == 1
        c = c.replace("L.load(", "((u,f,p,bad)=>E.dev('b64File')(u).then(b=>L.parse(b,'assets/',f,bad)).catch(bad||console.error))(", 1)
    if n == 'police':      # (the officers' bodies)
        assert c.count("L.load('assets/npc/'") == 1
        c = c.replace("L.load(", "((u,f,p,bad)=>E.dev('b64File')(u).then(b=>L.parse(b,'assets/npc/',f,bad)).catch(bad||console.error))(", 1)
    if n == 'gore':      # (the torn ends)
        assert c.count("L.load('assets/gore/caps.glb',") == 1
        c = c.replace("L.load(", "((u,f,p,bad)=>E.dev('b64File')(u).then(b=>L.parse(b,'assets/gore/',f,bad)).catch(bad||console.error))(", 1)
    t += '<script>if(!/[?&]rob=0/.test(location.search)){' + c + '}\n</script>\n'
s = s[:i] + t + s[j + len("</script>\n"):]
# the cars' and the buses' rigs go into the page
for n in ('car', 'bus'):
    a = '<script src="../%s/%s_rig.js"></script>' % (n, n)
    assert s.count(a) == 1, a
    t = open(os.path.join(os.path.dirname(os.path.abspath(src)), '..', n, n + '_rig.js'), encoding='utf-8').read()
    assert '</script' not in t
    s = s.replace(a, '<script>\n' + t + '\n</script>')
# the buses: every one's two light levels in one file, a line each; the whole ones a file each
i = s.index("function busBytes(n){"); j = s.index("\n", i)
s = s[:i] + """let busPack=null;
function busBytes(n){const full=n.endsWith('_lod0'),get=u=>fetch(u).then(r=>{if(!r.ok)throw new Error('HTTP '+r.status+' '+u);return r.text();});
  if(!full)busPack=busPack||get('assets/bus/light.txt');
  return (full?get('assets/bus/'+n+'.txt'):busPack.then(t=>{const i=t.indexOf('\\n'+n+' ');if(i<0)throw new Error('bus '+n);return t.slice(i+n.length+2,t.indexOf('\\n',i+1));})).then(t=>b64Bytes(t.trim()))
    .then(b=>typeof DecompressionStream==='undefined'?gunz(b).buffer:new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()).then(unshuf);}""" + s[j:]
# the map's squares (some 120 small files): one file, a line each
a = "function tlvTileJ(t){if(t.ap)return Promise.resolve(tlvOrient(t.ap));const get=f=>fetch('assets/tlv/'+f+'.json.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.json();});"
assert s.count(a) == 1
s = s.replace(a, """let tilePack=null;
function tlvTileJ(t){if(t.ap)return Promise.resolve(tlvOrient(t.ap));const get=f=>/^t_/.test(f)?(tilePack=tilePack||fetch('assets/tlv/tiles.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.text();}).catch(e=>{tilePack=null;throw e;})).then(q=>{const i=q.indexOf('\\n'+f+' ');if(i<0)throw new Error(f);return JSON.parse(q.slice(i+f.length+2,q.indexOf('\\n',i+1)));})
    :fetch('assets/tlv/'+f+'.json.txt').then(r=>{if(!r.ok)throw new Error(r.status);return r.json();});""")
left = re.findall(r"gltfL\.load\([^,]*", s)
assert not left, left   # (a model left out here would be missing from the page)
# the street shops (TLVST): base64 too, each fetched when the player comes near, not through the manager
a = "TLVST.L.load(tp.glb,"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st(tp.glb,")
a = "TLVST.L.load(url,"
assert s.count(a) == 1, a
s = s.replace(a, "loadB64st(url,")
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
open(out, 'w', encoding='utf-8').write(s)
print('base64 loaders in;', len(npcs), 'people')
