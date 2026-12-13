// (v58b) the shops' sizes: room depth, the gondolas' height, the narrowest aisle between gondola runs and to the side
// shelves (from the footprints), the time to furnish a supermarket
(()=>{const g=window.__city,pl=g.player,S=g.SHOP_UNITS.filter(u=>!u.plaza),out={D:[],gondH:null,minAisle:9,aisles:[],ms:[]};g.tick(3,1/30);
  
  for(let k=0;k<10;k++){const U0=k<4?S.filter(u=>u.super)[k*7%40]:S[(k*131+7)%S.length];pl.x=U0.cx;pl.z=U0.cz;const t0=performance.now();g.updateShops(0,true);out.ms.push(Math.round(performance.now()-t0));g.tick(1,1/30);
    for(const U of g.SHOP_ACTIVE){if(!U.lay||U.sz)continue;U.sz=1;out.D.push(+(U.back-U.T).toFixed(1));
      const gs=U.lay.items.filter(i=>i.n==='Gondola');if(!gs.length)continue;
      const xs=[...new Set(gs.map(i=>+i.fp[0].toFixed(2)))].sort((a,b)=>a-b),fps=U.lay.items.filter(i=>i.fp);
      // across the room at each gondola run's middle: the free gaps between footprints
      // (the keeper's place behind a counter is no aisle: from the counter on, the walk across starts)
      const zm=gs[Math.floor(gs.length/2)].rd,hits=fps.filter(i=>i.fp[2]<zm&&i.fp[3]>zm).map(i=>[i.fp[0],i.fp[1],i.n]).sort((a,b)=>a[0]-b[0]);
      let mn=9,w='';for(let i=1;i<hits.length;i++){const gp=hits[i][0]-hits[i-1][1];if(gp>0.05&&gp<mn){mn=gp;w=hits[i-1][2]+'|'+hits[i][2];}}out.w=(out.w||[]).concat([w]);
      out.aisles.push([U.name,U.super?1:0,+mn.toFixed(2)]);out.minAisle=Math.min(out.minAisle,mn);}}
  out.minAisle=+out.minAisle.toFixed(2);return out;})()
