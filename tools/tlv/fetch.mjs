// node tools/tlv/fetch.mjs [--area core|full]: one Overpass query into raw-{area}.json (no packages; Node 18)
// If Overpass can't be reached: the query is saved to query-{area}.txt for overpass-turbo.eu, and nothing else is tried.
import fs from 'node:fs';import path from 'node:path';
import {DIR,AREAS,STREETS,arg,getBBox,bboxFile,query,streetCheck} from './common.mjs';
const area=arg('area','core');if(!AREAS[area]){console.error('area: core or full');process.exit(1);}
const RAW=path.join(DIR,'raw-'+area+'.json'),QF=path.join(DIR,'query-'+area+'.txt');
async function get(b){
  const q=query(b);fs.writeFileSync(QF,q);
  let r;try{r=await fetch('https://overpass-api.de/api/interpreter',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:'data='+encodeURIComponent(q),signal:AbortSignal.timeout(240000)});}
  catch(e){return {err:String(e.cause||e)};}
  if(!r.ok)return {err:'HTTP '+r.status};
  return {raw:await r.json()};
}
function blocked(err){
  console.log('Overpass לא נגיש ('+err+').');
  console.log(`פתח את overpass-turbo.eu, הדבק את tools/tlv/query-${area}.txt, לחץ Run, אחר כך Export > raw OSM data, ושמור בתור tools/tlv/raw-${area}.json`);
  process.exit(2);
}
let b=getBBox(area),res=await get(b);if(res.err)blocked(res.err);
let found=streetCheck(res.raw,b),miss=STREETS.filter(s=>!found[s]);
if(miss.length){
  // widen the side nearest to each missing street by 0.002 degrees, once (the nearest side: the box's own centre's
  // direction, without data on where it is: each side the street can't be seen from)
  console.log('חסרים:',miss.join(', '),'— מרחיב את הגבול ב-0.002 ומנסה שוב');
  b={south:b.south-0.002,west:b.west-0.002,north:b.north+0.002,east:b.east+0.002};
  res=await get(b);if(res.err)blocked(res.err);found=streetCheck(res.raw,b);miss=STREETS.filter(s=>!found[s]);
}
fs.writeFileSync(RAW,JSON.stringify(res.raw));fs.writeFileSync(bboxFile(area),JSON.stringify(b));
for(const s of STREETS)console.log((found[s]?'✓ ':'✗ ')+s);
console.log('raw:',RAW,(fs.statSync(RAW).size/1e6).toFixed(1)+' MB',res.raw.elements.length,'elements');
