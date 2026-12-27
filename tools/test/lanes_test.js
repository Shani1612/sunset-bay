/* Do the cars keep to the arrows and out of the bus lanes, in the open game (live.js), an expression: round five junctions, 12 s each.
   Back: a car's looks taken; private cars in a bus lane (none but turning right in its last stretch); turns their lane's arrow does not allow;
   changes of lane; cars off the asphalt (tlvRoadAt), by the street. */
(async()=>g.dev(`(async()=>{const O={n:0,bus:0,wrong:0,turns:0,by:{},changes:0,off:0,pub:0,bad:[],offs:[]},W=()=>new Promise(r=>setTimeout(r,0)),last=new Map(),PL=${JSON.stringify(globalThis.PLACES||[[330,48],[395,-1000],[1500,560],[620,-1330],[430,760]])};
for(const [x,z] of PL){FREECAM=null;player.x=x;player.z=z;player.down=0;for(let i=0;i<20;i++)update(.05);await W();last.clear();
  for(let i=0;i<240;i++){update(.05);if(i%30===0)await W();
    for(const c of TLVT.cars){const T=c.td;if(c.hidden||c.mode!=='ai'||!T||!T.e||T.e.lo)continue;const L=last.get(c),t=!!T.turn;
      if(i%10===0){O.n++;const k=Math.round(tlvK(T,T.s)),m=tlvBusM(T.e,T.dir);
        if(!t&&m>>k&1){if(tlvPub(c))O.pub++;else if(!T.e.inJ&&T.len-T.s>45){O.bus++;if(O.bad.length<8)O.bad.push(['bus lane',c.kind,T.e.k,k,m,Math.round(T.s),Math.round(T.len),T.ke]);}}
        const r=tlvRoadAt(c.x,c.z,0.4);if(!t&&!r&&!azOn(c.x,c.z)){O.off++;if(O.offs.length<10)O.offs.push([c.kind,Math.round(c.x),Math.round(c.z),T.e.k,t?1:0]);}}
      if(L&&L.t!==t&&t&&!T.e.inJ&&!isBus(c.kind)){O.turns++;const X=(T.dir>0?T.e.xf:T.e.xb)||[],k=T.ke===undefined?T.k:T.ke;const to=T.goal?T.goal[0].k:T.next&&T.next.e.k;if(X.length){const j=X.findIndex((v,q)=>q%2===0&&v===to);if(j>=0&&!(X[j+1]>>k&1)){O.wrong++;if(O.bad.length<8)O.bad.push(['arrow',c.kind,T.e.k,k,to,X]);}else O.by[j<0?'no arrow':'by arrow']=(O.by[j<0?'no arrow':'by arrow']||0)+1;}}
      if(T.chg&&(!L||!L.c||L.e!==T.e))O.changes++;last.set(c,{t,c:T.chg,e:T.e});}}}
return O})()`))()
