/* A bus's motion, signs and lamps, shared by the viewer (bus_viewer.html) and the game; built on the cars' rig (car/car_rig.js).
     const rig = new BusRig(gltf.scene, THREE);
     Object.assign(rig.state, { steer: .3, spin: 1.2, kneel: 1, bend: .2, travel: 0 }); rig.state.open.front = 1; rig.setLine('5', 'תחנה מרכזית', 'Central Station'); rig.update(); */
(function (root) {
'use strict';
const CarRig = root.CarRig || require('../car/car_rig.js');
/* what a dark window shows at night: a bright ceiling, backs of seats, poles; the windscreen, before a driver's dark place, less */
const BUS_IN = `
vec3 busIn(vec3 p,vec3 n){float side=step(.6,abs(n.x)),z=side>.5?p.z:p.x+7.;float h=clamp((p.y-1.05)/1.35,0.,1.);
 vec3 c=mix(vec3(.050,.047,.042),vec3(.24,.225,.19),smoothstep(.1,.95,h));
 float s=fract(z/.78),id=floor(z/.78);float seat=smoothstep(.10,.16,s)*(1.-smoothstep(.66,.74,s))*(1.-smoothstep(.24,.30,h-.05*fract(id*.37)));
 c=mix(c,vec3(.014,.030,.085),seat*side*.85);float q=abs(fract(z/1.56+.2)-.5)*1.56;c=mix(c,vec3(.30,.19,.02),(1.-smoothstep(.014,.026,q))*side*.8);
 return c*mix(.45,1.,side);}
`;
/* the bellows between the two halves: every ring turns with its place between them, on a curve through the joint */
const BEND = 'uniform float uBend;uniform vec2 uBel;';
const bend = m => { const b = m.onBeforeCompile, U = m.userData.uB = { uBend: { value: 0 }, uBel: { value: null } }; m.onBeforeCompile = function (sh, r) { if (b) b.call(this, sh, r); Object.assign(sh.uniforms, U);
  sh.vertexShader = BEND + '\n' + sh.vertexShader.replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nfloat bt=clamp((position.z-uBel.x)/(uBel.y-uBel.x),0.,1.),ba=uBend*bt,bc=cos(ba),bs=sin(ba);objectNormal=vec3(objectNormal.x*bc+objectNormal.z*bs,objectNormal.y,objectNormal.z*bc-objectNormal.x*bs);')
    .replace('#include <begin_vertex>', '#include <begin_vertex>\n{vec2 e=uBel.y*vec2(sin(uBend),cos(uBend))*bt*bt+vec2(0.,uBel.x)*(1.-bt)*(1.-bt);transformed=vec3(e.x+position.x*bc,position.y,e.y-position.x*bs);}'); }; const k = m.customProgramCacheKey; m.customProgramCacheKey = function () { return 'bend' + (k ? k.call(this) : ''); }; return m; };
class BusRig extends CarRig {
  constructor(scene, THREE, opt) {
    super(scene, THREE, opt); const p = this.meta.prefix + '_', V = a => new THREE.Vector3().fromArray(a); this.pre = p; this.steers = []; this.wheels = []; this.wipes = [];
    Object.assign(this.state, { kneel: 0, bend: 0, spin: 0, travel: 0, roll: 0, wipe: 0 });
    for (const n in this.nodes) { const o = this.nodes[n], x = o.userData; if (x.steer) this.steers.push({ o, k: x.steer, x: x.P.x, z: x.P.z }); if (x.wheel) this.wheels.push({ o, r: x.wheel }); if (x.wipe) this.wipes.push({ o, axis: V(x.axis).normalize(), k: x.wipe }); }
    this.back = 1e9; for (const n in this.nodes) if ((this.meta.artic ? /axle_middle$/ : /axle_(rear|drive)$/).test(n)) this.back = Math.min(this.back, this.nodes[n].userData.P.z); const be = this.nodes[p + 'bellows']; if (be) { this.bel = new THREE.Vector2().fromArray(be.userData.bellow); this.root.traverse(o => { if (o.isMesh && /^[bB]ellows/.test(o.material.name)) o.receiveShadow = false; }); } const sh = this.opt.share; if (sh) { this.U = sh.U; this._at1 = sh._at1; this.bell = sh.bell; this.sg = sh.sg; this.line = sh.line; } else this.setLine('', '', ''); this.update();
  }
  update() {
    if (!this.steers) return; const T = this.T, S = this.state, N = this.nodes, q = this._q || (this._q = new T.Quaternion()), body = N[this.pre + 'chassis'], art = N[this.pre + 'rear_section'];
    for (const n in N) { const o = N[n], x = o.userData; if (x.pos0) { o.position.copy(x.pos0); o.quaternion.copy(x.q0); } }
    // the bus stands on its air: it bobs, leans, and kneels toward the kerb (its right, -x)
    if (body) { const k = S.kneel || 0; body.position.y += (S.travel || 0) - .045 * k; body.rotation.z = (S.roll || 0) + .032 * k; body.rotation.x = S.pitch || 0; }
    if (art) { const rb = N[this.pre + 'rear_chassis'], k = S.kneel || 0; art.rotation.y = S.bend || 0; if (rb) { rb.position.y += (S.travel || 0) - .045 * k; rb.rotation.z = (S.rollR === undefined ? S.roll || 0 : S.rollR) + .032 * k; } for (const m of this.bell || []) { m.uBend.value = S.bend || 0; m.uBel.value = this.bel; } }
    for (const s of this.steers) { const st = S.steer, l = s.z - this.back, a = Math.abs(st) < 1e-4 ? 0 : Math.atan(l / (this.meta.L / Math.tan(st) - s.x)); s.o.rotation.y = a * (s.k > 0 ? 1 : 1); }
    for (const w of this.wheels) w.o.rotation.x = typeof S.spin === 'number' ? S.spin : 0;
    for (const s of this.spins) if (s.k === 'steer') s.o.quaternion.setFromAxisAngle(s.axis, S.steer * this.meta.ratio * -1);
    for (const h of this.hinges) h.o.quaternion.setFromAxisAngle(h.axis, (S.open[h.key] || 0) * h.max);
    for (const w of this.wipes) w.o.quaternion.setFromAxisAngle(w.axis, (S.wipe || 0) * w.k);
    const A = this._A || (this._A = new T.Vector3()), B = this._B || (this._B = new T.Vector3());
    for (const a of this.aims) { this._at(a.a, a.ap, A); this._at(a.b, a.bp, B); if (a.o.parent !== this.car) { this._inv(A, a.o.parent); this._inv(B, a.o.parent); } const d = B.sub(A), l = d.length(); d.multiplyScalar(1 / l); a.o.quaternion.setFromUnitVectors(this._y, d); a.o.position.copy(A); if (a.stretch) a.o.scale.y = l / a.len; }
    if (this.exploded) for (const o of this.parts) o.position.add(this._v.copy(o.userData.offL).multiplyScalar(this.exploded));
    if (!this.inn) this.inn = ['liner', 'liner_dark', 'ceiling', 'vinyl', 'seat_cloth', 'seat_cloth2', 'seat_shell', 'pole', 'strap', 'dash', 'step_edge', 'body_in', 'leather'].map(n => this.mats[n]).filter(m => m).map(m => { m.emissive = m.color.clone(); m.emissiveIntensity = 0; return m; });   // the inside, lit by its own lamps
    if (!this.ownInside) for (const m of this.inn) m.emissiveIntensity = (S.lamps.dome || 0) * (m.name === 'ceiling' ? 1 : m.name === 'pole' ? .55 : .75);
    if (this.U) { const L = S.lamps; ['drl', 'low', 'high', 'tail', 'brake', 'indL', 'indR', 'reverse', 'dome', 'door', 'sign', 'gauge'].forEach((k, i) => this.U.uL.value[i] = L[k] || 0); this.U.uDome.value = (L.dome || 0) * 1.8; this.U.uSign.value = (L.sign || 0) * 1.3; }
    for (const sn of ['doors_shut', 'rear_doors_shut']) { const shut = N[this.pre + sn]; if (!shut) continue; let any = 0; for (const h of this.hinges) if (S.open[h.key] > .001) any = 1; shut.visible = !any; for (const h of this.hinges) if (h.key !== 'ramp') h.o.visible = !!any; }
    for (const n in this.mats) { const m = this.mats[n], k = m.userData.lamp; if (k && m.emissive) m.emissiveIntensity = (S.lamps[k] || 0) * (this.opt.glow || 2.6) * (m.userData.k || 1); }
  }
  /* the game's levels (bus/lods.py): colour, metalness and lamps on the points, one material for each way of drawing */
  material(src) {
    const n = src.name, T = this.T; if (!/^(Solid|Glass|Lamps|LampsG|Signs|Bellows)$/.test(n)) { const had = this.mats[n], m = super.material(src); if (/^bellows/.test(n) && !had) { bend(m); (this.bell = this.bell || []).push(m.userData.uB); } return m; } if (this.mats[n]) return this.mats[n]; const sh0 = this.opt.share; if (sh0) { this.U = sh0.U; this._at1 = sh0._at1; this.bell = sh0.bell; }   // (share: another level of the same bus; one set of materials for all)
    const U = this.U || (this.U = { uL: { value: new Float32Array(12) }, uDome: { value: 0 }, uSign: { value: 0 } }), glass = n === 'Glass' || n === 'LampsG', lamp = n[0] === 'L', sign = n === 'Signs', m = new (glass || lamp ? T.MeshPhysicalMaterial : T.MeshStandardMaterial)({ roughness: sign ? .4 : .5, metalness: 0, transparent: glass, depthWrite: !glass }); m.name = n; if (sign) m.map = m.emissiveMap = this.atlas(), m.emissive.set(0xffffff);
    m.onBeforeCompile = sh => {
      Object.assign(sh.uniforms, U); sh.vertexShader = (sign ? '' : 'attribute vec4 _col;varying vec4 vC;') + 'attribute vec4 _mr;varying vec4 vM;varying vec3 vP;varying vec3 vQ;' + (lamp ? 'uniform float uL[12];varying float vL;' : '') + '\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvM=_mr;vP=position;vQ=normal;' + (sign ? '' : 'vC=_col;') + (lamp ? 'int li=int(_col.a*16.0);vL=0.0;for(int i=0;i<12;i++)if(i==li)vL=uL[i];' : ''));
      let f = (sign ? '' : 'varying vec4 vC;') + 'varying vec4 vM;varying vec3 vP;varying vec3 vQ;uniform float uDome;uniform float uSign;' + (lamp ? 'varying float vL;' : '') + BUS_IN + '\n' + sh.fragmentShader;
      if (lamp) f = f.replace('#include <color_fragment>', 'diffuseColor=vec4(vC.rgb*vC.rgb,' + (glass ? '.62' : '1.') + ');').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance=vM.rgb*vM.rgb*vL*vM.a*' + (this.opt.glow || 2.6).toFixed(2) + ';').replace('float roughnessFactor = roughness;', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=.2;');
      else if (sign) f = f.replace('#include <map_fragment>', '#include <map_fragment>\nif(vM.x>.5)diffuseColor.rgb*=.12;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance*=step(.5,vM.x)*uSign;');
      else f = f.replace('#include <color_fragment>', 'float win=step(.9,vM.z);diffuseColor=vec4(vC.rgb*vC.rgb,' + (glass ? 'vC.a' : '1.') + ');diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.15,.125),vM.w*.5);').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(vM.y,.95,vM.w);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vM.x*(1.-vM.w*.9);').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance=mix((diffuseColor.rgb*.85+vec3(.022,.021,.018))*min(vM.z*4.2,2.2),busIn(vP,vQ),win)*uDome;').replace('#include <aomap_fragment>', glass ? '' : 'reflectedLight.indirectDiffuse*=vC.a;reflectedLight.indirectSpecular*=vC.a;');
      sh.fragmentShader = f; };
    m.customProgramCacheKey = () => 'bus' + n; if (n === 'Bellows') { bend(m); (this.bell = this.bell || []).push(m.userData.uB); } return this.mats[n] = m;
  }
  /* every sign and plate of a bus in one picture (the places: CELL in lods.py) */
  atlas() {
    if (this._at1) return this._at1; const c = document.createElement('canvas'); const k = BusRig.small ? .5 : 1; c.width = 1024 * k; c.height = 640 * k; const t = this._at1 = new this.T.CanvasTexture(c); t.encoding = this.T.sRGBEncoding; t.anisotropy = 8; const g = c.getContext('2d'); g.scale(k, k); g.fillStyle = '#050505'; g.fillRect(0, 0, 1024, 640);
    for (const [p, x, y, w, h] of [['plate', 0, 344, 416, 88], ['hazard', 424, 344, 352, 88], ['bus_dials', 0, 440, 420, 200], ['validator', 430, 440, 137, 190]]) { const f = CarRig.face(this.T, p); if (f) g.drawImage(f.image, x, y, w, h); } return t;
  }
  _inv(p, o) { const L = []; while (o && o !== this.car) { L.push(o); o = o.parent; } for (let i = L.length; i--;) p.sub(L[i].position).applyQuaternion(this._q.copy(L[i].quaternion).invert()); return p; }
  explode(k) { if (!this._ex) super.explode(0); this.exploded = k; this.update(); }
  /* ---- the signs: one canvas each, drawn again only when the line changes */
  setLine(num, he, en, next) {
    const T = this.T; if (typeof document === 'undefined') return; this.line = [num, he, en, next]; this.lang = 0; if (!this.sg) { this.sg = {}; for (const n of ['sign_front', 'sign_side', 'sign_rear', 'sign_next']) { const m = this.mats[n]; if (!m) continue; let o = null; this.root.traverse(q => { if (q.isMesh && q.material === m) o = q; }); let h = o; while (h && !(h.userData && h.userData.face)) h = h.parent; if (!h) continue; const f = h.userData.face, c = document.createElement('canvas'); c.height = n === 'sign_next' ? 256 : 160; c.width = Math.round(c.height * f[0] / f[1]);
      const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 8; t.wrapS = t.wrapT = T.RepeatWrapping; t.offset.set(.5, .5); t.repeat.set((n === 'sign_front' || n === 'sign_side' ? 1 : -1) / f[0], 1 / f[1]); if (n === 'sign_front') t.repeat.x *= 1; m.map = m.emissiveMap = t; m.color.setScalar(.35); m.needsUpdate = true; this.sg[n] = { c, t }; } }
    if (this._at1) for (const [n, x, y, w, h] of [['sign_front', 0, 0, 1024, 170], ['sign_side', 0, 176, 768, 160], ['sign_rear', 776, 176, 240, 120], ['sign_next', 784, 304, 240, 135]]) { const c = document.createElement('canvas'); c.width = w; c.height = h; this.sg[n] = { c, t: { set needsUpdate(v) {} }, x, y }; }
    this.showLang(0);
  }
  showLang(l) { this.lang = l; const [num, he, en, next] = this.line || []; for (const n in this.sg || {}) { const { c, t } = this.sg[n]; BusRig.sign(c, n, num, l ? en : he, l, next); t.needsUpdate = true; if (this.sg[n].x !== undefined) { this._at1.image.getContext('2d').drawImage(c, this.sg[n].x, this.sg[n].y); this._at1.needsUpdate = true; } } }
  /* amber LEDs: the words are written small and every pixel becomes a round lamp */
  static sign(c, kind, num, dest, ltr, next) {
    const g = c.getContext('2d'), w = c.width, h = c.height; g.fillStyle = '#050505'; g.fillRect(0, 0, w, h); if (kind === 'sign_next') { g.fillStyle = '#0c2a55'; g.fillRect(0, 0, w, h); g.fillStyle = '#e9eef5'; g.fillRect(0, h * .30, w, h * .70); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#ffffff'; g.font = '700 ' + h * .17 + 'px Arial,sans-serif'; g.fillText(ltr ? 'Next stop' : 'התחנה הבאה', w / 2, h * .16); g.fillStyle = '#0c2a55'; let s = h * .27; do { g.font = '800 ' + s + 'px Arial,sans-serif'; s -= 2; } while (g.measureText(next || dest || '').width > w * .92 && s > 12); g.fillText(next || dest || '', w / 2, h * .54); g.font = '600 ' + h * .13 + 'px Arial,sans-serif'; g.fillStyle = '#1b7f93'; g.fillText((ltr ? 'Line ' : 'קו ') + (num || ''), w / 2, h * .85); return; }
    const R = kind === 'sign_side' ? 18 : 24, C = Math.round(R * w / h), s = BusRig._s || (BusRig._s = document.createElement('canvas')); s.width = C; s.height = R; const k = s.getContext('2d', { willReadFrequently: true }); k.fillStyle = '#000'; k.fillRect(0, 0, C, R); k.fillStyle = '#fff'; k.textBaseline = 'middle'; const y = R / 2 + 1.2; const F = z => k.font = '700 ' + z + 'px Arial,"Liberation Sans",sans-serif';
    if (kind === 'sign_rear') { F(R * (String(num).length > 2 ? .78 : .98)); k.textAlign = 'center'; k.fillText(num || '', C / 2, y); }
    else { F(R * 1.02); k.textAlign = ltr ? 'left' : 'right'; const nw = k.measureText(num || '').width; k.fillText(num || '', ltr ? 2 : C - 2, y); const room = C - nw - R * .55 - 4; let z = R * .86; do { F(z); z -= .5; } while (k.measureText(dest || '').width > room && z > 7); k.textAlign = 'center'; k.fillText(dest || '', ltr ? nw + R * .5 + room / 2 : room / 2 + 2, y); }
    const d = k.getImageData(0, 0, C, R).data, p = h / R, r = p * .40; for (let j = 0; j < R; j++) for (let i = 0; i < C; i++) { const a = d[(j * C + i) * 4] / 255; g.fillStyle = a > .38 ? 'rgb(255,' + Math.round(118 + 40 * a) + ',10)' : '#17110a'; g.beginPath(); g.arc((i + .5) * w / C, (j + .5) * p, r, 0, 7); g.fill(); }
  }
}
/* the pictures that never change: the number plate, the chevrons at the back, the dials, the ticket reader's face */
const face0 = CarRig.face; CarRig.face = function (T, kind) {
  const bk = /_b$/.test(kind), k0 = kind; kind = kind.replace(/_b$/, ''); const D = { plate: [520, 110, .52, .11], hazard: [500, 125, .50, .125], bus_dials: [840, 400, .42, .20], validator: [260, 360, .13, .18] }[kind]; if (/^sign_/.test(kind)) return null; if (!D) return face0.call(CarRig, T, k0);
  const C = CarRig._face || (CarRig._face = {}); if (C[k0]) return C[k0]; if (typeof document === 'undefined') return null; const c = document.createElement('canvas'), [w, h] = D; c.width = w; c.height = h; const g = c.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle';
  if (kind === 'plate') { g.fillStyle = '#f4c313'; g.fillRect(0, 0, w, h); g.fillStyle = '#1746a0'; g.fillRect(0, 0, 46, h); g.fillStyle = '#fff'; g.font = '700 26px Arial'; g.fillText('IL', 23, h * .72); g.fillStyle = '#111'; g.font = '700 88px Arial'; g.fillText('31·472·68', w / 2 + 22, h / 2 + 5); g.lineWidth = 5; g.strokeRect(2, 2, w - 4, h - 4); }
  else if (kind === 'hazard') { g.fillStyle = '#d8281c'; g.fillRect(0, 0, w, h); g.fillStyle = '#f5b812'; for (let i = -3; i < 9; i++) { g.beginPath(); g.moveTo(i * 90, h); g.lineTo(i * 90 + 45, h); g.lineTo(i * 90 + 45 + h, 0); g.lineTo(i * 90 + h, 0); g.fill(); } }
  else if (kind === 'validator') { g.fillStyle = '#f2f4f7'; g.fillRect(0, 0, w, h); g.fillStyle = '#1a3f9c'; g.fillRect(0, 0, w, 52); g.fillStyle = '#fff'; g.font = '700 28px Arial'; g.fillText('תיקוף נסיעה', w / 2, 28); g.fillStyle = '#ffd428'; g.fillRect(16, 200, w - 32, 70); g.fillStyle = '#111'; g.font = '800 40px Arial'; g.fillText('₪ 8.0', w / 2, 238); g.font = '700 64px Arial'; g.fillText('1', w / 2, 130); g.fillStyle = '#1a3f9c'; g.font = '700 56px Arial'; g.fillText('−', 50, 128); g.fillText('+', w - 50, 128); g.fillStyle = '#333'; g.font = '600 24px Arial'; g.fillText('נא להצמיד כרטיס', w / 2, 318); }
  else { g.fillStyle = '#07090b'; g.fillRect(0, 0, w, h); const dial = (x, y, r, max, step, lab) => { g.strokeStyle = '#eef2f5'; g.fillStyle = '#eef2f5'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); for (let i = 0; i <= max / step; i++) { const a = (-220 + 260 * i * step / max) * Math.PI / 180; g.beginPath(); g.moveTo(x + Math.cos(a) * r, y + Math.sin(a) * r); g.lineTo(x + Math.cos(a) * r * .86, y + Math.sin(a) * r * .86); g.stroke(); g.font = '600 ' + r * .15 + 'px Arial'; g.fillText(i * step, x + Math.cos(a) * r * .70, y + Math.sin(a) * r * .70); } g.font = '400 ' + r * .13 + 'px Arial'; g.fillText(lab, x, y + r * .42); g.strokeStyle = '#ff4a26'; g.lineWidth = 6; const a = -200 * Math.PI / 180; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.cos(a) * r * .8, y + Math.sin(a) * r * .8); g.stroke(); }; dial(210, 210, 160, 100, 20, 'km/h'); dial(630, 210, 160, 30, 5, '×100 r/min'); g.fillStyle = '#0f2430'; g.fillRect(362, 130, 116, 170); g.fillStyle = '#9fe0ff'; g.font = '700 40px Arial'; g.fillText('D', 420, 175); g.font = '500 24px Arial'; g.fillText('8.5 bar', 420, 235); g.fillStyle = '#35d06a'; g.fillRect(376, 268, 30, 16); g.fillStyle = '#ffb02a'; g.fillRect(434, 268, 30, 16); }
  const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.offset.set(.5, .5); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; t.repeat.set((bk || kind === 'bus_dials' ? -1 : 1) / D[2], 1 / D[3] / (kind === 'bus_dials' ? Math.cos(38 * Math.PI / 180) : 1)); return C[k0] = t;
};
root.BusRig = BusRig; if (typeof module !== 'undefined') module.exports = BusRig;
})(typeof window !== 'undefined' ? window : globalThis);
