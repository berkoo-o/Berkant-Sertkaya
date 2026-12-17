// „Rundfunkverträge kündigen?“ (Landtag Sachsen-Anhalt, 16.12.2026) im Look Architekturmodell: der Plenarsaal aus landtag/src/saal.js mit 83 Plätzen.
// Hook: der Stempel „GEKÜNDIGT“ fährt auf die sieben Vertragsmappen zu und bleibt darüber stehen (Rot = roter Faden: Stempel und gestrichelter Umriss).
// Danach: 43 Plätze werden gold, 39 dunkelblau, einer bleibt neutral (Tafel, Balken), 7 Verträge, Kalender 31.12.2029, Ja-Seite und Nein-Seite,
// noch nichts gekündigt (Stempel senkt sich und hebt wieder ab, die Waage schwankt), 18,36 € auf der Zeitleiste, drei MDR-Länder, Frage.
// Zeiten: v = Stimm-Zeit (voice/words.json, Take 1).
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15;
const W = 1080, H = 1920, PI = Math.PI;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '800 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
let seed = 11; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eo = u => 1 - Math.pow(1 - u, 3);
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const angLerp = (a, b, u) => {const d = ((b - a) % (2 * PI) + 3 * PI) % (2 * PI) - PI; return a + d * u;};

// ------------------------------------------------------------------ timeline (voice time v)
const OUT0 = 64.3, END_V = 67.3;
// neuer Einstieg (Hook-Take 2): bis CUT läuft die Stimme neu, danach Take 1 um D früher. Alle alten Zeiten bleiben „alte Stimm-Zeit“ v = vOld(vn).
const D = 2.475, CUT = 7.225, HK = 9.70 / CUT, vOld = vn => vn < CUT ? vn * HK : vn + D;
let VN = 0;   // neue Stimm-Zeit des aktuellen Bilds (für die Wort-genauen Bewegungen im Einstieg)
const TM = {ja: 12.04, nein: 13.04, sieben: 14.6, jahr: 18.64, afd: 20.47, bsw: 25.2, gegen: 28.64, nichts: 32.41, reg: 34.48, ob: 36.4, mdr: 39.76, beitrag: 44.45, zahl: 45.6, ob2: 49.52,
  offen: 52.56, mdr2: 53.4, lsa: 56.44, frage: 59.17, richtig: 60.16, fehler: 61.48, komm: 62.44};

// ------------------------------------------------------------------ renderer, light (look 1, tuned by the depth check)
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.02; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const cam = new THREE.PerspectiveCamera(26, W / H, 1, 80);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 2, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
document.body.classList.add('light');
scene.background = tex(540, 960, (g, w, h) => {const r = g.createRadialGradient(w / 2, h * 0.5, 60, w / 2, h * 0.5, h * 0.62); r.addColorStop(0, '#f3efe8'); r.addColorStop(0.55, '#e4ddd2'); r.addColorStop(1, '#c8bfb1'); g.fillStyle = r; g.fillRect(0, 0, w, h);
  const id = g.getImageData(0, 0, w, h), d = id.data; for (let i = 0; i < d.length; i += 4) {const n = (R() - 0.5) * 6; d[i] += n; d[i + 1] += n; d[i + 2] += n;} g.putImageData(id, 0, 0);});
const HEMI = new THREE.HemisphereLight(0xf6f2ff, 0x86735e, 0.42); scene.add(HEMI);
const FILL = new THREE.DirectionalLight(0xc8d8ff, 0.8); FILL.position.set(4.5, 2.6, 4.0); scene.add(FILL);
const key = new THREE.DirectionalLight(0xffe0bd, 3.5); key.position.set(-4.4, 4.4, 2.0); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 4; key.shadow.bias = -0.0005; key.shadow.normalBias = 0.01;
Object.assign(key.shadow.camera, {left: -3.6, right: 3.6, top: 3.6, bottom: -3.6, near: 0.5, far: 20}); key.target.position.set(0, 0, -0.6); scene.add(key, key.target);
const KEYC = new THREE.Color(0xffe0bd), KEYA = new THREE.Color(0xfff6ee);

// ------------------------------------------------------------------ materials
const wood = (base, line) => tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 90; i++) {g.strokeStyle = line; g.globalAlpha = 0.05 + R() * 0.08; g.lineWidth = 1 + R() * 3; g.beginPath(); const y = R() * h; g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + (R() - 0.5) * 20, w * 0.7, y + (R() - 0.5) * 20, w, y + (R() - 0.5) * 14); g.stroke();} g.globalAlpha = 1;});
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, ...o});
const ply = tex(256, 256, (g, w, h) => {const n = 7; for (let i = 0; i < n; i++) {g.fillStyle = i % 2 ? '#d2b487' : '#e6d0a6'; g.fillRect(0, i * h / n, w, h / n);} g.globalAlpha = 0.25; for (let i = 0; i < 40; i++) {g.fillStyle = '#9a7245'; g.fillRect(R() * w, R() * h, 2 + R() * 30, 1);} g.globalAlpha = 1;});
const M = {floor: std(0xffffff, {map: wood('#e2c9a0', '#a7783f')}), base: std(0xffffff, {map: ply, roughness: 0.8}), wall: std(0xe0dcd7), trim: std(0xdcd4c6), tier: std(0xf1ede6),
  desk: std(0xffffff, {map: wood('#eedcbb', '#c09868')}), wains: std(0xffffff, {map: wood('#e3cba0', '#a87d4a')}), carpet: std(0x6c84c8, {roughness: 0.95}),
  seat: std(0x3f5a9e, {roughness: 0.7}), pres: std(0xffffff, {map: wood('#e2c79a', '#a87d4a')}), presFront: std(0x3f5a9e, {roughness: 0.7}),
  glass: std(0xcfe2ee, {transparent: true, opacity: 0.42, roughness: 0.1}), win: std(0xa9d2f0, {roughness: 0.15, emissive: 0x9fd0ff, emissiveIntensity: 0.25}),
  plant: std(0x5e9f5c), pot: std(0xb9a58c), leg: std(0x4a4f5c, {roughness: 0.8}), mic: std(0xc9ccd3, {roughness: 0.45, metalness: 0.3}),
  paper: std(0xfbfaf6), lap: std(0xd9dce3, {roughness: 0.5}), scr: std(0xcfe6ff, {emissive: 0xbfe0ff, emissiveIntensity: 0.35}),
  booth: std(0xb9cdee), curtain: std(0x9fd3b8, {roughness: 0.95}), slat: std(0xffffff, {map: wood('#e6cfa6', '#b48a55')}), brass: std(0xd8b25a, {metalness: 0.6, roughness: 0.35}),
  pole: std(0xc9ccd3, {metalness: 0.5, roughness: 0.4}), cloth: std(0x9fc9a8, {roughness: 0.95}), dark: std(0x3a3d48, {roughness: 0.6}), sage: std(0xcfe0cf, {roughness: 0.95}),
  case: std(0x2e3038, {roughness: 0.5}), grille: std(0x8d919c, {roughness: 0.6}), navy: std(0x283352, {roughness: 0.75})};
const PAL = [0x8c6f5a, 0x2e8b84, 0x86b893, 0xe0916a, 0x8e6bb8, 0x9a8f86, 0xd894ab, 0x4f9fca, 0xa8957a].map(c => std(c, {roughness: 0.75}));
const SKIN = [0xf3d2b4, 0xe5b892, 0xc99a72, 0x9c6c4c].map(c => std(c, {roughness: 0.7}));
const HAIR = [0x3b2a20, 0x5a3d2a, 0x2a2622, 0x8a6a48, 0xb9b1a6, 0x6b4a32].map(c => std(c, {roughness: 0.9}));
const pick = a => a[Math.floor(R() * a.length)];

// ------------------------------------------------------------------ the hall (open dollhouse: back wall and left wall)
const G = grp(scene);
const X0 = -2.45, X1 = 2.45, Z0 = -2.25, Z1 = 1.15, WH = 1.45, DZ = -0.8, DW = 0.34, DH = 0.6;
add(G, rbox(X1 - X0, 0.08, Z1 - Z0, 0.02), M.floor, 0, -0.04, (Z0 + Z1) / 2);
add(G, rbox(X1 - X0 + 0.16, 0.26, Z1 - Z0 + 0.16, 0.02), M.base, 0, -0.21, (Z0 + Z1) / 2);
{const gp = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), new THREE.ShadowMaterial({color: 0x3a2a1a, opacity: 0.12})); gp.rotation.x = -PI / 2; gp.position.set(0, -0.342, (Z0 + Z1) / 2); gp.receiveShadow = true; scene.add(gp);
  const bw = X1 - X0 + 1.1, bd = Z1 - Z0 + 1.1, bt = tex(512, Math.round(512 * bd / bw), (g, w, h) => {g.filter = 'blur(26px)'; g.fillStyle = 'rgba(55,40,25,0.55)'; g.fillRect(w * 0.1, h * 0.1, w * 0.8, h * 0.8);});
  const bm = new THREE.Mesh(new THREE.PlaneGeometry(bw, bd), new THREE.MeshBasicMaterial({map: bt, transparent: true, depthWrite: false, toneMapped: false})); bm.rotation.x = -PI / 2; bm.position.set(0.05, -0.341, (Z0 + Z1) / 2 + 0.05); bm.renderOrder = -1; scene.add(bm);
  const aoM = new THREE.MeshBasicMaterial({map: tex(32, 128, (g, w, h) => {const r = g.createLinearGradient(0, 0, 0, h); r.addColorStop(0, 'rgba(70,50,30,0.34)'); r.addColorStop(1, 'rgba(70,50,30,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);}), transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2});
  const s1 = new THREE.Mesh(new THREE.PlaneGeometry(X1 - X0 - 0.1, 0.32), aoM); s1.rotation.x = -PI / 2; s1.position.set(0.05, 0.002, Z0 + 0.26); G.add(s1);
  const s2 = new THREE.Mesh(new THREE.PlaneGeometry(Z1 - Z0 - 0.1, 0.32), aoM); s2.rotation.set(-PI / 2, 0, -PI / 2); s2.position.set(X0 + 0.26, 0.002, (Z0 + Z1) / 2 + 0.05); G.add(s2);}
// back wall
add(G, rbox(X1 - X0, WH, 0.1, 0.02), M.wall, 0, WH / 2, Z0 + 0.05);
add(G, rbox(X1 - X0, 0.05, 0.13, 0.015), M.trim, 0, WH + 0.02, Z0 + 0.05);
add(G, rbox(X1 - X0 - 0.12, 0.3, 0.02, 0.008), M.wains, 0.06, 0.15, Z0 + 0.11);
for (let i = 0; i < 21; i++) add(G, rbox(0.07, 1.0, 0.012, 0.004), M.slat, -1.0 + i * 0.1, 0.82, Z0 + 0.107);
// left wall with a real doorway (emergency exit) at DZ
{const zA = DZ - DW / 2 - 0.0, zB = DZ + DW / 2, wx = X0 + 0.05;
  add(G, new THREE.BoxGeometry(0.1, WH, zA - Z0), M.wall, wx, WH / 2, (Z0 + zA) / 2); add(G, new THREE.BoxGeometry(0.1, WH, Z1 - zB), M.wall, wx, WH / 2, (zB + Z1) / 2);
  add(G, new THREE.BoxGeometry(0.1, WH - DH, DW), M.wall, wx, (WH + DH) / 2, DZ);
  add(G, rbox(0.13, 0.05, Z1 - Z0, 0.015), M.trim, X0 + 0.05, WH + 0.02, (Z0 + Z1) / 2);
  for (const [a, b] of [[Z0 + 0.12, DZ - 0.195], [DZ + 0.195, Z1]]) add(G, rbox(0.02, 0.3, b - a, 0.008), M.wains, X0 + 0.11, 0.15, (a + b) / 2);
  for (const z of [DZ - 0.18, DZ + 0.18]) add(G, rbox(0.03, 0.62, 0.025, 0.006), M.trim, X0 + 0.115, 0.31, z);
  add(G, rbox(0.03, 0.04, 0.42, 0.01), M.trim, X0 + 0.115, 0.62, DZ);
  // bright corridor behind the door (hidden by the wall, only seen through the doorway)
  const VM = std(0xdfeae2, {roughness: 0.9}), VB = grp(G);
  for (const [w, h, d, x, y, z] of [[0.4, 0.02, 0.82, -2.65, -0.01, -0.6], [0.02, 0.68, 0.82, -2.84, 0.33, -0.6], [0.4, 0.68, 0.02, -2.65, 0.33, -1.0], [0.4, 0.68, 0.02, -2.65, 0.33, -0.2], [0.4, 0.02, 0.82, -2.65, 0.68, -0.6]]) add(VB, new THREE.BoxGeometry(w, h, d), VM, x, y, z, false);
  const lamp = add(VB, new THREE.BoxGeometry(0.12, 0.01, 0.06), new THREE.MeshBasicMaterial({color: 0xffffff}), -2.65, 0.665, -0.8, false);}
// windows in the left wall (above the panelling)
for (const z of [0.25, 0.75]) {add(G, rbox(0.02, 0.84, 0.3, 0.01), M.win, X0 + 0.11, 0.74, z, false); add(G, rbox(0.05, 0.04, 0.36, 0.01), M.trim, X0 + 0.12, 0.31, z);}
// acoustic panels and wall clock on the left wall
for (const z of [-1.85, -1.55, -1.25]) add(G, rbox(0.02, 0.45, 0.22, 0.008), M.sage, X0 + 0.115, 0.62, z);
const CLK = grp(G, X0 + 0.11, 1.15, -1.55, PI / 2); const clockHands = [];
{add(CLK, new THREE.CylinderGeometry(0.1, 0.1, 0.025, 32).rotateX(PI / 2), M.trim, 0, 0, 0);
  const face = tex(256, 256, (g) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.strokeStyle = '#2b2b33'; g.lineCap = 'round';
    for (let i = 0; i < 12; i++) {const a = i * PI / 6; g.lineWidth = i % 3 ? 5 : 9; g.beginPath(); g.moveTo(128 + Math.sin(a) * 96, 128 - Math.cos(a) * 96); g.lineTo(128 + Math.sin(a) * 112, 128 - Math.cos(a) * 112); g.stroke();}});
  add(CLK, new THREE.CircleGeometry(0.09, 32), new THREE.MeshStandardMaterial({map: face, roughness: 0.6}), 0, 0, 0.0135, false);
  for (const [l, w] of [[0.045, 0.008], [0.07, 0.005]]) {const P = grp(CLK, 0, 0, 0.016 + clockHands.length * 0.002); add(P, new THREE.BoxGeometry(w, l, 0.002), M.dark, 0, l / 2 - 0.008, 0, false); clockHands.push(P);}}

// ------------------------------------------------------------------ hemicycle: 83 seats in five rows on steps, ramps at the left ends (way to the exit)
const CC = V3(0, 0, -1.05), A = 75 * PI / 180, RAD = [0.62, 0.98, 1.34, 1.70, 2.06], CNT = [8, 12, 17, 21, 25], RD = 9.5 * PI / 180, PHI = -92 * PI / 180, AE = A + 0.06;
const hTi = i => 0.035 * (i + 1), RW = i => RAD[i] - 0.1175;
const polar = (r, th) => [CC.x + r * Math.sin(th), CC.z + r * Math.cos(th)];
function arcSlab(r0, r1, a0, a1, h, seg_ = 48) {const pts = []; for (let i = 0; i <= seg_; i++) {const t = a0 + (a1 - a0) * i / seg_; pts.push(new THREE.Vector2(r1 * Math.sin(t), -r1 * Math.cos(t)));}
  for (let i = seg_; i >= 0; i--) {const t = a0 + (a1 - a0) * i / seg_; pts.push(new THREE.Vector2(r0 * Math.sin(t), -r0 * Math.cos(t)));}
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), {depth: h, bevelEnabled: false, curveSegments: 1}); g.rotateX(-PI / 2); return g;}
function rampGeo(r0, r1, h, side = -1) {const g = side < 0 ? arcSlab(r0, r1, -AE - RD, -AE, h, 12) : arcSlab(r0, r1, AE, AE + RD, h, 12), p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {const th = Math.atan2(p.getX(i), p.getZ(i)), u = clamp((side < 0 ? -AE - th : th - AE) / RD); p.setY(i, p.getY(i) * (1 - u));} g.computeVertexNormals(); return g;}
function gh(x, z) {const dx = x - CC.x, dz = z - CC.z, r = Math.hypot(dx, dz), th = Math.atan2(dx, dz);
  for (let i = 4; i >= 0; i--) {if (r < RAD[i] - 0.27 || r > RAD[i] + 0.09) continue; if (Math.abs(th) <= AE) return hTi(i); if (th < -AE && th > -AE - RD) return hTi(i) * (1 - (-AE - th) / RD); if (i === 0 && th > AE && th < AE + RD) return hTi(i) * (1 - (th - AE) / RD);}
  return 0;}
add(G, arcSlab(0.3, 2.18, -A - 0.12, A + 0.12, 0.006, 64), M.carpet, CC.x, 0, CC.z);
const SEATS = [], micGeo = new THREE.CylinderGeometry(0.0028, 0.0028, 0.07, 5), micHead = new THREE.SphereGeometry(0.0075, 8, 6), foldGeo = new THREE.BoxGeometry(0.06, 0.006, 0.045), glassGeo = new THREE.CylinderGeometry(0.009, 0.008, 0.026, 10);
RAD.forEach((r, i) => {const hT = hTi(i); add(G, arcSlab(r - 0.27, r + 0.09, -AE, AE, hT), M.tier, CC.x, 0, CC.z);
  add(G, rampGeo(r - 0.27, r + 0.09, hT), M.tier, CC.x, 0, CC.z); add(G, rampGeo(r - 0.27, r + 0.09, hT, 1), M.tier, CC.x, 0, CC.z);
  add(G, arcSlab(r - 0.26, r - 0.19, -A - 0.04, A + 0.04, 0.1), M.desk, CC.x, hT, CC.z);
  for (let k = 0; k < CNT[i]; k++) {const th = -A + 2 * A * (k + 0.5) / CNT[i], [x, z] = polar(r, th), C = grp(G, x, hT, z, th + PI), CH = grp(C);
    SEATS.push({C, CH, th, row: i, k, hT, r});}});
const byTh = [...SEATS].sort((a, b) => a.th - b.th); byTh.forEach((s, i) => {s.ord = i; s.vote = i < 43 ? 'ja' : i === 43 ? 'none' : 'nein';});
// chairs (every seat has its own material: 43 turn gold, 39 dark blue, one stays neutral), desk items
const GOLD = new THREE.Color(0xf9b322), SEATC = new THREE.Color(0x3f5a9e), NAVY = new THREE.Color(0x1f2c55), NEUT = new THREE.Color(0xc9c3b7);
const TIERC = new THREE.Color(0xf1ede6), FJA = TIERC.clone().lerp(new THREE.Color(0xe39a12), 0.9), FNEIN = TIERC.clone().lerp(new THREE.Color(0x34488c), 0.82);
for (const s of SEATS) {const m = M.seat.clone(); s.mat = m; const dth = A / CNT[s.row]; s.fm = M.tier.clone(); add(G, arcSlab(s.r - 0.186, s.r + 0.088, s.th - dth, s.th + dth, 0.003, 6), s.fm, CC.x, s.hT, CC.z, false);
  add(s.CH, rbox(0.1, 0.03, 0.09, 0.01), m, 0, 0.055, 0); add(s.CH, rbox(0.1, 0.1, 0.022, 0.01), m, 0, 0.11, -0.045); add(s.CH, new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), M.trim, 0, 0.025, 0);
  const mc = add(s.C, micGeo, M.mic, -0.035, 0.1 + 0.031, 0.198, false); mc.rotation.x = -0.5; add(s.C, micHead, M.mic, -0.035, 0.162, 0.181, false);
  if (R() < 0.33) {add(s.C, rbox(0.06, 0.004, 0.04, 0.002), M.lap, 0.018, 0.102, 0.218); const l = add(s.C, rbox(0.06, 0.04, 0.003, 0.002), M.scr, 0.018, 0.12, 0.24); l.rotation.x = 0.3;}
  else {const f = add(s.C, foldGeo, std(pick([0xf8f6f1, 0xdfe6f1, 0xe8e1d3]), {roughness: 0.8}), 0.018, 0.103, 0.225); f.rotation.y = (R() - 0.5) * 0.4;}
  if (R() < 0.25) add(s.C, glassGeo, M.glass, 0.045, 0.113, 0.238, false);}

// ------------------------------------------------------------------ figures: legs and arms on pivots, seated (u = 0) or standing (u = 1)
const FG = {body: new THREE.CapsuleGeometry(0.046, 0.065, 4, 10), head: new THREE.SphereGeometry(0.036, 14, 10), hair: new THREE.SphereGeometry(0.0386, 14, 8, 0, 2 * PI, 0, PI * 0.42),
  leg: new THREE.CylinderGeometry(0.018, 0.016, 0.1, 8), arm: new THREE.CapsuleGeometry(0.012, 0.07, 3, 6)};
function fig(par, {body, skin, scale = 1, hair = true} = {}) {const F = grp(par); F.scale.setScalar(scale); const bm = body || pick(PAL);
  const legs = [-1, 1].map(sx => {const L = grp(F, sx * 0.019, 0.1, 0); add(L, FG.leg, M.leg, 0, -0.05, 0); return L;});
  const T = grp(F); add(T, FG.body, bm, 0, 0.15, 0); add(T, FG.head, skin || pick(SKIN), 0, 0.245, 0.004); if (hair) add(T, FG.hair, pick(HAIR), 0, 0.249, -0.003).rotation.x = -0.28;
  const arms = [-1, 1].map(sx => {const Ar = grp(T, sx * 0.05, 0.185, 0); add(Ar, FG.arm, bm, 0, -0.045, 0); return Ar;});
  const hand = new THREE.Object3D(); hand.position.set(0, -0.094, 0); arms[1].add(hand);
  return {F, T, legs, arms, hand, u: 0};}
function pose(f, u, ph = 0, amp = 0, armsFree = [true, true]) {f.T.position.y = 0.03 * u;
  for (let i = 0; i < 2; i++) {const sx = i ? 1 : -1, L = f.legs[i]; L.position.y = lerp(0.075, 0.1, u); L.rotation.x = lerp(-1.45, 0, u) + Math.sin(ph) * sx * 0.45 * amp;
    if (armsFree[i]) {const Ar = f.arms[i]; Ar.rotation.x = lerp(-0.45, 0, u) - Math.sin(ph) * sx * 0.38 * amp; Ar.rotation.z = sx * 0.1;}}}
const place = (f, x, y, z, yaw) => {f.F.position.set(x, y, z); f.F.rotation.y = yaw;};
// members: seated at their seats (a little forward on the chair)
for (const s of SEATS) {s.f = fig(G); const [x, z] = polar(s.r - 0.015, s.th); place(s.f, x, s.hT, z, s.th + PI); pose(s.f, 0);}

// ------------------------------------------------------------------ Präsidium, flags, board
const PZ = -1.78; add(G, rbox(2.0, 0.16, 0.6, 0.02), M.tier, 0, 0.08, PZ);
add(G, rbox(1.8, 0.1, 0.09, 0.02), M.pres, 0, 0.21, PZ + 0.24); add(G, rbox(1.4, 0.06, 0.01, 0.004), M.presFront, 0, 0.21, PZ + 0.29);
add(G, rbox(1.8, 0.015, 0.11, 0.005), M.desk, 0, 0.2675, -1.555);
add(G, new THREE.CylinderGeometry(0.008, 0.022, 0.03, 14), M.brass, 0.12, 0.29, -1.53); add(G, new THREE.SphereGeometry(0.008, 10, 8), M.brass, 0.12, 0.31, -1.53);
const PRES = [];
for (const [x, col, sc] of [[-0.45, 0x9fd3b8, 1], [0, 0xf0b49a, 1.1], [0.45, 0xbfa8e0, 1]]) {const c = grp(G, x, 0.16, PZ + 0.1); add(c, rbox(0.1, 0.03, 0.09, 0.01), M.seat, 0, 0.055, 0); add(c, rbox(0.1, 0.1, 0.022, 0.01), M.seat, 0, 0.11, -0.045); add(c, new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), M.trim, 0, 0.025, 0);
  const f = fig(G, {body: std(col, {roughness: 0.75}), scale: sc}); place(f, x, 0.16, PZ + 0.115, 0); pose(f, 0); PRES.push(f);}
for (const x of [-1.15, 1.15]) {const fx = x + Math.sign(x) * 0.075; add(G, new THREE.CylinderGeometry(0.008, 0.01, 0.92, 8), M.pole, x, 0.46, -2.02); add(G, new THREE.SphereGeometry(0.016, 10, 8), M.brass, x, 0.93, -2.02);
  if (x > 0) {add(G, rbox(0.13, 0.17, 0.012, 0.004), std(0xf1cf5e), fx, 0.79, -2.02); add(G, rbox(0.13, 0.17, 0.012, 0.004), std(0x3b3d48), fx, 0.62, -2.02);}   // Sachsen-Anhalt: Gelb über Schwarz
  else {add(G, rbox(0.13, 0.34, 0.012, 0.004), std(0x6f8fd8), fx, 0.705, -2.02); for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(G, new THREE.SphereGeometry(0.006, 6, 4), std(0xf1cf5e), fx + Math.sin(a) * 0.04, 0.705 + Math.cos(a) * 0.04, -2.012, false);}}}
// LED board above the Präsidium (redrawn when its text changes)
const boardC = document.createElement('canvas'); boardC.width = 1200; boardC.height = 440; const boardG = boardC.getContext('2d');
const boardT = new THREE.CanvasTexture(boardC); boardT.colorSpace = THREE.SRGBColorSpace; boardT.anisotropy = 8; let boardKey = '';
function drawBoard(yes, no) {const k = yes + '|' + no; if (k === boardKey) return; boardKey = k; const g = boardG, w = 1200, h = 440;
  g.clearRect(0, 0, w, h); g.fillStyle = '#1b2033'; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill();
  T2(g, 'ABSTIMMUNG', 70, 74, '600 48px Poppins', '#9aa6c8', 'left'); T2(g, 'Rundfunkverträge kündigen', 70, 148, '600 62px Poppins', '#ffffff', 'left');
  g.fillStyle = 'rgba(255,255,255,0.14)'; g.fillRect(70, 204, 1060, 3);
  T2(g, 'JA', 70, 328, '600 64px Poppins', '#f9b322', 'left'); T2(g, yes, 330, 324, '800 190px "Inter Tight"', '#f9b322');
  T2(g, 'NEIN', 693, 328, '600 64px Poppins', '#9db2f0', 'left'); T2(g, no, 1013, 324, '800 190px "Inter Tight"', '#9db2f0');
  boardT.needsUpdate = true;}
add(G, rbox(1.81, 0.70, 0.04, 0.02), M.trim, 0, 0.92, -2.105);
add(G, new THREE.PlaneGeometry(1.74, 0.64), new THREE.MeshBasicMaterial({map: boardT, toneMapped: false}), 0, 0.92, -2.082, false);

// ------------------------------------------------------------------ speaker's desk, ballot booths, ballot box, press cameras, plants
add(G, rbox(0.22, 0.2, 0.12, 0.02), M.pres, 0, 0.1, -0.98); add(G, rbox(0.26, 0.022, 0.15, 0.01), M.desk, 0, 0.205, -0.98).rotation.x = 0.2;
add(G, rbox(0.18, 0.05, 0.006, 0.002), std(0x9fb8e6), 0, 0.12, -0.918);
for (const x of [-0.05, 0.05]) {const m = add(G, new THREE.CylinderGeometry(0.0025, 0.0025, 0.08, 6), M.mic, x, 0.25, -1.0, false); m.rotation.x = -0.55; add(G, micHead, M.mic, x, 0.284, -1.021, false);}

// ------------------------------------------------------------------ government bench (left), table with the seven treaties (right)
const FX0 = 1.6, TBX = 1.72, TBZ = -1.36, TBW = 1.3, TBH = 0.11, TOPY = TBH + 0.014;
const plate = (txt, w, h) => new THREE.MeshStandardMaterial({roughness: 0.7, map: tex(1600, Math.round(1600 * h / w), (g, cw, ch) => {g.fillStyle = '#3f5a9e'; g.fillRect(0, 0, cw, ch); g.letterSpacing = '6px';
  T2(g, txt, cw / 2, ch / 2 + 3, `600 ${Math.round(ch * 0.6)}px Poppins`, '#ffffff');})});
for (const [x, txt] of [[TBX, 'RUNDFUNKSTAATSVERTRÄGE'], [-TBX, 'LANDESREGIERUNG']]) {
  add(G, rbox(TBW, TBH, 0.16, 0.015), M.pres, x, TBH / 2, TBZ); add(G, rbox(TBW + 0.04, 0.014, 0.2, 0.005), M.desk, x, TBH + 0.007, TBZ);
  add(G, new THREE.PlaneGeometry(TBW - 0.3, 0.052), plate(txt, TBW - 0.3, 0.052), x > 0 ? FX0 : x, 0.056, TBZ + 0.0815, false);}
// the government: three seated figures behind the left bench
for (const [dx, col, sc] of [[-0.4, 0x4f9fca, 1], [0, 0x283352, 1.08], [0.4, 0xa8957a, 1]]) {const cx = -TBX + dx, c = grp(G, cx, 0, TBZ - 0.265);
  add(c, rbox(0.1, 0.03, 0.09, 0.01), M.seat, 0, 0.055, 0); add(c, rbox(0.1, 0.1, 0.022, 0.01), M.seat, 0, 0.11, -0.045); add(c, new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), M.trim, 0, 0.025, 0);
  const f = fig(G, {body: std(col, {roughness: 0.75}), scale: sc}); place(f, cx, 0, TBZ - 0.25, 0); pose(f, 0);
  add(G, foldGeo, M.paper, cx + 0.03, TOPY + 0.003, TBZ + 0.02, false); add(G, glassGeo, M.glass, cx - 0.09, TOPY + 0.013, TBZ + 0.03, false);}
// the seven treaties: folders standing in a row on the right table
const FW = 0.125, FGAP = 0.022, FH = 0.17, FD = 0.045;
const FOLD = [['Medien'], ['Beitrag'], ['Finan-', 'zierung'], ['ARD'], ['ZDF'], ['Deutsch-', 'landradio'], ['MDR']], FCOL = [0x2f4f8f, 0x3d67a8, 0x4f86c6, 0x4f9fca, 0x3f9aa6, 0x2e8b84, 0x5aa58f];
const SHM = new THREE.MeshBasicMaterial({color: 0x14151c, transparent: true, opacity: 0.1, depthWrite: false, toneMapped: false});
const FOLDERS = FOLD.map((lines, i) => {const g = grp(G, FX0 + (i - 3) * (FW + FGAP), TOPY, TBZ); g.userData.m = new THREE.MeshStandardMaterial({color: FCOL[i], roughness: 0.6, emissive: FCOL[i], emissiveIntensity: 0}); add(g, rbox(FW, FH, FD, 0.007), g.userData.m, 0, FH / 2, 0);
  const lt = tex(320, 300, (c, w, h) => {c.fillStyle = '#fbfaf6'; c.beginPath(); c.roundRect(0, 0, w, h, 24); c.fill(); c.font = '700 100px Poppins';
    const fs = Math.min(lines.length > 1 ? 52 : 66, Math.floor(100 * 268 / Math.max(...lines.map(q => c.measureText(q).width))));
    lines.forEach((q, k) => T2(c, q, w / 2, h * 0.5 + (k - (lines.length - 1) / 2) * fs * 1.12, `700 ${fs}px Poppins`, '#1b2033'));});
  add(g, new THREE.PlaneGeometry(0.104, 0.0975), new THREE.MeshStandardMaterial({map: lt, roughness: 0.8}), 0, FH - 0.064, FD / 2 + 0.0015, false);
  add(g, new THREE.TorusGeometry(0.0095, 0.003, 8, 18), M.mic, 0, 0.026, FD / 2 + 0.001, false);
  add(g, new THREE.PlaneGeometry(FW - 0.02, FD - 0.016).rotateX(-PI / 2), SHM, 0, FH + 0.0015, 0, false); return g;});
// the folders stay put (a hop would push them through the dashed outline in front of them); they light up instead: one after the other on „alle sieben“, the „Beitrag“ folder on „18,36 Euro“
const slamFlash = vn => sm(seg(vn, 3.5, 3.56)) * (1 - sm(seg(vn, 3.62, 4.3))), WHITEC = new THREE.Color(0xffffff);
const hookGlow = (vn, i) => 0.6 * Math.sin(PI * seg(vn, 1.2 + i * 0.08, 1.62 + i * 0.08))                                  // „Verträge“: Lichtwelle über alle sieben Mappen
  + (i === 3 ? 0.85 * sm(seg(vn, 2.0, 2.2)) * (1 - sm(seg(vn, 3.6, 4.0))) : 0) + (i === 4 ? 0.85 * sm(seg(vn, 2.88, 3.08)) * (1 - sm(seg(vn, 3.6, 4.0))) : 0)   // „ARD“, „ZDF“
  + 0.75 * slamFlash(vn)                                                             // „kündigen“: der Stempel schlägt herunter, alle Mappen blitzen
  + (i === 1 ? 0.62 * sm(seg(vn, 5.5, 5.8)) * (1 - sm(seg(vn, 7.0, 7.4))) : 0);                                               // „achtzehn Euro sechsunddreißig“: Mappe „Beitrag“
const glow = (v, i) => Math.min(1, hookGlow(VN, i)) + (i === 6 ? 0.5 * sm(seg(v, TM.mdr, TM.mdr + 0.4)) * (1 - sm(seg(v, 43.5, 44.2))) : 0) + 0.6 * Math.sin(PI * seg(v, TM.sieben + 0.15 + i * 0.13, TM.sieben + 0.75 + i * 0.13));
// roter Faden: the stamp „GEKÜNDIGT“ hovers above the folders and never lands, a dashed outline marks where it would
const REDM = new THREE.MeshBasicMaterial({color: 0xE01E2B, toneMapped: false}), DASHM = new THREE.MeshBasicMaterial({color: 0xE01E2B, toneMapped: false, transparent: true});
const STW = 1.0, STD = 0.15, STAMP = grp(scene, FX0, 0, TBZ);
{add(STAMP, rbox(STW - 0.03, 0.014, STD - 0.03, 0.004), REDM, 0, 0.007, 0); add(STAMP, rbox(STW, 0.14, STD, 0.014), M.navy, 0, 0.084, 0);
  const lt = tex(1880, 200, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.roundRect(0, 0, w, h, 24); g.fill(); g.strokeStyle = '#E01E2B'; g.lineWidth = 9; g.beginPath(); g.roundRect(15, 15, w - 30, h - 30, 14); g.stroke();
    g.letterSpacing = '58px'; T2(g, 'GEKÜNDIGT', w / 2 + 29, h / 2 + 8, '800 120px "Inter Tight"', '#E01E2B');});
  add(STAMP, new THREE.PlaneGeometry(STW - 0.06, 0.1), new THREE.MeshStandardMaterial({map: lt, roughness: 0.8}), 0, 0.084, STD / 2 + 0.0015, false);
  add(STAMP, new THREE.CylinderGeometry(0.04, 0.058, 0.034, 24), M.brass, 0, 0.171, 0); add(STAMP, new THREE.CylinderGeometry(0.03, 0.035, 0.11, 18), M.pres, 0, 0.243, 0);
  add(STAMP, new THREE.SphereGeometry(0.064, 24, 16), M.pres, 0, 0.343, 0);}
const DASH = grp(G, FX0, TOPY + FH + 0.005, TBZ);
{const w = 7 * FW + 6 * FGAP + 0.04, d = 0.085, n = 17, m = 2, t = 0.011; for (let i = 0; i < n; i++) for (const z of [-d / 2, d / 2]) add(DASH, new THREE.BoxGeometry(w / n * 0.56, t, t), DASHM, -w / 2 + w * (i + 0.5) / n, 0, z, false);
  for (let i = 0; i < m; i++) for (const x of [-w / 2, w / 2]) add(DASH, new THREE.BoxGeometry(t, t, d / m * 0.56), DASHM, x, 0, -d / 2 + d * (i + 0.5) / m, false);}
function stampGap(v) {let g = v < 0.62 ? lerp(0.5, 0.105, Math.pow(seg(v, -0.15, 0.62), 1.6)) : 0.105 + 0.055 * back(seg(v, 0.62, 1.45));   // hook: comes down, stops just above the folders, lifts off again
  const dip = sm(seg(v, 32.45, 33.25)) * (1 - sm(seg(v, 33.65, 34.6)));                                                                      // „noch nichts“: goes down once more and comes back up
  g = lerp(g, 0.1, dip); g += 0.011 * Math.sin(2 * PI * 0.32 * v) * seg(v, 1.5, 2.6) * (1 - dip);
  // „kündigen“ (neue Stimme 3,48 s): der Stempel holt aus, schlägt herunter und stoppt wieder knapp über den Mappen, dann schwebt er zurück
  const up = sm(seg(VN, 2.98, 3.36)), down = Math.pow(seg(VN, 3.38, 3.54), 2), ret = sm(seg(VN, 3.95, 4.75));
  return lerp(lerp(g + 0.13 * up, 0.105, down), g, ret);}
const slamHold = vn => sm(seg(vn, 2.98, 3.38)) * (1 - sm(seg(vn, 3.95, 4.75)));
// scales on the right end of the table (legally disputed)
const SCX = 2.27, BEAMY = 0.2, SC = grp(G, SCX, TOPY, TBZ);
add(SC, new THREE.CylinderGeometry(0.036, 0.042, 0.012, 24), M.brass, 0, 0.006, 0); add(SC, new THREE.CylinderGeometry(0.005, 0.0065, BEAMY, 10), M.brass, 0, BEAMY / 2, 0); add(SC, new THREE.SphereGeometry(0.011, 12, 8), M.brass, 0, BEAMY + 0.006, 0);
const BEAM = grp(SC, 0, BEAMY, 0); add(BEAM, rbox(0.142, 0.008, 0.008, 0.002), M.brass, 0, 0, 0);
const PANS = [-1, 1].map(sx => {const P = grp(SC, sx * 0.065, BEAMY, 0); for (const a of [0, 2.094, 4.189]) {const l = add(P, new THREE.CylinderGeometry(0.0022, 0.0022, 0.076, 5), M.brass, Math.sin(a) * 0.011, -0.037, Math.cos(a) * 0.011, false); l.rotation.set(Math.cos(a) * 0.29, 0, -Math.sin(a) * 0.29);}
  add(P, new THREE.CylinderGeometry(0.026, 0.017, 0.009, 20), M.brass, 0, -0.078, 0); return P;});
// wall calendar: the page of the day of the vote flips up, behind it the date the motion aims at
const CAL = grp(G, 2.05, 0.8, Z0 + 0.1);
const calTex = (day, mon, year) => tex(420, 500, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f3f6e'; g.fillRect(0, 0, w, 112); T2(g, mon, w / 2, 60, '600 50px Poppins', '#ffffff');
  T2(g, day, w / 2, 292, '800 250px "Inter Tight"', '#1b1b22'); T2(g, year, w / 2, 440, '700 84px Poppins', '#5a6475');});
const pageG = new THREE.PlaneGeometry(0.26, 0.31), CALP = grp(CAL, 0, 0.155, 0.019);
{add(CAL, rbox(0.3, 0.4, 0.014, 0.006), M.trim, 0, -0.02, 0.007); add(CAL, pageG, new THREE.MeshStandardMaterial({map: calTex('31', 'DEZEMBER', '2029'), roughness: 0.85}), 0, 0, 0.0155, false);
  add(CALP, pageG, new THREE.MeshStandardMaterial({map: calTex('16', 'DEZEMBER', '2026'), roughness: 0.85, transparent: true}), 0, -0.155, 0, false); add(CALP, pageG, new THREE.MeshStandardMaterial({color: 0xe3ded3, roughness: 0.85, transparent: true}), 0, -0.155, -0.0006, true).rotation.y = PI;
  for (const sx of [-1, 1]) add(CAL, new THREE.TorusGeometry(0.011, 0.003, 6, 14).rotateY(PI / 2), M.mic, sx * 0.075, 0.158, 0.02, false);}
const camM = std(0x34363f, {roughness: 0.45, metalness: 0.3});
for (const [x, z, ry] of [[1.98, 0.55, -2.3], [2.16, -0.2, -1.75]]) {const T = grp(G, x, 0, z, ry);
  for (let i = 0; i < 3; i++) {const a = i * 2 * PI / 3, L = add(T, new THREE.CylinderGeometry(0.005, 0.005, 0.3, 5), camM, Math.sin(a) * 0.05, 0.143, Math.cos(a) * 0.05, false); L.rotation.set(-Math.cos(a) * 0.32, 0, Math.sin(a) * 0.32);}
  add(T, rbox(0.07, 0.07, 0.13, 0.012), camM, 0, 0.32, 0.01); add(T, new THREE.CylinderGeometry(0.022, 0.026, 0.06, 14).rotateX(PI / 2), camM, 0, 0.325, 0.1); add(T, rbox(0.072, 0.012, 0.09, 0.004), std(0x6cc0c6), 0, 0.36, 0.0);
  const f = fig(T, {scale: 1.08}); place(f, 0, 0, -0.15, 0); pose(f, 1); f.arms[0].rotation.x = -0.9; f.arms[1].rotation.x = -0.9;}
for (const [x, z] of [[2.3, -1.98], [1.85, 0.97], [-2.12, -1.95]]) {const P = grp(G, x, 0, z); add(P, new THREE.CylinderGeometry(0.07, 0.055, 0.12, 12), M.pot, 0, 0.06, 0);
  for (let i = 0; i < 4; i++) {const b = add(P, new THREE.IcosahedronGeometry(0.075, 2), M.plant, (R() - 0.5) * 0.08, 0.17 + i * 0.05, (R() - 0.5) * 0.08); b.scale.y = 1.2;}}

// ------------------------------------------------------------------ door leaf and exit sign in the left wall
const DOOR = grp(G, X0 + 0.05, 0, DZ - 0.17, -PI / 2);
add(DOOR, rbox(0.33, 0.58, 0.025, 0.01), std(0xc9c2b6), 0.165, 0.29, 0); add(DOOR, rbox(0.24, 0.016, 0.016, 0.006), M.pole, 0.17, 0.3, 0.022);
{const sg = tex(320, 140, (g, w, h) => {g.fillStyle = '#12a150'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(16, 16, 110, 108); g.fillStyle = '#12a150';
    g.beginPath(); g.arc(80, 40, 11, 0, 7); g.fill(); g.lineWidth = 12; g.strokeStyle = '#12a150'; g.lineCap = 'round'; g.beginPath(); g.moveTo(74, 56); g.lineTo(62, 88); g.lineTo(40, 104); g.moveTo(62, 88); g.lineTo(84, 104); g.moveTo(70, 64); g.lineTo(96, 72); g.moveTo(70, 64); g.lineTo(46, 70); g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(222, 22); g.lineTo(262, 64); g.lineTo(238, 64); g.lineTo(238, 118); g.lineTo(206, 118); g.lineTo(206, 64); g.lineTo(182, 64); g.closePath(); g.fill();});
  const m = new THREE.MeshStandardMaterial({map: sg, emissive: 0xffffff, emissiveMap: sg, emissiveIntensity: 0.9}); add(G, new THREE.PlaneGeometry(0.24, 0.105), m, X0 + 0.104, 0.71, DZ, false).rotation.y = PI / 2;}

// ------------------------------------------------------------------ camera framings (fit the hall into the free band between the texts)
function fit(pts, az, el, band = {}) {const B = {x0: 70, x1: 1010, y0: 560, y1: 1380, ...band}, c = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const a = az * PI / 180, e = el * PI / 180, dir = V3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)); const box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 40; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(13 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, az, el, d};}
const ALL = [V3(X0, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z0), V3(X0, WH, Z0), V3(X1, WH, Z0), V3(X0, WH, Z1)];
const TAB = [V3(1.04, 0, TBZ + 0.11), V3(2.4, 0, TBZ + 0.11), V3(1.04, 0.14, TBZ - 0.1), V3(2.4, 0.44, TBZ - 0.1), V3(FX0, 0.88, TBZ), V3(1.89, 0.99, Z0 + 0.1), V3(2.21, 0.99, Z0 + 0.1)];
const HEM = [V3(-2.42, 0.3, TBZ), V3(2.43, 0.45, TBZ), V3(2.4, 0, TBZ + 0.11), V3(2.43, 0.42, -1.98), V3(-2.25, 0, -0.7), V3(2.25, 0, -0.7), V3(-1.5, 0.3, 0.6), V3(1.5, 0.3, 0.6), V3(0, 0.3, 1.1), V3(0, 0.3, -1.6), V3(-0.92, 1.3, Z0 + 0.15), V3(0.92, 1.3, Z0 + 0.15)];
const F = {
  V0: fit(TAB, -9, 32, {x0: 46, x1: 1034, y0: 528, y1: 1388}),
  V1: fit(TAB, -4, 33, {x0: 46, x1: 1034, y0: 528, y1: 1388}), V1n: (f => ({...f, d: f.d * 0.89}))(fit(TAB, -4, 33, {x0: 46, x1: 1034, y0: 528, y1: 1388})),   // V1n: etwas näher, Ziel der Fahrt im Einstieg
  W: fit(ALL, 28, 46, {x0: 50, x1: 1030, y0: 690, y1: 1390}),
  W2: fit(ALL, 22, 51, {x0: 26, x1: 1054, y0: 560, y1: 1400}),
  V: fit(TAB, -4, 33, {x0: 46, x1: 1034, y0: 528, y1: 1388}),
  V2: fit(TAB, -9, 34, {x0: 46, x1: 1034, y0: 528, y1: 1388}),
  Q: fit(ALL, 28, 46, {x0: 50, x1: 1030, y0: 560, y1: 1075}),
  Q2: fit(ALL, 30, 50, {x0: 140, x1: 940, y0: 650, y1: 1150})};
const sst = u => u * u * u * (u * (u * 6 - 15) + 10), I3 = x => x * x * x * (1 - x / 2), flat = (r0, r1) => u => {const n = 1 - (r0 + r1) / 2; return (u < r0 ? r0 * I3(u / r0) : u > 1 - r1 ? n - r1 * I3((1 - u) / r1) : r0 / 2 + u - r0) / n;};
F.HK1 = fit([V3(1.05, 0, TBZ + 0.11), V3(2.15, 0, TBZ + 0.11), V3(1.05, 0.87, TBZ), V3(2.15, 0.87, TBZ)], -2, 24, {x0: 60, x1: 1020, y0: 760, y1: 1410});   // Einstieg: nah an Stempel und Mappen
const KEYS = [[0, 'V0', flat(0, 0.45)], [6.2, 'HK1'], [9.7, 'HK1'], [11.7, 'W'], [20.3, 'W'], [22.1, 'W2'], [31.7, 'W2'], [33.3, 'V', flat(0.1, 0.1)], [43.9, 'V2'], [45.7, 'Q'], [OUT0, 'Q'], [END_V, 'Q2']];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const [ta, fa, ez = sst] = KEYS[i], [tb, fb] = KEYS[i + 1], u = ez(seg(v, ta, tb)), a = F[fa], b = F[fb];
  const t = a.t.clone().lerp(b.t, u), az = lerp(a.az, b.az, u) + Math.sin(v * 0.21) * 0.6, el = lerp(a.el, b.el, u), d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), u)) * (1 - 0.012 * Math.sin(v * 0.15));
  const A_ = az * PI / 180, E_ = el * PI / 180; cam.position.copy(t).add(V3(Math.cos(E_) * Math.sin(A_), Math.sin(E_), Math.cos(E_) * Math.cos(A_)).multiplyScalar(d)); cam.lookAt(t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ texts
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), sh2El = $('shade2'), logoEl = $('logo'), barG = $('bar').getContext('2d'), panG = $('panel').getContext('2d');
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const cnt = (v, t0, n, dur) => v < t0 ? 0 : Math.min(n, Math.floor((v - t0) / (dur / (n - 1))) + 1), cJa = v => cnt(v, TM.ja, 43, 42 / 60), cNein = v => cnt(v, TM.nein, 39, 38 / 60);
const fl = (v, t, s) => `<br><span style="opacity:${sm(seg(v, t, t + 0.3)).toFixed(3)}">${s}</span>`;
const TITLES = [[-1, 7.42, '<span style="font-size:68px">AfD und BSW:<br>Rundfunkverträge kündigen</span><small>Landtag Sachsen-Anhalt · <b>und deine 18,36 €?</b></small>'], [9.95, 11.85, 'Der Beschluss<small>Landtag Sachsen-Anhalt · 16.12.2026</small>'],
  [TM.afd - 0.05, TM.bsw - 0.05, v => 'AfD<small>Partei von Ministerpräsident Ulrich Siegmund' + fl(v, 23.05, 'Ziel: Rundfunkbeitrag abschaffen') + '</small>'],
  [TM.bsw, TM.gegen - 0.1, 'BSW<small>Kündigung als Hebel für Reformen</small>'], [TM.gegen - 0.05, 32.3, 'CDU, SPD,<br>Grüne, Linke<small>39 Nein-Stimmen<br>für Reformen statt Kündigung</small>'],
  [32.36, 39.7, v => 'Noch nichts<br>gekündigt<small style="opacity:' + (0.82 * sm(seg(v, 34.4, 34.7))).toFixed(3) + '">Kündigen müsste erst die Landesregierung' + fl(v, 36.35, 'Ob der Beschluss reicht, ist umstritten') + '</small>'],
  [39.74, 44.35, v => 'MDR<small>hält den Beschluss für falsch' + fl(v, 41.5, 'rechtliche Schritte für den Ernstfall angekündigt') + '</small>'], [44.4, 45.5, 'Und dein<br>Beitrag?'],
  [TM.mdr2 - 0.05, 59.0, 'MDR<small>sendet für drei Länder</small>'], [59.05, OUT0, 'Deine Meinung?']];
const NUMS = [[7.47, 9.9, () => '18,36 €', 'Rundfunkbeitrag im Monat'], [11.9, 14.5, v => '<span class="c r">' + (cJa(v) || '–') + '</span> : <span class="c">' + (cNein(v) || '–') + '</span>', 'Ja- zu Nein-Stimmen<br>82 von 83 Abgeordneten anwesend'],
  [14.55, 17.2, () => '7 Verträge', v => ['Medien', 'Beitrag', 'Finanzierung', 'ARD', 'ZDF', 'Deutschlandradio', 'MDR'].map((q, i) => `<span style="opacity:${(0.3 + 0.7 * sm(seg(v, TM.sieben + 0.15 + i * 0.13, TM.sieben + 0.4 + i * 0.13))).toFixed(3)}">${q}</span>`).map((q, i) => (i === 5 ? '<br>' : i ? ' · ' : '') + q).join('')], [17.25, 20.4, () => '31.12.2029', 'Ziel des Antrags: Kündigung zum Jahresende'],
  [45.55, 53.3, () => '18,36 €', 'aktueller Beitrag im Monat,<br>vorerst weiter zu zahlen']];
const SRC_A = 'Quellen: ZDFheute, Tagesspiegel, dpa, Euronews (16.12.2026) · Modell vereinfacht, Sitzordnung nicht original', SRC_B = 'Quellen: dpa, DWDL, teltarif (Stand 16.12.2026) · Modell vereinfacht';
const SRCS = [[-1, 32.3, SRC_A], [32.3, OUT0, SRC_B]];
const SUBS = (() => {const groups = ['Sachsen-Anhalt will die Verträge', 'für ARD und ZDF kündigen.', ['Was heißt das für deine 18,36 Euro?', 8],
  'Der Landtag fordert die Landesregierung', 'mit 43 zu 39 Stimmen auf,', 'alle sieben Rundfunkstaatsverträge', 'zu kündigen,', 'und zwar zum Ende des Jahres 2029.',
  'Die AfD von Ministerpräsident', 'Ulrich Siegmund', 'will den Rundfunkbeitrag abschaffen,', 'das BSW sieht die Kündigung', 'als Hebel für Reformen.', 'CDU, SPD, Grüne und Linke', 'stimmten dagegen.',
  'Gekündigt ist damit aber noch nichts.', 'Das muss die Regierung erst tun,', 'und ob dieser Beschluss dafür ausreicht,', 'ist rechtlich umstritten.', 'Der MDR hält ihn für falsch', 'und kündigt für den Ernstfall', 'rechtliche Schritte an.',
  ['', 3], ['Die 18,36 Euro im Monat', 6], 'musst du erst einmal weiterzahlen.', 'Ob die Pflicht nach 2029', 'wirklich endet, ist offen.', 'Der MDR würde für Sachsen', 'und Thüringen weitersenden,', 'nur sein Auftrag', 'für Sachsen-Anhalt fiele weg.',
  'Was meinst du:', 'ein richtiger Schritt oder ein Fehler?', 'Schreib es in die Kommentare.'];
  const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']')); let i = 0;
  const out = groups.map(g => {const txt = Array.isArray(g) ? g[0] : g, n = Array.isArray(g) ? g[1] : g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, txt];}).map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); return out;})();
window.SUBS = SUBS;
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';
// vote bar: 83 seats as pills, 43 gold from the left, 39 dark blue from the right, one stays neutral between them (same order as in the hall)
function drawBar(v, alpha) {const g = barG; g.clearRect(0, 0, 1080, 170); if (alpha <= 0) return; g.save(); g.globalAlpha = alpha;
  g.fillStyle = 'rgba(244,242,238,0.92)'; g.beginPath(); g.roundRect(52, 4, 976, 165, 26); g.fill();
  const X = i => 85 + i * 11, nj = cJa(v), nn = cNein(v), pill = (i, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(X(i), 34, 7, 46, 3.5); g.fill();};
  for (let i = 0; i < 83; i++) {pill(i, '#d6d0c5'); if (i < nj) pill(i, '#f0a81c'); else if (i >= 44 && i - 44 < nn) pill(i, '#1f2c55');}
  const aj = sm(seg(v, TM.ja + 0.5, TM.ja + 0.9)), an = sm(seg(v, TM.nein + 0.4, TM.nein + 0.8));
  g.globalAlpha = alpha * aj; g.fillStyle = '#b07a00'; g.fillRect(X(0), 94, X(42) + 7 - X(0), 4); T2(g, '43 Ja', (X(0) + X(42) + 7) / 2, 130, '600 30px Poppins', '#8a5f00');
  g.globalAlpha = alpha * an; g.fillStyle = '#1f2c55'; g.fillRect(X(44), 94, X(82) + 7 - X(44), 4); T2(g, '39 Nein', (X(44) + X(82) + 7) / 2, 130, '600 30px Poppins', '#1f2c55');
  g.restore();}
// data panels below the hall: 1) the contribution on a timeline, 2) the three MDR states, 3) the question
const rr = (g, x, y, w, h, r) => {g.beginPath(); g.roundRect(x, y, w, h, r);};
function cardBg(g, x, y, w, h) {g.save(); g.shadowColor = 'rgba(40,30,20,0.16)'; g.shadowBlur = 30; g.shadowOffsetY = 10; g.fillStyle = 'rgba(255,255,255,0.95)'; rr(g, x, y, w, h, 30); g.fill(); g.restore();}
const mixc = (a, b, u) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), u).getHexString();
// dashed frame with evenly spaced dashes and no seam (the dash count fits the perimeter, the pattern starts at the middle of the top edge)
const dashRR = (g, x, y, w, h, r) => {r = Math.min(r, w / 2, h / 2); const per = 2 * (w - 2 * r) + 2 * (h - 2 * r) + 2 * PI * r, P = per / (2 * Math.round(per / 52));
  g.lineCap = 'butt'; g.setLineDash([15, P - 15]); g.lineDashOffset = P - (w / 2 - r - 7.5) % P; rr(g, x, y, w, h, r); g.stroke(); g.setLineDash([]); g.lineDashOffset = 0;};
function drawPanel(v) {const g = panG; g.clearRect(0, 0, 1080, 350); let a = fadeIn(v, 45.75, 53.3, 0.3);
  if (a > 0) {g.save(); g.globalAlpha = a; cardBg(g, 60, 16, 960, 274); const x0 = 112, x1 = 748, x2 = 968, y = 153, hh = 54, p = eo(seg(v, 46.1, 49.3)), o = sm(seg(v, 49.6, 50.3));
    g.fillStyle = '#e4dfd6'; rr(g, x0, y - hh / 2, x1 - x0, hh, hh / 2); g.fill(); g.fillStyle = '#1f2c55'; rr(g, x0, y - hh / 2, Math.max(hh, (x1 - x0) * p), hh, hh / 2); g.fill();
    g.fillStyle = 'rgba(255,255,255,0.75)'; for (const k of [1, 2]) g.fillRect(x0 + (x1 - x0) * k / 3 - 1.5, y - hh / 2 + 9, 3, hh - 18);
    g.fillStyle = '#c9c3b7'; for (let m = 1; m < 36; m++) g.fillRect(Math.round(x0 + (x1 - x0) * m / 36) - 1, y + 33, 2, m % 12 ? 6 : 12);
    T2(g, 'weiterzahlen', (x0 + x1) / 2, 85, '600 36px Poppins', '#1f2c55');
    ['2027', '2028', '2029'].forEach((q, i) => {g.globalAlpha = a * (0.3 + 0.7 * sm(seg(p, (i + 0.15) / 3, (i + 0.6) / 3))); T2(g, q, x0 + (x1 - x0) * (i + 0.5) / 3, y + 74, '600 32px Poppins', '#1b1b22');});
    g.globalAlpha = a; g.lineWidth = 5; g.strokeStyle = mixc('#c9c3b7', '#E01E2B', o); dashRR(g, x1 + 20.5, y - hh / 2 + 2.5, x2 - x1 - 23, hh - 5, hh / 2);
    const tc = mixc('#aaa59b', '#1b1b22', o); T2(g, 'offen', (x1 + 18 + x2) / 2, 85, '600 36px Poppins', tc); T2(g, 'ab 2030', (x1 + 18 + x2) / 2, y + 74, '600 32px Poppins', tc);
    const q = back(seg(v, TM.offen + 0.05, TM.offen + 0.45)); if (q > 0) {g.save(); g.translate((x1 + 18 + x2) / 2, y + 2); g.scale(q, q); T2(g, '?', 0, 0, '800 42px "Inter Tight"', '#E01E2B'); g.restore();}
    g.restore();}
  a = fadeIn(v, TM.mdr2 + 0.05, 58.95, 0.3);
  if (a > 0) {const names = ['Sachsen', 'Thüringen', 'Sachsen-Anhalt'], sw = [54.59, 55.04, 99], tw = 302, gap = 27, x00 = (1080 - 3 * tw - 2 * gap) / 2;
    names.forEach((nm, i) => {const x = x00 + i * (tw + gap), ap = sm(seg(v, TM.mdr2 + 0.1 + i * 0.12, TM.mdr2 + 0.5 + i * 0.12)), off = i === 2 ? sm(seg(v, TM.lsa + 0.5, TM.lsa + 1.3)) : 0, cx = x + tw / 2, by = 166;
      g.save(); g.globalAlpha = a * ap; g.translate(0, (1 - ap) * 18); cardBg(g, x, 16, tw, 274); const col = mixc('#1f2c55', '#aaa59b', off);
      g.strokeStyle = col; g.lineWidth = 6; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(cx - 24, by); g.lineTo(cx, by - 88); g.lineTo(cx + 24, by); g.moveTo(cx - 15, by - 34); g.lineTo(cx + 15, by - 34); g.stroke();
      g.fillStyle = col; g.beginPath(); g.arc(cx, by - 94, 9, 0, 7); g.fill();
      for (let k = 0; k < 3; k++) {const ph = (v * 0.7 + k / 3) % 1; g.globalAlpha = a * ap * (1 - off) * Math.sin(PI * ph) * 0.9; g.lineWidth = 5; g.strokeStyle = '#3f6fd0';
        for (const sx of [-1, 1]) {g.beginPath(); g.arc(cx, by - 94, 22 + ph * 36, sx > 0 ? -0.6 : PI - 0.6, sx > 0 ? 0.6 : PI + 0.6); g.stroke();}}
      g.globalAlpha = a * ap; T2(g, nm, cx, 212, '800 31px "Inter Tight"', '#1b1b22');
      // die Unterzeile wechselt nacheinander (alte Zeile aus, dann neue ein), damit nie zwei Texte übereinander liegen
      const t2 = i === 2 ? TM.lsa + 0.5 : sw[i], outA = 1 - sm(seg(v, t2, t2 + 0.15)), inA = sm(seg(v, t2 + 0.15, t2 + 0.35));
      g.globalAlpha = a * ap * outA; T2(g, 'MDR-Sendegebiet', cx, 254, '500 26px Poppins', '#5a6475');
      g.globalAlpha = a * ap * inA; if (i < 2) T2(g, 'MDR sendet weiter', cx, 254, '500 26px Poppins', '#5a6475'); else T2(g, 'Auftrag fiele weg', cx, 254, '600 26px Poppins', '#1b1b22');
      if (off > 0) {g.globalAlpha = a * ap * off; g.lineWidth = 5; g.strokeStyle = '#E01E2B'; dashRR(g, x + 4, 20, tw - 8, 266, 27);} g.restore();});}   // roter Rahmen nur um Sachsen-Anhalt
  a = fadeIn(v, 59.15, OUT0 + 0.3, 0.3);
  if (a > 0) {const tw = 465, gap = 30; [['Richtiger Schritt', TM.richtig + 0.1], ['Fehler', TM.fehler + 0.15]].forEach(([q, t], i) => {const h = sm(seg(v, t, t + 0.25)), bump = 1 + 0.03 * h * (1 - seg(v, t + 0.25, t + 0.6));
      g.save(); g.globalAlpha = a; g.translate(60 + i * (tw + gap) + tw / 2, 96 + (1 - eo(seg(v, 59.15, 59.55))) * 20); g.scale(bump, bump); cardBg(g, -tw / 2, -72, tw, 144);
      g.strokeStyle = `rgba(31,44,85,${h})`; g.lineWidth = 5; rr(g, -tw / 2 + 2.5, -69.5, tw - 5, 139, 28); g.stroke(); g.fillStyle = '#1f2c55'; g.beginPath(); g.arc(0, -36, 19, 0, 7); g.fill(); T2(g, 'AB'[i], 0, -34, '700 24px Poppins', '#ffffff'); T2(g, q, 0, 22, '800 46px "Inter Tight"', '#1b1b22'); g.restore();});
    g.save(); g.globalAlpha = a * 0.8; T2(g, 'Antworte mit A oder B · Stand: 16.12.2026', 540, 214, '500 24px Poppins', '#1b1b22'); g.restore();}}
// outro (2D): the picture gets darker, „function“ letter by letter, then the red dot pops in
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ state at voice time v
function setT(vn) {VN = vn; const v = vOld(vn);
  // clock, board
  const mins = 15 * 60 + 8 + v / 3; clockHands[0].rotation.z = -(mins / 720) * 2 * PI; clockHands[1].rotation.z = -(mins / 60) * 2 * PI;
  drawBoard(cJa(v) ? String(cJa(v)) : '–', cNein(v) ? String(cNein(v)) : '–');
  // seats: 43 turn gold, 39 dark blue, one stays neutral; the side that is being named glows
  const jaGlow = fadeIn(v, TM.afd, TM.gegen - 0.1, 0.5), neinGlow = fadeIn(v, TM.gegen, 32.3, 0.5), pul = 0.5 + 0.5 * Math.sin(2 * PI * 0.5 * v);
  for (const st of byTh) {const m = st.mat;
    if (st.vote === 'ja') {const g_ = sm(seg(v, TM.ja + st.ord / 60, TM.ja + 0.3 + st.ord / 60)); m.color.copy(SEATC).lerp(GOLD, g_); m.emissive.setHex(0xf5a000); m.emissiveIntensity = g_ * (0.28 + jaGlow * (0.22 + 0.3 * pul)); st.fm.color.copy(TIERC).lerp(FJA, g_); st.fm.emissive.setHex(0xf5a000); st.fm.emissiveIntensity = g_ * jaGlow * (0.1 + 0.16 * pul);}
    else if (st.vote === 'nein') {const i = st.ord - 44, g_ = sm(seg(v, TM.nein + i / 60, TM.nein + 0.3 + i / 60)); m.color.copy(SEATC).lerp(NAVY, g_); m.emissive.setHex(0x4f73d8); m.emissiveIntensity = g_ * neinGlow * (0.3 + 0.3 * pul); st.fm.color.copy(TIERC).lerp(FNEIN, g_); st.fm.emissive.setHex(0x4f73d8); st.fm.emissiveIntensity = g_ * neinGlow * (0.12 + 0.2 * pul);}
    else {m.color.copy(SEATC).lerp(NEUT, sm(seg(v, 13.75, 14.15))); m.emissiveIntensity = 0;}}
  // stamp (never lands), dashed outline, scales, calendar
  STAMP.position.y = TOPY + FH + stampGap(v); const dip_ = sm(seg(v, 32.45, 33.25)) * (1 - sm(seg(v, 33.65, 34.6))); STAMP.rotation.z = 0.03 * Math.sin(2 * PI * 0.21 * v + 0.6) * seg(v, 1.5, 2.8) * (1 - dip_) * (1 - slamHold(VN));
  SHM.opacity = 0.05 + 0.3 * (1 - Math.min(1, Math.max(0, (stampGap(v) - 0.1) / 0.12)));
  FOLDERS.forEach((g, i) => {g.userData.m.emissiveIntensity = glow(v, i); g.userData.m.emissive.setHex(FCOL[i]).lerp(WHITEC, 0.5 * slamFlash(vn));});
  DASHM.opacity = Math.min(1, 0.84 + 0.16 * Math.sin(2 * PI * 0.9 * v) + 0.3 * slamFlash(vn));
  const env = 0.05 + 0.95 * sm(seg(v, 36.3, 37.3)) * (1 - sm(seg(v, 43.4, 44.6))), sa = 0.24 * env * Math.sin(2 * PI * 0.4 * v);
  BEAM.rotation.z = sa; PANS.forEach((P, i) => {const sx = i ? 1 : -1; P.position.set(sx * 0.065 * Math.cos(sa), BEAMY + sx * 0.065 * Math.sin(sa), 0);});
  CALP.rotation.x = -PI * 0.965 * eio(seg(v, 18.55, 19.45)); const pf_ = 1 - sm(seg(v, 19.6, 20.4)); CALP.visible = pf_ > 0.01; CALP.children.forEach(c => {c.material.opacity = pf_;});
  sh2El.style.opacity = Math.max(1 - sm(seg(v, 10.5, 11.4)), sm(seg(v, 31.7, 32.5)) * (1 - sm(seg(v, 43.9, 44.8))));
  // camera
  camAt(v);
  // overlays
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? (typeof ti[2] === 'function' ? ti[2](v) : ti[2]) : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2](v) + '<small>' + (typeof n[3] === 'function' ? n[3](v) : n[3]) + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const si = SUBS.findIndex(q => vn >= q[0] && vn < q[1]), sb = SUBS[si]; const st_ = sb ? sb[2] : '';
  const jA = sb && si > 0 && sb[0] - SUBS[si - 1][1] < 0.001 && SUBS[si - 1][2] !== '', jB = sb && si < SUBS.length - 1 && SUBS[si + 1][0] - sb[1] < 0.001 && SUBS[si + 1][2] !== ''; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? (jA ? 1 : seg(vn, sb[0], sb[0] + 0.15)) * (jB ? 1 : 1 - seg(vn, sb[1] - 0.12, sb[1])) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0; subEl.style.transform = sb && !jA ? `translateY(${(1 - eo(seg(vn, sb[0], sb[0] + 0.3))) * 8}px)` : 'none';
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) : 0;
  logoEl.style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);
  drawBar(v, fadeIn(v, 11.75, 20.3)); drawPanel(v); outro(v);}

// ------------------------------------------------------------------ render contract and checks
window.TOTAL = Math.round((END_V - D + VO) * FPSQ);
window.setT = setT;
window.DBG = {renderer, scene, cam, THREE, KEYS, F, camAt};   // für Prüfskripte (Kamera, Abstände, Flackern)
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
// check: the stamp must never touch the folders, the pans of the scales must stay clear of the last folder and of the table
window.CHECK = (step = 0.05) => {let stamp = 9, at = 0, pan = 9, panY = 9;
  for (let v = -VO; v <= END_V - D; v += step) {setT(v); const c = STAMP.position.y - Math.abs(Math.sin(STAMP.rotation.z)) * STW / 2 - Math.max(...FOLDERS.map(g => g.position.y + FH)); if (c < stamp) {stamp = c; at = v;}
    PANS.forEach(P => {pan = Math.min(pan, SCX + P.position.x - 0.026 - (FX0 + 3 * (FW + FGAP) + FW / 2)); panY = Math.min(panY, P.position.y - 0.0825);});}
  return {stampClearance: +stamp.toFixed(3), at: +at.toFixed(2), panToFolder: +pan.toFixed(3), panAboveTable: +panY.toFixed(3), ja: byTh.filter(s => s.vote === 'ja').length, nein: byTh.filter(s => s.vote === 'nein').length, neutral: byTh.filter(s => s.vote === 'none').length};};
setT(Q.has('t') ? +Q.get('t') : 0); renderer.render(scene, cam); window.ready = true;
