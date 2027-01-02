// Robbing together (off with ?rob=0): what guns, shots, police and money need to tell the other players. The host's city runs the police, after everybody;
// a guest sees them, is shot at and arrested by them, and tells the host of their own crimes. Why it is so: ROBBERY_LOG.md.
(function(){'use strict';
const T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),clamp=(v,a,b)=>v<a?a:v>b?b:v,num=(v,a,b)=>clamp(+v||0,a,b);let E=null,clock=0;const _fn={},D=n=>_fn[n]||(_fn[n]=E.dev(n));
const CRK=['fire','shot','kill','cop','copkill','copcar','car','blast','rob','alarm','steal','aim'],KS=['pistol','rifle','shotgun','smg'];
const EV=[];let id=Math.floor(Math.random()*60000),shots=0;
const M=window.ROBM={init(e){E=e;ROB.mpShot=(q,dmg,d)=>{for(const [,A] of E.MP.av)if(A.walker===q)say('h',A.h,Math.round(dmg),r2(d.x),r2(d.z));};ROB.mpFire=()=>{shots=(shots+1)&1023;};ROB.mpCrime=(k,x,z)=>{if(!E.MP.guest)return false;const i=CRK.indexOf(k);if(k==='fire'&&clock-(M.ft||-9)<1.2)return true;if(k==='fire')M.ft=clock;say('k',i,Math.round(x),Math.round(z));return true;};ROB.mpShare=share;},
  tick,out,read,say,targets,bust,shop,ped,car,boom,get guest(){return !!(E&&E.MP.guest);},get on(){return !!(E&&E.MP.on&&E.MP.av.size);}};
const r2=v=>Math.round(v*100)/100,now=()=>Date.now()/1000;
function say(...a){if(!E.MP.on)return;id=(id+1)&0xffff;EV.push({t:now(),a:[id,...a]});if(EV.length>12)EV.shift();}
// ---- what I send of this, with the rest of my presence (a short text)
function out(){const t=now();while(EV.length&&t-EV[0].t>3)EV.shift();const g=E.player.gun,P=window.ROBP,o={g:g&&g.G&&g.G.g.visible!==false?KS.indexOf(g.G.k)+1:0,a:g?Math.round(g.aim*10):0,p:g?r2(g.pit||0):0,n:shots};if(ROB.aiming)o.w=1;if(E.player.hup>.4)o.u=1;
  if(EV.length)o.e=EV.map(e=>e.a);if(!E.MP.guest&&(P.level||P.units.length)){o.L=P.level;if(P.fl)o.f=1;const nr=(q,k)=>{let b=Math.hypot(q.x-E.player.x,q.z-E.player.z);for(const [,A] of E.MP.av)if(A.cur)b=Math.min(b,Math.hypot(q.x-A.cur.x,q.z-A.cur.z));return b<k;};
    const c=[];for(const u of P.units)if(u.c.nid&&nr(u.c,250))c.push(u.c.nid);for(const b of P.blocks)for(const u of b.u)if(u.c.nid)c.push(u.c.nid);if(c.length)o.c=c.slice(0,10);const m=[];for(const q of P.men)if(q.nid&&!q.shotDead&&nr(q,70))m.push(q.nid*2+(q.gun&&q.gun.aim>.5?1:0));if(m.length)o.m=m.slice(0,10);}
  return JSON.stringify(o);}
// ---- what the others say
function read(A,s){if(typeof s!=='string'||s.length>1400)return;let o;try{o=JSON.parse(s);}catch(e){return;}if(!o||typeof o!=='object')return;const b=A.rb||(A.rb={n:null,got:new Set()});b.g=num(o.g,0,4)|0;b.a=num(o.a,0,10)/10;b.p=num(o.p,-1.2,1.2);b.w=!!o.w;b.u=!!o.u;const n=num(o.n,0,1023)|0;if(b.n===null)b.n=n;b.sh=Math.min(4,(b.sh||0)+((n-b.n)&1023));b.n=n;
  b.L=num(o.L,0,5)|0;b.f=!!o.f;b.c=Array.isArray(o.c)?o.c.slice(0,10):[];b.m=Array.isArray(o.m)?o.m.slice(0,10):[];
  if(Array.isArray(o.e)){const first=!b.ev;b.ev=1;for(const e of o.e.slice(0,12)){if(!Array.isArray(e)||b.got.has(e[0]))continue;b.got.add(e[0]);if(b.got.size>60)b.got.delete(b.got.values().next().value);if(!first||e[1]!=='$')heard(A,e);}}else b.ev=1;}
function heard(A,e){const k=e[1],host=!E.MP.guest,p=E.player,me=E.MP.meH;
  if(k==='h'){if(e[2]===me&&!ROBP.busy)ROB.hurtMan(p,num(e[3],0,160),V(num(e[4],-1,1),0,num(e[5],-1,1)),A.walker);}
  else if(k==='b'){if(e[2]===me&&A.peer===E.MP.host)ROBP.bust();}
  else if(k==='$'){if(e[2]===me){const m=num(e[3],0,9000)|0;E.addMoney(m);ROB.save();E.flash('+₪'+m.toLocaleString('en-US')+' · החלק שלך בשוד','#8dff9a');}}
  else if(k==='s'){if(typeof e[2]==='string'&&e[2].length<40&&window.ROBX)ROBX.other(e[2],!!e[3]);}
  else if(k==='x'){const c=E.MP.cars.get(e[2])||host&&E.ALLCARS.find(c=>c.nid===e[2]&&c.mode==='remote');if(c&&!c.boom)ROB.blast(c);}
  else if(host){if(k==='k'){const n=CRK[e[2]];if(n){M.by=A;ROBP.crime(n,num(e[3],-6e4,6e4),num(e[4],-6e4,6e4));M.by=null;}}
    else if(k==='p'){const q=E.MP.pedById&&E.MP.pedById.get(e[2]);if(q&&!q.puppet&&E.peds.includes(q)&&!(GORE.on&&e[6]&&GORE.told(q,V(num(e[4],-1,1),0,num(e[5],-1,1)),A.walker,e.slice(6))))ROB.hurtMan(q,num(e[3],0,160),V(num(e[4],-1,1),0,num(e[5],-1,1)),A.walker);}
    else if(k==='c'){const c=E.MP.carById&&E.MP.carById.get(e[2]);if(c&&!c.hidden)ROB.carShot(c,num(e[3],0,400),V(num(e[4],-6e4,6e4),1,num(e[5],-6e4,6e4)),A.walker);}}}
// (a guest's bullet in the host's things: told to the host; true: it was)
function ped(q,dmg,d,o){if(!E.MP.guest||!q.puppet||!q.nid)return false;say('p',q.nid,Math.round(dmg),r2(d.x),r2(d.z),...(o||[]));return true;}
function car(c,dmg,p){if(c.drv){for(const [,A] of E.MP.av)if(A.peer===c.drv&&Math.random()<.35)say('h',A.h,Math.round(dmg*.4),0,1);return true;}if(!E.MP.guest||!c.puppet||!c.hn)return false;c.say=(c.say||0)+dmg;if(clock-(c.sayT||-9)>.25){c.sayT=clock;say('c',c.hn,Math.round(c.say),r2(p.x),r2(p.z));c.say=0;}return true;}
function boom(c){if(!E.MP.guest&&c.nid)say('x',c.nid);}
function bust(p){say('b',p.h);p.A.freeT=clock+16;}
// (a shop robbed by one is empty for all)
function shop(key,on){say('s',key,on?1:0);}
function share(m,S){const L=[];for(const [,A] of E.MP.av)if(A.cur&&Math.hypot(A.cur.x-S.x,A.cur.z-S.z)<30)L.push(A);if(!E.MP.on||!L.length)return m;const k=Math.floor(m/(L.length+1)/10)*10;for(const A of L)say('$',A.h,k);E.flash('הכסף התחלק בין '+(L.length+1)+' שחקנים','#8dff9a');return m-k*L.length;}
// ---- whom the police may be after, besides me
function targets(L){if(!E.MP.on)return;for(const [,A] of E.MP.av){const s=A.cur,b=A.rb;if(!s||!b||s.mode>1||(A.freeT||0)>clock||s.fl&4||s.hp<=0)continue;const q=A.tg||(A.tg={remote:true,A});q.h=A.h;q.walker=A.walker;const c=s.mode===1?A.car:null;q.x=c?c.x:A.walker.x;q.z=c?c.z:A.walker.z;q.y=c?c.y||0:A.walker.y||0;q.car=c;q.spd=s.v||0;q.hp=100;q.down=0;q.armed=b.g>0;q.lastShot=b.lastShot||-99;L.push(q);}}
// ---- each frame: the others' guns in their hands, their shots, the host's police as a guest sees them
function gunFor(q,k,lite){if(q.gunK===k)return q.gun;q.gunK=k;if(q.gun){const g=q.gun.G.g;if(g.parent)g.parent.remove(g);q.gun=null;}if(!k)return null;ROBG.load(k).then(()=>{if(q.gunK!==k||q.gun)return;const g=ROBG.make(k);if(g.near&&lite)ROBG.setLod(g,true);q.gun={G:g,aim:0,run:0,pit:0,kick:0,trig:0,slide:0,at:V(),t:0};});return null;}
function tick(dt){clock=E.clock();const MP=E.MP,st=document.getElementById('mpStat'),sh=!!(st&&!st.hidden);if(sh!==M.sh){M.sh=sh;document.body.classList.toggle('mpon',sh);}if(!MP.on)return;
  for(const [,A] of MP.av){const b=A.rb,W=A.walker,s=A.cur;if(!b||!W||!s)continue;const foot=s.mode===0;gunFor(W,foot&&b.g?KS[b.g-1]:null,E.MOBILE);const g=W.gun;W.hup=clamp((W.hup||0)+(b.u?dt*3:-dt*3),0,1);if(W.hup>0)E.fst(W);
    if(g){E.fst(W);g.aim+=clamp(b.a-g.aim,-dt*5,dt*5);g.pit+=(b.p-g.pit)*Math.min(1,dt*12);g.run+=clamp((W.speed>2.4&&!b.w?1:0)-g.run,-dt*5,dt*4);ROB.works(g,dt);g.G.g.visible=true;}
    b.cool=(b.cool||0)-dt;if(b.sh>0&&b.cool<=0){b.sh--;b.lastShot=clock;if(g&&g.G.g.parent){const K=g.G.K;b.cool=60/K.rpm*.9;g.G.g.updateWorldMatrix(true,false);const m=g.G.info.muzzle,o=V(m[0],m[1],m[2]).applyMatrix4(g.G.g.matrixWorld),d=V(Math.sin(W.a)*Math.cos(b.p),Math.sin(b.p),Math.cos(W.a)*Math.cos(b.p));ROBS.flashAt(o,d,K);ROBS.shotSound(g.G.k,o,false);g.kick=1;g.shotT=0;g.trig=1;const h=ROBS.trace(o,d,120,{not:W,player:true});if(h.kind!=='none'&&h.kind!=='far'){ROBS.hitFx(h,d);if(h.kind!=='person'&&h.kind!=='head')ROBS.mark(h,1);}}}}
  if(!MP.guest){if(M.cops){M.cops=null;}return;}
  const H=MP.av.get(MP.host),b=H&&H.rb;if(!b)return;ROBP.mirror(b.L,b.f);
  for(const n of b.c){const c=MP.cars.get(n);if(c&&!c.cop){c.cop=true;c.crew=2;}if(c)c.copT=clock;}for(const [,c] of MP.cars)if(c.cop&&clock-(c.copT||0)>20&&c!==E.player.car){c.siren=false;c.crew=0;}
  const on=new Map();for(const v of b.m)on.set(v>>1,v&1);for(const [n,q] of MP.peds){if(on.has(n)){gunFor(q,'pistol',true);const g=q.gun;if(g){E.fst(q);g.aim+=clamp((on.get(n)?1:0)-g.aim,-dt*3,dt*4);g.run+=clamp((q.speed>2.6?1:0)-g.run,-dt*4,dt*4);ROB.works(g,dt);if(g.G.g.parent&&(!q.pm||q.pm.p.g!==g.G.g.parent))g.G.g.parent.remove(g.G.g);}}else if(q.gunK)gunFor(q,null);}}
})();
