// Dizengoff Center's seven gates, by walking (an expression, run as it is): from the sidewalk through each gate, along its passage, to the inside
// (building A: to a point of the old paths; B: to the middle of its passage) and back out; each must arrive with its door opening on the way
(()=>{const D=g.dev,P=g.player,O=D('TLVD').dzo,N=D('TLVD').dz.walk.nodes,out=[];
 const walk=(pts)=>{let p={x:pts[0][0],y:0.15,z:pts[0][1]},n=0;for(const t of pts.slice(1)){let k=0;while(Math.hypot(t[0]-p.x,t[1]-p.z)>0.35&&k++<900){const d=Math.hypot(t[0]-p.x,t[1]-p.z);p.x+=(t[0]-p.x)/d*0.09;p.z+=(t[1]-p.z)/d*0.09;D('tlvCollide')(p,0.3);n++;}if(k>=900)return {ok:false,at:[+p.x.toFixed(1),+p.z.toFixed(1)],to:t};}
   return {ok:true,y:D('tlvGroundY')(p.x,p.z,0.3)};};
 O.gates.forEach((G,i)=>{const w=O.walk[i].slice();if(G.b==='A'){const e=w[w.length-1];let b=null,bd=1e9;for(const q of N.slice(0,-40))if(Math.abs(q[1])<1){const d=Math.hypot(q[0]-e[0],q[2]-e[1]);if(d<bd&&d>0.5){bd=d;b=q;}}w.push([b[0],b[2]]);}
   const a=walk(w),b=walk(w.slice().reverse());P.x=G.x+G.e[0];P.z=G.z+G.e[1];P.y=0.15;const q=D('CTR').leaf.find(l=>l.n===G.n);let op=null;if(q){g.freeCam([P.x+G.e[0]*4,1.7,P.z+G.e[1]*4],[G.x,1.6,G.z],60,true);D('camera').position.set(P.x,1.7,P.z);for(let k=0;k<60;k++)D('ctrTick')(1/30);op=+q.k.toFixed(2);}
   out.push([G.n,a.ok?'in':a,b.ok?'out':b,'door',op]);});
 return JSON.stringify(out);})()
