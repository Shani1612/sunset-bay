// Tel Aviv's beach and its promenade, from Jaffa to the port (BEACH_LOG.md). The places are TLVD.bch (tools/tlv/beach.py: OpenStreetMap, the
// municipality's open map and its aerial picture); here they are drawn. Loaded before the game, which hands it what it needs (init).
// city/build_page.py puts it into the published page.
window.BCH=(()=>{
const B={g:{},U:{n:{value:0}}},lin=h=>{const c=new THREE.Color(h).convertSRGBToLinear();return [c.r,c.g,c.b];},cl=(v,a,b)=>v<a?a:v>b?b:v,H=(a,b)=>{const v=Math.sin(a*12.9898+b*78.233)*43758.5453;return v-Math.floor(v);};
const TOP=-1.55,PV=0.15;      // (the dry sand, below the promenade)
let D=null,CH=null,SEA_Y,MATS,WETU,TLVR,TLVD,scene,instanced,lodInstanced,addPost,addLine,groundY,shoreX,ctrPose,ppCrowdGeo,NPC_T,spawnPed,removePed,PEDS,camera,HOUR,tlvCell,tlvTriUp,tlvInPolyXZ,tlvRoadAt,triNew,triCells,BWL,CULLQ,MOBILE;      // (the game's own things, handed over by init)
const row=(A,z)=>{const f=cl((z-D.z0)/D.dz,0,A.length-1.001),i=Math.floor(f);return (A[i]+(A[i+1]-A[i])*(f-i))/10;};
B.init=(d,G0)=>{if(!d)return;({SEA_Y,MATS,WETU,TLVR,TLVD,scene,instanced,lodInstanced,addPost,addLine,groundY,shoreX,ctrPose,ppCrowdGeo,NPC_T,spawnPed,removePed,PEDS,camera,HOUR,tlvCell,tlvTriUp,tlvInPolyXZ,tlvRoadAt,triNew,triCells,BWL,CULLQ,MOBILE}=G0);D=B.D=d;CH={};let n=0;for(let c=35;c<127;c++){if(c===92||c===34)continue;CH[String.fromCharCode(c)]=n++;}
  for(const G of D.grids){G.H=new Float32Array(G.nx*G.nz);for(let i=0;i<G.H.length;i++)G.H[i]=CH[G.h[i]]*0.25;}};
B.wall=z=>row(D.w,z);B.east=z=>row(D.e,z);B.inR=z=>D&&z>D.z0&&z<D.z0+(D.x.length-1)*D.dz;
B.edge=z=>D.edge[cl(Math.floor((z-D.z0)/D.dz),0,D.edge.length-1)];
// the game's coast, by z: the water's line and the paving's edge
B.coast=C=>{if(!D)return;for(let k=0;k<C.n;k++){const z=C.z0+k*C.dz;if(!B.inR(z))continue;C.xs[k]=row(D.x,z);C.bw[k]=Math.max(0.6,row(D.w,z)-C.xs[k]);}};
// the sand's height d metres in from the water's line, over a beach bw wide
B.sandY=(d,bw)=>d<=0?Math.max(SEA_Y-4,SEA_Y+d*0.045):SEA_Y+(TOP-SEA_Y)*Math.pow(Math.min(1,d/Math.min(36,Math.max(6,bw))),0.8);
B.hill=(x,z)=>{if(!D)return 0;for(const G of D.grids){const u=(x-G.x0)/G.d,v=(z-G.z0)/G.d;if(u<0||v<0||u>=G.nx-1||v>=G.nz-1)continue;const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,q=j*G.nx+i;
    return (G.H[q]*(1-a)+G.H[q+1]*a)*(1-b)+(G.H[q+G.nx]*(1-a)+G.H[q+G.nx+1]*a)*b;}return 0;};
// what one stands on, west of the paving: the sand, and the steps up from it
B.beachY=(d,bw)=>{const y=B.sandY(d,bw),t=(d-(bw-2.6))/2.6;return bw<8?(d>0.4?PV:y):t>0?y+(PV-y)*Math.min(1,Math.floor(t*4+0.999)/4):y;};
// (the ground behind the pavements, piece by piece: cut where the paving here begins, tools/tlv/beach.py)
B.fill=(n,cx,cz,Q)=>{const o=[];Q.forEach((q,j)=>{const f=D.fx&&D.fx[n+'_'+j];if(!f)o.push(q);else for(const P of f)o.push(P.map(r=>r.map(p=>new THREE.Vector2(p[0]/10-cx,p[1]/10-cz))));});return o;};
B.own=(x,z)=>!!D&&z>-2350&&z<2330&&x<(z<-1010&&z>-1838?B.wall(z)+9:B.east(z));
// (the port's boards: how far they rise over the flat here)
B.dune=(x,z)=>{const U=D&&D.dune;if(!U||z<U.z0||z>U.z0+U.n-2)return 0;const d=x-B.wall(z);if(d<0||d>U.m-1.01)return 0;const v=z-U.z0,j=Math.floor(v),i=Math.floor(d),a=d-i,b=v-j,h=(p,q)=>U.h.charCodeAt(q*U.m+p)-48;return 0.02*((h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b);};
B.skipPark=A=>{if(!D)return false;let x=0,z=0;for(const p of A.o){x+=p[0]/10;z+=p[1]/10;}x/=A.o.length;z/=A.o.length;return z>1040&&z<2330&&x<B.east(z)+6;};
B.skipWalk=(x,z)=>!!D&&z>-2350&&z<2330&&!(z<-1010&&z>-1838&&x>B.wall(z)+9)&&x<B.east(z)-3;
B.noTree=(x,z)=>!!D&&z>-2350&&z<2330&&x<B.east(z)+24&&!(z<-1010&&z>-1838);
// (the lifeguards' huts, which the map has as houses, are models here; the rest on the sand stands on the sand)
B.fixHouse=b=>{if(!D)return b;if(D.hide.includes(b.id))return null;const x=b.o[0][0]/10,z=b.o[0][1]/10;const K={w1551806592:{h:8,lv:2,kind:'public'},w102537261:{h:7,lv:2,kind:'office'}}[b.id];if(K)return Object.assign({},b,K);      // (the sports centre: two storeys; the museum: dark glass over the old house's walls)
  if(z<-1840&&z>-2350&&x<B.wall(z)+95&&/^(warehouse|yes)$/.test(b.kind||'yes')&&b.h<9)return Object.assign({},b,{kind:'office',lv:2});      // (the port's halls: glazed fronts, lit at night)
  if(!B.inR(z)||x>B.wall(z)-3||z<-1010&&z>-1838&&x>B.wall(z)-1)return b;if((D.items.guard||[]).some(p=>Math.hypot(p[0]/10-x,p[1]/10-z)<11))return null;return Object.assign({},b,{h:Math.min(b.h,3.3)-1.5,base:TOP-0.1,lv:1});};

// ---- the flat ground: one material, the kind (kd) says what is drawn. Metres in the world; u: metres from the paving's edge (the waves)
const N2=`float bN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.0,0.0),vec2(127.1,311.7)),dot(i+vec2(0.0,1.0),vec2(127.1,311.7)),dot(i+1.0,vec2(127.1,311.7))))*43758.5453);return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}
vec2 bH(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5453);}
// (joints: the distance to a cell's edge, the cell's own shade)
vec2 bV(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.0,b=9.0,s=0.0;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(float(x),float(y)),o=bH(i+g),r=g+0.15+0.7*o-f;float d=dot(r,r);if(d<a){b=a;a=d;s=o.x;}else if(d<b)b=d;}return vec2(sqrt(b)-sqrt(a),s);}
vec2 bS(vec2 p,vec2 s){p/=s;float r=floor(p.y);p.x+=0.5*mod(r,2.0)+0.21*mod(r,3.0);vec2 f=fract(p),e=min(f,1.0-f)*s;return vec2(min(e.x,e.y),bH(vec2(floor(p.x),r)).x);}
`;
B.paveMat=()=>{const m=new THREE.MeshStandardMaterial({roughness:0.88,metalness:0});m.extensions={derivatives:true};m.polygonOffset=true;m.polygonOffsetFactor=-1;m.polygonOffsetUnits=-2;
  m.onBeforeCompile=s=>{GFX.matU(s);s.uniforms.bT=GFX.U.t;s.uniforms.bWet=WETU.uWet;
    s.vertexShader='attribute float kd;attribute float ku;varying float vK;varying float vU;varying vec3 vB;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvK=kd;vU=ku;vB=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying float vK;varying float vU;varying vec3 vB;uniform float bT;uniform float bWet;float bR=0.88;vec3 bN3=vec3(0.0);float bV0=0.0;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <map_fragment>',`{vec2 q=vB.xz;float px=length(fwidth(q)),nr=1.0-smoothstep(0.012,0.09,px),k=floor(vK+0.5);float big=bN(q*0.13)*0.6+bN(q*0.9)*0.4;vec3 c=vec3(0.5);
      vec2 r=vec2(q.x*0.963-q.y*0.269,q.x*0.269+q.y*0.963);     // (the slabs lie along the shore)
      vec2 rx=dFdx(r),ry=dFdy(r);vec3 hh=vec3(0.0,0.0,0.5);
      #define LAY(l,m) {vec2 u=r/m;hh=mH(l,u,rx/m,ry/m);c*=mC(l,u,rx/m,ry/m);}

      if(k>13.5){c=vec3(0.045,0.150,0.330);LAY(7.0,3.0)}
      else if(k>12.5)c=vec3(0.55)*(0.8+0.25*bN(q*9.0));
      else if(k>11.5){c=vec3(0.085,0.085,0.087);LAY(7.0,4.0)}
      else if(k<0.5||k>9.5&&k<10.5){      // grey slabs, and circles of broken stone among them
        vec2 a=bS(r,vec2(0.9,0.6));float in_=0.0;
        for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=floor(r/11.0)+vec2(float(x),float(y)),o=bH(g+3.7);if(o.x*o.y>0.42)continue;float R=1.6+4.2*bH(g+9.1).x,d=length(r-(g+0.2+0.6*o)*11.0);if(d<R)in_=mod(floor((R-d)/1.35),2.0)<0.5?1.0:0.0;}
        c=mix(vec3(0.225,0.226,0.225),vec3(0.175,0.176,0.176),in_);if(in_>0.5)LAY(1.0,2.3)else LAY(0.0,2.9)
c*=in_>0.5?1.0:0.95+0.10*bH(floor(r/vec2(2.9,1.45))).x;}
      else if(k<1.5){        // the wave mosaic: arcs of pale and dark stone round centres on either side
        float z=q.y*0.966-q.x*0.259,cell=floor(z/9.5),sd=mod(cell,2.0);vec2 p=vec2(vU-(sd<0.5?0.0:13.0),z-(cell+0.5)*9.5);float d=length(p*vec2(0.86,1.0));
        vec2 p2=vec2(vU-(sd<0.5?13.0:0.0),abs(z-(cell+0.5)*9.5)-9.5);float d2=length(p2*vec2(0.86,1.0));d=d<8.6?d:d2;
        float st=smoothstep(0.42,0.46,abs(fract(d/2.5)-0.5)*1.0+0.19),v=bS(r,vec2(0.10,0.10)).y,j=smoothstep(0.004,0.018,bS(r,vec2(0.10,0.10)).x);
        c=mix(vec3(0.46,0.42,0.345),vec3(0.17,0.165,0.155),st)*(0.94+0.12*v);LAY(2.0,1.9)}
      else if(k<2.5){vec2 a=bS(r,vec2(1.2,0.8));c=vec3(0.285,0.268,0.236)*(0.92+0.16*a.y);LAY(3.0,3.1)c*=mix(1.0,0.5+0.5*smoothstep(0.003,0.014,a.x),nr);}
      else if(k<4.5){        // boards, laid across, in long gentle waves
        float y=r.y+0.35*sin(r.x*0.21),i=floor(y/2.0);vec2 w=vec2(y,r.x+7.3*bH(vec2(i,2.0)).x),wx=dFdx(vec2(r.y+0.35*sin(r.x*0.21),r.x))*0.5,wy=dFdy(vec2(r.y+0.35*sin(r.x*0.21),r.x))*0.5;
        c=mix(vec3(0.185,0.150,0.112),vec3(0.215,0.200,0.178),bN(q*0.07+3.0))*mC(4.0,w*0.5,wx,wy);vec3 h2=mH(4.0,w*0.5,wx,wy);hh=vec3(-h2.y,h2.x,h2.z);
        bR=0.8;}
      else if(k<5.5){c=vec3(0.36,0.26,0.165);LAY(3.0,3.3)}
      else if(k<6.5){float w=bN(q*1.4+bT*0.5)+bN(q*1.9-bT*0.4),ca=pow(1.0-abs(w-1.0),7.0),ln=max(step(1000.0,q.y),smoothstep(0.10,0.14,abs(fract(r.y/2.5)-0.5)));c=mix(vec3(0.02,0.10,0.17),vec3(0.055,0.40,0.50),ln)+0.05*ca*nr;bR=0.08;}
      else if(k<7.5){c=vec3(0.085,0.085,0.087);LAY(7.0,4.0)vec2 p=vec2(r.x,r.y/2.5);float ln=(1.0-smoothstep(0.05,0.07,abs(fract(p.y)-0.5)*2.5))*step(mod(r.x,16.5),10.0);c=mix(c,vec3(0.45),ln*0.8);}
      else if(k<8.5){c=vec3(0.088,0.093,0.096);LAY(7.0,3.0)}
      else if(k<9.5){c=mix(vec3(0.020,0.075,0.070),vec3(0.035,0.11,0.10),bN(q*0.4+bT*0.1));bR=0.06;}
      else{      // (concrete: the steps and the walls, stained where the water runs)
        vec3 g=mU(cross(dFdx(vB),dFdy(vB)));c=vec3(0.35,0.325,0.28)*(0.92+0.16*bS(r,vec2(1.6,0.4)).y);vec3 n0=vec3(0.0);if(abs(g.y)>0.5){LAY(3.0,3.0)}else{c*=mB(3.0,vB,g,3.0,0.8,g);c*=mix(0.62,1.0,smoothstep(0.0,0.9,bN(vec2(r.y*2.3,vB.y*0.6))+0.35));bV0=1.0;bN3=g;}}
      // (the slow patches of the years: the same pictures far larger, and the grime people leave)
      if(bR>0.5){float m2=mL(3.0,q/17.0,dFdx(q)/17.0,dFdy(q)/17.0);c*=mix(1.0,clamp(m2,0.5,1.4),0.45);c*=mix(1.0,0.45+1.1*hh.z,0.55);float sp=bN(q*2.1+40.0);c*=1.0-0.30*smoothstep(0.86,0.95,sp)*(1.0-smoothstep(0.05,0.3,px));bR=clamp(bR+0.25*(0.5-hh.z),0.4,0.98);}
      if(bV0<0.5)bN3=vec3(0.963*hh.x-0.269*hh.y,0.0,-0.269*hh.x-0.963*hh.y);
      diffuseColor.rgb=c*(k>6.5&&k<7.5?0.95+0.08*big:0.86+0.24*big)*mix(1.0,0.62,bWet*step(bR,2.0)*step(0.5,bR));bR=mix(bR,0.30,bWet*0.7*step(0.5,bR));}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=bR;').replace('#include <normal_fragment_maps>','if(bV0>0.5)normal=normalize(mat3(viewMatrix)*bN3);else normal=normalize(normal+mat3(viewMatrix)*bN3*(1.0-0.75*bWet));');};
  m.customProgramCacheKey=()=>'bchPave2';return m;};
const KD={p:0,w:1,c:2,d:4,t:5,b:6,a:7,y:8,q:9,s:11,r:12,m:13,e:14,u:12},LY={r:0.03,c:0.150,p:0.150,d:0.152,a:0.151,t:0.156,b:0.160,q:0.100,y:0.162,w:0.156,e:0.158,u:0.153};
B.ground=()=>{const V=THREE.Vector2,cells={},cell=z=>cells[Math.floor(z/500)]||(cells[Math.floor(z/500)]={P:[],K:[],U:[]});
  const tri=(C,a,b,c,k,u)=>{const up=(b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2])>=0,L=up?[[a,0],[b,1],[c,2]]:[[a,0],[c,2],[b,1]];for(const [p,i] of L){C.P.push(p[0],p[1],p[2]);C.K.push(k);C.U.push(u?u[i]:0);}};
  const skirt=[];for(const [k,o,...hh] of D.areas){const rs=[o,...hh].map(r=>r.map(p=>[p[0]/10,p[1]/10])),pt=[].concat(...rs);let T=[];try{T=THREE.ShapeUtils.triangulateShape(rs[0].map(p=>new V(p[0],p[1])),rs.slice(1).map(r=>r.map(p=>new V(p[0],p[1]))));}catch(e){}
    for(const [a,b,c] of T){const [p,q,r]=[a,b,c].map(i=>pt[i]);if(k!=='y'&&k!=='q'&&k!=='b'&&k!=='r'){const t=triNew(p[0],p[1],q[0],q[1],r[0],r[1]);t.y=k==='g'?0.17:PV;t.is=1;triCells(t,TLVR.gy,8);}if(k==='w')continue;if(k==='g'){tlvTriUp(tlvCell(p[0],p[1]).b.park,[p[0],0.17,p[1]],[q[0],0.17,q[1]],[r[0],0.17,r[1]]);continue;}
      const y=LY[k]||PV;tri(cell(p[1]),[p[0],y,p[1]],[q[0],y,q[1]],[r[0],y,r[1]],KD[k]);}
    if(k==='a'&&TLVD.az&&TLVD.az.bays){const X=rs[0].map(p=>p[0]*0.963-p[1]*0.269),Y=rs[0].map(p=>p[0]*0.269+p[1]*0.963),nn=v=>Math.min(...v),mm=v=>Math.max(...v);      // (its marked bays, for the parked cars: as the lines in paveMat)
      for(let v=Math.ceil(nn(Y)/2.5);v*2.5<mm(Y);v++)for(let u=Math.floor(nn(X)/16.5);u*16.5<mm(X);u++)for(const o of [2.5,7.5]){const p=u*16.5+o,q=v*2.5,at=(a,b)=>tlvInPolyXZ(a*0.963+b*0.269,-a*0.269+b*0.963,rs[0]);if(at(p-2.4,q-1.2)&&at(p+2.4,q-1.2)&&at(p-2.4,q+1.2)&&at(p+2.4,q+1.2))TLVD.az.bays.push([p*0.963+q*0.269,-p*0.269+q*0.963,Math.atan2(0.963,-0.269)]);}}
    if(k!=='y'&&k!=='q'&&k!=='g'&&k!=='w'&&k!=='r')skirt.push(...rs);}      // (its side, seen where it ends at asphalt with no pavement)
  const quad=(C,a,b,c,d,k,u)=>{tri(C,a,b,c,k,u&&[u[0],u[1],u[2]]);tri(C,a,c,d,k,u&&[u[0],u[2],u[3]]);};
  for(const [ax,az,bx,bz] of D.dash||[]){const x=ax/100,z=az/100,u=bx/100-x,v=bz/100-z,l=Math.hypot(u,v),nx=-v/l*0.05,nz=u/l*0.05,y=LY.y+0.004;quad(cell(z),[x-nx,y,z-nz],[x+u-nx,y,z+v-nz],[x+u+nx,y,z+v+nz],[x+nx,y,z+nz],KD.m);}
  for(let z=1255;z<2140;z+=5){const a=B.wall(z),b=B.wall(z+5),y=LY.w;for(let i=0;i<4;i++)quad(cell(z),[a+i*3.25,y,z],[a+i*3.25+3.25,y,z],[b+i*3.25+3.25,y,z+5],[b+i*3.25,y,z+5],1,[i*3.25,i*3.25+3.25,i*3.25+3.25,i*3.25]);}
  {const U=D.dune;if(U){const P=[],I=[],h=(i,j)=>U.h.charCodeAt(j*U.m+i)-48;for(let j=0;j<U.n;j++)for(let i=0;i<U.m;i++)P.push(B.wall(U.z0+j)+i,LY.d+(h(i,j)?0.004+0.02*h(i,j):-0.02),U.z0+j);
    for(let j=1;j<U.n;j++)for(let i=1;i<U.m;i++){if(!(h(i,j)+h(i-1,j)+h(i,j-1)+h(i-1,j-1)))continue;const n=j*U.m+i;I.push(n-U.m-1,n-1,n,n-U.m-1,n,n-U.m);}
    const g=new THREE.BufferGeometry(),n=U.n*U.m;g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('kd',new THREE.BufferAttribute(new Float32Array(n).fill(4),1));g.setAttribute('ku',new THREE.BufferAttribute(new Float32Array(n),1));g.setIndex(I);g.computeVertexNormals();B.duneG=g;}}
  // the edge toward the sand: four long steps, or a wall
  const face=(C,p,q,y0,y1,k)=>{for(const t of [[p[0],y1,p[1]],[p[0],y0,p[1]],[q[0],y0,q[1]],[p[0],y1,p[1]],[q[0],y0,q[1]],[q[0],y1,q[1]]]){C.P.push(...t);C.K.push(k);C.U.push(0);}};
  for(const r of skirt)for(let i=0;i<r.length;i++){const a=r[i],b=r[(i+1)%r.length];if(Math.abs(a[0]-B.wall(a[1]))<0.7)continue;face(cell(a[1]),a,b,0,PV,11);}
  const rails=[];
  for(let i=0;i<D.edge.length;i++){const z=D.z0+i*D.dz,z2=z+D.dz,a=B.wall(z),b=B.wall(z2),e=D.edge[i],C=cell(z),k=11;if(z<-2360||z>2330)continue;
    const w=Math.min(a-row(D.x,z),b-row(D.x,z2));if(e!=='r'&&e!=='b'&&w>8){for(let s=0;s<4;s++){const y=PV+(TOP-PV)*(s+1)/4,x=s*0.65,yt=y-(TOP-PV)/4;face(C,[a-x,z],[b-x,z2],y,yt,k);quad(C,[a-x-0.65,y,z],[a-x,y,z],[b-x,y,z2],[b-x-0.65,y,z2],k);}}
    else face(C,[a,z],[b,z2],w>8?TOP-0.5:SEA_Y-1.5,PV,k);
    if(e==='r'||e==='b'){rails.push([a,z,b,z2]);addLine(a+0.2,z,b+0.2,z2,0.15,0,-3,2);}}
  const M=B.pave=B.paveMat();M.side=THREE.DoubleSide;for(const i in cells){const C=cells[i],g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(C.P,3));g.setAttribute('kd',new THREE.Float32BufferAttribute(C.K,1));g.setAttribute('ku',new THREE.Float32BufferAttribute(C.U,1));g.computeVertexNormals();const m=new THREE.Mesh(g,M);m.receiveShadow=true;m.name='BCH_pave';scene.add(m);}
  if(B.duneG){const m=new THREE.Mesh(B.duneG,M);m.receiveShadow=true;m.name='BCH_dune';scene.add(m);}
  // the hills
  const LC={g:lin('#5d7a3a'),c:lin('#c0ac88'),k:lin('#6b6a42'),'.':lin('#c2b79f')};
  for(const G of D.grids){const P=[],C=[],I=[];for(let j=0;j<G.nz;j++)for(let i=0;i<G.nx;i++){const n=j*G.nx+i,x=G.x0+i*G.d,z=G.z0+j*G.d,c=LC[G.k[n]],s=0.80+0.4*H(x*0.37,z*0.41);P.push(x,G.H[n]>0.05?G.H[n]:-0.4,z);C.push(c[0]*s,c[1]*s,c[2]*s);
      if(i&&j&&(G.H[n]||G.H[n-1]||G.H[n-G.nx]||G.H[n-G.nx-1]))I.push(n-G.nx-1,n-1,n,n-G.nx-1,n,n-G.nx);}
    const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();const m=new THREE.Mesh(g,B.hillMat());m.receiveShadow=m.castShadow=true;m.name='BCH_hill';scene.add(m);}
  B.rails=rails;};
B.hillMat=()=>{if(B.hm)return B.hm;const m=B.hm=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.96});m.extensions={derivatives:true};m.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='varying vec3 vB;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvB=(modelMatrix*vec4(transformed,1.0)).xyz;');
  // (the kurkar cliff: its layered stone where it is steep, dry grass and earth between, green only where it is watered)
  s.fragmentShader='varying vec3 vB;vec3 bN3;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    {vec2 q=vB.xz;vec3 g=mU(cross(dFdx(vB),dFdy(vB)));if(g.y<0.0)g=-g;float gr=smoothstep(0.02,0.07,diffuseColor.g-diffuseColor.r),st=smoothstep(0.80,0.66,g.y+0.10*(bN(q*0.8)-0.5));
     vec3 n1=g,n2=g,k=vec3(0.50,0.385,0.245)*(0.80+0.4*bN(vec2(vB.y*1.1,(q.x+q.y)*0.03)))*mB(6.0,vB,vec3(g.x,g.y*0.35,g.z),4.6,1.1,n1),d=mix(vec3(0.33,0.265,0.165),vec3(0.115,0.128,0.050),max(gr,0.65*smoothstep(0.45,0.7,bN(q*0.21))))*mB(10.0,vB,vec3(0.0,1.0,0.0),2.3,0.9,n2);
     diffuseColor.rgb=mix(d,k,st*(1.0-gr))*(0.78+0.4*bN(q*0.13));bN3=normalize(mix(n2,n1,st*(1.0-gr)));}`).replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*bN3);');};m.customProgramCacheKey=()=>'bchHill2';return m;};

// ---- the kit: small models with their colours in the points
// (a colour may carry the material it is of, m: the layer of GFX.MAT)
const tag=(a,m)=>{a.m=m;a.map=f=>tag(Array.prototype.map.call(a,f),m);return a;};
const Kit=()=>{const P=[],C=[],I=[],MT=[],K={sh:1};K.quad=(a,b,c,d,k)=>{const n=P.length/3,t=k.m===undefined?-1:k.m;MT.push(t,t,t,t);for(const p of [a,b,c,d]){P.push(p[0],p[1],p[2]);C.push(k[0],k[1],k[2]);}I.push(n,n+1,n+2,n,n+2,n+3);};
  K.tri=(a,b,c,k)=>{const n=P.length/3,t=k.m===undefined?-1:k.m;MT.push(t,t,t);for(const p of [a,b,c]){P.push(...p);C.push(...k);}I.push(n,n+1,n+2);};
  K.box=(x0,x1,y0,y1,z0,z1,k)=>{const q=(a,b,c,d,s)=>K.quad(a,b,c,d,k.map(v=>v*s));q([x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0],1);q([x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],0.7);q([x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1],0.95);q([x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0],0.95);q([x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],0.95);q([x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],0.95);};
  K.tube=(a,b,r,k,n=6,r2)=>{const d=new THREE.Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize(),u=new THREE.Vector3(Math.abs(d.y)>0.9?1:0,Math.abs(d.y)>0.9?0:1,0).cross(d).normalize(),w=d.clone().cross(u);r2=r2===undefined?r:r2;
    for(let i=0;i<n;i++){const f=(p,j,R)=>{const s=Math.sin(j/n*6.28318)*R,c=Math.cos(j/n*6.28318)*R;return [p[0]+u.x*c+w.x*s,p[1]+u.y*c+w.y*s,p[2]+u.z*c+w.z*s];};K.quad(f(a,i,r),f(a,i+1,r),f(b,i+1,r2),f(b,i,r2),k);}};
  K.path=(L,r,k,n)=>{for(let i=1;i<L.length;i++)K.tube(L[i-1],L[i],r,k,n);};
  K.disc=(x,y,z,r,k,n=14,dy=0)=>{for(let i=0;i<n;i++){const a=i/n*6.28318,b=(i+1)/n*6.28318;K.tri([x,y,z],[x+Math.sin(a)*r,y+dy,z+Math.cos(a)*r],[x+Math.sin(b)*r,y+dy,z+Math.cos(b)*r],k);}};
  K.ring=(x,y,z,r,t,k,ax,n=14)=>{for(let i=0;i<n;i++){const f=j=>{const a=j/n*6.28318,s=Math.sin(a)*r,c=Math.cos(a)*r;return ax==='x'?[x,y+s,z+c]:[x+s,y,z+c];};K.tube(f(i),f(i+1),t,k,4);}};
  K.geo=()=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setAttribute('mt',new THREE.Float32BufferAttribute(MT,1));g.setIndex(I);g.computeVertexNormals();return g;};K.n=()=>I.length/3;return K;};
const c_={wht:lin('#e9e6de'),stl:lin('#5a5f63'),drk:lin('#2e3134'),con:lin('#b9b1a2'),slat:lin('#4a4541'),hex:lin('#a49a82'),hexd:lin('#7d745f'),red:lin('#a8463a'),org:lin('#bd6a45'),blu:lin('#3f6fb5'),pur:lin('#6d4fa8'),tile:lin('#6e3427'),
  gls:[0.02,0.03,0.04],wood:lin('#9a7752'),woodd:lin('#6d5238'),cream:lin('#e6dcc2'),teal:lin('#2c8a86'),blk:lin('#1b1b1c'),alu:lin('#b8bcbf'),trk:lin('#8a7a66'),skt:lin('#94805a'),lf:lin('#73844a'),lfd:lin('#566a38'),net:lin('#d8dcd8'),yel:lin('#e0b23a')};
for(const [m,L] of [[11,'wht'],[3,'con tile'],[4,'slat hex hexd wood woodd trk'],[12,'red org pur cream yel'],[13,'lf lfd skt']])for(const n of L.split(' '))tag(c_[n],m);
const M={};      // (the models: each a function giving {solid, glow}; +z faces along the shore, -x the sea)
// (the northern beaches' umbrellas of coloured cloth, six gores each)
const hexc=L=>()=>{const K=Kit(),R=3.0,c=L.map(h=>tag(lin(h),12));K.tube([0,0,0],[0,3.35,0],0.07,c_.alu,8);K.tube([0,0,0],[0,0.14,0],0.26,c_.con,10);for(let i=0;i<6;i++){const f=(j,t)=>[Math.sin(j/6*6.28318)*R*t,3.3-0.85*t+0.10*t*t,Math.cos(j/6*6.28318)*R*t],k=c[i%c.length];
    for(let s=0;s<3;s++)K.quad(f(i,(s+1)/3),f(i+1,(s+1)/3),f(i+1,s/3+0.001),f(i,s/3+0.001),k);const a=f(i,1),b=f(i+1,1);K.quad([a[0],a[1]-0.16,a[2]],[b[0],b[1]-0.16,b[2]],b,a,k.map(v=>v*0.85));K.tube([0,2.75,0],f(i,0.98),0.02,c_.alu,4);}return {s:K};};
M.hexc0=hexc(['#d8b02c','#b8382c','#2f6fa8']);M.hexc1=hexc(['#c9402f','#e0bd45','#3d8a55']);
// (a playground under a blue cloth: a tower with its slide, a swing, a round of springs)
M.play=()=>{const K=Kit(),bl=tag(lin('#1f5fae'),12),yl=lin('#e0b030'),rd=lin('#c03a2c'),W=6.5,h=(u,v)=>4.6-1.5*(1-Math.pow(2*u-1,2))*(1-Math.pow(2*v-1,2))+(u<0.5===v<0.5?0.9:0)*Math.abs(2*u-1)*Math.abs(2*v-1);
  for(const u of [0,1])for(const v of [0,1])K.tube([(u-0.5)*2.16*W,0,(v-0.5)*2.16*W],[(u-0.5)*2*W,h(u,v),(v-0.5)*2*W],0.09,c_.stl,6);const n=8;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const f=(a,b)=>{const u=a/n,v=b/n;return [(u-0.5)*2*W*(1-0.16*(1-Math.pow(2*v-1,2))),h(u,v),(v-0.5)*2*W*(1-0.16*(1-Math.pow(2*u-1,2)))];};K.quad(f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j),bl);}
  K.box(-W,W,0,0.03,-W,W,lin('#8d7a5c'));for(const x of [-3.2,-1.8])for(const z of [-0.7,0.7])K.tube([x,0,z],[x,2.6,z],0.05,rd,6);K.box(-3.25,-1.75,1.25,1.32,-0.75,0.75,c_.woodd);K.box(-3.35,-1.65,2.6,2.68,-0.85,0.85,yl);K.quad([-1.75,1.3,0.3],[0.9,0.25,0.3],[0.9,0.25,-0.3],[-1.75,1.3,-0.3],yl);for(const s of [-0.3,0.3])K.tube([-1.75,1.42,s],[0.9,0.38,s],0.035,yl,5);for(let i=1;i<5;i++)K.tube([-3.3,i*0.25,-0.35],[-3.3,i*0.25,0.35],0.022,c_.stl,4);
  for(const z of [2.4,5.0])for(const s of [-1,1])K.tube([3.0+s*0.9,0,z],[3.0,2.3,z],0.045,bl,6);K.tube([3.0,2.3,2.4],[3.0,2.3,5.0],0.05,bl,6);for(const z of [3.1,4.3]){for(const s of [-0.22,0.22])K.tube([3.0,2.3,z+s],[3.0,0.55,z+s],0.01,c_.stl,3);K.box(2.88,3.12,0.5,0.55,z-0.24,z+0.24,c_.blk);}
  for(const [x,z] of [[2.6,-2.6],[4.2,-1.4]]){K.tube([x,0,z],[x,0.42,z],0.09,c_.stl,6);K.box(x-0.13,x+0.13,0.42,0.72,z-0.42,z+0.42,rd);K.tube([x-0.2,0.86,z+0.22],[x+0.2,0.86,z+0.22],0.02,yl,4);}return {s:K};};
// (Clore's row of tall slanting posts, a long rail hung from them by cables)
M.cabl=()=>{const K=Kit(),g=lin('#8d9294');for(const z of [-9,-3,3,9]){K.tube([0,0,z],[0,6.2,z],0.17,g,12);K.tube([0,6.2,z],[0,6.45,z+0.06],0.17,g,12,0.02);}K.box(-0.10,0.10,4.05,4.25,-14,14,g);for(const z of [-9,-3,3,9])for(const s of [-1,1])K.tube([0.05,5.9,z],[0.05,4.25,z+s*2.7],0.014,c_.stl,3);
  for(const z of [-6,0,6]){K.box(1.0,1.7,0.36,0.46,z-1.3,z+1.3,c_.woodd);for(const s of [-1,1])K.box(1.15,1.55,0,0.36,z+s*0.9-0.1,z+s*0.9+0.1,c_.con);}return {s:K};};
// (sea lavender on the cliff)
M.lav=()=>{const K=Kit(),v=lin('#8c78c4'),w=lin('#b3a3dd'),s=lin('#55683a');for(let i=0;i<15;i++){const a=i*2.4,r=0.10+0.30*((i*7%15)/15),h=0.32+0.28*((i*4%15)/15),x=Math.sin(a)*r,z=Math.cos(a)*r;K.tube([x*0.3,0,z*0.3],[x,h,z],0.008,s,3);const e=0.075,k=i%3?v:w;K.tri([x-e,h,z-e],[x+e,h,z-e],[x,h+0.05,z+e],k);K.tri([x-e,h+0.02,z+e],[x,h+0.07,z-e],[x+e,h+0.02,z+e],k);}return {s:K};};
M.hex=()=>{const K=Kit(),R=2.95;K.tube([0,0,0],[0,2.62,0],0.09,c_.stl,8,0.07);K.tube([0,0,0],[0,0.12,0],0.24,c_.con,10);
  for(let i=0;i<6;i++){const a=i/6*6.28318,b=(i+1)/6*6.28318,p=[Math.sin(a)*R,2.62,Math.cos(a)*R],q=[Math.sin(b)*R,2.62,Math.cos(b)*R],n=9;K.tube([0,2.5,0],[p[0],2.56,p[2]],0.035,c_.stl,4);
    for(let j=0;j<n;j++){const u=(j+0.12)/n,v=(j+0.9)/n,s=j%2?0.88:1.05,f=(e,t)=>[e[0]*t,2.98-0.34*t,e[2]*t];K.quad(f(p,v),f(q,v),f(q,u),f(p,u),c_.hex.map(x=>x*s));}K.quad([p[0],2.56,p[2]],[q[0],2.56,q[2]],[q[0],2.68,q[2]],[p[0],2.68,p[2]],c_.hexd);}
  return {s:K};};
M.pergola=()=>{const K=Kit(),W=6.3,y=4.1;for(const x of [-2.1,2.1])for(const z of [-2.6,0,2.6]){K.box(x-0.11,x+0.11,0,y,z-0.11,z+0.11,c_.drk);K.box(x-0.2,x+0.2,0,0.05,z-0.2,z+0.2,c_.stl);}
  for(const x of [-2.1,2.1])K.box(x-0.09,x+0.09,y,y+0.30,-W+0.2,W-0.2,c_.drk);for(let i=0;i<8;i++){const z=-W+0.45+i*(2*W-0.9)/7;K.box(-W+0.1,W-0.1,y+0.18,y+0.30,z-0.05,z+0.05,c_.drk);}
  for(let i=0;i<46;i++){const x=-W+0.08+i*(2*W-0.16)/45;K.box(x-0.045,x+0.045,y+0.30,y+0.40,-W,W,c_.slat);}
  for(const s of [-1,1]){K.box(-W,W,y+0.16,y+0.42,s*W-0.05,s*W+0.05,c_.drk);K.box(s*W-0.05,s*W+0.05,y+0.16,y+0.42,-W,W,c_.drk);}
  for(const z of [-1.3,1.3])K.box(-1.5,1.5,0.38,0.46,z-0.28,z+0.28,c_.woodd),K.box(-1.3,-1.1,0,0.38,z-0.2,z+0.2,c_.con),K.box(1.1,1.3,0,0.38,z-0.2,z+0.2,c_.con);return {s:K};};
M.sail=()=>{const K=Kit(),n=8,h=(u,v)=>3.1+1.5*Math.pow(2*u-1,2)-1.05*Math.pow(2*v-1,2)*0.9+0.4*v,e=(u,v)=>{const pu=0.55*(1-Math.pow(2*v-1,2)),x=(u-0.5)*2*(3.6-pu*0.6),z=(v-0.5)*2*(3.6-0.55*(1-Math.pow(2*u-1,2)));return [x,h(u,v),z];};
  for(let i=0;i<n;i++)for(let j=0;j<n;j++)K.quad(e(i/n,(j+1)/n),e((i+1)/n,(j+1)/n),e((i+1)/n,j/n),e(i/n,j/n),c_.cream);
  for(const [u,v] of [[0,0],[1,0],[0,1],[1,1]]){const p=e(u,v),x=p[0]*1.12,z=p[2]*1.12;K.tube([x*1.05,0,z*1.05],[x,p[1]+0.25,z],0.085,c_.alu,7,0.06);K.tube([x,p[1]+0.15,z],p,0.015,c_.stl,3);}return {s:K};};
M.guard=()=>{const K=Kit(),G=Kit(),S=Kit(),b=1.9,f=b+0.12;      // (up on its base, windows all round, the brown roof over them, a balcony to the sea at -x, stairs behind)
  K.box(-2.0,2.2,0,b,-2.0,2.0,c_.wht);K.box(-2.02,2.22,0.9,1.25,-2.02,2.02,c_.blu);K.box(-0.4,0.5,0.05,1.75,1.98,2.04,c_.stl);K.box(-3.5,2.9,b,f,-2.7,2.7,c_.con);
  for(const z of [-2.5,2.5]){K.tube([-3.3,0,z],[-3.3,b,z],0.09,c_.stl,6);K.tube([2.7,0,z],[2.7,b,z],0.09,c_.stl,6);}
  const X0=-1.9,X1=2.2,Z=2.0,s=f+0.85,t=f+1.95,r=f+2.35;K.box(X0,X1,f,s,-Z,Z,c_.wht);K.box(X0,X1,t,r,-Z,Z,c_.wht);
  for(const x of [X0+0.06,0.15,X1-0.06])for(const z of [-Z+0.06,Z-0.06])K.box(x-0.06,x+0.06,s,t,z-0.06,z+0.06,c_.wht);for(const z of [-0.66,0.66])for(const x of [X0+0.06,X1-0.06])K.box(x-0.05,x+0.05,s,t,z-0.05,z+0.05,c_.wht);
  K.box(X0+0.1,X1-0.1,s,t,-Z+0.1,Z-0.1,c_.gls);
  for(const z of [-Z-0.02,Z+0.02])S.box(X0+0.1,X1-0.1,s-0.03,t+0.03,z-0.03,z+0.03,c_.con);for(const x of [X0-0.02,X1+0.02])S.box(x-0.03,x+0.03,s-0.03,t+0.03,-Z+0.1,Z-0.1,c_.con);      // (its shutters, down at night)
  const e=[-2.75,3.0,2.8],y1=r,y2=r+1.25,q=[[e[0],y1,-e[2]],[e[1],y1,-e[2]],[e[1],y1,e[2]],[e[0],y1,e[2]]],u=[-0.8,y2,0],v=[1.1,y2,0],T=c_.tile,n=7;
  const roof=(a,b,c,d,k)=>{for(let i=0;i<n;i++){const L=(p,q,t)=>p.map((x,j)=>x+(q[j]-x)*t),lo=i/n,hi=(i+1)/n,up=0.035,A=L(a,d,lo),B2=L(b,c,lo),C2=L(b,c,hi),D2=L(a,d,hi);A[1]+=up;B2[1]+=up;K.quad(A,B2,C2,D2,T.map(x=>x*k*(i%2?0.9:1.06)));}};
  roof(q[3],q[2],v,u,1);roof(q[1],q[0],u,v,1);roof(q[2],q[1],v,v,0.9);roof(q[0],q[3],u,u,0.9);K.quad(q[0],q[1],q[2],q[3],c_.woodd);
  const rl=(L)=>{for(const h of [0.45,0.95])K.path(L.map(p=>[p[0],p[1]+h,p[2]]),0.025,c_.stl,4);for(const p of L)K.tube(p,[p[0],p[1]+0.97,p[2]],0.03,c_.stl,4);};rl([[X0,f,-2.6],[-3.4,f,-2.6],[-3.4,f,-0.9],[-3.4,f,0.9],[-3.4,f,2.6],[X0,f,2.6]]);
  for(let i=0;i<9;i++){const y=f*(i+1)/10,x=5.3-i*0.27;K.box(x-0.15,x+0.15,y-0.05,y,-0.5,0.5,c_.wood);}for(const z of [-0.55,0.55]){K.tube([5.5,0,z],[2.9,f,z],0.05,c_.stl,4);K.tube([5.5,0.95,z],[2.9,f+0.95,z],0.025,c_.stl,4);K.tube([5.5,0,z],[5.5,0.95,z],0.03,c_.stl,4);K.tube([4.2,f/2,z],[4.2,f/2+0.95,z],0.03,c_.stl,4);}
  K.tube([-3.2,b,2.45],[-3.2,f+5.2,2.45],0.035,c_.alu,5);K.quad([-3.2,f+4.3,2.45],[-3.2,f+4.3,3.7],[-3.2,f+5.1,3.7],[-3.2,f+5.1,2.45],tag(lin('#ece9e2'),12));K.box(-2.1,-1.8,r+0.05,r+0.35,-0.25,0.25,c_.drk);
  const bd=(x,z,k)=>{for(let i=0;i<8;i++){const w=j=>0.30*Math.sin(Math.PI*(0.08+0.84*j/8)),y=j=>0.1+j*0.36;K.quad([x+y(i)*0.12,y(i),z-w(i)],[x+y(i)*0.12,y(i),z+w(i)],[x+y(i+1)*0.12,y(i+1),z+w(i+1)],[x+y(i+1)*0.12,y(i+1),z-w(i+1)],k);}};bd(2.3,1.35,c_.yel);bd(2.3,-1.5,c_.red);
  G.box(0.0,0.3,t+0.1,t+0.14,-0.6,0.6,[1,0.9,0.7]);return {s:K,shut:S};};
const lounger=(K,x,z,k)=>{for(const u of [-0.8,0.55])for(const w of [-0.26,0.26])K.box(x+u-0.02,x+u+0.02,0,0.3,z+w-0.02,z+w+0.02,c_.alu);K.box(x-0.95,x+0.35,0.28,0.33,z-0.31,z+0.31,k);K.quad([x+0.35,0.33,z+0.31],[x+0.95,0.78,z+0.31],[x+0.95,0.78,z-0.31],[x+0.35,0.33,z-0.31],k);};
const umb=(K,k,x,z,R,y,n)=>{if(k.m!==12)k=tag([...k],12);K.tube([x,0,z],[x,y+0.42,z],0.03,c_.alu,5);for(let i=0;i<n;i++){const a=i/n*6.28318,b=(i+1)/n*6.28318,p=[x+Math.sin(a)*R,y,z+Math.cos(a)*R],q=[x+Math.sin(b)*R,y,z+Math.cos(b)*R],s=i%2?1:0.9;K.tri([x,y+0.42,z],p,q,k.map(v=>v*s));K.quad([p[0],y-0.14,p[2]],[q[0],y-0.14,q[2]],q,p,k.map(v=>v*0.85));}};
for(const [n,k] of [['bed0','wht'],['bed1','blu'],['bed2','pur']]){M[n]=()=>{const K=Kit();lounger(K,0,-0.5,c_.org);lounger(K,0,0.6,c_.red);umb(K,c_[k],0.5,0.05,1.25,2.05,8);return {s:K};};
  M[n+'n']=()=>{const K=Kit();for(const z of [-0.5,0.6])for(let i=0;i<2;i++)K.box(-0.95,0.95,0.04+i*0.2,0.18+i*0.2,z-0.31,z+0.31,i?c_.org:c_.red);K.tube([0.5,0,0.05],[0.5,2.45,0.05],0.03,c_.wht,5);K.tube([0.5,1.1,0.05],[0.5,2.4,0.05],0.09,c_[k],7,0.04);return {s:K};};}
M.food=()=>{const K=Kit(),G=Kit(),W=2.6,y=2.75;for(const x of [-W+0.12,W-0.12])for(const z of [-W+0.12,W-0.12])K.tube([x,0,z],[x,y,z],0.05,c_.woodd,5);
  const n=4;for(let i=0;i<n;i++)for(let j=0;j<n;j++){const f=(i,j)=>{const u=i/n*2-1,v=j/n*2-1;return [u*W,y+0.18-0.12*Math.cos(u*3.1)*0.5-0.10*(1-u*u)*(1-v*v),v*W];};K.quad(f(i,j+1),f(i+1,j+1),f(i+1,j),f(i,j),c_.cream);}
  for(const s of [-1,1]){K.box(-W,W,y-0.05,y+0.12,s*W-0.03,s*W+0.03,c_.wood);K.box(s*W-0.03,s*W+0.03,y-0.05,y+0.12,-W,W,c_.wood);}
  for(const [x,z] of [[-1.25,-1.25],[1.25,-1.25],[-1.25,1.25],[1.25,1.25]]){K.box(x-0.4,x+0.4,0.71,0.75,z-0.4,z+0.4,c_.wood);K.tube([x,0,z],[x,0.71,z],0.035,c_.drk,5);K.disc(x,0.02,z,0.24,c_.drk,8);
    for(const s of [-1,1]){const u=z+s*0.68;K.box(x-0.21,x+0.21,0.43,0.47,u-0.2,u+0.2,c_.wht);K.box(x-0.21,x+0.21,0.47,0.86,u+s*0.18-0.015,u+s*0.18+0.015,c_.wht);for(const a of [-0.18,0.18])for(const b of [-0.17,0.17])K.box(x+a-0.015,x+a+0.015,0,0.43,u+b-0.015,u+b+0.015,c_.wood);}}
  for(let i=0;i<7;i++){const t=i/6*2-1,q=[t*W*0.95,y-0.12-0.25*(1-t*t),0];G.box(q[0]-0.05,q[0]+0.05,q[1]-0.06,q[1]+0.05,-0.05,0.05,[1,0.78,0.45]);G.box(-0.05,0.05,q[1]-0.06,q[1]+0.05,q[0]-0.05,q[0]+0.05,[1,0.78,0.45]);}return {s:K,g:G};};
const tent=k=>()=>{const K=Kit(),W=1.45,y=1.95,c=tag(lin(k),12);for(const x of [-W,W])for(const z of [-W,W])K.tube([x,0,z],[x,y,z],0.018,c_.alu,4);const h=(u,v)=>y+0.14-0.34*(1-Math.pow(2*u-1,2))*(1-Math.pow(2*v-1,2));
  for(let i=0;i<5;i++)for(let j=0;j<5;j++){const f=(a,b)=>[(a/5-0.5)*2*W*1.04,h(a/5,b/5),(b/5-0.5)*2*W*1.04];K.quad(f(i,j),f(i,j+1),f(i+1,j+1),f(i+1,j),c);}return {s:K};};      // (a bather's stretched cloth on four thin poles)
M.tent0=tent('#2467a8');M.tent1=tent('#c6cf3a');M.tent2=tent('#dd7a2c');M.tent3=tent('#6db4d6');
M.bulbs=()=>{const K=Kit(),G=Kit(),L=9;K.tube([0,-0.6,-L/2],[0,3.7,-L/2],0.045,c_.drk,6);for(let i=0;i<9;i++){const f=j=>[0,3.65-0.55*(1-Math.pow(j/4.5-1,2)),(j/9-0.5)*L];K.tube(f(i),f(i+1),0.012,c_.drk,3);const p=f(i+0.5);G.tube([p[0],p[1]-0.03,p[2]],[p[0],p[1]-0.07,p[2]],0.018,[1,0.72,0.42],6,0.036);G.tube([p[0],p[1]-0.07,p[2]],[p[0],p[1]-0.12,p[2]],0.036,[1,0.72,0.42],6,0.012);}return {s:K,g:G};};
M.disc=()=>{const K=Kit(),y=2.9,R=1.72;K.tube([0,0,0],[0,y,0],0.06,c_.wht,7);K.disc(0,0.05,0,0.35,c_.stl,12);K.disc(0,y+0.10,0,R,c_.wht,22,-0.06);K.disc(0,y-0.02,0,R,c_.con,22,0.02);for(let i=0;i<22;i++){const a=i/22*6.28318,b=(i+1)/22*6.28318;K.quad([Math.sin(a)*R,y,Math.cos(a)*R],[Math.sin(b)*R,y,Math.cos(b)*R],[Math.sin(b)*R,y+0.04,Math.cos(b)*R],[Math.sin(a)*R,y+0.04,Math.cos(a)*R],c_.wht);}
  K.ring(0,0.44,0,0.75,0.05,c_.woodd,'y',12);for(let i=0;i<4;i++){const a=i*1.5708;K.tube([Math.sin(a)*0.75,0,Math.cos(a)*0.75],[Math.sin(a)*0.75,0.44,Math.cos(a)*0.75],0.03,c_.drk,4);}for(let i=0;i<12;i++){const a=i/12*6.28318,b=(i+1)/12*6.28318;K.quad([Math.sin(a)*0.52,0.47,Math.cos(a)*0.52],[Math.sin(a)*0.98,0.47,Math.cos(a)*0.98],[Math.sin(b)*0.98,0.47,Math.cos(b)*0.98],[Math.sin(b)*0.52,0.47,Math.cos(b)*0.52],c_.wood);}return {s:K};};
M.bench=()=>{const K=Kit();for(const z of [-0.8,0.8]){K.box(-0.30,0.26,0.36,0.42,z-0.03,z+0.03,c_.drk);K.box(-0.26,-0.20,0,0.38,z-0.03,z+0.03,c_.drk);K.box(0.16,0.22,0,0.38,z-0.03,z+0.03,c_.drk);K.tube([0.20,0.38,z],[0.36,0.88,z],0.03,c_.drk,4);K.tube([-0.26,0.42,z],[-0.26,0.63,z],0.02,c_.drk,4);K.tube([-0.28,0.63,z],[0.27,0.63,z],0.02,c_.drk,4);}
  for(let i=0;i<5;i++)K.box(-0.30+i*0.11,-0.21+i*0.11,0.42,0.455,-1.05,1.05,c_.slat);for(let i=0;i<4;i++){const y=0.50+i*0.10,x=0.235+i*0.032;K.box(x,x+0.03,y,y+0.085,-1.05,1.05,c_.slat);}return {s:K};};
M.bin=()=>{const K=Kit();K.tube([0,0.06,0],[0,0.92,0],0.26,c_.stl,14,0.29);K.tube([0,0.92,0],[0,0.99,0],0.30,c_.drk,14,0.22);K.disc(0,0.985,0,0.23,c_.blk,14);K.tube([0,0,0],[0,0.06,0],0.2,c_.drk,10);return {s:K};};
M.shower=()=>{const K=Kit();K.box(-0.95,0.95,0,0.06,-0.95,0.95,c_.con);K.box(-0.17,0.17,0.06,2.15,-0.17,0.17,c_.con);K.box(-0.19,0.19,2.15,2.22,-0.19,0.19,c_.blu);for(const [x,z] of [[1,0],[-1,0],[0,1],[0,-1]]){K.path([[x*0.17,2.0,z*0.17],[x*0.42,2.04,z*0.42],[x*0.50,1.96,z*0.50]],0.022,c_.alu,5);K.tube([x*0.50,1.97,z*0.50],[x*0.51,1.92,z*0.51],0.03,c_.alu,8,0.06);K.tube([x*0.17,1.1,z*0.17],[x*0.21,1.1,z*0.21],0.035,c_.alu,8);}return {s:K};};
M.cabin=()=>{const K=Kit();for(const x of [-0.95,0,0.95])for(const z of [-0.55,0.55])K.tube([x,0,z],[x,2.05,z],0.03,c_.alu,5);for(const x of [-0.95,0,0.95])K.box(x-0.015,x+0.015,0.35,1.85,-0.55,0.55,c_.blu);for(const [a,b] of [[-0.95,0],[0,0.95]]){K.box(a,b,0.35,1.85,0.535,0.565,c_.wht);K.box(a+0.42,b,0.35,1.85,-0.565,-0.535,c_.wht);K.box(a+0.1,b-0.1,0.42,0.46,0.25,0.52,c_.wood);}return {s:K};};
M.tap=()=>{const K=Kit();K.box(-0.14,0.14,0,0.95,-0.14,0.14,c_.stl);K.box(-0.22,0.22,0.95,1.02,-0.2,0.2,c_.alu);K.path([[0,1.02,0.08],[0,1.14,0.08],[0,1.14,-0.04]],0.015,c_.alu,5);K.box(-0.2,0.2,0,0.03,-0.4,0.4,c_.con);return {s:K};};
M.gym=()=>{const K=Kit(),b=c_.blu,p=(x,z,h)=>K.tube([x,0,z],[x,h,z],0.055,c_.stl,7);K.box(-4,4,-0.01,0.03,-4,4,lin('#54433a'));
  for(const [i,h] of [[0,2.1],[1,2.35],[2,2.6]]){p(-3,-3+i*1.5,h+0.1);p(-3,-1.5+i*1.5,h+0.1);K.tube([-3,h,-3+i*1.5],[-3,h,-1.5+i*1.5],0.022,c_.alu,6);}for(const z of [-1,-0.4]){p(0,z,1.3);p(1.8,z,1.3);K.tube([-0.2,1.3,z],[2,1.3,z],0.028,b,6);}
  p(3,-3,2.7);p(3,0.6,2.7);p(2,-3,2.7);p(2,0.6,2.7);K.tube([3,2.6,-3],[3,2.6,0.6],0.04,b,6);K.tube([2,2.6,-3],[2,2.6,0.6],0.04,b,6);for(let i=0;i<9;i++)K.tube([2,2.6,-2.8+i*0.4],[3,2.6,-2.8+i*0.4],0.02,c_.alu,5);
  K.quad([-1.0,0.35,2.2],[-1.0,0.35,2.7],[0.6,0.85,2.7],[0.6,0.85,2.2],b);K.box(-1.0,-0.9,0,0.35,2.25,2.65,c_.stl);K.box(0.5,0.6,0,0.82,2.25,2.65,c_.stl);for(const z of [1.7,3.2])p(2.6,z,1.5);K.box(2.4,2.8,0.5,0.56,1.7,3.2,b);return {s:K};};
M.bikes=()=>{const K=Kit();K.box(-0.35,0.35,0,0.04,-2.6,2.6,c_.stl);K.box(-0.12,0.12,0,1.35,-2.75,-2.45,c_.teal);for(let i=0;i<5;i++){const z=-1.9+i*0.95,k=i===1||i===4?null:c_.teal;K.box(0.05,0.2,0.04,0.75,z-0.08,z+0.08,c_.drk);if(!k)continue;
    for(const x of [-0.18,-1.24]){K.ring(x,0.33,z,0.32,0.022,c_.blk,'z',12);}}return {s:K};};
// (the bikes' wheels stand along x: a ring in the plane x, y)
M.bikes=()=>{const K=Kit(),wh=(x,z)=>{for(let i=0;i<12;i++){const f=j=>[x+Math.sin(j/12*6.28318)*0.32,0.34+Math.cos(j/12*6.28318)*0.32,z];K.tube(f(i),f(i+1),0.02,c_.blk,4);}for(let i=0;i<4;i++){const a=i*0.7854;K.tube([x-Math.sin(a)*0.3,0.34-Math.cos(a)*0.3,z],[x+Math.sin(a)*0.3,0.34+Math.cos(a)*0.3,z],0.004,c_.alu,3);}};
  K.box(0.05,0.4,0,0.05,-2.4,2.4,c_.stl);K.box(0.05,0.35,0,1.35,-2.75,-2.45,c_.teal);K.box(0.03,0.06,0.9,1.2,-2.7,-2.5,c_.gls);
  for(let i=0;i<5;i++){const z=-1.8+i*0.95,k=c_.teal;K.box(0.12,0.26,0.05,0.78,z-0.07,z+0.07,c_.drk);if(i===1||i===4)continue;wh(-0.2,z);wh(-1.26,z);K.path([[-0.2,0.34,z],[-0.36,0.92,z]],0.02,c_.alu,4);K.path([[-0.34,0.82,z],[-0.86,0.36,z],[-1.0,0.86,z],[-0.36,0.62,z]],0.028,k,5);K.tube([-0.86,0.36,z],[-1.26,0.34,z],0.018,k,4);K.tube([-0.33,1.0,z-0.27],[-0.33,1.0,z+0.27],0.016,c_.blk,4);K.tube([-0.36,0.92,z],[-0.33,1.0,z],0.018,c_.alu,4);K.box(-1.16,-0.92,0.88,0.94,z-0.07,z+0.07,c_.blk);K.box(-0.2,0.12,0.5,0.75,z-0.14,z+0.14,c_.stl);}return {s:K};};
M.volley=()=>{const K=Kit();for(const z of [-4.8,4.8]){K.tube([0,0,z],[0,2.55,z],0.05,c_.woodd,6);K.tube([0,2.4,z],[0,0,z*1.35],0.008,c_.net,3);}for(const y of [2.4,1.5])K.box(-0.012,0.012,y-0.035,y+0.035,-4.8,4.8,c_.wht);for(let i=1;i<38;i++){const z=-4.8+i*9.6/38;K.box(-0.004,0.004,1.5,2.4,z-0.005,z+0.005,c_.blk);}for(let i=1;i<8;i++)K.box(-0.004,0.004,1.5+i*0.11,1.508+i*0.11,-4.8,4.8,c_.blk);
  for(const z of [-4,4])K.box(-8,8,0.01,0.03,z-0.03,z+0.03,c_.blu);for(const x of [-8,8])K.box(x-0.03,x+0.03,0.01,0.03,-4,4,c_.blu);return {s:K};};
M.kiosk=()=>{const K=Kit(),G=Kit();K.box(-1.6,1.6,0,2.8,-2.3,2.3,c_.wht);K.box(-1.95,1.85,2.8,2.95,-2.6,2.6,c_.woodd);K.box(-1.65,-1.58,1.05,2.3,-1.7,1.7,c_.gls);K.box(-1.98,-1.55,0.98,1.06,-1.9,1.9,c_.wood);for(let i=0;i<9;i++)K.quad([-1.62,2.55,-1.8+i*0.4],[-2.7,2.15,-1.8+i*0.4],[-2.7,2.15,-1.4+i*0.4],[-1.62,2.55,-1.4+i*0.4],i%2?c_.wht:c_.teal);
  G.box(-1.70,-1.66,1.1,2.25,-1.6,1.6,[0.9,0.68,0.42]);return {s:K,g:G};};
const palm=lo=>()=>{const K=Kit(),h=10.6,n=lo?5:9,st=lo?3:9,bx=t=>0.5*t*t;for(let i=0;i<st;i++){const a=i/st,b=(i+1)/st,r=t=>0.17+0.16*Math.pow(1-t,5)+0.02*(t>0.8?1:0);K.tube([bx(a),a*h,0],[bx(b),b*h,0],r(a)*(lo?1:1.03),c_.trk.map(v=>v*(i%2?0.88:1)),n,r(b)*(lo?1:0.96));}
  const cx=0.5,F=(a,e,L,w,k,dr)=>{const s=Math.sin(a),c=Math.cos(a),ce=Math.cos(e),se=Math.sin(e),o=[cx,h,0],p=(d,u,y)=>[o[0]+s*d*ce+c*u,o[1]+d*se+y,o[2]+c*d*ce-s*u],m=L*0.48;if(!lo)K.tube(o,p(m,0,0),0.02,k.map(v=>v*0.8),3);
      // (a fan: a pleated blade as far as half way, then narrow fingers, their tips hanging)
      const q=lo?4:13,base=p(m*(lo?0.3:0.95),0,0);for(let i=0;i<q;i++){const A=1.62,g0=(i/q*2-1)*A,g1=((i+1)/q*2-1)*A,g=(g0+g1)/2,R=L*0.60*(1-0.13*Math.pow(g/A,2))*(0.9+0.2*H(i,a*7)),ed=(g,R,y)=>p(m+Math.cos(g)*R,Math.sin(g)*R*w,y),pl=i%2?0.05:-0.04,u=ed(g0,R*0.56,pl),v=ed(g1,R*0.56,-pl),t=ed(g,R,-dr*(0.55+0.7*H(i,a*3))),kk=i%2?k:k.map(v=>v*0.8);K.tri(base,u,v,kk);K.tri(u,t,v,kk);}};
  const N=lo?14:34;for(let i=0;i<N;i++){const e=1.35-2.0*(i+0.5)/N;F(i*2.39996,e,1.9+0.4*H(i,1),1,(e<-0.42?c_.skt:i%3?c_.lf:c_.lfd).map(v=>v*(0.85+0.3*H(i,2))),0.45+0.5*(i/N));}
  const S=lo?10:54;for(let i=0;i<S;i++){const y=h-0.30-2.9*(i/S),a=i*2.39996,r=(0.74-0.30*(i/S))*(0.6+0.5*H(i,3)),s=Math.sin(a),c=Math.cos(a),x=cx*0.95;K.tri([x+s*0.16,y+0.3,c*0.16],[x+s*r+c*0.42,y-1.0,c*r-s*0.42],[x+s*r-c*0.42,y-1.15,c*r+s*0.42],c_.skt.map(v=>v*(0.7+0.5*H(i,4))));}
  return {s:K};};
M.palmW=palm(false);M.palmWL=palm(true);
const rock=k=>()=>{const g=new THREE.IcosahedronGeometry(1,MOBILE?0:1),p=g.attributes.position,K=Kit(),q=[];for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),h=H(Math.round(x*50)+k*7,Math.round(y*50)*3+Math.round(z*50)),d=0.92+0.26*h,f=(v,a,b)=>v<a?a+(v-a)*0.25:v>b?b+(v-b)*0.25:v;q.push([f(x*d*1.2,-0.72,0.80),f(y*d,-0.42,0.46),f(z*d,-0.62,0.58)]);}
  for(let i=0;i<q.length;i+=3){const s=0.74+0.42*H(i,k);K.tri(q[i],q[i+1],q[i+2],lin('#a99c84').map(v=>v*(0.9+0.2*(s-0.74)/0.42)));}return {s:K};};
M.rock0=rock(0);M.rock1=rock(1);M.rock2=rock(2);

const mat=()=>{if(MATS.BchKit)return;const k=MATS.BchKit=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.82,side:THREE.DoubleSide});k.extensions={derivatives:true};
  // (each part in its own material, by mt: timber, concrete, plaster, cloth; the bare metal and paint get the salt and the dust. The sun shines through cloth)
  k.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='attribute float mt;varying float vM;varying vec3 vO;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvM=mt;vO=position;');
    s.fragmentShader='varying float vM;varying vec3 vO;vec3 bG;vec3 bN3;float bK=0.0;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      {float m=floor(vM+0.5);bG=mU(cross(dFdx(vO),dFdy(vO)));bN3=bG;vec3 o=vO;float l=m<0.0?3.0:min(m,12.0);if(m==4.0&&abs(bG.y)<0.5)o=o.xyz;else if(m==4.0)o=o.zyx;
       vec3 g=m==4.0&&abs(bG.y)>0.5?bG.zyx:bG,n0=g,n=g,c=mB(l,o,g,m==12.0?0.22:m==4.0?0.9:m==11.0?1.3:1.7,m==12.0?0.5:0.8,n);if(m==4.0&&abs(bG.y)>0.5){n=n.zyx;n0=n0.zyx;}
       bK=length(dFdx(vO))+length(dFdy(vO));bN3=n-n0;diffuseColor.rgb*=mix(vec3(1.0),c,m<0.0?0.22:m>12.5?0.0:m==12.0?0.45:m==11.0?0.38:0.95);
       diffuseColor.rgb*=0.82+0.30*bN(vO.xz*1.3+vO.y*1.9);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.25,0.21,0.155),0.30*(1.0-smoothstep(0.0,0.45,vO.y+0.25*bN(vO.xz*5.0)))*step(-0.2,vO.y));if(m<0.0)bN3*=0.25;if(m>12.5)bN3=vec3(0.0);}`)
      .replace('#include <normal_fragment_maps>',`{vec3 vx=dFdx(-vViewPosition),vy=dFdy(-vViewPosition),ox=dFdx(vO),oy=dFdy(vO);      // (the bend, from the model's space to the eye's by the two sets of derivatives)
        float xx=dot(ox,ox),yy=dot(oy,oy),xy=dot(ox,oy),dt=max(xx*yy-xy*xy,1e-14);vec2 b=vec2(dot(bN3,ox),dot(bN3,oy));vec2 w=vec2(b.x*yy-b.y*xy,b.y*xx-b.x*xy)/dt;normal=normalize(normal+vx*w.x+vy*w.y);}`)
      .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
      #if NUM_DIR_LIGHTS > 0
      if(vM>11.5)reflectedLight.directDiffuse+=directionalLights[0].color*max(0.0,-dot(geometry.normal,directionalLights[0].direction))*diffuseColor.rgb*diffuseColor.rgb*0.55+directionalLights[0].color*0.03*diffuseColor.rgb;
      #endif`);};k.customProgramCacheKey=()=>'bchKit2';
  const r=MATS.BchRock=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95});r.extensions={derivatives:true};r.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='varying vec3 vB;varying vec3 vI;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvB=(modelMatrix*instanceMatrix*vec4(transformed,1.0)).xyz;vI=instanceMatrix[3].xyz;\n#else\nvB=(modelMatrix*vec4(transformed,1.0)).xyz;vI=vec3(0.0);\n#endif');
    s.fragmentShader='varying vec3 vB;varying vec3 vI;vec3 bN3;float bR=0.95;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{float w=vB.y-('+SEA_Y.toFixed(2)+'),id=bN(vI.xz*3.7);vec3 g=mU(cross(dFdx(vB),dFdy(vB)));bN3=normalize(mU(cross(dFdx(vB),dFdy(vB))));diffuseColor.rgb*=mB(5.0,vB+vI*2.7,g,2.4,1.4,bN3)*(0.72+0.5*id);diffuseColor.rgb*=mix(vec3(1.0),mix(vec3(0.92,0.66,0.40),vec3(0.70,0.46,0.27),bN(vB.xz*0.8+7.0)),smoothstep(1060.0,1160.0,vB.z));float wt=1.0-smoothstep(0.35,0.95,w+0.4*bN(vB.xz*0.6)),al=1.0-smoothstep(0.05,0.55,w+0.3*bN(vB.xz*2.6));diffuseColor.rgb*=mix(1.0,0.46,wt);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.030,0.042,0.014),0.75*al);bR=mix(0.95,0.35,wt);}')
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=bR;').replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*bN3);');};r.customProgramCacheKey=()=>'bchRock2';
  MATS.BchGlow=new THREE.MeshStandardMaterial({vertexColors:true,emissive:0xffb060,emissiveIntensity:0,roughness:0.6});};
const T=n=>B.g[n]||(B.g[n]=(()=>{const m=M[n](),k=/^rock/.test(n)?'BchRock':'BchKit',o=[{name:k,mat:MATS[k],geo:m.s.geo()}];if(m.g)o.push({name:'BchGlow',geo:m.g.geo()});if(m.shut)B.g[n+'_shut']={parts:[{name:'BchKit',geo:m.shut.geo()}]};return {parts:o};})());
// a set of one model: [x, y, z, turn, size]; seen to vis metres
const set=(n,L,sh,vis)=>{if(!L.length)return null;const C=instanced(T(n),L,sh,MOBILE?vis*0.6:vis).cull;if(L[0].length>4){C.mats=L.map(([x,y,z,a,k])=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(k>1.25||k<0.6?0:0,a,0)),new THREE.Vector3(k,k,k)));C.r*=1.4;}return C;};
B.tentX=k=>{const o=[];for(let i=0;i<34;i++){if(i%4!==k)continue;const z=-1500+H(i,71)*2500,w=B.wall(z)-shoreX(z);if(w<34||z>-1010&&z<-790)continue;const x=shoreX(z)+10+H(i,72)*(w-22);if(['hex','bed','guard','food','volley'].some(n=>(D.items[n]||[]).some(q=>Math.abs(q[0]/10-x)<6&&Math.abs(q[1]/10-z)<6)))continue;o.push([x,z,H(i,73)*0.6]);}return o;};
// ---- the front row's terraces (D.terr, tools/tlv/beach.py): a slab to a storey, a rail of glass and steel, walls between the flats, and glazed doors behind
const terraces=()=>{if(!D.terr)return;const N=B.nT={value:0},cells={},W=lin('#dcd8ce'),FC=['#e6e2d8','#d9d3c5','#cfcac0','#e2dccd'].map(h=>tag(lin(h),11)),dr=lin('#1c2429'),fr=lin('#3a3f42');
  const g=MATS.BchTerr=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.07,metalness:0.0,transparent:true,side:THREE.DoubleSide,envMapIntensity:1.25});g.onBeforeCompile=s=>{s.uniforms.tN=N;
    s.vertexShader='attribute vec2 rm;varying vec2 vR;varying vec3 vB;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvR=rm;vB=position;');
    // (rm: the flat's own number, 0 for a rail; how far up the door. Behind the panes: curtains, dim rooms, lamps at night)
    s.fragmentShader='varying vec2 vR;varying vec3 vB;uniform float tN;\n'+N2+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      if(vR.x>0.0){float h=fract(vR.x*7.31),w=vB.x+vB.z,cu=step(0.45,h)*step(fract(w*0.21+h*5.0),0.35+0.4*h);diffuseColor.rgb=mix(diffuseColor.rgb*(1.6-vR.y),vec3(0.34,0.32,0.28)*(0.72+0.28*sin(w*38.0)),cu*0.75);
        float fm=step(abs(fract(w*0.62)-0.5),0.018);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.10),fm);float on=step(0.60,fract(vR.x*3.77))*tN;totalEmissiveRadiance+=on*mix(vec3(1.0,0.62,0.30),vec3(1.0,0.80,0.58),h)*(0.16+0.30*h)*(cu>0.5?0.75:0.45+0.55*vR.y)*(1.0-fm);}`);};g.customProgramCacheKey=()=>'bchTerr';
  for(const [X0,Z0,X1,Z1,b0,f,fl,lo,sd] of D.terr){const x0=X0/10,z0=Z0/10,L=Math.hypot(X1/10-x0,Z1/10-z0),ux=(X1/10-x0)/L,uz=(Z1/10-z0)/L,nx=-uz,nz=ux,fh=f/1000,id=Math.floor(z0/500),C=cells[id]||(cells[id]={K:Kit(),P:[],C:[],R:[],I:[],r:{P:[],C:[],R:[]}}),K=C.K,st=sd%5===4&&fl>12?0:sd%5,k=FC[sd%4],
      dp=st===3?1.1:1.55,bw=st===1?3.6:st===4?4.4:5.4,n=Math.max(1,Math.round((L-0.6)/bw)),m=(L-0.6)/n,p=(u,d,y)=>[x0+ux*u+nx*d,y,z0+uz*u+nz*d];
    const q=(a,b,c,d,k)=>K.quad(a,b,c,d,k),G=(T,a,b,c,d,k,al,r)=>{for(const [v,h] of [[a,0],[b,0],[c,1],[a,0],[c,1],[d,1]]){T.P.push(v[0],v[1],v[2]);T.C.push(k[0],k[1],k[2],al);T.R.push(r,h);}};
    for(let s=lo;s<fl;s++){const y=b0/10+s*fh,o=st===1||st===4?m*0.09:0;
      for(let j=0;j<n;j++){const u=0.3+j*m,a=u+o,b=u+m-o,no=(st===4&&(j+s)%2)||(st===1&&n>2&&H(sd,j)<0.28),rn=0.01+H(sd+s*3.1,j*7.7+X0)*0.98;
        G(C,p(u+0.25,0.06,y+0.08),p(u+m-0.25,0.06,y+0.08),p(u+m-0.25,0.06,y+fh-0.42),p(u+0.25,0.06,y+fh-0.42),dr,1,rn);if(no)continue;
        if(o||j===0){const e=o?b:0.3+n*m;q(p(a,0,y+0.04),p(a,dp,y+0.04),p(e,dp,y+0.04),p(e,0,y+0.04),k);q(p(a,0,y-0.18),p(e,0,y-0.18),p(e,dp,y-0.18),p(a,dp,y-0.18),k.map(v=>v*0.9));q(p(a,dp,y-0.18),p(e,dp,y-0.18),p(e,dp,y+0.06),p(a,dp,y+0.06),k);for(const [t,g] of [[a,0],[e,1]])q(p(t,0,y-0.18),p(t,dp,y-0.18),p(t,dp,y+0.04),p(t,0,y+0.04),k);
          if(st===2)q(p(a,dp-0.05,y+0.04),p(e,dp-0.05,y+0.04),p(e,dp-0.05,y+1.02),p(a,dp-0.05,y+1.02),k),q(p(a,dp,y+1.02),p(e,dp,y+1.02),p(e,dp-0.16,y+1.02),p(a,dp-0.16,y+1.02),k);
          else{G(C.r,p(a,dp-0.06,y+0.08),p(e,dp-0.06,y+0.08),p(e,dp-0.06,y+1.02),p(a,dp-0.06,y+1.02),[0.42,0.50,0.50],0.34,0);if(!MOBILE)for(const [y0,y1] of [[1.02,1.07]])q(p(a,dp-0.03,y+y0),p(e,dp-0.03,y+y0),p(e,dp-0.03,y+y1),p(a,dp-0.03,y+y1),fr);}}
        if(!MOBILE&&!o&&j&&(j%2===0||st===3))for(const t of [u-0.07,u+0.07])q(p(t,0,y+0.04),p(t,dp-0.12,y+0.04),p(t,dp-0.12,y+fh-0.18),p(t,0,y+fh-0.18),k);
        if(!MOBILE&&!o&&j&&(j%2===0||st===3))q(p(u-0.07,dp-0.12,y+0.04),p(u+0.07,dp-0.12,y+0.04),p(u+0.07,dp-0.12,y+fh-0.18),p(u-0.07,dp-0.12,y+fh-0.18),k);
        if(!MOBILE&&H(sd+j,s*3)<0.34){const t=u+0.6+H(s,j+sd)*Math.max(0.1,m-2.2),c=H(j,s)<0.5?c_.wood:c_.wht;K.box;q(p(t,0.45,y+0.46),p(t,0.95,y+0.46),p(t+0.6,0.95,y+0.46),p(t+0.6,0.45,y+0.46),c);q(p(t,0.45,y+0.46),p(t+0.6,0.45,y+0.46),p(t+0.6,0.42,y+0.92),p(t,0.42,y+0.92),c);}}}}
  const add=(g,m,nm)=>{const o=new THREE.Mesh(g,m);o.name=nm;o.receiveShadow=true;scene.add(o);return o;};
  for(const i in cells){const C=cells[i],a=C.K.geo();add(a,MATS.BchKit,'BCH_terr').castShadow=!MOBILE;const v=new THREE.BufferGeometry(),A=(n,k,s)=>v.setAttribute(n,new THREE.BufferAttribute(new Float32Array(C[k].concat(C.r[k])),s));A('position','P',3);A('color','C',4);A('rm','R',2);v.computeVertexNormals();add(v,g,'BCH_glass');}};
B.inHouse=(x,z)=>(D.port||[]).some(r=>tlvInPolyXZ(x*10,z*10,r));
B.build=()=>{mat();const I=D.items,at=(n)=>(I[n]||[]).map(([x,z,a,...r])=>[x/10,z/10,a/100,...r]),gy=(x,z)=>groundY(x,z),S=B.S={};
  const put=(n,L,sh,vis,post)=>{const o=L.map(([x,z,a])=>[x,gy(x,z),z,a]);if(post)for(const [x,,z] of o)addPost(x,z,post);return S[n]=set(n,o,sh,vis);};
  {const hc=q=>q[1]>-1600&&q[1]<-1335,A=at('hex');put('hex',A.filter(q=>!hc(q)),true,600,0.15);for(const k of [0,1])S['hexc'+k]=put('hexc'+k,A.filter((q,i)=>hc(q)&&i%2===k),true,600,0.15);}
  put('play',at('play'),true,350);for(const [x,z] of at('play')){for(const [u,v] of [[-2.5,0],[3,2.4],[3,5]])addPost(x+u*0.92+v*0.39,z-u*0.39+v*0.92,0.7);}put('cabl',at('cabl'),true,420);for(const [x,z,a] of at('cabl'))for(const v of [-9,-3,3,9])addPost(x+v*Math.sin(a),z+v*Math.cos(a),0.25);
  {const L=[],n=MOBILE?90:420;for(let i=0;i<9000&&L.length<n;i++){const z=-1600+H(i,81)*560,x=B.wall(z)+9+H(i,82)*20,y=B.hill(x,z);if(y<0.35||H(Math.floor(x/7),Math.floor(z/7))<0.55)continue;L.push([x,y-0.03,z,H(i,83)*6.28,0.8+0.7*H(i,84)]);}S.lav=set('lav',L,false,110);}
put('pergola',at('pergola'),true,900);for(const [x,z,a] of at('pergola'))for(const u of [-2.1,2.1])for(const v of [-2.6,0,2.6])addPost(x+u*Math.cos(a)+v*Math.sin(a),z-u*Math.sin(a)+v*Math.cos(a),0.2);
  {const L=[];for(const [x,z,a,n] of at('sail'))for(let i=0;i<n;i++){const v=(i-(n-1)/2)*7.3;L.push([x+v*Math.sin(a),z+v*Math.cos(a),a]);}put('sail',L,true,600);}
  {const G=at('guard');put('guard',G,true,1100);const o=G.map(([x,z,a])=>[x,gy(x,z),z,a]);S.shut=instanced(B.g.guard_shut,o,false,500).cull;for(const [x,z] of G)for(const d of [-1.5,0,1.5])addPost(x,z+d,1.6);}
  const food=at('food').filter(([x,z])=>x<B.wall(z)-3);put('food',food,true,420);for(const [x,z] of food)for(const u of [-1.25,1.25])for(const v of [-1.25,1.25])addPost(x+u,z+v,0.42);
  {const b=at('bed').filter(([x,z])=>x>shoreX(z)+7&&x<B.wall(z)-5&&(!MOBILE||H(x,z)<0.6));for(const k of [0,1,2]){const L=b.filter(q=>q[3]===k);S['bed'+k]=put('bed'+k,L,true,380);const N=L.map(([x,z,a])=>[x,gy(x,z),z,a]);S['bed'+k+'n']=set('bed'+k+'n',N,false,260);}for(const [x,z] of b)addPost(x,z,0.6);}
  put('disc',at('disc'),true,420,0.7);put('bench',at('bench'),true,170,0.5);put('bin',at('bin'),true,130,0.3);put('shower',at('shower'),true,200,0.3);put('cabin',at('cabin'),true,200,1.0);put('tap',at('tap'),true,120,0.25);put('gym',at('gym'),true,220);
  put('bikes',at('bikes'),true,150,0.8);put('volley',at('volley').filter(([x,z])=>x>shoreX(z)+14&&x<B.wall(z)-5),true,220);put('kiosk',at('kiosk').filter(([x,z])=>x<B.east(z)-7),true,400,2.2);
  {const t=at('tent');for(const k of [0,1,2,3])S['tent'+k]=put('tent'+k,t.filter(q=>q[3]===k&&q[0]>shoreX(q[1])+4&&q[0]<B.wall(q[1])-2).concat(B.tentX(k)),true,240);
    const L=[];for(let z=-2330;z<-1850;z+=9){const x=B.wall(z)+17,x2=B.wall(z+9)+17;if(tlvRoadAt(x,z,1)||B.inHouse(x,z)||B.inHouse(x2,z+9))continue;L.push([x,z+4.5,Math.atan2(x2-x,9)]);addPost(x,z,0.12);}put('bulbs',L,false,420);}      // (strings of bulbs along the port's deck)
  // the rocks: filled in from their outlines, heaped toward the middle
  const R=[[],[],[]],bP=[];let sm=0;for(const o0 of D.rocks){const o=o0.map(p=>[p[0]/10,p[1]/10]),X=o.map(p=>p[0]),Z=o.map(p=>p[1]),x0=Math.min(...X),x1=Math.max(...X),z0=Math.min(...Z),z1=Math.max(...Z),st=MOBILE?2.6:1.9;
    const ed=(x,z)=>{let m=1e9;for(let i=0;i<o.length;i++){const a=o[i],b=o[(i+1)%o.length],u=b[0]-a[0],v=b[1]-a[1],t=cl(((x-a[0])*u+(z-a[1])*v)/(u*u+v*v||1),0,1);m=Math.min(m,Math.hypot(x-a[0]-u*t,z-a[1]-v*t));}return m;};
    for(let x=x0;x<x1;x+=st)for(let z=z0;z<z1;z+=st){const u=x+(H(x,z)-0.5)*1.3,v=z+(H(z,x)-0.5)*1.3;if(!tlvInPolyXZ(u,v,o)||v<-1838&&v>-2350&&u>B.wall(v)-1.5&&u<B.wall(v)+3)continue;const e=ed(u,v),shore=u>B.wall(v)-14&&v>1100&&v<2400,y=SEA_Y-0.25+Math.min(shore?2.2:2.5,e*0.62)+0.35*H(u,v);R[(sm++)%3].push([u,shore?Math.min(y,-0.15):v<-1838&&v>-2350&&u>B.wall(v)-6?Math.min(y,-0.7):y,v,H(v,u)*6.28,st*(0.50+0.32*H(u*3,v))]);}
    for(let i=0;i<o.length;i++){const a=o[i],b=o[(i+1)%o.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]);for(let s=0;s<L;s+=3){const x=a[0]+(b[0]-a[0])*s/L,z=a[1]+(b[1]-a[1])*s/L;if(x<shoreX(z)-4)BWL.push([x,z,1]);}}
    const V=o.map(p=>new THREE.Vector2(p[0],p[1]));for(const t of THREE.ShapeUtils.triangulateShape(V,[]))tlvTriUp(bP,...t.map(i=>[o[i][0],SEA_Y+0.35,o[i][1]]));}
  for(let k=0;k<3;k++)S['rock'+k]=set('rock'+k,R[k],k===0,900);
  {const n=bP.length/5,p=new Float32Array(n*3),c=new Float32Array(n*3).fill(0.16);for(let i=0;i<n;i++)for(let j=0;j<3;j++)p[i*3+j]=bP[i*5+j];const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(c,3));g.computeVertexNormals();const m=new THREE.Mesh(g,MATS.BchRock);m.receiveShadow=true;scene.add(m);}
  // the rail: leaning posts and five lines, as on the real one
  {const K=Kit();for(const [a,z,b,z2] of B.rails){const u=b-a,v=z2-z,L=Math.hypot(u,v),nx=-v/L,nz=u/L,p=(t,y,o)=>[a+u*t-Math.abs(nx)*o*1+0.25,y+PV,z+v*t+nz*0*o];for(let i=0;i<3;i++){const t=(i+0.5)/3;K.path([p(t,0,0),p(t,0.55,0.10),p(t,1.05,-0.10)],0.035,c_.drk,4);}for(let j=0;j<4;j++){const y=0.28+j*0.2,o=y<0.55?0.10*y/0.55:0.10-(y-0.55)*0.4;K.tube(p(0,y,o),p(1,y,o),0.011,c_.stl,3);}K.tube(p(0,1.07,-0.1),p(1,1.07,-0.1),0.035,c_.woodd,5);}
    const m=new THREE.Mesh(K.geo(),MATS.BchKit);m.castShadow=!MOBILE;m.name='BCH_rail';scene.add(m);}
  // (the palms by the sea: tall Washingtonias in their brown skirts)
  {const L=at('treeW').filter((q,i)=>!tlvRoadAt(q[0],q[1],0.4)&&(!MOBILE||i%2===0)).map(([x,z,a,h])=>[x,gy(x,z),z,a,0,0.72+0.45*H(x,z)]);for(const p of L)addPost(p[0],p[2],0.3);lodInstanced(T('palmW'),T('palmWL'),L);}
  terraces();
  B.night(-1);};
B.trees=(TR,palms,H2)=>{if(!D)return;
  // (the cliff's scrub)
  for(const G of D.grids){if(G.d>5)continue;for(let j=0;j<G.nz;j++)for(let i=0;i<G.nx;i++){const n=j*G.nx+i,x=G.x0+i*G.d+(H(i,j)-0.5)*2,z=G.z0+j*G.d+(H(j,i)-0.5)*2;if(G.k[n]==='k'&&G.H[n]>0.8&&H(i*3,j*5)<(MOBILE?0.16:0.38))palms.SH.Shrub.push([x,B.hill(x,z)-0.15,z,H(i,j*7)*6.28,0,0.9+1.1*H(i*7,j)]);}}
for(const [k,n,s,v] of [['treeT','Ficus',0.42,0.22],['treeO','Jacaranda',0.5,0.3]])for(const [x0,z0,a,h] of D.items[k]||[]){const x=x0/10,z=z0/10;if(tlvRoadAt(x,z,0.6)||MOBILE&&H(x,z)>0.55)continue;TR[n].push([x,groundY(x,z),z,a/100,0,s+v*H(z,x)]);addPost(x,z,0.25);}
  for(const [x0,z0,a] of D.items.treeD||[]){const x=x0/10,z=z0/10,k=Math.floor(H(x,z)*3);if(!tlvRoadAt(x,z,0.6)){palms[k].push([x,groundY(x,z),z,a/100,k]);addPost(x,z,0.3);}}};
B.lamps=(lamps,ok,put)=>{if(!D)return;for(const [x0,z0,a] of D.items.lamp||[]){const x=x0/10,z=z0/10;if(!ok(x,z,5,0.4))continue;lamps.push([x,groundY(x,z),z,a/100+(H(x,z)<0.5?Math.PI/2:-Math.PI/2)]);addPost(x,z,0.2);put(x,z);}};
B.night=n=>{if(!B.S||n===B.nn)return;B.nn=n;const S=B.S,dk=n>0.45;MATS.BchGlow.emissiveIntensity=2.6*Math.max(0,n);MATS.BchGlow.visible=n>0.02;if(B.nT)B.nT.value=Math.max(0,n)*0.9;const v=(s,on)=>{if(!s)return;if(s.v0===undefined)s.v0=s.vis;s.vis=on?s.v0:0;};
  v(S.shut,dk);for(const k of [0,1,2,3])v(S['tent'+k],!dk);for(const k of [0,1,2]){v(S['bed'+k],!dk);v(S['bed'+k+'n'],dk);}CULLQ.p.set(1e9,0,0);};
// ---- the people: on the sand and in the shallows (by day), at the restaurants' tables, walking, running and riding along the promenade
const CLR=['#c8452f','#2c6fae','#e2b23a','#1f7f78','#d86f93','#f0ece2','#1d2430','#6b4a9a','#e07b35','#3a3f45','#7fb0c9','#4f8a4a'].map(lin),SKN=['#d9a887','#c68e6a','#e2b697','#a3704e','#8a5a3c'].map(lin);
const pmat=()=>{const m=new THREE.MeshStandardMaterial({roughness:0.85,side:THREE.DoubleSide});m.onBeforeCompile=s=>{s.vertexShader='attribute vec3 aA,aB,aC;varying vec3 vT;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfloat sl=floor(uv.x*8.0);vT=sl<0.5?aA:sl<1.5?aB:sl<2.5?aC:sl<3.5?aC:vec3(0.045,0.032,0.024);');
  s.fragmentShader='varying vec3 vT;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=vT;');};m.customProgramCacheKey=()=>'bchPpl';m.defines={USE_UV:''};return m;};
const PP=[];const mkP=(sex,clip,t,n)=>{const T0=NPC_T.find(q=>q.mod&&q.info.mod===sex);if(!T0)return null;const g=ctrPose(T0,ppCrowdGeo(T0,'crowd_a'),clip,t);for(const k of ['aA','aB','aC'])g.setAttribute(k,new THREE.InstancedBufferAttribute(new Float32Array(n*3),3));
  const m=new THREE.InstancedMesh(g,B.pm||(B.pm=pmat()),n);m.count=0;m.frustumCulled=false;m.castShadow=!MOBILE;m.receiveShadow=true;m.visible=false;m.name='BCH_ppl';scene.add(m);return m;};
const POSE=[['F','Lie',0.2],['M','Lie',0.7],['F','Sit',0.3],['M','Sit',0.6],['F','Talk',0.35],['M','Idle',0.5],['M','Talk',0.6]];
const bathers=()=>{const L=B.L=[];const add=(x,y,z,a,p,when,h)=>{const s=SKN[Math.floor(H(x,z*3)*5)],c=CLR[Math.floor(H(z,x*2)*12)],d=CLR[Math.floor(H(z*2,x)*12)],beach=when==='d';
      L.push({x,y,z,a,p,when,A:beach?(p===1||p===3||p===5||p===6?s:c):c,B:beach?(p===1||p===3||p===5||p===6?c:s):d,C:s});};
  for(const [x0,z0,a] of D.items.bed||[]){const x=x0/10,z=z0/10,h=H(x,z);if(h>0.5||x<shoreX(z)+7||x>B.wall(z)-5)continue;const s=h<0.25?-0.5:0.6,q=a/100;add(x+s*Math.sin(q),groundY(x,z)+0.33,z+s*Math.cos(q),q+(H(z,x)<0.5?0:0)-Math.PI/2,h<0.12?1:0,'d');}
  B.tow=[];for(let k=0;k<(MOBILE?2600:5600);k++){const z=-1850+H(k,1)*3830,bw=B.wall(z)-shoreX(z);if(bw<26||z>-1005&&z<-795||z>1060&&z<1800)continue;const x=shoreX(z)+7+Math.pow(H(k,2),1.4)*(bw-14);if(H(Math.floor(x/16),Math.floor(z/16))<0.42)continue;if((D.items.hex||[]).concat(D.items.bed||[],D.items.guard||[]).some(q=>Math.abs(q[0]/10-x)<4&&Math.abs(q[1]/10-z)<4))continue;
    const n=1+Math.floor(H(k,3)*2.6),y=groundY(x,z);for(let i=0;i<n;i++){const u=x+(H(k,i+5)-0.5)*1.2,v=z+i*1.05,p=H(k,i+9);B.tow.push([u,groundY(u,v)+0.02,v,(H(k,4)-0.5)*0.5,Math.floor(H(k,i+20)*12)]);if(p<0.62)add(u,groundY(u,v)+0.03,v,-Math.PI/2+(H(k,4)-0.5)*0.5,p<0.33?0:1,'d');else if(p<0.8)add(u+1.2,groundY(u,v),v,H(k,30)*6.28,4+Math.floor(H(k,31)*3),'d');}}
  for(let k=0;k<420;k++){const z=-1850+H(k,41)*3850,x=shoreX(z)-2-H(k,42)*20;if(z>-1005&&z<-795||z>1100&&z<1800)continue;add(x,SEA_Y-0.35-H(k,43)*0.75,z,H(k,44)*6.28,4+Math.floor(H(k,45)*3),'d');}
  for(const [x0,z0,a] of D.items.food||[]){const x=x0/10,z=z0/10,q=a/100;for(const [u,v] of [[-1.25,-1.25],[1.25,1.25],[1.25,-1.25]])for(const s of [-1,1]){if(H(x+u,z+s*v)>0.6)continue;const w=v+s*0.66;add(x+u*Math.cos(q)+w*Math.sin(q),groundY(x,z),z-u*Math.sin(q)+w*Math.cos(q),q+(s<0?0:Math.PI),2+(H(z+u,x+s)<0.5?0:1),'e');}}};
B.towMat=()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.97});m.extensions={derivatives:true};m.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='varying vec3 vO;varying float vI;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;vI=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*437.5);transformed.y+=0.02*sin(position.x*7.0+vI*20.0)*cos(position.z*9.0+vI*9.0);');
  s.fragmentShader='varying vec3 vO;varying float vI;\n'+GFX.MAT+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{vec2 u=vO.xz/0.24;diffuseColor.rgb*=mix(vec3(1.0),mC(12.0,u,dFdx(u),dFdy(u)),0.7);float w=vI<0.4?step(0.5,fract(vO.z*(4.0+vI*9.0))):vI<0.65?step(0.72,abs(vO.x)/0.95):0.0;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.62,0.58,0.50),w*0.85);if(abs(vO.x)>0.915)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.6,0.56,0.48),step(0.5,fract(vO.z*70.0))*0.8);diffuseColor.rgb*=0.86+0.22*sin(vO.x*7.0+vI*20.0)*cos(vO.z*9.0+vI*9.0);}');};m.customProgramCacheKey=()=>'bchTow';return m;};
const TMP={m:null,q:null};
const fill=()=>{const c=camera.position,h=HOUR(),day=h>7.5&&h<18.8,ev=h>10||h<0.8,R=MOBILE?75:170,n=POSE.map(()=>0),cap=MOBILE?26:110,up=new THREE.Vector3(0,1,0),one=new THREE.Vector3(0.92,0.92,0.92),v=new THREE.Vector3(),m=TMP.m||(TMP.m=new THREE.Matrix4()),q=TMP.q||(TMP.q=new THREE.Quaternion());
  const N=[];for(const o of B.L){if(o.when==='d'?!day:!ev)continue;const d=Math.abs(o.x-c.x)+Math.abs(o.z-c.z);if(d<R*1.3)N.push([d,o]);}N.sort((a,b)=>a[0]-b[0]);
  for(const [,o] of N){const I=PP[o.p],k=n[o.p];if(!I||k>=cap)continue;q.setFromAxisAngle(up,o.a);m.compose(v.set(o.x,o.y,o.z),q,one);I.setMatrixAt(k,m);const g=I.geometry.attributes;g.aA.setXYZ(k,...o.A);g.aB.setXYZ(k,...o.B);g.aC.setXYZ(k,...o.C);n[o.p]++;}
  PP.forEach((I,i)=>{if(!I)return;I.count=n[i];I.visible=n[i]>0;I.instanceMatrix.needsUpdate=true;for(const k of ['aA','aB','aC'])I.geometry.attributes[k].needsUpdate=true;});
  {const T0=B.towM;let k=0;if(day)for(const t of B.tow){if(k>=T0.instanceMatrix.count)break;if(Math.abs(t[0]-c.x)+Math.abs(t[2]-c.z)>R*1.6)continue;q.setFromAxisAngle(up,t[3]);m.compose(v.set(t[0],t[1],t[2]),q,new THREE.Vector3(1,1,1));T0.setMatrixAt(k,m);const w=CLR[t[4]];T0.setColorAt(k,TMP.c||(TMP.c=new THREE.Color()));T0.instanceColor.setXYZ(k,...w);k++;}T0.count=k;T0.visible=k>0;T0.instanceMatrix.needsUpdate=true;if(T0.instanceColor)T0.instanceColor.needsUpdate=true;}};
// (the riders: electric bicycles and scooters on the cycle track, each a still figure on its machine)
M.ebike=()=>{const K=Kit(),wh=z=>{for(let i=0;i<14;i++){const f=j=>[0,0.31+Math.cos(j/14*6.28318)*0.28,z+Math.sin(j/14*6.28318)*0.28];K.tube(f(i),f(i+1),0.032,c_.blk,5);}for(let i=0;i<4;i++){const a=i*0.785;K.tube([0,0.31-Math.cos(a)*0.27,z-Math.sin(a)*0.27],[0,0.31+Math.cos(a)*0.27,z+Math.sin(a)*0.27],0.005,c_.alu,3);}};
  wh(0.56);wh(-0.56);K.path([[0,0.31,0.56],[0,0.92,0.38],[0,1.02,0.34]],0.024,c_.drk,5);K.path([[0,0.80,0.41],[0,0.36,0.02],[0,0.74,-0.26]],0.035,c_.teal,6);K.tube([0,0.36,0.02],[0,0.31,-0.56],0.022,c_.teal,5);K.tube([0,0.66,-0.22],[0,0.31,-0.56],0.016,c_.teal,4);K.box(-0.05,0.05,0.42,0.62,-0.10,0.02,c_.blk);K.box(-0.09,0.09,0.72,0.79,-0.42,-0.12,c_.blk);K.tube([-0.29,1.03,0.30],[0.29,1.03,0.30],0.018,c_.blk,5);K.box(-0.07,0.07,0.55,0.58,-0.85,-0.40,c_.drk);return {s:K};};
M.scoot=()=>{const K=Kit();for(const z of [0.5,-0.48])for(let i=0;i<10;i++){const f=j=>[0,0.11+Math.cos(j/10*6.28318)*0.09,z+Math.sin(j/10*6.28318)*0.09];K.tube(f(i),f(i+1),0.024,c_.blk,4);}K.box(-0.085,0.085,0.13,0.18,-0.42,0.36,c_.drk);K.path([[0,0.12,0.5],[0,0.30,0.46],[0,1.06,0.34]],0.026,c_.drk,6);K.tube([-0.24,1.07,0.33],[0.24,1.07,0.33],0.018,c_.blk,5);return {s:K};};
const ridersMake=()=>{B.rid=[];const n=MOBILE?8:26;for(const [k,sex,clip,t] of [['ebike','M','Sit',0.5],['scoot','F','Idle',0.2],['scoot','M','Idle',0.6]]){const N=Math.ceil(n/3),g=T(k).parts[0],b=new THREE.InstancedMesh(g.geo,MATS.BchKit,N),p=mkP(sex,clip,t,N);if(!p)return;b.frustumCulled=false;b.castShadow=!MOBILE;b.name='BCH_ride';scene.add(b);p.count=N;p.visible=true;
    for(let i=0;i<N;i++){const c=CLR[Math.floor(H(i,k.length+t*9)*12)],d=CLR[Math.floor(H(i*3,t*7)*12)],s=SKN[i%5],a=p.geometry.attributes;a.aA.setXYZ(i,...c);a.aB.setXYZ(i,...d);a.aC.setXYZ(i,...s);}
    B.rid.push({b,p,k,L:Array.from({length:N},(_,i)=>({z:null,d:i%2?1:-1,v:(k==='ebike'?5.2:4.6)+H(i,t)*1.6,o:0}))});}};
const lane=z=>{const i=Math.round((z-D.z0)/D.dz),c=D.cyc[i];return c?c/10:Math.min(B.east(z)-9,B.wall(z)+11);};
const riders=dt=>{const c=camera.position,R=MOBILE?120:230,m=TMP.m,q=TMP.q,up=new THREE.Vector3(0,1,0),v=new THREE.Vector3(),one=new THREE.Vector3(1,1,1),off=Math.abs(c.x-lane(cl(c.z,-2300,2300)))>260;for(const S of B.rid){S.b.visible=S.p.visible=!off;if(off)continue;S.L.forEach((r,i)=>{if(r.z===null||Math.abs(r.z-c.z)>R+20)r.z=c.z+(r.z===null?(H(i,S.L.length+S.k.length)-0.5)*2*R:(r.z>c.z?-1:1)*R*0.98);r.z+=r.d*r.v*dt;
      const z=cl(r.z,-2280,2280),x0=(lane(z-4)+lane(z)+lane(z+4))/3,x1=(lane(z+r.d*5)+lane(z+r.d*9))/2,tx=x0-r.d*0.8;r.x=r.x===undefined||Math.abs(r.x-tx)>6?tx:r.x+(tx-r.x)*Math.min(1,dt*2.5);r.a=Math.atan2(x1-x0,r.d*7);const hide=z!==r.z||tlvRoadAt(r.x,z,-0.3);q.setFromAxisAngle(up,r.a);const y=hide?-50:groundY(r.x,z)+0.02;m.compose(v.set(r.x,y,z),q,one);S.b.setMatrixAt(i,m);
      const e=S.k==='ebike',b=e?-0.42:-0.10;m.compose(v.set(r.x+Math.sin(r.a)*b,y+(e?0.36:0.18),z+Math.cos(r.a)*b),q,one);S.p.setMatrixAt(i,m);});S.b.instanceMatrix.needsUpdate=S.p.instanceMatrix.needsUpdate=true;}};
const WK=[];
const walkOn=q=>{const o=q.bch;if(o.end){o.dir*=-1;o.end=false;}const P=[];let z=q.z;for(let i=0;i<7;i++){const n=z+o.dir*6;if(!B.inR(n)||n<-2280||n>2250||n>-1000&&n<-800&&o.dir&&0){o.end=true;break;}z=n;const w=B.wall(z),W=Math.min(14,B.east(z)-w-5);if(W<3){o.end=true;break;}const x=w+(W<9?1.6:5.4)+o.f*Math.max(0.5,W-(W<9?2.4:6.6));if(tlvRoadAt(x,z,0.2)){continue;}P.push({x,z});}
  if(!P.length){o.dir*=-1;P.push({x:q.x,z:q.z+o.dir*0.5});}q.mode='path';q.path=P;q.after=()=>walkOn(q);};
const walkers=()=>{const c=camera.position,h=HOUR(),k=h>16.5&&h<23?1:h>7&&h<=16.5?0.6:0.25,z0=cl(c.z,-2250,2230),nr=Math.abs(c.x-B.wall(z0))<170&&Math.abs(z0-c.z)<90&&c.y<90,N=nr?Math.round((MOBILE?20:64)*k):0,R=MOBILE?90:150;
  for(let i=WK.length-1;i>=0;i--){const q=WK[i];if(!PEDS().includes(q)){WK.splice(i,1);continue;}if(Math.abs(q.z-c.z)>R+35||WK.length>N+6){if(q.mode!=='path')continue;WK.splice(i,1);removePed(q);}}
  for(let n=0;WK.length<N&&n<(B.wi?3:N);n++){const z=cl(c.z+(B.wi?(Math.random()<0.5?-1:1)*(R*0.75+Math.random()*R*0.25):(Math.random()*2-1)*R),-2250,2230),w=B.wall(z),W=Math.min(14,B.east(z)-w-5);if(W<3)continue;const q=spawnPed(w+W*0.6,z,true);if(!q)break;const run=Math.random()<0.24;q.bch={f:Math.random(),dir:Math.random()<0.5?1:-1};q.spd=run?3.2+Math.random()*0.8:1.0+Math.random()*0.6;WK.push(q);walkOn(q);}
  if(WK.length>=N)B.wi=true;if(!nr)B.wi=false;};
B.next=q=>{if(!q.bch)return false;walkOn(q);return true;};
let lt=0,fx=1e9,fz=0,fh=0;
B.tick=dt=>{if(!B.S)return;if(!B.L){if(!NPC_T.some(q=>q.mod&&q.info.mod==='F')||!NPC_T.some(q=>q.mod&&q.info.mod==='M'))return;bathers();POSE.forEach(([s,c,t],i)=>PP[i]=mkP(s,c,t,MOBILE?26:110));const K=Kit();for(let i=0;i<8;i++)for(let j=0;j<4;j++){const x=-0.95+i*0.2375,z=-0.42+j*0.21;K.quad([x,0.02,z+0.21],[x+0.2375,0.02,z+0.21],[x+0.2375,0.02,z],[x,0.02,z],[1,1,1]);}B.towM=new THREE.InstancedMesh(K.geo(),B.towMat(),MOBILE?90:420);B.towM.frustumCulled=false;B.towM.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array((MOBILE?90:420)*3),3);B.towM.receiveShadow=true;scene.add(B.towM);TMP.m=new THREE.Matrix4();TMP.q=new THREE.Quaternion();ridersMake();}
  const c=camera.position,h=HOUR();if(Math.abs(c.x-fx)+Math.abs(c.z-fz)>9||Math.abs(h-fh)>0.25){fx=c.x;fz=c.z;fh=h;fill();}riders(dt);if((lt-=dt)<0){lt=0.5;walkers();}};
return B;})();
