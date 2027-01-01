// Robbing a shop (off with ?rob=0): any shop with a counter and a seller, any time. A gun on the seller: the hands go up, the drawer opens, and notes go
// into a bag for as long as the gun stays on them. Why it is so: ROBBERY_LOG.md.
(function(){'use strict';
const T=THREE,V=(x,y,z)=>new T.Vector3(x,y,z),rnd=(a,b)=>a+Math.random()*(b-a),clamp=(v,a,b)=>v<a?a:v>b?b:v;let E=null;const _fn={},D=n=>_fn[n]||(_fn[n]=E.dev(n));
// what the drawer holds on an ordinary noon, in shekels, by the kind of shop
const CASH={kiosk:380,juice:420,icecream:480,books:340,barber:520,falafel:620,bakery:560,flowers:430,grocery:950,cafe:780,clothes:1150,shoes:1100,optics:1300,phones:1750,bikes:1200};
const WAIT=8*60;          // (seconds until a robbed shop has money again)
const key=S=>S.o.n+'|'+Math.round(S.x)+'|'+Math.round(S.z);let R=null,clock=0,aimT=0,tipT=0,bell=null;
const X=window.ROBX={init(e){E=e;},tick,cash,get cur(){return R;},closed,map,other(k,on){book()[k]=Date.now();if(on)for(const t of E.TILLS.list)if(key(t.S)===k){t.S.held=E.clock()+22;if(R&&R.S===t.S)continue;if(t.S.pp)guests(t.S);}}};
// (the drawer fills through the day: little in the morning, most before closing)
function cash(S){const h=E.hour(),k=h<7?.35:h<12?.55+.09*(h-7):h<17?1+.06*(h-12):h<23?1.35+.1*(h-17):.8;let n=0;for(const c of key(S))n=(n*31+c.charCodeAt(0))%997;return Math.round((CASH[S.o.kind]||600)*k*(.8+.4*n/997)/10)*10;}
const book=()=>ROB.data.sh||(ROB.data.sh={});
function closed(S){const t=book()[key(S)];return t&&Date.now()-t<WAIT*1000?WAIT-(Date.now()-t)/1000:0;}
// ---- the bag on the counter: a cloth sack, open at the top, the notes in it rising
let BG=null;function bagMesh(){if(!BG){const P=[[0,.002],[.085,.004],[.108,.03],[.116,.09],[.108,.15],[.088,.19],[.094,.215],[.088,.214],[.080,.19],[.098,.15],[.106,.09]].map(p=>new T.Vector2(p[0],p[1])),g=new T.LatheGeometry(P,40),A=g.attributes.position;for(let i=0;i<A.count;i++){const x=A.getX(i),y=A.getY(i),z=A.getZ(i),a=Math.atan2(z,x),k=1+.055*Math.sin(a*5+y*31)+.045*Math.sin(a*9-y*47)+.05*Math.sin(a*2+1);A.setXYZ(i,x*k*1.25,y*(1+.04*Math.sin(a*3+2)),z*k);}g.computeVertexNormals();
      const c=document.createElement('canvas');c.width=c.height=128;const q=c.getContext('2d');q.fillStyle='#8a7a5c';q.fillRect(0,0,128,128);for(let i=0;i<128;i+=2){q.fillStyle='rgba('+(i%4?'60,50,34':'190,172,136')+',.28)';q.fillRect(i,0,1,128);q.fillRect(0,i,128,1);}const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=T.RepeatWrapping;t.repeat.set(7,4);
      const n=document.createElement('canvas');n.width=128;n.height=64;const w=n.getContext('2d');w.fillStyle='#b8d0b4';w.fillRect(0,0,128,64);w.strokeStyle='#5d8a63';w.lineWidth=3;w.strokeRect(4,4,120,56);w.fillStyle='#5d8a63';w.beginPath();w.ellipse(88,32,17,21,0,0,7);w.fill();w.font='800 26px Arial';w.fillText('50',14,42);const nt=new T.CanvasTexture(n);nt.encoding=T.sRGBEncoding;
      BG={g,m:new T.MeshStandardMaterial({map:t,roughness:.95,side:T.DoubleSide}),ng:new T.PlaneGeometry(.13,.066),nm:new T.MeshStandardMaterial({map:nt,roughness:.8,side:T.DoubleSide})};}
  const b=new T.Group(),s=new T.Mesh(BG.g,BG.m);s.castShadow=s.receiveShadow=true;b.add(s);const I=new T.InstancedMesh(BG.ng,BG.nm,26);I.count=0;const m=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();for(let i=0;i<26;i++)I.setMatrixAt(i,m.compose(V(rnd(-.035,.035),.03+i*.0066,rnd(-.03,.03)),q.setFromEuler(e.set(-Math.PI/2+rnd(-.5,.5),rnd(-.5,.5),rnd(0,6.28))),V(1,1,1)));b.add(I);b.N=I;s.userData.noWait=I.userData.noWait=1;I.frustumCulled=false;return b;}
// ---- begun: the gun is on the seller
function begin(t){const S=t.S,q=S.seller,left=closed(S);R={T:t,S,q,t:0,ph:'up',max:left?0:cash(S),bag:0,n:0,off:0,again:left>0,x:S.x,z:S.z,alarm:null,bagM:null,kids:0};q.rob=R;q.hup=.01;E.fst(q);D('tillStop')(t);if(t.cust){const c=t.cust;t.cust=null;c.till=null;c.trig=null;if(t.end)t.end=null;}t.Q={t:0,E:[],end:1e9};
  ROBM.shop(key(S),1);R.alarm=ROB.gunO===S.o?rnd(2,4):Math.random()<(R.again?.9:.36)?rnd(3.5,9):null;
  E.flash(R.again?'שוב אתה?! אין פה יותר כסף!':['אל תירה! הכול שלך!','בבקשה, רק אל תירה!','קח הכול, קח!'][Math.floor(Math.random()*3)],'#ffd76a');ROB.crime('rob',S.x,S.z);guests(S);}
// the customers: some drop where they are, some run out; those in the street near the door run too
function guests(S){const o=S.o,out=o.outside&&{x:o.outside[0],z:o.outside[1]};for(const q of (S.pp||[]).slice()){if(q===S.seller||q.shotDead||q.stRole==='gone'||q.mode==='knocked')continue;if(q.stRole==='sit'){E.flee(q,S.x,S.z,10);continue;}if(q.stRole!=='cust')continue;if(q.till){q.till=null;q.trig=null;}
    if(Math.random()<.5){q.mode='still';q.path=[];q.after=null;q.base=null;q.task={kind:'still',t:rnd(14,22),face:q.a,done:()=>{q.duck=0;q.ducks=0;run(S,q);}};q.ducks=1;E.fst(q);}else run(S,q);}
  for(const q of E.peds)if(!q.st&&!q.cop&&out&&Math.hypot(q.x-out.x,q.z-out.z)<14&&Math.random()<.6&&q.mode!=='knocked'&&!q.mall)E.flee(q,S.x,S.z,rnd(7,12));}
function run(S,q){if(!E.peds.includes(q)||q.shotDead)return;const d=S.o.door;q.base=null;q.task=null;D('stLeave')(S,q,d&&d.a?[{x:(d.a[0]+d.b[0])/2,y:S.o.y+.03,z:(d.a[1]+d.b[1])/2}]:[]);q.fleeT=12;q.runV=4.3;}
// one fistful: the hand down into the drawer, up with notes, into the bag
const BP=[-.36,0,.10];function fistful(t0){const t=R.T,a=t.a,Q=t.Q;if(!a)return;const at=(s,f)=>Q.E.push([Q.t+t0+s,()=>{if(R&&R.T===t&&t.a===a)f();}]),z=.06+.19,dn={f:[0,-.9,.55],a:[1,0,0]},tg=D('tgKey'),hold=D('tgHold');
  at(0,()=>{a.look={p:[-.1,.05,z]};a.H.L.g=tg('L',{p:[-.15,.2,z+.02],om:10,...dn});});at(.28,()=>{a.H.L.g=tg('L',{p:[-.15+rnd(-.05,.05),.105,z],low:1,om:12,...dn});});
  at(.56,()=>{hold(t,a.H.L,'note');a.H.L.g=tg('L',{p:[-.2,.22,z],om:10,...dn});D('tillSnd')(t,Math.random()<.4?'coin':'bag');});at(.8,()=>{a.look={p:[BP[0],.2,BP[2]]};a.H.L.g=tg('L',{p:[BP[0],.335,BP[2]+.045],om:10,...dn});});
  at(1.06,()=>{a.H.L.g=tg('L',{p:[BP[0],.25,BP[2]+.02],om:12,...dn});});at(1.24,()=>{hold(t,a.H.L,null);a.H.L.g=tg('L',{p:[BP[0]+.05,.33,BP[2]+.06],om:10,...dn});paid();});at(1.3,()=>{if(Math.random()<.5)a.look={q:E.player,om:8};});Q.E.sort((x,y)=>x[0]-y[0]);R.next=Q.t+t0+1.42;}
function paid(){const all=R.max,k=Math.max(20,Math.round(all*rnd(.065,.10)/10)*10),m=Math.min(all-R.bag,k);R.bag+=m;R.n++;if(R.bagM)R.bagM.N.count=Math.min(26,Math.round(24*R.bag/Math.max(1,all))+1);if(R.bag>=all)R.ph='empty';}
function press(){const t=R.T,a=t.a;R.alarm=null;R.rang=clock;if(a){a.H.R.g=D('tgDown')('R',{p:[.3,-.12,.36],om:9});a.look={p:[.3,-.05,.3]};t.Q.E.push([t.Q.t+.9,()=>{if(R&&t.a===a){a.H.R.g=null;a.look={q:E.player,om:7};}}]);t.Q.E.sort((x,y)=>x[0]-y[0]);}ring();ROB.crime('alarm',R.S.x,R.S.z);E.flash('המוכר לחץ על כפתור המצוקה! המשטרה בדרך','#ff6b5e');}
// (the alarm's bell, from the shop, for a while)
function ring(){const A=E.AC();if(!A)return;const o=A.createOscillator(),o2=A.createOscillator(),g=A.createGain(),l=A.createGain(),p=E.panner();o.type='square';o.frequency.value=2350;o2.type='square';o2.frequency.value=13;l.gain.value=.5;g.gain.value=0;const v=A.createGain();v.gain.value=.5;o2.connect(l);l.connect(v.gain);o.connect(v);v.connect(g);g.connect(p);o.start();o2.start();const e=A.currentTime+28;o.stop(e);o2.stop(e);bell={g,p,x:R.S.x,y:R.S.o.y+2.6,z:R.S.z,e};}
function bellTick(){const A=E.AC();if(!bell||!A)return;if(A.currentTime>bell.e){bell.p.disconnect();bell=null;return;}const c=E.camera.position,d=Math.hypot(c.x-bell.x,c.z-bell.z);bell.g.gain.setTargetAtTime(.05*Math.pow(clamp(1-d/110,0,1),2),A.currentTime,.1);E.setPos(bell.p,bell.x,bell.y,bell.z);}
function over(){const r=R,t=r.T,q=r.q;R=null;r.S.left=false;if(!OUT.includes(r.S))OUT.push(r.S);q.rob=null;q.hupT=0;for(const c of r.S.pp||[])if(c.ducks&&c.task)c.task.t=Math.min(c.task.t,rnd(3,7));if(t.Q&&t.Q.end===1e9){t.Q.E.length=0;t.Q.end=0;if(t.a){D('tillStop')(t);t.a.H.L.g=t.a.H.R.g=null;}t.dr.to=0;t.Q=null;t.cust=null;t.idleAt=clock+4;}
  if(r.bagM)r.T.g.remove(r.bagM);if(r.bag||r.took){book()[key(r.S)]=Date.now();ROB.save();}
  // (once he has gone, the seller calls, if nobody has yet)
  if(!q.shotDead&&!r.rang&&!r.again)setTimeout(()=>{if(!q.shotDead&&E.peds.includes(q)&&!ROBP.level)ROB.crime('alarm',r.S.x,r.S.z);},rnd(7000,13000));}
function take(){const m=R.bag;if(!m)return;R.bag=0;R.took=(R.took||0)+m;if(R.bagM){R.T.g.remove(R.bagM);R.bagM=null;}const n=ROB.mpShare?ROB.mpShare(m,R.S):m;E.addMoney(n);ROB.snd('insert');E.flash('+₪'+n.toLocaleString('en-US')+(R.T&&ROBP.level?' · תברח מהמשטרה!':' · תסתלק מפה!'),'#8dff9a');R.max=0;ROB.save();over();}
// a till with nobody behind it: the drawer by hand
function grab(t){const S=t.S,m=Math.round(cash(S)*.7/10)*10;t.dr.to=1;D('tillSnd')(t,'open');const n=ROB.mpShare?ROB.mpShare(m,S):m;E.addMoney(n);book()[key(S)]=Date.now();E.flash('+₪'+n,'#8dff9a');ROB.crime('rob',S.x,S.z);ROB.save();}
// ---- each frame
const OUT=[];      // (robbed, and the robber not yet gone from there)
let Hd=null,Hh='';function hud(s,f){if(!Hd){const st=document.createElement('style');st.textContent='#rB{position:fixed;left:50%;bottom:178px;transform:translateX(-50%);z-index:3;color:#fff;font:800 20px/1.3 var(--font);direction:rtl;text-align:center;text-shadow:0 1px 5px #000;pointer-events:none;white-space:nowrap}#rB[hidden]{display:none}#rB small{display:block;font:600 14px/1.3 var(--font);opacity:.9}#rB i{display:block;height:7px;width:230px;margin:6px auto 0;border-radius:4px;background:linear-gradient(90deg,#8dff9a var(--v),#0008 var(--v))}body.touch #rB{bottom:112px;font-size:17px}body.touch #rB i{width:150px}';document.head.appendChild(st);Hd=document.createElement('div');Hd.id='rB';document.body.appendChild(Hd);}if(Hh!==s){Hh=s;Hd.innerHTML=s;Hd.hidden=!s;}if(s&&f!==undefined)Hd.lastChild.style.setProperty('--v',Math.round(f*100)+'%');}
function onHim(q,max){const p=E.player;if(!ROB.aiming)return false;if(ROB.over===q)return true;const dx=q.x-p.x,dz=q.z-p.z,d=Math.hypot(dx,dz),a=Math.atan2(dx,dz)-ROB.yaw;return d<max&&Math.abs(Math.atan2(Math.sin(a),Math.cos(a)))<Math.atan2(.55,d);}
function tick(dt){clock=E.clock();bellTick();const p=E.player,L=E.TILLS.list;for(const q of E.peds){if(q.ducks||q.duck>0)q.duck=clamp((q.duck||0)+(q.ducks&&q.mode==='still'?dt*3:-dt*3),0,1);if(q.hupT===0&&q.hup>0)q.hup=Math.max(0,q.hup-dt*3);if(q.stRole==='seller'&&q.st&&q.st.held){if(clock<q.st.held){E.fst(q);q.hup=Math.min(1,(q.hup||0)+dt*3);}else{q.st.held=0;q.hupT=0;}}}
  if(!L)return;for(let i=OUT.length-1;i>=0;i--)if(Math.hypot(OUT[i].x-p.x,OUT[i].z-p.z)>22){OUT[i].left=true;OUT[i].known=0;OUT.splice(i,1);}if(R){const t=R.T,q=R.q,a=t.a;R.t+=dt;R.S.nextC=clock+25;const d=Math.hypot(p.x-t.x,p.z-t.z);
    if(!E.peds.includes(q)||q.shotDead||!R.S.root||d>32||ROBP.busy){const dead=q.shotDead,b=R.bag;if(R.bagM&&b&&dead&&d<3.2){ROB.offer('bag',{t:'לקחת את השקית · ₪'+b,f:take});return;}if(dead&&d<12&&b){hud('');return;}ROB.offer('bag',null);hud('');over();return;}
    const on=onHim(q,9);R.off=on?0:R.off+dt;if(R.alarm!==null&&R.ph!=='up'&&(R.alarm-=dt)<0)press();
    // the hands: up at first, up again whenever he is scared with nothing to do
    const up=R.ph==='up'||R.ph==='empty'&&on||R.ph==='wait'&&on;q.hup=clamp((q.hup||0)+(up?dt*3.4:-dt*3),0,1);q.hupT=1;if(q.task)q.task.face=Math.atan2(p.x-q.x,p.z-q.z)*0+q.task.face;
    if(R.ph==='up'&&R.t>1.5&&on){if(R.again||!R.max){R.ph='empty';}else{R.ph='fill';const A=t.a;if(A){A.look={q:p,om:8};}D('sellTo')(t,0,.5);t.Q.E.push([t.Q.t+.45,()=>{if(!R||!t.a)return;t.a.H.R.g=D('tgType')(t,'R',32,1);}],[t.Q.t+.8,()=>{if(!R||!t.a)return;t.dr.to=1;D('tillSnd')(t,'open');t.a.H.R.g=null;if(!R.bagM){R.bagM=bagMesh();R.bagM.position.set(BP[0],0,BP[2]);t.g.add(R.bagM);D('tillSnd')(t,'bag');}}]);R.next=t.Q.t+1.15;}}
    if(R.ph==='fill'&&t.Q&&t.Q.t>=(R.next||0)){if(R.off<.8)fistful(0);else if(a){a.look={q:p,om:6};a.H.L.g=null;}}
    if(R.off>9||R.ph==='empty'&&R.off>2&&!R.bag){ROB.offer('bag',null);hud('');if(R.bag&&d<3){}else{over();return;}}
    const near=d<2.3;ROB.offer('bag',R.bag>0&&near?{t:'לקחת את השקית · ₪'+R.bag,f:take}:null);
    if(R&&(R.max||R.bag))hud('בשקית: ₪'+R.bag.toLocaleString('en-US')+'<small>'+(R.ph==='empty'?'הקופה ריקה. קח את השקית וברח!':R.ph==='up'?'תמשיך לכוון אליו':R.off>.8?'כוון אל המוכר כדי שימשיך':near?'קח את השקית מתי שתרצה':'גש לדלפק כדי לקחת')+'</small><i></i>',R.bag/Math.max(1,R.max));else hud('');return;}
  ROB.offer('bag',null);
  // no robbery now: is there a till near, and the gun on its seller?
  let b=null,bd=9;if(!p.car&&!E.riding())for(const t of L){if(!t.g||!t.S.root||Math.abs(t.y-(p.y||0)-1)>1.4)continue;const d=Math.hypot(t.x-p.x,t.z-p.z);if(d<bd){bd=d;b=t;}}
  const q=b&&b.S.seller;if(!b){hud('');aimT=0;ROB.offer('till',null);return;}const inside=E.tlvInPolyXZ(p.x,p.z,b.S.o.rect)||bd<3.2;
  if(q&&!q.shotDead&&E.peds.includes(q)&&q.mode!=='knocked'){ROB.offer('till',null);if(inside&&b.near&&b.a&&ROB.armed()&&onHim(q,8)){aimT+=dt;if(aimT>.3){aimT=0;begin(b);return;}}else aimT=0;
    // (he knows the face of whoever robbed him a little while ago)
    if(inside&&closed(b.S)>0&&bd<6&&!b.S.known&&!b.S.held&&b.S.left){b.S.known=clock;E.flash('המוכר זיהה אותך! הוא מתקשר למשטרה','#ff6b5e');const s=b.S;setTimeout(()=>{if(!q.shotDead&&E.peds.includes(q))ROB.crime('alarm',s.x,s.z);},4500);}
    if(!closed(b.S))b.S.known=0;if(inside&&ROB.armed()&&!ROB.aiming&&!closed(b.S)&&tipT<3&&!ROB.menu&&b.S.o!==ROB.gunO){hud('<small>כוון את הנשק אל המוכר כדי לשדוד</small>');}else hud('');}
  else{hud('');ROB.offer('till',b.S.seller&&b.S.seller.shotDead&&bd<1.9&&!closed(b.S)?{t:'לרוקן את הקופה',f:()=>grab(b)}:null);}}
function map(){}
})();
