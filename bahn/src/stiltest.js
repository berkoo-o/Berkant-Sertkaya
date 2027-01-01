// „Warum ist die Bahn so oft zu spät?“: drei ganz neue Stiltests als Standbilder (17.12.2026), weder Knete noch Plenarsaal noch frühere Looks.
// s=1 „Fallblatt“: riesige Abfahrtstafel mit Klappbuchstaben in einer Bahnhofshalle zur blauen Stunde, Wartende als Silhouetten.
// s=2 „Stellwerk“: altes Gleisbild-Stellwerk im dunklen Raum, leuchtende Gleislinien, ein gestörter Abschnitt rot.
// s=3 „Papier“: Landschaft aus Papierschichten, ein Papier-ICE steht vor einer Baustelle, weiche Papierschatten.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(30, W / H, 0.05, 300);
let BLOOM = null;
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const glow = (c, i) => new THREE.MeshStandardMaterial({color: 0x050505, emissive: c, emissiveIntensity: i, roughness: 0.4});
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const plane = (par, w, h, t, x, y, z, o = {}) => {const m = new THREE.MeshStandardMaterial({map: t, transparent: !!o.alpha, roughness: o.rough ?? 0.7, emissive: o.glow ? 0xffffff : 0, emissiveMap: o.glow ? t : null, emissiveIntensity: o.glow || 0});
  const p = add(par, new THREE.PlaneGeometry(w, h), m, x, y, z); p.castShadow = false; return p;};
const grad = (stops) => tex(16, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const $ = id => document.getElementById(id);
function overlay({title, small, num, numSmall, sub, src, light}) {
  if (title) $('title').innerHTML = title + (small ? `<small>${small}</small>` : ''); else $('title').style.display = 'none';
  if (num) $('num').innerHTML = num + `<small>${numSmall}</small>`; else $('num').style.display = 'none';
  $('sub').textContent = sub; $('src').textContent = src;
  if (light) document.body.classList.add('light');}

// ================================================================== s=1 Fallblatt
function fallblatt() {
  BLOOM = [0.35, 0.4, 0.92]; scene.environmentIntensity = 0.35;
  scene.background = grad([[0, '#0c1733'], [0.3, '#1e3463'], [0.55, '#34497d'], [0.78, '#1b2440'], [1, '#090c16']]);
  scene.fog = new THREE.Fog(0x1d2848, 22, 80);
  scene.add(new THREE.HemisphereLight(0x8ea6dc, 0x121318, 0.35));
  const key = new THREE.DirectionalLight(0xfff0dc, 1.05); key.position.set(-3, 7, 12); key.target.position.set(0, 3.5, 0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, {left: -8, right: 8, top: 9, bottom: -3, near: 1, far: 40}); scene.add(key, key.target);
  const rim = new THREE.DirectionalLight(0x7d9be0, 1.1); rim.position.set(1.5, 6, -10); scene.add(rim);
  const S = grp(scene);
  // the hall: steel arches and purlins against the blue-hour sky, an arched end window with the city behind
  const steel = std(0x2a3142, {roughness: 0.45, metalness: 0.6});
  for (let i = 0; i < 8; i++) {const a = new THREE.Mesh(new THREE.TorusGeometry(10, 0.13, 8, 80, PI), steel); a.position.set(0, 1, -4 - i * 3.6); S.add(a);}
  for (let k = 1; k < 8; k++) {const an = k / 8 * PI, x = Math.cos(an) * 10, y = 1 + Math.sin(an) * 10; const r = add(S, new THREE.CylinderGeometry(0.05, 0.05, 30, 8), steel, x, y, -17); r.rotation.x = PI / 2;}
  {const E = grp(S, 0, 1, -29.5); const fr = new THREE.Mesh(new THREE.TorusGeometry(10, 0.25, 8, 80, PI), steel); E.add(fr);
    for (const x of [-7.5, -5, -2.5, 0, 2.5, 5, 7.5]) {const hgt = Math.sqrt(100 - x * x); add(E, new THREE.BoxGeometry(0.1, hgt, 0.1), steel, x, hgt / 2, 0);}
    for (const y of [2.5, 5, 7.5]) {const hw = Math.sqrt(100 - y * y); add(E, new THREE.BoxGeometry(hw * 2, 0.1, 0.1), steel, 0, y, 0);}}
  {const r = rng(3), win = glow(0xffc27a, 1.4);
    for (let i = 0; i < 16; i++) {const x = -15 + i * 2 + r() * 0.6, h = 3 + r() * 7, w = 1.4 + r() * 0.6; add(S, new THREE.BoxGeometry(w, h, 1), std(0x111a30, {roughness: 0.9}), x, h / 2 - 1, -40);
      for (let j = 0; j < 9; j++) if (r() < 0.45) add(S, new THREE.PlaneGeometry(0.18, 0.24), win, x - w / 2 + 0.25 + r() * (w - 0.5), 0.2 + r() * (h - 1.5), -39.49);}}
  // polished concourse floor with a fine tile grid
  {const t = tex(512, 512, (g, w, h) => {g.fillStyle = '#2a2d35'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(0,0,0,0.55)'; g.lineWidth = 3; for (let i = 0; i <= 4; i++) {g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, h); g.moveTo(0, i * 128); g.lineTo(w, i * 128); g.stroke();}});
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(30, 40); const f = add(S, new THREE.PlaneGeometry(60, 80), new THREE.MeshStandardMaterial({map: t, roughness: 0.3, metalness: 0.15}), 0, 0, -22); f.rotation.x = -PI / 2;}
  // the departure board: dark housing, light bar, header with clock, six rows of split flaps
  const B = grp(S, 0, 4.6, 0); B.rotation.y = 0.08;
  const BW = 4.3, BH = 3.8;
  add(B, rbox(BW, BH, 0.38, 0.07), std(0x15181f, {roughness: 0.5, metalness: 0.35}), 0, 0, 0);
  add(B, rbox(BW - 0.12, BH - 0.12, 0.02, 0.04), std(0x0b0c10, {roughness: 0.7}), 0, 0, 0.19);
  for (const x of [-1.6, 1.6]) add(B, new THREE.CylinderGeometry(0.03, 0.03, 8, 10), steel, x, BH / 2 + 4, 0);
  add(B, new THREE.BoxGeometry(BW - 0.3, 0.03, 0.03), glow(0xfff3e0, 1.4), 0, BH / 2 - 0.07, 0.22);
  const FW = 0.15, FH = 0.4, GX = 0.012, P = FW + GX, CG = 0.12;
  const col0 = -BW / 2 + 0.17, COLS = [[5, col0], [9, col0 + 5 * P + CG], [9, col0 + 14 * P + 2 * CG]];
  plane(B, BW - 0.3, 0.46, tex(2000, 214, (g, w, h) => {T2(g, 'Abfahrt', 0, h / 2, '700 120px "Inter Tight"', '#f2f2ee', 'left'); T2(g, 'Departure', 470, h / 2 + 12, '600 72px "Inter Tight"', '#8f99ad', 'left');}), 0, 1.47, 0.205, {glow: 0.12, alpha: true});
  const lab = (s, x) => plane(B, 1.2, 0.16, tex(560, 76, (g, w, h) => T2(g, s, 0, h / 2, '600 50px Poppins', '#8790a3', 'left')), x + 0.6, 1.12, 0.205, {glow: 0.1, alpha: true});
  lab('Zeit', COLS[0][1]); lab('Ziel', COLS[1][1]); lab('Hinweis', COLS[2][1]);
  // the clock in the header
  {const C = grp(B, BW / 2 - 0.42, 1.47, 0.2);
    const rim2 = add(C, new THREE.CylinderGeometry(0.22, 0.22, 0.05, 48), std(0x2b2f38, {roughness: 0.4, metalness: 0.6}), 0, 0, 0); rim2.rotation.x = PI / 2;
    plane(C, 0.4, 0.4, tex(256, 256, (g, w, h) => {g.fillStyle = '#f4f3ee'; g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, PI * 2); g.fill(); g.fillStyle = '#17181c';
      for (let i = 0; i < 60; i++) {g.save(); g.translate(w / 2, h / 2); g.rotate(i * PI / 30); if (i % 5) g.fillRect(-1.5, -122, 3, 10); else g.fillRect(-5, -124, 10, 30); g.restore();}}), 0, 0, 0.027, {glow: 0.15, alpha: true});
    const hand = (len, wid, a, m, z) => {const g = new THREE.BoxGeometry(wid, len, 0.006); g.translate(0, len / 2 - 0.025, 0); const o = add(C, g, m, 0, 0, z); o.rotation.z = -a; o.castShadow = false;};
    hand(0.12, 0.024, (5 + 46 / 60) / 12 * PI * 2, std(0x17181c), 0.033); hand(0.17, 0.018, 46 / 60 * PI * 2, std(0x17181c), 0.039); hand(0.16, 0.006, 22 / 60 * PI * 2, glow(RED, 0.9), 0.045);}
  const cache = {}, chTex = (ch, col) => {const k = ch + col; if (!cache[k]) cache[k] = tex(128, 170, (g, w, h) => {g.fillStyle = '#202329'; g.fillRect(0, 0, w, h); T2(g, ch, w / 2, h / 2 + 7, '600 132px "Inter Tight"', col);}); return cache[k];};
  const half = (t, upper) => {const c = t.clone(); c.needsUpdate = true; c.repeat.set(1, 0.5); c.offset.set(0, upper ? 0.5 : 0); return c;};
  const flapM = std(0x202329, {roughness: 0.42, metalness: 0.15}), flapGeo = rbox(FW, FH / 2 - 0.006, 0.026, 0.01);
  const face = (par, t, up, y, z) => plane(par, FW - 0.012, FH / 2 - 0.014, half(t, up), 0, y, z, {rough: 0.62});
  function module(x, y, ch, col) {const G = grp(B, x, y, 0.21);
    add(G, flapGeo, flapM, 0, FH / 4, 0); add(G, flapGeo, flapM, 0, -FH / 4, 0); const t = chTex(ch, col); face(G, t, true, FH / 4, 0.0135); face(G, t, false, -FH / 4, 0.0135);
    add(G, new THREE.BoxGeometry(FW + 0.006, 0.007, 0.03), std(0x08090b), 0, 0, 0.002).castShadow = false; return G;}
  const ROWS = [['17:42', 'HAMBURG', '+25 MIN', 1], ['17:51', 'STUTTGART', '', 0], ['18:03', 'MÜNCHEN', 'FÄLLT AUS', 1], ['18:10', 'BERLIN', '', 0], ['18:16', 'KÖLN', '+40 MIN', 1], ['18:24', 'FRANKFURT', '', 0]];
  ROWS.forEach((r, ri) => {const y = 0.78 - ri * 0.46; COLS.forEach(([n, x0], ci) => {const s = r[ci].padEnd(n, ' ').slice(0, n);
    for (let k = 0; k < n; k++) module(x0 + k * P + FW / 2, y, s[k], ci === 2 && r[3] ? '#ff3b45' : '#f1f0ea');});});
  // people waiting, seen from behind, looking up at the board
  const person = (x, z, s, coat, hat, extra) => {const Pn = grp(S, x, 0, z); Pn.scale.setScalar(s); Pn.rotation.y = x * 0.06;
    const dark = std(0x0e0f13, {roughness: 0.85}), cm = std(coat, {roughness: 0.85}), skin = std(0x8a6a56, {roughness: 0.7});
    for (const lx of [-0.09, 0.09]) add(Pn, new THREE.CapsuleGeometry(0.075, 0.62, 6, 12), dark, lx, 0.42, 0);
    const body = add(Pn, new THREE.CapsuleGeometry(0.2, 0.52, 8, 16), cm, 0, 1.13, 0); body.scale.set(1.1, 1, 0.72);
    for (const sx of [-1, 1]) {const a = add(Pn, new THREE.CapsuleGeometry(0.06, 0.5, 6, 10), cm, sx * 0.24, 1.12, 0); a.rotation.z = sx * 0.12;}
    add(Pn, new THREE.CylinderGeometry(0.05, 0.06, 0.08, 12), skin, 0, 1.5, 0);
    add(Pn, new THREE.SphereGeometry(0.115, 20, 16), skin, 0, 1.62, 0);
    const hair = add(Pn, new THREE.SphereGeometry(hat === 'beanie' ? 0.124 : 0.121, 20, 12, 0, PI * 2, 0, PI * 0.62), std(hat === 'beanie' ? 0x2b3650 : hat, {roughness: 0.95}), 0, 1.625, 0); hair.rotation.x = 0.55;
    if (extra === 'backpack') add(Pn, rbox(0.3, 0.38, 0.15, 0.05), std(0x2f3d33, {roughness: 0.85}), 0, 1.15, 0.2);
    if (extra === 'case') {const c = grp(Pn, 0.42, 0, 0.05); add(c, rbox(0.3, 0.46, 0.2, 0.04), std(0x46506a, {roughness: 0.5}), 0, 0.29, 0); add(c, new THREE.CylinderGeometry(0.012, 0.012, 0.42, 8), steel, 0, 0.73, 0);}
    if (extra === 'bag') add(Pn, rbox(0.24, 0.28, 0.1, 0.03), std(0x6b5233, {roughness: 0.8}), -0.32, 0.82, 0);};
  person(-1.72, 6.8, 1.0, 0x161a26, 0x1c1410, 'backpack'); person(-0.5, 5.3, 0.96, 0x251e28, 'beanie', 'bag'); person(0.75, 6.3, 1.02, 0x172222, 0x120e0c, 'case'); person(1.7, 4.0, 0.95, 0x251f18, 0x22180f, '');
  for (const x of [-6, 6]) {const L = new THREE.PointLight(0xffd29a, 25, 14, 2); L.position.set(x, 7, 3); scene.add(L);}
  cam.fov = 34; cam.position.set(-0.9, 0.95, 15.5); cam.lookAt(0.1, 3.88, 0); cam.updateProjectionMatrix();
  overlay({title: 'Warum ist die Bahn so oft zu spät?', sub: 'Fast jeder zweite Fernzug kommt zu spät.', src: 'Quelle: Deutsche Bahn, Pünktlichkeit November 2026 (vorläufig) · Modell vereinfacht'});}

// ================================================================== s=2 Stellwerk
function stellwerk() {
  BLOOM = [0.75, 0.35, 0.72]; scene.environmentIntensity = 0.25;
  scene.background = new THREE.Color(0x060708);
  scene.add(new THREE.HemisphereLight(0xcfd8d0, 0x050606, 0.12));
  const key = new THREE.DirectionalLight(0xeef2ea, 0.38); key.position.set(1.5, 6, 9); key.castShadow = true; key.shadow.mapSize.set(2048, 2048); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4}); scene.add(key);
  const warm = new THREE.PointLight(0xffcf90, 4, 9, 2); warm.position.set(-2.6, -2.2, 2.6); scene.add(warm);
  const P = grp(scene, 0, 0.35, 0); P.rotation.x = -0.42;
  const C = 20, R = 18, TS = 0.18, w = C * TS, h = R * TS;
  const X = c => -w / 2 + (c + 0.5) * TS, Y = r => h / 2 - (r + 0.5) * TS;
  const frameM = std(0x5e5a52, {roughness: 0.6, metalness: 0.25}), screwM = std(0x8f9a92, {roughness: 0.4, metalness: 0.6});
  add(P, rbox(w + 0.5, h + 0.78, 0.16, 0.05), frameM, 0, 0.08, -0.1);
  add(P, new THREE.BoxGeometry(w + 0.04, h + 0.04, 0.03), std(0x0a0c0b), 0, 0, -0.005);
  const tileM = std(0x243129, {roughness: 0.85}), tileGeo = rbox(TS - 0.012, TS - 0.012, 0.022, 0.004);
  const tiles = new THREE.InstancedMesh(tileGeo, tileM, C * R); let n = 0; const m4 = new THREE.Matrix4();
  for (let c = 0; c < C; c++) for (let r = 0; r < R; r++) tiles.setMatrixAt(n++, m4.makeTranslation(X(c), Y(r), 0.011)); tiles.receiveShadow = true; P.add(tiles);
  const LM = {w: glow(0xdfe4dc, 0.55), y: glow(0xffa000, 1.25), r: glow(0xff1424, 1.5), g: glow(0x2bff6a, 1.2), o: std(0x1a1d1c)};
  const seg = (c1, r1, c2, r2, m, cut = 0.025) => {const x1 = X(c1), y1 = Y(r1), x2 = X(c2), y2 = Y(r2), dx = x2 - x1, dy = y2 - y1, L = Math.hypot(dx, dy) - cut * 2;
    const s = add(P, new THREE.BoxGeometry(L, 0.05, 0.014), LM[m], (x1 + x2) / 2, (y1 + y2) / 2, 0.03); s.rotation.z = Math.atan2(dy, dx); s.castShadow = false;};
  // a station with three tracks on the through line, a branch to the north-east and a siding (route set yellow, disturbed section red)
  seg(0, 9, 4, 9, 'y'); seg(4, 9, 6, 7, 'y'); seg(6, 7, 13, 7, 'y'); seg(13, 7, 15, 9, 'y'); seg(15, 9, 19, 9, 'y');
  seg(4, 9, 6, 9, 'w'); seg(6, 9, 13, 9, 'r'); seg(13, 9, 15, 9, 'w');
  seg(4, 9, 6, 11, 'w'); seg(6, 11, 13, 11, 'w'); seg(13, 11, 15, 9, 'w');
  seg(12, 7, 15, 4, 'w'); seg(15, 4, 19, 4, 'w'); seg(10, 11, 12, 13, 'w'); seg(12, 13, 17, 13, 'w');
  seg(0, 15, 19, 15, 'w');
  // signal lamps, push buttons, track numbers, train number windows
  const lamp = (c, r, m) => {const l = add(P, new THREE.CylinderGeometry(0.032, 0.032, 0.02, 18), LM[m], X(c), Y(r), 0.035); l.rotation.x = PI / 2; l.castShadow = false;
    const ring = add(P, new THREE.TorusGeometry(0.038, 0.008, 8, 20), screwM, X(c), Y(r), 0.034); ring.castShadow = false;};
  lamp(5.6, 6.45, 'g'); lamp(13.4, 6.45, 'g'); lamp(5.6, 8.45, 'r'); lamp(13.4, 8.45, 'r'); lamp(5.6, 10.45, 'o'); lamp(13.4, 10.45, 'o'); lamp(1.5, 8.45, 'g'); lamp(17.5, 8.45, 'g');
  const btn = (c, r, col) => {const b = add(P, new THREE.CylinderGeometry(0.045, 0.05, 0.04, 20), std(col, {roughness: 0.45}), X(c), Y(r), 0.04); b.rotation.x = PI / 2;};
  for (const [c, r] of [[6, 7.5], [6, 9.5], [6, 11.5], [13, 7.5], [13, 9.5], [13, 11.5]]) btn(c, r, 0xe9e4d6);
  for (const [c, r] of [[1, 9.6], [18, 9.6], [18, 4.6], [16, 13.6], [2, 15.6], [17, 15.6], [9.5, 2], [10.5, 2], [11.5, 2]]) btn(c, r, 0x1c1f1e);
  const plate = (c, r, s, wd = 0.2) => plane(P, wd, 0.1, tex(Math.round(wd * 1200), 120, (g, w2, h2) => {g.fillStyle = '#efece2'; g.fillRect(0, 0, w2, h2); T2(g, s, w2 / 2, h2 / 2 + 3, '700 72px "Inter Tight"', '#18191a');}), X(c), Y(r), 0.024);
  plate(7.4, 6.35, '1'); plate(7.4, 8.35, '2'); plate(7.4, 10.35, '3'); plate(17.0, 3.35, 'nach Köln', 0.52); plate(2.2, 14.35, 'Gütergleis', 0.56);
  const znr = (c, r, s, col) => plane(P, 0.5, 0.11, tex(500, 110, (g, w2, h2) => {g.fillStyle = '#07090a'; g.fillRect(0, 0, w2, h2); T2(g, s, w2 / 2, h2 / 2 + 3, '600 70px "Inter Tight"', col);}), X(c), Y(r), 0.025, {glow: 0.9});
  znr(9.9, 6.35, 'ICE 578', '#ffd38a'); znr(9.9, 8.35, 'ICE 1027', '#ff8a8a'); znr(16.3, 8.35, 'IC 2213', '#ffd38a');
  // frame details: brass plate, fault lamp with label, counters and a row of buttons in the bottom rail
  plane(P, 1.5, 0.2, tex(900, 120, (g, w2, h2) => {const gr = g.createLinearGradient(0, 0, 0, h2); gr.addColorStop(0, '#d8b765'); gr.addColorStop(1, '#a8873e'); g.fillStyle = gr; g.fillRect(0, 0, w2, h2);
    g.strokeStyle = '#6e5420'; g.lineWidth = 6; g.strokeRect(5, 5, w2 - 10, h2 - 10); T2(g, 'STELLWERK', w2 / 2, h2 / 2 + 4, '800 74px "Inter Tight"', '#3a2c10');}), 0, h / 2 + 0.28, -0.015, {rough: 0.3, glow: 0.22});
  {const l = add(P, new THREE.CylinderGeometry(0.06, 0.06, 0.04, 24), glow(0xff1424, 1.6), w / 2 - 0.25, h / 2 + 0.28, 0.0); l.rotation.x = PI / 2;
    plane(P, 0.46, 0.1, tex(460, 100, (g, w2, h2) => {g.fillStyle = '#efece2'; g.fillRect(0, 0, w2, h2); T2(g, 'STÖRUNG', w2 / 2, h2 / 2 + 3, '700 64px "Inter Tight"', '#18191a');}), w / 2 - 0.62, h / 2 + 0.28, -0.015);}
  for (let i = 0; i < 3; i++) plane(P, 0.34, 0.13, tex(340, 130, (g, w2, h2) => {g.fillStyle = '#101211'; g.fillRect(0, 0, w2, h2); for (let k = 0; k < 4; k++) {g.fillStyle = '#1d201f'; g.fillRect(14 + k * 80, 14, 72, h2 - 28); T2(g, '0847'[k], 50 + k * 80, h2 / 2 + 3, '700 80px "Inter Tight"', '#cfccc2');}}),
    -w / 2 + 0.35 + i * 0.45, -h / 2 - 0.22, -0.015);
  for (let i = 0; i < 9; i++) {const b = add(P, new THREE.CylinderGeometry(0.045, 0.05, 0.04, 20), std(i === 4 ? 0x8d8a82 : 0x1c1f1e, {roughness: 0.45}), 0.0 + i * 0.19, -h / 2 - 0.22, 0.0); b.rotation.x = PI / 2;}
  for (const [sx, sy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {const s = add(P, new THREE.CylinderGeometry(0.035, 0.035, 0.02, 14), screwM, sx * (w / 2 + 0.14), sy * (h / 2 + 0.14) + (sy > 0 ? 0.24 : -0.1), 0.0); s.rotation.x = PI / 2;}
  cam.fov = 30; cam.position.set(0.2, 4.3, 14.6); cam.lookAt(0.0, 0.2, 0); cam.updateProjectionMatrix();
  overlay({num: '55 %', numSmall: 'der Fernzüge waren im November 2026 pünktlich', sub: 'Weichen und Stellwerke gehen schneller kaputt, als die Bahn sie reparieren kann.', src: 'Quelle: Deutsche Bahn, DB InfraGO · Modell vereinfacht'});}

// ================================================================== s=3 Papier
function papier() {
  BLOOM = null;
  const grain = (col, seed) => tex(256, 256, (g, w, h) => {g.fillStyle = col; g.fillRect(0, 0, w, h); const r = rng(seed);
    for (let i = 0; i < 2200; i++) {g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '70,50,30'},${0.035 + r() * 0.05})`; const s = 0.8 + r() * 1.6; g.fillRect(r() * w, r() * h, s, s);}});
  const pm = {}; const paper = (col, seed = 1) => {const k = col + seed; if (!pm[k]) {const t = grain(col, seed); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.5, 1.5); pm[k] = new THREE.MeshStandardMaterial({map: t, roughness: 0.95});} return pm[k];};
  scene.background = tex(270, 480, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#8cc4dc'); gr.addColorStop(0.42, '#c3e1e6'); gr.addColorStop(0.7, '#f1e8d4'); gr.addColorStop(1, '#f1e8d4'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    const r = rng(5); for (let i = 0; i < 2500; i++) {g.fillStyle = `rgba(255,255,255,${0.05 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 0.7, 0.7);}});
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd7cbb3, 0.62)); scene.environmentIntensity = 0.3;
  const key = new THREE.DirectionalLight(0xfff3e0, 1.75); key.position.set(-2.2, 4.6, 9); key.shadow.intensity = 0.6; key.target.position.set(0, 2.6, 0); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.01;
  Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30}); scene.add(key, key.target);
  const S = grp(scene);
  const ext = (sh, d = 0.035) => new THREE.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false, curveSegments: 10});
  const layer = (z, col, seed, f, bottom = -1.5) => {const sh = new THREE.Shape(); sh.moveTo(-5, bottom); for (let i = 0; i <= 200; i++) {const x = -5 + i * 0.05; sh.lineTo(x, f(x));} sh.lineTo(5, bottom); sh.closePath(); return add(S, ext(sh), paper(col, seed), 0, 0, z);};
  const shp = (pts) => {const sh = new THREE.Shape(); sh.moveTo(pts[0][0], pts[0][1]); for (const [x, y] of pts.slice(1)) sh.lineTo(x, y); sh.closePath(); return sh;};
  const cut = (par, sh, col, seed, x, y, z, d = 0.03) => add(par, ext(sh, d), paper(col, seed), x, y, z);
  const circ = r => {const s = new THREE.Shape(); s.absarc(0, 0, r, 0, PI * 2, false); return s;};
  // sun, birds and clouds hanging on threads
  cut(S, circ(0.4), '#f3c75a', 2, 1.0, 4.45, -3.2); cut(S, circ(0.3), '#f7d97f', 3, 1.0, 4.45, -3.15);
  for (const [bx, by] of [[1.75, 4.05], [1.98, 4.18], [1.6, 4.22]]) {const b = shp([[-0.07, 0.02], [0, -0.015], [0.07, 0.02], [0.07, 0.005], [0, -0.03], [-0.07, 0.005]]); cut(S, b, '#4b5560', 4, bx, by, -2.4, 0.01);}
  const cloud = (x, y, z, s, thread = true) => {const C = grp(S, x, y, z); C.scale.setScalar(s); const sh = new THREE.Shape(); sh.moveTo(-0.62, 0); sh.lineTo(0.62, 0); sh.absarc(0.38, 0.17, 0.24, -PI / 2.6, PI * 0.85, false); sh.absarc(0.0, 0.28, 0.32, 0.15, PI * 0.95, false); sh.absarc(-0.42, 0.15, 0.22, 0.35, PI * 1.45, false); sh.closePath();
    add(C, ext(sh, 0.03), paper('#fbfaf5', 40), 0, 0, 0); if (thread) add(C, new THREE.CylinderGeometry(0.004, 0.004, 4, 4), std(0x8a8578), 0.0, 2.3, 0.015);};
  cloud(-1.05, 5.0, -2.0, 0.9); cloud(1.35, 5.6, -2.6, 0.7); cloud(-0.2, 3.95, -2.9, 0.55, false);
  // far mountains with snow, hills with a little village, the railway embankment, the meadow in front
  layer(-3.4, '#8fa9c2', 11, x => 4.0 + 0.5 * Math.max(0, 1 - Math.abs(x + 0.9) / 1.3) + 0.38 * Math.max(0, 1 - Math.abs(x - 1.3) / 1.0) + 0.12 * Math.sin(x * 2.1));
  {const mt = x => 4.0 + 0.5 * Math.max(0, 1 - Math.abs(x + 0.9) / 1.3) + 0.38 * Math.max(0, 1 - Math.abs(x - 1.3) / 1.0) + 0.12 * Math.sin(x * 2.1);
    for (const [a, b] of [[-1.6, -0.2], [0.8, 1.8]]) {const xs = []; for (let i = 0; i <= 120; i++) {const x = a + (b - a) * i / 120; if (mt(x) > 4.3) xs.push(x);} if (xs.length < 3) continue;
      const sh = new THREE.Shape(); sh.moveTo(xs[0], 4.3); for (const x of xs) sh.lineTo(x, mt(x)); sh.lineTo(xs[xs.length - 1], 4.3);
      for (let k = 6; k >= 0; k--) {const x = xs[0] + (xs[xs.length - 1] - xs[0]) * k / 6; sh.lineTo(x, 4.3 - 0.05 * (k % 2));} sh.closePath(); add(S, ext(sh), paper('#f7f6f1', 12), 0, 0, -3.35);}}
  layer(-2.6, '#b2d4ab', 13, x => 3.55 + 0.22 * Math.sin(x * 1.1 + 0.6) + 0.07 * Math.sin(x * 3.3));
  layer(-1.9, '#8cc58e', 14, x => 3.1 + 0.25 * Math.sin(x * 0.9 + 2.2) + 0.06 * Math.sin(x * 4.1));
  {const V = grp(S, 0, 0, -1.85); const house = (x, y, w, h, wall, roof) => {cut(V, shp([[-w / 2, 0], [w / 2, 0], [w / 2, h], [-w / 2, h]]), wall, 21, x, y, 0, 0.02);
      cut(V, shp([[-w / 2 - 0.03, h], [w / 2 + 0.03, h], [0, h + w * 0.55]]), roof, 22, x, y, 0.005, 0.02); cut(V, shp([[-0.02, 0], [0.02, 0], [0.02, 0.05], [-0.02, 0.05]]), '#4a4f58', 23, x, y + h * 0.45, 0.022, 0.005);};
    house(-1.2, 3.05, 0.18, 0.13, '#f3ead8', '#c97c5d'); house(-0.95, 3.0, 0.15, 0.11, '#efe1c6', '#8c6a5a'); house(1.1, 3.1, 0.17, 0.12, '#f3ead8', '#c97c5d');
    cut(V, shp([[-0.05, 0], [0.05, 0], [0.05, 0.3], [-0.05, 0.3]]), '#efe1c6', 24, -0.72, 3.0, 0, 0.02); cut(V, shp([[-0.06, 0.3], [0.06, 0.3], [0, 0.48]]), '#6c7a8c', 25, -0.72, 3.0, 0.005, 0.02);}
  layer(-1.2, '#6bb27c', 15, x => 2.62 + 0.14 * Math.sin(x * 1.4 + 1.0) + 0.05 * Math.sin(x * 5.0));
  const pine = (par, x, y, z, s, col, seed) => {const T = grp(par, x, y, z); T.scale.setScalar(s); cut(T, shp([[-0.025, 0], [0.025, 0], [0.025, 0.14], [-0.025, 0.14]]), '#8a6a4a', seed, 0, 0, 0, 0.015);
    for (let i = 0; i < 3; i++) {const wd = 0.2 - i * 0.045; cut(T, shp([[-wd, 0], [wd, 0], [0, 0.26]]), col, seed + i, 0, 0.1 + i * 0.12, 0.006 * i, 0.015);}};
  const round = (par, x, y, z, s, col, seed) => {const T = grp(par, x, y, z); T.scale.setScalar(s); cut(T, shp([[-0.02, 0], [0.02, 0], [0.02, 0.18], [-0.02, 0.18]]), '#8a6a4a', seed, 0, 0, 0, 0.015); cut(T, circ(0.16), col, seed + 1, 0, 0.3, 0.01, 0.02);};
  pine(S, -1.55, 2.6, -1.15, 1.1, '#3f8f62', 30); pine(S, -1.3, 2.62, -1.15, 0.8, '#4f9d6c', 33); round(S, 1.5, 2.55, -1.15, 0.9, '#5aa874', 36); pine(S, 1.25, 2.58, -1.15, 0.7, '#3f8f62', 39);
  // embankment with track, a signal at red and the construction site where the rails end
  const TY = 1.98;
  layer(-0.5, '#d8c7a2', 16, x => TY + 0.005 * Math.sin(x * 20));
  add(S, new THREE.BoxGeometry(5.68, 0.045, 0.02), paper('#5d5956', 17), -5 + 5.68 / 2, TY + 0.035, -0.44);
  for (let i = 0; i < 30; i++) {const x = -4.9 + i * 0.2; add(S, new THREE.BoxGeometry(0.07, 0.035, 0.015), paper(x < 0.7 ? '#7a6a58' : '#8c7a66', 18), x, TY + 0.012, x < 0.7 ? -0.425 : -0.43);}
  // the paper ICE: white silhouette, dark window band, red stripe, bogies and pantograph
  const TR = grp(S, 0.0, TY + 0.07, -0.32);
  const nose = 0.62, bodyH = 0.5, x0 = -4.2;
  const body = new THREE.Shape(); body.moveTo(x0, 0.06); body.lineTo(0, 0.06); body.bezierCurveTo(0.35, 0.06, nose, 0.1, nose, 0.17); body.bezierCurveTo(nose - 0.05, 0.32, 0.25, bodyH, 0, bodyH); body.lineTo(x0, bodyH); body.closePath();
  cut(TR, body, '#fbfaf6', 50, 0, 0, 0, 0.04);
  const band = new THREE.Shape(); band.moveTo(x0, 0.29); band.lineTo(-0.05, 0.29); band.lineTo(-0.05, 0.4); band.lineTo(x0, 0.4); band.closePath(); cut(TR, band, '#2c333c', 51, 0, 0, 0.041, 0.006);
  cut(TR, shp([[0.08, 0.3], [0.34, 0.3], [0.2, 0.43], [0.05, 0.45]]), '#2c333c', 51, 0, 0, 0.041, 0.006);
  for (const jx of [-1.45, -3.0]) cut(TR, shp([[jx - 0.02, 0.06], [jx + 0.02, 0.06], [jx + 0.02, bodyH], [jx - 0.02, bodyH]]), '#cfccc4', 52, 0, 0, 0.041, 0.004);
  for (let i = 0; i < 18; i++) {const wx = -4.1 + i * 0.22; if (Math.abs(wx + 1.45) < 0.08 || Math.abs(wx + 3.0) < 0.08 || wx > -0.15) continue; cut(TR, shp([[wx, 0.3], [wx + 0.012, 0.3], [wx + 0.012, 0.39], [wx, 0.39]]), '#e9e6de', 53, 0, 0, 0.048, 0.003);}
  const stripe = new THREE.Shape(); stripe.moveTo(x0, 0.16); stripe.lineTo(0.45, 0.16); stripe.lineTo(0.5, 0.19); stripe.lineTo(x0, 0.19); stripe.closePath(); cut(TR, stripe, '#E01E2B', 54, 0, 0, 0.041, 0.006);
  for (const dx of [-0.55, -1.0, -1.9, -2.6, -3.4]) {cut(TR, shp([[dx - 0.2, -0.02], [dx + 0.2, -0.02], [dx + 0.17, 0.07], [dx - 0.17, 0.07]]), '#46474a', 55, 0, 0, 0.042, 0.01);
    for (const wx of [-0.1, 0.1]) cut(TR, circ(0.045), '#2b2c2e', 56, dx + wx, 0.0, 0.052, 0.008);}
  cut(TR, shp([[-0.9, bodyH], [-0.55, bodyH + 0.16], [-0.53, bodyH + 0.15], [-0.86, bodyH]]), '#5d5956', 57, 0, 0, 0.02, 0.008); cut(TR, shp([[-0.62, bodyH + 0.15], [-0.42, bodyH + 0.15], [-0.42, bodyH + 0.17], [-0.62, bodyH + 0.17]]), '#5d5956', 57, 0, 0, 0.02, 0.008);
  cut(TR, circ(0.025), '#fff6c8', 58, 0.52, 0.13, 0.042, 0.006);
  // signal showing red in front of the construction site
  {const G = grp(S, 0.74, TY, -0.38); cut(G, shp([[-0.018, 0], [0.018, 0], [0.018, 0.75], [-0.018, 0.75]]), '#5d6670', 60, 0, 0, 0, 0.02);
    cut(G, shp([[-0.07, 0.62], [0.07, 0.62], [0.07, 0.95], [-0.07, 0.95]]), '#2a2e33', 61, 0, 0, 0.02, 0.02);
    const l = add(G, new THREE.CylinderGeometry(0.038, 0.038, 0.01, 24), glow(0xff1c2a, 2.4), 0, 0.86, 0.045); l.rotation.x = PI / 2;
    cut(G, circ(0.036), '#43484e', 62, 0, 0.71, 0.04, 0.006);}
  {const G = grp(S, 0, TY, -0.36); const bar = tex(256, 48, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#fbfaf6' : '#f2b233'; g.beginPath(); g.moveTo(i * 36, 0); g.lineTo(i * 36 + 36, 0); g.lineTo(i * 36 + 12, h); g.lineTo(i * 36 - 24, h); g.fill();}});
    for (const x of [1.02, 1.42]) cut(G, shp([[-0.015, 0], [0.015, 0], [0.015, 0.36], [-0.015, 0.36]]), '#f4efe4', 63, x, 0, 0, 0.015);
    add(G, new THREE.BoxGeometry(0.52, 0.09, 0.015), new THREE.MeshStandardMaterial({map: bar, roughness: 0.95}), 1.22, 0.3, 0.02);
    for (const [x, s] of [[1.6, 1], [1.72, 0.8]]) {const K = grp(G, x, 0, 0.03); K.scale.setScalar(s); cut(K, shp([[-0.05, 0], [0.05, 0], [0.012, 0.2], [-0.012, 0.2]]), '#f08a3a', 64, 0, 0, 0, 0.015); cut(K, shp([[-0.03, 0.07], [0.03, 0.07], [0.022, 0.11], [-0.022, 0.11]]), '#fbfaf6', 65, 0, 0, 0.016, 0.004);}
    cut(G, shp([[1.1, 0], [1.75, 0], [1.6, 0.14], [1.3, 0.16]]), '#a99a83', 66, 0, 0, -0.06, 0.02);
    const dg = grp(G, 1.52, 0.1, -0.1); cut(dg, shp([[-0.2, 0], [0.22, 0], [0.22, 0.17], [-0.2, 0.17]]), '#f2c14e', 67, 0, 0.05, 0, 0.03); cut(dg, shp([[-0.02, 0.22], [0.16, 0.22], [0.16, 0.36], [-0.02, 0.36]]), '#f2c14e', 67, 0, 0, 0, 0.03);
    cut(dg, shp([[0.01, 0.25], [0.13, 0.25], [0.13, 0.33], [0.01, 0.33]]), '#2c333c', 51, 0, 0, 0.031, 0.004);
    cut(dg, shp([[-0.24, -0.04], [0.26, -0.04], [0.26, 0.05], [-0.24, 0.05]]), '#3f4042', 68, 0, 0, 0.005, 0.03);
    const a1 = cut(dg, shp([[0, -0.02], [0.36, -0.02], [0.36, 0.02], [0, 0.02]]), '#e0a93a', 69, -0.18, 0.2, 0.034, 0.02); a1.rotation.z = 2.4;
    const a2 = cut(dg, shp([[0, -0.018], [0.24, -0.018], [0.24, 0.018], [0, 0.018]]), '#e0a93a', 69, -0.44, 0.43, 0.036, 0.02); a2.rotation.z = 4.3;
    const wk = grp(G, 1.92, 0, 0.0); cut(wk, shp([[-0.025, 0], [0.025, 0], [0.025, 0.12], [-0.025, 0.12]]), '#3d4b66', 70, 0, 0, 0, 0.015); cut(wk, shp([[-0.035, 0.12], [0.035, 0.12], [0.035, 0.24], [-0.035, 0.24]]), '#f08a3a', 71, 0, 0, 0, 0.015);
    cut(wk, circ(0.03), '#d9b08c', 72, 0, 0.28, 0, 0.015); cut(wk, shp([[-0.038, 0.29], [0.038, 0.29], [0.03, 0.32], [-0.03, 0.32]]), '#f2c14e', 67, 0, 0, 0.002, 0.015);}
  // meadow in front with bushes and a fence, a darker grass layer at the bottom
  layer(0.3, '#5ba56f', 80, x => 1.74 + 0.05 * Math.sin(x * 2.2 + 0.4) + 0.025 * Math.sin(x * 7));
  for (const [x, s, c] of [[-1.45, 1.0, '#4e9a68'], [-1.2, 0.75, '#5aa874'], [1.35, 0.9, '#4e9a68'], [-0.4, 0.6, '#5aa874'], [0.55, 0.7, '#4e9a68']]) {const B = grp(S, x, 1.66, 0.36); B.scale.setScalar(s);
    cut(B, circ(0.12), c, 81, 0, 0.06, 0, 0.02); cut(B, circ(0.09), c, 82, -0.12, 0.02, 0.01, 0.02); cut(B, circ(0.09), c, 83, 0.13, 0.03, 0.012, 0.02);}
  {const F = grp(S, 0, 1.62, 0.4); for (let i = 0; i < 26; i++) cut(F, shp([[-0.012, 0], [0.012, 0], [0.012, 0.13], [0, 0.15], [-0.012, 0.13]]), '#fbfaf6', 84, -1.8 + i * 0.145, 0, 0, 0.008);
    cut(F, shp([[-1.85, 0.08], [1.85, 0.08], [1.85, 0.1], [-1.85, 0.1]]), '#fbfaf6', 85, 0, 0, 0.01, 0.006);}
  layer(0.75, '#4f9466', 86, x => 0.62 + 0.07 * Math.sin(x * 1.8 + 2) + 0.03 * Math.sin(x * 6.5));
  cam.fov = 24; cam.position.set(0.32, 3.0, 14); cam.lookAt(0.32, 3.0, 0); cam.updateProjectionMatrix();
  overlay({title: 'Warum ist die Bahn so oft zu spät?', small: 'Der Grund liegt meistens nicht am Zug', sub: 'Laut Bahn gehen rund 80 Prozent der Verspätungen auf das Netz zurück.', src: 'Quelle: Deutsche Bahn (Angabe von Bahnchefin Evelyn Palla, umstritten) · Modell vereinfacht', light: true});}

({1: fallblatt, 2: stellwerk, 3: papier})[STYLE]();
if (BLOOM) {const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}); const comp = new EffectComposer(renderer, rt); comp.setPixelRatio(1); comp.setSize(W, H);
  comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), BLOOM[0], BLOOM[1], BLOOM[2])); comp.addPass(new OutputPass()); comp.render();}
else renderer.render(scene, cam);
window.ready = true;
