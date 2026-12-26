/* One car close up from several sides with few frames, in the open game (live.js), an expression: window.KD = kind, window.HX = paint, window.VW = views. */
(async()=>{const W=()=>new Promise(r=>setTimeout(r,15)),S=window.__at||(window.__at={x:361.46,z:13.56,y:0,a:-.6}),s=Math.sin(S.a),q=Math.cos(S.a),out=[],k=window.KD||'sedan';
const COL={hatch:'#8a1216',city:'#1a4585',sedan:'#8b9095',wagon:'#1f5c3d',cross:'#195b61',suv:'#5a6636',pickup:'#9a3f0d',van:'#6a6f74',coupe:'#17376b',taxi:'#a9a9a3',bus:'#3463bd',busw:'#dfe1e0'};
for(const c of g.cars)if(c.__t)c.hidden=true;const c=g.prof.makeCar(k,window.HX||COL[k]);c.__t=1;c.two=false;c.rimI=0;c.rimC=null;c.tint=.5;c.mode=window.MD||'parked';c.x=S.x;c.z=S.z;c.y=S.y;c.a=c.prevA=S.a;c.v=0;
g.player.x=S.x+q*7;g.player.z=S.z-s*7;const L=c.len/2,H=c.hw,w=(f,l,h)=>[S.x+s*f+q*l,S.y+h,S.z+q*f-s*l];
const X=g.dev(`JSON.stringify(CARS['${k}'].x)`),x=JSON.parse(X);
if(window.NR!==undefined)g.dev('FULLC.n='+(window.NR?0:5));
const V={front:[[L+3,/^bus/.test(k)?4.6:2.6,1.4],[/^bus/.test(k)?L-2:.3,0,/^bus/.test(k)?1.4:.62],/^bus/.test(k)?48:38],rear:[[-L-3,/^bus/.test(k)?4.6:2.6,1.5],[/^bus/.test(k)?2-L:-.3,0,/^bus/.test(k)?1.4:.68],/^bus/.test(k)?48:38],side:[[0,6.4,1.2],[0,0,.7],42],wheel:[[x.wheels_front+.4,H+1.2,.62],[x.wheels_front,H-.1,.38],42],lamp:[[L+1.2,H*.5+.65,.95],[L-.25,H*.55,.66],38],tail:[[-L-1.3,H*.5+.55,1.05],[-L+.2,H*.5,.8],40],rglass:[[-L-.6,.5,1.55],[-L+1.0,0,1.05],40],top:[[2.4,3.4,3.6],[-.2,0,.9],46],glass:[[.7,H+1.7,1.45],[0,0,.95],44]};
const cl=()=>{c.hidden=false;for(const o of g.cars)if(o!==c&&Math.hypot(o.x-c.x,o.z-c.z)<9)o.hidden=true;for(const p of g.peds)if(Math.hypot(p.x-c.x,p.z-c.z)<8&&p.g)p.g.visible=false;};
const cam=v=>g.freeCam(w(...V[v][0]),w(...V[v][1]),V[v][2],true),t0=performance.now();cam('front');
for(let i=0;i<34&&performance.now()-t0<45000;i++){cl();g.step(1,1/60);await W();if(i>5&&!g.warm()&&(!c.vis||!c.vis.full&&i>25||c.vis.full&&c.vis.full.on))break;}
for(const v of (window.VW||'front,rear,side,wheel,lamp,tail').split(',')){cam(v);cl();g.step(1,1/600);cl();g.step(1,1/600);out.push([k+' '+v,g.renderer.domElement.toDataURL('image/jpeg',.92),c.vis&&c.vis.full&&c.vis.full.on?'full':c.vis?'near':'far']);}
return out;})()
