// (v36) the turnaround's vehicles over a long run: apStep + gseStep only; each stand's tug through its states, no
// vehicle left out of place, none inside another's box at its place (the specs' own clash check); nothing thrown
(()=>{const h=g.hw,A=h.APF,G=h.GSE,log={tugCycles:0,serveIn:0,err:null,clash:[],stateSeen:{}};
  const prev=G.st.map(S=>S.tug.s);
  try{for(let i=0;i<24000;i++){h.apStep(0.1);h.gseStep(0.1);
    G.st.forEach((S,k)=>{const s=S.tug.s;log.stateSeen[s]=1;if(prev[k]==='ret'&&s==='rest')log.tugCycles++;prev[k]=s;});}}
  catch(e){log.err=String(e);}
  // the places, all stands at once: each vehicle's box corners against every other's box at the same stand
  const pts=(n,x,z,ux,uz)=>{const B=G.box[n];return [[B.x0,B.z0],[B.x1,B.z0],[B.x1,B.z1],[B.x0,B.z1]].map(([a,b])=>[x+a*ux-b*uz,z+a*uz+b*ux]);};
  const inside=(P,n,x,z,ux,uz)=>{const B=G.box[n],ax=P[0]-x,az=P[1]-z,lx=ax*ux+az*uz,lz=-ax*uz+az*ux;return lx>B.x0&&lx<B.x1&&lz>B.z0&&lz<B.z1;};
  for(const S of G.st){const V=S.vs.filter(q=>q.how!=='c').map(q=>[q.n,S.st.x-q.a,S.st.z+q.l,-q.oa,q.ol]);
    V.push(['PushTug',S.tug.rest.x,S.tug.rest.z,1,0]);
    for(let i=0;i<V.length;i++)for(let j=0;j<V.length;j++){if(i===j)continue;if(pts(...V[i]).some(P=>inside(P,...V[j])))log.clash.push(S.st.type+':'+V[i][0]+'/'+V[j][0]);}}
  log.planes=A.log;return JSON.stringify(log);})()
