// The people task's six places, near (1.5 m) and far (20 m). Evaluated in the live page after window.PS={at:'main',h:14.5,wx:'clear'}:
// the nearest person there is found and photographed. Returns what was seen; the picture is window.__ps (near | far, a data URL)
(async()=>{window.requestAnimationFrame=()=>0;const O=window.PS,pl=g.player,D=s=>g.dev(s),W=t=>new Promise(r=>setTimeout(r,t));
  const AT={main:[40,262],crossing:[200,300],promenade:[-650,-340],beach:[-745,-300],market:[-407.4,936.3],side:[-386,745]},P=AT[O.at];
  D(`(()=>{const p=player;p.x=${P[0]};p.z=${P[1]};p.y=groundY(p.x,p.z);p.spd=0;p.act=null;keys.clear();let d=${O.h}-gameHour();d=((d%24)+24)%24;d+=24*(((2-gameDay()-Math.floor((d+gameHour())/24))%7+7)%7);DAYOFF+=d*120;SKY.h=${O.h};WX.mode=WX.st='${O.wx||'clear'}';WX.wet=${O.wx==='rain'?1:0};WX.T=1e9;SKY.dirty=true;})()`);
  g.freeCam([P[0],D(`groundY(${P[0]},${P[1]})`)+1.7,P[1]],[P[0]+5,1.5,P[1]+5],50,true);
  const t0=performance.now();for(let i=0;i<(O.n||260)&&performance.now()-t0<(O.ms||22000);i++){g.tick(2,1/30);if(i%24===0)g.step(1,1/60);await W(10);if(i>90&&!g.warm())break;}
  // (the nearest who stands or walks by themselves; at the crossing, someone on the road or waiting for the light)
  const q=D(`(()=>{const C=${O.at==='crossing'};let b=null,m=1e9;for(const q of peds){if(q.mode==='ride'||q.sit||q.kn||q.own||/seller/.test(q.stRole||''))continue;let d=Math.hypot(q.x-(${P[0]}),q.z-(${P[1]}));if(C){const on=q.path&&q.path[0]&&(q.path[0].wait||q.path[0].fast);if(!on)d+=300;}if(d<m){m=d;b=q;}}window.__who=b;return b;})()`);
  if(!q)return 'nobody';const f=()=>{const y=q.y!==undefined?q.y:D(`groundY(${q.x},${q.z})`);return [q.x,y,q.z,Math.sin(q.a),Math.cos(q.a)];};
  const cv=document.createElement('canvas'),w=420,h=540;cv.width=w*2;cv.height=h;const c=cv.getContext('2d'),R=g.renderer.domElement,put=k=>{const s=Math.min(R.width/w,R.height/h);c.drawImage(R,(R.width-w*s)/2,(R.height-h*s)/2,w*s,h*s,k*w,0,w,h);};
  let p=f();g.freeCam([p[0]+p[3]*1.5+p[4]*.45,p[1]+1.6,p[2]+p[4]*1.5-p[3]*.45],[p[0],p[1]+1.42,p[2]],46,true);for(let i=0;i<10;i++){g.tick(1,1/1000);if(i%3===2)g.step(1,1/1000);await W(40);}
  p=f();g.freeCam([p[0]+p[3]*1.5+p[4]*.45,p[1]+1.6,p[2]+p[4]*1.5-p[3]*.45],[p[0],p[1]+1.42,p[2]],46,true);for(let i=0;i<2;i++)g.step(1,1/1000);put(0);
  const k=[p[0]+p[3]*19+p[4]*6,p[1]+1.9,p[2]+p[4]*19-p[3]*6];g.freeCam(k,[p[0],p[1]+1.1,p[2]],24,true);for(let i=0;i<10;i++){g.tick(1,1/1000);if(i%3===2)g.step(1,1/1000);await W(40);}for(let i=0;i<2;i++)g.step(1,1/1000);put(1);
  const I=g.renderer.info;I.autoReset=false;I.reset();g.step(1,1/1000);const dr=I.render.calls,tr=I.render.triangles;I.autoReset=true;
  window.__ps=cv.toDataURL('image/jpeg',.9);return [O.at,O.h,'draws',dr,'tris',tr,'who',q.look&&q.look.seed,q.mode,'people near',D(`peds.filter(q=>Math.hypot(q.x-(${p[0]}),q.z-(${p[2]}))<30).length`)].join(' ');})()
