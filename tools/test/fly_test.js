// the light plane: an autopilot (the test's, through the stick and the throttle) takes off from runway 36's south end,
// climbs to 260 m, flies round the city by four waypoints, comes back on a long final from the south and lands, then
// brakes to a stop. Reports each leg's reach, the highest and lowest heights, how it ended (expect landed, on the
// runway, no crash), then a dive into the farmland (expect a crash) and a low pass into a city building (expect a crash).
(()=>{const h=g.hw,A=h.AP,P=h.APF.light,dt=1/60,out={legs:[]};
  const start=(x,z,yaw,y,v)=>{if(h.FLY)h.leavePlane();P.x=x;P.z=z;P.y=y;P.yaw=yaw;P.st='park';g.player.x=x+3;g.player.z=z;g.player.y=y;h.enterPlane(P);
    const F=h.FLY;if(v){F.air=true;F.V.set(Math.sin(yaw)*v,0,Math.cos(yaw)*v);}return F;};
  let F=start(A.RX,-330,Math.PI,h.APF.Y,0);F.thr=1;
  const WP=[[A.RX,-2600,260],[0,-2700,260],[-900,0,260],[0,2700,260],[A.RX,3200,220],[A.RX,-520,0]];
  let w=0,t=0,hiA=0,loA=1e9,landed=false,crash='',ground=false;
  while(t<900){t+=dt;const p=F.p,V=F.V,v=V.length(),G=g.groundY(p.x,p.z,p.y);
    if(F.crashT>0){crash=g.hw.FLY?'yes':'';break;}
    const e=new THREE.Euler().setFromQuaternion(F.Q,'YXZ'),roll=e.z,psi=e.y;
    const [wx,wz,wh]=WP[w],dx=wx-p.x,dz=wz-p.z,dist=Math.hypot(dx,dz);
    let hT=wh,vT=38;
    if(w===WP.length-1){hT=Math.max(0,(p.z-(-520))*0.055)+A.Y;vT=p.y-A.Y<30?29:32;}else hT=wh+0;
    const fin=w===WP.length-1,psiT=fin?Math.PI+Math.max(-0.4,Math.min(0.4,(p.x-A.RX)*0.012)):Math.atan2(dx,dz),err=Math.atan2(Math.sin(psiT-psi),Math.cos(psiT-psi));
    const bl=fin&&p.y-A.Y<40?0.15:0.5,bankT=Math.max(-bl,Math.min(bl,-err*1.4));let ail=Math.max(-1,Math.min(1,(bankT-roll)*2.5));
    const alt=p.y-A.Y;let vyT=Math.max(-5,Math.min(7,(hT-p.y)*0.12)),elev=Math.max(-1,Math.min(1,(vyT-V.y)*0.25+0.15));
    if(!F.air&&w<WP.length-1){elev=v>27?1:0;ail=0;}
    if(fin&&alt<6&&F.air){elev=Math.max(-1,Math.min(1,(-0.8-V.y)*0.3+0.2));F.thr=0;}
    else F.thr=Math.max(0,Math.min(1,F.thr+(vT-v)*0.02));
    if(w===WP.length-1&&!F.air&&ground){F.thr=0;h.keys.add('KeyB');ail=0;elev=0;}
    h.touch.x=ail;h.touch.y=elev;h.flyStep(dt);
    if(F.air&&t>20){hiA=Math.max(hiA,alt);if(w>0&&w<WP.length-1)loA=Math.min(loA,p.y-G);}
    if(w===WP.length-1&&!F.air&&t>60)ground=true;
    if(w<WP.length-1&&dist<250){out.legs.push([w,Math.round(t),Math.round(alt)]);w++;}
    if(ground&&v<0.5){landed=true;break;}}
  h.keys.delete('KeyB');h.touch.x=h.touch.y=0;
  const p=F.p;out.end={landed,crash,t:Math.round(t),x:Math.round(p.x),z:Math.round(p.z),onRwy:Math.abs(p.x-A.RX)<A.RW&&p.z>A.rz0&&p.z<A.rz1,hiA:Math.round(hiA),loAGL:Math.round(loA)};
  if(h.FLY&&h.FLY.crashT<=0)h.leavePlane();
  // the dive: 150 m up over the farms, nose down
  F=start(800,1500,0,200,40);for(let i=0;i<1800&&F.crashT<=0;i++){h.touch.y=-1;h.flyStep(dt);}out.dive=F.crashT>0;for(let i=0;i<200&&h.FLY;i++)h.flyStep(dt);
  // a low pass into a building: find a tall one, fly at it 10 m below its top
  let B=null;for(const l of h.BLDH.values())for(const b of l)if(b.h>40&&b.x1-b.x0>15&&(!B||b.h>B.h)&&Math.abs(b.x0)<900&&Math.abs(b.z0)<900)B=b;
  if(B){const cx=(B.x0+B.x1)/2,cz=(B.z0+B.z1)/2;F=start(cx,cz+300,Math.PI,B.h-10,40);for(let i=0;i<1200&&F.crashT<=0;i++){h.touch.y=0;h.touch.x=0;F.V.y=0;F.p.y=B.h-10;h.flyStep(dt);}
    out.bld={h:Math.round(B.h),crash:F.crashT>0,z:Math.round(F.p.z),z1:Math.round(B.z1)};for(let i=0;i<200&&h.FLY;i++)h.flyStep(dt);}
  h.touch.x=h.touch.y=0;return JSON.stringify(out);})()
