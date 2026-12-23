// shared: areas, the query, origin and the streets that must be inside
import fs from 'node:fs';import path from 'node:path';import {fileURLToPath} from 'node:url';
export const DIR=path.dirname(fileURLToPath(import.meta.url));
export const ORIGIN=JSON.parse(fs.readFileSync(path.join(DIR,'origin.json'),'utf8'));
export const ATTR='מפה: © OpenStreetMap contributors (ODbL)';
export const AREAS={core:{south:32.0630,west:34.7620,north:32.0910,east:34.7880},full:{south:32.0400,west:34.7400,north:32.1050,east:34.8050},
  az:{south:32.0660,west:34.7840,north:32.0830,east:34.8000}};
export const STREETS=['הירקון','בן יהודה','דיזנגוף','אבן גבירול','אלנבי','רוטשילד','ארלוזורוב','גורדון','פרישמן','בוגרשוב'];
export function arg(n,d){const i=process.argv.indexOf('--'+n);return i>0?process.argv[i+1]:d;}
export function bboxFile(area){return path.join(DIR,'bbox-'+area+'.json');}
export function getBBox(area){const f=bboxFile(area);return fs.existsSync(f)?JSON.parse(fs.readFileSync(f,'utf8')):{...AREAS[area]};}
export function query(b){
  const B=`(${b.south},${b.west},${b.north},${b.east})`;
  const hw='motorway|motorway_link|trunk|trunk_link|primary|primary_link|secondary|secondary_link|tertiary|tertiary_link|residential|unclassified|living_street|pedestrian|footway|cycleway';
  return `[out:json][timeout:180];
(
  way["building"]${B};
  relation["building"]${B};
  way["building:part"]${B};
  relation["building:part"]${B};
  way["highway"~"^(${hw})$"]${B};
  way["highway"="service"]["service"!~"^(parking_aisle|driveway)$"]${B};
  node["highway"~"^(traffic_signals|crossing|stop|give_way)$"]${B};
  node["natural"="tree"]${B};
  node["amenity"]${B};
  node["shop"]${B};
  node["tourism"]${B};
  way["railway"~"^(rail|light_rail|subway)$"]${B};
  way["natural"~"^(coastline|water|beach)$"]${B};
  relation["natural"~"^(coastline|water|beach)$"]${B};
  way["waterway"="river"]${B};
  relation["waterway"="river"]${B};
  way["leisure"~"^(park|garden)$"]${B};
  relation["leisure"~"^(park|garden)$"]${B};
  way["landuse"~"^(grass|recreation_ground)$"]${B};
  relation["landuse"~"^(grass|recreation_ground)$"]${B};
);
out body;
>;
out skel qt;
`;}
// which of the ten streets have a highway way inside the box; for a missing one, the box side nearest to it
export function streetCheck(raw,b){
  const N=new Map();for(const e of raw.elements)if(e.type==='node')N.set(e.id,e);
  const found={};for(const s of STREETS)found[s]=null;
  for(const e of raw.elements){if(e.type!=='way'||!e.tags||!e.tags.highway)continue;
    const nm=e.tags['name:he']||e.tags.name||'';
    for(const s of STREETS)if(nm===s||nm.startsWith(s+' ')||nm.endsWith(' '+s)||nm.includes(s)){
      if(!found[s])found[s]=[];for(const id of e.nodes||[]){const n=N.get(id);if(n&&n.lat!==undefined)found[s].push(n);}}}
  return found;
}
