// Wirecard – Stiltests im schwarzen Look (13.12.2026). s=1 Globus, s=2 Tresor, s=3 DAX-Blöcke, anim=1 kurze Vorschau mit hartem Schnitt.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';

const Q = new URLSearchParams(location.search), S = Q.get('s') || '1', ANIM = Q.get('anim') === '1', W = 1080, H = 1920, PI = Math.PI, D2R = PI / 180;
const RED = 0xE01E2B, FPSQ = +(Q.get('fps') || 30);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2, eo = t => 1 - Math.pow(1 - t, 3), lerp = (a, b, u) => a + (b - a) * u;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- Renderer, Licht ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.setClearColor(0, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const envTex = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
const mat = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001));
const add = (p, g, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
function canvasTex(w, h, draw) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t;}

function stage(o = {}) {const sc = new THREE.Scene(); sc.environment = envTex; sc.environmentIntensity = o.env ?? 0.25;
  sc.add(new THREE.HemisphereLight(0xffffff, 0x18181c, o.hemi ?? 0.35));
  const key = new THREE.DirectionalLight(0xffffff, o.key ?? 2.6); key.position.set(-4, 7, 5); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 5; key.shadow.bias = -0.0004;
  Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30}); sc.add(key, key.target);
  const rim = new THREE.DirectionalLight(0xdfe6ff, o.rim ?? 1.4); rim.position.set(5, 3, -6); sc.add(rim);
  if (o.fog) sc.fog = new THREE.Fog(0x08080a, o.fog[0], o.fog[1]); return {sc, key, rim};}

// ---------- Texte ----------
const titleEl = document.getElementById('title'), lineEl = document.getElementById('line'), subEl = document.getElementById('sub'), srcEl = document.getElementById('src');
function setTitle(lines, small, sub, src, maxPx = 172) {   // lines: [[Text, 'w'|'r'], …]; gleiche Größe für alle Zeilen, so groß wie es in 956 px Breite passt
  titleEl.innerHTML = lines.map(([t, c]) => `<div class="${c}">${t}</div>`).join(''); titleEl.style.fontSize = maxPx + 'px';
  const wMax = Math.max(...[...titleEl.children].map(d => d.getBoundingClientRect().width)); const fs = Math.min(maxPx, Math.floor(maxPx * 956 / wMax));
  titleEl.style.fontSize = fs + 'px'; lineEl.textContent = small || ''; lineEl.style.top = (titleEl.getBoundingClientRect().bottom + 22) + 'px';
  subEl.textContent = sub || ''; srcEl.textContent = src || '';}

// ---------- 1: Globus mit roter Spur von Aschheim nach Manila ----------
function llv(lon, lat, r = 1) {const ph = (lon + 180) * D2R, th = (90 - lat) * D2R; return V3(-Math.cos(ph) * Math.sin(th) * r, Math.cos(th) * r, Math.sin(ph) * Math.sin(th) * r);}
async function globeScene() {const {sc, key} = stage({hemi: 0.25, key: 2.4, rim: 1.8, env: 0.18}); key.position.set(-5, 6, 6); key.castShadow = false;
  const world = await (await fetch('./world.json')).json();
  const TW = 8192, TH = 4096, X = lo => (lo + 180) / 360 * TW, Y = la => (90 - la) / 180 * TH;
  const ringPath = (g, ring, off) => {let prev = null; ring.forEach(([lo, la], i) => {let l = lo; if (prev !== null) {while (l - prev > 180) l -= 360; while (prev - l > 180) l += 360;} prev = l; const x = X(l) + off, y = Y(la); if (i) g.lineTo(x, y); else g.moveTo(x, y);}); g.closePath();};
  const paint = (g, fill, stroke, lw, hi) => {for (const c of world.countries) {const col = hi(c); for (const ring of c.polys) for (const off of [0, -TW, TW]) {g.beginPath(); ringPath(g, ring, off); if (fill) {g.fillStyle = col || fill; g.fill();} if (stroke) {g.strokeStyle = stroke; g.lineWidth = lw; g.stroke();}}}};
  const map = canvasTex(TW, TH, (g, w, h) => {g.fillStyle = '#0c0c0f'; g.fillRect(0, 0, w, h); g.lineJoin = 'round';
    paint(g, '#c4c4c9', null, 0, c => c.name === 'Germany' ? '#E01E2B' : null); paint(g, null, '#55555c', 2.2, () => null);
    for (const c of world.countries) if (c.name === 'Germany') for (const ring of c.polys) {g.beginPath(); ringPath(g, ring, 0); g.fillStyle = '#E01E2B'; g.fill();}});
  map.colorSpace = THREE.SRGBColorSpace;
  const bump = canvasTex(2048, 1024, (g, w, h) => {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.filter = 'blur(2px)'; g.scale(w / TW, h / TH); paint(g, '#fff', null, 0, () => null);});
  const G = new THREE.Group(); sc.add(G);
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1, 256, 128), mat(0xffffff, {map, bumpMap: bump, bumpScale: 2.2, roughness: 0.78})); G.add(globe);
  // dezenter Rand-Schimmer
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.035, 128, 64), new THREE.ShaderMaterial({transparent: true, side: THREE.BackSide, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vN; varying vec3 vP; void main(){vN=normalize(normalMatrix*normal); vec4 p=modelViewMatrix*vec4(position,1.); vP=p.xyz; gl_Position=projectionMatrix*p;}',
    fragmentShader: 'varying vec3 vN; varying vec3 vP; void main(){float f=pow(clamp(1.0-abs(dot(normalize(-vP),vN)),0.,1.),5.0); gl_FragColor=vec4(vec3(0.55,0.57,0.62)*f*1.4,f);}'}));
  sc.add(atm);
  // Spur (Großkreis, angehoben), Punkte an beiden Enden
  const A = [11.71, 48.17], B = [121.0, 14.6], va = llv(...A), vb = llv(...B), ang = va.angleTo(vb), N = 220, pts = [];
  for (let i = 0; i <= N; i++) {const t = i / N, v = new THREE.Vector3().copy(va).applyAxisAngle(new THREE.Vector3().crossVectors(va, vb).normalize(), ang * t); pts.push(v.multiplyScalar(1.004 + 0.2 * Math.sin(PI * t)));}
  const tube = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 400, 0.0065, 10), arc = new THREE.Mesh(tube, new THREE.MeshBasicMaterial({color: RED})); G.add(arc);
  const dot = (v) => {const m = new THREE.Mesh(new THREE.SphereGeometry(0.014, 24, 16), new THREE.MeshBasicMaterial({color: RED})); m.position.copy(v).multiplyScalar(1.006); G.add(m);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.022, 0.03, 48), new THREE.MeshBasicMaterial({color: RED, transparent: true, side: THREE.DoubleSide})); ring.position.copy(v).multiplyScalar(1.004); ring.lookAt(v.clone().multiplyScalar(2)); G.add(ring); return {m, ring};};
  const dA = dot(va), dB = dot(vb);
  const face = (lon0, lat0) => {const v0 = llv(lon0, 0); G.rotation.set(lat0 * D2R, Math.atan2(-v0.x, v0.z), 0); atm.rotation.copy(G.rotation);};
  function set(t) {   // t: 0..1 der Globus-Einstellung
    const u = eio(seg(t, 0, 1)); face(lerp(52, 75, u), lerp(36, 27, u));
    cam.position.set(0, 0.42, lerp(7.9, 7.4, u)); cam.lookAt(0, 0.42, 0);
    const draw = ANIM ? eio(seg(t, 0.12, 0.62)) : 1; tube.setDrawRange(0, Math.floor(tube.index.count * draw / 3) * 3);
    dB.m.visible = dB.ring.visible = draw > 0.98; const p = seg(t, 0.62, 0.9); dB.ring.scale.setScalar(1 + p * 1.6); dB.ring.material.opacity = ANIM ? 1 - p : 1;}
  return {sc, set};}

// ---------- 2: leerer Tresor mit rotem Innenlicht ----------
function safeScene() {const {sc, key} = stage({hemi: 0.18, key: 2.0, rim: 2.2, env: 0.35, fog: [12, 24]}); key.position.set(-3, 8, 4);
  const fill = new THREE.DirectionalLight(0xe8ecff, 1.1); fill.position.set(5, 3, 7); sc.add(fill);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), mat(0x101013, {roughness: 0.32, metalness: 0.25})); floor.receiveShadow = true; sc.add(floor);
  const steel = mat(0x8c8d93, {roughness: 0.38, metalness: 0.75}), steelD = mat(0x55565c, {roughness: 0.45, metalness: 0.7}), inner = mat(0x2a2a2e, {roughness: 0.8});
  const S = new THREE.Group(); sc.add(S); S.rotation.y = -0.3;
  const BW = 1.5, BH = 1.9, BD = 1.35, T = 0.16, y0 = 0.14;
  add(S, rbox(BW + 0.06, 0.14, BD + 0.06, 0.03), steelD, 0, 0.07, 0);   // Sockel
  add(S, rbox(BW, T, BD, 0.03), steel, 0, y0 + T / 2, 0); add(S, rbox(BW, T, BD, 0.03), steel, 0, y0 + BH - T / 2, 0);
  add(S, rbox(T, BH, BD, 0.03), steel, -BW / 2 + T / 2, y0 + BH / 2, 0); add(S, rbox(T, BH, BD, 0.03), steel, BW / 2 - T / 2, y0 + BH / 2, 0);
  add(S, rbox(BW, BH, T, 0.03), steel, 0, y0 + BH / 2, -BD / 2 + T / 2);
  // Innenraum: dunkle Wände, ein leerer Fachboden, rotes Licht von oben innen
  const back = add(S, new THREE.PlaneGeometry(BW - 2 * T, BH - 2 * T), mat(0x2b1214, {roughness: 0.9, emissive: RED, emissiveIntensity: 0.16}), 0, y0 + BH / 2, -BD / 2 + T + 0.002);
  add(S, rbox(BW - 2 * T - 0.02, 0.04, BD - T - 0.08, 0.01), inner, 0, y0 + BH * 0.52, 0.02);
  const glow = new THREE.PointLight(RED, 6, 2.4, 1.6); glow.position.set(0, y0 + BH - T - 0.12, 0.0); S.add(glow);
  const glow2 = new THREE.PointLight(RED, 3, 2.0, 1.6); glow2.position.set(0, y0 + BH * 0.3, 0.1); S.add(glow2);
  // Rahmen vorne
  for (const [w, h, x, y] of [[BW, 0.05, 0, y0 + BH - 0.025], [BW, 0.05, 0, y0 + 0.025], [0.05, BH, -BW / 2 + 0.025, y0 + BH / 2], [0.05, BH, BW / 2 - 0.025, y0 + BH / 2]]) add(S, rbox(w, h, 0.04, 0.01), steelD, x, y, BD / 2 + 0.01);
  // Tür an der linken Kante, weit geöffnet
  const hinge = new THREE.Group(); hinge.position.set(-BW / 2, y0 + BH / 2, BD / 2 + 0.035); S.add(hinge);
  const DW = BW - 0.04, DH = BH - 0.04, DT = 0.2, door = new THREE.Group(); door.position.set(DW / 2, 0, DT / 2); hinge.add(door);
  add(door, rbox(DW, DH, DT, 0.04), steel, 0, 0, 0); add(door, rbox(DW - 0.24, DH - 0.24, 0.03, 0.02), steelD, 0, 0, DT / 2 + 0.01);
  const inside = add(door, rbox(DW - 0.3, DH - 0.3, 0.06, 0.02), steelD, 0, 0, -DT / 2 - 0.03);
  for (let i = 0; i < 4; i++) add(door, new THREE.CylinderGeometry(0.035, 0.035, 0.16, 20).rotateZ(PI / 2), steel, DW / 2 - 0.05, -0.55 + i * 0.37, 0);   // Riegel, eingefahren
  const wheel = new THREE.Group(); wheel.position.set(0.1, 0, DT / 2 + 0.05); door.add(wheel);
  add(wheel, new THREE.TorusGeometry(0.2, 0.025, 16, 48), steel); add(wheel, new THREE.CylinderGeometry(0.05, 0.05, 0.08, 24).rotateX(PI / 2), steel);
  for (let k = 0; k < 3; k++) {const sp = add(wheel, new THREE.CylinderGeometry(0.014, 0.014, 0.4, 10), steel); sp.rotation.z = k * PI / 3;}
  const dial = add(door, new THREE.CylinderGeometry(0.09, 0.09, 0.05, 40).rotateX(PI / 2), steelD, 0.1, 0.46, DT / 2 + 0.03);
  // ein paar leere Geldbanderolen auf dem Boden? nein: wirklich leer
  function set(t) {const open = ANIM ? eo(seg(t, 0.05, 0.6)) : 1; hinge.rotation.y = -lerp(0.0, 2.27, open); wheel.rotation.z = ANIM ? -seg(t, 0, 0.12) * 2 : 0;
    glow.intensity = 6 * (ANIM ? seg(t, 0.08, 0.5) : 1); glow2.intensity = 3 * (ANIM ? seg(t, 0.08, 0.5) : 1);
    const u = ANIM ? eio(seg(t, 0, 1)) : 1; cam.position.set(lerp(0.6, 0.3, u), lerp(2.75, 2.6, u), lerp(16.0, 15.0, u)); cam.lookAt(-0.52, 1.42, 0.4);}
  return {sc, set};}

// ---------- 3: DAX als Raster grauer Blöcke, einer rot und abgesackt ----------
function daxScene() {const {sc, key} = stage({hemi: 0.22, key: 2.6, rim: 1.6, env: 0.3, fog: [10, 16.5]}); key.position.set(-4, 9, 3);
  const cols = 6, rows = 5, s = 1.08, greys = [0xd6d6da, 0xc6c6cb, 0xb4b4ba, 0xcfcfd4];
  const R0 = 2, C0 = 3; let red = null; const blocks = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {const x = (c - (cols - 1) / 2) * s, z = (r - (rows - 1) / 2) * s, h = 0.36 + ((r * 7 + c * 3) % 4) * 0.05;
    const isRed = r === R0 && c === C0; const b = add(sc, rbox(0.92, h, 0.92, 0.07), isRed ? mat(RED, {roughness: 0.45, emissive: RED, emissiveIntensity: 0.08}) : mat(greys[(r + c) % 4], {roughness: 0.55}), x, h / 2, z);
    if (isRed) red = {b, h, x, z}; else blocks.push(b);}
  // Boden mit einem Loch unter dem roten Block, darunter ein dunkler Schacht
  {const sh = new THREE.Shape(); sh.moveTo(-20, -20); sh.lineTo(20, -20); sh.lineTo(20, 20); sh.lineTo(-20, 20); sh.closePath(); const hp = new THREE.Path(), a = 0.5;
    hp.moveTo(red.x - a, -red.z - a); hp.lineTo(red.x - a, -red.z + a); hp.lineTo(red.x + a, -red.z + a); hp.lineTo(red.x + a, -red.z - a); hp.closePath(); sh.holes.push(hp);
    const floor = new THREE.Mesh(new THREE.ShapeGeometry(sh).rotateX(-PI / 2), mat(0x0f0f12, {roughness: 0.5})); floor.receiveShadow = true; sc.add(floor);
    const well = new THREE.Mesh(new THREE.BoxGeometry(2 * a, 2.4, 2 * a), new THREE.MeshStandardMaterial({color: 0x0b0b0d, roughness: 0.9, side: THREE.BackSide})); well.position.set(red.x, -1.2, red.z); well.receiveShadow = true; sc.add(well);}
  function set(t) {const d = ANIM ? eio(seg(t, 0.2, 0.8)) : 1; red.b.position.y = red.h / 2 - d * (red.h * 0.82); red.b.rotation.z = 0.1 * d; red.b.rotation.x = -0.07 * d;
    const u = ANIM ? eio(seg(t, 0, 1)) : 1; cam.position.set(lerp(-3.4, -3.1, u), lerp(9.8, 9.3, u), lerp(9.0, 8.5, u)); cam.lookAt(0.75, 0.35, -0.3);}
  return {sc, set};}

// ---------- Ablauf ----------
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
const scenes = {1: await globeScene(), 2: safeScene(), 3: daxScene()};
const TEXT = {
  1: [[['1,9 Mrd. €', 'w'], ['fehlten.', 'r']], 'angeblich auf Treuhandkonten auf den Philippinen', 'Das Geld sollte auf Konten in Asien liegen.', 'Quellen: EY, Wirecard-Mitteilung vom 22.06.2020 · Modell vereinfacht'],
  2: [[['Das Geld.', 'w'], ['War nie da.', 'r']], 'nach Überzeugung der Staatsanwaltschaft München', 'Die Prüfer fanden keine Belege für die Milliarden.', 'Quellen: Staatsanwaltschaft München I, LTO · Modell vereinfacht'],
  3: [[['DAX-Konzern.', 'w'], ['Pleite.', 'r']], 'als erstes Mitglied in der Geschichte des Index', 'Eine Woche später meldete Wirecard Insolvenz an.', 'Quelle: Insolvenzantrag vom 25.06.2020 · Modell vereinfacht']};
let cur = null;
function show(k, t) {const sc = scenes[k]; sc.set(t); if (cur !== k) {cur = k; const [l, sm, sub, src] = TEXT[k]; setTitle(l, sm, sub, src);} renderer.render(sc.sc, cam);}
const DUR = 6.0, CUT = 3.3;
function frame(v) {if (!ANIM) return show(S, 1);
  if (v < CUT) {show('1', v / CUT); const n = eo(seg(v, 0.15, 2.1)); const val = (n * 1.9).toFixed(1).replace('.', ',');
    titleEl.children[0].textContent = val + ' Mrd. €'; titleEl.children[1].style.opacity = seg(v, 2.2, 2.45);}
  else {show('2', (v - CUT) / (DUR - CUT)); titleEl.children[1].style.opacity = seg(v, CUT + 0.9, CUT + 1.1);}}
window.TOTAL = Math.round(DUR * FPSQ);
window.renderFrame = f => frame(f / FPSQ);
frame(ANIM ? +(Q.get('t') || 0) : 0);
window.ready = true;
