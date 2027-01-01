// =====================================================================================================
// the new people (people/blender/scripts), only with ?people=new or ?studio=people until they have passed every check.
// The same joined mesh and draw call as before (ppMerge, ppMat in index.html); here: who they are, their skin's shader,
// what moves on a living face, and the studio. Loaded before the game: everything it needs of it is passed in.
// =====================================================================================================
window.PP2=(()=>{
  const q=new URLSearchParams(location.search),studio=q.get('studio')==='people';if(q.get('people')!=='new'&&!studio)return null;
  const P={studio,dir:'assets/people2/',list:'assets/people2/npcs.json',tex:'pq_',NY:{M:1.75,F:1.644}};      // (NY: the middle of the face, for the far people's painted faces)
  const H=n=>{let t=(n*2654435761)>>>0;return ()=>{t=t+0x6D2B79F5|0;let a=Math.imul(t^t>>>15,1|t);a=a+Math.imul(a^a>>>7,61|a)^a;return ((a^a>>>14)>>>0)/4294967296;};};
  // who walks about: thirty of each, each seed its own face, build, age, hair and clothes
  P.TEN={F:[],M:[]};for(let i=0;i<30;i++){P.TEN.F.push(1009+i*37);P.TEN.M.push(2003+i*41);}
  const DYE={
    top:['#f1efe9','#f1efe9','#e4ded0','#1b1c20','#1b1c20','#22304a','#5f7f72','#9c3a2c','#c58f35','#3f6c93','#6f7d48','#b86a54','#51466b','#8fb0c4','#284f3e','#c2ad8c','#6c2433','#a7a9ab','#54585e'],
    shirt:['#eef0f1','#eef0f1','#c9d8e6','#a9bfd4','#e2d4c0','#d9c4c0','#2a3446','#5f6f5a','#b9a27c'],
    jacket:['#2a2d33','#39435a','#4b513d','#6a5440','#1c1d20','#7a7f86'],
    dress:['#22242a','#a5483a','#d8cbb2','#3f5f80','#5f7350','#c08d3c','#74384f','#e5dfd2','#7f97ad'],
    denim:['#3a5480','#2d4064','#22304a','#6c89b0','#1e2026','#4a4e56','#8ea6c0'],
    cloth:['#a8916d','#8a775a','#454c3c','#272b33','#63666a','#cbbfa8','#35435a','#6b4f3a'],
    sneak:['#f0efea','#f0efea','#dcdad3','#2b2d32','#6f819a','#a89890','#b9564a'],leather:['#4c3020','#241b18','#161617','#7a4c30','#9a7c5c'],sandal:['#46301f','#1b1a1a','#7f5c3a','#ab927a'],
    swim:['#1d2430','#b8322c','#1f6f8c','#d9a12f','#2f5d46','#6b3a6e','#c9563c','#2b4a86'],hat:['#23252b','#dcd6c8','#34445e','#8e3a33','#5f6a4f'],bag:['#3b4048','#6e583e','#47513f','#23252b','#7e3932','#a78c60']};
  // (linear: how strands of each colour look, people/blender/scripts/look.py)
  const HC={black:[.020,.015,.013],dark:[.046,.029,.020],brown:[.105,.060,.033],light:[.21,.125,.066],blond:[.42,.28,.145],red:[.24,.080,.030],grey:[.32,.31,.30],white:[.62,.61,.59]};
  const IRIS={dark:[.20,.105,.05],brown:[.42,.22,.10],hazel:[.50,.38,.18],green:[.38,.45,.27],blue:[.36,.50,.62],grey:[.46,.50,.52]};
  const W={M:{top:{tee:24,tee_stripes:6,tank:5,shirt:10,shirts:15,shirts_check:9,sweat:4,jacket:4},bottom:{jeans:34,shorts:34,chinos:24}},
    F:{top:{tee:16,tee_stripes:7,tank:17,crop:9,shirt:7,shirts:9,shirts_floral:6,sweat:3,jacket:2,dress:9,dressl:8,dressl_floral:7},bottom:{jeans:30,leggings:13,shorts:9,dshorts:14,skirt:11,skirtl:13}}};
  // (by age: who wears her hair how)
  const HR={M:{y:{crop:22,volume:18,medium:12,buzz:12,shortcurl:12,afro:5,bun:3,straight:2,curly:3},m:{crop:26,volume:12,buzz:20,medium:6,shortcurl:8,halfbald:14,bald:8},o:{crop:20,halfbald:38,buzz:14,bald:16,volume:8}},
    F:{y:{straight:22,wavy:22,ponytail:16,highpony:12,curly:10,bun:9,braid:8,bob:6,afro:4},m:{straight:16,wavy:20,bob:18,ponytail:14,bun:10,curly:9,medium:6},o:{bob:34,medium:30,volume:20,bun:10}}};
  const BASE=[.80,.64,.54],EM=[1.50,2.10,2.75],EH=[.10,.52,.42];
  P.skinRGB=(mel,bl)=>BASE.map((b,i)=>b*Math.exp(-(mel*EM[i]+bl*(1-.45*mel)*EH[i])));
  const LOOKS={};
  P.look=(L,sex,X)=>{
    const key=sex+L.seed+(L.swim?'s':'')+(L.cold?'c':'')+(L.jog?'j':'');let Q=LOOKS[key];
    if(!Q){
      const who=X.who,r=H(L.seed*2+(sex==='F'?1:0)),pk=a=>a[Math.floor(r()*a.length)],w=o=>{let s=0;for(const k in o)s+=o[k];s*=r();for(const k in o)if((s-=o[k])<0)return k;return Object.keys(o)[0];};
      // (one of the modelled people, a fifth to a third mixed in of another)
      const a=Math.floor(r()*who.length),b=Math.floor(r()*who.length),m=who[a],sh={};sh['p'+a]=1;if(b!==a){const k=.18+.17*r();sh['p'+a]=1-k;sh['p'+b]=k;}
      const age=m.age,old=Math.max(0,Math.min(1,(age-44)/28)),org=m.org,mel=org==='ethio'?.66+.24*r():org==='med'?.20+.24*r():org==='east'?.14+.16*r():org==='asia'?.15+.13*r():.05+.16*r(),bl=.42+.22*r();
      const ag=age<33?'y':age<57?'m':'o';let hair=w(HR[sex][ag]);if(org==='ethio'&&r()<.75)hair=sex==='M'?pk(['buzz','shortcurl','afro']):pk(['afro','curly','bun','braid']);if(!X.parts[hair])hair=null;
      const gr=(age-42)/30,hk=r()<gr?(r()<gr*.6?'white':'grey'):org==='ethio'||org==='asia'?'black':sex==='F'&&r()<.16?pk(['blond','red','light']):mel<.16?pk(['brown','light','dark','blond']):pk(['black','dark','dark','brown']),hc=HC[hk];
      let top=w(W[sex].top),bot=w(W[sex].bottom);if(age>60&&/crop|dshorts|tank|leggings/.test(top+bot)){top=sex==='F'?pk(['shirts','dressl_floral','tee']):'shirts';bot=sex==='F'?pk(['skirtl','jeans']):'chinos';}
      const dress0=/^dress/.test(top);let shoe=/chinos/.test(bot)&&!dress0?(r()<.55?'leather':'sneakers'):dress0||/skirt/.test(bot)?pk(['sandals','sandals','sneakers','flips']):/shorts/.test(bot)?pk(['sneakers','sandals','flips','flips']):r()<.84?'sneakers':'sandals';
      let beard=sex==='M'&&X.parts.beard?(r()<.24?'beard':r()<.05?'tash':null):null,stub=sex==='M'?(beard==='beard'?1:r()<.6?.25+.6*r():.10):0,g=r(),gl=g<.13&&X.parts.glasses?'glasses':g<.32&&X.parts.shades?'shades':g<.40&&age<52&&X.parts.headphones&&/^(buzz|crop|straight|ponytail|halfbald|braid|null)$/.test(hair+'')?'headphones':null;
      let hat=null;const hr=r();if(gl==='headphones');else if(hr<(sex==='M'?.13:.06)&&X.parts.cap&&!/afro|bun|curl|highpony/.test(hair||''))hat='cap';else if(sex==='M'&&hr>.93&&X.parts.kippa&&!/afro|shortcurl|medium/.test(hair||''))hat='kippa';
      const br=r(),bag_=br<.11&&X.parts.backpack?'backpack':br<(sex==='F'?.34:.20)&&X.parts.crossbag?'crossbag':null,wat_=r()<.34&&X.parts.watch&&!L.swim&&!/^(shirt$|sweat|jacket)/.test(top)?'watch':null;
      // (out for a run: a light top, shorts or leggings, trainers, no bag)
      let bag=bag_,wat=wat_;if(L.jog&&!L.swim){top=sex==='M'?(r()<.6?'tee':'tank'):pk(['crop','tank','tee','tank']);bot=sex==='M'||r()<.3?'shorts':'leggings';shoe='sneakers';bag=null;if(hat==='kippa')hat=null;if(!hat&&!gl&&X.parts.headphones&&r()<.35&&/^(buzz|crop|straight|ponytail|halfbald|braid|null)$/.test(hair+''))gl='headphones';}
      if(hat)sh[hat]=1;
      const dress=/^dress/.test(top);const dk=/^(shirt$|shirts$)/.test(top)?'shirt':top==='jacket'?'jacket':dress?'dress':'top',light=/stripes|check|floral/.test(top);
      let C={top:light?pk(['#f1efe9','#f1efe9','#e8e0cc','#d5dee2']):pk(DYE[dk]),bottom:/jeans|dshorts/.test(bot)?pk(DYE.denim):/skirt/.test(bot)?pk(DYE.dress):bot==='leggings'?pk(['#1b1c20','#1b1c20','#2d3346','#45364a']):pk(DYE.cloth),shoes:shoe==='sneakers'?pk(DYE.sneak):shoe==='leather'?pk(DYE.leather):pk(DYE.sandal),bag:pk(DYE.bag),hat:hat==='kippa'?pk(['#17181c','#232c44','#e6e3da']):pk(DYE.hat),headphones:pk(['#17181a','#e9e7e2','#2c3a52','#b9a58c']),watch:pk(['#1b1b1d','#4a2f1e','#7f8083','#26324a']),glasses:gl==='shades'?pk(['#101012','#33200f','#101012']):pk(['#101012','#4d301c','#7c7c80'])};
      if(L.swim){top=sex==='M'?'none':X.parts.onepiece?(r()<.7?'onepiece':pk(['dress','tank'])):pk(['dress','tank','crop']);bot=sex==='M'?'trunks':/dress|onepiece/.test(top)?'none':'dshorts';shoe='none';const c=pk(DYE.swim);C.top=sex==='F'&&top==='onepiece'?c:C.top;if(sex==='M')C.bottom=c;}
      // (some wear the shirt inside the trousers, most of them with a belt)
      let belt=null;const tk=r(),tb=r();C.belt=pk(DYE.leather);if(!L.swim&&!L.jog&&X.parts[top+'_in']&&bot!=='leggings'&&tk<({shirt:.5,shirts:.24,tee:sex==='F'?.3:.16,tank:.35}[top]||0)){top+='_in';if(/jeans|chinos|shorts/.test(bot)&&X.parts.belt&&tb<.8)belt='belt';}
      const isD=/^(dress|onepiece)/.test(top);const lin={};for(const k in C)lin[k]=P.lin(C[k]);const rgb=P.skinRGB(mel,bl),sk='#'+rgb.map(v=>Math.round(255*(v<.0031308?v*12.92:1.055*Math.pow(v,1/2.4)-.055)).toString(16).padStart(2,'0')).join('');
      Q=LOOKS[key]={v2:true,sex,skin:'n',mel,bl,old,age,sh,dye:[L.swim&&sex==='M'?sk:C.top,isD?(L.swim?sk:C.top):C.bottom,shoe==='none'?sk:C.shoes],parts:['body','eyes','lashes',top,isD?'none':bot,shoe,hair,beard,hat,gl,L.swim?null:bag,wat,belt].filter((x,i)=>i<6||x),bald:!hair,lin,hc,
        tone:rgb.map((v,i)=>v/[.46,.26,.18][i]),sk:[mel*255,bl*255,old*255],eye:IRIS[mel>.5?'dark':pk(mel<.2?['brown','green','blue','hazel','grey']:['dark','brown','brown','hazel'])].map(x=>x*1.25),stub,h:Math.max(.9,Math.min(1.09,m.h*(1+(r()-.5)*.05))),
        crowd:sex==='F'?(dress||/skirt/.test(bot)?'_b':/shorts/.test(bot)?'_c':'_a'):/shorts|trunks/.test(bot)?'_b':/chinos/.test(bot)||/shirt/.test(top)?'_c':'_a',g:[null,null],use:0};
    }
    [L.shirt,L.pants,L.shoes]=Q.dye;L.lin=null;return L.pp=Q;
  };
  // ---- the skin: one neutral map a sex, coloured by melanin and blood (people/blender/scripts/skin.py, look.py: the same sums)
  P.SKIN=`if(pk==1.0){vec3 c=texture2DGradEXT(ppSD,vUv,pdx,pdy).rgb,m=texture2DGradEXT(ppSM,vUv,pdx,pdy).rgb,o3=texture2DGradEXT(ppSO,vUv,pdx,pdy).rgb;pn=mix(texture2DGradEXT(ppSN,vUv,pdx,pdy).rgb,o3,vT.b);vec3 hc=vH.rgb*vH.rgb*1.5;
    float me=clamp(vT.r*(0.55+0.9*c.b)+(c.b-0.5)*0.10,0.0,1.3),bl=clamp(vT.g*c.g*2.0,0.0,3.0)*(1.0-0.45*vT.r);
    vec3 a=vec3(0.80,0.64,0.54)*exp(-(me*vec3(1.50,2.10,2.75)+bl*vec3(0.10,0.52,0.42)))*(0.5+c.r);a*=1.0-vT.b*0.10*(c.b*2.0-0.8);
    float k=mix(m.r*vH.a*0.62,smoothstep(0.02,0.40,m.r)*0.80,step(0.98,vH.a));a=mix(a,hc*0.55+a*0.16,k);k=min(m.g*1.9*vT.a,0.97);a=mix(a,hc*0.8+a*0.03,k);ppSc=k;pn.b=mix(pn.b,1.0,k);k=min(m.b*1.15,0.93);a=mix(a,hc*0.75+a*0.03,k);diffuseColor.rgb=a;ppSkin=1.0;}`;
  // the joined material's shader, changed where hair and eyes are drawn: strands' edges by coverage (MSAA), their two highlights along the strand
  P.frag=f=>{const R=(a,b)=>{if(!f.includes(a))throw new Error('people2: '+a.slice(0,40));f=f.replace(a,b);};
    R('if(m.r*(1.0+lv*0.22)<0.46+(pk==2.0?vT.a*0.45:0.0))discard;','float ha=m.r*(1.0+lv*0.20)-(pk==2.0?vT.a*0.35:0.0);ha=clamp((ha-0.38)/max(fwidth(ha),0.08)+0.5,0.0,1.0);if(ha<0.06)discard;diffuseColor.a=ha;ppDp=m.b;');
    R('diffuseColor.rgb=mix(vT.rgb*vT.rgb*0.62,diffuseColor.rgb*0.9,0.7);','diffuseColor.rgb=mix(vT.rgb*vT.rgb*1.5,diffuseColor.rgb*1.5,0.6)+vec3(0.010,0.007,0.005);');
    R('float ppSkin=0.0','vec3 ppT=vec3(0.0,1.0,0.0);float ppDp=1.0;float ppSc=0.0;float ppSkin=0.0');
    R('normal=normalize(S*l','ppT=normalize(T);if(pk==2.0)normal*=faceDirection;normal=normalize(S*l');
    R('if(pk==2.0)material.specularColor*=0.4;','if(pk==2.0)material.specularColor*=0.4;material.specularColor*=1.0-0.9*ppSc;');
    R('#include <lights_fragment_end>',`#include <lights_fragment_end>
    #if NUM_DIR_LIGHTS>0
    if(pk==2.0){vec3 E=reflectedLight.directDiffuse/max(material.diffuseColor,vec3(0.012)),hL=directionalLights[0].direction,hH=normalize(hL+geometry.viewDir);float sh=(ppDp-0.5)*0.22;
      float a=dot(normalize(ppT+normal*(0.05+sh)),hH),b=dot(normalize(ppT-normal*(0.10-sh)),hH),s1=pow(max(0.0,1.0-a*a),60.0),s2=pow(max(0.0,1.0-b*b),9.0);
      reflectedLight.directSpecular=E*(vec3(0.030)*s1+sqrt(material.diffuseColor)*0.16*s2)*ppDp;reflectedLight.indirectSpecular*=0.35;reflectedLight.indirectDiffuse*=0.55+0.55*ppDp;}
    #endif
`);return f;};
  // ---- a living face, on the people near the camera: blinking (every 2 to 6 s), the eyes' small darts, looking at who comes near
  // (within 4 m; a car within 9 m), the jaw while they talk, the chest's breath. p the model, after its clip's pose; o.at the place to look at
  let V=null;const AX=(v,x,y,z)=>v.set(x,y,z);
  // the gait: how fast the planted foot goes back in each clip (measured, for a body of scale 1), so that it does not slide; the slow take
  // shorter steps, the old shorter and quicker ones; and each one's own carriage, the old bent a little
  const GV={M:[1.445,4.45],F:[1.405,4.13]};
  P.gait=(p,v)=>{const Q=p.Q,g=p.gt||(p.gt={});if(g.Q!==Q){g.Q=Q;g.sc=p.root.getWorldScale(new window.THREE.Vector3()).y;const z=Math.sin(Q.age*12.9+Q.h*437.1)*43758.5;g.b=.16*Q.old+(z-Math.floor(z)-.45)*.07;}
    const k=GV[p.T.info.mod],s=v/(k[0]*g.sc);g.f=Math.max(.5,Math.min(1,Math.sqrt(s)*(1-.24*Q.old)));g.w=Math.max(.5,Math.min(1.7,s/g.f));g.r=Math.max(.6,Math.min(1.5,v/(k[1]*g.sc)));return g;};
  const PB=[['spine01',.45],['spine02',.55],['neck01',-.55]];
  P.unpose=p=>{for(const a of p.ga||[])if(a[4]){a[0].quaternion.copy(a[3]);a[4]=false;}for(const a of p.gp||[])if(a[2]){a[0].quaternion.copy(a[2]);a[2]=null;}};
  // how far the arms stand off the body, so that they never sink in the cloth (measured in the game on 30 builds: degrees standing; running, the
  // forearms turned out): by what is worn, and more on a wide body
  const AO={M:{tank:5,tee:5,shirts:5,shirt:6,sweat:7,jacket:9},F:{tank:6,crop:6,tee:6,shirts:7,shirt:11,sweat:12,jacket:12,dress:4,dressl:4}},AR={tee:7,tank:7,crop:7,shirts:9,shirt:16,sweat:22,jacket:26},AW={M:{p6:.4,p7:.4,p1:.4},F:{p4:1,p7:1,p11:.8,p5:.9,p1:.3}};
  const arms=p=>{const Q=p.Q,sx=p.T.info.mod,t=Q.parts.map(n=>n.split('_')[0]).find(n=>AO[sx][n]);let w=0;for(const k in Q.sh)w+=(AW[sx][k]||0)*Q.sh[k];const d=Math.PI/180;return [((AO[sx][t]||4)+4*w)*d,((AO[sx][t]||4)*.5+3*w)*d,8*d,Math.min(28,((AR[t]||6)*(sx==='M'?.7:1)+8*w))*d];};
  P.pose=(p,w,ph)=>{const T3=window.THREE;if(!p.gp){let sk=null;p.root.traverse(m=>{if(!sk&&m.isSkinnedMesh)sk=m.skeleton;});p.gp=[];p.gq=[new T3.Quaternion(),new T3.Vector3(1,0,0)];
      for(const [n,k] of PB){const b=p.root.getObjectByName(n),i=sk.bones.indexOf(b);if(i<0)continue;const K=new T3.Quaternion();sk.boneInverses[i].decompose(new T3.Vector3(),K,new T3.Vector3());p.gp.push([b,k,null,p.gq[1].clone().applyQuaternion(K)]);}
      // (who looks at a phone: the clip's palm looks down, so the forearm and the hand turn it up)
      const la=p.root.getObjectByName('lowerarm_R'),ha=p.root.getObjectByName('hand_R');for(const S of ['L','R']){const u=p.root.getObjectByName('upperarm_'+S),pa=u.parent,K=new T3.Quaternion(),sg=S==='L'?1:-1;sk.boneInverses[sk.bones.indexOf(pa)].decompose(new T3.Vector3(),K,new T3.Vector3());const l=p.root.getObjectByName('lowerarm_'+S);p.ga=p.ga||[];p.ga.push([u,new T3.Vector3(0,0,sg).applyQuaternion(K),l.position.clone().normalize().multiplyScalar(-sg),new T3.Quaternion(),false]);}
      p.gp.push([la,0,null,ha.position.clone().normalize(),null,.85],[ha,0,null,new T3.Vector3(0,1,0),null,.95]);}
    if(p.gaQ!==p.Q){p.gaQ=p.Q;p.ao=arms(p);}const W=p.w,ab=p.ao[0]*((W.Idle||0)+(W.Look||0))+p.ao[1]*(W.Walk||0)+p.ao[2]*(W.Run||0),tw=p.ao[3]*(W.Run||0);
    if(ab>.002)for(const a of p.ga){a[3].copy(a[0].quaternion);a[4]=true;a[0].quaternion.premultiply(p.gq[0].setFromAxisAngle(a[1],ab));if(tw>.002)a[0].quaternion.multiply(p.gq[0].setFromAxisAngle(a[2],tw));}
    const g=p.gt?p.gt.b*w:0;for(const a of p.gp){if(a[5]&&!(ph>.01))continue;a[2]=(a[4]||(a[4]=new T3.Quaternion())).copy(a[0].quaternion);a[0].quaternion.multiply(p.gq[0].setFromAxisAngle(a[3],a[5]?a[5]*ph:g*a[1]));}};
  // the cloth that hangs: six bones round the waist (people/blender/scripts/pack.py HEM). A damped swing answers the speeding up, the stop and the
  // turn; a skirt is pushed out by the legs, each panel by what stands behind it. Only near ones (o.far: at rest). Angles in the body's own axes
  const HEM=[['hem_FL',35],['hem_L',90],['hem_BL',145],['hem_BR',-145],['hem_R',-90],['hem_FR',-35]].map(([n,a])=>[n,Math.sin(a*Math.PI/180),Math.cos(a*Math.PI/180)]);
  P.hem=(p,dt,o)=>{const T3=window.THREE;let S=p.hm;
    if(!S){let sk=null;p.root.traverse(m=>{if(!sk&&m.isSkinnedMesh)sk=m.skeleton;});const n=x=>p.root.getObjectByName(x),K=new T3.Quaternion(),t=new T3.Vector3(),z=new T3.Vector3();if(!sk||!n('hem_FL')){p.hm={no:1};return;}
      sk.boneInverses[sk.bones.indexOf(n('pelvis'))].decompose(t,K,z);K.invert();S=p.hm={K,B:HEM.map(([x,sx,cz])=>{const b=n(x);const d=n(x.replace('hem_','hen_'));return {b,d,dp:d.position.clone(),q:b.quaternion.clone(),p:b.position.clone(),sx,cz,o:0};}),L:['L','R'].map(s=>[n('thigh_'+s),n('calf_'+s),n('foot_'+s),new T3.Vector3(),new T3.Vector3(),new T3.Vector3(),new T3.Quaternion()]),x:0,z:0,vx:0,vz:0,y:0,vy:0,lx:0,lz:0,yaw:0,ux:0,uz:0,on:0,a:new T3.Vector3(),c:new T3.Vector3(),e:new T3.Quaternion(),f:new T3.Quaternion(),h:new T3.Quaternion()};
      for(const l of S.L){const s=sk.boneInverses[sk.bones.indexOf(l[0])];l[7]=new T3.Quaternion();s.decompose(t,l[7],z);l[8]=new T3.Quaternion();sk.boneInverses[sk.bones.indexOf(l[1])].decompose(t,l[8],z);l[9]=new T3.Vector3().setFromMatrixPosition(new T3.Matrix4().copy(sk.boneInverses[sk.bones.indexOf(l[1])]).invert()).sub(new T3.Vector3().setFromMatrixPosition(new T3.Matrix4().copy(sk.boneInverses[sk.bones.indexOf(n('hen_FL'))]).invert())).negate();}}
    if(S.no)return;if(o&&o.far&&!(S.Q===p.Q&&S.H)){if(S.on){for(const b of S.B){b.b.quaternion.copy(b.q);b.b.position.copy(b.p);b.d.quaternion.set(0,0,0,1);b.d.position.copy(b.dp);}S.on=0;}return;}
    const g=p.g.position,yaw=p.g.rotation.y;if(!S.on){S.lx=g.x;S.lz=g.z;S.yaw=yaw;S.ux=S.uz=S.x=S.z=S.vx=S.vz=S.y=S.vy=0;S.on=1;}
    const Q=p.Q,X=p.T.mod;if(S.Q!==Q){S.Q=Q;S.H=null;S.jk=false;for(const n of Q.parts){const q=X.parts[n];if(q&&q.hem)S.H=q.hem;if(/^(jacket|sweat)/.test(n||''))S.jk=true;}}
    if(dt>0){const h=Math.min(dt,.05);let dy=yaw-S.yaw;dy-=Math.round(dy/6.283185)*6.283185;let wx=(g.x-S.lx)/dt,wz=(g.z-S.lz)/dt;if(wx*wx+wz*wz>49)wx=wz=0;const c=Math.cos(yaw),s=Math.sin(yaw),ux=wx*c-wz*s,uz=wx*s+wz*c;S.lx=g.x;S.lz=g.z;S.yaw=yaw;
      const k=1-Math.exp(-h*14),ax=(ux-S.ux)*k/h,az=(uz-S.uz)*k/h,cl=(v,m)=>Math.max(-m,Math.min(m,v));S.ux+=(ux-S.ux)*k;S.uz+=(uz-S.uz)*k;
      // (a pendulum 1.5 swings a second for a skirt, stiffer for a jacket; the air holds it back as one runs)
      const w2=S.H?80:S.jk?190:130,cd=S.H?5:S.jk?10:7;for(let i=0;i<2;i++){const e=h/2;S.vx+=(-w2*(S.x+.030*S.ux)-cd*S.vx-cl(ax,14)*1.5)*e;S.vz+=(-w2*(S.z+.030*S.uz)-cd*S.vz-cl(az,14)*1.5)*e;S.x=cl(S.x+S.vx*e,.5);S.z=cl(S.z+S.vz*e,.5);S.vy+=(-w2*(S.y+cl(dy/dt,6)*.045)-cd*S.vy)*e;S.y=cl(S.y+S.vy*e,.45);}}
    const H=S.H,W=p.w,sit=H?Math.max(0,1-(W.Idle||0)-(W.Walk||0)-(W.Run||0)-(W.Look||0)-(W.Talk||0)-(W.Phone||0)):0,gain=H?1:S.jk?1.3:1.8,ct=S.B[0].p,sc=Q.h||1;
    if(H)for(const l of S.L){l[6].copy(l[0].quaternion);l[3].copy(l[0].position);l[4].copy(l[1].position).applyQuaternion(l[6]).add(l[3]);S.e.copy(l[6]).multiply(l[1].quaternion);l[5].copy(l[2].position).applyQuaternion(S.e).add(l[4]);for(const i of [3,4,5])l[i].sub(ct).applyQuaternion(S.K);}
    S.B.forEach((b,i)=>{let tx=S.x*gain,tz=S.z*gain,ou=tx*b.sx+tz*b.cz,lo=H?-.9:-.04;
      if(H)for(const l of S.L){if(b.sx*l[3].x<-.01&&Math.abs(b.sx)>.9)continue;for(let j=0;j<3;j++){const h=H.h[j],a=-l[4].y>h?l[3]:l[4],c=-l[4].y>h?l[4]:l[5],f=Math.max(0,Math.min(1,(h+a.y)/Math.max(1e-3,a.y-c.y))),x=a.x+(c.x-a.x)*f,z=a.z+(c.z-a.z)*f,d=x*b.sx+z*b.cz+(a===l[3]?.108-.030*f:.078-.018*f)-H.R[j][i];lo=Math.max(lo,Math.atan2(d,h));if(Math.abs(b.sx)<.9&&b.sx*l[3].x>0){const u=b.cz>0?1:-1,e=x*b.sx*.45+z*u*.966+(a===l[3]?.100-.028*f:.072-.016*f)-H.E[j][u>0?0:1];lo=Math.max(lo,Math.atan2(e,h)*1.3);}}}
      if(ou<lo){const e=lo-ou;tx+=b.sx*e;tz+=b.cz*e;}
      // (the turn that takes the hem towards (tx,tz): about the level axis across it)
      const an=Math.hypot(tx,tz);S.a.set(an>1e-5?-tz/an:1,0,an>1e-5?tx/an:0);S.e.setFromAxisAngle(S.a,an);S.a.set(0,1,0);S.e.premultiply(S.f.setFromAxisAngle(S.a,S.y*gain));b.b.position.copy(b.p);
      if(H){b.d.quaternion.set(0,0,0,1);b.d.position.copy(b.dp);}
      if(sit>.01){const l=S.L[b.sx>0?0:1];S.f.copy(S.K).multiply(l[0].quaternion).multiply(l[7].clone());      // (seated or lying: it goes with the thigh)
        S.e.slerp(S.f,sit);S.a.copy(b.p).sub(l[0].position).applyQuaternion(S.K);S.c.copy(S.a).applyQuaternion(S.f).sub(S.a).applyQuaternion(S.h.copy(S.K).invert());b.b.position.addScaledVector(S.c,sit);
        S.h.copy(S.f).invert().multiply(S.K).multiply(l[0].quaternion).multiply(l[1].quaternion).multiply(l[8]);S.a.copy(l[9]).applyQuaternion(S.h).sub(l[9]);b.d.position.addScaledVector(S.a,sit);b.d.quaternion.slerp(S.h,sit);}      // (and below the knee with the shin)
      b.b.quaternion.copy(b.q).multiply(S.e);});};
  // the phone in the hand of one who looks at it: one small mesh, its screen lit (the far crowd goes without)
  let PHM=null;const phone=p=>{const T3=window.THREE,X=p.T.mod.phone;if(!X)return null;
    if(!PHM){const c=document.createElement('canvas');c.width=64;c.height=128;const g=c.getContext('2d');g.fillStyle='#dfe6ee';g.fillRect(0,0,64,128);g.fillStyle='#3b6fb5';g.fillRect(0,0,64,16);for(let i=0;i<5;i++){g.fillStyle=['#c9a27a','#7fa38a','#8d93b8','#c98b86','#a8b27c'][i];g.fillRect(4,21+i*21,56,11);g.fillStyle='#8b96a3';g.fillRect(4,34+i*21,40,3);}
      const t=new T3.CanvasTexture(c);t.encoding=T3.sRGBEncoding;t.wrapS=t.wrapT=T3.ClampToEdgeWrapping;const G=new T3.BufferGeometry();G.setAttribute('position',new T3.Float32BufferAttribute(X.P,3));G.setAttribute('uv',new T3.Float32BufferAttribute(X.U,2));G.setIndex(X.F);G.computeVertexNormals();
      const sc=new T3.MeshStandardMaterial({color:0x080808,roughness:.12,emissive:0xffffff,emissiveMap:t,emissiveIntensity:.55}),bd=new T3.MeshStandardMaterial({color:0x17181b,roughness:.35});G.addGroup(0,72*2,0);G.addGroup(72*2,X.F.length-72*2,1);PHM=[G,[sc,bd]];}
    const m=new T3.Mesh(PHM[0],PHM[1]);m.position.set(.012,.098,.088);const z=new T3.Vector3(.10,-.10,.98).normalize(),y=new T3.Vector3(.12,.98,.10).normalize(),x=new T3.Vector3().crossVectors(y,z).normalize();y.crossVectors(z,x);m.quaternion.setFromRotationMatrix(new T3.Matrix4().makeBasis(x,y,z));m.userData.pp=true;const h=p.root.getObjectByName('hand_R');if(h)Object.prototype.hasOwnProperty.call(h,'add')?h.add(m):T3.Object3D.prototype.add.call(h,m);return m;};
  P.phone=(p,on)=>{if(on&&!p.phn)p.phn=phone(p);if(p.phn)p.phn.visible=on;};
  P.live=(p,dt,o)=>{const T3=window.THREE;if(!V)V={a:new T3.Vector3(),b:new T3.Vector3(),q:new T3.Quaternion(),r:new T3.Quaternion(),m:new T3.Matrix4(),x:new T3.Vector3(1,0,0),y:new T3.Vector3(0,1,0)};
    let F=p.lv;if(!F){F=p.lv={t:Math.random()*9,bt:1+Math.random()*4,bl:-1,dx:0,dy:0,dt:0,yaw:0,pit:0,ey:0,ep:0,lid:0,B:{},E:{}};let sk=null;p.root.traverse(m=>{if(!sk&&m.isSkinnedMesh)sk=m.skeleton;});
      for(const n of ['head','jaw','eye_L','eye_R','lid_L','lid_R','spine03']){const b=p.root.getObjectByName(n);F.B[n]=b;if(b&&n!=='head'&&n!=='spine03')F.E[n]=b.quaternion.clone();}
      F.K=new T3.Quaternion();V.m.copy(sk.boneInverses[sk.bones.indexOf(F.B.head)]).decompose(V.a,F.K,V.b);F.Ki=F.K.clone().invert();}
    // (the mixer writes a bone only when its clip's value changes: what was added last time is taken off first)
    for(const n of ['head','spine03']){const b=F.B[n],w=F['w'+n];if(w&&w[1].equals(b.quaternion))b.quaternion.copy(w[0]);if(b)F['w'+n]=[b.quaternion.clone(),null];}
    F.t+=dt;const B=F.B,k=Math.min(1,dt*5),h=B.head;let yaw=0,pit=0;
    if(o.at){h.getWorldPosition(V.a);const dx=o.at[0]-V.a.x,dy=o.at[1]-V.a.y-.06,dz=o.at[2]-V.a.z,d=Math.hypot(dx,dz);let a=Math.atan2(dx,dz)-p.g.rotation.y;a=Math.atan2(Math.sin(a),Math.cos(a));if(Math.abs(a)<1.75&&d>.3){yaw=Math.max(-.95,Math.min(.95,a));pit=Math.max(-.35,Math.min(.35,-Math.atan2(dy,d)));}}
    // (the eyes first, the head after them and not all the way)
    F.yaw+=(yaw*.72-F.yaw)*k*.7;F.pit+=(pit*.6-F.pit)*k*.7;if((F.dt-=dt)<0){F.dt=.5+Math.random()*2.2;const w=o.at?.03:.13;F.dx=(Math.random()-.5)*2*w;F.dy=(Math.random()-.5)*w;}
    const e=Math.min(1,dt*22),cl=(v,m)=>Math.max(-m,Math.min(m,v));F.ey+=(cl(yaw-F.yaw+F.dx,.45)-F.ey)*e;F.ep+=(cl(pit-F.pit+F.dy,.25)-F.ep)*e;
    if((F.bt-=dt)<0){F.bt=2+Math.random()*4;F.bl=0;}let s=0;if(F.bl>=0){F.bl+=dt;s=F.bl<.07?F.bl/.07:F.bl<.11?1:Math.max(0,1-(F.bl-.11)/.13);if(F.bl>.24)F.bl=-1;}if(o.blink!==undefined)s=o.blink;
    const set=(n,ax,ay)=>{const b=B[n];if(!b)return;V.q.setFromAxisAngle(V.y,ay);V.r.setFromAxisAngle(V.x,ax);V.q.multiply(V.r);b.quaternion.copy(F.K).multiply(V.q).multiply(F.Ki).multiply(F.E[n]);};
    set('eye_L',F.ep,F.ey);set('eye_R',F.ep,F.ey);const l=P.LID*s+(1-s)*Math.max(-.12,Math.min(.25,F.ep*.8));set('lid_L',l,0);set('lid_R',l,0);
    const tk=o.talk?Math.max(0,Math.sin(F.t*9.3)*.5+Math.sin(F.t*14.9+1)*.35+Math.sin(F.t*3.1)*.3):0;F.j=(F.j||0)+((tk*.075)-(F.j||0))*Math.min(1,dt*18);set('jaw',F.j,0);
    if(Math.abs(F.yaw)+Math.abs(F.pit)>.004&&!o.still){const w=h.parent;V.m.extractRotation(w.matrixWorld);V.q.setFromRotationMatrix(V.m);V.a.set(Math.cos(p.g.rotation.y),0,-Math.sin(p.g.rotation.y));
      V.r.setFromAxisAngle(V.y,F.yaw);const R=V.r.multiply(new T3.Quaternion().setFromAxisAngle(V.a,F.pit)),Pi=V.q.clone().invert();h.quaternion.premultiply(Pi.multiply(R).multiply(V.q));}
    if(B.spine03&&!o.still){V.r.setFromAxisAngle(V.x,Math.sin(F.t*1.55)*.007);B.spine03.quaternion.multiply(V.r);}
    for(const n of ['head','spine03'])if(B[n])F['w'+n][1]=B[n].quaternion.clone();
  };
  P.LID=.62;
  // ---- the studio (?studio=people, tools/test/people_studio.js): a grey room high over the sea with a centimetre grid, people in a row, three lights
  // D evaluates in the game. o: who [[sex,seed,look changes],...], h the hour, clip, t, cams [[x,y,z],[tx,ty,tz],fov], gap
  P.studioMake=(D,o)=>{
    const S=P.S||(P.S={y:420,x:-1500,z:0,L:[]}),T3=window.THREE,sc=D('scene');
    if(!S.room){const c=document.createElement('canvas');c.width=c.height=1000;const x=c.getContext('2d');x.fillStyle='#85888c';x.fillRect(0,0,1000,1000);for(let i=0;i<=100;i++){x.fillStyle=i%50===0?'#3d3f42':i%10===0?'#5b5e62':'#7b7e82';const w=i%50===0?3:i%10===0?2:1;x.fillRect(i*10-w/2,0,w,1000);x.fillRect(0,i*10-w/2,1000,w);}
      const t=new T3.CanvasTexture(c);t.wrapS=t.wrapT=T3.RepeatWrapping;t.encoding=T3.sRGBEncoding;t.anisotropy=8;const gm=t.clone();gm.needsUpdate=true;gm.repeat.set(30,30);const bm=t.clone();bm.needsUpdate=true;bm.repeat.set(30,6);
      const g=S.room=new T3.Group(),f=new T3.Mesh(new T3.PlaneGeometry(30,30),new T3.MeshStandardMaterial({map:gm,roughness:.95}));f.rotation.x=-Math.PI/2;f.receiveShadow=true;g.add(f);S.back=new T3.Mesh(new T3.PlaneGeometry(30,6),new T3.MeshStandardMaterial({map:bm,roughness:.95}));S.back.position.set(0,3,-2.2);g.add(S.back);g.position.set(S.x,S.y,S.z);T3.Object3D.prototype.add.call(sc,g);}      // (at once: not through the queue that warms new things)
    for(const p of S.L)sc.remove(p.g);S.L=[];const gap=o.gap||.85,n=o.who.length;
    o.who.forEach(([sex,seed,ch],i)=>{const T=D('NPC_T').find(t=>t.info.mod===sex),L={seed,tid:T.id,female:sex==='F'};if(ch)Object.assign(L,ch.L||{});
      if(ch&&(ch.Q||ch.P)){const Q=P.look(L,sex,D('PPL').H[sex]);Object.assign(Q,ch.Q||{});if(ch.P)Q.parts=ch.P;if(Q.parts.includes('beard'))Q.stub=1;Q.g=[null,null];}
      D('PPL').left=9;const p=D('makeNPC')({T,look:L});p.g.position.set(S.x+(i-(n-1)/2)*gap,S.y,S.z);p.g.rotation.y=o.turn||0;D('npcLOD')(p,o.lod?50:0);p.g.traverse(m=>{m.frustumCulled=false;});S.L.push(p);
      for(const k in p.A)p.A[k].setEffectiveWeight(k===(o.clip||'Idle')?1:0);const a=p.A[o.clip||'Idle'];a.time=(o.t===undefined?.3:o.t)*a.getClip().duration+(o.same?0:i*.13);a.timeScale=0;p.mixer.update(0);p.g.updateMatrixWorld(true);if(o.v){p.fresh=true;P.anim(p,1/60,{base:'loco',speed:o.v});for(let n=0;n<30+i*9;n++)P.anim(p,1/60,{base:'loco',speed:o.v});p.g.updateMatrixWorld(true);}P.live(p,0,{blink:o.blink});P.phone(p,/Phone/.test(o.clip||''));if(!o.v){for(const k in p.A)p.w[k]=k===(o.clip||'Idle')?1:0;P.gait(p,0);P.pose(p,1,/Phone/.test(o.clip||'')?1:0);P.hem(p,0);p.g.updateMatrixWorld(true);}if(o.at)for(let n=0;n<90;n++){p.mixer.update(0);P.live(p,1/30,{at:[S.x+o.at[0],S.y+o.at[1],S.z+o.at[2]],blink:o.blink||0,talk:o.talk});p.g.updateMatrixWorld(true);}});
    S.room.visible=true;return S.L.map(p=>p.Q.parts.join('+')+' h'+p.Q.h.toFixed(2)+' age'+p.Q.age+' tris'+p.lod[o.lod?1:0][0].geometry.index.count/3);};
  return P;
})();
