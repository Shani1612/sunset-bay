// the market lived in for minutes (an expression, run it on live.js; about 45 s at a time, again and again): the player walks down the street and back, the hour
// goes from morning to night, and every error the game throws in a tick is counted. Expect `err: {}`; `stops`: how often a walker went to a stall
(async()=>{const C=g.dev('CML'),P=g.player,W=window.SOAK||(window.SOAK={t:0,s:20,d:1,err:{},stops:0,was:new Map(),max:0}),t0=performance.now();
 if(!C.at){P.x=-478;P.z=1001;P.y=0.15;g.freeCam([-478,1.75,1001],[-487,1.7,1010],62,false);for(let i=0;i<900&&!C.at;i++){g.tick(1,1/30);await new Promise(r=>setTimeout(r,10));}}
 while(performance.now()-t0<45000){W.s+=W.d*0.12;if(W.s>420||W.s<14)W.d*=-1;const p=C.at(W.s),q=C.at(W.s+W.d*8);P.x=p[0];P.z=p[1];P.y=0.15;g.freeCam([p[0],1.75,p[1]],[q[0],1.7,q[1]],62,false);
  const h=8+(W.t/20)%15;if(Math.floor(W.t*30)%30===0)g.dev(`(()=>{DAYOFF+=(((${h}-gameHour())%24)+24)%24*120;})()`);
  try{g.tick(1,1/30);}catch(e){const k=e.message+' '+(e.stack||'').split('\n')[1].trim().slice(0,90);W.err[k]=(W.err[k]||0)+1;}
  for(const w of C.WK){const m=w.mode;if(m==='still'&&W.was.get(w)!=='still')W.stops++;W.was.set(w,m);}W.max=Math.max(W.max,C.WK.length);W.t+=1/30;if(Math.floor(W.t*30)%90===0){g.step(1,1/60);await new Promise(r=>setTimeout(r,4));}}
 return JSON.stringify({sec:Math.round(W.t),s:Math.round(W.s),walkers:W.max,stops:W.stops,err:W.err});})()
