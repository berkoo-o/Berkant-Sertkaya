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
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '800 100px "Inter Tight"', '400 40px "Source Serif 4"', '600 40px "Source Serif 4"', '700 40px "Source Serif 4"',
  '400 40px "IBM Plex Mono"', '600 40px "IBM Plex Mono"'].map(f => document.fonts.load(f)));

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
const MONOF = (wt, px) => `${wt} ${px}px "IBM Plex Mono"`;
const F8 = s => `800 ${s}px "Inter Tight"`, P4 = s => `400 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`, P6 = s => `600 ${s}px Poppins`;
const T = (g, s, x, y, font, col, align = 'center', base = 'middle') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = base; g.fillText(s, x, y);};
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, Math.max(0.1, w), Math.max(0.1, h), r); g.fill();};
function stage(o = {}) {const sc = new THREE.Scene(); sc.environment = envTex; sc.environmentIntensity = o.env ?? 0.25;
  sc.add(new THREE.HemisphereLight(0xffffff, 0x18181c, o.hemi ?? 0.35));
  const key = new THREE.DirectionalLight(0xffffff, o.key ?? 2.6); key.position.set(-4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -0.0004;
  const e = o.sh ?? 5; Object.assign(key.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 40}); sc.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xdfe6ff, o.rim ?? 1.4); rim.position.set(5, 3, -6); sc.add(rim);
  if (o.fog && !THUMB) sc.fog = new THREE.Fog(0x08080a, o.fog[0], o.fog[1]);
  if (o.floor !== false && !THUMB) {const [r0, r1] = o.fade ?? [7, 19], fa = canvasTex(512, 512, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h / 2, 0, w / 2, h / 2, w / 2);
      gr.addColorStop(0, '#fff'); gr.addColorStop(r0 / 40, '#fff'); gr.addColorStop(Math.min(0.99, r1 / 40), '#000'); gr.addColorStop(1, '#000'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}); fa.colorSpace = THREE.NoColorSpace;
    const f = new THREE.Mesh(new THREE.PlaneGeometry(80, 80).rotateX(-PI / 2), mat(o.floorCol ?? 0x101013, {roughness: o.floorRough ?? 0.4, metalness: 0.2, alphaMap: fa, transparent: true})); f.receiveShadow = true; f.renderOrder = -1; sc.add(f);}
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
function safeScene() {const {sc, key} = stage({hemi: 0.18, key: 2.0, rim: 2.2, env: 0.35, fog: [12, 26], floorRough: 0.32, fade: [3.5, 11]}); key.position.set(-3, 8, 4);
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
function flapScene() {const {sc, key} = stage({hemi: 0.3, key: 2.0, rim: 1.4, env: 0.32, fog: [16, 34], sh: 4, fade: [4.5, 13]}); key.position.set(-3, 7, 8);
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
  {const hb = add(B, rbox(BWd, 0.36, 0.3, 0.05), mat(0x1a1a1e, {roughness: 0.5, metalness: 0.35}), 0, BHd / 2 + 0.24, 0);
    const ht = new THREE.Mesh(new THREE.PlaneGeometry(BWd - 0.3, 0.22), new THREE.MeshStandardMaterial({transparent: true, depthWrite: false, roughness: 0.5, emissive: 0xffffff, emissiveIntensity: 0.35,
      map: canvasTex(1600, 120, (g, w, h) => {let f = 64; g.font = P6(f); while (g.measureText('LANDGERICHT MÜNCHEN I  ·  STRAFSACHE WIRECARD').width > w - 60) {f -= 2; g.font = P6(f);} T(g, 'LANDGERICHT MÜNCHEN I  ·  STRAFSACHE WIRECARD', w / 2, h / 2 + 4, P6(f), '#d9d9de');})})); ht.position.set(0, BHd / 2 + 0.24, 0.152); B.add(ht);
    add(B, rbox(0.08, 0.06, 0.3, 0.02), mat(0x3a3a40, {metalness: 0.5, roughness: 0.4}), 0, BHd / 2 + 0.03, 0);}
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
function termScene() {const {sc, key} = stage({hemi: 0.25, key: 2.4, rim: 1.8, env: 0.38, fog: [9, 20], sh: 2.5, fade: [2.2, 7.5]}); key.position.set(-2.5, 7, 3.5);
  const Tm = new THREE.Group(); sc.add(Tm); Tm.rotation.y = 0.32;
  const body = mat(0x8a8a90, {roughness: 0.42, metalness: 0.3}), keyM = mat(0xb9b9bf, {roughness: 0.5}), dark = mat(0x111114, {roughness: 0.3, metalness: 0.2});
  add(Tm, rbox(1.0, 0.16, 1.9, 0.07), body, 0, 0.08, 0);
  add(Tm, rbox(0.86, 0.012, 0.7, 0.03), dark, 0, 0.162, -0.47);
  const scrTex = s => canvasTex(780, 600, (g, w, h) => {g.fillStyle = '#0b0b0e'; g.fillRect(0, 0, w, h);
    // Statuszeile: Empfang, Uhrzeit, Akku
    for (let k = 0; k < 4; k++) rr(g, 34 + k * 16, 52 - k * 9, 10, 12 + k * 9, 2, '#9a9aa0'); T(g, '14:08', w / 2, 46, P5(30), '#9a9aa0');
    g.strokeStyle = '#9a9aa0'; g.lineWidth = 3; g.strokeRect(w - 96, 30, 54, 26); rr(g, w - 92, 34, 38, 18, 2, '#9a9aa0'); rr(g, w - 40, 38, 5, 10, 1, '#9a9aa0'); rr(g, 30, 78, w - 60, 2, 1, '#2c2c32');
    if (s === 0) {g.strokeStyle = '#e8e8ec'; g.lineWidth = 16; g.lineCap = 'round'; for (let k = 0; k < 3; k++) {g.beginPath(); g.arc(w / 2 - 80, 240, 50 + k * 48, -0.6, 0.6); g.stroke();} T(g, 'Karte bitte', w / 2, 470, P5(66), '#e8e8ec');}
    else {g.strokeStyle = '#ffffff'; g.lineWidth = 30; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(w / 2 - 95, 230); g.lineTo(w / 2 - 25, 300); g.lineTo(w / 2 + 110, 150); g.stroke(); T(g, 'BEZAHLT', w / 2, 465, F8(92), '#ffffff');}});
  const S0 = scrTex(0), S1 = scrTex(1);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.78, 0.6).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: S0})); scr.position.set(0, 0.169, -0.47); Tm.add(scr);
  // Tastenfeld mit Beschriftung und eine Reihe Funktionstasten (grau abgestuft statt bunt)
  const KL = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '*', '0', '#', '×', '‹', '✓'];
  KL.forEach((t, i) => {const r = Math.floor(i / 3), c = i % 3, fn = r === 4, z = 0.02 + r * 0.172 + (fn ? 0.02 : 0);
    add(Tm, rbox(0.22, 0.045, 0.125, 0.02), fn ? mat([0x6a6a70, 0x9a9aa0, 0xd0d0d4][c], {roughness: 0.5}) : keyM, (c - 1) * 0.27, 0.172, z);
    const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.11).rotateX(-PI / 2), new THREE.MeshStandardMaterial({transparent: true, roughness: 0.6, depthWrite: false,
      map: canvasTex(200, 110, (g, w, h) => T(g, t, w / 2, h / 2 + 4, fn ? F8(64) : P6(66), fn && c === 0 ? '#e9e9ec' : '#3a3a40'))}));
    lab.position.set((c - 1) * 0.27, 0.1956, z); Tm.add(lab);});
  add(Tm, rbox(0.62, 0.02, 0.04, 0.01), dark, 0, 0.115, 0.951);
  const card = new THREE.Group(); sc.add(card);
  // Karte: rote Deckschichten, helle Kernschicht an der Kante, Chip mit Kontaktfeldern, geprägte Ziffern
  add(card, rbox(0.86, 0.006, 0.54, 0.045), mat(0xe6e3dc, {roughness: 0.6}));
  for (const y of [-0.0055, 0.0055]) add(card, rbox(0.86, 0.005, 0.54, 0.045), mat(RED, {roughness: 0.35, emissive: RED, emissiveIntensity: 0.05}), 0, y, 0);
  const chipT = canvasTex(240, 200, (g, w, h) => {g.fillStyle = '#d3bd86'; g.fillRect(0, 0, w, h); g.strokeStyle = '#8f7a48'; g.lineWidth = 6;
    g.strokeRect(10, 10, w - 20, h - 20); g.beginPath(); g.moveTo(w / 2, 10); g.lineTo(w / 2, h - 10); g.moveTo(10, h / 3); g.lineTo(w * 0.36, h / 3); g.moveTo(w * 0.64, h / 3); g.lineTo(w - 10, h / 3);
    g.moveTo(10, 2 * h / 3); g.lineTo(w * 0.36, 2 * h / 3); g.moveTo(w * 0.64, 2 * h / 3); g.lineTo(w - 10, 2 * h / 3); g.stroke(); g.strokeRect(w * 0.36, h * 0.3, w * 0.28, h * 0.4);});
  const chip = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.1).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: chipT, metalness: 0.75, roughness: 0.32})); chip.position.set(-0.22, 0.0085, -0.06); card.add(chip);
  const numT = canvasTex(800, 480, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); T(g, '5412  ••••  ••••  2018', 50, 370, MONOF(600, 50), '#d8d8d8', 'left', 'alphabetic');}); numT.colorSpace = THREE.NoColorSpace;
  const numM = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.48).rotateX(-PI / 2), new THREE.MeshStandardMaterial({roughness: 0.35, bumpMap: numT, bumpScale: 1.2,
    map: canvasTex(800, 480, (g, w, h) => {g.fillStyle = REDS; g.fillRect(0, 0, w, h); T(g, '5412  ••••  ••••  2018', 50, 370, MONOF(600, 50), '#f2c4c7', 'left', 'alphabetic');})}));
  numM.position.y = 0.0082; card.add(numM);
  card.traverse(o => o.castShadow = false);   // ein schwebender Schatten auf dem dunklen Boden wirkte wie eine dunkle Platte
  const SCR = Tm.localToWorld(V3(0, 0.169, -0.47));
  function set(v) {Tm.updateMatrixWorld(true); const sp = Tm.localToWorld(V3(0, 0.36, -1.1));
    const A = V3(2.9, 0.75, -0.7), Bp = sp, Cc = V3(2.9, 0.7, -1.1), a = eo(seg(v, 12.2, 13.25)), b = eio(seg(v, 13.9, 14.75));
    card.position.copy(lerpV(lerpV(A, Bp, a), Cc, b)); card.rotation.set(0, 0.32 + 0.5 * (1 - a) + 0.4 * b, (1 - a) * 0.35 + b * 0.3);
    card.visible = v > 12.1 && b < 0.999; scr.material.map = v >= 13.32 ? S1 : S0;
    const u = eio(seg(v, 10.95, 14.82)); look(V3(lerp(2.5, 2.2, u), lerp(5.3, 4.9, u), lerp(4.6, 4.2, u)), V3(0.1, 0.82, -0.2));}
  return {sc, set};}

// ------------------------------------------------------------------ 5 DAX als Raster grauer Blöcke, der rote ist Wirecard
function daxScene() {const {sc, key, rim} = stage({hemi: 0.22, key: 2.6, rim: 1.6, env: 0.3, fog: [15, 25], floor: false, sh: 6}); key.position.set(-4, 9, 3);
  const TILES = [], cols = 6, rows = 5, s = 1.08, greys = [0xd6d6da, 0xc6c6cb, 0xb4b4ba, 0xcfcfd4], R0 = 2, C0 = 3; let red = null;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {const x = (c - (cols - 1) / 2) * s, z = (r - (rows - 1) / 2) * s, h = 0.36 + ((r * 7 + c * 3) % 4) * 0.05;
    const isRed = r === R0 && c === C0; const m = isRed ? mat(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.08}) : mat(greys[(r + c) % 4], {roughness: 0.5 + 0.1 * ((r * 5 + c) % 3) / 2}); if (!isRed) TILES.push([m, greys[(r + c) % 4]]);
    const b = add(sc, rbox(0.92, h, 0.92, 0.07), m, x, h / 2, z);
    if (isRed) red = {b, h, x, z};}
  const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.84).rotateX(-PI / 2), new THREE.MeshBasicMaterial({transparent: true, depthWrite: false, map: canvasTex(512, 512, (g, w, h) => T(g, 'WIRECARD', w / 2, h / 2 + 6, F8(84), '#ffffff'))}));
  lbl.position.y = red.h / 2 + 0.003; red.b.add(lbl);
  const A = 0.5, FL = 0x0f0f12;
  {const sh = new THREE.Shape(); sh.moveTo(-30, -30); sh.lineTo(30, -30); sh.lineTo(30, 30); sh.lineTo(-30, 30); sh.closePath(); const hp = new THREE.Path();
    hp.moveTo(red.x - A, -red.z - A); hp.lineTo(red.x - A, -red.z + A); hp.lineTo(red.x + A, -red.z + A); hp.lineTo(red.x + A, -red.z - A); hp.closePath(); sh.holes.push(hp);
    const floor = new THREE.Mesh(new THREE.ShapeGeometry(sh).rotateX(-PI / 2), mat(FL, {roughness: 0.5})); floor.receiveShadow = true; sc.add(floor);
    const well = new THREE.Mesh(new THREE.BoxGeometry(2 * A, 2.4, 2 * A), new THREE.MeshStandardMaterial({color: 0x0b0b0d, roughness: 0.9, side: THREE.BackSide})); well.position.set(red.x, -1.2, red.z); well.receiveShadow = true; sc.add(well);}
  const lid = new THREE.Mesh(new THREE.PlaneGeometry(2 * A, 2 * A).rotateX(-PI / 2), mat(FL, {roughness: 0.5})); lid.position.set(red.x, 0, red.z); lid.receiveShadow = true; sc.add(lid);
  const rimM = new THREE.MeshStandardMaterial({color: RED, emissive: RED, emissiveIntensity: 0, roughness: 0.5}), rimG = new THREE.Group(); rimG.position.set(red.x, 0.004, red.z); sc.add(rimG);
  for (const [w_, d_, x_, z_] of [[2 * A + 0.06, 0.03, 0, -A - 0.015], [2 * A + 0.06, 0.03, 0, A + 0.015], [0.03, 2 * A, -A - 0.015, 0], [0.03, 2 * A, A + 0.015, 0]]) {const m = new THREE.Mesh(new THREE.BoxGeometry(w_, 0.008, d_), rimM); m.position.set(x_, 0, z_); rimG.add(m);}
  const pit = new THREE.PointLight(RED, 0, 3.2, 1.4); pit.position.set(red.x, -0.25, red.z); sc.add(pit);
  function set(mode, v) {
    // beim Absturz gehen die Lichter aus: dunkle Kacheln, rotes Licht aus dem Schacht (so bleibt auch der Titel lesbar)
    const dk = mode === 'in' ? 1 : 0.32; TILES.forEach(([m, c]) => m.color.setHex(c).multiplyScalar(dk)); sc.environmentIntensity = 0.3 * dk; key.intensity = 2.6 * dk; rim.intensity = 1.6 * dk;
    if (mode === 'in') {lid.visible = true; const f = seg(v, 18.66, 19.3), y = f < 1 ? 2.6 * (1 - f * f) : 0, bo = Math.sin(PI * seg(v, 19.3, 19.48)) * 0.035;
      red.b.position.y = red.h / 2 + y + bo; red.b.rotation.set(0, 0, 0);
      const u = eio(seg(v, 18.6, 20.28)); look(V3(lerp(-3.4, -3.1, u), lerp(12.6, 12.1, u), lerp(11.0, 10.5, u)), V3(0.55, 1.1, -0.2));}
    else {lid.visible = false; const q = seg(v, 59.55, 60.0), d = q * q, tail = eo(seg(v, 60.0, 61.2));   // fällt bei „Insolvenz“ schnell in den Schacht, Schlag bei 60,0 s
      red.b.position.y = red.h / 2 - d * (red.h + 0.05) - tail * 0.5; red.b.rotation.z = 0.06 * d; red.b.rotation.x = -0.04 * d;
      const gl = sm(seg(v, 59.95, 60.5)); rimM.emissiveIntensity = 1.6 * gl; pit.intensity = 9 * gl;
      const u = eio(seg(v, 56.04, 63.15)); look(V3(lerp(-2.2, -1.9, u), lerp(5.6, 5.1, u), lerp(6.1, 5.6, u)), V3(0.54, 0.0, 0.1));}}
  return {sc, set};}

// ------------------------------------------------------------------ 6 Papiere: Zeitung (Warnungen 2019), Bestätigungsvermerk (Testat), Bankbestätigung
function paperScene() {const {sc, key} = stage({hemi: 0.32, key: 2.3, rim: 1.2, env: 0.32, fog: [11, 24], sh: 2.6, fade: [2.6, 8]}); key.position.set(-2.5, 7, 3);
  const SW = 2.1, SD = 2.9, CW = 1050, CHh = 1450, wx = cx => (cx / CW - 0.5) * SW, wz = cy => (cy / CHh - 0.5) * SD;
  const INK = '#232327', GR = '#8e8e95', MID = '#55555c', SER = (wt, px) => `${wt} ${px}px "Source Serif 4"`, MONO = (wt, px) => `${wt} ${px}px "IBM Plex Mono"`;
  // Papier: leicht warmes Weiß mit Körnung und Fasern (fester Zufall), dieselbe Körnung als Relief
  const paperBase = (g, w, h, seed, tone = '#e8e7e3') => {const R = rnd(seed); g.fillStyle = tone; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}
    g.strokeStyle = 'rgba(0,0,0,0.04)'; g.lineWidth = 1; for (let i = 0; i < 160; i++) {const x = R() * w, y = R() * h, a = R() * PI; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 10 * Math.cos(a + 1), y + 10 * Math.sin(a + 1), x + 22 * Math.cos(a), y + 22 * Math.sin(a)); g.stroke();}};
  const GRAIN = canvasTex(512, 512, (g, w, h) => {const R = rnd(5); const im = g.createImageData(w, h); for (let k = 0; k < w * h; k++) {const q = 118 + R() * 20; im.data[4 * k] = im.data[4 * k + 1] = im.data[4 * k + 2] = q; im.data[4 * k + 3] = 255;} g.putImageData(im, 0, 0);});
  GRAIN.wrapS = GRAIN.wrapT = THREE.RepeatWrapping; GRAIN.repeat.set(3, 4); GRAIN.colorSpace = THREE.NoColorSpace;
  // Fließtext im Blocksatz aus echten Wörtern (fester Zufall); am Absatzende kurze Zeile
  const VOC = ('die der und das Unternehmen Konzern Zahlungen Bilanz Geschäft Partner Konten nach Angaben des Jahres 2019 Prüfung Umsatz Gewinn Treuhand Banken Asien Singapur Manila Aschheim Kunden ' +
    'Händler Abwicklung Kartenzahlungen Vorstand Aufsicht Anleger Aktie Kurs Millionen Milliarden Euro wurden hatte bisher jedoch zudem allerdings weiterhin offenbar laut Bericht Unterlagen Verträge ' +
    'Prüfer Abschluss Dokumente Transaktionen Tochterfirmen Drittpartner Geschäftsjahr Erlöse Forderungen Nachweise Saldo Bestätigung Einzelheiten Mitteilung Sprecher erklärte sagte zum im mit ' +
    'von für auf bei über als sich nicht noch auch eine einen einem sowie gegenüber zuletzt deutlich bislang zunächst Fragen Vorwürfe Hinweise Untersuchung Kanzlei Gutachten Zahlen').split(' ');
  const para = (g, x, y, w, n, font, lh, seed, col = '#4a4a50', last = 0.55) => {const R = rnd(seed); g.font = font; g.fillStyle = col; g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    for (let l = 0; l < n; l++) {const lw = l === n - 1 ? w * (last + 0.3 * R()) : w, ws = []; let tw = 0;
      while (true) {const wd = VOC[Math.floor(R() * VOC.length)], ww = g.measureText(wd).width; if (tw + ww + g.measureText(' ').width * ws.length > lw && ws.length) break; ws.push([wd, ww]); tw += ww;}
      const gap = l === n - 1 || ws.length < 2 ? g.measureText(' ').width : (lw - tw) / (ws.length - 1); let cx = x; for (const [wd, ww] of ws) {g.fillText(wd, cx, y + l * lh); cx += ww + gap;}}};
  const hline = (g, x, y, w, t, c) => {g.fillStyle = c; g.fillRect(x, y, w, t);};
  const fitS = (g, str, x, y, wt, px, maxW, col, align = 'left') => {let f = px; g.font = SER(wt, f); while (g.measureText(str).width > maxW && f > 10) {f -= 1; g.font = SER(wt, f);} T(g, str, x, y, SER(wt, f), col, align, 'alphabetic');};
  // Zeitungsseite (Wirtschaftsteil, ohne echten Zeitungsnamen): Rubrik, Schlagzeile, Rasterbild einer Kurskurve, drei Spalten Text
  const NEWS = canvasTex(CW, CHh, (g, w, h) => {paperBase(g, w, h, 3, '#e4e2dc');
    T(g, 'WIRTSCHAFT', 60, 84, SER(700, 40), INK, 'left', 'alphabetic'); T(g, 'Januar 2019', w - 60, 84, SER(400, 24), MID, 'right', 'alphabetic');
    hline(g, 60, 104, w - 120, 4, INK); hline(g, 60, 112, w - 120, 1.5, INK);
    T(g, 'UNTERNEHMEN · ZAHLUNGSDIENSTLEISTER', 60, 150, MONO(600, 18), MID, 'left', 'alphabetic');
    fitS(g, 'Fragen zum Asien-Geschäft', 60, 238, 700, 76, w - 130, INK); fitS(g, 'von Wirecard', 60, 318, 700, 76, w - 130, INK);
    fitS(g, 'Berichte über mögliche Unregelmäßigkeiten bei Tochterfirmen in Asien', 60, 386, 400, 30, w - 130, MID);
    // Rasterbild: Kurskurve aus Rasterpunkten, darunter Bildunterschrift
    const bx = 60, by = 420, bw = 560, bh = 320; g.fillStyle = '#d2d0ca'; g.fillRect(bx, by, bw, bh);
    const curve = xx => by + bh * (0.25 + 0.12 * Math.sin(xx / 40) + 0.45 * (xx / bw) ** 2.2);
    for (let yy = by + 4; yy < by + bh; yy += 9) for (let xx = bx + 4; xx < bx + bw; xx += 9) {const c = curve(xx - bx), d = yy > c ? 0.55 + 0.4 * (yy - c) / bh : 0.12 + 0.1 * ((xx * 7 + yy * 3) % 5) / 5;
      g.fillStyle = '#2a2a2f'; g.beginPath(); g.arc(xx, yy, 4.2 * Math.min(1, d), 0, 2 * PI); g.fill();}
    T(g, 'Kursverlauf der Aktie (Symbolbild)', bx, by + bh + 30, SER(400, 20), MID, 'left', 'alphabetic');
    para(g, 650, 440, 340, 13, SER(400, 19), 24.5, 41); hline(g, 635, 430, 1, 320, '#b9b7b1');
    // Initiale und drei Spalten
    T(g, 'S', 60, 860, SER(700, 108), INK, 'left', 'alphabetic');
    para(g, 140, 790, 210, 3, SER(400, 19), 24.5, 11, '#4a4a50', 1); para(g, 60, 864, 290, 22, SER(400, 19), 24.5, 12);
    hline(g, 365, 790, 1, 560, '#b9b7b1'); para(g, 380, 790, 290, 25, SER(400, 19), 24.5, 13);
    hline(g, 685, 790, 1, 560, '#b9b7b1'); para(g, 700, 790, 290, 8, SER(400, 19), 24.5, 14);
    T(g, 'Aktie unter Druck', 700, 1010, SER(600, 28), INK, 'left', 'alphabetic'); para(g, 700, 1050, 290, 16, SER(400, 19), 24.5, 15);
    hline(g, 60, 1380, w - 120, 1.5, INK); T(g, '17', w / 2, 1412, SER(400, 22), MID, 'center', 'alphabetic');});
  // Bestätigungsvermerk: nummerierte Abschnitte, Tabellenzeile mit den Treuhandkonten, leere Unterschriftslinie
  const TESTAT = canvasTex(CW, CHh, (g, w, h) => {paperBase(g, w, h, 7);
    T(g, 'Bestätigungsvermerk', 72, 140, SER(700, 70), INK, 'left', 'alphabetic'); T(g, 'des unabhängigen Abschlussprüfers', 74, 196, SER(400, 34), MID, 'left', 'alphabetic');
    T(g, 'An die Wirecard AG, Aschheim · Jahresabschluss 2019', 74, 244, SER(400, 26), MID, 'left', 'alphabetic');
    T(g, '1. Prüfungsurteil', 72, 330, SER(600, 30), INK, 'left', 'alphabetic'); para(g, 72, 372, 906, 6, SER(400, 20), 27, 21);
    // Tabelle: Spaltenkopf, Zeile „Treuhandkonten 1,9 Mrd. €“ (darauf liegt später der rote Rahmen)
    hline(g, 72, 600, 906, 2, INK); T(g, 'Position', 72, 632, MONO(600, 19), MID, 'left', 'alphabetic'); T(g, 'Betrag', 978, 632, MONO(600, 19), MID, 'right', 'alphabetic'); hline(g, 72, 644, 906, 1, GR);
    T(g, 'Treuhandkonten', 72, 682, SER(600, 40), INK, 'left', 'alphabetic'); T(g, '1,9 Mrd. €', 978, 682, MONO(600, 40), INK, 'right', 'alphabetic'); hline(g, 72, 730, 906, 2, INK);
    T(g, '2. Grundlage für das Prüfungsurteil', 72, 800, SER(600, 30), INK, 'left', 'alphabetic'); para(g, 72, 842, 906, 7, SER(400, 20), 27, 22);
    T(g, '3. Verantwortung des Vorstands', 72, 1080, SER(600, 30), INK, 'left', 'alphabetic'); para(g, 72, 1118, 420, 3, SER(400, 20), 27, 23);
    hline(g, 72, 1240, 330, 1.5, GR); T(g, 'Ort, Datum', 72, 1276, SER(400, 24), '#6c6c73', 'left', 'alphabetic');
    hline(g, 540, 1240, 438, 1.5, GR); T(g, 'Wirtschaftsprüfer', 759, 1276, SER(400, 24), '#6c6c73', 'center', 'alphabetic');});
  // Saldenbestätigung als Geschäftsbrief: Linienmonogramm, Absenderzeile, Infoblock, Tabelle, Unterschrift mit Schwung, zwei Falzknicke
  const BANK = canvasTex(CW, CHh, (g, w, h) => {paperBase(g, w, h, 9);
    g.strokeStyle = INK; g.lineWidth = 7; g.lineCap = 'round'; g.beginPath(); g.arc(120, 128, 46, 0, 2 * PI); g.stroke(); g.lineWidth = 6;
    for (const dx of [-18, 0, 18]) {g.beginPath(); g.moveTo(120 + dx, 150); g.lineTo(120 + dx, 108); g.stroke();} g.beginPath(); g.moveTo(92, 104); g.lineTo(120, 86); g.lineTo(148, 104); g.stroke();
    T(g, 'TREUHANDBANK', 190, 122, SER(700, 38), INK, 'left', 'alphabetic'); T(g, 'Makati City · Metro Manila · Philippinen', 190, 160, SER(400, 22), MID, 'left', 'alphabetic');
    hline(g, 72, 200, 906, 1.5, GR); T(g, 'An den Abschlussprüfer der Wirecard AG', 72, 262, SER(400, 24), MID, 'left', 'alphabetic');
    [['Zeichen', 'BC-2019'], ['Konto', '•••• 4471']].forEach(([a, b], k) => {T(g, a, 700, 262 + k * 34, MONO(400, 19), '#6c6c73', 'left', 'alphabetic'); T(g, b, 978, 262 + k * 34, MONO(600, 19), INK, 'right', 'alphabetic');});
    T(g, 'Saldenbestätigung', 72, 420, SER(700, 64), INK, 'left', 'alphabetic'); T(g, 'Treuhandkonto zum 31.12.2019', 74, 470, SER(400, 30), MID, 'left', 'alphabetic');
    para(g, 72, 530, 906, 3, SER(400, 20), 27, 31);
    hline(g, 72, 630, 906, 2, INK); T(g, 'Saldo', 72, 690, SER(600, 40), INK, 'left', 'alphabetic'); T(g, 'EUR 1.900.000.000,00', 978, 690, MONO(600, 36), INK, 'right', 'alphabetic'); hline(g, 72, 730, 906, 2, INK);
    para(g, 72, 800, 906, 8, SER(400, 20), 27, 32); T(g, 'Mit freundlichen Grüßen', 72, 1060, SER(400, 26), MID, 'left', 'alphabetic');
    // Unterschrift aus Kurven mit wechselnder Strichbreite
    const R = rnd(17); g.strokeStyle = '#2d2d36'; g.lineCap = 'round'; let px = 560, py = 1200;
    g.lineWidth = 4; g.beginPath(); g.moveTo(552, 1214); g.bezierCurveTo(540, 1120, 640, 1110, 612, 1196); g.bezierCurveTo(600, 1236, 570, 1226, 596, 1190); g.stroke(); px = 604; py = 1196;
    for (let k = 0; k < 40; k++) {const a = k * (0.9 + 0.25 * R()), nx = 604 + k * 8.2 + 7 * Math.sin(a * 1.6), ny = 1196 - (22 + 10 * R()) * Math.abs(Math.sin(a)) * Math.exp(-k / 26) + 8 * Math.sin(a * 0.5);
      g.lineWidth = 2 + 3.5 * Math.abs(Math.sin(k * 0.45)) * (0.7 + 0.3 * R()); g.beginPath(); g.moveTo(px, py); g.quadraticCurveTo((px + nx) / 2 + 4, (py + ny) / 2 - 6, nx, ny); g.stroke(); px = nx; py = ny;}
    g.lineWidth = 3; g.beginPath(); g.moveTo(540, 1236); g.bezierCurveTo(700, 1224, 820, 1250, 960, 1226); g.stroke();
    hline(g, 540, 1262, 438, 1.5, GR); T(g, 'Treuhandabteilung', 759, 1296, SER(400, 24), '#6c6c73', 'center', 'alphabetic');
    // Falzknicke (Brief zweimal gefaltet): helle und dunkle Kante
    for (const fy of [h / 3, 2 * h / 3]) {const gr = g.createLinearGradient(0, fy - 18, 0, fy + 18); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(0.48, 'rgba(0,0,0,0.07)'); gr.addColorStop(0.5, 'rgba(255,255,255,0.22)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = gr; g.fillRect(0, fy - 18, w, 36);}});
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
  const mkSheet = (tex, x, z, ry, under = 0) => {const gp = new THREE.Group(); gp.position.set(x, 0, z); gp.rotation.y = ry; sc.add(gp);
    if (under) {const ub = new THREE.Group(); ub.position.set(0.09 * under, 0, 0.07); ub.rotation.y = -0.07 * under; gp.add(ub); add(ub, rbox(SW, 0.008, SD, 0.003), mat(0xc9c8c3, {roughness: 0.9}), 0, 0.004, 0);}
    const yb = under ? 0.008 : 0; add(gp, rbox(SW, 0.012, SD, 0.004), mat(0xcdccc7, {roughness: 0.85}), 0, yb + 0.006, 0);
    const top = new THREE.Mesh(new THREE.PlaneGeometry(SW - 0.004, SD - 0.004).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: tex, roughness: 0.88, bumpMap: GRAIN, bumpScale: 0.6})); top.position.y = yb + 0.0125; top.receiveShadow = true; gp.add(top);
    gp.userData.y = yb; return gp;};
  // Stempel, Kreuz und Rahmen sind beleuchtete Farbe auf dem Papier (nicht selbstleuchtend)
  const decal = (gp, tex, w, d, cx, cy, rot = 0) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: tex, transparent: true, depthWrite: false, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -2}));
    m.receiveShadow = true; const pv = new THREE.Group(); pv.position.set(wx(cx), gp.userData.y + 0.0135, wz(cy)); pv.rotation.y = rot; pv.add(m); gp.add(pv); return pv;};
  const P = {news: mkSheet(NEWS, 0, 0, 0.06), testat: mkSheet(TESTAT, 0, 0, -0.05, 1), bank: mkSheet(BANK, 0, 0, 0.05, -1)};
  // Filzstift-Striche: mehrere leicht versetzte Bahnen mit wechselnder Breite, dunklere Überlappung
  const marker = (g, pts, wd, seed) => {const R = rnd(seed); g.lineCap = 'round'; g.lineJoin = 'round';
    for (let pass = 0; pass < 3; pass++) {g.strokeStyle = pass === 1 ? '#c4141f' : REDS; g.globalAlpha = pass === 1 ? 0.55 : 0.8; g.lineWidth = wd * (pass === 1 ? 0.55 : 0.9 + 0.2 * R());
      g.beginPath(); pts.forEach(([x, y], k) => {const jx = (R() - 0.5) * wd * 0.25, jy = (R() - 0.5) * wd * 0.25; k ? g.lineTo(x + jx, y + jy) : g.moveTo(x + jx, y + jy);}); g.stroke();}
    g.globalAlpha = 1;};
  // rote Unterstreichung unter der Schlagzeile (wächst von links), Stempel, Kreuz, Rahmen
  const ul = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).translate(0.5, 0, 0).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: RED, polygonOffset: true, polygonOffsetFactor: -2}));
  ul.position.set(wx(60), 0.0136, wz(340)); ul.scale.set(wx(990) - wx(60), 1, 0.014 * SD); P.news.add(ul);
  const stA = decal(P.news, decalTex('ANZEIGE'), 1.25, 0.38, 720, 1040, 0.14);
  const stG = decal(P.bank, decalTex('GEFÄLSCHT', 900, 272, 29), 1.36, 0.41, 560, 905, 0.12);
  const box = decal(P.testat, canvasTex(1000, 170, (g, w, h) => {const pts = []; for (let k = 0; k <= 64; k++) {const a = k / 64 * 2 * PI + 0.3; pts.push([w / 2 + Math.cos(a) * (w / 2 - 22) * (1 + 0.012 * Math.sin(3 * a)), h / 2 + Math.sin(a) * (h / 2 - 22)]);}
    pts.push([w / 2 + Math.cos(0.55) * (w / 2 - 34), h / 2 + Math.sin(0.55) * (h / 2 - 30)]); marker(g, pts, 13, 3);}), wx(1000) - wx(0), 170 / CHh * SD, 525, 668);
  const cross = decal(P.testat, canvasTex(500, 200, (g, w, h) => {marker(g, [[44, 34], [w / 2, h / 2 + 4], [w - 40, h - 28]], 24, 5); marker(g, [[w - 46, 30], [w / 2 + 6, h / 2 - 2], [42, h - 24]], 24, 6);}),
    wx(500) - wx(0), 200 / CHh * SD, 759, 1212);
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
function courtScene() {const {sc, key} = stage({hemi: 0.24, key: 1.7, rim: 1.4, env: 0.3, fog: [19, 38], sh: 3.4, fade: [4.5, 12]}); key.position.set(-3, 9, 5);
  const g1 = mat(0x9d9da3, {roughness: 0.55}), g2 = mat(0x76767d, {roughness: 0.6}), g3 = mat(0xbcbcc2, {roughness: 0.5}), gd = mat(0x2b2b30, {roughness: 0.6});
  add(sc, rbox(4.6, 0.1, 4.6, 0.03), gd, 0, 0.05, 0);
  // Fischgrätparkett in Grautönen
  {const R = rnd(4), pq = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#3a3a40'; g.fillRect(0, 0, w, h); const L = 96, B = 24;
      for (let y = -L; y < h + L; y += B) for (let x = -L; x < w + L; x += 2 * B) for (const sd of [0, 1]) {g.save(); g.translate(x + sd * B, y + (sd ? B : 0)); g.rotate(sd ? -PI / 4 : PI / 4);
        const t = 52 + Math.floor(R() * 22); g.fillStyle = `rgb(${t},${t},${t + 4})`; g.fillRect(0, 0, L, B - 2); g.restore();}});
    pq.wrapS = pq.wrapT = THREE.RepeatWrapping; pq.repeat.set(2, 2);
    const fl = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 4.5).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: pq, roughness: 0.55})); fl.position.y = 0.1005; fl.receiveShadow = true; sc.add(fl);}
  // Rückwand mit senkrechten Lamellen
  add(sc, rbox(4.6, 2.3, 0.12, 0.03), mat(0x2e2e34, {roughness: 0.7}), 0, 1.25, -2.36);
  {const n = 44, sl = new THREE.InstancedMesh(new THREE.BoxGeometry(0.06, 2.2, 0.06), mat(0x55555c, {roughness: 0.55}), n), m4 = new THREE.Matrix4();
    for (let k = 0; k < n; k++) {m4.makeTranslation(-2.24 + k * (4.48 / (n - 1)), 1.2, -2.27); sl.setMatrixAt(k, m4);} sl.castShadow = sl.receiveShadow = true; sc.add(sl);}
  const chair = (p, x, y, z, ry, m = g2, hi = 0.55) => {const c = new THREE.Group(); c.position.set(x, y, z); c.rotation.y = ry; c.scale.setScalar(0.82); p.add(c);
    add(c, rbox(0.46, 0.07, 0.44, 0.02), m, 0, 0.46, 0); add(c, rbox(0.46, hi, 0.07, 0.02), m, 0, 0.5 + hi / 2, -0.2); add(c, new THREE.CylinderGeometry(0.035, 0.035, 0.42, 10), g1, 0, 0.21, 0);
    add(c, rbox(0.4, 0.03, 0.4, 0.01), g1, 0, 0.015, 0); return c;};
  // Schwanenhalsmikrofon, Aktenstapel, Karaffe mit Glas
  const mic = (p, x, y, z, ry = 0) => {const gp = new THREE.Group(); gp.position.set(x, y, z); gp.rotation.y = ry; p.add(gp); add(gp, new THREE.CylinderGeometry(0.05, 0.06, 0.025, 18), gd, 0, 0.012, 0);
    const cv = new THREE.CatmullRomCurve3([V3(0, 0.02, 0), V3(0, 0.13, 0.01), V3(0, 0.2, 0.06), V3(0, 0.22, 0.13)]); add(gp, new THREE.TubeGeometry(cv, 24, 0.007, 8), gd);
    add(gp, new THREE.CylinderGeometry(0.016, 0.012, 0.05, 12).rotateX(PI / 2 - 0.3), gd, 0, 0.22, 0.15);};
  const files = (p, x, y, z, ry, n, seed) => {const R = rnd(seed); for (let k = 0; k < n; k++) add(p, rbox(0.3, 0.028, 0.22, 0.005), mat([0xd9d9dc, 0x9b9ba1, 0xbfbfc4][k % 3], {roughness: 0.8}), x + (R() - 0.5) * 0.03, y + 0.014 + k * 0.03, z + (R() - 0.5) * 0.03).rotation.y = ry + (R() - 0.5) * 0.12;};
  const glassM = new THREE.MeshPhysicalMaterial({color: 0xffffff, roughness: 0.05, transmission: 0.9, thickness: 0.02, transparent: true, opacity: 0.55});
  const carafe = (p, x, y, z) => {const pts = [[0, 0], [0.045, 0], [0.05, 0.02], [0.05, 0.11], [0.022, 0.16], [0.02, 0.2], [0.026, 0.21]].map(([a, b]) => new THREE.Vector2(a, b));
    add(p, new THREE.LatheGeometry(pts, 24), glassM, x, y, z).castShadow = false; add(p, new THREE.CylinderGeometry(0.026, 0.022, 0.07, 18, 1, true), glassM, x + 0.12, y + 0.035, z + 0.02).castShadow = false;};
  // Richterbank: Podest, Pult mit Frontplatte, fünf hohe Stühle, Mikrofone, Akten, Karaffe
  add(sc, rbox(3.6, 0.3, 1.0, 0.03), g2, 0, 0.25, -1.75);
  add(sc, rbox(3.5, 0.85, 0.08, 0.02), g3, 0, 0.825, -1.29); add(sc, rbox(3.6, 0.045, 0.52, 0.015), g1, 0, 1.27, -1.5);
  for (let i = 0; i < 5; i++) chair(sc, (i - 2) * 0.66, 0.4, -1.98, 0, g2, 1.0);
  for (let i = 0; i < 5; i++) mic(sc, (i - 2) * 0.66 + 0.16, 1.2925, -1.52, 0);
  files(sc, -1.0, 1.2925, -1.5, 0.1, 4, 1); files(sc, 0.95, 1.2925, -1.48, -0.15, 3, 2); carafe(sc, 0.3, 1.2925, -1.45);
  // Tische links (Anklage) und rechts (Verteidigung), schräg zur Mitte
  for (const sx of [-1, 1]) {const gT = new THREE.Group(); gT.position.set(sx * 1.55, 0.1, 0.1); gT.rotation.y = -sx * 0.5; sc.add(gT);
    add(gT, rbox(1.1, 0.62, 0.42, 0.02), g3, 0, 0.31, 0); add(gT, rbox(1.16, 0.035, 0.5, 0.01), g1, 0, 0.6375, 0);
    chair(gT, -0.28, 0, -0.5, 0); chair(gT, 0.28, 0, -0.5, 0);
    mic(gT, -0.3, 0.655, -0.05, PI); mic(gT, 0.3, 0.655, -0.05, PI); files(gT, 0.05 * sx, 0.655, 0.02, 0.2 * sx, sx > 0 ? 5 : 3, 7 + sx);}
  // Platz in der Mitte: kleiner Tisch und der leere rote Stuhl, Blick zur Richterbank
  add(sc, rbox(0.8, 0.62, 0.36, 0.02), g3, 0, 0.41, 0.55); add(sc, rbox(0.86, 0.035, 0.42, 0.01), g1, 0, 0.7375, 0.55); mic(sc, 0.22, 0.755, 0.5, PI);
  chair(sc, 0, 0.1, 1.02, PI, mat(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.06}), 0.62);
  // Schranke vorne mit gedrechselten Stäben
  {const pr = [[0, 0], [0.034, 0], [0.034, 0.04], [0.022, 0.07], [0.02, 0.18], [0.03, 0.23], [0.018, 0.29], [0.018, 0.4], [0.028, 0.44], [0.028, 0.5], [0, 0.5]].map(([a, b]) => new THREE.Vector2(a, b)), lg = new THREE.LatheGeometry(pr, 18);
    for (let i = 0; i < 13; i++) add(sc, lg, g1, -2.16 + i * 0.36, 0.1, 2.0);}
  add(sc, rbox(4.4, 0.05, 0.08, 0.02), g1, 0, 0.625, 2.0);
  // schräges Fensterlicht mit Sprossen über Boden und Tische
  {const win = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; for (let c = 0; c < 3; c++) for (let r = 0; r < 2; r++) g.fillRect(70 + c * 128, 110 + r * 150, 112, 134);});
    const sp = new THREE.SpotLight(0xe9ecf5, 26, 16, 0.42, 0.25, 1.2); sp.position.set(-4.2, 5.6, -0.8); sp.target.position.set(0.3, 0.1, 0.6); sp.map = win; sp.castShadow = true; sp.shadow.mapSize.set(1024, 1024); sp.shadow.bias = -0.0004;
    sc.add(sp, sp.target);}
  // ruhige Fahrt auf den leeren roten Stuhl, leicht seitlich (Tiefe durch die Stäbe vorne)
  function set(v) {const u = eio(seg(v, 63.15, 71.16)), t = V3(lerp(0, 0.05, u), lerp(1.35, 1.24, u), lerp(-0.25, 0.25, u));
    look(t.clone().add(V3(lerp(0.9, 1.6, u), 8.2, 18.6).multiplyScalar(lerp(1.1, 0.84, u))), t);}
  return {sc, set};}

// ------------------------------------------------------------------ 8 Frage: drei gestapelte Blöcke „Vorstand“, „Prüfer“, „Aufsicht“
function blocksScene() {const {sc, key} = stage({hemi: 0.22, key: 2.7, rim: 1.6, env: 0.3, fog: [11, 24], sh: 3, fade: [3, 10]}); key.position.set(-6.5, 4.2, 4.5);
  const G = new THREE.Group(); G.rotation.y = 0.18; sc.add(G);
  // Beton: Körnung, Poren und hellere, abgestoßene Kanten (fester Zufall); die Wörter sind eingraviert, Rot nur als eingelegte Farbe
  const concrete = (g, w, h, seed, base) => {const R = rnd(seed); g.fillStyle = base; g.fillRect(0, 0, w, h);
    for (let k = 0; k < 7000; k++) {const c = R(); g.fillStyle = c < 0.5 ? `rgba(0,0,0,${0.05 + 0.06 * R()})` : `rgba(255,255,255,${0.04 + 0.05 * R()})`; g.fillRect(R() * w, R() * h, 1 + 3 * R(), 1 + 3 * R());}
    for (let k = 0; k < 60; k++) {g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.arc(R() * w, R() * h, 1 + 2.5 * R(), 0, 2 * PI); g.fill();}};
  const L = [['AUFSICHT', 2.7, '#a6a6ab', 0.017], ['PRÜFER', 2.5, '#b8b8bc', -0.012], ['VORSTAND', 2.3, '#cbcbce', 0.01]], HH = 0.62, DD = 0.9, out = [];
  L.forEach(([txt, w, col, ry], i) => {const blk = new THREE.Group(); blk.position.y = HH / 2 + i * HH; blk.rotation.y = ry; G.add(blk);
    const ct = canvasTex(512, 160, (g, cw, ch) => concrete(g, cw, ch, 3 + i, col)); add(blk, rbox(w, HH, DD, 0.06), new THREE.MeshStandardMaterial({map: ct, roughness: 0.85}), 0, 0, 0);
    // Vorderseite: Gravur als Relief aus der weichgezeichneten Schrift, Farbe mit dunkler Vertiefung oder roter Einlage
    const CWp = 1400, CHp = Math.round(CWp * (HH - 0.06) / (w - 0.06)), font = F8(Math.round(CHp * 0.62));
    const mask = document.createElement('canvas'); mask.width = CWp; mask.height = CHp; {const g = mask.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, CWp, CHp); T(g, txt, CWp / 2, CHp / 2 + CHp * 0.04, font, '#fff');}
    const bump = canvasTex(CWp, CHp, (g, cw, ch) => {g.fillStyle = '#fff'; g.fillRect(0, 0, cw, ch); g.filter = 'blur(3px)'; g.globalCompositeOperation = 'difference'; g.drawImage(mask, 0, 0); g.filter = 'none'; g.globalCompositeOperation = 'source-over';}); bump.colorSpace = THREE.NoColorSpace;
    const face = inlay => canvasTex(CWp, CHp, (g, cw, ch) => {concrete(g, cw, ch, 11 + i, col); const t = document.createElement('canvas'); t.width = cw; t.height = ch; const tg = t.getContext('2d');
      tg.drawImage(mask, 0, 0); tg.globalCompositeOperation = 'source-in'; tg.fillStyle = inlay ? '#c8161f' : '#3a3a3f'; tg.fillRect(0, 0, cw, ch); g.drawImage(t, 0, 0);
      g.globalAlpha = 0.35; g.filter = 'blur(2px)'; g.globalCompositeOperation = 'multiply'; g.drawImage(t, 2, 3); g.filter = 'none'; g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';});
    const grey = face(false), red = face(true), lab = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.06, HH - 0.06), new THREE.MeshStandardMaterial({map: grey, bumpMap: bump, bumpScale: 4, roughness: 0.85}));
    lab.position.z = DD / 2 + 0.0015; lab.receiveShadow = true; blk.add(lab); out.push({lab, grey, red, blk, y0: blk.position.y});});
  function set(v) {// „Prüfer und Aufsicht“: beide leuchten rot auf; bei der Frage wandert die rote Einlage von Block zu Block (zur Auswahl)
    // Bei der Frage rücken die Blöcke ruhig auseinander (der untere bleibt am Boden), alle grau: die Antwort gibt der Zuschauer
    const on = [v >= 76.72 && v < 79.52, v >= 76.21 && v < 79.52, false], sp = eio(seg(v, 79.6, 80.5));
    out.forEach((o, i) => {o.lab.material.map = on[i] ? o.red : o.grey; o.blk.position.y = o.y0 + i * 0.1 * sp;});
    const u = eio(seg(v, 76.05, OUT0)), z = 1 + 0.07 * sp; look(V3(lerp(-1.5, -1.25, u) * z, lerp(2.9, 2.75, u) * z + 0.1 * sp, lerp(13.6, 12.7, u) * z), V3(0.1, 0.93 + 0.12 * sp, 0));}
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
  [79.5, OUT0, [w('Wer trägt', 'w', 79.5), w('die Schuld?', 'r', 80.4)], [['Ein Wort reicht.', 79.9]]]];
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
function fitTitle(b) {titleEl.innerHTML = b[2].map(([t, c], i) => `<div class="${c}"${i && /[äöüÄÖÜ]/.test(t) ? ' style="margin-top:.1em"' : ''}>${t}</div>`).join(''); const mx = b[4] || 172; titleEl.style.fontSize = mx + 'px';
  const wMax = Math.max(...[...titleEl.children].map(d => d.getBoundingClientRect().width)); titleEl.style.fontSize = Math.min(mx, Math.floor(mx * 956 / wMax)) + 'px';
  lineEl.style.top = (titleEl.getBoundingClientRect().bottom + 24) + 'px';}
function texts(v) {
  const b = v < OUT0 ? TITLES.find(x => v >= x[0] && v < x[1]) : null; if (b !== curB) {curB = b; if (b) fitTitle(b); else titleEl.innerHTML = '';}
  if (b) [...titleEl.children].forEach((d, i) => {const a = eo(seg(v, b[2][i][2], b[2][i][2] + 0.2)); d.style.opacity = a; d.style.transform = `translateY(${((1 - a) * 28).toFixed(1)}px)`;});
  let ln = '', la = 0; if (b) for (const [s, t] of b[3]) if (v >= t) {ln = s; la = t;} if (ln !== lastL) {lastL = ln; lineEl.textContent = ln;} lineEl.style.opacity = ln ? eo(seg(v, la, la + 0.25)) : 0;
  // Zähler im Hook: 0,0 → 1,9 Mrd. €
  if (b === TITLES[0]) titleEl.children[0].textContent = (eo(seg(v, 0.05, 2.2)) * 1.9).toFixed(1).replace('.', ',') + ' Mrd. €';
  if (b && b[0] === 68.2) titleEl.children[0].textContent = Math.round(13 * eo(seg(v, 68.2, 68.8))) + ' Jahre';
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
      T(g, lab, X0, y, F8(48), tc, 'left'); T(g, lab === 'WIRECARD' ? (21.3 * u).toFixed(1).replace('.', ',') + ' Mrd. €' : txt, X0 + BW, y, F8(44), tc, 'right');
      rr(g, X0, y + 38, BW, 66, 3, 'rgba(255,255,255,.06)'); rr(g, X0, y + 38, Math.max(4, sc(val) * u), 66, 3, col);});
    g.globalAlpha = sm(seg(v, 14.85, 15.15)); for (let k = 0; k <= 20; k += 5) {const x = X0 + sc(k); g.fillStyle = 'rgba(255,255,255,.28)'; g.fillRect(x - 1, 1300, 2, 18); T(g, k === 20 ? '20 Mrd. €' : String(k), x, 1346, P5(26), '#8e8e95', k === 20 ? 'right' : 'center');}
    g.fillStyle = 'rgba(255,255,255,.18)'; g.fillRect(X0, 1300, BW, 1.5);
    const m = sm(seg(v, 17.1, 17.4)); if (m > 0) {g.globalAlpha = m; const x = X0 + sc(20.9); for (let y = 1010; y < 1290; y += 22) rr(g, x - 2, y, 4, 12, 2, '#ffffff');}
    g.globalAlpha = 1;}
  // B: Leerverkaufsverbot: der fallende Kurs stößt an eine rote Schranke
  if (k === 8) {const pts = [[130, 860], [220, 905], [290, 880], [380, 960], [450, 940], [540, 1040], [610, 1020], [700, 1120]], d = eio(seg(v, 30.95, 31.9)), n = (pts.length - 1) * d;
    g.globalAlpha = sm(seg(v, 30.95, 31.2)); T(g, 'Wetten auf fallende Kurse', 130, 790, P5(34), '#a9a9af', 'left');
    g.strokeStyle = '#ffffff'; g.lineWidth = 12; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(...pts[0]); let tip = pts[0], dir = [1, 0];
    for (let i = 1; i <= Math.ceil(n); i++) {const f = Math.min(1, n - (i - 1)), a = pts[i - 1], b = pts[i], p = [lerp(a[0], b[0], f), lerp(a[1], b[1], f)]; g.lineTo(...p); tip = p; dir = [b[0] - a[0], b[1] - a[1]];} g.stroke();
    if (d > 0.02) {const L = Math.hypot(...dir), ux = dir[0] / L, uy = dir[1] / L; g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(tip[0] + ux * 34, tip[1] + uy * 34); g.lineTo(tip[0] - uy * 26 - ux * 6, tip[1] + ux * 26 - uy * 6); g.lineTo(tip[0] + uy * 26 - ux * 6, tip[1] - ux * 26 - uy * 6); g.fill();}
    const bq = eo(seg(v, 31.85, 32.15)); if (bq > 0) {g.globalAlpha = 1; const by = lerp(560, 860, bq); g.save(); g.beginPath(); g.roundRect(770, by, 40, 440, 6); g.clip();
        g.fillStyle = '#f2f2f4'; g.fillRect(770, by, 40, 440); g.fillStyle = REDS; for (let k = 0; k < 440; k += 88) g.fillRect(770, by + k, 40, 44); g.restore();
        rr(g, 760, by + 440, 60, 14, 4, '#77777e'); g.globalAlpha = sm(seg(v, 32.1, 32.4)); T(g, 'VERBOT', 790, 1350, F8(64), REDS);}
    g.globalAlpha = 1;}
  // C: ein Viertel der Bilanz
  if (k === 11) {const x = 380, y0 = 720, y1 = 1340, Hh = y1 - y0, a = eio(seg(v, 44.72, 45.25)), r = eio(seg(v, 45.2, 45.75));
    g.globalAlpha = sm(seg(v, 44.7, 44.95)); T(g, 'Bilanzsumme', x - 30, y1 - 20, P5(32), '#a9a9af', 'right'); T(g, '2019', x - 30, y1 + 22, P5(32), '#a9a9af', 'right');
    rr(g, x, y1 - Hh * 0.75 * a, 320, Hh * 0.75 * a, 4, '#77777e'); if (r > 0) {const ry = y0 + Hh * 0.25 * (1 - r), rh = Hh * 0.25 * r - 8; g.save(); g.beginPath(); g.roundRect(x, ry, 320, rh, 4); g.clip();
      g.fillStyle = 'rgba(224,30,43,.22)'; g.fillRect(x, ry, 320, rh); g.strokeStyle = REDS; g.lineWidth = 9; for (let k = -320; k < 320 + rh; k += 30) {g.beginPath(); g.moveTo(x + k, ry); g.lineTo(x + k - rh, ry + rh); g.stroke();} g.restore();
      g.strokeStyle = REDS; g.lineWidth = 5; g.strokeRect(x + 2.5, ry + 2.5, 315, rh - 5);}
    const l = sm(seg(v, 45.6, 45.9)); g.globalAlpha = l; T(g, '1,9 Mrd. €', x + 350, y0 + Hh * 0.125 - 18, F8(60), REDS, 'left'); T(g, 'rund 25 %', x + 352, y0 + Hh * 0.125 + 38, P5(34), '#ffffff', 'left');
    g.globalAlpha = 1;}
  // D: Kurssturz in einer Woche, von rund 100 € auf 2,50 €
  if (k === 13) {const X0 = 140, X1 = 930, Y0 = 760, Y1 = 1320, val = [100, 40, 25, 15, 14, 12, 2.5], xs = i => X0 + (X1 - X0) * i / 6, ys = p => Y1 - (Y1 - Y0) * p / 100;
    g.globalAlpha = sm(seg(v, 51.15, 51.35)); rr(g, X0, Y1 + 18, X1 - X0, 3, 1.5, 'rgba(255,255,255,.45)'); T(g, '17.6.', X0, Y1 + 60, P5(30), '#a9a9af', 'left'); T(g, '25.6.2020', X1, Y1 + 60, P5(30), '#a9a9af', 'right');
    const d = eio(seg(v, 51.3, 55.0)), n = 6 * d; if (d > 0) {const path = []; for (let i = 0; i <= Math.ceil(n); i++) {const f = Math.min(1, n - (i - 1)); if (i === 0) path.push([xs(0), ys(val[0])]); else path.push([lerp(xs(i - 1), xs(i), f), lerp(ys(val[i - 1]), ys(val[i]), f)]);}
      g.fillStyle = 'rgba(224,30,43,.16)'; g.beginPath(); g.moveTo(path[0][0], Y1 + 18); path.forEach(p => g.lineTo(...p)); g.lineTo(path[path.length - 1][0], Y1 + 18); g.fill();
      g.strokeStyle = REDS; g.lineWidth = 11; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); path.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke();
      const tq = 1 - sm(seg(v, 54.4, 54.6)); if (tq > 0) {const [tx, ty] = path[path.length - 1], i0 = Math.min(5, Math.floor(n)), f = n - i0, pr = lerp(val[i0], val[Math.min(6, i0 + 1)], f);
        const lab = pr.toFixed(pr < 10 ? 2 : 0).replace('.', ',') + ' €'; g.globalAlpha = tq; g.font = F8(40); const lw = g.measureText(lab).width + 36, lx = Math.min(tx + 22, X1 - lw), ly = ty - 92;
        rr(g, lx, ly, lw, 60, 8, '#ffffff'); T(g, lab, lx + lw / 2, ly + 32, F8(40), '#111114'); g.globalAlpha = 1;}}
    g.globalAlpha = sm(seg(v, 51.15, 51.35)); for (let i = 0; i <= 6; i++) {g.fillStyle = 'rgba(255,255,255,.45)'; g.fillRect(xs(i) - 1, Y1 + 18, 2, 14);}
    const l1 = sm(seg(v, 53.25, 53.55)); g.globalAlpha = l1; g.fillStyle = '#fff'; g.beginPath(); g.arc(xs(0), ys(100), 12, 0, 2 * PI); g.fill(); T(g, 'rund 100 €', xs(0) + 28, ys(100) - 40, F8(46), '#ffffff', 'left');
    const l2 = sm(seg(v, 54.5, 54.8)); g.globalAlpha = l2; g.fillStyle = REDS; g.beginPath(); g.arc(xs(6), ys(2.5), 12, 0, 2 * PI); g.fill(); T(g, '2,50 €', xs(6), ys(12) - 74, F8(52), REDS, 'right');
    g.globalAlpha = 1;}}

// Antwort-Kacheln unter den Blöcken: drei dunkle Kacheln nacheinander (der Hinweis auf die Kommentare steht im Untertitel)
function answerTiles(v) {const g = vg, fo = 1 - sm(seg(v, OUT0 - 0.15, OUT0 + 0.12)); if (v < 80.3 || fo <= 0) return;
  const L = ['VORSTAND', 'PRÜFER', 'AUFSICHT'], tw = 290, gap = 26, x0 = (W - 3 * tw - 2 * gap) / 2, y = 1352;
  L.forEach((txt, i) => {const q = eo(seg(v, 80.4 + i * 0.32, 80.75 + i * 0.32)); if (q <= 0) return; g.globalAlpha = q * fo; const yy = y + 26 * (1 - q), x = x0 + i * (tw + gap);
    rr(g, x, yy, tw, 84, 14, 'rgba(18,18,22,.92)'); g.strokeStyle = 'rgba(255,255,255,.28)'; g.lineWidth = 2; g.beginPath(); g.roundRect(x + 1, yy + 1, tw - 2, 82, 13); g.stroke();
    T(g, txt, x + tw / 2, yy + 44, F8(38), '#ffffff');});
  g.globalAlpha = 1;}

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
function setT(v) {const k = shotAt(v), sc = SHOTS[k][1](v); window._sc = sc; lastK = k; texts(v); viz(v, k); answerTiles(v); outro(v); return sc;}
if (Q.has('clean')) ['ov', 'viz', 'shade', 'end'].forEach(id => $(id).style.display = 'none');
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]); window.FLIPS = flap.flips;
window.DBG = {renderer, cam, THREE, get scene() {return window._sc;}};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
const grainEl = $('grain'), gg = grainEl.getContext('2d'), NOISE = document.createElement('canvas'); NOISE.width = NOISE.height = 384;
{const nc = NOISE.getContext('2d'), im = nc.createImageData(384, 384), R = rnd(77); for (let k = 0; k < 384 * 384; k++) {const q = R() * 255; im.data[4 * k] = im.data[4 * k + 1] = im.data[4 * k + 2] = q; im.data[4 * k + 3] = 255;} nc.putImageData(im, 0, 0);}
const NPAT = gg.createPattern(NOISE, 'repeat');
function grain(f) {const R = rnd(1000 + f); gg.save(); gg.translate(-Math.floor(R() * 384), -Math.floor(R() * 384)); gg.fillStyle = NPAT; gg.fillRect(0, 0, W + 384, H + 384); gg.restore();}
if (Q.has('clean')) grainEl.style.display = 'none';
window.renderFrame = f => {const v = f / FPSQ - VO; grain(f); renderer.render(setT(v), cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; grain(Math.round((v0 + VO) * FPSQ)); renderer.render(setT(v0), cam);} window.ready = true;
