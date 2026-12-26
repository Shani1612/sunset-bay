/* How the traffic turns, in the open game (live.js), an expression: every frame of 40 s, each driving car's change of heading, its wheels' and how far it strays
   from its lane. Back: the most yaw a second, the sudden ones (over 1.6 rad/s, the U-turns apart), the most stray, turns seen, cars that stand. */
(async()=>{const T=g.prof.TLVT,wrap=a=>Math.atan2(Math.sin(a),Math.cos(a)),pl=g.player,O={frames:0,turns:0,maxYaw:0,jumps:0,maxStray:0,stray2:0,steerStep:0,maxSteer:0,n:0,bad:[]},M=new Map(),dt=1/30,W=()=>new Promise(r=>setTimeout(r,0));
pl.x=330;pl.z=48;pl.y=.2;g.freeCam([330,3,48],[335,2,48],50,true);for(let i=0;i<40;i++){g.tick(2,dt);if(i%8===0)await W();}
const t0=performance.now();let av=0;
for(let i=0;i<1200&&performance.now()-t0<55000;i++){g.tick(1,dt);O.frames++;if(i%20===0){await W();M.clear();}
  for(const c of T.cars){if(c.hidden||c.mode!=='ai'||!c.td.e||Math.hypot(c.x-330,c.z-48)>240){M.delete(c);continue;}const m=M.get(c),D=c.td;
    if(m&&m.e&&Math.hypot(c.x-m.x,c.z-m.z)<4){const y=Math.abs(wrap(c.a-m.a))/dt,u=D.next&&D.next.e===D.e;O.n++;av+=c.v;if(!u){O.maxYaw=Math.max(O.maxYaw,y);if(y>1.6){O.jumps++;if(O.bad.length<6)O.bad.push([c.kind,+c.x.toFixed(1),+c.z.toFixed(1),+y.toFixed(2),+c.v.toFixed(1),!!D.turn,+m.s.toFixed(2),+c.steer.toFixed(2),D.turn?+D.turn.v.toFixed(1):0]);}}
      O.steerStep=Math.max(O.steerStep,Math.abs(c.steer-m.s)/dt);O.maxSteer=Math.max(O.maxSteer,Math.abs(c.steer));
      if(D.turn&&!m.t&&Math.abs(D.turn.da)>.8)O.turns++;const p=D.turn?null:g.prof.tlvPos(D.e,D.dir,D.k,D.s);if(p&&!u){const d=Math.hypot(p.x-c.x,p.z-c.z);O.maxStray=Math.max(O.maxStray,d);if(d>1)O.stray2++;}}
    M.set(c,{x:c.x,z:c.z,a:c.a,s:c.steer,t:!!D.turn,e:D.e});}}
for(const k in O)if(typeof O[k]==='number')O[k]=+O[k].toFixed(2);O.meanV=+(av/O.n).toFixed(1);O.still=[...M.keys()].filter(c=>c.v<.3).length+'/'+M.size;return JSON.stringify(O);})()
