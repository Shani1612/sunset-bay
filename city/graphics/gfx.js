// The graphics task's own code (GRAPHICS_LOG.md): what it adds to three.js r128's materials and to the sky. Loaded before the game;
// city/build_page.py puts it into the published page. Nothing here runs by itself but the chunks' change just below.
window.GFX=(()=>{
const G={T:{},U:{t:{value:0}}};
// Physical lights: a lamp's light falls off with the square of the distance (in candela). The game's sun, sky and light maps were set in
// units of light over pi, so the shaders go on multiplying by pi, whatever the switch says
{const C=THREE.ShaderChunk;for(const k in C)if(/#ifndef PHYSICALLY_CORRECT_LIGHTS/.test(C[k]))C[k]=C[k].replace(/#ifndef PHYSICALLY_CORRECT_LIGHTS/g,'#if 1');}
G.tex=(url,o,done)=>{const t=new THREE.TextureLoader().load(url,()=>{done&&done(t);},undefined,()=>console.warn('graphics: '+url));t.wrapS=t.wrapT=THREE.RepeatWrapping;return Object.assign(t,o||{});};

// ---- the sky: the light the air scatters (Preetham, as in three.js r128's examples/jsm/objects/Sky.js) for a clear Mediterranean sky,
// and real clouds taken from Poly Haven's HDRIs (make_clouds.py): R how much cloud, G its light, B an overcast deck
G.SKY=`uniform sampler2D cloudT;uniform float cloudOn;
vec3 gfxAir(vec3 d,vec3 s){
  float zc=clamp(s.y,-1.0,1.0),E=1000.0*max(0.0,1.0-exp(-((1.6110731557-acos(zc))/1.5))),sf=1.0-clamp(1.0-exp(s.y/1.125),0.0,1.0);
  vec3 bR=vec3(5.8045e-6,1.35629e-5,3.02659e-5)*sf,bM=vec3(0.95823,1.44771,2.12436)*1e-6;
  float z=acos(clamp(d.y,0.0,1.0)),inv=1.0/(cos(z)+0.15*pow(93.885-degrees(z),-1.253));vec3 F=exp(-(bR*8400.0*inv+bM*1250.0*inv));
  float c=dot(d,s),rp=0.0596831*(1.0+pow(c*0.5+0.5,2.0)),mp=0.0795775*0.36/pow(max(1.64-1.6*c,0.02),1.5);
  vec3 q=E*(bR*rp+bM*mp)/(bR+bM),L=pow(max(q*(1.0-F),vec3(0.0)),vec3(1.5));
  L*=mix(vec3(1.0),pow(max(q*F,vec3(0.0)),vec3(0.5)),clamp(pow(1.0-zc,5.0),0.0,1.0));
  vec3 t=pow((L+0.1*F)*0.04+vec3(0.0,0.0003,0.00075),vec3(1.0/(1.2+1.2*sf)));
  return pow(t,vec3(1.9))*0.3*(1.0+1.6*clamp(1.0-s.y*2.9,0.0,1.0));}
// (turned with the sun, so that the clouds are bright on the sun's side as they were when they were taken, and drifting)
vec4 gfxCloud(vec3 d,vec3 s,float t){float u=(atan(d.x,-d.z)-atan(s.x,-s.z))/6.2831853+0.603+t*0.00004;
  return texture2D(cloudT,vec2(u,clamp(asin(clamp(d.y,0.0,1.0))/1.5707963,0.003,0.997)));}
`;

// ---- the sea. Three.js's Water.js mirrors the scene by drawing it all once more (its draws doubled by the beach), so the sea takes the
// sky's reflection from the reflections' cube, and the rest is worked out here: d = metres from the shoreline (negative: out to sea)
const NOISE=`float gN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1.0,0.0),vec2(127.1,311.7)),dot(i+vec2(0.0,1.0),vec2(127.1,311.7)),dot(i+1.0,vec2(127.1,311.7))))*43758.5453);return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y);}
float gF(vec2 p){return 0.5*gN(p)+0.25*gN(p*2.03+7.1)+0.15*gN(p*4.1+3.3)+0.1*gN(p*8.3+1.7);}
`;
// (how far up the sand the last wave has run, in metres from the shoreline: the sea and the sand ask the same)
const SWASH=`float gSw(float z,float t){float a=gN(vec2(z*0.045,t*0.10)),ph=t*0.42+a*5.0;return 0.9+1.5*(0.5+0.5*sin(ph))+1.2*(gN(vec2(z*0.16,t*0.07))-0.5);}
`;
// (the breakers: how far through a wave the place is, its crest near 1, and how much of a wave there is)
const BREAK=`float gOpen(float z){return 1.0-smoothstep(-1050.0,-1020.0,z)*(1.0-smoothstep(-745.0,-715.0,z));}      // (no breakers in the marina and by its wall)
vec2 gBr(float d,float z,float t){float wob=gF(vec2(z*0.022,t*0.018))*13.0,ph=((d+wob)*0.30-t*0.62)/6.2831853,b=floor(ph);
  return vec2(ph-b,smoothstep(0.34,0.58,gN(vec2(z*0.035+b*17.3,b*3.1)))*smoothstep(-52.0,-26.0,d)*smoothstep(0.0,-7.0,d));}
`;
G.U.rough={value:0};G.U.day={value:1};G.U.deep={value:new THREE.Color(0.005,0.026,0.054)};
// the shore's lights in the water at night: the promenade's lamps, the kiosks' and the hotels' windows above them, where the mirrored ray meets the row of houses
const CITYL=`vec3 gCity(vec3 p,float off,vec3 V,vec3 N,float day){if(day>0.98)return vec3(0.0);vec3 R=reflect(-V,N);if(R.x<0.03||R.y<0.0)return vec3(0.0);float D=off+45.0,t=D/R.x,y=R.y*t,z=p.z+R.z*t;
  float c=floor(z/26.0),l=exp(-pow((fract(z/26.0)-0.5)*26.0/2.6,2.0))*smoothstep(0.5,5.0,y)*(1.0-smoothstep(9.0,17.0,y));
  float b=gN(vec2(floor(z/62.0)*7.3,3.0)),h=12.0+70.0*b*b,wn=smoothstep(0.45,0.85,gN(vec2(z*0.16,y*0.13)))*(1.0-smoothstep(h*0.8,h,y))*smoothstep(4.0,9.0,y);
  float nk=smoothstep(3.0,5.0,y)*(1.0-smoothstep(5.0,8.0,y))*step(0.62,gN(vec2(floor(z/19.0)*5.3,9.0)));
  return (vec3(1.0,0.62,0.30)*(l*2.6+nk*1.1)+vec3(1.0,0.74,0.46)*wn*0.42)*(1.0-day)*pow(1.0-max(0.0,dot(V,N)),3.0)*exp(-off/420.0);}
`;
G.sea=m=>{m.extensions={derivatives:true};m.defines=Object.assign(m.defines||{},{FOG_ALL:''});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{gT:G.U.t,gRo:G.U.rough,gDay:G.U.day,gDeep:G.U.deep});
    s.vertexShader='attribute float sd;varying float vSd;varying vec3 vSw;uniform float gT;uniform float gRo;\n'+NOISE+BREAK+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      {vec2 b=gBr(sd,position.z,gT);b.y*=gOpen(position.z);transformed.y+=(0.42+0.35*gRo)*b.y*smoothstep(0.35,0.90,b.x)*(1.0-smoothstep(0.90,1.0,b.x));}`)
      .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvSd=sd;vSw=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying float vSd;varying vec3 vSw;uniform float gT;uniform float gRo;uniform float gDay;uniform vec3 gDeep;float gFoam=0.0;float gFar=0.0;\n'+NOISE+CITYL+SWASH+BREAK+s.fragmentShader
      .replace('#include <color_fragment>',`
      {vec2 q=vSw.xz;float d=vSd,px=length(fwidth(q)),fine=1.0-smoothstep(0.12,0.9,px);gFar=smoothstep(60.0,900.0,length(vViewPosition));
       float dep=max(0.0,-d)*0.045+0.02;                                   // (the bottom falls away slowly)
       // the bottom's sand seen through the water, less red and green the deeper; the open sea's own blue-green; darker weed and rock patches
       vec3 sand=vec3(0.30,0.24,0.155)*(0.92+0.16*gN(q*0.7)),ab=exp(-dep*vec3(1.9,0.55,0.46));float bed=smoothstep(0.56,0.74,gF(q*0.018+3.0))*smoothstep(-25.0,-70.0,d);
       vec3 w=mix(gDeep,sand*(1.0-0.65*bed),ab)+vec3(0.0,0.010,0.014)*(1.0-ab.r)*exp(-dep*0.30);
       w*=0.90+0.2*gF(q*vec2(0.006,0.013)+gT*0.004);
       // breakers: crests along the shore coming in, foam on them and torn trails behind, the thin sheet on the sand
       vec2 br=gBr(d,q.y,gT);float cr=br.x,on=br.y*gOpen(q.y);
       float lace=gF(q*vec2(1.5,1.1)+vec2(gT*0.10,0.0)),front=smoothstep(0.80,0.97,cr)*(1.0-smoothstep(0.97,1.0,cr)),trail=smoothstep(0.35,0.95,cr);
       gFoam=on*max(front*smoothstep(0.25,0.5,lace+0.22),trail*0.75*smoothstep(0.50,0.66,lace));
       float sw=gSw(q.y,gT),edge=d-sw+0.7*(gN(q*1.7)-0.5);
       gFoam=max(gFoam,smoothstep(-2.4,-0.05,edge)*smoothstep(0.42,0.60,gF(q*2.3+vec2(gT*0.12,0.0))+0.30*smoothstep(-0.7,-0.05,edge)));
       gFoam=max(gFoam,gRo*0.8*smoothstep(0.72,0.82,gF(q*vec2(0.21,0.10)-gT*0.25))*smoothstep(-20.0,-80.0,d));      // (white caps in a storm)
       gFoam*=mix(0.55,1.0,fine);
       diffuseColor.rgb=mix(w*mix(0.35,1.0,gDay),vec3(0.86,0.88,0.88)*mix(0.45,1.0,gDay),gFoam);
       diffuseColor.a=(1.0-smoothstep(-0.12,0.10,edge))*mix(0.35,1.0,smoothstep(0.6,-3.5,d));diffuseColor.a=max(diffuseColor.a,gFoam*(1.0-smoothstep(-0.1,0.12,edge)));if(diffuseColor.a<0.01)discard;}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(mix(mix(0.30,0.07,gDay),0.24,gFar),0.85,gFoam)+0.12*gRo;')
      .replace('#include <normal_fragment_maps>',`{vec2 q=vSw.xz;float shal=smoothstep(-0.5,-14.0,vSd);
       // (four sets of ripples crossing each other, the small ones fading with distance; a long swell under them)
       vec2 q1=mat2(0.94,0.34,-0.34,0.94)*q,q2=mat2(0.90,-0.44,0.44,0.90)*q;
       vec2 n=(texture2D(normalMap,q1*0.31+vec2(gT*0.055,gT*0.021)).xy-0.5)*0.46+(texture2D(normalMap,q2*0.127+vec2(-gT*0.017,gT*0.026)).xy-0.5)*0.62
        +(texture2D(normalMap,q1*0.037-vec2(gT*0.0085,gT*0.0032)).xy-0.5)*0.9+(texture2D(normalMap,q2*0.0093-vec2(gT*0.0021,gT*0.0017)).xy-0.5)*0.6;
       n*=(0.85+0.9*gRo)*(0.30+0.70*shal);{vec2 b=gBr(vSd,q.y,gT);b.y*=gOpen(q.y);n.x-=0.30*b.y*smoothstep(0.35,0.85,b.x)*(1.0-smoothstep(0.86,0.90,b.x));n.x+=0.9*b.y*smoothstep(0.88,0.92,b.x)*(1.0-smoothstep(0.96,1.0,b.x));}
       vec3 V=normalize(cameraPosition-vSw);      // (far off one sees the waves' near faces: they lean to the eye, and mirror the sky higher up)
       vec3 N=normalize(vec3(n.x,1.0,n.y)+vec3(V.x,0.0,V.z)*0.16*gFar),R=reflect(-V,N);{float y=sqrt(R.y*R.y+0.010);R.y=mix(R.y,y,smoothstep(0.35,0.05,R.y));N=normalize(normalize(R)+V);}      // (a wave's back would mirror what is under the sea: it mirrors the sky low down)
       totalEmissiveRadiance+=gCity(vSw,max(0.0,-vSd),V,normalize(mix(vec3(0.0,1.0,0.0),N,0.45)),gDay)*(1.0-gFoam);
       normal=normalize((viewMatrix*vec4(N,0.0)).xyz);}`);};
  m.customProgramCacheKey=()=>'gfxSea';return m;};
// ---- the beach's photographed materials (city/beach/make_tex.py), one array of layers: the colour over its own mean, the normal and the hollows
G.mats=()=>{if(G.T.mD)return;const mob='ontouchstart' in window||!!(window.matchMedia&&matchMedia('(pointer:coarse)').matches),N=13,S=mob?512:1024;G.mob=mob;
  for(const [k,f,v] of [['mD','mat_d',[127,127,127]],['mN','mat_n',[128,128,128]]]){const t=G.T[k]=new THREE.DataTexture2DArray(new Uint8Array([...v,255]),1,1,1);t.format=THREE.RGBAFormat;t.type=THREE.UnsignedByteType;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=t.magFilter=THREE.LinearFilter;t.needsUpdate=true;
    const im=new Image();im.onload=()=>{const c=document.createElement('canvas');c.width=c.height=S;const x=c.getContext('2d',{willReadFrequently:true}),d=new Uint8Array(S*S*4*N),h=im.height/N;for(let i=0;i<N;i++){x.drawImage(im,0,i*h,im.width,h,0,0,S,S);d.set(x.getImageData(0,0,S,S).data,i*S*S*4);}
      t.dispose();t.image={data:d,width:S,height:S,depth:N};t.minFilter=THREE.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=+(/[?&]an=(\d+)/.exec(location.search)||[0,mob?4:12])[1];t.onUpdate=()=>{if(t.image.width===S){t.image.data=null;t.onUpdate=null;}};t.needsUpdate=true;c.width=c.height=1;};im.src='assets/beach/'+f+(mob?'_s':'')+'.jpg';}};
G.matU=s=>{G.mats();s.uniforms.mD={value:G.T.mD};s.uniforms.mN={value:G.T.mN};};
G.MAT=`precision highp sampler2DArray;uniform sampler2DArray mD;uniform sampler2DArray mN;
// (a place's colour over the mean; the normal's slopes and the hollows, 0 to 1. u in pictures, with its own derivatives: the layers meet without seams)
vec3 mC(float l,vec2 u,vec2 a,vec2 b){vec3 c=textureGrad(mD,vec3(u,l),a,b).rgb;return pow(c,vec3(2.2))*4.67;}
vec3 mH(float l,vec2 u,vec2 a,vec2 b){vec3 c=textureGrad(mN,vec3(u,l),a,b).rgb;return vec3((c.xy-0.502)*2.0,c.z);}
vec3 mU(vec3 v){return v*inversesqrt(max(dot(v,v),1e-24));}
float gH1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float mL(float l,vec2 u,vec2 a,vec2 b){return dot(mC(l,u,a,b),vec3(0.333));}
// (a solid thing: the picture laid on along the side its face looks to. g: the face's normal, both in the same space; gives the colour, bends n)
vec3 mB(float l,vec3 p,vec3 g,float m,float k,inout vec3 n){vec3 a=abs(g);bool f=a.y>max(a.x,a.z),e=a.x>a.z;vec3 pa=dFdx(p),pb=dFdy(p);
#define MP(v) (f?v.xz:e?vec2(v.z,-v.y):vec2(v.x,-v.y))
  vec3 X=f?vec3(1.0,0.0,0.0):e?vec3(0.0,0.0,1.0):vec3(1.0,0.0,0.0),Y=f?vec3(0.0,0.0,-1.0):vec3(0.0,1.0,0.0);
  vec2 q=MP(p)/m,gx=MP(pa)/m,gy=MP(pb)/m;vec3 h=mH(l,q,gx,gy);n=mU(n+k*(X*h.x+Y*h.y));return mC(l,q,gx,gy)*mix(1.0,0.55+0.9*h.z,0.6*min(k,1.0));}
`;
// ---- the beach: trodden sand (Poly Haven's aerial_beach_01, two sizes against repetition), its grains near by, darker and shining where
// the waves have wet it
G.sand=(m,wet)=>{m.extensions={derivatives:true};G.mats();if(G.mob)m.defines=Object.assign(m.defines||{},{SLIM:''});m.onBeforeCompile=s=>{Object.assign(s.uniforms,{gT:G.U.t,gWet:wet,gDay:G.U.day});G.matU(s);
    s.vertexShader='attribute float sd;varying float vSd;varying vec3 vSw;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvSd=sd;vSw=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying float vSd;varying vec3 vSw;uniform float gT;uniform float gWet;uniform float gDay;float gW=0.0;vec3 gH=vec3(0.0);\n'+G.MAT+NOISE+CITYL+SWASH+s.fragmentShader
      .replace('#include <map_fragment>',`{vec2 q=vSw.xz,r=vec2(q.x*0.83-q.y*0.56,q.x*0.56+q.y*0.83),dx=dFdx(q),dy=dFdy(q),rx=dFdx(r),ry=dFdy(r);float px=length(dx)+length(dy),big=gF(q*0.05);
       // (trodden all over: footprints of two pictures and two sizes, more of the one here and of the other there; smoother where few walk)
       float wh=smoothstep(0.35,0.65,gF(q*0.11+5.0)),tr=mix(0.45,1.0,smoothstep(0.30,0.62,gF(q*0.035+11.0)));
       float sw=gSw(q.y,gT);gW=max(1.0-smoothstep(3.2,4.8,vSd+0.8*(gN(q*0.6)-0.5)),gWet*0.85);float dry=smoothstep(4.0,8.5,vSd+1.5*(gN(q*0.4)-0.5));
       vec3 a=mH(8.0,q/2.9,dx/2.9,dy/2.9),c=mH(9.0,r/8.7+0.31,rx/8.7,ry/8.7);
       #ifdef SLIM
       vec3 h=a;
       #else
       vec3 b=mH(9.0,r/3.3,rx/3.3,ry/3.3),h=mix(a*vec3(0.9,0.9,1.0),b,wh);
       #endif
       h.xy=h.xy*0.85+c.xy*0.75;h.z=h.z*0.62+c.z*0.38;gH=vec3(h.xy*tr*mix(0.16,1.25,dry)*(1.0-0.6*gW),h.z);
       vec3 al=mC(8.0,q/2.9,dx/2.9,dy/2.9);
       #ifndef SLIM
       al=mix(al,mC(9.0,r/3.3,rx/3.3,ry/3.3),wh);
       #endif
       diffuseColor.rgb*=mix(vec3(1.0),al,0.85)*(1.0+1.1*tr*dry*(h.z-0.5))*mix(vec3(0.90,0.87,0.83),vec3(1.06,1.05,1.03),big);
       #ifndef SLIM
       {float gr=gN(q*210.0),nr=1.0-smoothstep(0.002,0.010,px);diffuseColor.rgb*=1.0+0.30*(gr-0.5)*nr;       // (its grains, and bits of shell, twig and weed)
        vec2 c0=floor(q*9.0),f=fract(q*9.0)-0.5;float k=gH1(c0);vec2 o=vec2(gH1(c0+7.0),gH1(c0+13.0))-0.5;float dt=length((f-o*0.7)*vec2(1.0+2.0*gH1(c0+3.0),1.0)),s0=step(0.955,k)*(1.0-smoothstep(0.05,0.10,dt))*(1.0-smoothstep(0.02,0.08,px));
        diffuseColor.rgb=mix(diffuseColor.rgb,k>0.985?vec3(0.62,0.58,0.52):vec3(0.075,0.058,0.04),0.8*s0);}
       // (a tractor cleans the sand at dawn: its pairs of wheel tracks along the shore, half trodden over)
       {float tx=vSd-15.0-6.0*(gF(vec2(q.y*0.012,1.0))-0.5)*2.0,w=min(abs(tx-0.9),abs(tx+0.9)),in_=1.0-smoothstep(0.20,0.30,w),bar=0.5+0.5*sin((q.y+abs(w)*1.2)*26.0),on=in_*smoothstep(0.42,0.58,gF(q*0.21+3.0))*(1.0-smoothstep(0.03,0.12,px));gH.y+=on*0.5*cos((q.y+abs(w)*1.2)*26.0);diffuseColor.rgb*=1.0-on*0.16*(1.0-bar);}
       #endif
       diffuseColor.rgb*=1.0-0.20*smoothstep(0.60,0.72,gF(q*vec2(0.5,0.16)+9.0))*smoothstep(9.0,3.0,vSd);      // (the weed and shells left at the high mark)
       diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.10,0.085,0.055),0.72*(1.0-smoothstep(0.0,0.45,abs(vSd-5.2-1.3*gN(vec2(q.y*0.11,3.0)))))*smoothstep(0.52,0.70,gF(q*3.7)));
       diffuseColor.rgb*=mix(vec3(1.0),vec3(0.50,0.46,0.42),gW);}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(0.96,mix(0.55,0.16,1.0-smoothstep(1.0,3.4,vSd)),gW);')
      .replace('#include <normal_fragment_maps>',`{vec3 e=mat3(viewMatrix)*vec3(1.0,0.0,0.0),u=mat3(viewMatrix)*vec3(0.0,0.0,-1.0),N=normalize(normal+e*gH.x+u*gH.y);if(gW>0.2&&vSd<5.0)totalEmissiveRadiance+=0.35*gW*gCity(vSw,0.0,normalize(cameraPosition-vSw),normalize(vec3(gH.x*0.3,1.0,-gH.y*0.3)),gDay);normal=N;}`);};
  m.customProgramCacheKey=()=>'gfxSand2';return m;};
// ---- the kerb: stones a metre long (u: metres along, over 2), each its own shade, dark joints, chipped and blackened by tyres
G.kerb=m=>{m.onBeforeCompile=s=>{s.vertexShader='varying vec3 vSw;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvSw=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying vec3 vSw;\n'+NOISE+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
      {float a=vUv.x*2.0,px=fwidth(a),k=floor(a),j=min(fract(a),1.0-fract(a)),near=1.0-smoothstep(0.02,0.12,px);
       diffuseColor.rgb*=(0.84+0.24*fract(sin(k*78.233+floor(vSw.x*0.01)*3.7)*43758.5))*(1.0-0.6*near*(1.0-smoothstep(0.004,0.010+px,j)));
       diffuseColor.rgb*=0.80+0.24*gF(vSw.xz*vec2(2.7,2.7)+vSw.y*9.0);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.055,0.053,0.05),0.45*smoothstep(0.58,0.80,gN(vSw.xz*vec2(0.9,0.9)+k*0.13))*smoothstep(0.02,0.10,vSw.y));}`);};
  m.extensions={derivatives:true};m.customProgramCacheKey=()=>'gfxKerb';return m;};
// ---- the roofs from afar: a solar water heater (its black panel to the south, the white tank behind it) and a plain box, which is a stair house, a
// condenser, a tank or a mast by its size. Colours in the points
G.roofGear=()=>{const mk=()=>({P:[],C:[],I:[]}),quad=(g,a,b,c,d,k)=>{const i=g.P.length/3;for(const p of [a,b,c,d]){g.P.push(...p);g.C.push(...k);}g.I.push(i,i+1,i+2,i,i+2,i+3);},
    out=g=>{const q=new THREE.BufferGeometry();q.setAttribute('position',new THREE.Float32BufferAttribute(g.P,3));q.setAttribute('color',new THREE.Float32BufferAttribute(g.C,3));q.setIndex(g.I);q.computeVertexNormals();return q;};
  const h=mk(),W=[0.74,0.74,0.72],K=[0.012,0.018,0.035],S=[0.33,0.33,0.33];quad(h,[-1,0.15,1.35],[1,0.15,1.35],[1,1.0,0.2],[-1,1.0,0.2],K);quad(h,[1,0.12,1.35],[-1,0.12,1.35],[-1,0.97,0.2],[1,0.97,0.2],S);
  for(let i=0;i<7;i++){const a=i/7*6.2832,b=(i+1)/7*6.2832,p=q=>[1.32+Math.sin(q)*0.29,-0.12+Math.cos(q)*0.29],[y0,z0]=p(a),[y1,z1]=p(b);quad(h,[-0.78,y0,z0],[0.78,y0,z0],[0.78,y1,z1],[-0.78,y1,z1],W);for(const s of [-1,1]){const j=h.P.length/3;for(const q of [[s*0.78,1.32,-0.12],[s*0.78,y0,z0],[s*0.78,y1,z1]]){h.P.push(...q);h.C.push(...W);}h.I.push(...(s>0?[j,j+1,j+2]:[j,j+2,j+1]));}}
  for(const x of [-0.7,0.66])quad(h,[x,0,-0.12],[x+0.04,0,-0.12],[x+0.04,1.05,-0.12],[x,1.05,-0.12],S);
  const b=mk(),o=[1,1,1],q=[[-.5,-.5],[.5,-.5],[.5,.5],[-.5,.5]];quad(b,[-.5,1,.5],[.5,1,.5],[.5,1,-.5],[-.5,1,-.5],o);for(let i=0;i<4;i++){const c=q[i],d=q[(i+1)%4];quad(b,[d[0],0,d[1]],[c[0],0,c[1]],[c[0],1,c[1]],[d[0],1,d[1]],o);}
  return [out(h),out(b)];};
// ---- the marina's boats, about 300 triangles each, colours in the points: a sailing boat with its sails down (kind 0 white, 1 a navy hull), and a
// motor cruiser (2). The bow towards +z, the water at y 0
G.boat=kind=>{const P=[],C=[],I=[],v=(x,y,z,c)=>{P.push(x,y,z);C.push(...c);return P.length/3-1;},quad=(a,b,c,d,k)=>{const o=[a,b,c,d].map(p=>v(p[0],p[1],p[2],k));I.push(o[0],o[1],o[2],o[0],o[2],o[3]);},
    box=(x0,x1,y0,y1,z0,z1,k,t=0)=>{const a=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]],b=[[x0+t,y1,z0+t],[x1-t,y1,z0+t],[x1-t,y1,z1-t],[x0+t,y1,z1-t]];quad(b[3],b[2],b[1],b[0],k);for(let i=0;i<4;i++){const j=(i+1)%4;quad(a[j],a[i],b[i],b[j],k);}},
    tube=(a,b,r,k,n=5)=>{const d=new THREE.Vector3(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize(),u=new THREE.Vector3(Math.abs(d.y)>0.9?1:0,Math.abs(d.y)>0.9?0:1,0).cross(d).normalize(),w=d.clone().cross(u);
      for(let i=0;i<n;i++){const q=[i,i+1].map(j=>{const s=Math.sin(j/n*6.2832)*r,c=Math.cos(j/n*6.2832)*r;return [u.x*c+w.x*s,u.y*c+w.y*s,u.z*c+w.z*s];}),at=(p,o)=>[p[0]+o[0],p[1]+o[1],p[2]+o[2]];quad(at(a,q[0]),at(a,q[1]),at(b,q[1]),at(b,q[0]),k);}};
  const W=[0.80,0.80,0.78],navy=[0.02,0.035,0.09],teak=[0.34,0.21,0.11],glass=[0.015,0.02,0.028],alu=[0.45,0.46,0.47],cover=kind===1?[0.03,0.10,0.24]:[0.42,0.40,0.35],m=kind===2;
  const L=m?10.4:11.2,B=m?1.75:1.65,n=12,ring=i=>{const t=i/n,z=(t-0.46)*L,w=B*Math.pow(Math.sin(Math.PI*Math.min(1,0.30+0.70*t)),m?0.55:0.75)*(t<1?1:0),h=(m?1.05:0.95)+(m?0.55:0.32)*t*t,k=w*0.86;
      return [[-k*0.35,-0.45,z],[-k,-0.05,z],[-k*1.03,0.16,z],[-w,h,z],[w,h,z],[k*1.03,0.16,z],[k,-0.05,z],[k*0.35,-0.45,z]];};
  let a=ring(0);quad(a[3],a[4],a[5],a[2],kind===1?navy:W);quad(a[2],a[5],a[6],a[1],navy);
  for(let i=1;i<=n;i++){const b=ring(i),H=kind===1?navy:W;for(let j=0;j<7;j++)quad(a[j+1],a[j],b[j],b[j+1],j===3?(m?W:i<5?teak:W):j===2||j===4?H:navy);a=b;}
  const z0=-0.46*L;
  if(m){box(-1.25,1.25,1.0,1.9,z0+2.6,z0+7.4,W,0.10);box(-1.27,1.27,1.32,1.72,z0+3.0,z0+7.2,glass,0.06);box(-1.05,1.05,1.9,2.45,z0+3.1,z0+5.6,W,0.12);box(-1.15,1.15,3.35,3.43,z0+2.6,z0+5.4,W);
    for(const x of [-1,1])for(const z of [z0+2.8,z0+5.0])tube([x*1.0,1.9,z],[x*1.0,3.36,z],0.03,alu,4);box(-0.9,0.9,1.0,1.42,z0+0.5,z0+1.2,cover);tube([-1.3,1.75,z0+7.6],[0,2.05,z0+10.2],0.02,alu,3);tube([1.3,1.75,z0+7.6],[0,2.05,z0+10.2],0.02,alu,3);}
  else{box(-0.95,0.95,0.98,1.46,z0+3.4,z0+7.4,W,0.16);box(-0.90,0.90,1.10,1.34,z0+3.7,z0+7.1,glass,0.06);const mz=z0+6.4,top=13.6;tube([0,1.2,mz],[0,top,mz],0.075,alu);tube([0,2.25,mz],[0,2.15,z0+2.0],0.06,alu,4);tube([0,2.42,mz-0.1],[0,2.32,z0+2.1],0.17,cover,6);
    for(const y of [5.6,9.6])tube([-0.85,y,mz],[0.85,y,mz],0.025,alu,3);const wire=(p,q)=>tube(p,q,0.012,alu,3);wire([0,top,mz],[0,1.3,z0+L*0.985]);wire([0,top,mz],[0,1.0,z0+0.1]);for(const x of [-1,1]){wire([0,top,mz],[x*0.85,9.6,mz]);wire([x*0.85,9.6,mz],[x*1.5,1.1,mz]);}
    tube([0,1.5,z0+L*0.97],[0,top*0.93,mz+0.35],0.05,cover,4);box(-0.5,0.5,1.0,1.75,z0+2.6,z0+3.3,cover,0.05);}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(C,3));g.setIndex(I);g.computeVertexNormals();return g;};
// ---- the wet street's mirror (in the picture's last pass, a computer only): from every pixel of flat ground a ray is sent up off it and followed
// over the picture by its depth; what it meets is what the street shows, clear in a puddle and drawn out downwards on wet asphalt
G.WET=`float wetH(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float wetN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.0-2.0*f);return mix(mix(wetH(i),wetH(i+vec2(1.0,0.0)),f.x),mix(wetH(i+vec2(0.0,1.0)),wetH(i+vec2(1.0,1.0)),f.x),f.y);}
  float gfxPud(vec2 p,float w,float k){float n=0.42*wetN(p*0.21+3.1)+0.33*wetN(p*0.62+7.7)+0.17*wetN(p*1.7+1.3)+0.08*wetN(p*4.3);float t=mix(0.86,0.60,w)+k;return smoothstep(t,t+0.055,n)*smoothstep(0.2,0.55,w);}
`;
G.SSR=G.WET+`uniform float wetK,wetX;uniform mat4 camW,projM;
  vec3 wetMirror(vec3 c,vec2 uv,vec3 P,float d){vec3 W=(camW*vec4(P,1.0)).xyz;if(W.y>0.6||W.x<wetX||d>260.0)return c;
    vec3 a=vpos(uv+vec2(2.0/res.x,0.0))-P,b=vpos(uv+vec2(0.0,2.0/res.y))-P,N=normalize(cross(a,b)),U=normalize((vec4(0.0,1.0,0.0,0.0)*camW).xyz);
    if(abs(dot(N,U))<mix(0.97,0.8,smoothstep(20.0,120.0,d)))return c;
    float pud=gfxPud(W.xz,wetK,0.0),lawn=smoothstep(1.06,1.22,c.g/max(max(c.r,c.b),0.02));
    vec2 q=(vec2(wetN(W.xz*3.0),wetN(W.xz*3.0+19.0))-0.5)*mix(0.05,0.004,pud);vec3 R=reflect(P/d,normalize(U+(vec4(q.x,0.0,q.y,0.0)*camW).xyz));
    float co=clamp(dot(R,U),0.0,1.0),k=(0.03+0.97*pow(1.0-co,5.0))*mix(0.42,0.92,pud)*wetK*(1.0-lawn)*(1.0-smoothstep(160.0,260.0,d));if(k<0.01)return c;
    float t=0.25+d*0.004,st=t,hit=0.0;t*=0.6+0.8*hh(uv*res);vec2 h=vec2(-1.0);
    for(int i=0;i<30;i++){vec3 S=P+R*t;if(S.z>-0.2)break;vec4 v=projM*vec4(S,1.0);vec2 u=v.xy/v.w*0.5+0.5;if(u.x<0.0||u.x>1.0||u.y>1.0)break;
      float z=lz(u),e=-S.z-z;if(e>0.02*t&&e<st*1.6+0.5){h=u;hit=1.0;break;}st*=1.21;t+=st;}
    if(hit<0.5){if(R.z>-0.02)return c;vec4 v=projM*vec4(R,0.0);h=v.xy/v.w*0.5+0.5;}
    float ed=smoothstep(0.0,0.06,h.x)*smoothstep(0.0,0.06,1.0-h.x)*smoothstep(0.0,0.10,1.0-h.y);if(ed<=0.0||h.y<0.0)return c;
    vec3 m=vec3(0.0);float s=mix(0.035,0.0015,pud);for(int i=-2;i<=2;i++)m+=texture2D(tex,vec2(h.x,clamp(h.y+(float(i)+hh(uv*res+3.0)-0.5)*s*0.5,0.0,0.999))).rgb;
    return mix(c,m*0.2,k*ed);}`;
return G;})();
