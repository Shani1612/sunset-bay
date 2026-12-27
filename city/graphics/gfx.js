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
const BREAK=`vec2 gBr(float d,float z,float t){float wob=gF(vec2(z*0.022,t*0.018))*13.0,ph=((d+wob)*0.30-t*0.62)/6.2831853,b=floor(ph);
  return vec2(ph-b,smoothstep(0.34,0.58,gN(vec2(z*0.035+b*17.3,b*3.1)))*smoothstep(-52.0,-26.0,d)*smoothstep(0.0,-7.0,d));}
`;
G.U.rough={value:0};G.U.day={value:1};G.U.deep={value:new THREE.Color(0.005,0.026,0.054)};
G.sea=m=>{m.extensions={derivatives:true};m.defines=Object.assign(m.defines||{},{FOG_ALL:''});
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,{gT:G.U.t,gRo:G.U.rough,gDay:G.U.day,gDeep:G.U.deep});
    s.vertexShader='attribute float sd;varying float vSd;varying vec3 vSw;uniform float gT;uniform float gRo;\n'+NOISE+BREAK+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
      {vec2 b=gBr(sd,position.z,gT);transformed.y+=(0.42+0.35*gRo)*b.y*smoothstep(0.35,0.90,b.x)*(1.0-smoothstep(0.90,1.0,b.x));}`)
      .replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvSd=sd;vSw=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying float vSd;varying vec3 vSw;uniform float gT;uniform float gRo;uniform float gDay;uniform vec3 gDeep;float gFoam=0.0;float gFar=0.0;\n'+NOISE+SWASH+BREAK+s.fragmentShader
      .replace('#include <color_fragment>',`
      {vec2 q=vSw.xz;float d=vSd,px=length(fwidth(q)),fine=1.0-smoothstep(0.12,0.9,px);gFar=smoothstep(60.0,900.0,length(vViewPosition));
       float dep=max(0.0,-d)*0.045+0.02;                                   // (the bottom falls away slowly)
       // the bottom's sand seen through the water, less red and green the deeper; the open sea's own blue-green; darker weed and rock patches
       vec3 sand=vec3(0.30,0.24,0.155)*(0.92+0.16*gN(q*0.7)),ab=exp(-dep*vec3(0.95,0.20,0.17)*1.5);float bed=smoothstep(0.56,0.74,gF(q*0.018+3.0))*smoothstep(-25.0,-70.0,d);
       vec3 w=mix(gDeep,sand*(1.0-0.65*bed),ab)+vec3(0.0,0.019,0.022)*(1.0-ab.r)*exp(-dep*0.30);
       w*=0.90+0.2*gF(q*vec2(0.006,0.013)+gT*0.004);
       // breakers: crests along the shore coming in, foam on them and torn trails behind, the thin sheet on the sand
       vec2 br=gBr(d,q.y,gT);float cr=br.x,on=br.y;
       float lace=gF(q*vec2(1.5,1.1)+vec2(gT*0.10,0.0)),front=smoothstep(0.80,0.97,cr)*(1.0-smoothstep(0.97,1.0,cr)),trail=smoothstep(0.35,0.95,cr);
       gFoam=on*max(front*smoothstep(0.25,0.5,lace+0.22),trail*0.75*smoothstep(0.50,0.66,lace));
       float sw=gSw(q.y,gT),edge=d-sw+0.7*(gN(q*1.7)-0.5);
       gFoam=max(gFoam,smoothstep(-2.4,-0.05,edge)*smoothstep(0.42,0.60,gF(q*2.3+vec2(gT*0.12,0.0))+0.30*smoothstep(-0.7,-0.05,edge)));
       gFoam=max(gFoam,gRo*0.8*smoothstep(0.72,0.82,gF(q*vec2(0.21,0.10)-gT*0.25))*smoothstep(-20.0,-80.0,d));      // (white caps in a storm)
       gFoam*=mix(0.55,1.0,fine);
       diffuseColor.rgb=mix(w*mix(0.35,1.0,gDay),vec3(0.86,0.88,0.88)*mix(0.45,1.0,gDay),gFoam);
       diffuseColor.a=(1.0-smoothstep(-0.12,0.10,edge))*mix(0.35,1.0,smoothstep(0.6,-3.5,d));diffuseColor.a=max(diffuseColor.a,gFoam*(1.0-smoothstep(-0.1,0.12,edge)));if(diffuseColor.a<0.01)discard;}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(mix(0.07,0.24,gFar),0.85,gFoam)+0.12*gRo;')
      .replace('#include <normal_fragment_maps>',`{vec2 q=vSw.xz;float shal=smoothstep(-0.5,-14.0,vSd);
       // (four sets of ripples crossing each other, the small ones fading with distance; a long swell under them)
       vec2 q1=mat2(0.94,0.34,-0.34,0.94)*q,q2=mat2(0.90,-0.44,0.44,0.90)*q;
       vec2 n=(texture2D(normalMap,q1*0.31+vec2(gT*0.055,gT*0.021)).xy-0.5)*0.75+(texture2D(normalMap,q2*0.127+vec2(-gT*0.017,gT*0.026)).xy-0.5)*0.9
        +(texture2D(normalMap,q1*0.037-vec2(gT*0.0085,gT*0.0032)).xy-0.5)*0.9+(texture2D(normalMap,q2*0.0093-vec2(gT*0.0021,gT*0.0017)).xy-0.5)*0.6;
       n*=(0.85+0.9*gRo)*(0.45+0.55*shal);{vec2 b=gBr(vSd,q.y,gT);n.x-=0.30*b.y*smoothstep(0.35,0.85,b.x)*(1.0-smoothstep(0.86,0.90,b.x));n.x+=0.9*b.y*smoothstep(0.88,0.92,b.x)*(1.0-smoothstep(0.96,1.0,b.x));}
       vec3 V=normalize(cameraPosition-vSw);      // (far off one sees the waves' near faces: they lean to the eye, and mirror the sky higher up)
       vec3 N=normalize(vec3(n.x,1.0,n.y)+vec3(V.x,0.0,V.z)*0.16*gFar),R=reflect(-V,N);if(R.y<0.04){R.y=0.05+1.1*(0.04-R.y);N=normalize(normalize(R)+V);}      // (a wave's back would mirror what is under the sea: it mirrors the sky low down)
       normal=normalize((viewMatrix*vec4(N,0.0)).xyz);}`);};
  m.customProgramCacheKey=()=>'gfxSea';return m;};
// ---- the beach: trodden sand (Poly Haven's aerial_beach_01, two sizes against repetition), its grains near by, darker and shining where
// the waves have wet it
G.sand=(m,wet)=>{m.onBeforeCompile=s=>{Object.assign(s.uniforms,{gT:G.U.t,gSv:{value:G.T.sandV},gSn:{value:G.T.sandN},gWet:wet});
    s.vertexShader='attribute float sd;varying float vSd;varying vec3 vSw;\n'+s.vertexShader.replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvSd=sd;vSw=(modelMatrix*vec4(transformed,1.0)).xyz;');
    s.fragmentShader='varying float vSd;varying vec3 vSw;uniform float gT;uniform float gWet;uniform sampler2D gSv;uniform sampler2D gSn;float gW=0.0;\n'+NOISE+SWASH+s.fragmentShader
      .replace('#include <map_fragment>',`{vec2 q=vSw.xz;float px=length(fwidth(q)),v=texture2D(gSv,q/7.0).r*0.62+texture2D(gSv,q.yx/23.0+0.31).r*0.38,gr=mix(gN(q*170.0),0.5,smoothstep(0.003,0.012,px)),big=gF(q*0.05);
       diffuseColor.rgb*=(0.72+0.56*v)*(0.93+0.14*gr)*mix(vec3(0.93,0.90,0.86),vec3(1.05,1.04,1.02),big);
       diffuseColor.rgb*=1.0-0.20*smoothstep(0.60,0.72,gF(q*vec2(0.5,0.16)+9.0))*smoothstep(9.0,3.0,vSd);      // (the weed and shells left at the high mark)
       diffuseColor.rgb=mix(diffuseColor.rgb,vec3(0.13,0.12,0.09),0.5*(1.0-smoothstep(0.0,0.35,abs(vSd-5.2-1.3*gN(vec2(q.y*0.11,3.0)))))*smoothstep(0.62,0.78,gN(q*5.0)));
       float sw=gSw(q.y,gT);gW=max(1.0-smoothstep(3.2,4.8,vSd+0.8*(gN(q*0.6)-0.5)),gWet*0.85);diffuseColor.rgb*=mix(vec3(1.0),vec3(0.50,0.46,0.42),gW);}`)
      .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(0.96,mix(0.55,0.16,1.0-smoothstep(1.0,3.4,vSd)),gW);')
      .replace('#include <normal_fragment_maps>',`{vec2 q=vSw.xz;vec2 n=(texture2D(gSn,q/7.0).xy-0.5)*1.5+(texture2D(gSn,q.yx/2.3+0.4).xy-0.5)*0.9;n*=1.0-0.8*gW;vec3 N=normalize(vec3(n.x,1.0,-n.y));normal=normalize((viewMatrix*vec4(N,0.0)).xyz);}`);};
  m.customProgramCacheKey=()=>'gfxSand';return m;};
return G;})();
