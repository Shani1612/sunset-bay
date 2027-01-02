// Ben Gurion airport, where it really is, the road there from the Ayalon and all that lies round it (AIRPORT_LOG.md). The data: tools/tlv/airport (OpenStreetMap,
// Copernicus heights, Sentinel-2's colours), by squares of 500 m: a square is fetched, built a few milliseconds a frame, and dropped again when one has driven
// on. In the city and far from it nothing of this is fetched but the list of the squares. Off for now, at the owner's wish: on only with ?airport=1 (or ?studio=airport and ?studio=parking, its test pages).
window.AP=(()=>{
const A={on:/[?&](airport=1|studio=(airport|parking))/.test(location.search),cells:new Map(),edges:[],D:null,far:null,ms:4,n:0,groups:{}},T=THREE,CELL=500,FLAT=['asph','walk','kerb','lot','dirt','verge','green','deckr','rwy','taxi','shd','apron'];
let G=null,busy=0;const key=(x,z)=>Math.floor(x/CELL)+'|'+Math.floor(z/CELL),cl=(v,a,b)=>v<a?a:v>b?b:v;
const inR=(x,z,R)=>{let c=false;for(let i=0,j=R.length-1;i<R.length;j=i++){const a=R[i],b=R[j];if((a[1]>z)!==(b[1]>z)&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c;}return c;};
// the old city's ground reaches to x 3400, z 3100; in there the new ground stands only inside the area's own outline
const city=(x,z)=>x<3400&&z<3100&&!A.D.ring.some(r=>inR(x,z,r));
A.owns=(x,z)=>A.on&&!!A.D&&z>1630&&!(x<3400&&z<3100&&city(x,z))&&(z>1722||x<1160);
// (the spans of the old ground's strip at z that the new ground takes)
A.cut=z=>{if(!A.on||!A.D||z<1630)return [];const X=[];for(const R of A.D.ring)for(let i=0,j=R.length-1;i<R.length;j=i++){const a=R[i],b=R[j];if((a[1]>z)!==(b[1]>z))X.push((b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0]);}
  X.sort((a,b)=>a-b);const o=[];for(let i=0;i+1<X.length;i+=2)if(X[i+1]-X[i]>40)o.push([X[i]+14,X[i+1]-14]);return o;};
A.init=(D,g)=>{G=g;if(!A.on||!D){A.on=false;return;}A.D=D;for(const e of document.querySelectorAll('.tlvAttr,.bmA'))e.textContent+=' · נתב"ג: Overture Maps, Contains modified Copernicus Sentinel data 2026, Copernicus DEM';const b=s=>{const t=atob(s),u=new Uint8Array(t.length);for(let i=0;i<t.length;i++)u[i]=t.charCodeAt(i);return u;},f=D.far;f.Y=new Int16Array(b(f.y).buffer);f.M=b(f.m);f.A=b(f.a);f.y=f.m=f.a=null;
  if(A.S)A.S.init(g);for(const [i,j,n] of D.c)A.cells.set(i+'|'+j,{i,j,n,x:i*CELL,z:j*CELL,st:0});};
// after the world is made: room for the new nodes
A.start=()=>{if(!A.on)return;const N=G.TLVR.nodes;while(N.length<A.D.nodes+10)N.push(null);};
const farY=(x,z)=>{const f=A.D.far,u=cl((x-f.x0)/f.s,0,f.w-1.001),v=cl((z-f.z0)/f.s,0,f.h-1.001),i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,k=j*f.w+i,Y=f.Y;return ((Y[k]*(1-a)+Y[k+1]*a)*(1-b)+(Y[k+f.w]*(1-a)+Y[k+f.w+1]*a)*b)/10;};
const terrY=(c,x,z)=>{const u=cl((x-c.x)/10,0,49.999),v=cl((z-c.z)/10,0,49.999),i=Math.floor(u),j=Math.floor(v),f=u-i,g=v-j,k=j*51+i,H=c.H,a=H[k],b=H[k+1],d=H[k+51],e=H[k+52];return f+g<=1?a+(b-a)*f+(d-a)*g:e+(d-e)*(1-f)+(b-e)*(1-g);};
// what one stands on at (x, z): of the surfaces there, the highest that is not over one's head (hint: where one is now); null: not here
A.groundY=(x,z,hint)=>{if(!A.owns(x,z))return null;const c=A.cells.get(key(x,z));if(!c||!c.H)return farY(x,z);
  const h=hint===undefined?1e9:hint+1.1;let best=null,low=1e9;const t=terrY(c,x,z);if(!(c.hole&&c.hole(x,z))){if(t<=h)best=t;low=t;}
  if(c.B){const X=x-c.x,Z=z-c.z,k=cl(Math.floor(Z/10),0,49)*50+cl(Math.floor(X/10),0,49),P=c.P,I=c.I;for(let q=c.B0[k];q<c.B0[k+1];q++){const o=c.B[q]*3,a=I[o]*3,b=I[o+1]*3,d=I[o+2]*3,bx=P[b]-P[a],bz=P[b+2]-P[a+2],dx=P[d]-P[a],dz=P[d+2]-P[a+2],px=X-P[a],pz=Z-P[a+2],D=bx*dz-bz*dx;if(Math.abs(D)<1e-6)continue;
      const u=(px*dz-pz*dx)/D,v=(bx*pz-bz*px)/D;if(u<-1e-3||v<-1e-3||u+v>1.001)continue;const y=P[a+1]+(P[b+1]-P[a+1])*u+(P[d+1]-P[a+1])*v;if(y<=h&&(best===null||y>best))best=y;if(y<low)low=y;}}
  return best===null?low:best;};
// ---- what it is made of
const lin=v=>v<0.04045?v/12.92:Math.pow((v+0.055)/1.055,2.4),LUT=new Float32Array(64).map((_,i)=>lin(Math.min(1,i*4/255)));
function mats(){if(A.M)return A.M;const M=A.M={},S=o=>new T.MeshStandardMaterial(o),tx=G.TEX,
    // (worn tarmac from a car: its own grain only close by, and large patches of wear)
    tar=m=>{const was=m.onBeforeCompile;m.onBeforeCompile=sh=>{was(sh);sh.vertexShader='varying vec3 vTq;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvTq=(modelMatrix*vec4(transformed,1.)).xyz;');sh.fragmentShader='varying vec3 vTq;\n'+sh.fragmentShader.replace('#include <map_fragment>','{vec3 a=mapTexelToLinear(texture2D(map,vUv)).rgb,b=mapTexelToLinear(texture2D(map,vUv,7.)).rgb,w=mapTexelToLinear(texture2D(map,vTq.xz/97.,2.)).rgb;float d=length(vTq-cameraPosition);diffuseColor.rgb*=mix(b,a,.38*(1.-smoothstep(12.,70.,d)))*mix(1.,clamp(w.g/max(b.g,.01),.6,1.5),.13);}');};m.customProgramCacheKey=()=>'aptar';return m;};
  M.terr=G.streetAOMat(S({map:tx.sand.albedo,vertexColors:true,roughness:0.96}),false,'walk');{const was=M.terr.onBeforeCompile,season=A.season={value:0};M.terr.onBeforeCompile=sh=>{was(sh);sh.uniforms.apG={value:tx.tlvgrass?tx.tlvgrass.albedo:tx.grass.albedo};sh.uniforms.apS=season;
      sh.vertexShader='attribute vec3 col2;varying vec3 vC2;varying vec3 vTp;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvC2=col2;vTp=(modelMatrix*vec4(transformed,1.)).xyz;');
      sh.fragmentShader='varying vec3 vC2;varying vec3 vTp;uniform sampler2D apG;uniform float apS;\n'+sh.fragmentShader.replace('#include <color_fragment>','').replace('#include <map_fragment>',`
  {vec3 c=mix(vColor,vC2,apS);{float gg=max(0.,c.g-c.r);c.r+=gg*.52;c.b-=gg*.18;c=max(c,vec3(.004));float L=dot(c,vec3(.3,.59,.11));c=mix(vec3(L),c,.82)*(.40/(L+.34))*(L+.012)/(L+.0001);}float d=length(vTp-cameraPosition),gr=smoothstep(.0,.09,(c.g-max(c.r*.92,c.b))/(c.g+.02));
   vec3 s1=texture2D(map,vTp.xz/5.).rgb,s0=texture2D(map,vTp.xz/5.,9.).rgb,g1=texture2D(apG,vTp.xz/4.).rgb,g0=texture2D(apG,vTp.xz/4.,9.).rgb,g2=texture2D(apG,vTp.xz/23.).rgb;
   vec3 k=mix(s1/max(s0,vec3(.02)),g1/max(g0,vec3(.02)),gr),k2=g2/max(g0,vec3(.02));k=mix(k,vec3(1.),smoothstep(60.,420.,d));k*=mix(vec3(1.),k2,.35*(1.-smoothstep(300.,900.,d)));
   diffuseColor.rgb=c*clamp(k,.35,2.1);}`);};M.terr.customProgramCacheKey=()=>'apterr';}
  M.asph=tar(G.streetAOMat(G.texMat('asphalt_light',0.88),false,'road'));M.asph.color.setRGB(0.62,0.62,0.63);M.asph.polygonOffset=true;M.asph.polygonOffsetFactor=-1;M.asph.polygonOffsetUnits=-1;
  M.lot=tar(G.streetAOMat(G.texMat('asphalt_light',0.9),false,'road'));M.lot.color.setRGB(0.72,0.71,0.7);M.walk=G.streetAOMat(G.texMat('pavers',0.86),false);M.walk.color.setRGB(0.80,0.775,0.74);M.kerb=G.texMat('curb',0.75);M.kerb2=S({color:0x827f77,roughness:.85});
  M.verge=S({map:tx.sand.albedo,color:0x6f685b,roughness:1});M.green=S({map:(tx.tlvgrass||tx.grass).albedo,color:0x9fb07a,roughness:1});M.dirt=S({map:tx.sand.albedo,color:0xb9a184,roughness:1});M.ball=S({map:tx.sand.albedo,color:0x8a8580,roughness:1,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1});
  // (terminal 3's front: the lamps in the canopy's ceiling light the kerb of the upper road, and those under its deck the lower one. Its front runs from (9029, 8510), 181 m)
  const CURB='vec3 cw=cameraPosition-vViewPosition*mat3(viewMatrix);vec2 cq=cw.xz-vec2(9029.,8509.9);float ca=dot(cq,vec2(.8524,.5229)),cb=dot(cq,vec2(-.5229,.8524));totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.86,.66)*.85*lampK*smoothstep(-25.,5.,ca)*(1.-smoothstep(176.,206.,ca))*smoothstep(-6.,0.,cb)*(1.-smoothstep(16.,44.,cb))*smoothstep(11.,13.,cw.y)*(.8+.2*cos(ca*.70));';
  // (beyond the ground picture of the lamps' light, 160 m round the player: what lamps and masts give on the whole)
  const nl=(m,k)=>{const was=m.onBeforeCompile,key=m.customProgramCacheKey();m.onBeforeCompile=sh=>{was(sh);sh.fragmentShader=sh.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{vec2 q=(cameraPosition-vViewPosition*mat3(viewMatrix)).xz-lampO.xy;totalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.74,.48)*${k.toFixed(2)}*lampK*smoothstep(110.,165.,max(abs(q.x),abs(q.y)));${CURB}}`);};m.customProgramCacheKey=()=>key+'nl'+k;};A.nl=nl;
  nl(M.asph,.9);nl(M.lot,.8);M.conc=S({color:0x918d84,roughness:.88,flatShading:true});M.steel=S({color:0x9da3a8,roughness:.45,metalness:.6,flatShading:true});M.deckr=M.conc;
  // (cast concrete: a seam each 3 m, its tie holes, rain streaks down from the top, a fine grain)
  M.conc.onBeforeCompile=sh=>{sh.vertexShader='varying vec3 vCw;\n'+sh.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvCw=(modelMatrix*vec4(position,1.)).xyz;');
    sh.fragmentShader='varying vec3 vCw;float cH(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*43.);}float cN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(cH(i),cH(i+vec2(1,0)),f.x),mix(cH(i+vec2(0,1)),cH(i+vec2(1,1)),f.x),f.y);}\n'+sh.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
{vec3 n=cross(dFdx(vCw),dFdy(vCw));n/=max(length(n),1e-9);float up=abs(n.y),nr=1.-smoothstep(25.,90.,distance(vCw,cameraPosition));vec2 t=vec2(-n.z,n.x);t/=max(length(t),1e-4);float u=up>.7?vCw.x:dot(vCw.xz,t),v=up>.7?vCw.z:vCw.y;
float g=.86+.2*cN(vec2(u,v)*.55)+.1*(cN(vec2(u,v)*9.)-.5)*nr;if(up<.7){float k=abs(fract(u/3.)-.5)*3.;g*=1.-.35*(1.-smoothstep(.0,.03,1.5-k))*nr;g*=.84+.2*cN(vec2(u*2.6,v*.16));vec2 h=vec2(fract(u)-.5,fract(v/.9)-.5);g*=1.-.4*nr*(1.-smoothstep(.02,.03,length(h*vec2(1.,.9))));}
diffuseColor.rgb*=g*vec3(1.02,1.,.965);}`).replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>\n{${CURB}}`);};M.conc.extensions={derivatives:true};
  M.paint=S({vertexColors:true,roughness:.6,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4});
  {const c=document.createElement('canvas');c.width=256;c.height=128;const x=c.getContext('2d');x.fillStyle='#857f78';x.fillRect(0,0,256,128);for(let i=0;i<2600;i++){const v=90+Math.random()*80|0;x.fillStyle=`rgb(${v+8},${v+2},${v-6})`;x.fillRect(Math.random()*256,Math.random()*128,3,2);}
    for(const y of [18,82]){x.fillStyle='#b5b0a6';x.fillRect(22,y,212,26);x.fillStyle='#8d887e';x.fillRect(22,y+24,212,3);}for(const u of [64,186]){x.fillStyle='#5d4a3c';x.fillRect(u-3,0,12,128);x.fillStyle='#c9ccd0';x.fillRect(u,0,6,128);}
    const t=new T.CanvasTexture(c);t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;M.track=S({map:t,roughness:.8,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2});}
  {const slab=document.createElement('canvas');slab.width=slab.height=512;const x=slab.getContext('2d');x.fillStyle='#87857f';x.fillRect(0,0,512,512);for(let i=0;i<9000;i++){const v=116+Math.random()*30|0;x.fillStyle=`rgba(${v},${v-2},${v-8},.5)`;x.fillRect(Math.random()*512,Math.random()*512,2+Math.random()*3,2);}
    for(let i=0;i<46;i++){const r=6+Math.random()*26,a=Math.random()*512,b=Math.random()*512,g=x.createRadialGradient(a,b,0,a,b,r);g.addColorStop(0,`rgba(40,38,36,${.05+Math.random()*.16})`);g.addColorStop(1,'rgba(40,38,36,0)');x.fillStyle=g;x.fillRect(a-r,b-r,2*r,2*r);}x.fillStyle='#5f5d58';for(const q of [0,256]){x.fillRect(q,0,3,512);x.fillRect(0,q,512,3);}
    const t=new T.CanvasTexture(slab);t.encoding=T.sRGBEncoding;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=8;M.apron=G.streetAOMat(S({map:t,roughness:.9}),false,'road');
    for(const [k,c] of [['rwy',.56],['taxi',.95],['shd',1.15]]){M[k]=tar(G.streetAOMat(G.texMat('asphalt_light',.9),false,'road'));M[k].color.setRGB(c,c,c*1.01);}for(const k of ['rwy','taxi','shd','apron']){M[k].polygonOffset=true;M[k].polygonOffsetFactor=-1;M[k].polygonOffsetUnits=-1;}}
  nl(M.apron,.42);nl(M.taxi,.1);
  for(const k of ['conc','steel','paint','kerb2'])M[k].side=T.FrontSide;return M;}
const UVS={apron:15,rwy:12,taxi:12,shd:12,asph:12,lot:12,walk:6,kerb:2,verge:5,green:4,dirt:5,ball:3},PC=[[.86,.86,.84],[.85,.55,.05],[.05,.05,.05],[.75,.08,.05],[.08,.2,.6]];
// ---- a square's file: fetched, unpacked, then built by steps
async function load(c){const t=await fetch(`assets/airport/c_${c.i}_${c.j}.txt`).then(r=>{if(!r.ok)throw new Error(r.status);return r.text();}),s=atob(t),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);return G.gunzip(u);}
function* build(c,buf){const M=mats(),L=new Uint32Array(buf,0,1)[0],J=JSON.parse(new TextDecoder().decode(new Uint8Array(buf,4,L)));let o=4+L;yield;
  const rd=(C,n,div,off)=>{const a=new C(buf,o,n);o+=Math.ceil(n*C.BYTES_PER_ELEMENT/4)*4;if(div===undefined){for(let i=1;i<n;i++)a[i]+=a[i-1];return a;}const f=new Float32Array(n);let v=0;const w=C===Int16Array;for(let i=0;i<n;i++){v+=a[i];v=w?v<<16>>16:v&65535;f[i]=v/div-(off||0);}return f;};
  const grp=c.g=new T.Group();grp.name='AP_'+c.i+'_'+c.j;      // (named: the city hides its nameless groups 360 m off)
  grp.position.set(c.x,0,c.z);grp.matrixAutoUpdate=false;grp.updateMatrix();c.ms={};const flat=[];
  for(const k in J.g){const [nv,nf,nx,big]=J.g[k],x=rd(Uint16Array,nv,100,60),z=rd(Uint16Array,nv,100,60),y=rd(Int16Array,nv,100),X=[];for(let q=0;q<nx;q++)X.push(rd(Uint16Array,nv,1));const I=rd(big?Uint32Array:Uint16Array,nf*3);yield;
    const P=new Float32Array(nv*3);for(let i=0;i<nv;i++){P[i*3]=x[i];P[i*3+1]=y[i];P[i*3+2]=z[i];}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setIndex(new T.BufferAttribute(big?I:new Uint16Array(I),1));
    const mt=M[k]||M.conc;if(!mt.flatShading){const N=new Int8Array(nv*4);for(let i=0;i<nv;i++)N[i*4+1]=127;if(k==='kerb2')g.computeVertexNormals();else g.setAttribute('normal',new T.BufferAttribute(N,4,true));}
    if(UVS[k]){const s=UVS[k],U=new Float32Array(nv*2);for(let i=0;i<nv;i++){U[i*2]=(x[i]+(c.x%(s*50)))/s;U[i*2+1]=(z[i]+(c.z%(s*50)))/s;}g.setAttribute('uv',new T.BufferAttribute(U,2));}
    if(k==='track'){const U=new Float32Array(nv*2);for(let i=0;i<nv;i++){U[i*2]=X[0][i]/300;U[i*2+1]=X[1][i]/120;}g.setAttribute('uv',new T.BufferAttribute(U,2));}
    if(k==='paint'){const C=new Uint8Array(nv*4);for(let i=0;i<nv;i++){const p=PC[X[0][i]]||PC[0];for(let q=0;q<3;q++)C[i*4+q]=p[q]*255;C[i*4+3]=255;}const a=new T.BufferAttribute(new Uint8Array(nv*3).map((_,i)=>C[(i/3|0)*4+i%3]),3,true);g.setAttribute('color',a);}
    g.computeBoundingSphere();const m=new T.Mesh(g,mt);m.receiveShadow=true;m.matrixAutoUpdate=false;m.userData.noWait=A.warm;m.name='ap_'+k;if(FLAT.includes(k)){flat.push([P,I]);}grp.add(m);c.ms[k]=m;yield;}
  // the ground
  const H=rd(Int16Array,2601,100);o=o;const C1=new Float32Array(2601*3),C2=new Float32Array(2601*3);for(const C of [C1,C2])for(let q=0;q<3;q++){const a=new Uint8Array(buf,o,2601);o+=2604;let v=0;for(let i=0;i<2601;i++){v=(v+a[i])&255;C[i*3+q]=LUT[v&63];}}yield;
  {const P=new Float32Array(2601*3),N=new Float32Array(2601*3),U=new Float32Array(2601*2),I=[];for(let j=0;j<51;j++)for(let i=0;i<51;i++){const k=j*51+i,l=H[j*51+Math.max(0,i-1)],r=H[j*51+Math.min(50,i+1)],u=H[Math.max(0,j-1)*51+i],d=H[Math.min(50,j+1)*51+i],nx=(l-r)/20,nz=(u-d)/20,s=1/Math.hypot(nx,1,nz);P[k*3]=i*10;P[k*3+1]=H[k];P[k*3+2]=j*10;N[k*3]=nx*s;N[k*3+1]=s;N[k*3+2]=nz*s;}
    const near=c.x<3400&&c.z<3100;for(let j=0;j<50;j++)for(let i=0;i<50;i++){if(near&&[[1,1],[9,1],[1,9],[9,9]].every(([a,b])=>!A.owns(c.x+i*10+a,c.z+j*10+b)))continue;const k=j*51+i;I.push(k,k+51,k+1,k+1,k+51,k+52);}
    const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));g.setAttribute('uv',new T.BufferAttribute(U,2));g.setAttribute('color',new T.BufferAttribute(C1,3));g.setAttribute('col2',new T.BufferAttribute(C2,3));g.setIndex(I);g.computeBoundingSphere();const m=new T.Mesh(g,M.terr);m.receiveShadow=true;m.matrixAutoUpdate=false;m.userData.noWait=A.warm;m.name='ap_terr';grp.add(m);c.ms.terr=m;}yield;
  // what one stands on, by 10 m
  {let nv=0,nt=0;for(const [P,I] of flat){nv+=P.length;nt+=I.length;}const P=new Float32Array(nv),I=new Uint32Array(nt);let a=0,b=0;for(const [p,i] of flat){P.set(p,a);for(let q=0;q<i.length;q++)I[b+q]=i[q]+a/3;a+=p.length;b+=i.length;}yield;
    const n=nt/3,B0=new Uint32Array(2501),box=q=>{const a=I[q*3]*3,b=I[q*3+1]*3,d=I[q*3+2]*3;return [cl(Math.floor(Math.min(P[a],P[b],P[d])/10),0,49),cl(Math.floor(Math.max(P[a],P[b],P[d])/10),0,49),cl(Math.floor(Math.min(P[a+2],P[b+2],P[d+2])/10),0,49),cl(Math.floor(Math.max(P[a+2],P[b+2],P[d+2])/10),0,49)];};
    for(let q=0;q<n;q++){const [x0,x1,z0,z1]=box(q);for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++)B0[z*50+x+1]++;if(q%4000===3999)yield;}for(let i=0;i<2500;i++)B0[i+1]+=B0[i];const at=B0.slice(),B=new Uint32Array(B0[2500]);yield;
    for(let q=0;q<n;q++){const [x0,x1,z0,z1]=box(q);for(let z=z0;z<=z1;z++)for(let x=x0;x<=x1;x++)B[at[z*50+x]++]=q;if(q%4000===3999)yield;}c.P=P;c.I=I;c.B0=B0;c.B=B;c.H=H;}yield;
  // walls, rails and piers that stop a car
  c.L=[];let nl=0;const wall=(ax,az,bx,bz,hw,y0,y1)=>{const len=Math.hypot(bx-ax,bz-az);if(len<.05)return;const m=Math.ceil(len/16);for(let q=0;q<m;q++){const x0=ax+(bx-ax)*q/m,z0=az+(bz-az)*q/m,x1=ax+(bx-ax)*(q+1)/m,z1=az+(bz-az)*(q+1)/m;c.L.push(G.addLine(x0,z0,x1,z1,hw,0,y0,y1-.25));}};
  for(const w of J.w){for(let q=1;q+5<w.length;q+=3){wall(c.x+w[q],c.z+w[q+1],c.x+w[q+3],c.z+w[q+4],.18,Math.min(w[q+2],w[q+5])-.8,Math.max(w[q+2],w[q+5])+Math.max(.5,w[0]-.1));if(++nl%150===0)yield;}}
  for(const [x,z,y0,y1] of J.pi)wall(c.x+x-.5,c.z+z,c.x+x+.5,c.z+z,.9,y0,y1-.6);yield;
  // the streets' net
  c.E=[];const ND=G.TLVR.nodes;for(const [i,x,z,sig] of J.n)if(!ND[i])ND[i]={x,z,e:[],sig:!!sig,h:0,y:1,r:0};let ne=0;
  for(const d of J.e){const P=[],Y=[];for(let q=0;q<d.p.length;q+=3)P.push([d.p[q],d.p[q+1]]),Y.push(d.p[q+2]);let L=0;const S=[0];for(let q=1;q<P.length;q++)S.push(L+=Math.hypot(P[q][0]-P[q-1][0],P[q][1]-P[q-1][1]));if(L<.5)continue;
    const n=d.lf+d.lb,LW=n*d.lw,sh=d.sh||[0,0],e={k:1e5+d.k,ap:1,a:d.a,b:d.b,P,L,w:LW,hl:LW/2+sh[0],hr:LW/2+sh[1],LW,lw:d.lw,pl:0,pr:0,cl:0,cr:0,ml:0,mr:0,gl:0,gr:0,sl:d.wk||0,sr:d.wk||0,ct:0,lf:d.lf,lb:d.lb,one:!!d.o,type:d.nt?'service':d.t,name:d.n,draw:true,maxspeed:d.v,bf:0,bb:0,lo:1,inJ:false,br:0,lv:d.lv||0,
      s0:d.s0,s1:Math.min(d.s1,L-.05),x0:Math.min(...P.map(p=>p[0])),x1:Math.max(...P.map(p=>p[0])),z0:Math.min(...P.map(p=>p[1])),z1:Math.max(...P.map(p=>p[1]))};e.T=P;
    e.y=s=>{let i=1;while(i<S.length-1&&S[i]<s)i++;return Y[i-1]+(Y[i]-Y[i-1])*cl((s-S[i-1])/Math.max(1e-3,S[i]-S[i-1]),0,1);};
    if(e.s1-e.s0>.1){c.E.push(e);for(const q of [e.a,e.b])if(ND[q])ND[q].e.push(e);if(!d.nt&&e.s1-e.s0>15&&L>1)A.edges.push(e);}if(++ne%60===0)yield;}
  for(const [i,,,sig] of J.n)if(sig)lights(i,ND[i]);yield;
  c.J=J.b;c.pr=J.p||null;c.dest=J.d||null;c.J0=J;yield;
  // the houses: squares of 250 m for the game's own builder (their walls as the city's)
  c.tiles=[];for(let q=0;q<4;q++)if(J.b[q].length){const k=`ap_${c.i}_${c.j}_${q}`,t={f:k,i:c.i*2+(q&1),j:c.j*2+(q>>1),s:250,n:J.b[q].length,x0:c.x+(q&1)*250,z0:c.z+(q>>1)*250,st:0,near:null,far:null,d:1e9,ap:{buildings:J.b[q]}};c.tiles.push(t);G.TLVS.tiles.push(t);}
  G.scene.add(grp);grp.updateMatrixWorld(true);yield;if(A.S){A.S.cell(c);yield;}for(const f of A.onCell)f(c,J);}
A.onCell=[];A.onDrop=[];
// (a signalled junction: the streets along one line go together)
function lights(i,nd){const N0={signal:true,t0:((nd.x*7+nd.z*13)%26+26)%26};nd.L=N0;let a0=null;for(const e of nd.e){const at=e.a===i,P=e.P,p=at?P[0]:P[P.length-1],q=at?P[1]:P[P.length-2],an=Math.atan2(q[1]-p[1],q[0]-p[0]);if(a0===null)a0=an;const d=Math.abs(an-a0)%Math.PI,ax=d<Math.PI/4||d>3*Math.PI/4?'x':'z';if(at)e.sigA={n:N0,ax};else e.sigB={n:N0,ax};}}
function drop(c){for(const f of A.onDrop)f(c);if(c.g){G.scene.remove(c.g);c.g.traverse(o=>{if(o.geometry)o.geometry.dispose();});}for(const L of c.L||[])if(L)G.cutLine(L);const ND=G.TLVR.nodes,S=new Set(c.E||[]);if(S.size){A.edges=A.edges.filter(e=>!S.has(e));for(const e of S)for(const q of [e.a,e.b])if(ND[q])ND[q].e=ND[q].e.filter(o=>o!==e);}
  if(c.tiles){const t=new Set(c.tiles);for(const q of t)G.tileDrop(q);G.TLVS.tiles=G.TLVS.tiles.filter(q=>!t.has(q));}for(const k of ['g','ms','P','I','B','B0','H','L','E','J','J0','tiles','gen','pr','S'])c[k]=null;c.st=0;}
function farMesh(){const f=A.D.far,n=f.w*f.h,P=new Float32Array(n*3),C1=new Float32Array(n*3),C2=new Float32Array(n*3),I=[];for(let j=0;j<f.h;j++)for(let i=0;i<f.w;i++){const k=j*f.w+i;P[k*3]=f.x0+i*f.s;P[k*3+1]=f.Y[k]/10-9;P[k*3+2]=f.z0+j*f.s;for(let q=0;q<3;q++){C1[k*3+q]=lin(f.M[k*3+q]/255);C2[k*3+q]=lin(f.A[k*3+q]/255);}}
  for(let j=0;j<f.h-1;j++)for(let i=0;i<f.w-1;i++){const x=f.x0+i*f.s+50,z=f.z0+j*f.s+50;if(x<3500&&z<3200)continue;const k=j*f.w+i;if(!A.cells.has(key(x,z)))for(const q of [k,k+1,k+f.w,k+f.w+1])if(P[q*3+1]<f.Y[q]/10-.5&&f.x0+(q%f.w)*f.s>3400)P[q*3+1]=f.Y[q]/10-.4;I.push(k,k+f.w,k+1,k+1,k+f.w,k+f.w+1);}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('color',new T.BufferAttribute(C1,3));g.setAttribute('col2',new T.BufferAttribute(C2,3));g.setAttribute('uv',new T.BufferAttribute(new Float32Array(n*2),2));g.setIndex(I);g.computeVertexNormals();const m=new T.Mesh(g,mats().terr);m.matrixAutoUpdate=false;m.name='ap_far';return m;}
// each frame: what comes in, a few ms of building, what goes
let cool=0;
A.tick=(dt,x,z)=>{if(!A.on||!A.D)return;if(A.S)A.S.tick(dt,x,z);if(A.PK&&A.PK.tick)A.PK.tick(dt,x,z);const R=G.MOBILE?900:1450,OUT=R+450;
  if(z<1630-R){if(A.n&&(cool-=dt)<0){cool=.4;for(const c of A.cells.values())if(c.st){if(c.st===3)drop(c);}A.n=0;if(A.far){A.far.visible=false;if(G.SKYL.land)G.SKYL.land.position.y=0;}}return;}
  if(A.gen){const t0=performance.now();let c=A.gen;try{while(performance.now()-t0<A.ms){if(c.gen.next().done){c.st=3;c.gen=null;A.gen=null;A.n++;A.warm=true;break;}}}catch(e){console.warn('airport '+c.i+'_'+c.j,e);drop(c);c.st=4;A.gen=null;}A.tb=Math.max(A.tb||0,performance.now()-t0);return;}
  let b=null,bd=R,worst=null,wd=OUT;for(const c of A.cells.values()){const d=Math.hypot(Math.max(c.x-x,0,x-c.x-CELL),Math.max(c.z-z,0,z-c.z-CELL));c.d=d;if(c.st===0&&d<bd){b=c;bd=d;}else if(c.st===3){if(d>wd){worst=c;wd=d;}else{const s=d<160;for(const k of ['conc','steel'])if(c.ms[k])c.ms[k].castShadow=s&&!G.MOBILE;if(c.ms.steel)c.ms.steel.visible=d<700;if(c.ms.paint)c.ms.paint.visible=d<900;if(c.ms.kerb2)c.ms.kerb2.visible=d<300;if(c.ms.kerb)c.ms.kerb.visible=d<700;}}}
  if(worst)drop(worst);if(bd<R&&!A.kit){A.kit=1;const im=new Image();Promise.all([G.kit('assets/airport/kit.glb'),new Promise((r,j)=>{im.onload=r;im.onerror=j;G.pic('assets/airport/trees.png').then(u=>im.src=u);}),A.PK&&A.PK.on&&A.PK.load(G),A.PK&&A.PK.on&&G.kit('assets/airport/pcars.glb')]).then(([g,,,pc])=>A.S.models(g,im,pc)).catch(e=>console.warn('airport kit',e));}if(!A.far&&bd<R){A.far=farMesh();G.scene.add(A.far);}if(A.far){A.far.visible=true;if(G.SKYL.land)G.SKYL.land.position.y=-40;}
  for(const c of A.cells.values())if(c.buf){c.gen=build(c,c.buf);c.buf=null;A.gen=c;break;}
  if(b&&busy<2){b.st=1;busy++;load(b).then(q=>{b.buf=q;b.st=2;}).catch(e=>{console.warn('airport '+b.i+'_'+b.j,e);b.st=4;}).finally(()=>busy--);}};
A.terrY=terrY;A.farY=farY;A.lin=lin;A.mats=mats;
A.idle=()=>!A.on||(!A.PK||!A.PK.idle||A.PK.idle())&&!A.gen&&!busy&&![...A.cells.values()].some(c=>c.st===1||c.st===2||c.st===0&&!(c.d>=(G.MOBILE?900:1450)));
return A;})();
