// node tools/tlv/fetch-landmarks.mjs: the landmarks' outlines and heights, in the game's metres, into
// tools/tlv/landmarks.json (read by blender/make_tlvlandmarks.py and the game). The ones inside the core area come
// from raw-core.json; Azrieli and the Jaffa clock tower lie outside it and are fetched from Overpass (small boxes).
// Data: © OpenStreetMap contributors (ODbL).
import fs from 'node:fs';import path from 'node:path';import {DIR,ORIGIN} from './common.mjs';
const C=Math.cos(ORIGIN.lat0*Math.PI/180);
const px=lon=>(lon-ORIGIN.lon0)*ORIGIN.mLon*C, pz=lat=>-(lat-ORIGIN.lat0)*ORIGIN.mLat;
const num=v=>{const m=String(v??'').replace(/,/g,'.').match(/-?\d+(\.\d+)?/);return m?parseFloat(m[0]):NaN;};
async function overpass(q){
  for(let k=0;;k++){try{return await overpass1(q);}catch(e){if(k>=5)throw e;console.log('retry',e.message);await new Promise(r=>setTimeout(r,15000*(k+1)));}}}
async function overpass1(q){
  const r=await fetch('https://overpass-api.de/api/interpreter',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','User-Agent':'game-map-builder/1.0'},
    body:'data='+encodeURIComponent(q),signal:AbortSignal.timeout(120000)});
  if(!r.ok)throw new Error('overpass '+r.status);return r.json();}
function ways(json){const N=new Map();for(const e of json.elements)if(e.type==='node')N.set(e.id,e);
  return json.elements.filter(e=>e.type==='way').map(w=>({id:w.id,t:w.tags||{},p:(w.nodes||[]).map(i=>N.get(i)).filter(Boolean).map(n=>[+px(n.lon).toFixed(2),+pz(n.lat).toFixed(2)])}));}
const out={attribution:'© OpenStreetMap contributors (ODbL)',items:{}};
const core=ways(JSON.parse(fs.readFileSync(path.join(DIR,'raw-core.json'),'utf8')));
const byId=new Map(core.map(w=>[w.id,w]));
const pick=w=>({id:'w'+w.id,name:w.t['name:en']||w.t.name||'',h:num(w.t.height),lv:num(w.t['building:levels']),min:num(w.t.min_height),p:w.p,tags:w.t});
// Shalom Meir Tower and its podium (the building parts around it)
out.items.shalom=[pick(byId.get(90837257))];
// Dizengoff Square: the fountain, and the square's ring
out.items.dizengoff=[pick(byId.get(1019049226)),pick(byId.get(1134725841))];
// the promenade (Shlomo Lahat): every way of it in the core area
out.items.promenade=core.filter(w=>/הטיילת ע"ש שלמה להט|Lahat Promenade/.test(w.t.name+' '+(w.t['name:en']||''))).map(pick);
// outside the core area
const az=ways(await overpass('[out:json][timeout:60];(way["building"](32.0730,34.7880,32.0770,34.7945);way["building:part"](32.0730,34.7880,32.0770,34.7945););out body;>;out skel qt;'));
out.items.azrieli=az.filter(w=>/^Azrieli (Mall|Circular|Triangular|Square)$/.test(w.t['name:en']||w.t.name||'')).map(pick);   // (the three towers and the mall)
const jf=ways(await overpass('[out:json][timeout:60];(way["building"](32.0535,34.7550,32.0565,34.7580);way["man_made"](32.0535,34.7550,32.0565,34.7580);way["historic"](32.0535,34.7550,32.0565,34.7580););out body;>;out skel qt;'));
out.items.jaffaclock=jf.filter(w=>/שעון|clock/i.test(JSON.stringify(w.t))).map(pick);
// Dizengoff Center (the mall's relation: its two buildings and the bridges joining them) and the Carmel Market
// (the marketplace's outline and the pedestrian HaCarmel street through it)
const dc=await overpass('[out:json][timeout:90];relation(15311025);way(r);out body;>;out skel qt;');
out.items.dizcenter=ways(dc).map(pick);
const cm=ways(await overpass('[out:json][timeout:90];(way["amenity"="marketplace"](32.0655,34.7660,32.0695,34.7705);way["highway"="pedestrian"]["name"="הכרמל"](32.0655,34.7660,32.0695,34.7705););out body;>;out skel qt;'));
out.items.carmel=cm.map(pick);
for(const [k,v] of Object.entries(out.items))console.log(k,v.length,v.map(x=>`${x.id} ${x.name} h=${x.h} lv=${x.lv} n=${x.p.length}`).join('; '));
fs.writeFileSync(path.join(DIR,'landmarks.json'),JSON.stringify(out,null,1));
