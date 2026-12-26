/* The car's motion and materials, shared by the viewer (car_viewer.html) and the game. three.js r128, no build step.
   Axes: x the car's left, y up, z forward; metres.
     const rig = new CarRig(gltf.scene, THREE);
     rig.state.steer = .3; rig.state.travel = [FL, FR, RL, RR]; rig.state.spin = angle; rig.state.open.hood = 1; rig.update(); */
(function (root) {
'use strict';
const HATCH = { L: 2.64, track: 1.55, ratio: 15.2, r: .316 };  // wheelbase, track, steering ratio, wheel; the other cars' own are in their files
class CarRig {
  constructor(scene, THREE, opt) {
    this.T = THREE; this.opt = opt || {}; this.root = scene; this.nodes = {}; this.parts = []; this.aims = []; this.spins = []; this.hinges = [];
    this.state = { steer: 0, travel: [0, 0, 0, 0], spin: [0, 0, 0, 0], open: {}, speed: 0, rpm: 0, lamps: {}, brakePedal: 0, throttle: 0, gear: 0 };
    scene.traverse(o => { const n = o.userData.name || o.name; if (n && o.userData.sys !== undefined || n === 'car') { o.name = n; this.nodes[n] = o; } });
    this.car = this.nodes.car || scene; this.meta = Object.assign({}, HATCH, this.car.userData.meta || {}); this.rides = []; this.trails = []; this.slides = [];
    const V = a => new THREE.Vector3().fromArray(a);
    for (const n in this.nodes) {
      const o = this.nodes[n], x = o.userData; if (n === 'car') { o.userData.P = new THREE.Vector3(); continue; }
      x.P = V(x.p); x.pos0 = o.position.clone(); x.q0 = o.quaternion.clone();
      if (x.a && x.b && !x.arm) this.aims.push({ o, a: V(x.a), b: V(x.b), ap: x.ap, bp: x.bp, len: V(x.a).distanceTo(V(x.b)), stretch: x.stretch, turn: x.turn });
      if (x.spin && x.axis) this.spins.push({ o, k: x.spin, axis: V(x.axis).normalize() });
      if (x.ride !== undefined) this.rides.push({ o, i: x.ride, r: x.arm ? V(x.b).sub(x.P) : null });
      if (x.trail) this.trails.push({ o, i: x.trail === 'RL' ? 2 : 3, l: x.lever || (this.car.userData.meta ? Math.abs(x.P.z + this.meta.L / 2) : .41) });
      if (x.slide) this.slides.push({ o, v: V(x.slide), key: x.hinge });
      if (x.hinge && x.axis) this.hinges.push({ o, axis: V(x.axis).normalize(), max: x.open, key: x.hinge });
      if (x.out) this.parts.push(o);
    }
    this.mats = this.opt.share ? this.opt.share.mats : {}; this.root.traverse(o => { if (o.isMesh) { const m = this.material(o.material); o.material = m; o.castShadow = !m.transparent; o.receiveShadow = true; if (m.transparent) o.renderOrder = 2; } });
    // the kingpin: from the lower ball joint to the strut's top
    this.king = {}; for (const s of ['FL', 'FR']) { const u = this.nodes['upright_' + s], arm = this.nodes['lower_arm_' + s], rod = this.nodes['strut_' + s + '/rod']; if (!u || !arm || !(rod || arm.userData.king)) continue;
      const bj = V(arm.userData.b), top = V(arm.userData.king || rod.userData.a); this.king[s] = { u, arm, bj, axis: top.clone().sub(bj).normalize(), r: bj.clone().sub(arm.userData.P) }; }
    this._q = new THREE.Quaternion(); this._v = new THREE.Vector3(); this._m = new THREE.Matrix4(); this._y = new THREE.Vector3(0, 1, 0); this.update();
  }
  /* ---- materials: the file's plain ones, given clear coat, textures, dust and dark corners */
  material(src) {
    const T = this.T, name = src.name; if (this.mats[name]) return this.mats[name]; const x = src.userData || {}, phys = !this.opt.simple && (x.cc || x.glass);
    const m = phys ? new T.MeshPhysicalMaterial() : new T.MeshStandardMaterial(); m.name = name; m.color.copy(src.color); m.metalness = src.metalness; m.roughness = src.roughness; m.userData = Object.assign({}, x);
    if (phys && x.cc) { m.clearcoat = x.cc; m.clearcoatRoughness = .05; } if (x.op !== undefined) { m.transparent = true; m.opacity = x.op; m.depthWrite = !x.glass; m.side = x.glass ? T.FrontSide : T.DoubleSide; }
    if (x.em) { m.emissive = new T.Color(x.em).convertSRGBToLinear(); m.emissiveIntensity = x.lamp ? 0 : .8; }
    const pic = x.face && CarRig.face(T, x.face); if (pic) { m.map = pic; m.emissiveMap = pic; }
    const tex = x.tex && x.tex !== '-' && CarRig.texture(T, x.tex); if (tex) { if (tex.normal) { m.normalMap = tex.normal; m.normalScale = new T.Vector2(tex.k, tex.k); } if (tex.map) m.map = tex.map; if (tex.rough) m.roughnessMap = tex.rough; }
    m.onBeforeCompile = sh => {
      sh.vertexShader = 'attribute vec4 _ad;varying vec4 vAD;varying vec3 vCP;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvAD=_ad;vCP=position;');
      sh.fragmentShader = 'varying vec4 vAD;varying vec3 vCP;float cH(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}\nfloat cN(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(cH(i),cH(i+vec3(1,0,0)),f.x),mix(cH(i+vec3(0,1,0)),cH(i+vec3(1,1,0)),f.x),f.y),mix(mix(cH(i+vec3(0,0,1)),cH(i+vec3(1,0,1)),f.x),mix(cH(i+vec3(0,1,1)),cH(i+vec3(1,1,1)),f.x),f.y),f.z);}\n' +
        sh.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
  float cDu=vAD.g>.002?clamp(vAD.g*(.62+.5*cN(vCP*vec3(14.,14.,5.))+.25*cN(vCP*140.)),0.,1.):0.;
  float cRu=vAD.b>.002?smoothstep(.78-.3*vAD.b,1.05,cN(vCP*60.)*.6+cN(vCP*170.)*.4+.25*vAD.b):0.;
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.085,.040,.020),cRu*.75);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.17,.15,.125),cDu*.62);`)
          .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.95,max(cDu,cRu));')
          .replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor*=1.-max(cDu,cRu)*.9;')
          .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nfloat cAo=vAD.r;reflectedLight.indirectDiffuse*=cAo;reflectedLight.indirectSpecular*=mix(cAo*cAo,1.,.15);reflectedLight.directDiffuse*=mix(cAo,1.,.45);');
      if (x.glass) sh.fragmentShader = sh.fragmentShader.replace('#include <tonemapping_fragment>', `{vec3 gs=reflectedLight.directSpecular+reflectedLight.indirectSpecular;
  float ga=diffuseColor.a,go=min(1.,ga+max(gs.r,max(gs.g,gs.b))*(1.-ga));gl_FragColor=vec4(((outgoingLight-gs)*ga+gs)/max(go,1e-3),go);}
#include <tonemapping_fragment>`);      // what a pane reflects stays as bright however clear it is
      if (x.flake) sh.fragmentShader = sh.fragmentShader.replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nfloat cFd=length(vViewPosition);if(cFd<4.){vec3 fl=vec3(cH(floor(vCP*1400.)),cH(floor(vCP*1400.)+7.),cH(floor(vCP*1400.)+13.))-.5;normal=normalize(normal+fl*.07*(1.-cFd/4.));}');
    };
    m.customProgramCacheKey = () => 'car' + (x.flake ? 'F' : '') + (phys ? 'P' : 'S') + (x.glass ? 'G' : ''); return this.mats[name] = m;
  }
  /* the pictures on the dials and the screens. They are looked at from behind the car's +z, so they are drawn mirrored; the part's pivot is their middle */
  static face(T, kind) {
    const C = CarRig._face || (CarRig._face = {}); if (C[kind]) return C[kind]; if (typeof document === 'undefined') return null; const N = 512, c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'); g.fillStyle = '#07090b'; g.fillRect(0, 0, N, N); g.translate(N, 0); g.scale(-1, 1); g.textAlign = 'center'; g.textBaseline = 'middle';
    const F = (s, w) => { g.font = (w || 600) + ' ' + s + 'px "Segoe UI",Arimo,Arial,sans-serif'; }, tx = (s, x, y, col) => { g.fillStyle = col || '#eef2f5'; g.fillText(s, x, y); };
    if (kind.startsWith('dial')) { const sp = kind === 'dial_speed', max = sp ? 220 : 7, big = sp ? 20 : 1, sub = sp ? 4 : 5, n = max / big * sub; g.translate(N / 2, N / 2);
      for (let i = 0; i <= n; i++) { const a = (-130 + 260 * i / n - 90) * Math.PI / 180, b = i % sub === 0, red = !sp && i / sub >= 6; g.strokeStyle = red ? '#ff3b22' : '#e9eef2'; g.lineWidth = b ? 6 : 2.5; g.beginPath(); g.moveTo(Math.cos(a) * 236, Math.sin(a) * 236); g.lineTo(Math.cos(a) * (b ? 206 : 220), Math.sin(a) * (b ? 206 : 220)); g.stroke(); if (b) { F(sp ? 34 : 44); tx(String(i / sub * big), Math.cos(a) * 170, Math.sin(a) * 170, red ? '#ff5a40' : 0); } }
      F(24, 400); tx(sp ? 'km/h' : 'x1000 r/min', 0, 92, '#9aa5ad'); g.strokeStyle = '#2b3238'; g.lineWidth = 2; g.beginPath(); g.arc(0, 0, 120, 0, 7); g.stroke(); }
    else if (kind === 'taxi_front' || kind === 'taxi_rear') { if (kind === 'taxi_front') { g.translate(N, 0); g.scale(-1, 1); } g.fillStyle = '#ffd21a'; g.fillRect(0, 0, N, N); F(92, 800); tx('מונית  TAXI', N / 2, N / 2 + 5, '#14140f'); }
    else if (kind === 'taxi_meter') { g.fillStyle = '#120404'; g.fillRect(0, 0, N, N); F(112, 700); tx('36.40', N / 2 + 26, N / 2 + 8, '#ff3a22'); F(38, 600); tx('₪', 70, N / 2 - 22, '#ff3a22'); F(28, 500); tx('תעריף 1', 86, N / 2 + 36, '#ffb13b'); }
    else if (kind === 'trip') { g.fillStyle = '#0d1216'; g.fillRect(0, 0, N, N); F(60); tx('D', N / 2, 130, '#8fd0ff'); F(34, 400); tx('482 km', N / 2, 220); tx('24°C', N / 2, 280, '#9aa5ad'); g.fillStyle = '#2d7fc4'; g.fillRect(170, 330, 120, 14); g.strokeStyle = '#56626b'; g.lineWidth = 3; g.strokeRect(168, 328, 176, 18); }
    else { g.fillStyle = '#e9e4d8'; g.fillRect(0, 0, N, N); g.fillStyle = '#9fc6da'; g.beginPath(); g.moveTo(0, 0); g.lineTo(120, 0); g.quadraticCurveTo(150, 250, 90, 512); g.lineTo(0, 512); g.fill(); const rd = (w, col, p) => { g.strokeStyle = col; g.lineWidth = w; g.lineCap = g.lineJoin = 'round'; g.beginPath(); p.forEach((q, i) => i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1])); g.stroke(); };
      for (let i = 0; i < 9; i++) { rd(9, '#ffffff', [[130, 60 + i * 52], [520, 20 + i * 56]]); rd(9, '#ffffff', [[165 + i * 44, 0], [140 + i * 48, 512]]); } g.fillStyle = '#b9d6a2'; g.fillRect(330, 268, 62, 44); rd(20, '#f3c04f', [[260, 420], [282, 250], [420, 225], [520, 212]]); rd(9, '#2a7de1', [[262, 400], [282, 250], [400, 229]]);
      g.fillStyle = '#1b2025'; g.beginPath(); g.moveTo(262, 372); g.lineTo(278, 414); g.lineTo(262, 404); g.lineTo(246, 414); g.fill(); g.fillStyle = '#12171bee'; g.fillRect(0, 128, 512, 34); g.fillRect(0, 352, 92, 40); F(20); tx('12:47', 256, 146); F(15, 400); tx('24°C', 460, 146, '#b9c3ca'); F(18); tx('250 m', 48, 372); }
    const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.offset.set(.5, .5); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return C[kind] = t;
  }
  /* small tiling textures, drawn here: height fields turned into normal maps */
  static texture(T, kind) {
    const C = CarRig._tex || (CarRig._tex = {}); if (C[kind] !== undefined) return C[kind]; if (typeof document === 'undefined') return C[kind] = null;
    const N = kind === 'fabric' || kind === 'leather' || kind === 'carpet' ? 256 : 128, H = new Float32Array(N * N); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
    const cells = n => { const p = []; for (let i = 0; i < n; i++) p.push([rnd() * N, rnd() * N, rnd()]); return p; }, wrap = d => { d = Math.abs(d); return d > N / 2 ? N - d : d; }; let k = .6;
    const f2 = (p) => { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let a = 1e9, b = 1e9; for (const q of p) { const d = Math.hypot(wrap(q[0] - x), wrap(q[1] - y)); if (d < a) { b = a; a = d; } else if (d < b) b = d; } H[y * N + x] = Math.min(1, (b - a) / 3.2); } };
    if (kind === 'leather') { f2(cells(330)); k = .5; } else if (kind === 'grain') { f2(cells(260)); k = .28; }
    else if (kind === 'fabric') { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = x / 8, v = y / 8, o = (Math.floor(u) + Math.floor(v)) & 1; H[y * N + x] = (o ? Math.sin((u % 1) * Math.PI) : Math.sin((v % 1) * Math.PI)) * .9 + rnd() * .25; } k = .8; }
    else if (kind === 'carpet') { for (let i = 0; i < N * N; i++) H[i] = 0; for (const q of cells(5200)) { const x = Math.floor(q[0]), y = Math.floor(q[1]); for (let j = 0; j < 4; j++) H[((y + j) % N) * N + (x + (q[2] > .5 ? j : 0)) % N] = q[2]; } k = 1.1; }
    else if (kind === 'brushed') { for (let y = 0; y < N; y++) { const a = rnd(); for (let x = 0; x < N; x++) H[y * N + x] = a * .5 + rnd() * .08; } k = .16; }
    else if (kind === 'cast') { for (let i = 0; i < N * N; i++) H[i] = rnd() * .5; for (const q of cells(420)) H[Math.floor(q[1]) * N + Math.floor(q[0])] = q[2] * 1.4; k = .45; }
    else if (kind === 'foil') { f2(cells(70)); k = .35; } else if (kind === 'fins') { for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) H[y * N + x] = (y % 16 < 3 ? 1.4 : (x + (y % 16)) % 6 < 3 ? .8 : 0); k = 1; }
    const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d'), im = g.createImageData(N, N), at = (x, y) => H[((y + N) % N) * N + (x + N) % N];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = (at(x - 1, y) - at(x + 1, y)) * 1.2, b = (at(x, y + 1) - at(x, y - 1)) * 1.2, l = Math.hypot(a, b, 1), i = (y * N + x) * 4; im.data[i] = (a / l * .5 + .5) * 255; im.data[i + 1] = (b / l * .5 + .5) * 255; im.data[i + 2] = (1 / l * .5 + .5) * 255; im.data[i + 3] = 255; }
    g.putImageData(im, 0, 0); const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 4; return C[kind] = { normal: t, k };
  }
  /* where a point of the car at rest is now: it rides on node `n` */
  _at(p, n, out) {
    out.copy(p); let o = n && n !== 'car' ? this.nodes[n] : null; if (!o) return out; out.sub(o.userData.P);
    while (o && o !== this.car) { out.applyQuaternion(this._q.copy(o.quaternion)).add(o.position); o = o.parent; } return out;
  }
  update() {
    const { L, track: TRACK, ratio: RATIO } = this.meta, T = this.T, S = this.state, N = this.nodes, st = S.steer, t = S.travel, w = ['FL', 'FR', 'RL', 'RR'];
    // Ackermann: both front wheels turn about one point on the rear axle's line
    const R = Math.abs(st) < 1e-4 ? 1e9 : L / Math.tan(st), dF = { FL: Math.atan(L / (R - TRACK / 2)), FR: Math.atan(L / (R + TRACK / 2)) }; this.ack = dF;
    ['FL', 'FR'].forEach((s, i) => { const k = this.king[s]; if (!k) return; const u = k.u; u.quaternion.setFromAxisAngle(k.axis, dF[s]); u.position.copy(u.userData.P).sub(k.bj).applyQuaternion(u.quaternion).add(k.bj); u.position.y += t[i];
      const r = Math.hypot(k.r.x, k.r.y), sg = Math.sign(k.r.x); const a1 = Math.asin(Math.max(-1, Math.min(1, (k.r.y + t[i]) / r))), a0 = Math.asin(k.r.y / r); k.arm.rotation.z = sg * (a1 - a0); u.position.x += sg * r * (Math.cos(a1) - Math.cos(a0)); });
    ['L', 'R'].forEach((s, i) => { const b = N['stabilizer_' + s]; if (b) b.rotation.x = -Math.asin(Math.max(-.6, Math.min(.6, t[i] / .207))); });
    const th = [0, 0]; for (const a of this.trails) a.o.rotation.x = th[a.i - 2] = Math.asin(Math.max(-.6, Math.min(.6, t[a.i] / a.l)));
    for (const a of this.rides) { if (!a.r) { a.o.position.y = a.o.userData.pos0.y + t[a.i]; continue; } const l = Math.hypot(a.r.x, a.r.y), c = v => Math.asin(Math.max(-1, Math.min(1, v / l))); a.o.rotation.z = Math.sign(a.r.x) * (c(a.r.y + t[a.i]) - c(a.r.y)); }
    if (N.rear_axle && N.rear_axle.userData.solid) { const o = N.rear_axle; o.position.y = o.userData.pos0.y + (t[2] + t[3]) / 2; o.rotation.z = Math.atan2(t[2] - t[3], TRACK); }
    if (N.rear_beam) { N.rear_beam.rotation.x = (th[0] + th[1]) / 2; N.rear_beam.rotation.z = Math.atan2(t[2] - t[3], 1.12) * .5; }
    if (N['steering/rack'] && this.king.FL) { const p = this._v, q = N['steering/tie_rod_L'], a = this.aims.find(z => z.o === q); if (a) { this._at(a.b, 'upright_FL', p); const x1 = p.x - a.b.x; const b = this.aims.find(z => z.o === N['steering/tie_rod_R']); this._at(b.b, 'upright_FR', p); N['steering/rack'].position.x = N['steering/rack'].userData.pos0.x + (x1 + p.x - b.b.x) / 2; } }
    w.forEach((s, i) => { const o = N['wheel_' + s]; if (o) o.rotation.x = Array.isArray(S.spin) ? S.spin[i] : S.spin; });
    const val = { steer: st * RATIO, speed: S.speed * 3.6, rpm: S.rpm, brake: S.brakePedal, throttle: S.throttle, gear: S.gear, fan: S.fan || 0, prop: S.prop !== undefined ? S.prop : (Array.isArray(S.spin) ? (S.spin[2] + S.spin[3]) / 2 : S.spin) * 3.6, shift: S.shift !== undefined ? S.shift : [0, -.10, .10, .2][0] + (S.gear < 0 ? .08 : S.gear > 0 ? -.08 : 0), handbrake: S.handbrake || 0, engine: S.engine || 0, belt: S.engine || 0, wiper: S.wiper || 0, wiper_rear: S.wiperRear || 0 };
    for (const s of this.spins) { const x = s.o.userData; let v = val[s.k] || 0; if (x.map) { const m = x.map; v = m[2] + (m[3] - m[2]) * Math.max(0, Math.min(1, (v - m[0]) / (m[1] - m[0]))); } s.o.quaternion.setFromAxisAngle(s.axis, v * (x.ratio || 1)); }
    for (const h of this.hinges) h.o.quaternion.setFromAxisAngle(h.axis, (S.open[h.key] || 0) * h.max);
    for (const h of this.slides) { const k = S.open[h.key] || 0, u = Math.min(1, k / .18), v = Math.max(0, (k - .12) / .88); h.o.position.copy(h.o.userData.pos0); h.o.position.x += h.v.x * u; h.o.position.z += h.v.z * v; }       // out first, then along the side
    const A = new T.Vector3(), B = new T.Vector3();
    for (const a of this.aims) { this._at(a.a, a.ap, A); this._at(a.b, a.bp, B); const d = B.sub(A), l = d.length(); d.multiplyScalar(1 / l); a.o.quaternion.setFromUnitVectors(this._y, d);
      if (a.turn) a.o.quaternion.multiply(this._q.setFromAxisAngle(this._y, (Array.isArray(S.spin) ? S.spin[w.indexOf(a.turn)] : S.spin) * (d.x > 0 ? 1 : -1))); a.o.position.copy(A); if (a.stretch) a.o.scale.y = l / a.len; }
    if (this.exploded) for (const o of this.parts) o.position.add(this._v.copy(o.userData.offL).multiplyScalar(this.exploded));
    for (const n in this.mats) { const m = this.mats[n], k = m.userData.lamp; if (k && m.emissive) m.emissiveIntensity = (S.lamps[k] || 0) * (this.opt.glow || 2.6) * (m.userData.k || 1); }
  }
  /* taken apart: every part moves by its own way out (k 0..1); parts that ride on others keep only the difference */
  explode(k) {
    const T = this.T; if (!this._ex) { this._ex = 1; for (const n in this.nodes) { const o = this.nodes[n], x = o.userData; if (n === 'car') continue; x.outV = x.out ? new T.Vector3().fromArray(x.out) : null; }
      const up = o => { let p = o.parent; while (p && p !== this.car) { if (p.userData.outV) return p.userData.outV; p = p.parent; } return null; };
      for (const o of this.parts) { const v = o.userData.outV.clone(), p = up(o); if (p) v.sub(p); let q = o.parent; const Q = new T.Quaternion(); while (q && q !== this.car) { if (q.userData.q0) Q.premultiply(q.userData.q0); q = q.parent; } o.userData.offL = v.applyQuaternion(Q.invert()); } }
    for (const o of this.parts) if (!o.userData.a || o.userData.arm) if (!o.userData.spin && !o.userData.hinge) o.position.copy(o.userData.pos0); this.exploded = k; this.update();
  }
}
root.CarRig = CarRig; if (typeof module !== 'undefined') module.exports = CarRig;
})(typeof window !== 'undefined' ? window : globalThis);
