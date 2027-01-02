// The airport's studio (?studio=airport, only on this page's address): a free camera over the airport and the way to it, fixed places on buttons, a fixed light
// (11:00 or 21:30, a clear sky). All the pictures and comparisons in AIRPORT_LOG.md are taken here. APST is the same by code: APST.go('t3'), APST.sq(i,j,'top').
(function(){'use strict';
if(!/[?&]studio=airport/.test(location.search))return;
const T=THREE,C={p:new T.Vector3(8880,70,8790),yaw:0,pit:0,v:60,fov:55},K=new Set(),S={on:false,h:11,sq:null};let E=null,box=null,info=null,tm=0;
// (each place: from where, to what)
const PL={
 t3:['טרמינל 3',[8880,70,8790],[9170,22,8480]],t3up:['קומת היוצאות',[9072,28.3,8563],[9140,28,8572]],t3dn:['קומת ההגעה',[9070,16.7,8554],[9140,15.6,8590]],rot:['הרוטונדה והמזחים',[9640,110,7900],[9320,18,8190]],stand:['עמדות המטוסים',[9330,26,7890],[9240,17,8010]],
 tower:['מגדל הפיקוח',[8930,40,8560],[9079,75,8392]],old:['המגדל הישן',[9480,30,8260],[9397,40,8153]],t1:['טרמינל 1',[11560,45,9400],[11430,22,9150]],
 r12:['מסלול 12',null,null,'12'],r26:['מסלול 26',null,null,'26'],r21:['מסלול 21',null,null,'21'],taxi:['מסלולי הסעה',[9618,24,8660],[9700,14,8500]],
 inter:['המחלף בכניסה',[8150,130,9700],[8600,10,9150]],park:['החניונים',[8800,60,8880],[9060,20,8700]],cargo:['המטען',[12230,70,9420],[12040,15,9200]],
 ac:['איירפורט סיטי',[12600,90,10330],[13000,25,9920]],ac2:['איירפורט סיטי: רחוב',null,null,[13050,9900]],
 aya:['נתיבי איילון',null,null,[1330,2600]],hw1:['כביש 1',null,null,[7300,8750]],shap:['מחלף שפירים',[3800,120,6300],[4150,5,5900]],
 yehud:['הכניסה ליהוד',[10300,90,6250],[10650,15,5850]],orY:['הכניסה לאור יהודה',[7600,90,6100],[7250,10,5750]],lod:['הכניסה ללוד',[10800,90,11000],[11150,30,11500]],shoham:['הכניסה לשוהם',null,null,[14700,10300]],truman:['כפר טרומן',null,null,[14200,8800]]};
const land=(x,z)=>{const c=window.AP.cells.get(Math.floor(x/500)+'|'+Math.floor(z/500));return c&&c.H?window.AP.terrY(c,x,z):window.AP.groundY(x,z)||0;};
function look(p,t){C.p.set(...p);const d=new T.Vector3(...t).sub(C.p);C.yaw=Math.atan2(d.x,d.z);C.pit=Math.atan2(d.y,Math.hypot(d.x,d.z));}
// (on the road nearest to a place, as its driver sees it)
function drive(x,z,rev){let b=null,bd=1e9;for(const e of window.AP.edges)for(let i=1;i<e.P.length;i++){const d=Math.hypot(e.P[i][0]-x,e.P[i][1]-z)+(e.W<7?60:0);if(d<bd){bd=d;b=[e,i];}}if(!b||bd>400)return false;const [e,i]=b,q=e.P[i],o=e.P[i-1],s=rev?-1:1,a=Math.atan2((q[0]-o[0])*s,(q[1]-o[1])*s),y=window.AP.groundY(q[0],q[1])||0;look([q[0],y+2,q[1]],[q[0]+Math.sin(a)*40,y+1.6,q[1]+Math.cos(a)*40]);return true;}
const RW={'12':[8736,7028,11393,8643],'30':[11393,8643,8736,7028],'03':[10565,9016,11897,6599],'21':[11897,6599,10565,9016],'08':[7790,7252,11783,6539],'26':[11783,6539,7790,7252]};
function rwy(n){const R=RW[n];if(!R)return false;const [x,z,X,Z]=R,d=Math.hypot(X-x,Z-z),u=(X-x)/d,w=(Z-z)/d,y=land(x,z);look([x-u*260,y+34,z-w*260],[x+u*300,y,z+w*300]);return true;}
function go(k){const P=PL[k];S.want=null;if(P[3]){if(typeof P[3]==='string'){if(rwy(P[3]))return;}else{const [x,z]=P[3],y=land(x,z);look([x-60,y+40,z+60],[x,y,z]);S.want=P[3];return;}}if(P[1])look(P[1],P[2]);}
// a square of 500 m, (i, j) as in the log: from above, or from the road nearest to its middle
function sq(i,j,how){S.sq=[i,j];const D=window.AP.D,x=(i+.5)*500+(D.x0||0),z=(j+.5)*500+(D.z0||0),y=land(x,z);S.want=null;if(how==='top')look([x,y+560,z+1],[x,y,z]);else{look([x,y+60,z+90],[x,y,z]);S.want=[x,z];}}
function light(h){S.h=h;}
function start(){S.on=true;E.dev("startGame()");E.dev("$('hud').hidden=true;player.hp=1e9;WX.mode='clear'");ui();go('t3');const f=()=>{requestAnimationFrame(f);tick();};f();}
function tick(){const now=performance.now(),dt=Math.min(.1,(now-tm)/1000);tm=now;const f=(K.has('KeyW')||K.has('ArrowUp')?1:0)-(K.has('KeyS')||K.has('ArrowDown')?1:0),r=(K.has('KeyD')||K.has('ArrowRight')?1:0)-(K.has('KeyA')||K.has('ArrowLeft')?1:0),u=(K.has('KeyE')||K.has('Space')?1:0)-(K.has('KeyQ')?1:0),v=C.v*(K.has('ShiftLeft')?5:1)*dt,c=Math.cos(C.pit);
  const fx=Math.sin(C.yaw)*c,fy=Math.sin(C.pit),fz=Math.cos(C.yaw)*c;C.p.x+=(fx*f-Math.cos(C.yaw)*r)*v;C.p.y+=(fy*f+u)*v;C.p.z+=(fz*f+Math.sin(C.yaw)*r)*v;
  if(S.want&&drive(S.want[0],S.want[1]))S.want=null;const g=window.AP.groundY(C.p.x,C.p.z);if(g!==null&&g!==undefined&&C.p.y<g+1)C.p.y=g+1;
  E.dev(`FREECAM={p:new THREE.Vector3(${C.p.x},${C.p.y},${C.p.z}),t:new THREE.Vector3(${C.p.x+fx*20},${C.p.y+fy*20},${C.p.z+fz*20}),show:false};if(Math.abs(camera.fov-${C.fov})>.01){camera.fov=${C.fov};camera.updateProjectionMatrix();}DAYOFF=${(S.h-14.5+24)%24}*120-clock;SKY.h=${S.h};`);
  if(info&&now-(S.it||0)>300){S.it=now;const D=window.AP.D;info.textContent=`x ${C.p.x.toFixed(0)}  y ${C.p.y.toFixed(0)}  z ${C.p.z.toFixed(0)} · ${Math.floor((C.p.x-(D.x0||0))/500)},${Math.floor((C.p.z-(D.z0||0))/500)}`;}}
function ui(){const st=document.createElement('style');st.textContent='#aS{position:fixed;inset:0 0 auto auto;width:200px;max-height:100vh;overflow:auto;z-index:50;background:#0f1622e6;color:#fff;font:600 13px var(--font);direction:rtl;padding:8px;box-sizing:border-box;display:grid;grid-template-columns:1fr 1fr;gap:5px}#aS b,#aS i,#aS input{grid-column:1/3}#aS i{direction:ltr;font-style:normal;font-variant-numeric:tabular-nums}#aS button{min-height:34px;border:1px solid #fff4;border-radius:8px;background:#ffffff1a;color:#fff;font:600 13px var(--font);cursor:pointer}#aS button:hover{background:#ffffff33}#aS input{min-height:32px;border-radius:8px;border:1px solid #fff4;background:#0008;color:#fff;padding:0 8px;direction:ltr;min-width:0;box-sizing:border-box;width:100%}#touch,#mpBar,#msg{display:none!important}';document.head.appendChild(st);
  box=document.createElement('div');box.id='aS';document.body.appendChild(box);info=document.createElement('i');box.appendChild(info);const sec=(t,L)=>{const b=document.createElement('b');b.textContent=t;box.appendChild(b);for(const [n,f] of L){const q=document.createElement('button');q.type='button';q.textContent=n;q.onclick=()=>{f();q.blur();};box.appendChild(q);}};
  sec('תאורה',[['יום',()=>light(11)],['לילה',()=>light(21.5)]]);sec('מקומות',Object.entries(PL).map(([k,v])=>[v[0],()=>go(k)]));const h=document.createElement('b');h.textContent='משבצת (i,j)';box.appendChild(h);const n=document.createElement('input');n.placeholder='17,16';n.setAttribute('aria-label','משבצת');box.appendChild(n);
  const q=how=>{const m=n.value.match(/(\d+)\D+(\d+)/);if(m)sq(+m[1],+m[2],how);};for(const [t,w] of [['מלמעלה','top'],['מהכביש','road']]){const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=()=>q(w);box.appendChild(b);}
  const cv=E.renderer.domElement;let d=null;cv.addEventListener('pointerdown',e=>{d=[e.clientX,e.clientY];e.stopImmediatePropagation();},true);addEventListener('pointermove',e=>{if(!d)return;C.yaw+=(e.clientX-d[0])*.004;C.pit=Math.max(-1.55,Math.min(1.5,C.pit+(e.clientY-d[1])*.004));d=[e.clientX,e.clientY];});addEventListener('pointerup',()=>d=null);addEventListener('pointercancel',()=>d=null);for(const n of ['mousedown','click','touchstart','touchmove'])addEventListener(n,e=>{if(e.target===cv)e.stopImmediatePropagation();},true);
  addEventListener('wheel',e=>{if(e.target!==cv)return;e.stopImmediatePropagation();C.v=Math.max(4,Math.min(600,C.v*Math.exp(-e.deltaY*.001)));},true);
  addEventListener('keydown',e=>{if(e.target===n)return;K.add(e.code);e.stopImmediatePropagation();},true);addEventListener('keyup',e=>{K.delete(e.code);if(e.target!==n)e.stopImmediatePropagation();},true);}
window.APST={land,PL,C,S,go,sq,look,light,start,init(e){E=e;const t=setInterval(()=>{if(!E.dev("$('play').disabled")&&E.dev("!!player.model")){clearInterval(t);start();}},200);}};
})();
