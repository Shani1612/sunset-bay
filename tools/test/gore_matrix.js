// every gun at every part from every distance (run in the page ?studio=damage): what came off, who died. expects: a pistol and an SMG never tear, nothing tears
// from afar, a head never comes off and always kills, a shotgun from 1 m takes a limb
const S=GOREST.ST,N=window.GN||4,out={},bad=[],Z=['head','neck','chest','belly','pelvis','arm','fore','hand','thigh','calf','foot'];S.slow=0;GORE.mode='full';
for(const k of window.GK||ROBG.ORDER)for(const d of [1,5,15,40]){const row={};for(const z of Z){let die=0,cut={},on=0,n=0,dm=0;for(let i=0;i<N;i++){S.gun=k;S.dist=d;GOREST.reset(i%2?'f_a':'m_a');GOREST.step(3,1/30);const q=S.q;q.hp=100;const r=GOREST.shoot(z,i>>1&1);n++;
   if(r&&GORE.last){on+=GORE.last.filter(h=>h.z===z).length/GORE.last.length;dm+=100-Math.max(-60,q.hp);}if(q.hp<=0)die++;for(const c of q.gr?q.gr.cuts:[])cut[c.k]=(cut[c.k]||0)+1;}
  row[z]=(die?'מת '+die+'/'+n+' ':'')+Math.round(dm/n)+' '+Math.round(on/n*100)+'%'+(Object.keys(cut).length?' '+JSON.stringify(cut):'');const C=Object.keys(cut).length;
  if((k==='pistol'||k==='smg')&&C)bad.push([k,d,z,cut]);if(d>=15&&C)bad.push([k,d,z,cut]);if(z==='head'&&(die<n&&d<15||C))bad.push([k,d,z,die,cut]);if(k==='shotgun'&&d===1&&/arm|fore|calf/.test(z)&&!C)bad.push(['no tear',k,d,z]);}out[k+' '+d]=row;}
return {bad,out};
