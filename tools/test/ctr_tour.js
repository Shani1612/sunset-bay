// walks the player to places all over Dizengoff Center and takes the picture the player's own camera sees, a sheet of small ones: what
// a visitor meets, not chosen angles. FROM..TO of the list; `return` through tools/test/q.sh or the live game
(async()=>{const D=g.dev('TLVD'),N=D.dz.walk.nodes,P=g.player,w=ms=>new Promise(r=>setTimeout(r,ms)),out=document.createElement('canvas'),W=400,H=225,C=4;const L=PLACES;
const R=Math.ceil(L.length/C);out.width=W*C;out.height=H*R;const x=out.getContext('2d');g.freeCam(null);const calls=[];
for(let i=0;i<L.length;i++){const [px,py,pz,a]=L[i];P.x=px;P.z=pz;P.y=py;P.a=a;g.dev('camYaw='+a+';camPitch=.12');for(let k=0;k<STEPS;k++){P.x=px;P.z=pz;g.tick(2,1/20);await w(90);}g.dev('camYaw='+a);g.tick(3,1/20);g.step(1,1/60);
  x.drawImage(g.renderer.domElement,(i%C)*W,Math.floor(i/C)*H,W,H);x.fillStyle='#ff0';x.font='14px sans-serif';x.fillText(i+' '+[px,py,pz].map(v=>v.toFixed(0))+' '+g.renderer.info.render.calls,(i%C)*W+4,Math.floor(i/C)*H+14);calls.push(g.renderer.info.render.calls);}
return out.toDataURL('image/jpeg',.88)+'#'+Math.max(...calls);})()
