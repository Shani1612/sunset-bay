// node tools/tlv/build.mjs [--area core|full]: raw-{area}.json (fetch.mjs, or overpass-turbo's export) into
// city/assets/tlv/*.json.txt (plain JSON; the .txt as the other assets). No packages; Node 18.
// Axes as the game's: x east, z south, y up, metres, from origin.json (Dizengoff Square). Tiles: integer decimetres.
// GovMap (optional): only from the environment variable GOVMAP_TOKEN, only to check 5 addresses, never geometry.
import fs from 'node:fs';import path from 'node:path';
import {DIR,ORIGIN,ATTR,AREAS,STREETS,arg,getBBox,streetCheck} from './common.mjs';
const area=arg('area','core');if(!AREAS[area]){console.error('area: core or full');process.exit(1);}
const RAW=path.join(DIR,'raw-'+area+'.json');
if(!fs.existsSync(RAW)){console.error('אין '+RAW+': הרץ קודם node tools/tlv/fetch.mjs --area '+area);process.exit(1);}
const OUT=process.env.TLV_OUT||path.join(DIR,'..','..','city','assets','tlv');      // (TLV_OUT: azrieli.py builds its part aside)fs.mkdirSync(OUT,{recursive:true});
const raw=JSON.parse(fs.readFileSync(RAW,'utf8'));
const bb=getBBox(area);

// ---- projection
const C=Math.cos(ORIGIN.lat0*Math.PI/180);
const px=lon=>(lon-ORIGIN.lon0)*ORIGIN.mLon*C, pz=lat=>-(lat-ORIGIN.lat0)*ORIGIN.mLat;
const dm=v=>Math.round(v*10);
const N=new Map(),W=new Map(),R=[];
for(const e of raw.elements){
  if(e.type==='node'){const o=N.get(e.id)||{};o.id=e.id;if(e.lat!==undefined){o.x=px(e.lon);o.z=pz(e.lat);}if(e.tags)o.tags=e.tags;N.set(e.id,o);}
  else if(e.type==='way'){const o=W.get(e.id)||{id:e.id};if(e.nodes)o.nodes=e.nodes;if(e.tags)o.tags=e.tags;W.set(e.id,o);}
  else if(e.type==='relation'&&e.tags)R.push(e);
}
const pts=ids=>{const r=[];for(const id of ids||[]){const n=N.get(id);if(n&&n.x!==undefined)r.push([n.x,n.z]);}return r;};
const BOX={x0:px(bb.west),x1:px(bb.east),z0:pz(bb.north),z1:pz(bb.south)};

// ---- geometry helpers
function area2(P){let a=0;for(let i=0,j=P.length-1;i<P.length;j=i++)a+=(P[j][0]*P[i][1]-P[i][0]*P[j][1]);return a/2;}
function dedupe(P){const r=[];for(const p of P){const q=r[r.length-1];if(!q||Math.hypot(p[0]-q[0],p[1]-q[1])>0.05)r.push(p);}
  while(r.length>1&&Math.hypot(r[0][0]-r[r.length-1][0],r[0][1]-r[r.length-1][1])<0.05)r.pop();return r;}
function segD(p,a,b){const dx=b[0]-a[0],dz=b[1]-a[1],l=dx*dx+dz*dz;let t=l?((p[0]-a[0])*dx+(p[1]-a[1])*dz)/l:0;t=Math.max(0,Math.min(1,t));return Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dz);}
function dp(P,eps){if(P.length<3)return P;const keep=new Uint8Array(P.length);keep[0]=keep[P.length-1]=1;const st=[[0,P.length-1]];
  while(st.length){const [a,b]=st.pop();let m=-1,md=eps;for(let i=a+1;i<b;i++){const d=segD(P[i],P[a],P[b]);if(d>md){md=d;m=i;}}if(m>0){keep[m]=1;st.push([a,m],[m,b]);}}
  return P.filter((_,i)=>keep[i]);}
// a closed ring: simplified (split in two so Douglas-Peucker has two ends), deduped; null when degenerate
function ring(P){P=dedupe(P);if(P.length<3)return null;const h=Math.floor(P.length/2);
  const a=dp(P.slice(0,h+1),0.3),b=dp(P.slice(h).concat([P[0]]),0.3);let r=dedupe(a.concat(b.slice(1)));return r.length>=3?r:null;}
// one fixed winding in the game's x,z plane: outer rings positive area2 (x right, z down: counter-clockwise on the
// map's screen, as z is flipped), holes negative
const orient=(P,outer)=>((area2(P)>0)===outer?P:P.slice().reverse());
function inPoly(x,z,P){let c=false;for(let i=0,j=P.length-1;i<P.length;j=i++){const a=P[i],b=P[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c;}return c;}
function centroid(P){let x=0,z=0;for(const p of P){x+=p[0];z+=p[1];}return [x/P.length,z/P.length];}
// a multipolygon's member ways joined into closed rings
function joinRings(ways){
  const segs=ways.map(w=>(w.nodes||[]).slice()).filter(s=>s.length>1),out=[];
  while(segs.length){let cur=segs.shift();let grew=true;
    while(cur[0]!==cur[cur.length-1]&&grew){grew=false;
      for(let i=0;i<segs.length;i++){const s=segs[i];const e=cur[cur.length-1];
        if(s[0]===e){cur=cur.concat(s.slice(1));}else if(s[s.length-1]===e){cur=cur.concat(s.slice().reverse().slice(1));}
        else if(s[s.length-1]===cur[0]){cur=s.concat(cur.slice(1));}else if(s[0]===cur[0]){cur=s.slice().reverse().concat(cur.slice(1));}else continue;
        segs.splice(i,1);grew=true;break;}}
    if(cur[0]===cur[cur.length-1])out.push(cur);}
  return out;}
// a relation's rings: outers, each with the inners inside it
function relPolys(r){
  const ow=[],iw=[];for(const m of r.members||[])if(m.type==='way'&&W.has(m.ref))(m.role==='inner'?iw:ow).push(W.get(m.ref));
  const O=joinRings(ow).map(pts),I=joinRings(iw).map(pts);
  return O.map(o=>({outer:o,holes:I.filter(h=>h.length&&inPoly(h[0][0],h[0][1],o))}));
}
function hash(id){let h=2166136261;const s=String(id);for(let i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619);}return (h>>>0)/4294967296;}
const num=v=>{if(v===undefined||v===null)return NaN;const m=String(v).replace(/,/g,'.').match(/-?\d+(\.\d+)?/);return m?parseFloat(m[0]):NaN;};

// ---- buildings
const stat={buildings:0,height:0,levels:0,dflt:0,parts:0,roofs:0,skipped:0};
// a building's height: its height tag, else its levels (3 m a storey, 1 m for the parapet and a taller ground floor),
// else estimated after all are read (estimate(), below): null here
const FL=3.0;
function heightOf(t,id,areaM2){
  let h=num(t.height);if(isFinite(h)&&h>0){stat.height++;return h;}
  const lv=num(t['building:levels']);
  if(isFinite(lv)&&lv>0){stat.levels++;const rl=num(t['roof:levels']);return lv*FL+(isFinite(rl)?rl:0)*2.6+1.0;}
  stat.dflt++;return null;
}
// no data: the storeys from the building's kind and footprint, Tel Aviv's range (old blocks 3-4, newer 6-9, no towers
// without data), pulled half way to the median of the known low and mid blocks (up to 9 storeys) within 70 m
function storeysGuess(k,a,id){
  const r=hash(id+'s'),j=hash(id+'j');
  const fix={house:2,detached:2,retail:1+Math.round(r),kiosk:1,garage:1,garages:1,shed:1,carport:1,roof:1,ruins:1,construction:2,
    kindergarten:1+Math.round(r),synagogue:2,religious:2,school:2+Math.round(r*2),parking:3+Math.round(r*2),industrial:2,warehouse:2,
    service:1,transformer_tower:1,hospital:6+Math.round(r*3),hotel:6+Math.round(r*3),office:6+Math.round(r*3),commercial:4+Math.round(r*4)}[k];
  if(fix!==undefined)return fix;
  if(a<60)return 1;if(a<120)return 2+Math.round(r);
  if(a<300)return r<0.12?6+Math.round(j*2):3+Math.round(j);            // (the old blocks; now and then a new one)
  if(a<550)return r<0.3?6+Math.round(j*3):3+Math.round(j*1.4);
  if(a<1000)return r<0.6?6+Math.round(j*3):4+Math.round(j);
  return 6+Math.round(j*3);                                              // (big footprints: the newer blocks)
}
function estimate(){
  const G=new Map(),key=(x,z)=>Math.floor(x/70)+'|'+Math.floor(z/70);
  for(const b of B)if(b.h!==null&&b.lv&&b.lv<=9){const k=key(b.c[0],b.c[1]);if(!G.has(k))G.set(k,[]);G.get(k).push(b);}
  let nb=0;
  const SPH={fountain:1.2,monument:3,memorial:2.5,bunker:2.5,bridge:1,water_tower:18,tower:12};   // (no storeys: a height of its own)
  for(const b of B){if(b.h!==null)continue;
    if(SPH[b.kind]!==undefined){b.h=SPH[b.kind];continue;}
    let s=storeysGuess(b.kind,b.a,b.id);
    if(s>=3&&!/^(kindergarten|synagogue|religious|school|parking|retail)$/.test(b.kind)){
      const L=[],i0=Math.floor(b.c[0]/70),j0=Math.floor(b.c[1]/70);
      for(let i=i0-1;i<=i0+1;i++)for(let j=j0-1;j<=j0+1;j++)for(const o of G.get(i+'|'+j)||[])if(Math.hypot(o.c[0]-b.c[0],o.c[1]-b.c[1])<70)L.push(o.lv);
      if(L.length>=3){L.sort((x,y)=>x-y);s=Math.round((s+L[L.length>>1])/2+(hash(b.id+'n')-0.5));nb++;}}
    s=Math.max(1,Math.min(9,s));b.lv=s;b.h=s*FL+(s>=2?1.0:0.6)+(hash(b.id+'h')-0.5)*0.6;}
  stat.near=nb;
}
function baseOf(t){const m=num(t.min_height);if(isFinite(m))return m;const l=num(t['building:min_level']);return isFinite(l)?l*3.2:0;}
const B=[];
function addBld(id,t,outer,holes,part){
  const o=ring(outer);if(!o){stat.skipped++;return;}
  const a=Math.abs(area2(o));if(a<12){stat.skipped++;return;}
  const hs=(holes||[]).map(ring).filter(h=>h&&Math.abs(area2(h))>=1).map(h=>orient(h,false));
  const kind=(t.amenity==='fountain'&&'fountain')||((t.historic==='monument'||t.historic==='memorial')&&t.historic)||t.building||t['building:part']||'yes';
  const b={id,o:orient(o,true),holes:hs,h:heightOf(t,id,a),base:baseOf(t),kind,part:!!part,a};
  {const lv=num(t['building:levels']);if(isFinite(lv)&&lv>0)b.lv=Math.round(lv);}
  if(t['building:colour'])b.colour=t['building:colour'];if(t['roof:shape'])b.roof=t['roof:shape'];
  if(kind==='roof'){b.roofOnly=true;stat.roofs++;}
  b.c=centroid(b.o);B.push(b);
}
// outlines first (ways and multipolygon relations); parts kept apart
const outlines=[],parts=[];
const inRel=new Set();for(const r of R)for(const m of r.members||[])if(m.type==='way')inRel.add(m.ref);
for(const w of W.values()){const t=w.tags;if(!t||!w.nodes||w.nodes[0]!==w.nodes[w.nodes.length-1])continue;
  if(t['building:part'])parts.push({id:'w'+w.id,t,outer:pts(w.nodes),holes:[]});
  else if(t.building)outlines.push({id:'w'+w.id,t,outer:pts(w.nodes),holes:[]});}
for(const r of R){const t=r.tags;if(t.type!=='multipolygon'&&t.type!=='building')continue;
  if(!(t.building||t['building:part']))continue;
  for(const [k,p] of relPolys(r).entries())(t['building:part']?parts:outlines).push({id:'r'+r.id+'_'+k,t,outer:p.outer,holes:p.holes});}
// a building that has parts inside it: its parts instead of its outline (towers then stand as they are)
const PG=new Map(),pk=(x,z)=>Math.floor(x/50)+','+Math.floor(z/50);
for(const p of parts){if(p.outer.length<3)continue;p.c=centroid(p.outer);const k=pk(p.c[0],p.c[1]);(PG.get(k)||PG.set(k,[]).get(k)).push(p);}
for(const o of outlines){if(o.outer.length<3)continue;
  let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(const [x,z] of o.outer){x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,z);z1=Math.max(z1,z);}
  let has=false;
  for(let i=Math.floor(x0/50);i<=Math.floor(x1/50)&&!has;i++)for(let j=Math.floor(z0/50);j<=Math.floor(z1/50)&&!has;j++)
    for(const p of PG.get(i+','+j)||[])if(inPoly(p.c[0],p.c[1],o.outer)){has=true;break;}
  if(!has)addBld(o.id,o.t,o.outer,o.holes,false);}
for(const p of parts){if(p.outer.length>=3){addBld(p.id,p.t,p.outer,p.holes,true);stat.parts++;}}
stat.buildings=B.length;estimate();

// ---- road graph (cars) and the walk layer
const CAR=new Set(['motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','residential','unclassified','living_street','service']);
const WALK=new Set(['footway','pedestrian','cycleway']);
// (real scale, 1 unit = 1 m: lanes 3.25-3.5 m)
const LW_MIN=3.25,LW_MAX=3.5;
const laneW=t=>/^(motorway|trunk)/.test(t)?3.5:/^(primary|secondary)/.test(t)?3.4:3.25;
const isOneway=t=>t.junction==='roundabout'||t.junction==='circular'?'yes':(['yes','1','true'].includes(t.oneway)?'yes':t.oneway==='-1'?'-1':null);
function lanesOf(t,type,ow){
  let f=num(t['lanes:forward']),b=num(t['lanes:backward']);const L=num(t.lanes);
  const per=/^motorway/.test(type)?4:/^(trunk|primary)/.test(type)?2:type.startsWith('secondary')?2:1;
  if(ow){if(!isFinite(f))f=isFinite(L)?L:(type.startsWith('secondary')?2:per);b=0;if(ow==='-1'){b=f;f=0;}}
  else{if(!isFinite(f)&&!isFinite(b)&&isFinite(L)){f=Math.ceil(L/2);b=Math.max(1,L-f);}
    if(!isFinite(f))f=per;if(!isFinite(b))b=per;}
  // main streets (primary/secondary, as Ibn Gabirol and Dizengoff): 4 lanes in all, 2 a carriageway; the motorway
  // (Ayalon) 4-5 a direction
  const nm=t['name:he']||t.name||'';
  if(/^(primary|secondary)$/.test(type)||/^(אבן גבירול|דיזנגוף)$/.test(nm)){if(ow){if(f)f=Math.max(f,2);if(b)b=Math.max(b,2);}else{f=Math.max(f,2);b=Math.max(b,2);}}
  if(/^motorway$/.test(type)){f=Math.min(f,5);b=Math.min(b,5);}
  return [f,b];
}
const carWays=[],walk=[];
for(const w of W.values()){const t=w.tags;if(!t||!t.highway||!w.nodes)continue;
  if(t.highway==='service'&&(t.service==='parking_aisle'||t.service==='driveway'))continue;
  if(CAR.has(t.highway))carWays.push(w);
  else if(WALK.has(t.highway)){const P=pts(w.nodes);if(P.length<2)continue;
    const wd=num(t.width);walk.push({type:t.highway,name:t['name:he']||t.name||undefined,w:isFinite(wd)?wd:(t.highway==='pedestrian'?8:t.highway==='cycleway'?2:2.5),
      area:t.area==='yes'||undefined,p:dp(P,0.3).map(([x,z])=>[dm(x),dm(z)])});}}
const use=new Map();for(const w of carWays)w.nodes.forEach((id,i)=>{use.set(id,(use.get(id)||0)+(i===0||i===w.nodes.length-1?1:1));});
const isSig=id=>{const t=(N.get(id)||{}).tags;return t&&t.highway==='traffic_signals';};
const nodeIdx=new Map(),nodes=[],edges=[];
const nodeOf=id=>{if(nodeIdx.has(id))return nodeIdx.get(id);const n=N.get(id);const i=nodes.length;nodes.push({id,x:n.x,z:n.z,e:[]});nodeIdx.set(id,i);return i;};
for(const w of carWays){const t=w.tags,ids=w.nodes.filter(id=>N.get(id)&&N.get(id).x!==undefined);if(ids.length<2)continue;
  const ow=isOneway(t),[lf,lb]=lanesOf(t,t.highway,ow);
  let s=0;
  for(let i=1;i<ids.length;i++){
    const id=ids[i];if(i<ids.length-1&&!(use.get(id)>=2||isSig(id)))continue;
    const seg=ids.slice(s,i+1),P=pts(seg),a=nodeOf(ids[s]),b=nodeOf(id);
    const wd=num(t.width),e={a,b,type:t.highway,name:t['name:he']||t.name||undefined,lanes:isFinite(num(t.lanes))?num(t.lanes):undefined,
      lf,lb,oneway:ow||undefined,turn:t['turn:lanes']||undefined,maxspeed:t.maxspeed||undefined,bridge:t.bridge&&t.bridge!=='no'?t.bridge:undefined,
      tunnel:t.tunnel&&t.tunnel!=='no'?t.tunnel:undefined,layer:isFinite(num(t.layer))?num(t.layer):undefined,sidewalk:t.sidewalk||undefined,
      width:isFinite(wd)?wd:undefined,lw:laneW(t.highway),ids:seg,wid:w.id,p:P};
    e.w=isFinite(wd)?wd:(lf+lb)*e.lw;e.t=t;
    const k=edges.length;edges.push(e);nodes[a].e.push(k);nodes[b].e.push(k);s=i;}}

// ---- each street's cross-section, as in reality: lanes, a bike lane, parking, the sidewalk, a front garden, a median.
// Taken from the tags, else the street's kind; then fitted to the gap between the building fronts (rays square to the
// centreline every 8 m on both sides). Left and right as the way is drawn (a -> b).
function parkSide(t,sd){
  for(const k of ['parking:'+sd,'parking:both','parking:lane:'+sd,'parking:lane:both','parking:lane']){const v=t[k];if(v===undefined)continue;
    if(/^(no|none|separate|no_parking|no_stopping|fire_lane)$/.test(v))return 0;
    const o=t[k+':orientation']||v;return /diagonal/.test(o)?4.5:/perpendicular/.test(o)?5:/^(on_kerb|shoulder)$/.test(v)?0:2.2;}
  return null;}
function bikeSide(t,sd,ow){
  for(const k of ['cycleway:'+sd,'cycleway:both','cycleway']){let v=t[k];if(v===undefined)continue;
    if(k==='cycleway'&&ow&&sd==='left'&&!/^opposite/.test(v))return [0,0];
    if(k==='cycleway'&&/^opposite/.test(v)&&sd==='right')return [0,0];
    return /lane|share_busway/.test(v)?[1.5,0]:/track/.test(v)?[0,2]:[0,0];}
  return [0,0];}
const SW_DEF={primary:4,secondary:4,tertiary:3.5,residential:3,unclassified:3,living_street:2.5,service:2};   // sidewalks 2-4 m
function walkSide(t,type,sd){
  const base=type.replace('_link','');if(/^(motorway|trunk)/.test(base))return 0;
  const sw=t.sidewalk;if(sw==='no'||sw==='none'||(sw==='left'&&sd==='right')||(sw==='right'&&sd==='left'))return 0.8;
  if(sw==='separate')return 1.2;
  for(const k of ['sidewalk:'+sd+':width','sidewalk:both:width','sidewalk:width']){const v=num(t[k]);if(isFinite(v)&&v>0.5)return Math.max(2,Math.min(4,v));}
  return Math.max(2,(SW_DEF[base]||3)*(type.endsWith('_link')?0.7:1));}
const PARK_DEF=/^(residential|unclassified|tertiary|secondary|living_street)$/;
// building fronts and the main roads, in 16 m cells, for the rays
const GC=16,RG=new Map();
const gAdd=(a,b,tag)=>{for(let i=Math.floor(Math.min(a[0],b[0])/GC);i<=Math.floor(Math.max(a[0],b[0])/GC);i++)for(let j=Math.floor(Math.min(a[1],b[1])/GC);j<=Math.floor(Math.max(a[1],b[1])/GC);j++){
  const q=i+','+j;(RG.get(q)||RG.set(q,[]).get(q)).push([a[0],a[1],b[0],b[1],tag]);}};
for(const b of B){if(b.roofOnly||b.base>2.5||b.part)continue;for(let i=0;i<b.o.length;i++)gAdd(b.o[i],b.o[(i+1)%b.o.length],-1);}
edges.forEach((e,k)=>{if(e.type==='service'||e.tunnel||e.bridge)return;for(let i=1;i<e.p.length;i++)gAdd(e.p[i-1],e.p[i],k);});
// along the ray from (ox,oz) in direction (dx,dz) up to 45 m: the nearest building front, and the parallel roads crossed before it
function ray(ox,oz,dx,dz,ux,uz,self){const cells=new Set();for(let s=0;s<=45;s+=4)cells.add(Math.floor((ox+dx*s)/GC)+','+Math.floor((oz+dz*s)/GC));
  let bd=Infinity,rd=Infinity,rk=-1;
  for(const q of cells)for(const g of RG.get(q)||[]){if(g[4]===self)continue;const ex=g[2]-g[0],ez=g[3]-g[1],det=ex*dz-dx*ez;if(Math.abs(det)<1e-9)continue;
    const ax=g[0]-ox,az=g[1]-oz,s=(ex*az-ax*ez)/det,u=(dx*az-dz*ax)/det;if(s<1||s>45||u<0||u>1)continue;
    if(g[4]<0){if(s<bd)bd=s;}
    else{const el=Math.hypot(ex,ez)||1;if(Math.abs((ex*ux+ez*uz)/el)>0.9&&s<rd){rd=s;rk=g[4];}}}
  return {bd,rd:rd<bd?rd:Infinity,rk:rd<bd?rk:-1};}
const pct=(A,p)=>{const S=A.slice().sort((a,b)=>a-b);return S[Math.min(S.length-1,Math.floor(S.length*p))];};
const prof={fit:0,med:0,shrunk:0,noPark:0,tight:0};
edges.forEach((e,ek)=>{const t=e.t,ty=e.type,base=ty.replace('_link','');
  const n=Math.max(1,e.lf+e.lb);
  const P={l:parkSide(t,'left'),r:parkSide(t,'right')};
  for(const sd of ['l','r'])if(P[sd]===null)P[sd]=PARK_DEF.test(base)&&!ty.endsWith('_link')&&!(base==='living_street'&&sd==='l')?2.2:0;
  const BL=bikeSide(t,'left',e.oneway),BR=bikeSide(t,'right',e.oneway);
  const S={l:walkSide(t,ty,'left'),r:walkSide(t,ty,'right')},C={l:BL[0],r:BR[0]};let ct=(BL[1]?1:0)|(BR[1]?2:0);
  let lw=e.lw;if(e.width)lw=Math.max(LW_MIN,Math.min(LW_MAX,(e.width-P.l-P.r-C.l-C.r)/n));
  // the rays
  const G={l:[],r:[]},M={l:[],r:[]},MK={l:new Map(),r:new Map()};let L=0;const segL=[];
  for(let i=1;i<e.p.length;i++){const l=Math.hypot(e.p[i][0]-e.p[i-1][0],e.p[i][1]-e.p[i-1][1]);segL.push(l);L+=l;}
  if(!e.tunnel&&!e.bridge){const ss=[];if(L<16)ss.push(L/2);else for(let s=6;s<=L-6;s+=8)ss.push(s);
    for(const s of ss){let acc=0,i=0;while(i<segL.length-1&&acc+segL[i]<s)acc+=segL[i++];const a=e.p[i],b=e.p[i+1],f=segL[i]?(s-acc)/segL[i]:0;
      const ux=(b[0]-a[0])/(segL[i]||1),uz=(b[1]-a[1])/(segL[i]||1),ox=a[0]+(b[0]-a[0])*f,oz=a[1]+(b[1]-a[1])*f;
      for(const [sd,sg] of [['r',1],['l',-1]]){const h=ray(ox,oz,-uz*sg,ux*sg,ux,uz,ek);G[sd].push(h.bd);
        if(h.rk>=0){M[sd].push(h.rd);MK[sd].set(h.rk,(MK[sd].get(h.rk)||0)+1);}}}}
  e.prof={lw,P,C,S,ct,gap:{},med:{}};
  for(const sd of ['l','r']){const A=G[sd],hits=A.filter(isFinite);
    e.prof.gap[sd]=A.length&&hits.length>=A.length*0.4?pct(hits,0.3):Infinity;
    if(e.oneway&&A.length&&M[sd].length>=A.length*0.5){let bk=-1,bn=0;for(const [k,c] of MK[sd])if(c>bn){bn=c;bk=k;}
      // (a dual carriageway: the other one-way, the other way, and close)
      const o=edges[bk],dv=q=>{const a=q.p[0],b=q.p[q.p.length-1],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,sg=q.oneway==='-1'?-1:1;return [(b[0]-a[0])/l*sg,(b[1]-a[1])/l*sg];};
      const d1=dv(e),d2=dv(o),d=pct(M[sd],0.5);
      if(o.oneway&&d1[0]*d2[0]+d1[1]*d2[1]<-0.7&&d<40)e.prof.med[sd]={d,k:bk};}}});
// fit: drop a side's parking (lanes stay 3.25 m at least), so that each side's sidewalk (2 m, 1.5 at the tightest) fits
// before the buildings; what is left over: a front garden (residential streets) or a wider sidewalk (main streets)
const half=(p,sd)=>(e=>(e.lf+e.lb||1)*p.lw/2+p.C[sd]+p.P[sd]);
for(const e of edges){const p=e.prof,base=e.type.replace('_link','');p.G={l:0,r:0};p.ML={l:0,r:0};
  for(const sd of ['l','r']){if(p.med[sd]){p.S[sd]=0;continue;}if(!isFinite(p.gap[sd])||!p.S[sd])continue;
    const need=Math.min(p.S[sd],2);let av=p.gap[sd]-half(p,sd)(e);
    if(av<need&&p.P[sd]){p.P[sd]=0;prof.noPark++;av=p.gap[sd]-half(p,sd)(e);}
    if(av<need&&p.lw>LW_MIN){const lw0=p.lw;p.lw=Math.max(LW_MIN,p.lw-(need-av)*2/(e.lf+e.lb||1));prof.shrunk++;av=p.gap[sd]-half(p,sd)(e);if(p.lw>lw0)p.lw=lw0;}
    p.S[sd]=Math.max(Math.min(p.S[sd],av),Math.min(p.S[sd],1.5));if(av<2)prof.tight++;let rest=av-p.S[sd];
    if(rest>0){const main=/^(primary|secondary|tertiary)$/.test(base);
      if(main||rest<1.5){const add=Math.min(rest,Math.max(0,4-p.S[sd]));p.S[sd]+=add;rest-=add;}
      if(rest>=1.5&&rest<=12)p.G[sd]=rest;}
    prof.fit++;}}
// medians: each carriageway fills its half of the gap between the two
for(const e of edges){const p=e.prof;for(const sd of ['l','r']){const m=p.med[sd];if(!m)continue;const o=edges[m.k];
  const myH=half(p,sd)(e),oH=o.prof?(o.lf+o.lb||1)*o.prof.lw/2+Math.max(o.prof.P.l+o.prof.C.l,o.prof.P.r+o.prof.C.r):o.w/2;
  p.ML[sd]=Math.max(0.4,Math.min(20,(m.d-myH-oH)/2));prof.med++;}}
for(const e of edges){const p=e.prof,r1=v=>Math.round(v*10)/10,n=e.lf+e.lb||1;
  e.lw=r1(p.lw);e.w=r1(n*p.lw+p.P.l+p.P.r+p.C.l+p.C.r);
  const set=(k,v)=>{v=r1(v);if(v)e[k]=v;};
  set('pl',p.P.l);set('pr',p.P.r);set('cl',p.C.l);set('cr',p.C.r);if(p.ct)e.ct=p.ct;
  set('sl',p.S.l);set('sr',p.S.r);set('gl',p.G.l);set('gr',p.G.r);set('ml',p.ML.l);set('mr',p.ML.r);
  delete e.prof;delete e.t;}
// traffic lights: a signal within 25 m of a junction (degree 3+) belongs to the nearest one (in Israel it is
// often drawn before the junction)
const sigs=[];
const NG=new Map();nodes.forEach((n,i)=>{if(n.e.length>=3){const k=Math.floor(n.x/25)+','+Math.floor(n.z/25);(NG.get(k)||NG.set(k,[]).get(k)).push(i);}});
for(const n of N.values()){if(!n.tags||n.tags.highway!=='traffic_signals'||n.x===undefined)continue;
  let best=-1,bd=25;const gi=Math.floor(n.x/25),gj=Math.floor(n.z/25);
  for(let i=gi-1;i<=gi+1;i++)for(let j=gj-1;j<=gj+1;j++)for(const k of NG.get(i+','+j)||[]){const d=Math.hypot(nodes[k].x-n.x,nodes[k].z-n.z);if(d<bd){bd=d;best=k;}}
  if(best<0&&nodeIdx.has(n.id))best=nodeIdx.get(n.id);
  sigs.push({x:dm(n.x),z:dm(n.z),j:best});if(best>=0)nodes[best].sig=1;}
// crossings and stop/give-way: their place s (metres) along the edge
const cross=[],signs=[];
const edgeOfNode=new Map();edges.forEach((e,k)=>e.ids.forEach((id,i)=>{if(i>0&&i<e.ids.length-1)edgeOfNode.set(id,k);}));
for(const n of N.values()){const hw=n.tags&&n.tags.highway;if(!(hw==='crossing'||hw==='stop'||hw==='give_way')||n.x===undefined)continue;
  let k=edgeOfNode.get(n.id),s=0;
  if(k===undefined&&nodeIdx.has(n.id)){const nd=nodes[nodeIdx.get(n.id)];k=nd.e[0];if(k!==undefined&&edges[k].b===nodeIdx.get(n.id)){let L=0;const P=edges[k].p;for(let i=1;i<P.length;i++)L+=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]);s=L;}}
  else if(k!==undefined){const e=edges[k];for(let i=1;i<e.ids.length;i++){s+=Math.hypot(e.p[i][0]-e.p[i-1][0],e.p[i][1]-e.p[i-1][1]);if(e.ids[i]===n.id)break;}}
  if(k===undefined)continue;
  // (a crossing's kind: signals, marked or unmarked, from crossing=* and crossing:markings=*)
  const ck=()=>{const t=n.tags,c=t.crossing||'',m=t['crossing:markings']||'';return c==='traffic_signals'?'signals':(c==='unmarked'||m==='no')?'unmarked':'marked';};
  (hw==='crossing'?cross:signs).push({e:k,s:Math.round(s*10)/10,...(hw!=='crossing'?{t:hw}:{k:ck()})});}

// ---- coastline: segments joined into lines
const coastW=[...W.values()].filter(w=>w.tags&&w.tags.natural==='coastline');
for(const r of R)if(r.tags.natural==='coastline')for(const m of r.members||[])if(m.type==='way'&&W.has(m.ref))coastW.push(W.get(m.ref));
const coastLines=(()=>{const segs=coastW.map(w=>(w.nodes||[]).slice()).filter(s=>s.length>1),out=[];
  while(segs.length){let cur=segs.shift(),grew=true;
    while(grew){grew=false;for(let i=0;i<segs.length;i++){const s=segs[i];
      if(s[0]===cur[cur.length-1]){cur=cur.concat(s.slice(1));}else if(s[s.length-1]===cur[0]){cur=s.concat(cur.slice(1));}else continue;segs.splice(i,1);grew=true;break;}}
    out.push(pts(cur));}
  return out.filter(l=>l.length>1);})();
let sx=0,sn=0;for(const l of coastLines)for(const [x,z] of l)if(x>=BOX.x0&&x<=BOX.x1&&z>=BOX.z0&&z<=BOX.z1){sx+=x;sn++;}
const SHORE_X=sn?Math.round(sx/sn*10)/10:null;

// ---- areas: sea/river water, beach, parks
const areas={water:[],beach:[],park:[]};
const kindA=t=>t.natural==='water'||t.waterway==='river'||t.waterway==='riverbank'?'water':t.natural==='beach'?'beach':
  (t.leisure==='park'||t.leisure==='garden'||t.landuse==='grass'||t.landuse==='recreation_ground')?'park':null;
const polyOut=(o,h)=>{const r=ring(o);if(!r)return null;return {o:orient(r,true).map(([x,z])=>[dm(x),dm(z)]),h:(h||[]).map(ring).filter(Boolean).map(x=>orient(x,false).map(([a,b])=>[dm(a),dm(b)]))};};
for(const w of W.values()){const t=w.tags;if(!t||!w.nodes||w.nodes[0]!==w.nodes[w.nodes.length-1])continue;const k=kindA(t);if(!k)continue;
  const p=polyOut(pts(w.nodes));if(p){p.name=t['name:he']||t.name||undefined;areas[k].push(p);}}
for(const r of R){const k=kindA(r.tags);if(!k||r.tags.type!=='multipolygon')continue;
  for(const q of relPolys(r)){const p=polyOut(q.outer,q.holes);if(p){p.name=r.tags['name:he']||r.tags.name||undefined;areas[k].push(p);}}}
const rivers=[...W.values()].filter(w=>w.tags&&w.tags.waterway==='river'&&w.nodes&&w.nodes[0]!==w.nodes[w.nodes.length-1]).map(w=>({name:w.tags['name:he']||w.tags.name||undefined,p:dp(pts(w.nodes),0.5).map(([x,z])=>[dm(x),dm(z)])}));
const rails=[...W.values()].filter(w=>w.tags&&/^(rail|light_rail|subway)$/.test(w.tags.railway||'')).map(w=>({t:w.tags.railway,tunnel:w.tags.tunnel&&w.tags.tunnel!=='no'?1:undefined,layer:isFinite(num(w.tags.layer))?num(w.tags.layer):undefined,p:dp(pts(w.nodes),0.3).map(([x,z])=>[dm(x),dm(z)])})).filter(r=>r.p.length>1);

// ---- trees and points of interest (into the tiles)
const trees=[],pois=[];
for(const n of N.values()){if(!n.tags||n.x===undefined)continue;const t=n.tags;
  if(t.natural==='tree')trees.push([n.x,n.z]);
  else if(t.amenity||t.shop||t.tourism)pois.push({x:n.x,z:n.z,k:t.amenity?'amenity':t.shop?'shop':'tourism',v:t.amenity||t.shop||t.tourism,name:t['name:he']||t.name||undefined});}

// ---- tiles: 250 m (a tile over 400 KB: four of 125 m); a building in the tile of its centre
const TS=250,tiles=new Map(),tk=(i,j)=>i+'_'+j;
const tileOf=(x,z,s)=>[Math.floor(x/s),Math.floor(z/s)];
const T=(i,j)=>tiles.get(tk(i,j))||tiles.set(tk(i,j),{i,j,b:[],trees:[],poi:[]}).get(tk(i,j));
const bOut=b=>{const o={id:b.id,o:b.o.map(([x,z])=>[dm(x),dm(z)]),h:Math.round(b.h*10)/10,base:Math.round(b.base*10)/10,kind:b.kind};
  if(b.holes.length)o.holes=b.holes.map(h=>h.map(([x,z])=>[dm(x),dm(z)]));if(b.colour)o.colour=b.colour;if(b.roof)o.roof=b.roof;if(b.roofOnly)o.roofOnly=1;if(b.part)o.part=1;if(b.lv)o.lv=b.lv;return o;};
for(const b of B){const [i,j]=tileOf(b.c[0],b.c[1],TS);T(i,j).b.push(b);}
for(const p of trees){const [i,j]=tileOf(p[0],p[1],TS);T(i,j).trees.push([dm(p[0]),dm(p[1])]);}
for(const p of pois){const [i,j]=tileOf(p.x,p.z,TS);T(i,j).poi.push({...p,x:dm(p.x),z:dm(p.z)});}
for(const f of fs.readdirSync(OUT))if(/^t_.*\.json\.txt$/.test(f))fs.unlinkSync(path.join(OUT,f));
const tileList=[],sizes={};
function writeTile(name,i,j,s,bl,tr,po){
  const body=JSON.stringify({attribution:ATTR,i,j,size:s,x0:i*s,z0:j*s,buildings:bl.map(bOut),trees:tr,poi:po});
  fs.writeFileSync(path.join(OUT,name+'.json.txt'),body);sizes[name]=body.length;
  let hmax=0,n=bl.length;for(const b of bl)hmax=Math.max(hmax,b.h);
  tileList.push({f:name,i,j,s,n,hmax:Math.round(hmax)});return body.length;}
for(const t of tiles.values()){
  const name='t_'+t.i+'_'+t.j,full=JSON.stringify({buildings:t.b.map(bOut),trees:t.trees,poi:t.poi}).length;
  if(full<=400*1024){writeTile(name,t.i,t.j,TS,t.b,t.trees,t.poi);continue;}
  for(let a=0;a<2;a++)for(let c=0;c<2;c++){const i=t.i*2+a,j=t.j*2+c,x0=i*125,z0=j*125,inn=([x,z])=>x>=x0&&x<x0+125&&z>=z0&&z<z0+125;
    writeTile('t125_'+i+'_'+j,i,j,125,t.b.filter(b=>inn(b.c)),t.trees.filter(p=>inn([p[0]/10,p[1]/10])),t.poi.filter(p=>inn([p.x/10,p.z/10])));}}

// ---- turn restrictions (raw-signs-{area}.json from fetch-signs.mjs, if there): from an edge, at its via node, to
// another. The from edge is the one whose traffic can reach the via node, the to edge one it can leave by. One via a way
// (not a node), or for which a way isn't in the car graph, is left out.
const restr=[];{const RS=path.join(DIR,'raw-signs-'+area+'.json');if(fs.existsSync(RS)){
  const byW=new Map();edges.forEach((e,k)=>{(byW.get(e.wid)||byW.set(e.wid,[]).get(e.wid)).push(k);});
  for(const r of JSON.parse(fs.readFileSync(RS,'utf8')).elements){if(r.type!=='relation'||!r.tags)continue;
    const k=r.tags.restriction||r.tags['restriction:motorcar'];if(!k||(r.tags.except&&/motorcar/.test(r.tags.except)))continue;
    const m=role=>r.members.filter(x=>x.role===role),v=m('via'),f=m('from'),t=m('to');
    if(v.length!==1||v[0].type!=='node'||f.length!==1||t.length!==1||!nodeIdx.has(v[0].ref))continue;const vi=nodeIdx.get(v[0].ref);
    const cand=w=>(byW.get(w)||[]).filter(q=>edges[q].a===vi||edges[q].b===vi);
    const inn=q=>edges[q].b===vi?edges[q].lf>0:edges[q].lb>0,out=q=>edges[q].a===vi?edges[q].lf>0:edges[q].lb>0;
    const F=cand(f[0].ref).filter(inn),T=cand(t[0].ref).filter(out);if(!F.length||!T.length)continue;
    const fe=F[0],te=T.find(q=>q!==fe||F.length===1)??T[0];restr.push({f:fe,t:te,v:vi,k});}}}
// ---- roads.json and index.json
const roads={attribution:ATTR,
  nodes:nodes.map(n=>{const o={x:dm(n.x),z:dm(n.z),e:n.e};if(n.sig)o.sig=1;return o;}),
  edges:edges.map(e=>{const o={...e,p:dp(e.p,0.3).map(([x,z])=>[dm(x),dm(z)])};delete o.ids;delete o.wid;for(const k in o)if(o[k]===undefined)delete o[k];o.w=Math.round(o.w*10)/10;return o;}),
  signals:sigs,crossings:cross,signs,walk,rails,restr};
const rj=JSON.stringify(roads);fs.writeFileSync(path.join(OUT,'roads.json.txt'),rj);sizes.roads=rj.length;
const index={attribution:ATTR,origin:ORIGIN,area,bboxDeg:bb,bbox:{x0:Math.round(BOX.x0),x1:Math.round(BOX.x1),z0:Math.round(BOX.z0),z1:Math.round(BOX.z1)},
  units:'tiles/roads/areas: integer decimetres; x east, z south',tileSize:TS,tiles:tileList,shoreX:SHORE_X,
  coast:coastLines.map(l=>dp(l,0.5).map(([x,z])=>[dm(x),dm(z)])),water:areas.water,beach:areas.beach,park:areas.park,rivers,
  stats:{...stat,nodes:nodes.length,edges:edges.length,signals:sigs.length,crossings:cross.length,walk:walk.length,trees:trees.length,poi:pois.length}};
const ij=JSON.stringify(index);fs.writeFileSync(path.join(OUT,'index.json.txt'),ij);sizes.index=ij.length;

// ---- report
const found=streetCheck(raw,bb);
for(const s of STREETS)console.log((found[s]?'✓ ':'✗ ')+s);
console.log('TLV_SHORE_X =',SHORE_X);
console.log(`בניינים ${stat.buildings} (height ${stat.height}, levels ${stat.levels}, הערכה ${stat.dflt} (לפי שכנים ${stat.near}); חלקים ${stat.parts}, גגות ${stat.roofs}, דולגו ${stat.skipped})`);
console.log(`הגבלות פנייה ${restr.length}`);
console.log(`צמתים ${nodes.length}, קשתות ${edges.length}, רמזורים ${sigs.length}, מעברי חציה ${cross.length}, הליכה ${walk.length}`);
const kb=v=>(v/1024).toFixed(0)+' KB';
console.log('index',kb(sizes.index),'roads',kb(sizes.roads));
console.log('אריחים',tileList.length+':',tileList.map(t=>t.f+' '+kb(sizes[t.f])).join(', '));

// ---- GovMap (optional): only with GOVMAP_TOKEN in the environment; one failed request and it is skipped
if(process.env.GOVMAP_TOKEN){
  const addr=['דיזנגוף 50 תל אביב','רוטשילד 1 תל אביב','אבן גבירול 69 תל אביב','הירקון 100 תל אביב','אלנבי 1 תל אביב'];
  try{
    for(const a of addr){
      const r=await fetch('https://ag.govmap.gov.il/Search/FreeSearch',{method:'POST',headers:{'Content-Type':'application/json',auth_data:process.env.GOVMAP_TOKEN},
        body:JSON.stringify({keyword:a,LstResult:null}),signal:AbortSignal.timeout(20000)});
      if(!r.ok)throw new Error('HTTP '+r.status);
      const j=await r.json(),res=j&&j.data&&j.data.Result&&j.data.Result[0];if(!res||res.X===undefined)throw new Error('no result');
      // (Israel TM grid to lat/lon is out of scope: the distance is reported only when GovMap returns WGS84 too)
      if(res.Lat===undefined){console.log('GovMap:',a,'— אין קואורדינטות WGS84, מדלג');continue;}
      const x=px(res.Lon),z=pz(res.Lat);let bd=1e9;for(const b of B)bd=Math.min(bd,Math.hypot(b.c[0]-x,b.c[1]-z));
      console.log('GovMap:',a,'→',bd.toFixed(1),'מ׳ מהבניין הקרוב');}
  }catch(e){console.log('GovMap: נכשל ('+(e.message||e)+'), מדלג');}
}
