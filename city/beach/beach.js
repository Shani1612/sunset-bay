// Tel Aviv's beach and its promenade, from Jaffa to the port (BEACH_LOG.md). The places are TLVD.bch (tools/tlv/beach.py: OpenStreetMap, the
// municipality's open map and its aerial picture); here they are drawn. Loaded before the game, which hands it what it needs (init).
// city/build_page.py puts it into the published page.
window.BCH=(()=>{
const B={g:{},U:{n:{value:0}}},lin=h=>{const c=new THREE.Color(h).convertSRGBToLinear();return [c.r,c.g,c.b];},cl=(v,a,b)=>v<a?a:v>b?b:v,H=(a,b)=>{const v=Math.sin(a*12.9898+b*78.233)*43758.5453;return v-Math.floor(v);};
const TOP=-1.55,PV=0.15;      // (the dry sand, below the promenade)
let D=null,CH=null,SEA_Y,MATS,WETU,TLVR,TLVD,scene,instanced,lodInstanced,addPost,addLine,groundY,shoreX,ctrPose,ppCrowdGeo,NPC_T,spawnPed,removePed,PEDS,camera,HOUR,tlvCell,tlvTriUp,tlvInPolyXZ,tlvRoadAt,triNew,triCells,BWL,CULLQ,MOBILE,CML,STILL,postsNear;      // (the game's own things, handed over by init)
const row=(A,z)=>{const f=cl((z-D.z0)/D.dz,0,A.length-1.001),i=Math.floor(f);return (A[i]+(A[i+1]-A[i])*(f-i))/10;};
B.init=(d,G0)=>{if(!d)return;({SEA_Y,MATS,WETU,TLVR,TLVD,scene,instanced,lodInstanced,addPost,addLine,groundY,shoreX,ctrPose,ppCrowdGeo,NPC_T,spawnPed,removePed,PEDS,camera,HOUR,tlvCell,tlvTriUp,tlvInPolyXZ,tlvRoadAt,triNew,triCells,BWL,CULLQ,MOBILE,CML,STILL,postsNear}=G0);D=B.D=d;CH={};let n=0;for(let c=35;c<127;c++){if(c===92||c===34)continue;CH[String.fromCharCode(c)]=n++;}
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
  if('w42561696 w1180806580 w1180806581 w316947754 w42561697 w42561698 w78047602'.includes(b.id))return null;      // (the port's halls: blender/seafront/port.py)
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
// (the models: city/assets/seafront.glb, blender/make_seafront.py; `nameL` far away, `name_g` what glows; +z faces along the shore, -x the sea)

const mat=()=>{if(MATS.BchKit)return;const k=MATS.BchKit=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.82,side:THREE.DoubleSide});k.extensions={derivatives:true};
  // (each part in its own material, by mt: timber, concrete, plaster, cloth; the bare metal and paint get the salt and the dust. The sun shines through cloth)
  k.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='attribute float mt;varying float vM;varying vec3 vO;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvM=mt;vO=position;');
    s.fragmentShader='varying float vM;varying vec3 vO;vec3 bG;vec3 bN3;float bK=0.0;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      {float m=floor(vM+0.5);bG=mU(cross(dFdx(vO),dFdy(vO)));bN3=bG;vec3 o=vO;float l=m<0.0?3.0:m>13.5?13.0:min(m,12.0);if(m==4.0&&abs(bG.y)<0.5)o=o.xyz;else if(m==4.0)o=o.zyx;
       vec3 g=m==4.0&&abs(bG.y)>0.5?bG.zyx:bG,n0=g,n=g,c=mB(l,o,g,m==12.0?0.22:m==14.0?1.25:m==4.0?0.9:m==11.0?1.3:1.7,m==12.0?0.5:m==14.0?1.6:0.8,n);if(m==4.0&&abs(bG.y)>0.5){n=n.zyx;n0=n0.zyx;}
       bK=length(dFdx(vO))+length(dFdy(vO));bN3=n-n0;diffuseColor.rgb*=mix(vec3(1.0),c,m==-1.0?0.16:m<0.0?0.07:m==13.0?0.0:m==12.0?0.45:m==11.0?0.38:0.95);
       diffuseColor.rgb*=0.82+0.30*bN(vO.xz*1.3+vO.y*1.9);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.25,0.21,0.155),0.30*(1.0-smoothstep(0.0,0.45,vO.y+0.25*bN(vO.xz*5.0)))*step(-0.2,vO.y));if(m<0.0)bN3*=m==-1.0?0.12:0.04;if(m==13.0)bN3=vec3(0.0);}`)
      .replace('#include <normal_fragment_maps>',`{vec3 vx=dFdx(-vViewPosition),vy=dFdy(-vViewPosition),ox=dFdx(vO),oy=dFdy(vO);      // (the bend, from the model's space to the eye's by the two sets of derivatives)
        float xx=dot(ox,ox),yy=dot(oy,oy),xy=dot(ox,oy),dt=max(xx*yy-xy*xy,1e-14);vec2 b=vec2(dot(bN3,ox),dot(bN3,oy));vec2 w=vec2(b.x*yy-b.y*xy,b.y*xx-b.x*xy)/dt;normal=normalize(normal+vx*w.x+vy*w.y);}`)
      .replace('#include <roughnessmap_fragment>','float kM=floor(vM+0.5),roughnessFactor=kM==-1.0?0.46:kM==-2.0?0.34:kM==-3.0?0.06:kM==-4.0?0.42:kM==13.0?0.62:0.88;').replace('#include <metalnessmap_fragment>','float metalnessFactor=kM==-2.0?0.38:0.0;')
      .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
      #if NUM_DIR_LIGHTS > 0
      if(vM>11.5&&vM<13.5)reflectedLight.directDiffuse+=directionalLights[0].color*max(0.0,-dot(geometry.normal,directionalLights[0].direction))*diffuseColor.rgb*diffuseColor.rgb*0.55+directionalLights[0].color*0.03*diffuseColor.rgb;
      #endif`);};k.customProgramCacheKey=()=>'bchKit3';
  const r=MATS.BchRock=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95});r.extensions={derivatives:true};r.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='varying vec3 vB;varying vec3 vI;varying vec3 vG;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n#ifdef USE_INSTANCING\nvB=(modelMatrix*instanceMatrix*vec4(transformed,1.0)).xyz;vI=instanceMatrix[3].xyz;vG=mat3(modelMatrix)*mat3(instanceMatrix)*normal;\n#else\nvB=(modelMatrix*vec4(transformed,1.0)).xyz;vI=vec3(0.0);vG=mat3(modelMatrix)*normal;\n#endif');
    s.fragmentShader='varying vec3 vB;varying vec3 vI;varying vec3 vG;vec3 bN3;float bR=0.95;\n'+GFX.MAT+N2+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{float w=vB.y-('+SEA_Y.toFixed(2)+'),id=bN(vI.xz*3.7);vec3 g=mU(vG);bN3=g;diffuseColor.rgb*=mB(5.0,vB+vI*2.7,g,2.4,1.4,bN3)*(0.72+0.5*id);diffuseColor.rgb*=mix(vec3(1.0),mix(vec3(0.93,0.74,0.52),vec3(0.70,0.52,0.36),bN(vB.xz*0.8+7.0)),smoothstep(1060.0,1160.0,vB.z));float wt=1.0-smoothstep(0.35,0.95,w+0.4*bN(vB.xz*0.6)),al=1.0-smoothstep(0.05,0.55,w+0.3*bN(vB.xz*2.6));diffuseColor.rgb*=mix(1.0,0.46,wt);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.030,0.042,0.014),0.75*al);bR=mix(0.95,0.35,wt);}')
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=bR;').replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*bN3);');};r.customProgramCacheKey=()=>'bchRock3';
  MATS.BchGlow=new THREE.MeshStandardMaterial({vertexColors:true,emissive:0xffb060,emissiveIntensity:0,roughness:0.6});};
// (the file has its colours as the root in bytes, normals and material numbers in bytes: tools/test/glb_bytes.py; on a phone nothing is kept of them once they are on the GPU)
const byt=g=>{const A=g.attributes,raw=a=>a.isInterleavedBufferAttribute?a.data.array:a.array,c=raw(A.color),n=new Uint16Array(c.length);for(let i=0;i<c.length;i++)n[i]=(i&3)===3?65535:Math.round(c[i]*c[i]*65535/65025);
  A.color=new THREE.BufferAttribute(n,4,true);A.normal=new THREE.BufferAttribute(raw(A.normal),4,true);if(A._mt){A.mt=new THREE.BufferAttribute(raw(A._mt),4,false);delete A._mt;}
  if(MOBILE){if(!g.boundingSphere)g.computeBoundingSphere();if(!g.boundingBox)g.computeBoundingBox();for(const a of [...Object.values(A),g.index])if(a&&!a.isInterleavedBufferAttribute)a.onUpload(function(){this.array=null;});}return g;};
const T=n=>B.g[n]||(B.g[n]=(()=>{const m={};B.glb.scene.traverse(o=>{if(o.isMesh)m[o.name]=o.geometry;});const f=(n,k)=>{const g=m[n];if(!g)return null;if(!g.byt){g.byt=1;byt(g);}return {name:k,mat:MATS[k],geo:g};};
  return {parts:[f(n,/^rock/.test(n)?'BchRock':'BchKit'),f(n+'_g','BchGlow'),f(n+'_w','BchTerr')].filter(Boolean)};})());
// a set of one model: [x, y, z, turn, size]; seen to vis metres
const NEAR={lav:18,rail:26,bench:30,tap:25,bin:30,bed0:30,bed1:30,bed2:30,food:36,guard:75,hex:45,hexc0:45,hexc1:45,kiosk:55,bikes:35,volley:40,play:60,pergola:60,lampP:45,boat0:60,boat1:60,boat2:60,balc0:55,balc0b:55,balc1:55,balc2:55,balc2b:55,balc3:55,balc3b:55,balc4:55,balcD:45};
const set=(n,L,sh,vis)=>{if(!L.length)return null;const C=instanced(T(n),L,sh,MOBILE?vis*0.6:vis).cull;const lo=T(n+'L');if(lo.parts.length){C.near=(NEAR[n]||40)*(MOBILE?0.45:1);C.lo=lo.parts.map(p=>{const m=new THREE.InstancedMesh(p.geo,p.mat,L.length);m.count=0;m.castShadow=!!sh;m.receiveShadow=true;m.frustumCulled=false;m.name='BCH_'+n+'L';scene.add(m);return m;});}
  if(L[0].length>4){C.mats=L.map(([x,y,z,a,k,kz])=>new THREE.Matrix4().compose(new THREE.Vector3(x,y,z),new THREE.Quaternion().setFromEuler(new THREE.Euler(0,a,0)),Array.isArray(k)?new THREE.Vector3(...k):kz?new THREE.Vector3(1,1,kz):new THREE.Vector3(k,k,k)));C.r*=1.4;}return C;};
B.tentX=k=>{const o=[];for(let i=0;i<34;i++){if(i%4!==k)continue;const z=-1500+H(i,71)*2500,w=B.wall(z)-shoreX(z);if(w<34||z>-1010&&z<-790)continue;const x=shoreX(z)+10+H(i,72)*(w-22);if(['hex','bed','guard','food','volley'].some(n=>(D.items[n]||[]).some(q=>Math.abs(q[0]/10-x)<6&&Math.abs(q[1]/10-z)<6)))continue;o.push([x,z,H(i,73)*0.6]);}return o;};
// ---- the front row's terraces (D.terr, tools/tlv/beach.py): a bay of a storey each, five kinds, modelled in blender/seafront/front.py and set along the walls here
const terraces=()=>{if(!D.terr)return;const N=B.nT={value:0};
  const g=MATS.BchTerr=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.07,metalness:0.0,transparent:true,envMapIntensity:1.25});g.onBeforeCompile=s=>{s.uniforms.tN=N;
    // (vR: the flat's own number, 0 for a rail's glass; how far up the door. Behind the panes: curtains, dim rooms, lamps at night)
    s.vertexShader='attribute float mt;varying vec2 vR;varying vec3 vB;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>\nvB=position;vR=vec2(0.0,clamp((position.y-0.05)/2.7,0.0,1.0));
      #ifdef USE_INSTANCING\nif(mt>20.5){vec3 h=instanceMatrix[3].xyz;vR.x=0.01+0.98*fract(sin(dot(floor(h*2.0),vec3(12.9898,78.233,37.719)))*4375.85);vB.x+=vR.x*9.0;}\n#endif`);
    s.fragmentShader='varying vec2 vR;varying vec3 vB;uniform float tN;\n'+N2+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
      if(vR.x>0.0){float h=fract(vR.x*7.31),w=vB.x,cu=step(0.45,h)*step(fract(w*0.21+h*5.0),0.35+0.4*h);diffuseColor.a=1.0;diffuseColor.rgb=mix(diffuseColor.rgb*(1.6-vR.y),vec3(0.34,0.32,0.28)*(0.72+0.28*sin(w*38.0)),cu*0.75);
        float on=step(0.60,fract(vR.x*3.77))*tN;totalEmissiveRadiance+=on*mix(vec3(1.0,0.62,0.30),vec3(1.0,0.80,0.58),h)*(0.16+0.30*h)*(cu>0.5?0.75:0.45+0.55*vR.y);}else diffuseColor.a=0.30;`);};g.customProgramCacheKey=()=>'bchTerr2';
  const S={},put=(n,p)=>(S[n]||(S[n]=[])).push(p);
  for(const [X0,Z0,X1,Z1,b0,f,fl,lo,sd] of D.terr){const x0=X0/10,z0=Z0/10,L=Math.hypot(X1/10-x0,Z1/10-z0),ux=(X1/10-x0)/L,uz=(Z1/10-z0)/L,fh=f/1000,st=sd%5===4&&fl>12?0:sd%5,W=st===1?3.6:st===4?4.4:5.4,n=Math.max(1,Math.round((L-0.6)/W)),m=(L-0.6)/n,a=Math.atan2(-uz,ux);
    for(let s=lo;s<fl;s++)for(let j=0;j<n;j++){const u=0.3+(j+0.5)*m,no=(st===4&&(j+s)%2)||(st===1&&n>2&&H(sd,j)<0.28);
      put(no?'balcD':'balc'+st+(st===0||st===2||st===3?(H(sd+j,s*3)<0.36?'b':''):''),[x0+ux*u,b0/10+s*fh+0.04,z0+uz*u,a,[m/(no?4.4:W),fh/3.2,1]]);}}
  B.terr={};for(const n in S)B.terr[n]=set(n,S[n],!MOBILE,MOBILE?700:1700);};
B.inHouse=(x,z)=>(D.port||[]).some(r=>tlvInPolyXZ(x*10,z*10,r));
B.build=()=>{mat();const I=D.items,at=(n)=>(I[n]||[]).map(([x,z,a,...r])=>[x/10,z/10,a/100,...r]),gy=(x,z)=>groundY(x,z),S=B.S={};
  const put=(n,L,sh,vis,post)=>{const o=L.map(([x,z,a])=>[x,gy(x,z),z,a]);if(post)for(const [x,,z] of o)addPost(x,z,post);return S[n]=set(n,o,sh,vis);};
  {const hc=q=>q[1]>-1600&&q[1]<-1335,A=at('hex');put('hex',A.filter(q=>!hc(q)),true,600,0.15);for(const k of [0,1])S['hexc'+k]=put('hexc'+k,A.filter((q,i)=>hc(q)&&i%2===k),true,600,0.15);}
  put('play',at('play'),true,350);for(const [x,z] of at('play')){for(const [u,v] of [[-2.5,0],[3,2.4],[3,5]])addPost(x+u*0.92+v*0.39,z-u*0.39+v*0.92,0.7);}put('cabl',at('cabl'),true,420);for(const [x,z,a] of at('cabl'))for(const v of [-9,-3,3,9])addPost(x+v*Math.sin(a),z+v*Math.cos(a),0.25);
  {const L=[],n=MOBILE?90:420;for(let i=0;i<9000&&L.length<n;i++){const z=-1600+H(i,81)*560,x=B.wall(z)+9+H(i,82)*20,y=B.hill(x,z);if(y<0.35||H(Math.floor(x/7),Math.floor(z/7))<0.55)continue;L.push([x,y-0.03,z,H(i,83)*6.28,0.8+0.7*H(i,84)]);}S.lav=set('lav',L,false,110);}
put('pergola',at('pergola'),true,900);for(const [x,z,a] of at('pergola'))for(const u of [-2.1,2.1])for(const v of [-2.6,0,2.6])addPost(x+u*Math.cos(a)+v*Math.sin(a),z-u*Math.sin(a)+v*Math.cos(a),0.2);
  {const L=[];for(const [x,z,a,n] of at('sail'))for(let i=0;i<n;i++){const v=(i-(n-1)/2)*7.3;L.push([x+v*Math.sin(a),z+v*Math.cos(a),a]);}put('sail',L,true,600);}
  {const G=at('guard');put('guard',G,true,1100);const o=G.map(([x,z,a])=>[x,gy(x,z),z,a]);S.shut=instanced(T('guard_shut'),o,false,500).cull;for(const [x,z] of G)for(const d of [-1.5,0,1.5])addPost(x,z+d,1.6);}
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
  {const L=[];for(const [a,z,b,z2] of B.rails){const u=b-a,v=z2-z,l=Math.hypot(u,v),n=Math.max(1,Math.round(l/3));for(let i=0;i<n;i++){const t=(i+0.5)/n;L.push([a+u*t+0.25,PV,z+v*t,Math.atan2(u,v),1,l/n/3]);}}set('rail',L,true,420);}
  // (the palms by the sea: tall Washingtonias in their brown skirts)
  {const L=at('treeW').filter((q,i)=>!tlvRoadAt(q[0],q[1],0.4)&&(!MOBILE||i%2===0)).map(([x,z,a,h])=>[x,gy(x,z),z,a,0,0.72+0.45*H(x,z)]);for(const p of L)addPost(p[0],p[2],0.3);lodInstanced(T('palmW'),T('palmWL'),L);}
  // (the port's halls, in their own places; lit from within at night)
  {const g=MATS.BchGlowP=new THREE.MeshStandardMaterial({vertexColors:true,color:0x000000,emissive:0xffffff,emissiveIntensity:0,roughness:0.2});g.onBeforeCompile=s=>{s.vertexShader='varying vec3 vQ;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvQ=position;');
      // (behind the panes: a bright ceiling with its lamps, shelves and people's height in the dark)
      s.fragmentShader='varying vec3 vQ;\n'+N2+s.fragmentShader.replace('#include <color_fragment>','').replace('#include <emissivemap_fragment>',`{float a=(vQ.x+vQ.z)*0.9,b=vQ.x-vQ.z*0.6,y=vQ.y-0.15,h=bN(vec2(floor(a*1.7),floor(y*2.6)));totalEmissiveRadiance*=vColor.rgb*(0.16+0.62*smoothstep(0.6,3.1,y+0.5*bN(vec2(a*0.8,2.0))))*(0.55+0.75*h)*(0.8+0.4*bN(vec2(b*0.3,y*0.4)));}`);};g.customProgramCacheKey=()=>'bchGlowP2';
    const add=(g,m,nm)=>{const o=new THREE.Mesh(g,m);o.name=nm;o.receiveShadow=true;scene.add(o);return o;};
    const P=T(MOBILE?'portL':'port').parts[0];add(P.geo,MATS.BchKit,'BCH_port').castShadow=true;B.portG=add(T('port').parts[1].geo,g,'BCH_portG');for(const r of D.port||[])for(let i=0;i<r.length;i++){const a=r[i],b=r[(i+1)%r.length];addLine(a[0]/10,a[1]/10,b[0]/10,b[1]/10,0.2,0,-1,7);}}
  terraces();
  B.night(-1);};
B.trees=(TR,palms,H2)=>{if(!D)return;
  // (the cliff's scrub)
  for(const G of D.grids){if(G.d>5)continue;for(let j=0;j<G.nz;j++)for(let i=0;i<G.nx;i++){const n=j*G.nx+i,x=G.x0+i*G.d+(H(i,j)-0.5)*2,z=G.z0+j*G.d+(H(j,i)-0.5)*2;if(G.k[n]==='k'&&G.H[n]>0.8&&H(i*3,j*5)<(MOBILE?0.16:0.38))palms.SH.Shrub.push([x,B.hill(x,z)-0.15,z,H(i,j*7)*6.28,0,0.9+1.1*H(i*7,j)]);}}
for(const [k,n,s,v] of [['treeT','Ficus',0.42,0.22],['treeO','Jacaranda',0.5,0.3]])for(const [x0,z0,a,h] of D.items[k]||[]){const x=x0/10,z=z0/10;if(tlvRoadAt(x,z,0.6)||MOBILE&&H(x,z)>0.55)continue;TR[n].push([x,groundY(x,z),z,a/100,0,s+v*H(z,x)]);addPost(x,z,0.25);}
  for(const [x0,z0,a] of D.items.treeD||[]){const x=x0/10,z=z0/10,k=Math.floor(H(x,z)*3);if(!tlvRoadAt(x,z,0.6)){palms[k].push([x,groundY(x,z),z,a/100,k]);addPost(x,z,0.3);}}};
B.lampSet=()=>{mat();set('lampP',B.lampL,false,700);};
B.boats=(k,L)=>{mat();set('boat'+k,L,true,900);};
B.lampL=[];B.lamps=(lamps,ok,put)=>{if(!D)return;for(const [x0,z0,a] of D.items.lamp||[]){const x=x0/10,z=z0/10;if(!ok(x,z,5,0.4))continue;const l=[x,groundY(x,z),z,a/100+(H(x,z)<0.5?Math.PI/2:-Math.PI/2)];l.bch=1;lamps.push(l);B.lampL.push(l);addPost(x,z,0.2);put(x,z);}};
B.night=n=>{if(!B.S||n===B.nn)return;B.nn=n;const S=B.S,dk=n>0.45;MATS.BchGlow.emissiveIntensity=2.6*Math.max(0,n);MATS.BchGlow.visible=n>0.02;if(B.portG){B.portG.visible=n>0.02;MATS.BchGlowP.emissiveIntensity=1.15*Math.max(0,n);}if(B.nT)B.nT.value=Math.max(0,n)*0.9;const v=(s,on)=>{if(!s)return;if(s.v0===undefined)s.v0=s.vis;s.vis=on?s.v0:0;};
  v(S.shut,dk);for(const k of [0,1,2,3])v(S['tent'+k],!dk);for(const k of [0,1,2]){v(S['bed'+k],!dk);v(S['bed'+k+'n'],dk);}CULLQ.p.set(1e9,0,0);};
// ---- the people: on the sand and in the shallows (by day), at the restaurants' tables, walking, running and riding along the promenade
const CLR=['#c8452f','#2c6fae','#e2b23a','#1f7f78','#d86f93','#f0ece2','#1d2430','#6b4a9a','#e07b35','#3a3f45','#7fb0c9','#4f8a4a'].map(lin),TOPS=['#e9e6de','#1c1e22','#8d9196','#26364f','#d8d2c2','#6f8597','#8c3b34','#5d6b4c','#f1efe9','#3b3f46','#a9b7c2','#c9a24a'].map(lin),LEG=['#22304a','#2c3e5c','#17181b','#8b7c63','#3a3d42','#46586f','#b9ad97','#1d2126','#5b5e50','#34466a','#c9c4b8','#26282c'].map(lin),SKN=['#d9a887','#c68e6a','#e2b697','#a3704e','#8a5a3c'].map(lin);
const PP=[];const mkP=(sex,clip,t,n)=>{const T0=NPC_T.find(q=>q.mod&&q.info.mod===sex);if(!T0)return null;const cg=()=>ppCrowdGeo(T0,'crowd_a'),lie=LIES[clip],bk=u=>ctrPose(T0,cg(),'Idle',0,o=>RIDE.lie(RIDE.rig(o,sex),clip,clip,0,u,t),true),g=lie?bk(0.55):ctrPose(T0,cg(),clip,t);if(lie){const h=bk(2.9);g.setAttribute('pB',h.attributes.position);g.setAttribute('nB',h.attributes.normal);}for(const k of ['aA','aB','aC'])g.setAttribute(k,new THREE.InstancedBufferAttribute(new Float32Array(n*3),3));g.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(n*2),2));
  {const p=ppCrowdGeo(T0,'crowd_a').attributes.position.array;for(let k=1;k<p.length;k+=3)p[k]-=CML.NY[sex];g.setAttribute('pF',new THREE.BufferAttribute(p,3));if(!lie){g.setAttribute('pB',g.attributes.position);g.setAttribute('nB',g.attributes.normal);}}
  const m=new THREE.InstancedMesh(g,B.pm||(B.pm=CML.pplMat({value:0})),n);m.count=0;m.frustumCulled=false;m.castShadow=!MOBILE;m.receiveShadow=true;m.visible=false;m.name='BCH_ppl';scene.add(m);return m;};
const POSE=[['F','back',0.2],['M','head',0.7],['F','Sit',0.3],['M','Sit',0.6],['F','Talk',0.35],['M','Idle',0.5],['M','Talk',0.6],['F','read',0.4],['M','elb',0.3],['F','elb',0.8],['M','front',0.6]];
const LIES={back:1,head:1,elb:1,front:1,read:1},SAME={F:[0,0,7,7,9],M:[1,1,8,10,10]};      // (the ways to lie, ride.js; who lies how)
// (what lies on the sand lies along its slope)
const tilt=(x,z)=>{const e=0.8,n=new THREE.Vector3(groundY(x-e,z)-groundY(x+e,z),2*e,groundY(x,z-e)-groundY(x,z+e)).normalize();return new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),n);};
const bathers=()=>{const L=B.L=[];const add=(x,y,z,a,p,when,h)=>{const s=SKN[Math.floor(H(x,z*3)*5)],beach=when==='d',c=(beach?CLR:TOPS)[Math.floor(H(z,x*2)*12)],d=(beach?CLR:LEG)[Math.floor(H(z*2,x)*12)];
      const lk=POSE[p][1],o={x,y,z,a,p,when,A:c,B:beach?c:d,C:s,ph:beach?0.6+0.39*H(x*3,z)*0.2:H(x*3,z)*6.28};L.push(o);
      if(LIES[lk]){const sd=H(x*7,z);let t=0;o.pose=(S,q,dt)=>{t+=dt||0;RIDE.lieAt(S,lk,t,sd);};o.tl=B.inR(z)&&y<groundY(x,z)+0.05?tilt(x,z):new THREE.Quaternion();}};
  for(const [x0,z0,a] of D.items.bed||[]){const x=x0/10,z=z0/10,h=H(x,z);if(h>0.5||x<shoreX(z)+7||x>B.wall(z)-5)continue;const s=h<0.25?-0.5:0.6,q=a/100;add(x+s*Math.sin(q),groundY(x,z)+0.33,z+s*Math.cos(q),q+(H(z,x)<0.5?0:0)-Math.PI/2,h<0.12?1:0,'d');}
  B.tow=[];for(let k=0;k<(MOBILE?2600:5600);k++){const z=-1850+H(k,1)*3830,bw=B.wall(z)-shoreX(z);if(bw<26||z>-1005&&z<-795||z>1060&&z<1800)continue;const x=shoreX(z)+7+Math.pow(H(k,2),1.4)*(bw-14);if(H(Math.floor(x/16),Math.floor(z/16))<0.42)continue;if((D.items.hex||[]).concat(D.items.bed||[],D.items.guard||[]).some(q=>Math.abs(q[0]/10-x)<4&&Math.abs(q[1]/10-z)<4))continue;
    const n=1+Math.floor(H(k,3)*2.6),y=groundY(x,z);for(let i=0;i<n;i++){const u=x+(H(k,i+5)-0.5)*1.2,v=z+i*1.05,p=H(k,i+9);B.tow.push([u,groundY(u,v)+0.014,v,(H(k,4)-0.5)*0.5,Math.floor(H(k,i+20)*12),tilt(u,v)]);if(p<0.62)add(u,groundY(u,v)-0.012,v,-Math.PI/2+(H(k,4)-0.5)*0.5,SAME[p<0.33?'F':'M'][Math.floor(H(k,50)*5+i*2)%5],'d');else if(p<0.8)add(u+1.2,groundY(u,v),v,H(k,30)*6.28,4+Math.floor(H(k,31)*3),'d');}}
  for(let k=0;k<420;k++){const z=-1850+H(k,41)*3850,x=shoreX(z)-2-H(k,42)*20;if(z>-1005&&z<-795||z>1100&&z<1800)continue;add(x,SEA_Y-0.35-H(k,43)*0.75,z,H(k,44)*6.28,4+Math.floor(H(k,45)*3),'d');}
  // (friends standing and talking along the promenade, in twos and threes)
  for(let k=0;k<(MOBILE?120:460);k++){const z=-1000+H(k,61)*2010,x=offTrk(B.wall(z)+1.6+H(k,62)*3.4,z),m=H(k,63)<0.55?2:3,a=H(k,64)*6.28;if(tlvRoadAt(x,z,1.5)||B.inHouse(x,z)||B.east(z)-x<7||postsNear(x,z).some(p=>Math.hypot(p.x-x,p.z-z)<1.35))continue;for(let i=0;i<m;i++){const t=a+i*6.283/m,r=m===2?0.42:0.62,u=x+Math.sin(t)*r,v=z+Math.cos(t)*r,p=4+Math.floor(H(k,i+65)*3);add(u,groundY(u,v),v,t+Math.PI+(H(k,i+70)-0.5)*0.5,p,'p');}}
  for(const [x0,z0,a] of D.items.food||[]){const x=x0/10,z=z0/10,q=a/100;for(const [u,v] of [[-1.25,-1.25],[1.25,1.25],[1.25,-1.25]])for(const s of [-1,1]){if(H(x+u,z+s*v)>0.6)continue;const w=v+s*0.66;add(x+u*Math.cos(q)+w*Math.sin(q),groundY(x,z),z-u*Math.sin(q)+w*Math.cos(q),q+(s<0?0:Math.PI),2+(H(z+u,x+s)<0.5?0:1),'e');}}};
B.towMat=()=>{const m=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.97});m.extensions={derivatives:true};m.onBeforeCompile=s=>{GFX.matU(s);s.vertexShader='varying vec3 vO;varying float vI;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvO=position;vI=fract(sin(dot(instanceMatrix[3].xz,vec2(12.9,78.2)))*437.5);transformed.y+=0.005*sin(position.x*7.0+vI*20.0)*cos(position.z*9.0+vI*9.0);');
  s.fragmentShader='varying vec3 vO;varying float vI;\n'+GFX.MAT+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n{vec2 u=vO.xz/0.24;diffuseColor.rgb*=mix(vec3(1.0),mC(12.0,u,dFdx(u),dFdy(u)),0.7);float w=vI<0.4?step(0.5,fract(vO.z*(4.0+vI*9.0))):vI<0.65?step(0.72,abs(vO.x)/0.95):0.0;diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.62,0.58,0.50),w*0.85);if(abs(vO.x)>0.915)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.6,0.56,0.48),step(0.5,fract(vO.z*70.0))*0.8);diffuseColor.rgb*=0.86+0.22*sin(vO.x*7.0+vI*20.0)*cos(vO.z*9.0+vI*9.0);}');};m.customProgramCacheKey=()=>'bchTow3';return m;};
const TMP={m:null,q:null};
// (the near ones are the game's own people, in the same places)
const on=(o,h)=>o.when==='p'?h>=7&&h<=23:o.when==='d'?h>7.5&&h<18.8:h>10||h<0.8;
let nt=0;const nearOnes=dt=>{if((nt-=dt)>0)return false;nt=0.25;const c=camera.position,h=HOUR(),L=[];if(c.y<40)for(const o of B.L){const dx=o.x-c.x,dz=o.z-c.z;if(dx>45||dx<-45||dz>45||dz<-45||!on(o,h))continue;L.push([Math.hypot(dx,dz),o]);}
  return STILL.near('bch',L,MOBILE?14:28,MOBILE?8:30,o=>({s:POSE[o.p][0],b:LIES[POSE[o.p][1]]?'Lie':POSE[o.p][1],y:o.y,beach:o.when==='d',seat:POSE[o.p][1]==='Sit'&&o.when!=='d'}));};
const fill=()=>{const c=camera.position,h=HOUR(),day=h>7.5&&h<18.8,ev=h>10||h<0.8,R=MOBILE?75:170,n=POSE.map(()=>0),cap=MOBILE?26:110,up=new THREE.Vector3(0,1,0),one=new THREE.Vector3(0.92,0.92,0.92),v=new THREE.Vector3(),m=TMP.m||(TMP.m=new THREE.Matrix4()),q=TMP.q||(TMP.q=new THREE.Quaternion());
  const N=[];for(const o of B.L){if(o.when==='p'?h<7||h>23:o.when==='d'?!day:!ev)continue;const d=Math.abs(o.x-c.x)+Math.abs(o.z-c.z);if(d<R*1.3)N.push([d,o]);}N.sort((a,b)=>a[0]-b[0]);const nd=POSE.map(()=>1e9);
  for(const [d,o] of N){const I=PP[o.p],k=n[o.p];if(!I||k>=cap||o.q||o.gone)continue;q.setFromAxisAngle(up,o.a);if(o.tl)q.premultiply(o.tl);m.compose(v.set(o.x,o.y,o.z),q,one);I.setMatrixAt(k,m);const g=I.geometry.attributes;g.aA.setXYZ(k,...o.A);g.aB.setXYZ(k,...o.B);g.aC.setXYZ(k,...o.C);g.aP.setXY(k,o.ph,o.when==='d'?(POSE[o.p][0]==='F'?-2:-1):1);nd[o.p]=Math.min(nd[o.p],d);n[o.p]++;}
  PP.forEach((I,i)=>{if(!I)return;I.castShadow=!MOBILE&&nd[i]<48;      // (their shadows only where one sees them)
    I.count=n[i];I.visible=n[i]>0;I.instanceMatrix.needsUpdate=true;for(const k of ['aA','aB','aC','aP'])I.geometry.attributes[k].needsUpdate=true;});
  {const T0=B.towM;let k=0;const NT=[];if(day)for(const t of B.tow){const d=Math.abs(t[0]-c.x)+Math.abs(t[2]-c.z);if(d<R*1.6)NT.push([d,t]);}NT.sort((a,b)=>a[0]-b[0]);for(const [,t] of NT){if(k>=T0.instanceMatrix.count)break;q.setFromAxisAngle(up,t[3]).premultiply(t[5]);m.compose(v.set(t[0],t[1],t[2]),q,new THREE.Vector3(1,1,1));T0.setMatrixAt(k,m);const w=CLR[t[4]];T0.setColorAt(k,TMP.c||(TMP.c=new THREE.Color()));T0.instanceColor.setXYZ(k,...w);k++;}T0.count=k;T0.visible=k>0;T0.instanceMatrix.needsUpdate=true;if(T0.instanceColor)T0.instanceColor.needsUpdate=true;}};
// (the riders: electric bicycles and scooters on the cycle track, D.trk, a line from the port to Jaffa. The body is set against the machine, ride.js; near by it is one of the game's people)
const TRK={P:null,S:null,l:0};
const trkMake=()=>{const P=TRK.P=(D.trk||[]).map(p=>[p[0]/10,p[1]/10]);let l=0;TRK.S=P.map((p,i)=>i?l+=Math.hypot(p[0]-P[i-1][0],p[1]-P[i-1][1]):0);TRK.l=l;};
const trkAt=(s,o)=>{const P=TRK.P,S=TRK.S;s=cl(s,0,TRK.l-0.01);let i=Math.min(P.length-2,Math.floor(s/4));while(i>0&&S[i]>s)i--;while(i<P.length-2&&S[i+1]<s)i++;const a=P[i],b=P[i+1],t=(s-S[i])/(S[i+1]-S[i]);o.x=a[0]+(b[0]-a[0])*t;o.z=a[1]+(b[1]-a[1])*t;return o;};
// (how far a place is from the track, and where along it)
const trkNear=B.track=(x,z,out)=>{if(!out&&x>B.east(z)+40)return 1e9;if(!TRK.P)trkMake();const P=TRK.P;let b=1e9,k=0,j=0;for(let i=0;i<P.length;i++){const d=Math.abs(P[i][1]-z);if(d>b)continue;const e=Math.hypot(P[i][0]-x,d);if(e<b){b=e;k=i;}}let m=b,s=TRK.S[k]||0;for(j=Math.max(0,k-1);j<Math.min(P.length-1,k+1);j++){const a=P[j],q=P[j+1],u=q[0]-a[0],v=q[1]-a[1],t=cl(((x-a[0])*u+(z-a[1])*v)/(u*u+v*v),0,1),e=Math.hypot(x-a[0]-u*t,z-a[1]-v*t);if(e<m){m=e;s=TRK.S[j]+t*(TRK.S[j+1]-TRK.S[j]);}}if(out){out.s=s;out.d=m;}return m;};
// (a walker's step aside, off the track: to its side toward the sea)
const offTrk=(x,z)=>trkNear(x,z)<1.9?x-(1.9+1.9-trkNear(x,z)):x;
const machMat=()=>{const m=MATS.BchKit.clone(),f0=MATS.BchKit.onBeforeCompile;m.onBeforeCompile=s=>{f0(s);s.vertexShader='attribute vec3 aS;attribute vec2 aT;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+RIDE.VERT);};m.customProgramCacheKey=()=>'bchRide1';return m;};
const ridersMake=()=>{B.rid=[];B.ridL=[];if(!B.glbR||!D.trk)return;const m={};B.glbR.scene.traverse(o=>{if(o.isMesh)m[o.name]=o.geometry;});const g=n=>{const q=m[n+(MOBILE&&n!=='rideF'&&n!=='scotF'?'L':'')];if(!q.byt){q.byt=1;byt(q);}return q;},n=MOBILE?8:26,M=machMat(),PM=CML.pplMat({value:0},true);B.glbR=null;
  for(const [k,sex] of [['bike','M'],['scot','F'],['bike','F'],['scot','M']]){const N=Math.max(2,Math.round(n/4)),G=RIDE.geo(k,g),T0=NPC_T.find(q=>q.mod&&q.info.mod===sex);if(!T0)return;const aT=new THREE.InstancedBufferAttribute(new Float32Array(N*2),2);aT.usage=THREE.DynamicDrawUsage;G.setAttribute('aT',aT);
    const b=new THREE.InstancedMesh(G,M,N),f=RIDE.far(T0,sex,k,ctrPose,()=>ppCrowdGeo(T0,sex==='F'?'crowd_c':'crowd_b'),1);f.setAttribute('aT',aT);for(const c of ['aA','aB','aC'])f.setAttribute(c,new THREE.InstancedBufferAttribute(new Float32Array(N*3),3));f.setAttribute('aP',new THREE.InstancedBufferAttribute(new Float32Array(N*2),2));
    {const q=ppCrowdGeo(T0,sex==='F'?'crowd_c':'crowd_b').attributes.position.array;for(let i=1;i<q.length;i+=3)q[i]-=CML.NY[sex];f.setAttribute('pF',new THREE.BufferAttribute(q,3));}
    const p=new THREE.InstancedMesh(f,PM,N);for(const [o,nm] of [[b,'BCH_ride'],[p,'BCH_ppl']]){o.frustumCulled=false;o.castShadow=!MOBILE&&o===b;o.receiveShadow=true;o.name=nm;scene.add(o);}
    for(let i=0;i<N;i++){const t=k.length+(sex==='F'?7:0),a=f.attributes;a.aA.setXYZ(i,...TOPS[Math.floor(H(i,t*9)*12)]);a.aB.setXYZ(i,...LEG[Math.floor(H(i*3,t*7)*12)]);a.aC.setXYZ(i,...SKN[(i+t)%5]);a.aP.setXY(i,H(i,t*31)*6.28,1);}
    B.rid.push({b,p,k,aT,L:Array.from({length:N},(_,i)=>{const r={s:null,d:(i+(sex==='F'?1:0))%2?1:-1,v0:(k==='bike'?4.9:4.4)+H(i,k==='bike'?3:8)*1.5,v:4,k,led:0,sex,th:H(i,5)*6.28,wh:0,t:H(i,6)*50,kick:-1,kt:2+H(i,7)*12,rest:6+H(i,9)*14,side:0,sz:1};
      // (a near one: the game's own person, set against this machine every frame)
      r.pose=(S,q)=>{const Q=q.pm&&q.pm.p.Q;if(Q)r.sz=Q.h;if(r.ln===undefined||r.lnQ!==Q){r.lnQ=Q;r.ln=undefined;RIDE.pose(S,k,{th:Math.PI/2,t:0});r.ln=RIDE.lean+0.6;}RIDE.pose(S,k,{th:r.th,t:r.t,kick:r.kick,turn:r.bend||0,lean:r.ln,look:Math.sin(r.t*0.21+i*2)*ease1(Math.sin(r.t*0.13+i))});};return r;})});}
  B.ridL=B.rid.flatMap(S=>S.L);};
const ease1=v=>v>0?v*v:0;
let rt=0;const TA={x:0,z:0},TB={x:0,z:0},TC={x:0,z:0},NR={s:0,d:0};
const riders=dt=>{const c=camera.position;if(!B.ridL.length)return;trkNear(c.x,c.z,NR);const off=NR.d>260||c.y>160;for(const S of B.rid)S.b.visible=S.p.visible=!off;if(off&&!B.ridL.some(r=>r.q))return;
  if((rt-=dt)<0){rt=0.25;const L=[];if(c.y<40)for(const r of B.ridL)if(r.x!==undefined&&!r.hid){const d=Math.hypot(r.x-c.x,r.z-c.z);if(d<60)L.push([d,r]);}STILL.near('rid',L,MOBILE?18:40,MOBILE?2:9,r=>({s:r.sex,b:'Idle',y:0}));
    // (who is before them on the track: the player, someone walking, a slower rider)
    const W=[];for(const q of PEDS())if(q.dc<60&&q.mode!=='led')W.push(q);const pl=B.player;if(pl&&!pl.car)W.push(pl);
    for(const r of B.ridL){r.slow=9;r.want=0;if(r.x===undefined||r.hid)continue;const sx=Math.sin(r.a),cz=Math.cos(r.a);if(Math.hypot(r.x-c.x,r.z-c.z)<70)for(const q of W){const u=q.x-r.x,v=q.z-r.z,f=u*sx+v*cz,l=u*cz-v*sx;if(f<0.3||f>9||Math.abs(l)>1.25)continue;r.want=l>0?-0.85:0.85;if(f<4&&Math.abs(l)<0.75)r.slow=Math.min(r.slow,Math.max(0,(f-1.3)*1.4));}
      for(const e of B.ridL)if(e!==r&&e.d===r.d&&e.s!==null&&(e.s-r.s)*r.d>0&&(e.s-r.s)*r.d<4.5)r.slow=Math.min(r.slow,e.v*0.97);}}
  const R=MOBILE?120:230,m=TMP.m,q=TMP.q,up=new THREE.Vector3(0,1,0),v=new THREE.Vector3(),sz=new THREE.Vector3();
  for(const S of B.rid){const bike=S.k==='bike',M=bike?RIDE.BIKE:RIDE.SCOT;S.L.forEach((r,i)=>{const dd=r.s===null?1e9:r.s-NR.s;if(Math.abs(dd)>R+20)r.s=NR.s+(Math.abs(dd)>R+60?(Math.random()-0.5)*2*R:(dd>0?-1:1)*R*(0.8+0.19*Math.random()));
      const tv=Math.min(r.v0,r.slow===undefined?9:r.slow);r.v+=(tv-r.v)*Math.min(1,dt*(tv<r.v?3.2:0.9));const ds=r.v*dt;r.s+=r.d*ds;r.t+=dt;r.wh=(r.wh+ds/M.r)%6.283185;
      if(bike){      // (they pedal, and at times let it roll with the feet level)
        r.rest-=dt;const roll=r.rest<0||r.v<0.6;if(r.rest<-2.6)r.rest=9+Math.random()*16;if(roll){const g=Math.ceil(r.th/Math.PI-0.02)*Math.PI;r.th=Math.min(g,r.th+Math.min(ds*M.gear,(g-r.th)*Math.min(1,dt*5)+0.002));}else r.th+=ds*M.gear;if(r.th>6.283185*4)r.th-=6.283185*4;}
      else{if(r.kick>=0){r.kick+=dt/0.92;if(r.kick>0.24&&r.kick<0.55)r.v+=dt*2.2;if(r.kick>=1){if(--r.kn>0)r.kick=0;else r.kick=-1;}}else if((r.kt-=dt)<0){r.kt=7+Math.random()*13;r.kick=0;r.kn=1+Math.floor(Math.random()*3);}}
      const s1=r.s;r.hid=s1<2||s1>TRK.l-2||!!r.gone;trkAt(s1,TA);trkAt(s1+r.d*3.2,TB);trkAt(s1+r.d*7,TC);const a0=Math.atan2(TB.x-TA.x,TB.z-TA.z),a1=Math.atan2(TC.x-TB.x,TC.z-TB.z);r.side+=((r.want||0)-r.side)*Math.min(1,dt*2);let w=a0-(r.a===undefined?a0:r.a);w=Math.atan2(Math.sin(w),Math.cos(w));r.a=r.a===undefined||Math.abs(w)>1?a0:r.a+w*Math.min(1,dt*5);r.bend=cl(Math.atan2(Math.sin(a1-a0),Math.cos(a1-a0))*2,-1,1);
      const o=-0.62+r.side*0.9;      // (each keeps to the right of the middle line)
      const x=r.x=TA.x+Math.cos(a0)*o,z=r.z=TA.z-Math.sin(a0)*o,y=r.hid?-50:Math.max(groundY(x,z),0.162);q.setFromAxisAngle(up,r.a);const k=r.q?r.sz:1;m.compose(v.set(x,y,z),q,sz.set(k,k,k));S.b.setMatrixAt(i,m);if(r.q){STILL.lead(r,x,y,z,r.a);m.elements[13]=-60;}S.p.setMatrixAt(i,m);S.aT.setXY(i,r.wh,r.th);});
    S.b.visible=S.L.some(r=>!r.hid&&(r.x-c.x)**2+(r.z-c.z)**2<R*R);S.p.visible=S.b.visible&&S.L.some(r=>!r.hid&&!r.q&&(r.x-c.x)**2+(r.z-c.z)**2<R*R);S.b.instanceMatrix.needsUpdate=S.p.instanceMatrix.needsUpdate=S.aT.needsUpdate=true;}};
const WK=[];
const walkOn=q=>{const o=q.bch;if(o.end){o.dir*=-1;o.end=false;}const P=[];let z=q.z;for(let i=0;i<7;i++){const n=z+o.dir*6;if(!B.inR(n)||n<-2280||n>2250||n>-1000&&n<-800&&o.dir&&0){o.end=true;break;}z=n;const w=B.wall(z),W=Math.min(14,B.east(z)-w-5);if(W<3){o.end=true;break;}const x=offTrk(w+(W<9?1.6:5.4)+o.f*Math.max(0.5,W-(W<9?2.4:6.6)),z);if(tlvRoadAt(x,z,0.2)){continue;}P.push({x,z});}
  if(!P.length){o.dir*=-1;P.push({x:q.x,z:q.z+o.dir*0.5});}q.mode='path';q.path=P;q.after=()=>walkOn(q);};
const walkers=()=>{const c=camera.position,h=HOUR(),k=h>16.5&&h<23?1:h>7&&h<=16.5?0.6:0.25,z0=cl(c.z,-2250,2230),nr=Math.abs(c.x-B.wall(z0))<170&&Math.abs(z0-c.z)<90&&c.y<90,N=nr?Math.round((MOBILE?20:64)*k):0,R=MOBILE?90:150;
  for(let i=WK.length-1;i>=0;i--){const q=WK[i];if(!PEDS().includes(q)){WK.splice(i,1);continue;}if(Math.abs(q.z-c.z)>R+35||WK.length>N+6){if(q.mode!=='path')continue;WK.splice(i,1);removePed(q);}}
  for(let n=0;WK.length<N&&n<(B.wi?3:N);n++){const z=cl(c.z+(B.wi?(Math.random()<0.5?-1:1)*(R*0.75+Math.random()*R*0.25):(Math.random()*2-1)*R),-2250,2230),w=B.wall(z),W=Math.min(14,B.east(z)-w-5);if(W<3)continue;const q=spawnPed(w+W*0.6,z,true);if(!q)break;const run=Math.random()<0.24;q.bch={f:Math.random(),dir:Math.random()<0.5?1:-1};q.spd=run?3.2+Math.random()*0.8:1.0+Math.random()*0.6;if(run&&window.PP2)q.look.jog=true;WK.push(q);walkOn(q);}
  if(WK.length>=N)B.wi=true;if(!nr)B.wi=false;};
B.next=q=>{if(!q.bch)return false;walkOn(q);return true;};
let lt=0,fx=1e9,fz=0,fh=0;
// ---- the lawns' grass in blades round the camera (the ground's picture beyond them): worked out by cells of 6 m, kept
const GR={c:new Map(),x:1e9,z:0,im:null},grass=()=>{const c=camera.position,R=MOBILE?8:20,N=MOBILE?700:7000,low=c.y<9;if(GR.im&&GR.im.visible!==low&&!low)GR.im.visible=false;if(!low||Math.abs(c.x-GR.x)+Math.abs(c.z-GR.z)<1.5)return;GR.x=c.x;GR.z=c.z;
  if(!GR.P){GR.P=D.areas.filter(a=>'gcapebtdu'.includes(a[0])).map(([k,...r])=>{const o=r[0];let a=1e9,b=-1e9,e=1e9,f=-1e9;for(const p of o){a=Math.min(a,p[0]);b=Math.max(b,p[0]);e=Math.min(e,p[1]);f=Math.max(f,p[1]);}return {k,r,a,b,e,f};});
    const g=T(MOBILE?'tuftL':'tuft').parts[0],M=MATS.BchGrass=new THREE.MeshStandardMaterial({vertexColors:true,roughness:0.95,side:THREE.DoubleSide});M.onBeforeCompile=s=>{s.vertexShader='varying float vH;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvH=position.y;');
      s.fragmentShader='varying float vH;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=0.62+5.0*clamp(vH,0.0,0.10);').replace('#include <normal_fragment_maps>','normal=normalize(mat3(viewMatrix)*vec3(0.0,1.0,0.0));');};M.customProgramCacheKey=()=>'bchGrass';
    GR.im=new THREE.InstancedMesh(g.geo,M,N);GR.im.name='BCH_grass';GR.im.frustumCulled=false;GR.im.receiveShadow=true;GR.im.count=0;scene.add(GR.im);}
  const cell=(i,j)=>{const q=i+'|'+j;let L=GR.c.get(q);if(L)return L;GR.c.set(q,L=[]);const X=i*60,Z=j*60,S=GR.P.filter(p=>p.b>=X&&p.a<=X+60&&p.f>=Z&&p.e<=Z+60);if(!S.some(p=>p.k==='g'))return L;const n=MOBILE?90:200,f=v=>v-Math.floor(v),has=(p,x,z)=>tlvInPolyXZ(x,z,p.r[0])&&!p.r.slice(1).some(h=>tlvInPolyXZ(x,z,h));
    for(let k=0;k<n;k++){const x=X+60*f(k*0.7548777+H(i,j)),z=Z+60*f(k*0.5698403+H(j,i));if(S.some(p=>p.k==='g'&&has(p,x,z))&&!S.some(p=>p.k!=='g'&&has(p,x,z))&&!tlvRoadAt(x/10,z/10,0.3))L.push([x/10,groundY(x/10,z/10),z/10,H(x,z)*6.28,0.8+0.7*H(z,x)]);}return L;};
  const m=new THREE.Matrix4(),q=new THREE.Quaternion(),up=new THREE.Vector3(0,1,0),v=new THREE.Vector3(),s=new THREE.Vector3();let n=0;for(let i=Math.floor((c.x-R)/6);i<=(c.x+R)/6;i++)for(let j=Math.floor((c.z-R)/6);j<=(c.z+R)/6;j++)for(const p of cell(i,j)){const d=Math.hypot(p[0]-c.x,p[2]-c.z)/R;if(d>1||n>=N)continue;const k=p[4]*Math.min(1,(1-d)*3);m.compose(v.set(p[0],p[1],p[2]),q.setFromAxisAngle(up,p[3]),s.set(p[4],k,p[4]));GR.im.setMatrixAt(n++,m);}
  GR.im.count=n;GR.im.visible=n>0;GR.im.instanceMatrix.needsUpdate=true;};
// ---- footprints: whoever treads on the sand leaves the print of the sole (blender/make_footprints.py). A foot that has come to rest on the
// sand is one print, where its bones are; the sand's light falls into the hollow, so it fits any hour. The wind fills them in, a wave takes them
const FT={i:0,n:0,N:MOBILE?160:640,feet:new WeakMap(),m:null,U:{uT:{value:0},uS:{value:null}}};
const stepMesh=()=>{const N=FT.N,g=new THREE.BufferGeometry(),ix=new Uint16Array(N*6);for(let i=0;i<N;i++){const b=i*4;ix.set([b,b+1,b+2,b,b+2,b+3],i*6);}const at=(n,s)=>g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(N*4*s),s));at('position',3);at('normal',3);at('aF',4);at('aS',4);g.setIndex(new THREE.BufferAttribute(ix,1));g.setDrawRange(0,0);
  const t=new THREE.TextureLoader().load('assets/beach/steps.jpg');t.anisotropy=4;FT.U.uS.value=t;const m=MATS.BchSteps=new THREE.MeshStandardMaterial({color:0xffffff,roughness:1,metalness:0,envMapIntensity:0,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3,blending:THREE.CustomBlending,blendSrc:THREE.DstColorFactor,blendDst:THREE.SrcColorFactor,toneMapped:false});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,FT.U);s.vertexShader='attribute vec4 aF;attribute vec4 aS;varying vec4 vF;varying float vSg;varying vec3 vU;varying vec2 vQ;uniform float uT;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
vF=aF;vSg=aS.z;vU=normal;float age=uT-aS.x;vQ=vec2(smoothstep(0.0,0.15,age)*(1.0-smoothstep(0.35,1.0,age/aS.y)),aS.w);`);
    const L='\n#include <lights_fragment_begin>\n#include <lights_fragment_maps>\n#include <lights_fragment_end>\n',sum='reflectedLight.directDiffuse+reflectedLight.indirectDiffuse';
    // (the light on the hollow's slope over the light on the flat sand: what the picture under it is multiplied by)
    s.fragmentShader='varying vec4 vF;varying float vSg;varying vec3 vU;varying vec2 vQ;uniform sampler2D uS;\n'+s.fragmentShader.replace('#include <normal_fragment_maps>',`vec3 sP=texture2D(uS,vec2((clamp(vF.x,0.01,0.99)+vQ.y)*0.25,vF.y)).rgb;float sF=vQ.x*(1.0-smoothstep(22.0,42.0,length(vViewPosition)));
vec3 sU=normalize(vU),sW=normalize(vec3(vF.z,0.0,vF.w)),sR=vec3(-sW.z,0.0,sW.x);vec2 sN=(sP.rg*2.0-1.0)*sF;sN.x*=vSg;
normal=normalize(mat3(viewMatrix)*(sU*sqrt(max(0.02,1.0-dot(sN,sN)))+sR*sN.x+sW*sN.y));vec3 sFlat=normalize(mat3(viewMatrix)*sU);`)
      .replace(/#include <lights_fragment_begin>\s*#include <lights_fragment_maps>\s*#include <lights_fragment_end>/,'vec3 sA,sB;ReflectedLight sZ=reflectedLight;{'+L+'sA='+sum+';}reflectedLight=sZ;normal=sFlat;{'+L+'sB='+sum+';}')
      .replace(/gl_FragColor *= *vec4\([^;]*;/,`vec3 sK=pow(clamp((sA+0.002)/(sB+0.002),0.0,3.0),vec3(0.4545))*mix(vec3(1.0),pow(vec3(sP.b),vec3(0.85,1.0,1.25)),sF);gl_FragColor=vec4(clamp(sK*0.5,0.0,1.0),1.0);`).replace('#include <encodings_fragment>','').replace('#include <fog_fragment>','').replace('#include <tonemapping_fragment>','');
    };
  m.customProgramCacheKey=()=>'bchSteps3';const o=FT.m=new THREE.Mesh(g,m);o.name='BCH_steps';o.frustumCulled=false;o.receiveShadow=true;o.renderOrder=-1;o.visible=false;o.onBeforeRender=()=>{FT.dirty=false;};scene.add(o);};
// (the bare sand at a place: how far in from the water's line, or null where it is paving, a road or the sea)
B.onSand=(x,z)=>{if(!D||!B.inR(z))return null;const s=shoreX(z),d=x-s,w=B.wall(z)-s;if(d<0.2||d>w)return null;return Math.abs(groundY(x,z)-B.sandY(d,w))<0.03?d:null;};
const print=(x,z,fx,fz,sg,sc,d)=>{const i=FT.i,A=FT.m.geometry.attributes,wet=d<7,w=0.12*sc,l=0.22*sc,rx=-fz,rz=fx,e=0.25,y0=groundY(x,z),n=[groundY(x-e,z)-groundY(x+e,z),2*e,groundY(x,z-e)-groundY(x,z+e)],q=Math.hypot(...n),v=(wet?2:0)+(H(x,z)<0.5?0:1),life=d<2.5?14:d<7?60:300;
  [[-1,-1],[1,-1],[1,1],[-1,1]].forEach(([a,b],k)=>{const j=i*4+k,X=x+rx*w*a+fx*l*b,Z=z+rz*w*a+fz*l*b;A.position.setXYZ(j,X,y0-(n[0]*(X-x)+n[2]*(Z-z))/n[1]+0.012,Z);A.normal.setXYZ(j,n[0]/q,n[1]/q,n[2]/q);A.aF.setXYZW(j,sg>0?(a+1)/2:(1-a)/2,(b+1)/2,fx,fz);A.aS.setXYZW(j,FT.U.uT.value,life,sg,v);});
  for(const k in A){const a=A[k];a.updateRange.offset=FT.dirty?0:i*4*a.itemSize;a.updateRange.count=FT.dirty?-1:4*a.itemSize;a.needsUpdate=true;}FT.dirty=true;FT.i=(i+1)%FT.N;FT.n=Math.min(FT.N,FT.n+1);FT.m.geometry.setDrawRange(0,FT.n*6);FT.m.visible=true;};
// roots: the models that may be walking (their skeletons), each {o: its root, s: its size}
B.steps=(dt,roots)=>{FT.U.uT.value+=dt;if(!D||!B.S||dt<=0)return;const c=camera.position;if(!B.inR(c.z)||c.x-B.wall(c.z)>60)return;if(!FT.m)stepMesh();
  for(const {o,s} of roots){let F=FT.feet.get(o);if(!F){const b=n=>o.getObjectByName(n);F=['L','R'].map(k=>({a:b('foot_'+k),t:b('toes_'+k),sg:k==='R'?1:-1,x:0,z:0,T:0,px:1e9,pz:0,on:false}));FT.feet.set(o,F);}
    for(const f of F){if(!f.a||!f.t)continue;const A=f.a.matrixWorld.elements,T=f.t.matrixWorld.elements,x=(A[12]+T[12])/2,z=(A[14]+T[14])/2;f.T+=dt;if(f.T<0.045)continue;const v=Math.hypot(x-f.x,z-f.z)/f.T,b=o.matrixWorld.elements,bv=f.bx===undefined?0:Math.hypot(b[12]-f.bx,b[14]-f.bz)/f.T;f.bx=b[12];f.bz=b[14];f.x=x;f.z=z;f.T=0;
      if(bv>12){f.on=false;continue;}if(v>0.30+bv*0.45){f.on=false;continue;}if(f.on||Math.hypot(x-f.px,z-f.pz)<0.12)continue;const d=B.onSand(x,z);if(d===null||Math.min(A[13],T[13])-groundY(x,z)>0.16*s)continue;
      const fx=T[12]-A[12],fz=T[14]-A[14],l=Math.hypot(fx,fz)||1;f.on=true;f.px=x;f.pz=z;print(x,z,fx/l,fz/l,f.sg,s,d);}}};
B.stepsN=()=>FT;
B.tick=dt=>{if(!B.S)return;grass();if(!B.L){if(!NPC_T.some(q=>q.mod&&q.info.mod==='F')||!NPC_T.some(q=>q.mod&&q.info.mod==='M'))return;bathers();POSE.forEach(([s,c,t],i)=>PP[i]=mkP(s,c,t,MOBILE?26:110));const K=Kit();for(let i=0;i<8;i++)for(let j=0;j<4;j++){const x=-0.95+i*0.2375,z=-0.42+j*0.21;K.quad([x,0.01,z+0.21],[x+0.2375,0.01,z+0.21],[x+0.2375,0.01,z],[x,0.01,z],[1,1,1]);}B.towM=new THREE.InstancedMesh(K.geo(),B.towMat(),MOBILE?90:420);B.towM.frustumCulled=false;B.towM.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array((MOBILE?90:420)*3),3);B.towM.receiveShadow=true;scene.add(B.towM);TMP.m=new THREE.Matrix4();TMP.q=new THREE.Quaternion();ridersMake();}
  const c=camera.position,h=HOUR();if(nearOnes(dt)||Math.abs(c.x-fx)+Math.abs(c.z-fz)>9||Math.abs(h-fh)>0.25){fx=c.x;fz=c.z;fh=h;fill();}riders(dt);if((lt-=dt)<0){lt=0.5;walkers();}};
return B;})();
