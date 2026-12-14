// „1,9 Milliarden Euro, die es nie gab“ (Wirecard, Stand 14.12.2026), erzählt zu Toms Stimme (Take 1, voice/words.json).
// Schwarzer Look nach dem Stilvorbild des Nutzers: graue 3D-Objekte auf Schwarz, Rot nur für das Wichtigste, riesige fette Titel in Weiß und Rot, schnelle harte Schnitte.
// Roter Faden: das Geld, das es nie gab (rote Spur nach Manila → leerer roter Tresor → roter Block, der aus dem DAX fällt). Keine Personen, keine Logos.
// Outro (Wunsch 14.12.2026, Idee 1): die Tresortür schließt sich, das rote Licht im Spalt wird zum Punkt von „function.“.
// v = Stimm-Zeit (voice/words.json). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render, ?clean blendet alle Texte aus.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920, PI = Math.PI, D2R = PI / 180;
const RED = 0xE01E2B, REDS = '#E01E2B', THUMB = Q.has('thumb');   // ?thumb: ohne Boden und Nebel, für das freigestellte Thumbnail-Motiv (thumbs/modell_render.mjs)
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, eo = t => 1 - Math.pow(1 - t, 3), sm = t => t * t * (3 - 2 * t), lerp = (a, b, u) => a + (b - a) * u;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const OUT0 = 83.2, END_V = 86.6;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));

// ------------------------------------------------------------------ Renderer, Materialien, Bühne
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.setClearColor(0, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const envTex = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 120);
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001));
const add = (p, g, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
function canvasTex(w, h, draw) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = THREE.SRGBColorSpace; return t;}
const F8 = s => `800 ${s}px "Inter Tight"`, P4 = s => `400 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`, P6 = s => `600 ${s}px Poppins`;
const T = (g, s, x, y, font, col, align = 'center', base = 'middle') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = base; g.fillText(s, x, y);};
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, Math.max(0.1, w), Math.max(0.1, h), r); g.fill();};
function stage(o = {}) {const sc = new THREE.Scene(); sc.environment = envTex; sc.environmentIntensity = o.env ?? 0.25;
  sc.add(new THREE.HemisphereLight(0xffffff, 0x18181c, o.hemi ?? 0.35));
  const key = new THREE.DirectionalLight(0xffffff, o.key ?? 2.6); key.position.set(-4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -0.0004;
  const e = o.sh ?? 5; Object.assign(key.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 40}); sc.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xdfe6ff, o.rim ?? 1.4); rim.position.set(5, 3, -6); sc.add(rim);
  if (o.fog && !THUMB) sc.fog = new THREE.Fog(0x08080a, o.fog[0], o.fog[1]);
  if (o.floor !== false && !THUMB) {const f = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-PI / 2), mat(o.floorCol ?? 0x101013, {roughness: o.floorRough ?? 0.4, metalness: 0.2})); f.receiveShadow = true; sc.add(f);}
  return {sc, key, rim};}
const look = (p, t) => {cam.position.copy(p); cam.lookAt(t); cam.updateMatrixWorld();};
const lerpV = (a, b, u) => a.clone().lerp(b, u);
const rnd = seed => {let x = seed >>> 0 || 1; return () => {x ^= x << 13; x >>>= 0; x ^= x >> 17; x ^= x << 5; x >>>= 0; return x / 4294967296;};};   // fester Zufall (gleich in jedem Bild)

// ------------------------------------------------------------------ 1 Globus: rote Spur Aschheim → Manila, Partnerfirmen in Asien, Flucht nach Moskau
function llv(lon, lat, r = 1) {const ph = (lon + 180) * D2R, th = (90 - lat) * D2R; return V3(-Math.cos(ph) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(ph) * Math.sin(th) * r);}
const AS = [11.71, 48.17], MA = [121.0, 14.6], DU = [55.27, 25.2], SG = [103.82, 1.35], MO = [37.62, 55.75];
async function globeScene() {const {sc, key} = stage({hemi: 0.25, key: 2.4, rim: 1.8, env: 0.18, floor: false}); key.position.set(-5, 6, 6); key.castShadow = false;
  const world = await (await fetch('./world.json')).json();
  const TW = 8192, TH = 4096, X = lo => (lo + 180) / 360 * TW, Y = la => (90 - la) / 180 * TH;
  const ringPath = (g, ring, off) => {let prev = null; ring.forEach(([lo, la], i) => {let l = lo; if (prev !== null) {while (l - prev > 180) l -= 360; while (prev - l > 180) l += 360;} prev = l; const x = X(l) + off, y = Y(la); if (i) g.lineTo(x, y); else g.moveTo(x, y);}); g.closePath();};
  const paint = (g, fill, stroke, lw, hi) => {for (const c of world.countries) {const col = hi(c); for (const ring of c.polys) for (const off of [0, -TW, TW]) {g.beginPath(); ringPath(g, ring, off); if (fill) {g.fillStyle = col || fill; g.fill();} if (stroke) {g.strokeStyle = stroke; g.lineWidth = lw; g.stroke();}}}};
  const map = canvasTex(TW, TH, (g, w, h) => {g.fillStyle = '#0c0c0f'; g.fillRect(0, 0, w, h); g.lineJoin = 'round';
    paint(g, '#c4c4c9', null, 0, c => c.name === 'Germany' ? REDS : null); paint(g, null, '#55555c', 2.2, () => null);
    for (const c of world.countries) if (c.name === 'Germany') for (const ring of c.polys) {g.beginPath(); ringPath(g, ring, 0); g.fillStyle = REDS; g.fill();}});
  const bump = canvasTex(2048, 1024, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.filter = 'blur(2px)'; g.scale(w / TW, h / TH); paint(g, '#fff', null, 0, () => null);}); bump.colorSpace = THREE.NoColorSpace;
  const G = new THREE.Group(); sc.add(G);
  G.add(new THREE.Mesh(new THREE.SphereGeometry(1, 256, 128), mat(0xffffff, {map, bumpMap: bump, bumpScale: 2.2, roughness: 0.78})));
  sc.add(new THREE.Mesh(new THREE.SphereGeometry(1.035, 128, 64), new THREE.ShaderMaterial({transparent: true, side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vP; void main(){vN=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*p;}',
    fragmentShader: 'varying vec3 vN; varying vec3 vP; void main(){float f=pow(clamp(1.0-abs(dot(normalize(-vP),vN)),0.,1.),5.0); gl_FragColor=vec4(vec3(0.55,0.57,0.62)*f*1.4,f);}'})));
  const arcPts = (A, B, h, t0 = 0, t1 = 1, n = 120) => {const va = llv(...A), vb = llv(...B), ax = new THREE.Vector3().crossVectors(va, vb).normalize(), ang = va.angleTo(vb), pts = [];
    for (let i = 0; i <= n; i++) {const t = t0 + (t1 - t0) * i / n; pts.push(va.clone().applyAxisAngle(ax, ang * t).multiplyScalar(1.004 + h * Math.sin(PI * t)));} return pts;};
  const tube = (pts, r, col) => {const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), Math.max(16, pts.length * 3), r, 10); const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({color: col})); G.add(m); return m;};
  const arcMain = tube(arcPts(AS, MA, 0.2, 0, 1, 220), 0.0065, RED);
  const flows = [tube(arcPts(DU, MA, 0.07), 0.0034, 0x9c9ca3), tube(arcPts(SG, MA, 0.04), 0.0034, 0x9c9ca3)];
  const dashes = []; {const N = 11; for (let i = 0; i < N; i++) dashes.push(tube(arcPts(AS, MO, 0.06, i / N, (i + 0.55) / N, 16), 0.0055, RED));}
  const dot = (P, col, r = 0.014) => {const v = llv(...P), basic = o => new THREE.MeshBasicMaterial({color: col, transparent: true, side: THREE.DoubleSide, depthWrite: false, ...o});
    const m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 16), new THREE.MeshBasicMaterial({color: col})); m.position.copy(v).multiplyScalar(1.006); G.add(m);
    const ring = new THREE.Mesh(new THREE.RingGeometry(r * 1.6, r * 2.15, 48), basic()); ring.position.copy(v).multiplyScalar(1.004); ring.lookAt(v.clone().multiplyScalar(2)); G.add(ring);
    const pulse = new THREE.Mesh(new THREE.RingGeometry(r * 1.6, r * 2.15, 48), basic()); pulse.position.copy(ring.position); pulse.quaternion.copy(ring.quaternion); G.add(pulse);
    return {m, ring, pulse, v};};
  const D = {AS: dot(AS, RED), MA: dot(MA, RED), DU: dot(DU, 0xb4b4ba, 0.012), SG: dot(SG, 0xb4b4ba, 0.012), MO: dot(MO, RED)};
  const show = (d, a, p = -1) => {d.m.visible = d.ring.visible = a > 0; d.m.scale.setScalar(Math.max(0.001, a)); d.ring.material.opacity = 0.9 * a;
    d.pulse.visible = p > 0 && p < 1; d.pulse.scale.setScalar(1 + 1.8 * p); d.pulse.material.opacity = 1 - p;};
  const face = (lon0, lat0) => {const v0 = llv(lon0, 0); G.rotation.set(lat0 * D2R, Math.atan2(-v0.x, v0.z), 0); G.updateMatrixWorld(true);};
  const draw = (m, u) => {m.visible = u > 0.002; m.geometry.setDrawRange(0, Math.floor(m.geometry.index.count * u / 3) * 3);};
  let LBL = [];
  function set(mode, v) {LBL = [];
    if (mode === 'hook') {const u = eio(seg(v, -0.15, 5.22)); face(lerp(52, 72, u), lerp(36, 28, u)); look(V3(0, 0.42, lerp(7.9, 7.45, u)), V3(0, 0.42, 0));
      const a = eio(seg(v, 0.45, 4.3)); draw(arcMain, a); show(D.AS, 1); show(D.MA, a > 0.985 ? 1 : 0, seg(v, 4.3, 5.1));
      flows.forEach(f => draw(f, 0)); dashes.forEach(f => f.visible = false); show(D.DU, 0); show(D.SG, 0); show(D.MO, 0);
      LBL.push(['Aschheim', D.AS.v, sm(seg(v, 0.5, 0.9))], ['Manila', D.MA.v, sm(seg(v, 4.25, 4.6))]);}
    else if (mode === 'asia') {const u = eio(seg(v, 20.28, 26.27)); face(lerp(84, 89, u), lerp(21, 18, u)); look(V3(0, 0.36, lerp(7.0, 6.6, u)), V3(0, 0.36, 0));
      draw(arcMain, 1); show(D.AS, 1); const pa = sm(seg(v, 21.5, 21.85)); show(D.DU, pa, seg(v, 21.5, 22.3)); show(D.SG, pa, seg(v, 21.6, 22.4));
      flows.forEach(f => draw(f, eio(seg(v, 22.25, 23.2)))); show(D.MA, 1, seg(v, 23.3, 24.2)); dashes.forEach(f => f.visible = false); show(D.MO, 0);
      LBL.push(['Dubai', D.DU.v, pa], ['Singapur', D.SG.v, pa], ['Manila', D.MA.v, 1]);}
    else {const u = eio(seg(v, 71.16, 76.05)); face(lerp(18, 24, u), lerp(22, 25, u)); look(V3(0, 0.6, lerp(6.0, 5.65, u)), V3(0, 0.6, 0));
      draw(arcMain, 0); show(D.MA, 0); flows.forEach(f => draw(f, 0)); show(D.DU, 0); show(D.SG, 0); show(D.AS, 1);
      const d = seg(v, 72.55, 73.35); dashes.forEach((f, i) => f.visible = d * dashes.length > i + 0.5); show(D.MO, d > 0.97 ? 1 : 0, seg(v, 75.0, 75.9));
      LBL.push(['Aschheim', D.AS.v, 1], ['Moskau', D.MO.v, d > 0.97 ? sm(seg(v, 73.3, 73.6)) : 0]);}}
  // Bildschirmposition der Beschriftungen (nur auf der sichtbaren Seite)
  const labels = () => LBL.map(([s, v, a]) => {const p = G.localToWorld(v.clone().multiplyScalar(1.01)), n = p.clone().normalize(), vis = n.dot(cam.position.clone().sub(p).normalize());
    const q = p.clone().project(cam); return [s, (q.x + 1) / 2 * W, (1 - q.y) / 2 * H, a * sm(seg(vis, 0.15, 0.4))];});
  return {sc, set, labels};}

// ------------------------------------------------------------------ 2 Tresor mit rotem Innenlicht (Hook und Outro)
function safeScene() {const {sc, key} = stage({hemi: 0.18, key: 2.0, rim: 2.2, env: 0.35, fog: [12, 26], floorRough: 0.32}); key.position.set(-3, 8, 4);
  const fill = new THREE.DirectionalLight(0xe8ecff, 1.1); fill.position.set(5, 3, 7); sc.add(fill);
  const steel = mat(0x8c8d93, {roughness: 0.38, metalness: 0.75}), steelD = mat(0x55565c, {roughness: 0.45, metalness: 0.7}), inner = mat(0x2a2a2e, {roughness: 0.8});
  const S = new THREE.Group(); sc.add(S); S.rotation.y = -0.3;
  const BW = 1.5, BH = 1.9, BD = 1.35, TT = 0.16, y0 = 0.14;
  add(S, rbox(BW + 0.06, 0.14, BD + 0.06, 0.03), steelD, 0, 0.07, 0);
  add(S, rbox(BW, TT, BD, 0.03), steel, 0, y0 + TT / 2, 0); add(S, rbox(BW, TT, BD, 0.03), steel, 0, y0 + BH - TT / 2, 0);
  add(S, rbox(TT, BH, BD, 0.03), steel, -BW / 2 + TT / 2, y0 + BH / 2, 0); add(S, rbox(TT, BH, BD, 0.03), steel, BW / 2 - TT / 2, y0 + BH / 2, 0);
  add(S, rbox(BW, BH, TT, 0.03), steel, 0, y0 + BH / 2, -BD / 2 + TT / 2);
  add(S, new THREE.PlaneGeometry(BW - 2 * TT, BH - 2 * TT), mat(0x2b1214, {roughness: 0.9, emissive: RED, emissiveIntensity: 0.16}), 0, y0 + BH / 2, -BD / 2 + TT + 0.002);
  add(S, rbox(BW - 2 * TT - 0.02, 0.04, BD - TT - 0.08, 0.01), inner, 0, y0 + BH * 0.52, 0.02);
  const glow = new THREE.PointLight(RED, 6, 2.4, 1.6); glow.position.set(0, y0 + BH - TT - 0.12, 0.0); S.add(glow);
  const glow2 = new THREE.PointLight(RED, 3, 2.0, 1.6); glow2.position.set(0, y0 + BH * 0.3, 0.1); S.add(glow2);
  for (const [w, h, x, y] of [[BW, 0.05, 0, y0 + BH - 0.025], [BW, 0.05, 0, y0 + 0.025], [0.05, BH, -BW / 2 + 0.025, y0 + BH / 2], [0.05, BH, BW / 2 - 0.025, y0 + BH / 2]]) add(S, rbox(w, h, 0.04, 0.01), steelD, x, y, BD / 2 + 0.01);
  const hinge = new THREE.Group(); hinge.position.set(-BW / 2, y0 + BH / 2, BD / 2 + 0.035); S.add(hinge);
  const DW = BW - 0.04, DH = BH - 0.04, DT = 0.2, door = new THREE.Group(); door.position.set(DW / 2, 0, DT / 2); hinge.add(door);
  add(door, rbox(DW, DH, DT, 0.04), steel, 0, 0, 0); add(door, rbox(DW - 0.24, DH - 0.24, 0.03, 0.02), steelD, 0, 0, DT / 2 + 0.01);
  add(door, rbox(DW - 0.3, DH - 0.3, 0.06, 0.02), steelD, 0, 0, -DT / 2 - 0.03);
  for (let i = 0; i < 4; i++) add(door, new THREE.CylinderGeometry(0.035, 0.035, 0.16, 20).rotateZ(PI / 2), steel, DW / 2 - 0.05, -0.55 + i * 0.37, 0);
  const wheel = new THREE.Group(); wheel.position.set(0.1, 0, DT / 2 + 0.05); door.add(wheel);
  add(wheel, new THREE.TorusGeometry(0.2, 0.025, 16, 48), steel); add(wheel, new THREE.CylinderGeometry(0.05, 0.05, 0.08, 24).rotateX(PI / 2), steel);
  for (let k = 0; k < 3; k++) {const sp = add(wheel, new THREE.CylinderGeometry(0.014, 0.014, 0.4, 10), steel); sp.rotation.z = k * PI / 3;}
  add(door, new THREE.CylinderGeometry(0.09, 0.09, 0.05, 40).rotateX(PI / 2), steelD, 0.1, 0.46, DT / 2 + 0.03);
  // Spalt an der freien Türkante (für das Outro): oben und unten, in Weltkoordinaten
  const slitW = (y) => S.localToWorld(V3(BW / 2 - 0.03, y0 + BH / 2 + y, BD / 2 + 0.035 + DT));
  let outroCam = null;
  function set(open, mode, u, gl = 1) {hinge.rotation.y = -2.27 * open; wheel.rotation.z = -0.9 * open; glow.intensity = 6 * gl; glow2.intensity = 3 * gl;
    if (mode === 'hook') look(V3(lerp(0.6, 0.3, u), lerp(2.75, 2.6, u), lerp(16.0, 15.0, u)), V3(-0.52, 1.42, 0.4));
    else {if (!outroCam) outroCam = fitOutro(); look(outroCam.p.clone().lerp(outroCam.t, 0.03 * u), outroCam.t);}
    S.updateMatrixWorld(true);}
  // Kamera fürs Outro so wählen, dass der Spalt genau dort liegt, wo der Punkt von „function.“ hinkommt
  function fitOutro() {const r0 = hinge.rotation.y; hinge.rotation.y = 0; S.updateMatrixWorld(true); const mid = slitW(0), off = V3(0.55, 0.25, 11.5); let t = V3(0.1, 1.15, 0.3);
    for (let i = 0; i < 6; i++) {look(t.clone().add(off), t); const q = mid.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H, k = 2 * off.length() * Math.tan(13 * D2R) / H;
      t.x -= (OUTRO_DOT.x - px) * k * 0.95; t.y += (OUTRO_DOT.y - py) * k;}
    hinge.rotation.y = r0; S.updateMatrixWorld(true); return {p: t.clone().add(off), t};}
  const slit = () => {const a = slitW(DH / 2 - 0.06).project(cam), b = slitW(-DH / 2 + 0.06).project(cam); return [(a.x + 1) / 2 * W, (1 - a.y) / 2 * H, (b.x + 1) / 2 * W, (1 - b.y) / 2 * H];};
  return {sc, set, slit};}

// ------------------------------------------------------------------ 3 Fallblattanzeige: „URTEIL“ / „14 JAN“
function flapScene() {const {sc, key} = stage({hemi: 0.3, key: 2.0, rim: 1.4, env: 0.32, fog: [16, 34], sh: 4}); key.position.set(-3, 7, 8);
  const MW = 0.62, MH = 0.86, GP = 0.07, CH = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789', TX = {};
  for (const col of ['#f1f1f3', REDS]) for (const ch of CH) {const base = canvasTex(256, 356, (g, w, h) => {g.fillStyle = '#26262b'; g.fillRect(0, 0, w, h);
      if (ch !== ' ') {g.font = F8(268); g.fillStyle = col; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const m = g.measureText(ch); g.fillText(ch, w / 2, h / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);}});
    const top = base.clone(); top.repeat.set(1, 0.5); top.offset.set(0, 0.5); top.needsUpdate = true; const bot = base.clone(); bot.repeat.set(1, 0.5); bot.offset.set(0, 0); bot.needsUpdate = true;
    TX[col + ch] = {top, bot};}
  const B = new THREE.Group(); sc.add(B); B.position.y = 1.3;
  const rows = ['URTEIL', '14 JAN'], BWd = 6 * MW + 5 * GP + 0.42, BHd = 2 * MH + GP + 0.42;
  add(B, rbox(BWd, BHd, 0.34, 0.06), mat(0x1a1a1e, {roughness: 0.5, metalness: 0.35}), 0, 0, 0);
  for (const x of [-BWd / 2 + 0.5, BWd / 2 - 0.5]) {add(sc, new THREE.CylinderGeometry(0.05, 0.05, 1.3 - BHd / 2, 16), mat(0x3a3a40, {metalness: 0.5, roughness: 0.4}), x, (1.3 - BHd / 2) / 2, 0);
    add(sc, rbox(0.5, 0.05, 0.36, 0.02), mat(0x3a3a40, {metalness: 0.5, roughness: 0.4}), x, 0.025, 0);}
  const hp = new THREE.PlaneGeometry(MW - 0.05, MH / 2 - 0.014), hpB = hp.clone().rotateX(PI), M = [];
  const mm = () => new THREE.MeshStandardMaterial({map: TX['#f1f1f3 '].top, roughness: 0.55, metalness: 0.05});
  rows.forEach((word, r) => [...word].forEach((ch, c) => {const g = new THREE.Group(); g.position.set((c - 2.5) * (MW + GP), (0.5 - r) * (MH + GP), 0.172); B.add(g);
    add(g, rbox(MW, MH, 0.012, 0.02), mat(0x101013, {roughness: 0.6}), 0, 0, -0.004);
    const top = new THREE.Mesh(hp, mm()); top.position.set(0, MH / 4 + 0.004, 0.004); g.add(top);
    const bot = new THREE.Mesh(hp, mm()); bot.position.set(0, -MH / 4 - 0.004, 0.004); g.add(bot);
    const piv = new THREE.Group(); piv.position.set(0, 0, 0.011); g.add(piv);
    const ff = new THREE.Mesh(hp, mm()); ff.position.set(0, MH / 4 + 0.004, 0.001); piv.add(ff);
    const fb = new THREE.Mesh(hpB, mm()); fb.position.set(0, MH / 4 + 0.004, -0.001); piv.add(fb);
    for (const sx of [-1, 1]) add(g, new THREE.CylinderGeometry(0.012, 0.012, 0.03, 10).rotateZ(PI / 2), mat(0x55555c, {metalness: 0.6}), sx * (MW / 2 - 0.012), 0, 0.011);
    // Ablauf: ein paar zufällige Zeichen, dann das Ziel; Reihe 1 ab 7,25 s, Reihe 2 ab 7,45 s
    let s = (r * 13 + c * 7 + 3) % 26; const seq = []; for (let k = 0; k < 4 + ((c + r) % 3); k++) {seq.push(CH[1 + s]); s = (s * 7 + 5) % 26;} seq.push(ch);
    M.push({top, bot, piv, ff, fb, seq, t0: 7.25 + r * 0.2 + c * 0.075, col: r === 1 && c < 2 ? REDS : '#f1f1f3'});}));
  const FD = 0.085;
  function set(v) {for (const m of M) {const tx = (ch) => TX[(ch === ' ' ? '#f1f1f3' : m.col) + ch], k = Math.floor((v - m.t0) / FD);
      if (v < m.t0 || k >= m.seq.length) {const ch = v < m.t0 ? ' ' : m.seq[m.seq.length - 1]; m.top.material.map = tx(ch).top; m.bot.material.map = tx(ch).bot; m.piv.visible = false; continue;}
      const a = k === 0 ? ' ' : m.seq[k - 1], b = m.seq[k], f = (v - m.t0) / FD - k;
      m.top.material.map = tx(b).top; m.bot.material.map = tx(a).bot; m.ff.material.map = tx(a).top; m.fb.material.map = tx(b).bot; m.piv.visible = true; m.piv.rotation.x = PI * f * f;}
    const u = eio(seg(v, 7.12, 10.95)); look(V3(lerp(-2.2, -1.5, u), lerp(2.3, 2.1, u), lerp(20.5, 19.2, u)), V3(0.0, 1.32, 0));}
  return {sc, set, flips: M.map(m => m.t0)};}

// ------------------------------------------------------------------ 4 Kartenterminal mit roter Karte
function termScene() {const {sc, key} = stage({hemi: 0.25, key: 2.4, rim: 1.8, env: 0.38, fog: [9, 20], sh: 2.5}); key.position.set(-2.5, 7, 3.5);
  const Tm = new THREE.Group(); sc.add(Tm); Tm.rotation.y = 0.32;
  const body = mat(0x8a8a90, {roughness: 0.42, metalness: 0.3}), keyM = mat(0xb9b9bf, {roughness: 0.5}), dark = mat(0x111114, {roughness: 0.3, metalness: 0.2});
  add(Tm, rbox(1.0, 0.16, 1.9, 0.07), body, 0, 0.08, 0);
  add(Tm, rbox(0.86, 0.012, 0.7, 0.03), dark, 0, 0.162, -0.47);
  const scrTex = s => canvasTex(780, 600, (g, w, h) => {g.fillStyle = '#0b0b0e'; g.fillRect(0, 0, w, h);
    if (s === 0) {g.strokeStyle = '#e8e8ec'; g.lineWidth = 16; g.lineCap = 'round'; for (let k = 0; k < 3; k++) {g.beginPath(); g.arc(w / 2 - 80, 240, 50 + k * 48, -0.6, 0.6); g.stroke();} T(g, 'Karte bitte', w / 2, 470, P5(66), '#e8e8ec');}
    else {g.strokeStyle = '#ffffff'; g.lineWidth = 30; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(w / 2 - 95, 230); g.lineTo(w / 2 - 25, 300); g.lineTo(w / 2 + 110, 150); g.stroke(); T(g, 'BEZAHLT', w / 2, 465, F8(92), '#ffffff');}});
  const S0 = scrTex(0), S1 = scrTex(1);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.78, 0.6).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: S0})); scr.position.set(0, 0.169, -0.47); Tm.add(scr);
  for (let r = 0; r < 4; r++) for (let c = 0; c < 3; c++) add(Tm, rbox(0.22, 0.045, 0.13, 0.02), keyM, (c - 1) * 0.27, 0.172, 0.08 + r * 0.19);
  add(Tm, rbox(0.62, 0.02, 0.04, 0.01), dark, 0, 0.115, 0.951);
  const card = new THREE.Group(); sc.add(card);
  add(card, rbox(0.86, 0.016, 0.54, 0.045), mat(RED, {roughness: 0.35, emissive: RED, emissiveIntensity: 0.05}));
  add(card, rbox(0.12, 0.006, 0.1, 0.012), mat(0xc9b68a, {metalness: 0.8, roughness: 0.3}), -0.22, 0.01, -0.06);
  card.traverse(o => o.castShadow = false);   // ein schwebender Schatten auf dem dunklen Boden wirkte wie eine dunkle Platte
  const SCR = Tm.localToWorld(V3(0, 0.169, -0.47));
  function set(v) {Tm.updateMatrixWorld(true); const sp = Tm.localToWorld(V3(0, 0.36, -1.1));
    const A = V3(2.9, 0.75, -0.7), Bp = sp, Cc = V3(2.9, 0.7, -1.1), a = eo(seg(v, 12.2, 13.25)), b = eio(seg(v, 13.9, 14.75));
    card.position.copy(lerpV(lerpV(A, Bp, a), Cc, b)); card.rotation.set(0, 0.32 + 0.5 * (1 - a) + 0.4 * b, (1 - a) * 0.35 + b * 0.3);
    card.visible = v > 12.1 && b < 0.999; scr.material.map = v >= 13.32 ? S1 : S0;
    const u = eio(seg(v, 10.95, 14.82)); look(V3(lerp(2.5, 2.2, u), lerp(5.3, 4.9, u), lerp(4.6, 4.2, u)), V3(0.1, 0.82, -0.2));}
  return {sc, set};}

// ------------------------------------------------------------------ 5 DAX als Raster grauer Blöcke, der rote ist Wirecard
function daxScene() {const {sc, key} = stage({hemi: 0.22, key: 2.6, rim: 1.6, env: 0.3, fog: [15, 25], floor: false, sh: 6}); key.position.set(-4, 9, 3);
  const cols = 6, rows = 5, s = 1.08, greys = [0xd6d6da, 0xc6c6cb, 0xb4b4ba, 0xcfcfd4], R0 = 2, C0 = 3; let red = null;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {const x = (c - (cols - 1) / 2) * s, z = (r - (rows - 1) / 2) * s, h = 0.36 + ((r * 7 + c * 3) % 4) * 0.05;
    const isRed = r === R0 && c === C0; const b = add(sc, rbox(0.92, h, 0.92, 0.07), isRed ? mat(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.08}) : mat(greys[(r + c) % 4], {roughness: 0.55}), x, h / 2, z);
    if (isRed) red = {b, h, x, z};}
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.84).rotateX(-PI / 2), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, map: canvasTex(512, 512, (g, w, h) => T(g, 'WIRECARD', w / 2, h / 2 + 6, F8(84), '#ffffff'))}));
  lbl.position.y = red.h / 2 + 0.003; red.b.add(lbl);
  const A = 0.5, FL = 0x0f0f12;
  {const sh = new THREE.Shape(); sh.moveTo(-30, -30); sh.lineTo(30, -30); sh.lineTo(30, 30); sh.lineTo(-30, 30); sh.closePath(); const hp = new THREE.Path();
    hp.moveTo(red.x - A, -red.z - A); hp.lineTo(red.x - A, -red.z + A); hp.lineTo(red.x + A, -red.z + A); hp.lineTo(red.x + A, -red.z - A); hp.closePath(); sh.holes.push(hp);
    const floor = new THREE.Mesh(new THREE.ShapeGeometry(sh).rotateX(-PI / 2), mat(FL, {roughness: 0.5})); floor.receiveShadow = true; sc.add(floor);
    const well = new THREE.Mesh(new THREE.BoxGeometry(2 * A, 2.4, 2 * A), new THREE.MeshStandardMaterial({color: 0x0b0b0d, roughness: 0.9, side: THREE.BackSide})); well.position.set(red.x, -1.2, red.z); well.receiveShadow = true; sc.add(well);}
  const lid = new THREE.Mesh(new THREE.PlaneGeometry(2 * A, 2 * A).rotateX(-PI / 2), mat(FL, {roughness: 0.5})); lid.position.set(red.x, 0, red.z); lid.receiveShadow = true; sc.add(lid);
  function set(mode, v) {
    if (mode === 'in') {lid.visible = true; const f = seg(v, 18.66, 19.3), y = f < 1 ? 2.6 * (1 - f * f) : 0, bo = Math.sin(PI * seg(v, 19.3, 19.48)) * 0.035;
      red.b.position.y = red.h / 2 + y + bo; red.b.rotation.set(0, 0, 0);
      const u = eio(seg(v, 18.6, 20.28)); look(V3(lerp(-3.4, -3.1, u), lerp(12.6, 12.1, u), lerp(11.0, 10.5, u)), V3(0.55, 1.1, -0.2));}
    else {lid.visible = false; const d = eio(seg(v, 59.9, 61.7)); red.b.position.y = red.h / 2 - d * (red.h * 0.82); red.b.rotation.z = 0.1 * d; red.b.rotation.x = -0.07 * d;
      const u = eio(seg(v, 56.04, 63.15)); look(V3(lerp(-3.6, -3.2, u), lerp(13.0, 12.2, u), lerp(11.4, 10.6, u)), V3(0.6, 1.0, -0.2));}}
  return {sc, set};}

// ------------------------------------------------------------------ 6 Papiere: Zeitung (Warnungen 2019), Bestätigungsvermerk (Testat), Bankbestätigung
function paperScene() {const {sc, key} = stage({hemi: 0.32, key: 2.3, rim: 1.2, env: 0.32, fog: [11, 24], sh: 2.6}); key.position.set(-2.5, 7, 3);
  const SW = 2.1, SD = 2.9, CW = 1050, CHh = 1450, wx = cx => (cx / CW - 0.5) * SW, wz = cy => (cy / CHh - 0.5) * SD;
  const INK = '#26262b', GR = '#8e8e95', LG = '#b4b4ba';
  const bars = (g, x, y, w, n, step = 26, hh = 10, col = LG) => {for (let k = 0; k < n; k++) rr(g, x, y + k * step, w * (k % 5 === 4 ? 0.6 : 1), hh, hh / 2, col);};
  const NEWS = canvasTex(CW, CHh, (g, w, h) => {g.fillStyle = '#e3e3e6'; g.fillRect(0, 0, w, h);
    rr(g, w / 2 - 270, 62, 540, 58, 6, INK); rr(g, 60, 150, w - 120, 4, 2, INK); rr(g, 60, 160, w - 120, 2, 1, INK); rr(g, 60, 176, 180, 10, 5, GR); rr(g, w - 240, 176, 180, 10, 5, GR);
    rr(g, 60, 222, 930, 50, 8, INK); rr(g, 60, 288, 640, 50, 8, INK);
    rr(g, 60, 400, 560, 330, 6, '#a7a7ad'); g.fillStyle = '#919197'; g.beginPath(); g.moveTo(60, 730); g.lineTo(250, 560); g.lineTo(380, 660); g.lineTo(470, 600); g.lineTo(620, 730); g.fill();
    bars(g, 650, 404, 340, 13); bars(g, 60, 760, 290, 24); bars(g, 380, 760, 290, 24); bars(g, 700, 760, 290, 24);});
  const TESTAT = canvasTex(CW, CHh, (g, w, h) => {g.fillStyle = '#e6e6e9'; g.fillRect(0, 0, w, h);
    T(g, 'Bestätigungsvermerk', 70, 130, F8(78), INK, 'left'); T(g, 'des unabhängigen Abschlussprüfers', 72, 200, P5(38), '#55555c', 'left'); T(g, 'Jahresabschluss 2019', 72, 248, P5(38), '#55555c', 'left');
    bars(g, 72, 320, 900, 8, 30, 11); rr(g, 72, 600, 906, 2, 1, GR);
    T(g, 'Treuhandkonten', 72, 668, P6(46), INK, 'left'); T(g, '1,9 Mrd. €', 978, 668, F8(54), INK, 'right'); rr(g, 72, 730, 906, 2, 1, GR);
    bars(g, 72, 790, 900, 9, 30, 11);
    rr(g, 72, 1240, 330, 3, 1.5, GR); T(g, 'Ort, Datum', 72, 1280, P5(30), '#6c6c73', 'left');
    g.strokeStyle = '#7d7d84'; g.lineWidth = 4; g.setLineDash([16, 12]); g.beginPath(); g.roundRect(520, 1100, 458, 170, 14); g.stroke(); g.setLineDash([]); T(g, 'Unterschrift', 749, 1310, P5(30), '#6c6c73');});
  const BANK = canvasTex(CW, CHh, (g, w, h) => {g.fillStyle = '#e6e6e9'; g.fillRect(0, 0, w, h);
    rr(g, 70, 70, 120, 120, 18, '#9c9ca3'); rr(g, 220, 92, 360, 32, 10, INK); rr(g, 220, 142, 240, 18, 9, GR);
    T(g, 'Saldenbestätigung', 70, 300, F8(76), INK, 'left'); T(g, 'Treuhandkonto', 72, 368, P5(40), '#55555c', 'left');
    bars(g, 72, 440, 900, 6, 30, 11); rr(g, 72, 640, 906, 2, 1, GR); T(g, 'Saldo', 72, 708, P6(46), INK, 'left'); rr(g, 640, 680, 338, 56, 8, INK); rr(g, 72, 770, 906, 2, 1, GR);
    bars(g, 72, 830, 900, 8, 30, 11);
    g.strokeStyle = '#3c3c44'; g.lineWidth = 5; g.lineCap = 'round'; g.beginPath(); g.moveTo(560, 1230); for (let k = 0; k <= 40; k++) {const x = 560 + k * 9; g.lineTo(x, 1230 - Math.sin(k * 0.9) * 26 - (k % 7) * 3);} g.stroke(); rr(g, 540, 1268, 420, 3, 1.5, GR);});
  // Stempel wie echte Stempelfarbe: Doppelrahmen, Text in den Rahmen eingepasst, Farbe mit Körnung, ungleichmäßiger Druck und ausgefranste Kanten (fester Zufall)
  const decalTex = (txt, wpx = 900, hpx = 272, seed = 11) => canvasTex(wpx, hpx, (g, w, h) => {const R = rnd(seed);
    g.strokeStyle = g.fillStyle = REDS; g.lineJoin = 'round';
    g.lineWidth = 15; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 24); g.stroke();
    g.lineWidth = 4.5; g.beginPath(); g.roundRect(36, 36, w - 72, h - 72, 14); g.stroke();
    let fs = 170; g.font = F8(fs); while (g.measureText(txt).width > w - 150 && fs > 30) {fs -= 2; g.font = F8(fs);}
    g.textAlign = 'center'; g.textBaseline = 'alphabetic'; const m = g.measureText(txt); g.fillText(txt, w / 2, h / 2 + (m.actualBoundingBoxAscent - m.actualBoundingBoxDescent) / 2);
    g.globalCompositeOperation = 'destination-out';
    const pr = g.createLinearGradient(0, 0, w, h * 0.4); pr.addColorStop(0, 'rgba(0,0,0,0.05)'); pr.addColorStop(0.55, 'rgba(0,0,0,0)'); pr.addColorStop(1, 'rgba(0,0,0,0.42)'); g.fillStyle = pr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2600; i++) {g.globalAlpha = 0.25 + 0.75 * R(); g.beginPath(); g.arc(R() * w, R() * h, 0.6 + 2.0 * R() * R(), 0, 2 * PI); g.fill();}
    for (let i = 0; i < 26; i++) {g.globalAlpha = 0.12 + 0.2 * R(); g.beginPath(); g.ellipse(R() * w, R() * h, 18 + 60 * R(), 6 + 16 * R(), R() * PI, 0, 2 * PI); g.fill();}
    for (let i = 0; i < 70; i++) {const e = R() < 0.5, x = e ? R() * w : (R() < 0.5 ? 14 : w - 14), y = e ? (R() < 0.5 ? 14 : h - 14) : R() * h; g.globalAlpha = 0.5 + 0.5 * R(); g.beginPath(); g.arc(x, y, 2 + 6 * R(), 0, 2 * PI); g.fill();}
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';});
  const mkSheet = (tex, x, z, ry) => {const gp = new THREE.Group(); gp.position.set(x, 0, z); gp.rotation.y = ry; sc.add(gp);
    add(gp, rbox(SW, 0.012, SD, 0.004), mat(0xcdcdd2, {roughness: 0.85}), 0, 0.006, 0);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(SW - 0.004, SD - 0.004).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: tex, roughness: 0.85})); top.position.y = 0.0125; top.receiveShadow = true; gp.add(top); return gp;};
  const decal = (gp, tex, w, d, cx, cy, rot = 0) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}));
    const pv = new THREE.Group(); pv.position.set(wx(cx), 0.0135, wz(cy)); pv.rotation.y = rot; pv.add(m); gp.add(pv); return pv;};
  const P = {news: mkSheet(NEWS, 0, 0, 0.06), testat: mkSheet(TESTAT, 0, 0, -0.05), bank: mkSheet(BANK, 0, 0, 0.05)};
  // rote Unterstreichung unter der Schlagzeile (wächst von links), Stempel, Kreuz, Rahmen
  const ul = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0, 0).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: RED, polygonOffset: true, polygonOffsetFactor: -2}));
  ul.position.set(wx(60), 0.0136, wz(362)); ul.scale.set(wx(990) - wx(60), 1, 0.018 * SD); P.news.add(ul);
  const stA = decal(P.news, decalTex('ANZEIGE'), 1.25, 0.38, 720, 1040, 0.14);
  const stG = decal(P.bank, decalTex('GEFÄLSCHT', 900, 272, 29), 1.36, 0.41, 560, 640, 0.12);
  const box = decal(P.testat, canvasTex(1000, 150, (g, w, h) => {g.strokeStyle = REDS; g.lineWidth = 12; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 22); g.stroke();}), wx(1000) - wx(0), 150 / CHh * SD, 525, 666);
  const cross = decal(P.testat, canvasTex(500, 200, (g, w, h) => {g.strokeStyle = REDS; g.lineWidth = 22; g.lineCap = 'round'; g.beginPath(); g.moveTo(40, 26); g.lineTo(w - 40, h - 26); g.moveTo(w - 40, 26); g.lineTo(40, h - 26); g.stroke();}),
    wx(500) - wx(0), 200 / CHh * SD, 749, 1185);
  const stamp = (pv, t0, v) => {const s = seg(v, t0, t0 + 0.16); pv.visible = s > 0; const k = 1 + 0.4 * (1 - eo(s)); pv.scale.set(k, 1, k); pv.children[0].material.opacity = 0.92 * Math.min(1, s * 1.8);};
  function set(mode, v) {for (const k in P) P[k].visible = k === mode.split(':')[0];
    if (mode === 'news') {ul.scale.x = Math.max(0.0001, (wx(990) - wx(60)) * eio(seg(v, 29.7, 30.5))); stA.visible = false;
      const u = eio(seg(v, 26.27, 30.9)), t = V3(0.02, 0, lerp(-0.3, -0.24, u)); look(t.clone().add(V3(0.6, 10.4, 6.0).multiplyScalar(lerp(1, 0.94, u))), t);}
    else if (mode === 'news:stamp') {ul.scale.x = wx(990) - wx(60); stamp(stA, 35.25, v);
      const u = eio(seg(v, 34.56, 36.9)), t = V3(0.12, 0, lerp(-0.34, -0.3, u)); look(t.clone().add(V3(1.9, 8.9, 5.0).multiplyScalar(lerp(1, 0.95, u))), t);}
    else if (mode === 'testat') {const c = seg(v, 40.62, 40.8), b = sm(seg(v, 42.0, 42.3)); cross.visible = c > 0; cross.scale.setScalar(1 + 0.4 * (1 - eo(c))); cross.children[0].material.opacity = 0.95 * Math.min(1, c * 1.8);
      box.visible = b > 0; box.children[0].material.opacity = b;
      const u = eio(seg(v, 36.9, 44.66)), t = V3(0.0, 0, lerp(-0.33, -0.3, u)); look(t.clone().add(V3(0.5, 10.4, 6.0).multiplyScalar(lerp(1.08, 1.0, u))), t);}
    else {stamp(stG, 50.28, v); const u = eio(seg(v, 47.06, 51.15)), t = V3(0.02, 0, lerp(-0.3, -0.24, u)); look(t.clone().add(V3(-0.7, 10.4, 6.0).multiplyScalar(lerp(1, 0.94, u))), t);}}
  return {sc, set};}

// ------------------------------------------------------------------ 7 Gerichtssaal (grau, ohne Personen), die leere Anklagebank ist rot
function courtScene() {const {sc, key} = stage({hemi: 0.3, key: 2.3, rim: 1.6, env: 0.32, fog: [19, 38], sh: 3.4}); key.position.set(-3, 9, 5);
  const g1 = mat(0x9d9da3, {roughness: 0.55}), g2 = mat(0x76767d, {roughness: 0.6}), g3 = mat(0xbcbcc2, {roughness: 0.5}), gd = mat(0x2b2b30, {roughness: 0.6});
  add(sc, rbox(4.6, 0.1, 4.6, 0.03), gd, 0, 0.05, 0);
  add(sc, rbox(4.6, 2.3, 0.12, 0.03), mat(0x34343a, {roughness: 0.7}), 0, 1.25, -2.36);
  const chair = (p, x, y, z, ry, m = g2, hi = 0.55) => {const c = new THREE.Group(); c.position.set(x, y, z); c.rotation.y = ry; c.scale.setScalar(0.82); p.add(c);
    add(c, rbox(0.46, 0.07, 0.44, 0.02), m, 0, 0.46, 0); add(c, rbox(0.46, hi, 0.07, 0.02), m, 0, 0.5 + hi / 2, -0.2); add(c, new THREE.CylinderGeometry(0.035, 0.035, 0.42, 10), g1, 0, 0.21, 0);
    add(c, rbox(0.4, 0.03, 0.4, 0.01), g1, 0, 0.015, 0); return c;};
  // Richterbank: Podest, Pult mit Frontplatte, fünf hohe Stühle dahinter
  add(sc, rbox(3.6, 0.3, 1.0, 0.03), g2, 0, 0.25, -1.75);
  add(sc, rbox(3.5, 0.85, 0.08, 0.02), g3, 0, 0.825, -1.29); add(sc, rbox(3.6, 0.045, 0.52, 0.015), g1, 0, 1.27, -1.5);
  for (let i = 0; i < 5; i++) chair(sc, (i - 2) * 0.66, 0.4, -1.98, 0, g2, 1.0);
  for (let i = 0; i < 5; i++) add(sc, new THREE.CylinderGeometry(0.008, 0.008, 0.18, 8), g3, (i - 2) * 0.66 + 0.15, 1.38, -1.35);
  // Tische links (Anklage) und rechts (Verteidigung), schräg zur Mitte
  for (const sx of [-1, 1]) {const gT = new THREE.Group(); gT.position.set(sx * 1.55, 0.1, 0.1); gT.rotation.y = -sx * 0.5; sc.add(gT);
    add(gT, rbox(1.1, 0.62, 0.42, 0.02), g3, 0, 0.31, 0); add(gT, rbox(1.16, 0.035, 0.5, 0.01), g1, 0, 0.6375, 0);
    chair(gT, -0.28, 0, -0.5, 0); chair(gT, 0.28, 0, -0.5, 0);
    for (const dx of [-0.28, 0.28]) add(gT, new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8), g2, dx, 0.735, 0.08);}
  // Platz in der Mitte: kleiner Tisch und der leere rote Stuhl, Blick zur Richterbank
  add(sc, rbox(0.8, 0.62, 0.36, 0.02), g3, 0, 0.41, 0.55); add(sc, rbox(0.86, 0.035, 0.42, 0.01), g1, 0, 0.7375, 0.55);
  chair(sc, 0, 0.1, 1.02, PI, mat(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.06}), 0.62);
  // niedrige Schranke vorne
  for (let i = 0; i < 7; i++) add(sc, new THREE.CylinderGeometry(0.028, 0.028, 0.5, 10), g1, -2.1 + i * 0.7, 0.35, 2.0);
  add(sc, rbox(4.36, 0.045, 0.07, 0.02), g1, 0, 0.62, 2.0);
  function set(v) {const u = eio(seg(v, 63.15, 71.16)), t = V3(0, 1.05, -0.25); look(t.clone().add(V3(0.9, 8.2, 18.6).multiplyScalar(lerp(1, 0.94, u))), t);}
  return {sc, set};}

// ------------------------------------------------------------------ 8 Frage: drei gestapelte Blöcke „Vorstand“, „Prüfer“, „Aufsicht“
function blocksScene() {const {sc, key} = stage({hemi: 0.28, key: 2.5, rim: 1.6, env: 0.32, fog: [11, 24], sh: 3}); key.position.set(-3.5, 8, 5);
  const G = new THREE.Group(); G.rotation.y = 0.18; sc.add(G);
  const L = [['AUFSICHT', 2.7, 0xa3a3a9], ['PRÜFER', 2.5, 0xb6b6bb], ['VORSTAND', 2.3, 0xcacacf]], HH = 0.62, DD = 0.9, out = [];
  L.forEach(([txt, w, col], i) => {add(G, rbox(w, HH, DD, 0.06), mat(col, {roughness: 0.55}), 0, HH / 2 + i * HH, 0);
    const tx = c => canvasTex(1100, 240, (g, cw, ch) => T(g, txt, cw / 2, ch / 2 + 8, F8(170), c));
    const grey = tx('#2c2c31'), red = tx(REDS), lab = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.44), new THREE.MeshBasicMaterial({map: grey, transparent: true, depthWrite: false}));
    lab.position.set(0, HH / 2 + i * HH, DD / 2 + 0.003); G.add(lab); out.push({lab, grey, red});});
  function set(v) {const on = [79.55, 76.25, 76.78]; out.forEach((o, i) => o.lab.material.map = v >= on[i] ? o.red : o.grey);
    const u = eio(seg(v, 76.05, OUT0)); look(V3(lerp(-1.5, -1.25, u), lerp(2.9, 2.75, u), lerp(13.6, 12.7, u)), V3(0.1, 0.93, 0));}
  return {sc, set};}

// ------------------------------------------------------------------ Szenen und Schnittfolge (ein Wechsel in SHOTS ist ein harter Schnitt)
const OUTRO_DOT = {x: 0, y: 0};   // wird unten aus der Logo-Geometrie gesetzt
const globe = await globeScene(), safe = safeScene(), flap = flapScene(), term = termScene(), dax = daxScene(), paper = paperScene(), court = courtScene(), blocks = blocksScene(), empty = new THREE.Scene();
const C = {s2: 5.22, s3: 7.12, s4: 10.95, s5: 14.8, s6: 18.6, s7: 20.28, s8: 26.27, s9: 30.9, s10: 34.56, s11: 36.9, s12: 44.66, s13: 47.06, s14: 51.15, s15: 56.04, s16: 63.15, s17: 71.16, s18: 76.05};
const SHOTS = [
  [-1, v => (globe.set('hook', v), globe.sc)],                                          // Globus: Zähler bis 1,9 Mrd. €, rote Spur nach Manila
  [C.s2, v => (safe.set(eo(seg(v, 5.3, 6.25)), 'hook', seg(v, C.s2, C.s3), sm(seg(v, 5.4, 6.0))), safe.sc)],   // Tresor geht auf: leer
  [C.s3, v => (flap.set(v), flap.sc)],                                                  // Fallblattanzeige: Urteil am 14. Januar
  [C.s4, v => (term.set(v), term.sc)],                                                  // Kartenterminal
  [C.s5, () => empty],                                                                  // Balken: Börsenwert gegen die Deutsche Bank
  [C.s6, v => (dax.set('in', v), dax.sc)],                                              // roter Block setzt sich ins DAX-Raster
  [C.s7, v => (globe.set('asia', v), globe.sc)],                                        // Partnerfirmen in Asien, Treuhandkonten in Manila
  [C.s8, v => (paper.set('news', v), paper.sc)],                                        // Zeitung 2019
  [C.s9, () => empty],                                                                  // Leerverkaufsverbot
  [C.s10, v => (paper.set('news:stamp', v), paper.sc)],                                 // Stempel „Anzeige“
  [C.s11, v => (paper.set('testat', v), paper.sc)],                                     // Bestätigungsvermerk ohne Unterschrift
  [C.s12, () => empty],                                                                 // ein Viertel der Bilanz
  [C.s13, v => (paper.set('bank', v), paper.sc)],                                       // Bankbestätigung „gefälscht“
  [C.s14, () => empty],                                                                 // Kurssturz
  [C.s15, v => (dax.set('sink', v), dax.sc)],                                           // Insolvenz: der rote Block sinkt
  [C.s16, v => (court.set(v), court.sc)],                                               // Gerichtssaal
  [C.s17, v => (globe.set('moscow', v), globe.sc)],                                     // Flucht nach Moskau
  [C.s18, v => (blocks.set(v), blocks.sc)],                                             // Frage
  [OUT0, v => (safe.set(1 - eio(seg(v, OUT0 + 0.15, OUT0 + 1.15)), 'outro', seg(v, OUT0, END_V), 1), safe.sc)]];   // Outro: Tür schließt sich
const shotAt = v => {let k = 0; while (k < SHOTS.length - 1 && v >= SHOTS[k + 1][0]) k++; return k;};

// ------------------------------------------------------------------ Texte: riesiger Titel oben links (Zeilen erscheinen einzeln), graue Zeile, Untertitel, Quelle
const $ = id => document.getElementById(id), titleEl = $('title'), lineEl = $('line'), subEl = $('sub'), srcEl = $('src');
const w = (s, c, t) => [s, c, t];
const TITLES = [   // [von, bis, [[Text, 'w'|'r', erscheint], …], [[graue Zeile, ab], …], maximale Schriftgröße]
  [-1, C.s2, [w('1,9 Mrd. €', 'w', -0.6), w('in der Bilanz.', 'r', 3.3)], [['eines DAX-Konzerns', 3.75]]],
  [C.s2, C.s3, [w('Das Geld.', 'w', C.s2), w('Gab es nie.', 'r', 5.9)], []],
  [C.s4, C.s5, [w('Wirecard', 'w', C.s4), w('aus Aschheim.', 'r', 11.95)], [['wickelte Kartenzahlungen ab', 13.0]]],
  [C.s5, C.s6, [w('Mehr wert', 'w', C.s5), w('als die', 'w', C.s5), w('Deutsche Bank.', 'r', 17.9)], []],
  [C.s6, C.s7, [w('Aufstieg', 'w', C.s6), w('in den DAX.', 'r', 19.1)], [['September 2018', 19.1]]],
  [C.s7, 23.25, [w('Partnerfirmen', 'w', C.s7), w('in Asien.', 'r', 21.4)], []],
  [23.25, C.s8, [w('1,9 Mrd. €', 'w', 23.25), w('angeblich hier.', 'r', 23.3)], [['auf Treuhandkonten auf den Philippinen', 24.1]]],
  [C.s8, C.s9, [w('2019:', 'w', C.s8), w('erste Warnungen.', 'r', 29.7)], [['Recherchen der Financial Times', 28.5]]],
  [C.s9, C.s10, [w('Leerverkäufe', 'w', C.s9), w('verboten.', 'r', 31.85)], [['erstmals bei einer einzelnen Aktie · BaFin, Februar 2019', 32.4]]],
  [C.s10, C.s11, [w('Anzeige gegen', 'w', C.s10), w('Journalisten.', 'r', 35.25)], []],
  [C.s11, 40.55, [w('Juni 2020.', 'w', 37.0)], [['Die Prüfer von EY sehen sich den Abschluss an', 37.4]]],
  [40.55, C.s12, [w('Testat', 'w', 40.55), w('verweigert.', 'r', 40.62)], [['1,9 Mrd. € ließen sich nicht nachweisen', 42.0]]],
  [C.s12, C.s13, [w('Ein Viertel', 'w', C.s12), w('der Bilanz.', 'r', 45.2)], []],
  [C.s13, C.s14, [w('Laut den Banken:', 'w', C.s13), w('gefälscht.', 'r', 50.28)], [['Bankbestätigungen aus Manila', 47.7]]],
  [C.s14, 54.5, [w('Die Aktie.', 'w', C.s14 - 0.3)], []],
  [54.5, C.s15, [w('−97 %', 'r', 54.5), w('in einer Woche.', 'w', 54.75)], []],
  [C.s15, 60.6, [w('25. Juni 2020:', 'w', C.s15), w('Insolvenz.', 'r', 59.5)], []],
  [60.6, C.s16, [w('Als erster', 'w', 60.6), w('im DAX.', 'r', 61.3)], [['in der Geschichte des Index', 61.6]]],
  [C.s16, 68.2, [w('U-Haft', 'w', C.s16 - 0.3), w('seit 2020.', 'r', 64.9)], [['Ex-Vorstandschef Markus Braun', 63.7]]],
  [68.2, C.s17, [w('13 Jahre', 'r', 68.2), w('gefordert.', 'w', 68.5)], [['Anklage · Urteil am 14. Januar 2027', 68.6], ['Braun bestreitet alle Vorwürfe.', 69.45]]],
  [C.s17, C.s18, [w('Marsalek:', 'w', C.s17 - 0.3), w('geflohen.', 'r', 72.64)], [['soll unter falschem Namen in Moskau leben', 73.45]]],
  [C.s18, 79.5, [w('Jahrelang', 'w', C.s18 - 0.3), w('nicht erkannt.', 'r', 77.75)], [['Prüfer und Aufsicht', 76.3]]],
  [79.5, OUT0, [w('Wer trägt', 'w', 79.5), w('die Schuld?', 'r', 80.4)], [['Schreib es in die Kommentare', 81.56]]]];
const SRCS = [[-1, C.s3, 'Quellen: EY, Wirecard-Mitteilung vom 22.06.2020 · Modell vereinfacht'], [C.s3, C.s4, 'Quellen: dpa (t-online, Volksstimme) · Stand 14.12.2026'],
  [C.s4, C.s7, 'Quellen: Munich Startup, Deutsche Börse · Werte gerundet'], [C.s7, C.s8, 'Quellen: EY, LTO, Inquirer · Modell vereinfacht'],
  [C.s8, C.s11, 'Quellen: BaFin, Bloomberg, LTO, Bundestag-Drucksache 19/23268'], [C.s11, C.s14, 'Quellen: tt.com, cio.de, orf.at, Inquirer · Modell vereinfacht'],
  [C.s14, C.s16, 'Quellen: Börse Online, LTO · Kursverlauf vereinfacht'], [C.s16, C.s17, 'Quellen: beck-aktuell, Börsen-Zeitung · Stand 14.12.2026 · es gilt die Unschuldsvermutung'],
  [C.s17, C.s18, 'Quellen: ZDFheute, Irish Times (Recherchen von Spiegel, ZDF, The Insider)'], [C.s18, OUT0, 'Stand 14.12.2026 · Modell vereinfacht']];
const W_ = WORDS.filter(x => !x.text.startsWith('[') && !x.text.endsWith(']'));
const SUBS = (() => {const groups = ['1,9 Milliarden Euro.', 'Sie standen in der Bilanz', 'eines DAX-Konzerns,', 'und es hat sie nie gegeben.', 'Am 14. Januar soll das Urteil fallen.', 'So kam es dazu.',
  'Wirecard aus Aschheim bei München', 'wickelte Kartenzahlungen ab.', '2018 war die Firma an der Börse', 'mehr wert als die Deutsche Bank', 'und stieg in den DAX auf.',
  'Das Geld aus Geschäften', 'mit Partnerfirmen in Asien', 'lag angeblich auf Treuhandkonten', 'auf den Philippinen.', 'Schon Anfang 2019 berichtete', 'die Financial Times',
  'über Ungereimtheiten.', 'Die Finanzaufsicht verbot daraufhin', 'Wetten auf fallende Wirecard-Kurse', 'und zeigte Journalisten', 'der Zeitung an.', 'Im Juni 2020 verweigerten',
  'die Prüfer von EY das Testat,', 'denn die 1,9 Milliarden', 'ließen sich nicht nachweisen.', 'Das war ein Viertel', 'der gesamten Bilanz.', 'Die Banken auf den Philippinen',
  'erklärten, die Bestätigungen', 'seien gefälscht.', 'In einer Woche fiel die Aktie', 'von rund 100 Euro auf 2,50 Euro.', 'Am 25. Juni 2020', 'meldete Wirecard Insolvenz an,',
  'als erster DAX-Konzern überhaupt.', 'Ex-Chef Markus Braun sitzt seit 2020', 'in Untersuchungshaft,', 'die Anklage fordert 13 Jahre.', 'Er bestreitet alle Vorwürfe.',
  'Vorstand Jan Marsalek ist geflohen', 'und soll heute unter falschem Namen', 'in Moskau leben.', 'Prüfer und Aufsicht', 'haben das jahrelang nicht erkannt.',
  'Wer trägt für dich die größte Schuld?', 'Schreib es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
let curB = null, lastS = '', lastR = '', lastL = '';
function fitTitle(b) {titleEl.innerHTML = b[2].map(([t, c]) => `<div class="${c}">${t}</div>`).join(''); const mx = b[4] || 172; titleEl.style.fontSize = mx + 'px';
  const wMax = Math.max(...[...titleEl.children].map(d => d.getBoundingClientRect().width)); titleEl.style.fontSize = Math.min(mx, Math.floor(mx * 956 / wMax)) + 'px';
  lineEl.style.top = (titleEl.getBoundingClientRect().bottom + 24) + 'px';}
function texts(v) {
  const b = v < OUT0 ? TITLES.find(x => v >= x[0] && v < x[1]) : null; if (b !== curB) {curB = b; if (b) fitTitle(b); else titleEl.innerHTML = '';}
  if (b) [...titleEl.children].forEach((d, i) => {const a = eo(seg(v, b[2][i][2], b[2][i][2] + 0.2)); d.style.opacity = a; d.style.transform = `translateY(${((1 - a) * 28).toFixed(1)}px)`;});
  let ln = '', la = 0; if (b) for (const [s, t] of b[3]) if (v >= t) {ln = s; la = t;} if (ln !== lastL) {lastL = ln; lineEl.textContent = ln;} lineEl.style.opacity = ln ? eo(seg(v, la, la + 0.25)) : 0;
  // Zähler im Hook: 0,0 → 1,9 Mrd. €
  if (b === TITLES[0]) titleEl.children[0].textContent = (eo(seg(v, 0.05, 2.2)) * 1.9).toFixed(1).replace('.', ',') + ' Mrd. €';
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < OUT0 ? 1 : 0;
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = v < OUT0 ? 1 : 0;}

// ------------------------------------------------------------------ Große, minimalistische Datenvisualisierungen (2D) und Beschriftungen am Globus
const vz = $('viz'), vg = vz.getContext('2d');
function viz(v, k) {const g = vg; g.clearRect(0, 0, W, H);
  // Beschriftungen am Globus
  if ([0, 6, 16].includes(k)) for (const [s, x, y, a] of globe.labels()) if (a > 0.01) {g.save(); g.globalAlpha = a; g.shadowColor = 'rgba(0,0,0,.85)'; g.shadowBlur = 12; const rt = x > W - 260; T(g, s, rt ? x - 24 : x + 24, y - 20, P6(32), '#e2e2e6', rt ? 'right' : 'left'); g.restore();
    if (s === 'Moskau') {const q = back(seg(v, 75.1, 75.45)); if (q > 0) {g.save(); g.globalAlpha = Math.min(1, q); g.translate(x + 30, y - 96); g.scale(q, q); T(g, '?', 0, 0, F8(150), REDS); g.restore();}}}
  // A: Börsenwert im August 2018, Wirecard überholt die Deutsche Bank
  if (k === 4) {const X0 = 110, BW = 860, sc = val => BW * val / 22.5;
    g.globalAlpha = sm(seg(v, 14.85, 15.15)); T(g, '14. August 2018 · Börsenwert', X0, 880, P5(32), '#a9a9af', 'left');
    [[15.0, 'DEUTSCHE BANK', 'unter 21 Mrd. €', 20.9, '#8e8e95', '#c9c9ce', 1180], [15.35, 'WIRECARD', '21,3 Mrd. €', 21.3, REDS, '#ffffff', 980]].forEach(([t0, lab, txt, val, col, tc, y]) => {
      const u = eio(seg(v, t0, t0 + (lab === 'WIRECARD' ? 1.75 : 0.8))); g.globalAlpha = sm(seg(v, t0 - 0.15, t0 + 0.15));
      T(g, lab, X0, y, F8(48), tc, 'left'); T(g, txt, X0 + BW, y, F8(44), tc, 'right'); rr(g, X0, y + 38, BW, 66, 12, 'rgba(255,255,255,.07)'); rr(g, X0, y + 38, Math.max(12, sc(val) * u), 66, 12, col);});
    const m = sm(seg(v, 17.1, 17.4)); if (m > 0) {g.globalAlpha = m; const x = X0 + sc(20.9); for (let y = 1010; y < 1290; y += 22) rr(g, x - 2, y, 4, 12, 2, '#ffffff');}
    g.globalAlpha = 1;}
  // B: Leerverkaufsverbot: der fallende Kurs stößt an eine rote Schranke
  if (k === 8) {const pts = [[130, 860], [220, 905], [290, 880], [380, 960], [450, 940], [540, 1040], [610, 1020], [700, 1120]], d = eio(seg(v, 30.95, 31.9)), n = (pts.length - 1) * d;
    g.globalAlpha = sm(seg(v, 30.95, 31.2)); T(g, 'Wetten auf fallende Kurse', 130, 790, P5(34), '#a9a9af', 'left');
    g.strokeStyle = '#ffffff'; g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(...pts[0]); let tip = pts[0], dir = [1, 0];
    for (let i = 1; i <= Math.ceil(n); i++) {const f = Math.min(1, n - (i - 1)), a = pts[i - 1], b = pts[i], p = [lerp(a[0], b[0], f), lerp(a[1], b[1], f)]; g.lineTo(...p); tip = p; dir = [b[0] - a[0], b[1] - a[1]];} g.stroke();
    if (d > 0.02) {const L = Math.hypot(...dir), ux = dir[0] / L, uy = dir[1] / L; g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(tip[0] + ux * 34, tip[1] + uy * 34); g.lineTo(tip[0] - uy * 26 - ux * 6, tip[1] + ux * 26 - uy * 6); g.lineTo(tip[0] + uy * 26 - ux * 6, tip[1] - ux * 26 - uy * 6); g.fill();}
    const bq = eo(seg(v, 31.85, 32.15)); if (bq > 0) {g.globalAlpha = 1; rr(g, 770, lerp(560, 860, bq), 40, 440, 20, REDS); g.globalAlpha = sm(seg(v, 32.1, 32.4)); T(g, 'VERBOT', 790, 1350, F8(64), REDS);}
    g.globalAlpha = 1;}
  // C: ein Viertel der Bilanz
  if (k === 11) {const x = 380, y0 = 720, y1 = 1340, Hh = y1 - y0, a = eio(seg(v, 44.72, 45.25)), r = eio(seg(v, 45.2, 45.75));
    g.globalAlpha = sm(seg(v, 44.7, 44.95)); T(g, 'Bilanzsumme', x - 30, y1 - 20, P5(32), '#a9a9af', 'right'); T(g, '2019', x - 30, y1 + 22, P5(32), '#a9a9af', 'right');
    rr(g, x, y1 - Hh * 0.75 * a, 320, Hh * 0.75 * a, 10, '#77777e'); if (r > 0) rr(g, x, y0 + Hh * 0.25 * (1 - r) + 0, 320, Hh * 0.25 * r - 8, 10, REDS);
    const l = sm(seg(v, 45.6, 45.9)); g.globalAlpha = l; T(g, '1,9 Mrd. €', x + 350, y0 + Hh * 0.125 - 18, F8(60), REDS, 'left'); T(g, 'rund 25 %', x + 352, y0 + Hh * 0.125 + 38, P5(34), '#ffffff', 'left');
    g.globalAlpha = 1;}
  // D: Kurssturz in einer Woche, von rund 100 € auf 2,50 €
  if (k === 13) {const X0 = 140, X1 = 930, Y0 = 760, Y1 = 1320, val = [100, 40, 25, 15, 14, 12, 2.5], xs = i => X0 + (X1 - X0) * i / 6, ys = p => Y1 - (Y1 - Y0) * p / 100;
    g.globalAlpha = sm(seg(v, 51.15, 51.35)); rr(g, X0, Y1 + 18, X1 - X0, 3, 1.5, 'rgba(255,255,255,.45)'); T(g, '17.6.', X0, Y1 + 60, P5(30), '#a9a9af', 'left'); T(g, '25.6.2020', X1, Y1 + 60, P5(30), '#a9a9af', 'right');
    const d = eio(seg(v, 51.6, 55.0)), n = 6 * d; if (d > 0) {const path = []; for (let i = 0; i <= Math.ceil(n); i++) {const f = Math.min(1, n - (i - 1)); if (i === 0) path.push([xs(0), ys(val[0])]); else path.push([lerp(xs(i - 1), xs(i), f), lerp(ys(val[i - 1]), ys(val[i]), f)]);}
      g.fillStyle = 'rgba(224,30,43,.16)'; g.beginPath(); g.moveTo(path[0][0], Y1 + 18); path.forEach(p => g.lineTo(...p)); g.lineTo(path[path.length - 1][0], Y1 + 18); g.fill();
      g.strokeStyle = REDS; g.lineWidth = 11; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); path.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke();}
    const l1 = sm(seg(v, 53.25, 53.55)); g.globalAlpha = l1; g.fillStyle = '#fff'; g.beginPath(); g.arc(xs(0), ys(100), 12, 0, 2 * PI); g.fill(); T(g, 'rund 100 €', xs(0) + 28, ys(100) - 40, F8(46), '#ffffff', 'left');
    const l2 = sm(seg(v, 54.5, 54.8)); g.globalAlpha = l2; g.fillStyle = REDS; g.beginPath(); g.arc(xs(6), ys(2.5), 12, 0, 2 * PI); g.fill(); T(g, '2,50 €', xs(6), ys(12) - 74, F8(52), REDS, 'right');
    g.globalAlpha = 1;}}

// ------------------------------------------------------------------ Outro: Tür schließt sich, das rote Licht im Spalt schrumpft zum Punkt von „function.“
const endEl = $('end'), eg = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
eg.font = `500 ${LOGO_FS}px Poppins`; eg.letterSpacing = '-7px';
const LW = eg.measureText('function').width, DW_ = eg.measureText('.').width, DOT = eg.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let k = 0; k < 8; k++) LETX.push(LX + eg.measureText('function'.slice(0, k)).width);
OUTRO_DOT.x = DOTX; OUTRO_DOT.y = DOTY;
function outro(v) {const u = v - OUT0; eg.clearRect(0, 0, W, H); if (u < 0) return;
  const [ax, ay, bx, by] = safe.slit(), close = eio(seg(v, OUT0 + 0.15, OUT0 + 1.15));
  // Bild auf etwa 72 % abdunkeln, sobald die Tür zu ist
  eg.globalAlpha = 0.72 * sm(seg(u, 1.15, 1.6)); eg.fillStyle = '#060607'; eg.fillRect(0, 0, W, H); eg.globalAlpha = 1;
  // roter Lichtspalt: wird beim Schließen schmaler und heller, dann zieht er sich zum Punkt zusammen
  const g0 = seg(close, 0.8, 0.98), shrink = eio(seg(u, 1.2, 1.62));
  if (g0 > 0) {const cx = lerp((ax + bx) / 2, DOTX, shrink), cy = lerp((ay + by) / 2, DOTY, shrink), half = lerp(Math.abs(by - ay) / 2, DOTR, shrink), wd = lerp(5, DOTR * 2, shrink);
    eg.save(); eg.shadowColor = 'rgba(224,30,43,.95)'; eg.shadowBlur = lerp(36, 12, shrink); eg.fillStyle = REDS; eg.globalAlpha = Math.min(1, g0 * 1.3);
    eg.beginPath(); eg.roundRect(cx - wd / 2, cy - half, wd, half * 2, wd / 2); eg.fill(); eg.restore();}
  eg.font = `500 ${LOGO_FS}px Poppins`; eg.letterSpacing = '-7px'; eg.fillStyle = REDS; eg.textAlign = 'left'; eg.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 1.45 + i * 0.07, 1.9 + i * 0.07)); if (a <= 0) return; eg.save(); eg.globalAlpha = a; eg.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); eg.restore();});}

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
let lastK = -1;
function setT(v) {const k = shotAt(v), sc = SHOTS[k][1](v); window._sc = sc; lastK = k; texts(v); viz(v, k); outro(v); return sc;}
if (Q.has('clean')) ['ov', 'viz', 'shade', 'end'].forEach(id => $(id).style.display = 'none');
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]); window.FLIPS = flap.flips;
window.DBG = {renderer, cam, THREE, get scene() {return window._sc;}};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {const v = f / FPSQ - VO; renderer.render(setT(v), cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; renderer.render(setT(v0), cam);} window.ready = true;
