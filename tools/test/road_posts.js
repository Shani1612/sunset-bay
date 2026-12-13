(()=>{const X=g.Xs,Z=g.Zs,h=g.hw,C=10.75,seen=new Set(),bad=[];
const inRoad=(x,z)=>{if(x<X[0]-C||x>X[X.length-1]+C||z<Z[0]-C||z>Z[Z.length-1]+C)return false;
  return X.some(v=>Math.abs(x-v)<C-0.05)||Z.some(v=>Math.abs(z-v)<C-0.05);};
for(const c of X)for(let z=Z[0]-12;z<=Z[Z.length-1]+12;z+=3)for(let d=-12;d<=12;d+=3)for(const p of h.postsNear(c+d,z)){const k=p.x.toFixed(2)+','+p.z.toFixed(2);if(seen.has(k))continue;seen.add(k);if(inRoad(p.x,p.z))bad.push([+p.x.toFixed(1),+p.z.toFixed(1),p.r]);}
for(const c of Z)for(let x=X[0]-12;x<=X[X.length-1]+12;x+=3)for(let d=-12;d<=12;d+=3)for(const p of h.postsNear(x,c+d)){const k=p.x.toFixed(2)+','+p.z.toFixed(2);if(seen.has(k))continue;seen.add(k);if(inRoad(p.x,p.z))bad.push([+p.x.toFixed(1),+p.z.toFixed(1),p.r]);}
const byR={};for(const b of bad)byR[b[2]]=(byR[b[2]]||0)+1;return JSON.stringify({checked:seen.size,inRoad:bad.length,byR,ex:bad.filter(b=>![0.95,0.6,0.19].includes(b[2])).slice(0,12)});})()
