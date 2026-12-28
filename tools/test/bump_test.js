// People run into (BUMP_LOG.md), an expression for live.js: curl --data-binary @tools/test/bump_test.js localhost:9099/eval
// each speed (walk, run, sprint) from each side: the least distance, how far he was thrown, the greatest step in a frame, the head's greatest
// jump against its own way (shaking), the feet's sliding on the ground, and where he is in the end. window.BT={at:[x,z],a,only:[[mode,face],..]}
(async()=>{const O=window.BT||{},P=O.at||[-651.5,-352],A=O.a===undefined?Math.PI:O.a,pl=g.player,D=s=>g.dev(s),out=[],W=t=>new Promise(r=>setTimeout(r,t));window.requestAnimationFrame=()=>0;
g.freeCam([P[0]-3,D(`groundY(${P[0]},${P[1]})`)+2,P[1]-4],[P[0],D(`groundY(${P[0]},${P[1]})`)+1,P[1]],45,true);
for(const [M,face] of O.only||[0,1,2].flatMap(m=>[0,1,2,3].map(f=>[m,f]))){const mood=['calm','angry','scared'][(M+face)%3],L=O.gap||[2.2,3.4,9][M];
  D(`(()=>{keys.clear();const p=player;p.act=null;p.down=0;p.bp=null;p.kn=null;p.F=null;p.x=${P[0]};p.z=${P[1]};p.y=groundY(p.x,p.z);p.a=p.wa=${A};p.spd=0;p.runT=0;p.slowT=0;p.guardT=-99;p.hp=100;camYaw=${A};for(const q of peds.slice())if(Math.hypot(q.x-p.x,q.z-p.z)<14)removePed(q);
    window.__q=bumpTest(${face},{d:${L},mood:'${mood}',a:${A}});buildGrids();})()`);
  const q=window.__q;if(!q){out.push([M,face,'no ped']);continue;}for(let i=0;i<6;i++)g.tick(1,1/60);
  D(`keys.add('KeyW');${M?"keys.add('ShiftLeft');":''}`);const c0=D('clock');let hit=-1,mn=9,step=0,x0=0,z0=0,last=null,hl=null,hv=null,shake=0,slide=0,fl=null,ph=new Set(),st=0,yb=0,far=0,at='',sa='',B=q.pm&&q.pm.p.rig&&q.pm.p.rig.B;
  for(let f=0;f<660;f++){g.tick(1,1/60);if(f%200===0)await W(1);const kn=!!q.kn,d=Math.hypot(q.x-pl.x,q.z-pl.z);if(!kn)mn=Math.min(mn,d);
    if(hit<0){if(q.bumpT>c0){hit=f;x0=q.x;z0=q.z;st=q.bp?q.bp.st:9;}else{if(f>260)break;continue;}}
    if(f===hit+15)D('keys.clear()');ph.add(q.bp?q.bp.ph:q.kn?q.kn.ph:q.mode);if(last){const j=Math.hypot(q.x-last[0],q.z-last[1]);if(j>step){step=j;sa=((f-hit)/60).toFixed(2);}}last=[q.x,q.z];
    if(f<hit+60)far=Math.max(far,Math.hypot(q.x-x0,q.z-z0));yb=Math.max(yb,Math.abs((q.y===undefined?0:q.y-D(`groundY(${q.x},${q.z},${q.y})`))));
    B=q.pm&&q.pm.p.rig&&q.pm.p.rig.B;if(B){q.pm.p.g.updateMatrixWorld(true);const w=i=>{const e=B[i].matrixWorld.elements;return [e[12],e[13],e[14]];},h=w(5);if(hl){const v=h.map((a,i)=>a-hl[i]);if(hv&&(q.bp||q.kn)){const j=Math.hypot(...v.map((a,i)=>a-hv[i]));if(!(j<=shake)){shake=j;at=((f-hit)/60).toFixed(2)+' '+(q.bp?q.bp.ph:q.kn?q.kn.ph:q.mode);}}hv=v;}hl=h;
      if(q.bp&&!q.kn){const t=[w(13),w(21)];if(fl)for(const k of [0,1])if(t[k][1]<fl.y[k]+0.004&&fl.t[k][1]<fl.y[k]+0.004)slide=Math.max(slide,Math.hypot(t[k][0]-fl.t[k][0],t[k][2]-fl.t[k][2]));const G=D(`groundY(${q.x},${q.z},${q.y})`);fl={t,y:[G+0.035,G+0.035]};}else fl=null;}}
  D('keys.clear()');out.push([['walk','run','sprint'][M],['front','right','back','left'][face],'v '+st.toFixed(1),'min '+mn.toFixed(3),'thrown '+far.toFixed(2),'step '+step.toFixed(3)+' @'+sa,'head '+shake.toFixed(3)+' @'+at,'slide '+slide.toFixed(3),'y '+yb.toFixed(2),[...ph].join('>')].join(' | '));}
return '\n'+out.join('\n');})()
