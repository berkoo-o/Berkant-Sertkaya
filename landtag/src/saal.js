// „Feueralarm beim Amtseid“ (Landtag Sachsen-Anhalt, 08.12.2026) im Look Architekturmodell: ein vereinfachter Plenarsaal mit 83 Plätzen,
// der die Geschichte zu Toms Stimme erzählt. Hook: der Alarm läuft schon, dann spult das Modell zurück an den Anfang.
// Danach: 42 von 83 nötig, die Stimme aus dem Koffer im 1. Wahlgang (ein Saaldiener trägt ihn hinaus), 41 und 44 Stimmen im Mehrheitsbalken,
// 39 AfD-Sitze, der Amtseid am Rednerpult, der Feueralarm (Rot = roter Faden, nur die Alarmleuchte), viele verlassen den Saal, Fehlalarm, LKA, Frage A/B.
// Zeiten: v = Stimm-Zeit (voice/words.json), s = Geschichts-Zeit (im Hook vorgespult, sonst s = v).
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
const HK = 41.6, RW0 = 6.55, RW1 = 7.9;              // hook shows story time 41.6–48.15 (alarm already on), then rewinds to 7.9
const AL0 = 41.55, AL1 = 49.7;                        // fire alarm in story time
const OUT0 = 63.4, END_V = 66.4;
const storyS = v => v < RW0 ? v + HK : v < RW1 ? lerp(RW0 + HK, RW1, eio(seg(v, RW0, RW1))) : v;

// ------------------------------------------------------------------ renderer, light (look 1, tuned by the depth check)
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.02; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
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
const M = {floor: std(0xffffff, {map: wood('#e2c9a0', '#a7783f')}), base: std(0xffffff, {map: ply, roughness: 0.8}), wall: std(0xefe9df), trim: std(0xdcd4c6), tier: std(0xf1ede6),
  desk: std(0xffffff, {map: wood('#eedcbb', '#c09868')}), wains: std(0xffffff, {map: wood('#e3cba0', '#a87d4a')}), carpet: std(0x6c84c8, {roughness: 0.95}),
  seat: std(0x3f5a9e, {roughness: 0.7}), pres: std(0xffffff, {map: wood('#e2c79a', '#a87d4a')}), presFront: std(0x3f5a9e, {roughness: 0.7}),
  glass: std(0xcfe2ee, {transparent: true, opacity: 0.42, roughness: 0.1}), win: std(0xa9d2f0, {roughness: 0.15, emissive: 0x9fd0ff, emissiveIntensity: 0.25}),
  plant: std(0x5e9f5c), pot: std(0xc98760), leg: std(0x4a4f5c, {roughness: 0.8}), mic: std(0xc9ccd3, {roughness: 0.45, metalness: 0.3}),
  paper: std(0xfbfaf6), lap: std(0xd9dce3, {roughness: 0.5}), scr: std(0xcfe6ff, {emissive: 0xbfe0ff, emissiveIntensity: 0.35}),
  booth: std(0xb9cdee), curtain: std(0x9fd3b8, {roughness: 0.95}), slat: std(0xffffff, {map: wood('#e6cfa6', '#b48a55')}), brass: std(0xd8b25a, {metalness: 0.6, roughness: 0.35}),
  pole: std(0xc9ccd3, {metalness: 0.5, roughness: 0.4}), cloth: std(0x9fc9a8, {roughness: 0.95}), dark: std(0x3a3d48, {roughness: 0.6}), sage: std(0xcfe0cf, {roughness: 0.95}),
  case: std(0x2e3038, {roughness: 0.5}), grille: std(0x8d919c, {roughness: 0.6}), navy: std(0x283352, {roughness: 0.75})};
const PAL = [0x2f4f8f, 0x2e8b84, 0x86b893, 0xe0916a, 0x8e6bb8, 0x5a6475, 0xd894ab, 0x4f9fca, 0xa8957a].map(c => std(c, {roughness: 0.75}));
const SKIN = [0xf3d2b4, 0xe5b892, 0xc99a72, 0x9c6c4c].map(c => std(c, {roughness: 0.7}));
const HAIR = [0x3b2a20, 0x5a3d2a, 0x2a2622, 0x8a6a48, 0xb9b1a6, 0x6b4a32].map(c => std(c, {roughness: 0.9}));
const pick = a => a[Math.floor(R() * a.length)];

// ------------------------------------------------------------------ the hall (open dollhouse: back wall and left wall)
const G = grp(scene);
const X0 = -2.45, X1 = 2.45, Z0 = -2.25, Z1 = 1.15, WH = 1.45, DZ = -0.8, DW = 0.34, DH = 0.6;
add(G, rbox(X1 - X0, 0.08, Z1 - Z0, 0.02), M.floor, 0, -0.04, (Z0 + Z1) / 2);
add(G, rbox(X1 - X0 + 0.16, 0.26, Z1 - Z0 + 0.16, 0.02), M.base, 0, -0.21, (Z0 + Z1) / 2);
{const gp = new THREE.Mesh(new THREE.PlaneGeometry(16, 16), new THREE.ShadowMaterial({color: 0x3a2a1a, opacity: 0.2})); gp.rotation.x = -PI / 2; gp.position.set(0, -0.342, (Z0 + Z1) / 2); gp.receiveShadow = true; scene.add(gp);
  const bw = X1 - X0 + 1.1, bd = Z1 - Z0 + 1.1, bt = tex(512, Math.round(512 * bd / bw), (g, w, h) => {g.filter = 'blur(26px)'; g.fillStyle = 'rgba(55,40,25,0.55)'; g.fillRect(w * 0.1, h * 0.1, w * 0.8, h * 0.8);});
  const bm = new THREE.Mesh(new THREE.PlaneGeometry(bw, bd), new THREE.MeshBasicMaterial({map: bt, transparent: true, depthWrite: false, toneMapped: false})); bm.rotation.x = -PI / 2; bm.position.set(0.05, -0.341, (Z0 + Z1) / 2 + 0.05); bm.renderOrder = -1; scene.add(bm);
  const aoM = new THREE.MeshBasicMaterial({map: tex(32, 128, (g, w, h) => {const r = g.createLinearGradient(0, 0, 0, h); r.addColorStop(0, 'rgba(70,50,30,0.34)'); r.addColorStop(1, 'rgba(70,50,30,0)'); g.fillStyle = r; g.fillRect(0, 0, w, h);}), transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2});
  const s1 = new THREE.Mesh(new THREE.PlaneGeometry(X1 - X0 - 0.1, 0.32), aoM); s1.rotation.x = -PI / 2; s1.position.set(0.05, 0.002, Z0 + 0.26); G.add(s1);
  const s2 = new THREE.Mesh(new THREE.PlaneGeometry(Z1 - Z0 - 0.1, 0.32), aoM); s2.rotation.set(-PI / 2, 0, -PI / 2); s2.position.set(X0 + 0.26, 0.002, (Z0 + Z1) / 2 + 0.05); G.add(s2);}
// back wall
add(G, rbox(X1 - X0, WH, 0.1, 0.02), M.wall, 0, WH / 2, Z0 + 0.05);
add(G, rbox(X1 - X0, 0.05, 0.13, 0.015), M.trim, 0, WH + 0.02, Z0 + 0.05);
add(G, rbox(X1 - X0 - 0.12, 0.3, 0.02, 0.008), M.wains, 0.06, 0.15, Z0 + 0.11);
for (const x of [-1.85, 1.85]) {add(G, rbox(0.34, 0.22, 0.02, 0.01), M.win, x, 1.15, Z0 + 0.11, false); add(G, rbox(0.4, 0.03, 0.04, 0.01), M.trim, x, 1.025, Z0 + 0.12);}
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
  add(CLK, new THREE.CircleGeometry(0.09, 32), new THREE.MeshStandardMaterial({map: face, roughness: 0.6}), 0, 0, 0.0128, false);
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
  add(G, rampGeo(r - 0.27, r + 0.09, hT), M.tier, CC.x, 0, CC.z); if (i === 0) add(G, rampGeo(r - 0.27, r + 0.09, hT, 1), M.tier, CC.x, 0, CC.z);
  add(G, arcSlab(r - 0.26, r - 0.19, -A - 0.04, A + 0.04, 0.1), M.desk, CC.x, hT, CC.z);
  for (let k = 0; k < CNT[i]; k++) {const th = -A + 2 * A * (k + 0.5) / CNT[i], [x, z] = polar(r, th), C = grp(G, x, hT, z, th + PI), CH = grp(C);
    SEATS.push({C, CH, th, row: i, k, hT, r});}});
const byTh = [...SEATS].sort((a, b) => b.th - a.th); byTh.slice(0, 39).forEach(s => s.afd = true);
byTh.filter(s => !s.afd).slice(0, 6).forEach(s => s.stay = true);
const OWNER = SEATS.find(s => s.row === 0 && s.k === 0), CAND = SEATS.find(s => s.row === 0 && s.k === CNT[0] - 1);
// chairs (AfD seats get their own material for the gold wave), desk items
const GOLD = new THREE.Color(0xf9b322), SEATC = new THREE.Color(0x3f5a9e);
for (const s of SEATS) {const m = s.afd ? M.seat.clone() : M.seat; s.mat = m;
  add(s.CH, rbox(0.1, 0.03, 0.09, 0.01), m, 0, 0.055, 0); add(s.CH, rbox(0.1, 0.1, 0.022, 0.01), m, 0, 0.11, -0.045); add(s.CH, new THREE.CylinderGeometry(0.008, 0.008, 0.05, 6), M.trim, 0, 0.025, 0);
  const mc = add(s.C, micGeo, M.mic, -0.035, 0.1 + 0.031, 0.198, false); mc.rotation.x = -0.5; add(s.C, micHead, M.mic, -0.035, 0.162, 0.181, false);
  if (s === OWNER) continue;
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
for (const [x, cols] of [[-1.15, [std(0x3b3d48), std(0xf1cf5e)]], [1.15, [std(0x6f8fd8), std(0x6f8fd8)]]]) {add(G, new THREE.CylinderGeometry(0.008, 0.01, 0.92, 8), M.pole, x, 0.46, -2.02); add(G, new THREE.SphereGeometry(0.016, 10, 8), M.brass, x, 0.93, -2.02);
  add(G, rbox(0.13, 0.17, 0.012, 0.004), cols[0], x + 0.075, 0.79, -2.02); add(G, rbox(0.13, 0.17, 0.012, 0.004), cols[1], x + 0.075, 0.62, -2.02);
  if (x > 0) for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(G, new THREE.SphereGeometry(0.006, 6, 4), std(0xf1cf5e), x + 0.075 + Math.sin(a) * 0.04, 0.705 + Math.cos(a) * 0.04, -2.012, false);}}
// LED board above the Präsidium (redrawn when its text changes)
const boardC = document.createElement('canvas'); boardC.width = 1200; boardC.height = 440; const boardG = boardC.getContext('2d');
const boardT = new THREE.CanvasTexture(boardC); boardT.colorSpace = THREE.SRGBColorSpace; boardT.anisotropy = 8; let boardKey = '';
function drawBoard(head, big, right, rightBig) {const k = [head, big, right, rightBig].join('|'); if (k === boardKey) return; boardKey = k; const g = boardG, w = 1200, h = 440;
  g.clearRect(0, 0, w, h); g.fillStyle = '#1b2033'; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill();
  T2(g, head, 70, 84, '600 64px Poppins', '#9aa6c8', 'left'); T2(g, 'Siegmund', 70, 255, '600 92px Poppins', '#ffffff', 'left');
  if (big) T2(g, big, 760, 255, '800 230px "Inter Tight"', '#ffffff');
  if (rightBig) {T2(g, right, 1040, 175, '600 60px Poppins', '#9aa6c8'); T2(g, rightBig, 1040, 290, '800 160px "Inter Tight"', '#9aa6c8');} else T2(g, right, 1040, 255, '600 60px Poppins', '#9aa6c8');
  boardT.needsUpdate = true;}
add(G, rbox(1.81, 0.70, 0.04, 0.02), M.trim, 0, 0.92, -2.105);
add(G, new THREE.PlaneGeometry(1.74, 0.64), new THREE.MeshBasicMaterial({map: boardT, toneMapped: false}), 0, 0.92, -2.084, false);

// ------------------------------------------------------------------ speaker's desk, ballot booths, ballot box, press cameras, plants
add(G, rbox(0.22, 0.2, 0.12, 0.02), M.pres, 0, 0.1, -0.98); add(G, rbox(0.26, 0.022, 0.15, 0.01), M.desk, 0, 0.205, -0.98).rotation.x = 0.2;
add(G, rbox(0.18, 0.05, 0.006, 0.002), std(0x9fb8e6), 0, 0.12, -0.918);
for (const x of [-0.05, 0.05]) {const m = add(G, new THREE.CylinderGeometry(0.0025, 0.0025, 0.08, 6), M.mic, x, 0.25, -1.0, false); m.rotation.x = -0.55; add(G, micHead, M.mic, x, 0.284, -1.021, false);}
const CURT = [];
for (const x of [1.42, 1.72]) {const B = grp(G, x, 0, -1.42); add(B, rbox(0.24, 0.36, 0.02, 0.006), M.booth, 0, 0.18, -0.1); for (const sx of [-1, 1]) add(B, rbox(0.02, 0.36, 0.2, 0.006), M.booth, sx * 0.11, 0.18, 0);
  add(B, rbox(0.24, 0.02, 0.22, 0.006), M.booth, 0, 0.37, 0); add(B, rbox(0.2, 0.012, 0.03, 0.003), M.slat, 0, 0.17, -0.075);
  const c = add(B, rbox(0.2, 0.26, 0.008, 0.003), M.curtain, 0, 0.215, 0.1); CURT.push(c);}
const URN = V3(0.95, 0, -1.30);
add(G, rbox(0.26, 0.12, 0.18, 0.012), M.cloth, URN.x, 0.06, URN.z);
add(G, rbox(0.16, 0.16, 0.14, 0.01), M.glass, URN.x, 0.2, URN.z, false); add(G, rbox(0.17, 0.018, 0.15, 0.006), M.dark, URN.x, 0.289, URN.z); add(G, rbox(0.09, 0.004, 0.014, 0.002), std(0x15161b), URN.x, 0.299, URN.z, false);
const STACK = add(G, new THREE.BoxGeometry(0.14, 1, 0.12), M.paper, URN.x, 0.125, URN.z, false);
const camM = std(0x34363f, {roughness: 0.45, metalness: 0.3});
for (const [x, z, ry] of [[1.98, 0.55, -2.3], [2.16, -0.2, -1.75]]) {const T = grp(G, x, 0, z, ry);
  for (let i = 0; i < 3; i++) {const a = i * 2 * PI / 3, L = add(T, new THREE.CylinderGeometry(0.005, 0.005, 0.3, 5), camM, Math.sin(a) * 0.05, 0.143, Math.cos(a) * 0.05, false); L.rotation.set(-Math.cos(a) * 0.32, 0, Math.sin(a) * 0.32);}
  add(T, rbox(0.07, 0.07, 0.13, 0.012), camM, 0, 0.32, 0.01); add(T, new THREE.CylinderGeometry(0.022, 0.026, 0.06, 14).rotateX(PI / 2), camM, 0, 0.325, 0.1); add(T, rbox(0.072, 0.012, 0.09, 0.004), std(0x6cc0c6), 0, 0.36, 0.0);
  const f = fig(T, {scale: 1.08}); place(f, 0, 0, -0.15, 0); pose(f, 1); f.arms[0].rotation.x = -0.9; f.arms[1].rotation.x = -0.9;}
for (const [x, z] of [[2.15, -1.95], [1.85, 0.97], [-2.12, -1.95]]) {const P = grp(G, x, 0, z); add(P, new THREE.CylinderGeometry(0.07, 0.055, 0.12, 12), M.pot, 0, 0.06, 0);
  for (let i = 0; i < 4; i++) {const b = add(P, new THREE.IcosahedronGeometry(0.075, 1), M.plant, (R() - 0.5) * 0.08, 0.17 + i * 0.05, (R() - 0.5) * 0.08); b.scale.y = 1.2;}}

// ------------------------------------------------------------------ emergency exit: door leaf, sign, flashing light, fire alarm button
const DOOR = grp(G, X0 + 0.05, 0, DZ - 0.17, -PI / 2);
add(DOOR, rbox(0.33, 0.58, 0.025, 0.01), std(0xc9c2b6), 0.165, 0.29, 0); add(DOOR, rbox(0.24, 0.016, 0.016, 0.006), M.pole, 0.17, 0.3, 0.022);
{const sg = tex(320, 140, (g, w, h) => {g.fillStyle = '#12a150'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.fillRect(16, 16, 110, 108); g.fillStyle = '#12a150';
    g.beginPath(); g.arc(80, 40, 11, 0, 7); g.fill(); g.lineWidth = 12; g.strokeStyle = '#12a150'; g.lineCap = 'round'; g.beginPath(); g.moveTo(74, 56); g.lineTo(62, 88); g.lineTo(40, 104); g.moveTo(62, 88); g.lineTo(84, 104); g.moveTo(70, 64); g.lineTo(96, 72); g.moveTo(70, 64); g.lineTo(46, 70); g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.moveTo(222, 22); g.lineTo(262, 64); g.lineTo(238, 64); g.lineTo(238, 118); g.lineTo(206, 118); g.lineTo(206, 64); g.lineTo(182, 64); g.closePath(); g.fill();});
  const m = new THREE.MeshStandardMaterial({map: sg, emissive: 0xffffff, emissiveMap: sg, emissiveIntensity: 0.9}); add(G, new THREE.PlaneGeometry(0.24, 0.105), m, X0 + 0.104, 0.71, DZ, false).rotation.y = PI / 2;}
add(G, new THREE.CylinderGeometry(0.035, 0.04, 0.03, 16), M.trim, X0 + 0.115, 0.92, DZ).rotation.z = PI / 2;
const BEACON = new THREE.MeshBasicMaterial({color: 0x6a2226, toneMapped: false}), BOFF = new THREE.Color(0x6a2226), BON = new THREE.Color(0xff2b2b);
add(G, new THREE.SphereGeometry(0.036, 16, 10, 0, PI * 2, 0, PI / 2), BEACON, X0 + 0.13, 0.92, DZ, false).rotation.z = -PI / 2;
const FM = V3(X0 + 0.11, 0.42, DZ + 0.36);
const FMM = new THREE.MeshStandardMaterial({color: 0xE01E2B, emissive: 0xE01E2B, emissiveIntensity: 0.15, roughness: 0.5});
{const B = grp(G, FM.x, FM.y, FM.z); add(B, rbox(0.022, 0.1, 0.1, 0.01), FMM, 0, 0, 0); add(B, new THREE.CylinderGeometry(0.026, 0.026, 0.006, 20), std(0xf4f2ee), 0.012, 0, 0).rotation.z = PI / 2;}
const RL1 = new THREE.PointLight(0xff1428, 0, 4.5, 1.3); RL1.position.set(X0 + 0.4, 0.95, DZ); scene.add(RL1);
const RL2 = new THREE.PointLight(0xff1030, 0, 7.5, 1.0); RL2.position.set(-0.6, 1.9, -0.5); scene.add(RL2);
const GLOW = new THREE.Sprite(new THREE.SpriteMaterial({map: tex(128, 128, (g) => {const r = g.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, 'rgba(255,60,60,1)'); r.addColorStop(0.3, 'rgba(255,40,40,0.45)'); r.addColorStop(1, 'rgba(255,0,0,0)'); g.fillStyle = r; g.fillRect(0, 0, 128, 128);}),
  transparent: true, depthWrite: false, toneMapped: false, opacity: 0})); GLOW.scale.setScalar(0.6); GLOW.position.set(X0 + 0.2, 0.92, DZ); scene.add(GLOW);
// magnifying glass in front of the fire alarm button (what triggered it?)
const MAG = grp(scene); MAG.visible = false;
{const ring = add(MAG, new THREE.TorusGeometry(0.075, 0.009, 10, 40), std(0x2f3f6e, {roughness: 0.4}), 0, 0, 0, false); add(MAG, new THREE.CircleGeometry(0.075, 32), new THREE.MeshStandardMaterial({color: 0xdff0ff, transparent: true, opacity: 0.18, roughness: 0.05}), 0, 0, 0, false);
  const hd = add(MAG, new THREE.CylinderGeometry(0.008, 0.009, 0.09, 10), std(0x2f3f6e, {roughness: 0.4}), 0.075, -0.075, 0, false); hd.rotation.z = PI / 4; ring.renderOrder = 2;}

// ------------------------------------------------------------------ the suitcase with the recording, and the sound waves
const CASE = grp(scene); add(CASE, rbox(0.032, 0.095, 0.064, 0.007), M.case, 0, 0, 0); add(CASE, rbox(0.007, 0.012, 0.032, 0.003), M.case, 0, 0.0535, 0);
for (const sx of [-1, 1]) {add(CASE, new THREE.CircleGeometry(0.017, 20), M.grille, sx * 0.0162, -0.006, 0, false).rotation.y = sx * PI / 2; add(CASE, new THREE.BoxGeometry(0.002, 0.004, 0.064), M.grille, sx * 0.0162, 0.04, 0, false);}
const CASE_TH = -75 * PI / 180, CASE_DESK = (() => {const [x, z] = polar(0.395, CASE_TH); return V3(x, hTi(0) + 0.1 + 0.0475, z);})();
const WAVE_T = tex(256, 256, (g) => {g.lineCap = 'round'; for (const sx of [-1, 1]) for (let k = 0; k < 3; k++) {g.strokeStyle = '#3f6fd0'; g.lineWidth = 12; g.beginPath(); g.arc(128, 128, 34 + k * 30, sx > 0 ? -0.55 : PI - 0.55, sx > 0 ? 0.55 : PI + 0.55); g.stroke();}});
const WAVES = [0, 1, 2].map(() => {const s = new THREE.Sprite(new THREE.SpriteMaterial({map: WAVE_T, transparent: true, depthWrite: false, opacity: 0})); scene.add(s); return s;});

// ------------------------------------------------------------------ routes for the walking figures
function ptAt(l, d) {const c = l.cum; let i = 1; while (i < c.length - 1 && c[i] < d) i++; const u = c[i] > c[i - 1] ? clamp((d - c[i - 1]) / (c[i] - c[i - 1])) : 0; return l.pts[i - 1].clone().lerp(l.pts[i], u);}
const dirYaw = (l, d) => {const a = ptAt(l, Math.max(0, d - 0.07)), b = ptAt(l, Math.min(l.len, d + 0.07)); return Math.atan2(b.x - a.x, b.z - a.z);};
const P3 = q => q.isVector3 ? q.clone() : q.length === 3 ? V3(q[0], q[1], q[2]) : V3(q[0], gh(q[0], q[1]), q[1]);
function mkRoute(t0, legs, sp) {const L = [];
  for (const l of legs) {if (l.p && L.length && L[L.length - 1].p) L[L.length - 1].p.push(...l.p.slice(1)); else L.push(l.p ? {p: l.p.slice()} : {...l});}
  let t = t0; for (const l of L) {if (l.p) {l.pts = l.p.map(P3); l.cum = [0]; for (let i = 1; i < l.pts.length; i++) l.cum.push(l.cum[i - 1] + Math.hypot(l.pts[i].x - l.pts[i - 1].x, l.pts[i].z - l.pts[i - 1].z)); l.len = l.cum[l.cum.length - 1];
      l.t0 = t; l.t1 = t + l.len / sp; l.yaw0 = dirYaw(l, 0); l.yaw1 = dirYaw(l, l.len);} else {l.t0 = t; l.t1 = t + l.w;} t = l.t1;}
  L.forEach((l, i) => {if (l.p) return; const pv = L[i - 1], nx = L[i + 1]; l.pos = pv ? pv.pts[pv.pts.length - 1].clone() : nx.pts[0].clone(); l.yin = pv ? pv.yaw1 : (l.yaw ?? nx.yaw0); l.yout = nx ? nx.yaw0 : (l.yaw ?? l.yin);});
  return {L, t0, t1: t, sp};}
function at(rt, t) {const L = rt.L; let l = L[L.length - 1]; for (const q of L) if (t < q.t1) {l = q; break;}
  if (l.p) {const d = clamp((t - l.t0) * rt.sp, 0, l.len); return {p: ptAt(l, d), yaw: dirYaw(l, d), ph: d / 0.13 * PI, amp: Math.min(1, d / 0.05, (l.len - d) / 0.05), wait: null};}
  const u = clamp(t - l.t0, 0, l.w), tt = 0.3; let yaw = l.yaw !== undefined ? angLerp(l.yin, l.yaw, sm(seg(u, 0, tt))) : l.yin;
  if (u > l.w - tt) yaw = angLerp(l.yaw ?? l.yin, l.yout, sm(seg(u, l.w - tt, l.w)));
  return {p: l.pos.clone(), yaw, ph: 0, amp: 0, wait: l, u};}
// the way out: along the gangway in front of the chairs, down the ramp, along the corridor to the door, into the bright corridor behind it
const E2 = [-2.2, 0, -0.8], E3 = [-2.62, 0, -0.8], E4 = [-2.62, 0, -0.4];
function exitPath(i, th0) {const rw = RW(i), hT = hTi(i), P = [];
  for (let th = th0; th > -AE; th -= 0.035) {const [x, z] = polar(rw, th); P.push([x, hT, z]);}
  for (let k = 0; k <= 8; k++) {const th = -AE - RD * k / 8, [x, z] = polar(rw, th); P.push([x, hT * (1 - k / 8), z]);}
  for (let k = 1; k <= 3; k++) {const th = -AE - RD + (PHI + AE + RD) * k / 3, [x, z] = polar(rw, th); P.push([x, 0, z]);}
  for (const r of [2.05, 2.2]) {if (r <= rw + 0.01) continue; const [x, z] = polar(r, PHI); P.push([x, 0, z]);}
  P.push([-2.205, 0, -1.0], E2, E3, E4); return P;}
const hiddenAt = p => p.x < -2.5 && p.z > -0.55;

// members leaving during the alarm: one after another through the door (exit times at least DT apart, so nobody runs into anybody)
const WSP = 0.65, DT = 0.31, STAND = 0.45;
{const rows = RAD.map((_, i) => SEATS.filter(s => s.row === i && !s.afd && !s.stay).sort((a, b) => a.th - b.th));
  rows.flat().forEach(s => {s.path = exitPath(s.row, s.th); s.rt0 = mkRoute(0, [{p: s.path}], WSP); s.L = s.rt0.t1; s.tMin = 44.3 + R() * 3.2;});
  let last = -1e9; const q = rows.map(r => r.slice());
  while (q.some(r => r.length)) {let best = null, bt = 1e9; for (const r of q) if (r.length) {const h = r[0], te = Math.max(h.tMin + STAND + h.L, last + DT); if (te < bt - 1e-6 || (Math.abs(te - bt) < 1e-6 && R() < 0.5)) {bt = te; best = r;}}
    const h = best.shift(); h.tExit = bt; h.tStand = bt - h.L - STAND; h.rt = mkRoute(h.tStand + STAND, [{p: h.path}], WSP); last = bt;}}
const LEAVERS = SEATS.filter(s => s.rt);

// candidate: from his seat to the speaker's desk, oath with the raised right hand
{const s = CAND, rw = RW(0), P = []; for (let th = s.th; th < AE; th += 0.035) {const [x, z] = polar(rw, th); P.push([x, hTi(0), z]);}
  for (let k = 0; k <= 8; k++) {const th = AE + RD * k / 8, [x, z] = polar(rw, th); P.push([x, hTi(0) * (1 - k / 8), z]);}
  for (let k = 1; k <= 2; k++) {const th = AE + RD + (-PHI - AE - RD) * k / 2, [x, z] = polar(rw, th); P.push([x, 0, z]);}
  P.push([0.22, 0, -1.17], [0, 0, -1.135]); s.tStand = 37.95; s.rt = mkRoute(s.tStand + STAND, [{p: P}, {w: 60, yaw: 0}], 0.55);}
// Saaldiener: comes in through the exit, takes the suitcase from the desk, carries it out
const SD = fig(G, {body: M.navy, scale: 1.05}); SD.F.visible = false;
const SD_IN = exitPath(0, -AE).reverse(), SD_OUT = exitPath(0, -AE);
const SD_T0 = 18.3, SD_SP = 0.62, SD_RT0 = mkRoute(SD_T0, [{p: SD_IN}], SD_SP), SD_TA = SD_RT0.t1, SD_W = 1.65, SD_YAW = 60 * PI / 180;
const SD_RT = mkRoute(SD_T0, [{p: SD_IN}, {w: SD_W, yaw: SD_YAW}, {p: SD_OUT}], SD_SP);
// voters: booth, then ballot box, in a loop during the ballots
const VA = [1.95, -0.95], VB1 = [1.42, -1.12], VBB = [1.42, -1.40], VD = [0.95, -1.10], VE = [1.2, -0.97], VW2 = [1.78, -0.80];
const loop = () => [{p: [VA, VB1, VBB]}, {w: 0.9, yaw: PI}, {p: [VBB, VB1, VD]}, {w: 0.5, yaw: PI, ballot: true}, {p: [VD, VE, VA]}];
const VOT = [{f: fig(G), rt: mkRoute(12.5, [{w: 0.01, yaw: -1.88}, ...loop(), ...loop(), ...loop(), {w: 60, yaw: -1.97}], 0.57)},
  {f: fig(G), rt: mkRoute(15.5, [{w: 0.01, yaw: 2.29}, {p: [VW2, VA]}, ...loop(), ...loop(), {p: [VA, VW2]}, {w: 60, yaw: -2.07}], 0.57)}];
const BALLOT = add(scene, new THREE.BoxGeometry(0.05, 0.002, 0.035), M.paper, 0, 0, 0, false); BALLOT.visible = false;

// ------------------------------------------------------------------ camera framings (fit the hall into the free band between the texts)
window.EVENTS = {ballots: VOT.flatMap(V => V.rt.L.filter(l => l.ballot).map(l => +(l.t0 + 0.36).toFixed(2)))};
function fit(pts, az, el, band = {}) {const B = {x0: 70, x1: 1010, y0: 560, y1: 1380, ...band}, c = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const a = az * PI / 180, e = el * PI / 180, dir = V3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)); const box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 40; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(13 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, az, el, d};}
const ALL = [V3(X0, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z1 + 0.1), V3(X1 + 0.1, -0.2, Z0), V3(X0, WH, Z0), V3(X1, WH, Z0), V3(X0, WH, Z1)];
const F = {
  W: fit(ALL, 28, 46, {x0: 50, x1: 1030, y0: 545, y1: 1390}),
  W2: fit([V3(-2.25, 0, -0.7), V3(2.25, 0, -0.7), V3(-1.5, 0.3, 0.6), V3(1.5, 0.3, 0.6), V3(0, 0.3, 1.1), V3(0, 0.3, -1.6), V3(-0.92, 1.3, Z0 + 0.15), V3(0.92, 1.3, Z0 + 0.15)], 22, 52, {x0: 60, x1: 1020, y0: 690, y1: 1390}),
  H: fit([V3(X0, 0, -1.35), V3(X0, 1.0, -0.3), V3(0.3, 0, -0.85), V3(0.95, 1.29, Z0 + 0.15), V3(-1.7, 0.3, 0.15)], 26, 38, {y0: 590, y1: 1390}),
  K: fit([V3(-1.1, 0, -0.45), V3(0.2, 0, -1.25), V3(-0.38, 0.3, -0.93), V3(-0.65, 0.35, -0.6), V3(-0.2, 0.35, -0.5)], 8, 56, {y0: 620, y1: 1390}),
  S: fit([V3(X0, 0, -1.0), V3(X0, 0.8, -0.62), V3(-0.3, 0.25, -0.93), V3(-0.4, 0, -1.2), V3(-1.4, 0.32, -0.45)], 22, 40, {y0: 600, y1: 1380}),
  U: fit([V3(-0.9, 0.55, Z0 + 0.15), V3(0.9, 1.29, Z0 + 0.15), V3(1.85, 0, -1.3), V3(0.95, 0.32, -1.2), V3(-0.2, 0, -0.9), V3(-0.95, 0.3, -1.6)], 16, 30, {y0: 690, y1: 1390}),
  P: fit([V3(-0.75, 0, -0.75), V3(0.75, 0, -1.35), V3(0, 0.48, -1.15), V3(-0.5, 0.35, -1.65), V3(0.5, 0.35, -1.65), V3(-0.92, 1.3, Z0 + 0.15), V3(0.92, 1.3, Z0 + 0.15)], 18, 30, {y0: 600, y1: 1390}),
  A: fit([V3(X0, 0, -1.25), V3(X0, 1.0, -0.4), V3(0.2, 0.3, -0.9), V3(-1.0, 0.3, -1.8), V3(-1.6, 0.3, 0.2), V3(0.92, 1.3, Z0 + 0.15), V3(0.92, 0.62, Z0 + 0.15)], 30, 40, {y0: 580, y1: 1380}),
  D: fit([V3(X0, 0, -1.2), V3(X0, 0.98, -0.3), V3(-1.75, 0, -1.2), V3(-1.8, 0.3, -0.25)], 55, 24, {y0: 600, y1: 1380}),
  Q: fit(ALL, 28, 46, {x0: 50, x1: 1030, y0: 560, y1: 1075}),
  Q2: fit(ALL, 30, 50, {x0: 140, x1: 940, y0: 650, y1: 1150})};
const KEYS = [[0, 'H'], [1.84, 'H'], [4.0, 'W'], [6.55, 'W'], [7.9, 'W'], [10.6, 'W'], [13.6, 'K'], [18.6, 'K'], [19.9, 'S'], [24.9, 'S'], [25.9, 'U'], [31.5, 'U'], [32.4, 'W2'], [37.6, 'W2'],
  [38.6, 'P'], [41.0, 'P'], [41.9, 'A'], [47.4, 'A'], [48.4, 'D'], [53.5, 'D'], [55.0, 'Q'], [OUT0, 'Q'], [END_V, 'Q2']];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const [ta, fa] = KEYS[i], [tb, fb] = KEYS[i + 1], u = eio(seg(v, ta, tb)), a = F[fa], b = F[fb];
  const t = a.t.clone().lerp(b.t, u), az = lerp(a.az, b.az, u) + Math.sin(v * 0.21) * 0.6, el = lerp(a.el, b.el, u), d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), u)) * (1 - 0.012 * Math.sin(v * 0.15));
  const A_ = az * PI / 180, E_ = el * PI / 180; cam.position.copy(t).add(V3(Math.cos(E_) * Math.sin(A_), Math.sin(E_), Math.cos(E_) * Math.cos(A_)).multiplyScalar(d)); cam.lookAt(t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ texts
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), logoEl = $('logo'), barEl = $('bar'), barG = barEl.getContext('2d'), abEl = $('ab'), redEl = $('red'), rwEl = $('rwfx');
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const RWI = '<svg width="74" height="54" viewBox="0 0 74 54" style="vertical-align:-4px;margin-right:20px"><path d="M36 5 L4 27 L36 49Z M70 5 L38 27 L70 49Z" fill="#1b1b22"/></svg>';
const TITLES = [[-1, 6.5, 'Feueralarm<br>beim Amtseid<small>Landtag Sachsen-Anhalt · 08.12.2026</small>'], [6.55, 7.9, RWI + 'Zurück<br>zum Anfang'], [7.9, 10.45, 'Wahl im Landtag<br>Sachsen-Anhalt'],
  [13.05, 25.45, v => 'Stimme aus<br>dem Koffer' + (v > 17.9 ? '<small>Aufnahme von Margot Friedländer (1921–2025), Holocaust-Überlebende</small>' : '')],
  [38.6, 47.5, 'Feueralarm<br>beim Amtseid'],
  [47.55, 53.55, v => 'Offiziell:<br>Fehlalarm' + (v > 48.8 ? '<small>Landtag: „havariebedingter Fehlalarm“' + (v > 52.0 ? '<br>Auswertung mit dem LKA angekündigt' : '') + '</small>' : '')],
  [53.6, 56.6, 'Das Video dazu<small>findet ihr in meiner Bio</small>'], [56.65, OUT0, 'Technischer Fehler<br>oder Absicht?']];
const c1 = s => s < 25.2 ? 0 : Math.min(41, Math.floor((s - 25.2) / (1.15 / 40)) + 1), c2 = s => s < 29.75 ? 0 : Math.min(44, Math.floor((s - 29.75) / (1.2 / 43)) + 1);
const NUMS = [[10.5, 12.99, () => '42 von 83', 'Stimmen braucht Siegmund für die Mehrheit'], [25.55, 29.75, v => c1(v) + ' Stimmen', 'im 1. Wahlgang, es fehlt genau eine'],
  [29.75, 31.7, v => c2(v) + (c2(v) === 1 ? ' Stimme' : ' Stimmen'), 'im 2. Wahlgang, nötig waren 42'], [31.7, 34.3, () => '39 Sitze', 'hat die AfD im Landtag'], [34.3, 38.55, () => '+5', 'Stimmen mindestens aus anderen Fraktionen, die Wahl ist geheim']];
const SRC_A = 'Quelle: Landtag Sachsen-Anhalt, 08.12.2026 · Modell vereinfacht, Sitzordnung nicht original', SRC_B = 'Quellen: Landtag Sachsen-Anhalt, t-online, ORF (08.12.2026) · Ursache noch nicht geklärt';
const SRCS = [[-1, 7.9, SRC_B], [7.9, 13.0, SRC_A], [13.0, 25.5, 'Quellen: Tagesspiegel (dpa), echo24, 08.12.2026 · Modell vereinfacht'], [25.5, 38.6, SRC_A], [38.6, OUT0, SRC_B]];
const SUBS = (() => {const groups = ['Bei der Vereidigung des ersten AfD-Ministerpräsidenten Deutschlands', 'geht plötzlich der Feueralarm los.', 'Aber von vorne.', 'Im Landtag von Sachsen-Anhalt braucht Ulrich Siegmund', '42 von 83 Stimmen.',
  'Schon während des ersten Wahlgangs', 'ertönt aus einem Koffer plötzlich', 'die Stimme der Holocaust-Überlebenden Margot Friedländer.', 'Abgeordnete von Linken und Grünen', 'haben die Aufnahme offenbar mitgebracht,', 'ein Saaldiener trägt den Koffer hinaus.',
  'Siegmund bekommt 41 Stimmen,', 'es fehlt genau eine.', 'Im zweiten Wahlgang sind es 44.', 'Seine AfD hat nur 39 Sitze,', 'mindestens fünf Stimmen kamen also aus anderen Fraktionen.', 'Die Wahl ist geheim.',
  'Dann soll er den Amtseid ablegen,', 'und der Feueralarm schrillt.', 'Der Landtagspräsident macht trotzdem weiter,', 'viele Abgeordnete verlassen den Saal.', 'Offiziell heißt es: Fehlalarm.',
  'Was ihn ausgelöst hat, will der Landtag jetzt', 'mit dem Landeskriminalamt auswerten.', 'Das Video dazu findet ihr in meiner Bio.', 'Was glaubst du?', 'A, ein technischer Fehler, oder B, Absicht?'];
  const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']')); let i = 0;
  const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); return out;})();
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';
// majority bar: 83 seats as pills, line after the 42nd
function drawBar(v, s, alpha) {const g = barG; g.clearRect(0, 0, 1080, 170); if (alpha <= 0) return; g.save(); g.globalAlpha = alpha;
  g.fillStyle = 'rgba(244,242,238,0.9)'; g.beginPath(); g.roundRect(52, 4, 976, 160, 26); g.fill();
  const X = i => 80 + i * 11.08, n = s < 29.3 ? c1(s) : s < 29.75 ? 41 : c2(s), drain = s >= 29.3 && s < 29.75 ? 1 - seg(s, 29.3, 29.65) : 1;
  for (let i = 0; i < 83; i++) {g.fillStyle = '#d6d0c5'; g.beginPath(); g.roundRect(X(i), 52, 7.4, 40, 3.7); g.fill();
    if (i < n) {g.fillStyle = `rgba(47,63,110,${drain})`; g.beginPath(); g.roundRect(X(i), 52, 7.4, 40, 3.7); g.fill();}}
  const lx = X(42) - 1.84; g.fillStyle = '#1b1b22'; g.fillRect(lx - 1.5, 34, 3, 74); T2(g, 'Mehrheit: 42', lx + 12, 26, '600 27px Poppins', '#1b1b22', 'left');
  if (s > 27.6 && s < 29.25) {const p = 0.5 + 0.5 * Math.sin((s - 27.6) * 2 * PI * 1.6); g.save(); g.setLineDash([5, 4]); g.lineWidth = 2.5; g.strokeStyle = `rgba(27,27,34,${0.45 + 0.55 * p})`; g.beginPath(); g.roundRect(X(41) - 3.5, 48.5, 14.4, 47, 6); g.stroke(); g.restore();}
  if (v > 32.85) {const a = sm(seg(v, 32.85, 33.25)); g.globalAlpha = alpha * a; g.fillStyle = '#b07a00'; g.fillRect(X(0), 104, X(38) + 7.4 - X(0), 4); g.fillRect(X(0), 100, 3, 10); g.fillRect(X(38) + 4.4, 100, 3, 10);
    T2(g, '39 AfD-Sitze', (X(0) + X(38) + 7.4) / 2, 136, '600 27px Poppins', '#8a5f00');}
  if (v > 34.75) {const a = sm(seg(v, 34.75, 35.15)); g.globalAlpha = alpha * a; g.fillStyle = '#1b1b22'; g.fillRect(X(39), 104, X(43) + 7.4 - X(39), 4); T2(g, '?', (X(39) + X(43) + 7.4) / 2, 136, '700 30px Poppins', '#1b1b22');}
  g.restore();}
// A/B card
const abA = $('abA'), abB = $('abB'), abF = $('abF');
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
const doorOpen = s => Math.max(sm(seg(s, 18.0, 18.5)) * (1 - sm(seg(s, 19.5, 19.9))), sm(seg(s, 27.7, 28.1)) * (1 - sm(seg(s, 29.25, 29.65))), sm(seg(s, 44.0, 44.5)));
const MOVERS = [];   // filled each frame for the collision check: {name, x, y, z, hide}
function setT(v) {const s = storyS(v); MOVERS.length = 0;
  // light and alarm
  const al = seg(s, AL0, AL0 + 0.15) * (1 - seg(s, AL1, AL1 + 0.4)), pulse = 0.5 + 0.5 * Math.cos(2 * PI * 2 * (s - AL0)), ap = al * pulse;
  key.intensity = 3.5 * (1 - 0.55 * al); key.color.copy(KEYC).lerp(KEYA, al); HEMI.intensity = 0.42 * (1 - 0.5 * al); FILL.intensity = 0.8 - 0.6 * al; scene.environmentIntensity = 0.3 - 0.12 * al;
  RL1.intensity = 24 * ap; RL2.intensity = 3.5 * ap; BEACON.color.copy(BOFF).lerp(BON, ap); GLOW.material.opacity = 0.95 * ap; FMM.emissiveIntensity = 0.15 + 0.5 * al;
  redEl.style.opacity = (al * (0.55 + 0.45 * pulse)).toFixed(3);
  // clock (1 minute per 3 s of story time), door, curtains, ballot stack, board
  const mins = 13 * 60 + 50 + s / 3; clockHands[0].rotation.z = -(mins / 720) * 2 * PI; clockHands[1].rotation.z = -(mins / 60) * 2 * PI;
  DOOR.rotation.y = -PI / 2 - 1.5 * doorOpen(s);
  const cl = sm(seg(s, 37.5, 38.0)); for (const c of CURT) {const k = lerp(0.15, 1, cl); c.scale.x = k; c.position.x = -0.1 + 0.1 * k;}
  const sh = lerp(0.004, 0.1, seg(s, 12.5, 30.5)); STACK.scale.y = sh; STACK.position.y = 0.122 + sh / 2;
  if (s < 25.2) drawBoard('1. WAHLGANG', '', 'nötig', '42'); else if (s < 29.3) drawBoard('1. WAHLGANG', String(c1(s)), 'nötig', '42'); else drawBoard('2. WAHLGANG', c2(s) ? String(c2(s)) : '', s > 31.0 ? 'gewählt' : 'nötig', s > 31.0 ? '' : '42');
  // gold wave over the 39 AfD seats
  byTh.slice(0, 39).forEach((st, i) => {const g_ = sm(seg(s, 32.6 + i * 0.03, 32.9 + i * 0.03)) * (1 - sm(seg(s, 38.5, 39.1))); st.mat.color.copy(SEATC).lerp(GOLD, g_); st.mat.emissive.setHex(0xf5a000); st.mat.emissiveIntensity = 0.5 * g_;});
  // members: seated, standing up, walking out
  for (const st of SEATS) {if (!st.rt) continue; const f = st.f, t0 = st.tStand;
    if (s < t0) {const [x, z] = polar(st.r - 0.015, st.th); place(f, x, st.hT, z, st.th + PI); pose(f, 0); f.F.visible = true; st.CH.rotation.y = 0; continue;}
    st.CH.rotation.y = 0.12 * sm(seg(s, t0, t0 + 0.4));
    if (s < t0 + STAND) {const u = sm(seg(s, t0, t0 + 0.3)), m = sm(seg(s, t0 + 0.05, t0 + 0.35)), [xa, za] = polar(st.r - 0.015, st.th), [xb, zb] = polar(RW(st.row), st.th);
      const y0 = st.rt.L[0].yaw0; place(f, lerp(xa, xb, m), st.hT, lerp(za, zb, m), angLerp(st.th + PI, y0, sm(seg(s, t0 + 0.2, t0 + STAND)))); pose(f, u); f.F.visible = true;
      MOVERS.push({name: 'm' + st.row + '_' + st.k, x: f.F.position.x, y: st.hT, z: f.F.position.z}); continue;}
    const q = at(st.rt, s); place(f, q.p.x, q.p.y, q.p.z, q.yaw); pose(f, 1, q.ph, q.amp);
    if (st === CAND) {const up = sm(seg(s, 40.25, 40.6)) * (1 - sm(seg(s, 45.9, 46.3))); const a0 = f.arms[0]; a0.rotation.z = lerp(-0.1, -2.5, up); a0.rotation.x = lerp(a0.rotation.x, 0.25, up);}
    f.F.visible = st === CAND || !hiddenAt(q.p); if (f.F.visible) MOVERS.push({name: (st === CAND ? 'cand' : 'm') + st.row + '_' + st.k, x: q.p.x, y: q.p.y, z: q.p.z});}
  // Präsident: keeps going during the alarm (a gesture with the right hand)
  {const g_ = sm(seg(s, 43.1, 43.5)) * (1 - sm(seg(s, 44.4, 44.8))); PRES[1].arms[0].rotation.x = lerp(-0.45, -1.25, g_) + Math.sin((s - 43.1) * 7) * 0.12 * g_;}
  // voters
  for (const [i, V] of VOT.entries()) {const q = at(V.rt, s); place(V.f, q.p.x, q.p.y, q.p.z, q.yaw); pose(V.f, 1, q.ph, q.amp); MOVERS.push({name: 'voter' + i, x: q.p.x, y: q.p.y, z: q.p.z});
    if (q.wait && q.wait.ballot) {const u = q.u, r = sm(seg(u, 0.05, 0.2)) * (1 - sm(seg(u, 0.38, 0.5))); V.f.arms[1].rotation.x = lerp(0, -1.3, r); V.ballot = u;} else V.ballot = -1;}
  {const V = VOT.find(V => V.ballot >= 0); BALLOT.visible = !!V; if (V) {V.f.F.updateMatrixWorld(true); const h = V.f.hand.getWorldPosition(V3(0, 0, 0)), u = sm(seg(V.ballot, 0.18, 0.36)), tgt = V3(URN.x, 0.31, URN.z);
    BALLOT.position.copy(h).lerp(tgt, u); BALLOT.position.y += Math.sin(PI * u) * 0.03; BALLOT.rotation.set(lerp(0, PI / 2, u), 0, 0); BALLOT.scale.set(1, 1, 1 - 0.7 * seg(V.ballot, 0.33, 0.4)); BALLOT.visible = V.ballot < 0.4;}}
  // Saaldiener and the suitcase
  {const q = at(SD_RT, s), tA = SD_TA; place(SD, q.p.x, q.p.y, q.p.z, q.yaw);
    let yaw = q.yaw; if (s >= tA && s <= tA + SD_W) {const u = s - tA; yaw = angLerp(SD_RT.L[0].yaw1, SD_YAW, sm(seg(u, 0, 0.3))); if (u > 0.85) yaw = angLerp(SD_YAW, SD_RT.L[2].yaw0, sm(seg(u, 0.85, 1.35))); SD.F.rotation.y = yaw;}
    const carry = s > tA + 0.55; pose(SD, 1, q.ph, q.amp, [true, !carry && !(s > tA)]);
    const raise = sm(seg(s, tA + 0.3, tA + 0.55)), lift = sm(seg(s, tA + 0.55, tA + 0.85)), lower = sm(seg(s, tA + 1.35, tA + 1.65));
    if (s > tA) {const a1 = SD.arms[1]; a1.rotation.x = lerp(lerp(0, -1.35, raise), -1.6, lift) * (1 - lower); a1.rotation.z = lerp(0.1, 0.16, lower);}
    SD.F.visible = s > SD_T0 && s < SD_RT.t1 && !hiddenAt(q.p); if (SD.F.visible) MOVERS.push({name: 'saaldiener', x: q.p.x, y: q.p.y, z: q.p.z});
    const att = sm(seg(s, tA + 0.55, tA + 0.75));
    if (att <= 0) {CASE.position.copy(CASE_DESK); CASE.rotation.set(0, CASE_TH + PI, 0); CASE.visible = true;}
    else {SD.F.updateMatrixWorld(true); const h = SD.hand.getWorldPosition(V3(0, 0, 0)); h.y -= 0.06 * SD.F.scale.y; CASE.position.copy(CASE_DESK).lerp(h, att); CASE.rotation.set(0, angLerp(CASE_TH + PI, SD.F.rotation.y, sm(seg(s, tA + 0.6, tA + 1.0))), 0);
      CASE.visible = SD.F.visible || s < tA + 2;}
    // sound waves while the recording plays
    const on = seg(s, 14.6, 14.9) * (1 - seg(s, tA + 0.5, tA + 0.65));
    WAVES.forEach((w, k) => {const ph = ((s - 14.6) * 1.4 + k / 3) % 1; w.visible = on > 0; w.position.copy(CASE.position).add(V3(0, 0.1 + ph * 0.05, 0)); w.scale.setScalar(0.12 + ph * 0.12); w.material.opacity = on * Math.sin(PI * ph) * 0.9;});}
  // magnifying glass in front of the fire alarm button (49.8–53.6)
  {const m = sm(seg(s, 49.8, 50.25)) * (1 - sm(seg(s, 53.2, 53.6))); MAG.visible = m > 0.001; if (MAG.visible) {camAt(v); const dir = cam.position.clone().sub(FM).normalize(); MAG.position.copy(FM).addScaledVector(dir, 0.26 + 0.01 * Math.sin(s * 2.2)); MAG.quaternion.copy(cam.quaternion); MAG.scale.setScalar(back(m) * 1.0);}}
  // camera
  camAt(v);
  if (al > 0) {const b = V3(X0 + 0.13, 0.92, DZ).project(cam), bx = ((b.x + 1) / 2 * 100).toFixed(1), by = ((1 - b.y) / 2 * 100).toFixed(1);
    redEl.style.background = `radial-gradient(ellipse 70% 38% at ${bx}% ${by}%, rgba(224,30,43,.34), rgba(224,30,43,.12) 55%, rgba(224,30,43,0) 100%)`;}
  // overlays
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? (typeof ti[2] === 'function' ? ti[2](v) : ti[2]) : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2](v) + '<small>' + n[3] + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const sb = SUBS.find(q => v >= q[0] && v < q[1]); const st_ = sb ? sb[2] : ''; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? Math.min(1, (v - sb[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0; subEl.style.transform = sb ? `translateY(${(1 - eo(seg(v, sb[0], sb[0] + 0.3))) * 8}px)` : 'none';
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) : 0;
  logoEl.style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);
  drawBar(v, s, Math.max(fadeIn(v, 10.5, 13.0), fadeIn(v, 25.5, 38.55)));
  rwEl.style.opacity = (Math.sin(PI * seg(v, RW0, RW1)) * 1).toFixed(3);
  abEl.style.opacity = fadeIn(v, 56.95, OUT0 + 0.3, 0.3); abEl.style.transform = `translateY(${(1 - eo(seg(v, 56.95, 57.35))) * 24}px)`;
  const hl = (el, t) => {const a = sm(seg(v, t, t + 0.25)); el.style.background = `rgba(47,63,110,${0.12 * a})`; el.style.transform = `scale(${1 + 0.03 * a * (1 - seg(v, t + 0.25, t + 0.6))})`;};
  hl(abA, 57.94); hl(abB, 60.10); abF.style.opacity = sm(seg(v, 57.94, 58.3));
  outro(v);}

// ------------------------------------------------------------------ render contract and checks
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT;
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
// collision check: moving figures against each other, against still seated figures, against fixed objects, and their footing (ground height)
window.CHECK = (step = 0.05) => {const out = {pairs: [], seated: [], objects: [], footing: [], minPair: 9};
  const rect = (x0, x1, z0, z1) => ({x0, x1, z0, z1}), OBJ = [['pult', rect(-0.13, 0.13, -1.055, -0.905)], ['urne', rect(0.82, 1.08, -1.39, -1.21)], ['kabine1-l', rect(1.30, 1.32, -1.52, -1.32)], ['kabine1-r', rect(1.52, 1.54, -1.52, -1.32)], ['kabine1-h', rect(1.30, 1.54, -1.53, -1.51)],
    ['kabine2', rect(1.60, 1.84, -1.53, -1.31)], ['praesidium', rect(-1.0, 1.0, -2.08, -1.48)], ['pflanze1', rect(2.06, 2.24, -2.04, -1.86)], ['pflanze2', rect(1.76, 1.94, 0.88, 1.06)], ['pflanze3', rect(-2.21, -2.03, -2.04, -1.86)],
    ['kamera1', rect(1.86, 2.10, 0.43, 0.67)], ['kamera2', rect(2.04, 2.28, -0.32, -0.08)]];
  for (let v = 0; v <= END_V; v += step) {setT(v); const s = storyS(v), mv = MOVERS.slice();
    for (let i = 0; i < mv.length; i++) for (let j = i + 1; j < mv.length; j++) {const d = Math.hypot(mv[i].x - mv[j].x, mv[i].z - mv[j].z); if (d < out.minPair) out.minPair = d; if (d < 0.124) out.pairs.push([v.toFixed(2), mv[i].name, mv[j].name, d.toFixed(3)]);}
    const still = SEATS.filter(st => !st.rt || s < st.tStand).map(st => {const [x, z] = polar(st.r - 0.015, st.th); return {name: 's' + st.row + '_' + st.k, x, z};});
    for (const m of mv) {for (const q of still) {const d = Math.hypot(m.x - q.x, m.z - q.z); if (d < 0.1) out.seated.push([v.toFixed(2), m.name, q.name, d.toFixed(3)]);}
      for (const [nm, r] of OBJ) {const dx = Math.max(r.x0 - m.x, 0, m.x - r.x1), dz = Math.max(r.z0 - m.z, 0, m.z - r.z1), d = Math.hypot(dx, dz); if (d < 0.062 && !(nm.startsWith('kabine1') && m.name.startsWith('voter') && nm !== 'kabine1-h' && d > 0.02)) out.objects.push([v.toFixed(2), m.name, nm, d.toFixed(3)]);}
      const g_ = gh(m.x, m.z); if (Math.abs(g_ - m.y) > 0.012) out.footing.push([v.toFixed(2), m.name, m.y.toFixed(3), g_.toFixed(3)]);
      if (m.x < X0 + 0.1 + 0.062 && m.x > X0 - 0.062 && !(m.z > DZ - 0.17 + 0.062 && m.z < DZ + 0.17 - 0.062)) out.objects.push([v.toFixed(2), m.name, 'wand', m.x.toFixed(3)]);}}
  const lim = a => ({n: a.length, first: a.slice(0, 12)}); return {minPair: out.minPair.toFixed(3), pairs: lim(out.pairs), seated: lim(out.seated), objects: lim(out.objects), footing: lim(out.footing),
    leavers: LEAVERS.length, firstStand: Math.min(...LEAVERS.filter(s => s !== CAND).map(s => s.tStand)).toFixed(2), lastExit: Math.max(...LEAVERS.filter(s => s !== CAND).map(s => s.tExit)).toFixed(2), saaldienerArrive: SD_TA.toFixed(2)};};
setT(Q.has('t') ? +Q.get('t') : 0); renderer.render(scene, cam); window.ready = true;
