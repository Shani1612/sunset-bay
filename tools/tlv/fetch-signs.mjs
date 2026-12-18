// node tools/tlv/fetch-signs.mjs [--area core|full]: the turn restrictions (relations type=restriction) and the
// traffic-sign nodes, one small Overpass query into raw-signs-{area}.json, read by build.mjs if it is there.
// The ways and nodes they name come from raw-{area}.json (fetch.mjs). No packages; Node 18.
import fs from 'node:fs';import path from 'node:path';
import {DIR,AREAS,arg,getBBox} from './common.mjs';
const area=arg('area','core');if(!AREAS[area]){console.error('area: core or full');process.exit(1);}
const b=getBBox(area),B=`(${b.south},${b.west},${b.north},${b.east})`;
const q=`[out:json][timeout:120];
(
  relation["type"="restriction"]${B};
  node["traffic_sign"]${B};
  node["highway"~"^(stop|give_way)$"]${B};
);
out body;`;
const OUT=path.join(DIR,'raw-signs-'+area+'.json');
let r;try{r=await fetch('https://overpass-api.de/api/interpreter',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','User-Agent':'game-map-builder/1.0','Accept':'application/json'},body:'data='+encodeURIComponent(q),signal:AbortSignal.timeout(180000)});}
catch(e){console.log('Overpass לא נגיש ('+String(e.cause||e)+')');process.exit(2);}
if(!r.ok){console.log('Overpass: HTTP '+r.status);process.exit(2);}
const raw=await r.json();fs.writeFileSync(OUT,JSON.stringify(raw));
const rel=raw.elements.filter(e=>e.type==='relation'),nod=raw.elements.filter(e=>e.type==='node');
console.log('raw:',OUT,rel.length,'restrictions,',nod.length,'sign nodes');
