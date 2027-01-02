for(let i=0;i<60&&!GORE.ok;i++)await new Promise(r=>setTimeout(r,300));window.requestAnimationFrame=()=>0;g.scene.children.forEach(m=>{if(m.renderOrder===3||m.name=="gore_drops")m.layers.enable(0);});
const p=g.player,U=D('update');ROB.debug=true;for(const k of ROBG.ORDER)ROB.give(k,999);D('player.hp=1e9');const R=g.renderer;
const ms=n=>{const t=performance.now();for(let i=0;i<n;i++)U(1/60);return +((performance.now()-t)/n).toFixed(2);};
const dr=()=>{D('peopleShadowPass')(null);const t=performance.now();D('drawFrame')();return [D('drawFrame')(),+((performance.now()-t)/2).toFixed(0)];};
ms(60);const W0=g.peds.filter(q=>Math.hypot(q.x-p.x,q.z-p.z)<40&&!q.stRole);const a={near:W0.length,ms0:ms(60),draw0:dr(),progs0:R.info.programs.length,geo0:R.info.memory.geometries};
window.ms=ms;window.dr=dr;window.ST0=a;return a;
