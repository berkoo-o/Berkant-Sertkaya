// Stil 6 „Papier-Scherenschnitt“: ausgeschnittene Papierlagen von vorne, mit weichen Schatten zwischen den Lagen.
// Zweistöckiges Papier-Studio an einem Winterabend im Januar: oben Laufbänder, Ergometer und Rudergerät, unten Empfang,
// Spiegel, Hantelbank, Kurzhanteln, Boxsack und Spinde. Draußen Schnee, Laternen, Tanne und Schneemann.
// Roter Faden: ein echter roter Faden zwischen den Laternen, an dem 24 Wimpel hängen, einer pro Monat; nur der Januar-Wimpel hat einen Haken.
import * as THREE from 'three';
import {overlay} from './ov.js';
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const q = new URLSearchParams(location.search);
const BG = '244,234,216';
document.body.style.background = `rgb(${BG})`;
await overlay('light', BG);
let seed = 9; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
function canvasTex(w, h, draw, rep) {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep);} return t;}
const T = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const fiber = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.5)'; g.fillRect(R() * w, R() * h, 1 + R() * 3, 1);}
  g.strokeStyle = 'rgba(0,0,0,0.04)'; for (let i = 0; i < 120; i++) {g.beginPath(); const x = R() * w, y = R() * h; g.moveTo(x, y); g.lineTo(x + (R() - 0.5) * 30, y + (R() - 0.5) * 30); g.stroke();}}, [3, 3]);
const _pm = {}; const paper = c => _pm[c] || (_pm[c] = new THREE.MeshStandardMaterial({color: c, map: fiber, roughness: 1}));

const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, alpha: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setClearColor(0, 0); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
scene.add(new THREE.HemisphereLight(0xffffff, 0xd8c8b0, 1.45));
const sun = new THREE.DirectionalLight(0xfff3e2, 1.7); sun.position.set(-1.6, 2.6, 5); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 7; sun.shadow.blurSamples = 16; sun.shadow.bias = -0.0003;
Object.assign(sun.shadow.camera, {left: -1.4, right: 1.4, top: 2.1, bottom: -0.6, near: 1, far: 12}); sun.target.position.set(0, 0.8, 0); scene.add(sun, sun.target);
// eine Papierlage aus einer Form (x, y in der Bildebene), z = Tiefe der Lage
function cut(shape, col, z, o = {}) {const g = new THREE.ExtrudeGeometry(shape, {depth: 0.006, bevelEnabled: false, curveSegments: 28}); const m = new THREE.Mesh(g, o.mat || paper(col)); m.position.z = z; m.castShadow = o.cast ?? true; m.receiveShadow = true; scene.add(m); return m;}
const rrect = (x0, y0, x1, y1, r) => {const s = new THREE.Shape(); s.moveTo(x0 + r, y0); s.lineTo(x1 - r, y0); s.quadraticCurveTo(x1, y0, x1, y0 + r); s.lineTo(x1, y1 - r); s.quadraticCurveTo(x1, y1, x1 - r, y1); s.lineTo(x0 + r, y1); s.quadraticCurveTo(x0, y1, x0, y1 - r); s.lineTo(x0, y0 + r); s.quadraticCurveTo(x0, y0, x0 + r, y0); return s;};
const circ = (x, y, r) => {const s = new THREE.Shape(); s.absarc(x, y, r, 0, PI * 2); return s;};
const poly = pts => {const s = new THREE.Shape(); pts.forEach(([x, y], i) => i ? s.lineTo(x, y) : s.moveTo(x, y)); s.closePath(); return s;};
const wave = (x0, x1, yb, yt, amp, f, ph) => {const s = new THREE.Shape(); s.moveTo(x0, yb); for (let i = 0; i <= 40; i++) {const x = x0 + (x1 - x0) * i / 40; s.lineTo(x, yt + Math.sin(x * f + ph) * amp);} s.lineTo(x1, yb); s.closePath(); return s;};
// gerader Streifen von a nach b mit Breite w
const strip = (a, b, w) => {const dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), nx = -dy / L * w / 2, ny = dx / L * w / 2; return poly([[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]]);};

const at = (m, x, y, a = 0) => {m.position.x = x; m.position.y = y; m.rotation.z = a; return m;};
// Textfläche mit Canvas (Kalender, Schilder); Fläche in Weltkoordinaten
function label(x0, y0, x1, y1, z, draw, ppu = 1400) {const w = Math.round((x1 - x0) * ppu), h = Math.round((y1 - y0) * ppu);
  const p = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, y1 - y0), new THREE.MeshStandardMaterial({map: canvasTex(w, h, draw), roughness: 1, transparent: true}));
  p.position.set((x0 + x1) / 2, (y0 + y1) / 2, z); p.receiveShadow = true; scene.add(p); return p;}
// Glied aus Streifen mit runden Gelenken (Figuren)
function limb(pts, w, col, z) {for (let i = 0; i < pts.length - 1; i++) cut(strip(pts[i], pts[i + 1], w), col, z); for (const p of pts) cut(circ(p[0], p[1], w / 2), col, z);}
// Spinnennetz als Fächer: Mittelpunkt, Radius, Winkel von a0 bis a1
function web(cx, cy, r, a0, a1, z, n = 5) {const m = paper(0xffffff);
  for (let i = 0; i <= n; i++) {const a = a0 + i / n * (a1 - a0); cut(strip([cx, cy], [cx + Math.cos(a) * r, cy + Math.sin(a) * r], 0.0028), 0, z, {mat: m, cast: false});}
  for (const f of [0.36, 0.66, 0.92]) for (let i = 0; i < n; i++) {const b0 = a0 + i / n * (a1 - a0), b1 = a0 + (i + 1) / n * (a1 - a0), rr = r * f;
    cut(strip([cx + Math.cos(b0) * rr, cy + Math.sin(b0) * rr], [cx + Math.cos(b1) * rr, cy + Math.sin(b1) * rr], 0.0024), 0, z, {mat: m, cast: false});}}

const NAVY = 0x2f4a6b, CREAM = 0xfbf3e6, MINT = 0x9fe0c6, PINK = 0xf2a7c3, SKY = 0x9cc8f2, YEL = 0xf7dd7c, TEAL = 0x5fb3a8, SKIN = 0xf1c7a5;
const BX = 0.7, IX = 0.67;                       // Außenwand, Innenkante
const GB = 0.16, G0 = 0.22, GF = 0.245;          // Sockel, Bodenplatte EG, Standfläche EG
const M0 = 0.72, M1 = 0.76, UF = 0.785;          // Zwischendecke, Standfläche OG
const RF0 = 1.24, RF1 = 1.30;                    // Dach

// ------------------------------------------------------------------ Himmel, Hügel, Schnee
{const bg = new THREE.Mesh(new THREE.PlaneGeometry(8, 8), paper(0xf4ead8)); bg.position.set(0, 0.8, -0.01); bg.receiveShadow = true; scene.add(bg);}
cut(wave(-1.4, 1.4, -0.6, 1.645, 0.012, 11, 0.5), 0xaec2e3, 0.0, {cast: false});                 // Abendhimmel
cut(wave(-1.4, 1.4, -0.6, 0.6, 0.05, 3.2, 1.2), 0xc4d3ec, 0.004);                                  // ferne Hügel
cut(wave(-1.4, 1.4, -0.6, 0.42, 0.05, 4.5, 0.2), 0x93abd3, 0.007);                                 // nähere Hügel
for (const x of [-1.0, -0.93, -0.84, 0.82, 0.9, 1.0]) {const h = 0.08 + R() * 0.05, y = 0.4 + Math.sin(x * 4.5 + 0.2) * 0.05 - 0.01;
  cut(poly([[x - h * 0.32, y], [x + h * 0.32, y], [x, y + h]]), 0x7f97c0, 0.009);}
cut(circ(0.56, 1.43, 0.042), 0xfff6dc, 0.006);                                                     // Mond
for (let i = 0; i < 70; i++) {const x = -0.9 + R() * 1.8, y = 0.3 + R() * 1.32;
  if (Math.abs(x) < 0.74 && y < 1.33) continue; if (Math.abs(x) < 0.3 && y < 1.47) continue; if (Math.hypot(x - 0.56, y - 1.43) < 0.06) continue;
  cut(circ(x, y, 0.004 + R() * 0.005), 0xffffff, 0.01, {cast: false});}

// ------------------------------------------------------------------ Gebäude: Hülle, Wände, Böden
cut(rrect(-BX, GB, BX, RF1, 0.01), 0x7d9cc4, 0.012);
cut(rrect(-IX, G0, IX, M0, 0.004), 0xf8d4b8, 0.02);              // EG Wand Pfirsich
cut(rrect(-IX, M1, IX, RF0, 0.004), 0xcdebdc, 0.02);             // OG Wand Mint
for (let i = 0; i < 14; i++) cut(rrect(-IX + 0.02 + i * 0.096, G0 + 0.004, -IX + 0.07 + i * 0.096, M0 - 0.004, 0.002), 0xf5cdb0, 0.022, {cast: false});   // Tapetenstreifen EG
cut(rrect(-IX, G0, IX, G0 + 0.03, 0.004), 0x8fb3c9, 0.055);      // Gummiboden EG
cut(rrect(-IX, M1, IX, M1 + 0.03, 0.004), 0xe2b98a, 0.055);      // Holzboden OG
for (let i = 0; i < 9; i++) cut(rrect(-IX + 0.01 + i * 0.15, M1 + 0.012, -IX + 0.13 + i * 0.15, M1 + 0.016, 0.001), 0xd3a674, 0.058, {cast: false});

// ------------------------------------------------------------------ Obergeschoss: Ausdauer
// Fenster mit Abendstadt im Schnee
{const x0 = -0.5, x1 = -0.06, y0 = 0.99, y1 = 1.19;
  cut(rrect(x0, y0, x1, y1, 0.01), 0x5d79a8, 0.03);
  for (const [a, b, h, c] of [[-0.49, -0.42, 0.09, 0x3f5a8a], [-0.43, -0.35, 0.13, 0x46628f], [-0.35, -0.27, 0.07, 0x3f5a8a], [-0.27, -0.19, 0.11, 0x46628f], [-0.2, -0.13, 0.08, 0x3f5a8a], [-0.14, -0.07, 0.12, 0x46628f]]) {
    cut(rrect(a, y0 + 0.01, b, y0 + 0.03 + h, 0.004), c, 0.033);
    cut(rrect(a - 0.003, y0 + 0.026 + h, b + 0.003, y0 + 0.038 + h, 0.005), 0xffffff, 0.036, {cast: false});
    for (let k = 0; k < 4; k++) if (R() < 0.7) {const wx = a + 0.012 + (k % 2) * 0.03, wy = y0 + 0.03 + Math.floor(k / 2) * 0.035; if (wy + 0.02 < y0 + 0.03 + h) cut(rrect(wx, wy, wx + 0.014, wy + 0.018, 0.002), YEL, 0.035, {cast: false});}}
  cut(wave(x0, x1, y0, y0 + 0.022, 0.006, 40, 1), 0xffffff, 0.038, {cast: false});
  for (let i = 0; i < 18; i++) cut(circ(x0 + 0.015 + R() * (x1 - x0 - 0.03), y0 + 0.06 + R() * 0.12, 0.003 + R() * 0.003), 0xffffff, 0.039, {cast: false});
  const fr = paper(CREAM); for (const s of [rrect(x0 - 0.012, y0 - 0.016, x1 + 0.012, y0, 0.003), rrect(x0 - 0.012, y1, x1 + 0.012, y1 + 0.012, 0.003), rrect(x0 - 0.012, y0, x0, y1, 0.002), rrect(x1, y0, x1 + 0.012, y1, 0.002), rrect(-0.286, y0, -0.274, y1, 0.002)]) cut(s, 0, 0.042, {mat: fr});}
// Kalender „Januar“
{const x0 = 0.045, x1 = 0.2, y0 = 1.04, y1 = 1.2;
  cut(rrect(x0, y0, x1, y1, 0.008), 0xfffdf8, 0.03);
  label(x0, y0, x1, y1 - 0.004, 0.037, (g, w, h) => {g.fillStyle = '#e9853b'; g.fillRect(0, 0, w, h * 0.24); T(g, '2027', w / 2, h * 0.125, '800 30px "Inter Tight"', '#fff');
    T(g, 'JANUAR', w / 2, h * 0.37, '800 34px "Inter Tight"', '#2b2b38');
    for (let r = 0; r < 4; r++) for (let c = 0; c < 7; c++) {const x = w * 0.1 + c * w * 0.117, y = h * 0.5 + r * h * 0.115; g.fillStyle = (r === 0 && c === 4) ? '#f2a7c3' : '#e8ddd0'; g.fillRect(x, y, w * 0.085, h * 0.08);}});
  cut(circ((x0 + x1) / 2, y1 - 0.004, 0.008), 0x8a7a6a, 0.04);}
// Uhr
{const x = 0.36, y = 1.13; cut(circ(x, y, 0.043), NAVY, 0.03); cut(circ(x, y, 0.035), 0xfffdf8, 0.034);
  for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2; cut(circ(x + Math.cos(a) * 0.028, y + Math.sin(a) * 0.028, 0.0028), NAVY, 0.037, {cast: false});}
  cut(strip([x, y], [x + 0.012, y + 0.016], 0.005), NAVY, 0.039); cut(strip([x, y], [x - 0.004, y - 0.026], 0.0035), NAVY, 0.041); cut(circ(x, y, 0.004), NAVY, 0.043);}
// Motivationsposter
{const x0 = 0.46, x1 = 0.63, y0 = 1.0, y1 = 1.19;
  cut(rrect(x0, y0, x1, y1, 0.006), YEL, 0.03);
  label(x0, y0, x1, y1, 0.036, (g, w, h) => {T(g, 'DU', w / 2, h * 0.2, '800 40px "Inter Tight"', '#2f4a6b'); T(g, 'SCHAFFST', w / 2, h * 0.41, '800 38px "Inter Tight"', '#2f4a6b'); T(g, 'DAS!', w / 2, h * 0.62, '800 40px "Inter Tight"', '#2f4a6b');
    g.fillStyle = '#2f4a6b'; const cy = h * 0.83; g.fillRect(w * 0.3, cy - 4, w * 0.4, 8); g.fillRect(w * 0.24, cy - 16, 16, 32); g.fillRect(w * 0.7, cy - 16, 16, 32);});}
// Deckenleuchten
for (const x of [-0.3, 0.28]) {cut(strip([x - 0.04, RF0], [x - 0.04, 1.222], 0.003), NAVY, 0.026, {cast: false}); cut(strip([x + 0.04, RF0], [x + 0.04, 1.222], 0.003), NAVY, 0.026, {cast: false}); cut(rrect(x - 0.07, 1.204, x + 0.07, 1.222, 0.008), 0xfffbe8, 0.03, {cast: false});}
// Spinnennetz oben links mit Spinne am Faden
web(-IX, RF0, 0.1, -PI / 2, 0, 0.045);
{const x = -0.612; cut(strip([x, 1.175], [x, 1.13], 0.0018), 0xffffff, 0.047, {cast: false}); cut(circ(x, 1.122, 0.011), 0x3a3a46, 0.05); cut(circ(x, 1.136, 0.007), 0x3a3a46, 0.051);
  for (const s of [-1, 1]) for (const k of [0, 1, 2]) {const y = 1.116 + k * 0.007; cut(strip([x, y], [x + s * 0.02, y - 0.008 + k * 0.004], 0.0025), 0x3a3a46, 0.049, {cast: false});}}
// Laufband (Seitenansicht, Konsole links); s = Maßstab
function treadmill(x, y0, s, z) {const c = paper(NAVY), c2 = paper(TEAL), P = (dx, y) => [x + dx * s, y0 + (y - 0.415) * s];
  cut(poly([P(-0.2, 0.43), P(0.2, 0.43), P(0.21, 0.47), P(-0.19, 0.49)]), 0, z, {mat: c2});
  cut(strip(P(-0.19, 0.487), P(0.21, 0.468), 0.007 * s), 0x3f6f78, z + 0.002, {cast: false});
  cut(rrect(...P(-0.2, 0.415), ...P(0.21, 0.432), 0.006 * s), 0, z + 0.004, {mat: c});
  cut(strip(P(-0.17, 0.47), P(-0.22, 0.75), 0.022 * s), 0, z - 0.008, {mat: c});
  cut(strip(P(-0.26, 0.76), P(-0.15, 0.8), 0.05 * s), 0, z - 0.004, {mat: c});
  cut(strip(P(-0.245, 0.765), P(-0.165, 0.795), 0.022 * s), MINT, z - 0.001, {cast: false});
  cut(strip(P(-0.2, 0.7), P(0.02, 0.7), 0.014 * s), 0, z + 0.006, {mat: c});
  cut(circ(...P(0.205, 0.44), 0.016 * s), 0, z + 0.008, {mat: c}); cut(circ(...P(-0.19, 0.44), 0.016 * s), 0, z + 0.008, {mat: c});
  return P;}
const TS = 0.68, PA = treadmill(-0.46, UF, TS, 0.08), PB = treadmill(-0.12, UF, TS, 0.1);
web(...PA(-0.2, 0.7), 0.06, -PI / 2 + 0.08, -0.1, 0.092, 4);                                     // Netz am leeren Laufband
// Läuferin auf Laufband B (läuft nach links)
{const x = -0.1, f = UF + 0.046, h = 0.32, ln = 0.075 * h * 0 + 0.024, ar = 0.017;
  limb([[x + 0.005, f + 0.47 * h], [x + 0.04, f + 0.24 * h], [x + 0.095, f + 0.33 * h]], ln, NAVY, 0.094);         // hinteres Bein, angewinkelt
  at(cut(rrect(-0.022, -0.012, 0.022, 0.012, 0.006), 0xffffff, 0.095), x + 0.107, f + 0.3 * h, 0.9);
  limb([[x - 0.01, f + 0.76 * h], [x + 0.035, f + 0.62 * h], [x + 0.02, f + 0.53 * h]], ar, SKIN, 0.094);          // hinterer Arm
  cut(strip([x + 0.005, f + 0.47 * h], [x - 0.012, f + 0.78 * h], 0.058), YEL, 0.097);                              // Oberkörper
  cut(rrect(x - 0.025, f + 0.4 * h, x + 0.03, f + 0.5 * h, 0.01), NAVY, 0.0965);                                    // Hose
  limb([[x, f + 0.47 * h], [x - 0.05, f + 0.27 * h], [x - 0.045, f + 0.035]], ln, NAVY, 0.1);                       // vorderes Bein
  cut(rrect(x - 0.08, f + 0.002, x - 0.028, f + 0.03, 0.008), 0xffffff, 0.101);
  limb([[x - 0.012, f + 0.76 * h], [x - 0.045, f + 0.64 * h], [x - 0.085, f + 0.7 * h]], ar, SKIN, 0.103);         // vorderer Arm
  cut(strip([x - 0.02, f + 0.8 * h], [x - 0.02, f + 0.85 * h], 0.016), SKIN, 0.096);
  cut(circ(x - 0.024, f + 0.91 * h, 0.03), SKIN, 0.098);
  cut(poly([[x - 0.05, f + 0.92 * h], [x - 0.04, f + 0.985 * h], [x + 0.01, f + 0.99 * h], [x + 0.012, f + 0.9 * h], [x - 0.005, f + 0.9 * h]]), 0x6b4a3a, 0.099);
  cut(rrect(x + 0.004, f + 0.86 * h, x + 0.045, f + 0.93 * h, 0.012), 0x6b4a3a, 0.0975);                           // Zopf
  cut(circ(x - 0.043, f + 0.915 * h, 0.004), 0x3a3a46, 0.1, {cast: false});}
// Ergometer (Fahrrad, Lenker links)
{const x = 0.16, y0 = UF, z = 0.09, c = paper(NAVY);
  cut(rrect(x - 0.1, y0, x + 0.1, y0 + 0.016, 0.006), 0, z + 0.004, {mat: c});
  cut(circ(x - 0.055, y0 + 0.07, 0.05), SKY, z); cut(circ(x - 0.055, y0 + 0.07, 0.018), NAVY, z + 0.003);
  cut(strip([x + 0.06, y0 + 0.012], [x + 0.035, y0 + 0.175], 0.02), 0, z + 0.004, {mat: c});
  cut(strip([x + 0.06, y0 + 0.02], [x - 0.04, y0 + 0.08], 0.018), 0, z + 0.006, {mat: c});
  cut(strip([x - 0.045, y0 + 0.07], [x - 0.065, y0 + 0.205], 0.018), 0, z + 0.006, {mat: c});
  cut(rrect(x + 0.0, y0 + 0.172, x + 0.075, y0 + 0.19, 0.008), 0x3a3a46, z + 0.008);
  cut(strip([x - 0.07, y0 + 0.2], [x - 0.11, y0 + 0.225], 0.014), 0, z + 0.008, {mat: c});
  web(x + 0.033, y0 + 0.165, 0.065, -PI * 0.92, -PI * 0.62, z + 0.012, 3);}
// Rudergerät (Schwungrad links)
{const x0 = 0.31, x1 = 0.645, y0 = UF, z = 0.085, c = paper(NAVY);
  cut(rrect(x0 + 0.02, y0, x0 + 0.09, y0 + 0.014, 0.005), 0, z + 0.004, {mat: c});
  cut(strip([x0 + 0.09, y0 + 0.055], [x1 - 0.02, y0 + 0.03], 0.016), 0, z, {mat: c});
  cut(rrect(x1 - 0.045, y0, x1, y0 + 0.03, 0.006), 0, z + 0.002, {mat: c});
  cut(circ(x0 + 0.055, y0 + 0.06, 0.05), MINT, z + 0.004); cut(circ(x0 + 0.055, y0 + 0.06, 0.016), NAVY, z + 0.007);
  cut(strip([x0 + 0.07, y0 + 0.1], [x0 + 0.1, y0 + 0.19], 0.012), 0, z - 0.004, {mat: c});
  cut(rrect(x0 + 0.08, y0 + 0.185, x0 + 0.13, y0 + 0.235, 0.006), 0, z - 0.002, {mat: c}); cut(rrect(x0 + 0.087, y0 + 0.193, x0 + 0.123, y0 + 0.227, 0.004), MINT, z, {cast: false});
  cut(strip([x0 + 0.11, y0 + 0.055], [x0 + 0.13, y0 + 0.12], 0.026), TEAL, z + 0.006);
  cut(rrect(x0 + 0.2, y0 + 0.058, x0 + 0.26, y0 + 0.078, 0.008), YEL, z + 0.006);
  cut(strip([x0 + 0.098, y0 + 0.095], [x0 + 0.098, y0 + 0.135], 0.01), 0x3a3a46, z + 0.009);}
// vergessene Trinkflasche
cut(rrect(0.272, UF, 0.294, UF + 0.055, 0.006), SKY, 0.1); cut(rrect(0.276, UF + 0.055, 0.29, UF + 0.066, 0.003), NAVY, 0.102);

// ------------------------------------------------------------------ Erdgeschoss: Empfang und Hanteln
// Tür zur Umkleide mit Bullauge
cut(rrect(-0.662, GF - 0.01, -0.538, 0.61, 0.006), CREAM, 0.03); cut(rrect(-0.652, GF - 0.01, -0.548, 0.6, 0.004), 0x7cc4a4, 0.034);
cut(circ(-0.6, 0.51, 0.027), CREAM, 0.037); cut(circ(-0.6, 0.51, 0.02), 0xcfe6f0, 0.04); cut(rrect(-0.566, 0.4, -0.557, 0.44, 0.003), NAVY, 0.038);
// Tafel „Mitglieder / heute da“
{const x0 = -0.52, x1 = -0.31, y0 = 0.565, y1 = 0.69; cut(rrect(x0, y0, x1, y1, 0.008), NAVY, 0.03);
  label(x0 + 0.008, y0 + 0.008, x1 - 0.008, y1 - 0.008, 0.036, (g, w, h) => {g.fillStyle = '#3c5a7e'; g.fillRect(0, 0, w, h);
    T(g, 'MITGLIEDER', w * 0.07, h * 0.3, '600 24px "Inter Tight"', '#cfe6f0', 'left'); T(g, '1.300', w * 0.93, h * 0.3, '800 30px "Inter Tight"', '#fff', 'right');
    T(g, 'HEUTE DA', w * 0.07, h * 0.72, '600 24px "Inter Tight"', '#cfe6f0', 'left'); T(g, '1', w * 0.93, h * 0.72, '800 30px "Inter Tight"', '#f7dd7c', 'right');});}
// gelangweilte Mitarbeiterin hinter dem Tresen, Kopf auf die Hand gestützt
{const x = -0.4, y = 0.49;
  cut(rrect(x - 0.045, 0.39, x + 0.045, 0.468, 0.02), TEAL, 0.06);
  cut(strip([x - 0.008, 0.46], [x - 0.008, 0.48], 0.018), SKIN, 0.058);
  cut(circ(x - 0.004, y, 0.033), SKIN, 0.064);
  cut(poly([[x - 0.04, y + 0.004], [x - 0.03, y + 0.03], [x + 0.005, y + 0.037], [x + 0.03, y + 0.02], [x + 0.03, y + 0.008], [x - 0.004, y + 0.018], [x - 0.028, y - 0.004]]), 0x3a2e2a, 0.066);
  for (const s of [-1, 1]) cut(strip([x - 0.004 + s * 0.012 - 0.006, y - 0.004], [x - 0.004 + s * 0.012 + 0.006, y - 0.006], 0.003), 0x3a2e2a, 0.068, {cast: false});
  limb([[x + 0.03, 0.452], [x + 0.026, 0.474]], 0.016, TEAL, 0.07); cut(circ(x + 0.022, 0.474, 0.012), SKIN, 0.071);
  label(x + 0.04, 0.505, x + 0.085, 0.55, 0.07, (g, w, h) => {T(g, 'z', w * 0.3, h * 0.72, '700 22px Poppins', '#5b7da6'); T(g, 'Z', w * 0.68, h * 0.32, '700 30px Poppins', '#5b7da6');});}
// Tresen mit Klingel und Münzstapel (die Monatsbeiträge)
{const x0 = -0.52, x1 = -0.2; cut(rrect(x0, GF, x1, 0.445, 0.008), YEL, 0.1); cut(rrect(x0 - 0.012, 0.44, x1 + 0.012, 0.456, 0.005), 0xe9b872, 0.104);
  label(x0 + 0.01, 0.3, x1 - 0.01, 0.4, 0.107, (g, w, h) => {T(g, 'WILLKOMMEN', w / 2, h * 0.5, '800 44px "Inter Tight"', '#2f4a6b');});
  cut(rrect(x0, GF, x1, GF + 0.03, 0.004), 0xe9c25f, 0.106, {cast: false});
  cut(poly([...Array(13)].map((_, i) => [-0.485 + Math.cos(i / 12 * PI) * 0.018, 0.458 + Math.sin(i / 12 * PI) * 0.018])), 0xe2b24a, 0.11); cut(circ(-0.485, 0.479, 0.004), 0xe2b24a, 0.111);
  for (let i = 0; i < 8; i++) {const y = 0.457 + i * 0.019, dx = (R() - 0.5) * 0.006; cut(rrect(-0.29 + dx, y, -0.22 + dx, y + 0.018, 0.007), i % 2 ? 0xf2c24e : 0xe6b23e, 0.11 + i * 0.0006);}}
// Spiegel
cut(rrect(-0.15, 0.355, 0.135, 0.67, 0.01), CREAM, 0.03); cut(rrect(-0.14, 0.365, 0.125, 0.66, 0.006), 0xcfe6f0, 0.034);
cut(strip([-0.1, 0.42], [-0.02, 0.6], 0.03), 0xe6f3f8, 0.036, {cast: false}); cut(strip([-0.03, 0.4], [0.03, 0.53], 0.014), 0xe6f3f8, 0.036, {cast: false});
// Hantelbank mit Langhantel (Scheibe von der Seite)
{const c = paper(NAVY); cut(rrect(-0.14, 0.31, 0.055, 0.33, 0.008), 0x3a3a46, 0.08);
  cut(strip([-0.12, GF], [-0.115, 0.31], 0.014), 0, 0.076, {mat: c}); cut(strip([0.035, GF], [0.03, 0.31], 0.014), 0, 0.076, {mat: c});
  cut(rrect(-0.15, GF, 0.06, GF + 0.012, 0.004), 0, 0.078, {mat: c});
  cut(strip([0.075, GF], [0.075, 0.47], 0.014), 0, 0.074, {mat: c}); cut(rrect(0.05, GF, 0.1, GF + 0.012, 0.004), 0, 0.075, {mat: c});
  cut(circ(0.075, 0.45, 0.058), NAVY, 0.084); cut(circ(0.075, 0.45, 0.044), 0x5b7da6, 0.087); cut(circ(0.075, 0.45, 0.036), NAVY, 0.09); cut(circ(0.075, 0.45, 0.012), CREAM, 0.093);}
// Kurzhantelregal und Kettlebells
{const c = paper(NAVY); cut(strip([0.188, GF], [0.188, 0.47], 0.012), 0, 0.07, {mat: c}); cut(strip([0.372, GF], [0.372, 0.47], 0.012), 0, 0.07, {mat: c});
  for (const y of [0.33, 0.43]) cut(rrect(0.18, y, 0.38, y + 0.012, 0.004), 0, 0.074, {mat: c});
  const db = (x, y, col) => {cut(strip([x - 0.03, y + 0.02], [x + 0.03, y + 0.02], 0.008), 0x8a8a96, 0.078, {cast: false}); for (const s of [-1, 1]) cut(rrect(x + s * 0.03 - 0.011, y, x + s * 0.03 + 0.011, y + 0.04, 0.005), col, 0.08);};
  db(0.235, 0.342, PINK); db(0.325, 0.342, SKY); db(0.235, 0.442, YEL); db(0.325, 0.442, MINT);
  for (const [x, col] of [[0.24, TEAL], [0.32, PINK]]) {const s = circ(x, GF + 0.052, 0.02); s.holes.push(new THREE.Path().absarc(x, GF + 0.052, 0.011, 0, PI * 2, true)); cut(s, col, 0.082); cut(circ(x, GF + 0.026, 0.026), col, 0.084);}}
// Boxsack
cut(strip([0.475, M0], [0.475, 0.63], 0.006), 0x8a8a96, 0.05); cut(rrect(0.437, 0.37, 0.513, 0.635, 0.03), NAVY, 0.07);
for (const y of [0.395, 0.6]) cut(rrect(0.437, y, 0.513, y + 0.014, 0.002), YEL, 0.073, {cast: false});
// Spinde mit Pflanze
{cut(rrect(0.55, GF - 0.01, 0.665, 0.62, 0.006), 0xa9c7e0, 0.04);
  for (const x of [0.556, 0.611]) {cut(rrect(x, GF, x + 0.049, 0.612, 0.004), 0xb9d4ea, 0.044);
    for (let k = 0; k < 3; k++) cut(rrect(x + 0.012, 0.56 - k * 0.012, x + 0.037, 0.565 - k * 0.012, 0.002), 0x7d9cc4, 0.047, {cast: false});
    cut(rrect(x + 0.038, 0.43, x + 0.044, 0.47, 0.002), NAVY, 0.047);}
  cut(rrect(0.582, 0.62, 0.635, 0.66, 0.008), 0xe9853b, 0.05);
  for (const [a, l] of [[-0.9, 0.06], [-0.3, 0.05], [0.4, 0.055], [1.0, 0.05]]) {const lf = new THREE.Shape(); lf.moveTo(0, 0); lf.quadraticCurveTo(0.018, l * 0.5, 0, l); lf.quadraticCurveTo(-0.018, l * 0.5, 0, 0); at(cut(lf, 0x5f9e6a, 0.048), 0.608, 0.655, a);}}

// ------------------------------------------------------------------ Vorderkante: Wände, Decken, Dach mit Schnee, Schild
{const fm = paper(0x7d9cc4), dk = paper(0x5b7da6);
  cut(rrect(-BX, GB, -IX, RF1, 0.004), 0, 0.13, {mat: fm}); cut(rrect(IX, GB, BX, RF1, 0.004), 0, 0.13, {mat: fm});
  cut(rrect(-BX, M0, BX, M1, 0.004), 0, 0.13, {mat: fm});
  cut(rrect(-0.73, RF0, 0.73, RF1, 0.01), 0, 0.132, {mat: dk}); cut(rrect(-0.73, GB - 0.01, 0.73, G0, 0.01), 0, 0.132, {mat: dk});
  cut(wave(-0.735, 0.735, RF1 - 0.006, RF1 + 0.014, 0.005, 33, 0), 0xffffff, 0.138);
}
{const c = paper(NAVY); for (const x of [-0.18, 0.18]) cut(strip([x, RF1], [x, 1.345], 0.014), 0, 0.124, {mat: c});
  cut(rrect(-0.285, 1.33, 0.285, 1.448, 0.016), YEL, 0.128); cut(rrect(-0.272, 1.341, 0.272, 1.437, 0.012), 0xfff6e8, 0.131);
  label(-0.27, 1.343, 0.27, 1.435, 0.139, (g, w, h) => {T(g, 'FITNESS', w / 2, h * 0.54, '800 92px "Inter Tight"', '#2f4a6b');});
  cut(wave(-0.285, 0.285, 1.44, 1.452, 0.004, 40, 2), 0xffffff, 0.14, {cast: false});}

// ------------------------------------------------------------------ Draußen vorne: Laternen, Schnee, Tanne, Schneemann
for (const x of [-0.79, 0.79]) {const c = paper(NAVY);
  cut(circ(x, 1.56, 0.058), 0xfff0c0, 0.156, {cast: false});
  cut(strip([x, 0.05], [x, 1.53], 0.02), 0, 0.165, {mat: c, cast: false});
  cut(rrect(x - 0.034, 1.524, x + 0.034, 1.538, 0.004), 0, 0.172, {mat: c, cast: false});
  cut(rrect(x - 0.026, 1.535, x + 0.026, 1.588, 0.006), 0xffe08a, 0.166, {cast: false});
  cut(poly([[x - 0.04, 1.584], [x + 0.04, 1.584], [x + 0.02, 1.61], [x - 0.02, 1.61]]), 0, 0.174, {mat: c, cast: false});
  cut(wave(x - 0.04, x + 0.04, 1.606, 1.616, 0.003, 60, 0), 0xffffff, 0.181, {cast: false});}
cut(wave(-1.4, 1.4, -0.7, 0.175, 0.012, 7, 0.3), 0xf6f8fa, 0.15);
cut(wave(-1.4, 1.4, -0.7, 0.1, 0.02, 5, 1.7), 0xffffff, 0.19);
for (let i = 0; i < 10; i++) {const x = -0.62 + i * 0.13; cut(rrect(x, 0.05 + (i % 2) * 0.03, x + 0.03, 0.062 + (i % 2) * 0.03, 0.006), 0xdfe7ef, 0.197, {cast: false});}   // Fußspuren
// Tanne links
{const x = -0.765; cut(rrect(x - 0.012, 0.08, x + 0.012, 0.15, 0.003), 0x8a5a3c, 0.2);
  [[0.13, 0.36, 0.055], [0.2, 0.42, 0.046], [0.27, 0.48, 0.036]].forEach(([b, t, w], i) => {cut(poly([[x - w, b], [x + w, b], [x, t]]), i % 2 ? 0x5f9e6a : 0x4f8a5e, 0.202 + i * 0.003);
    cut(poly([[x - w * 0.55, b + (t - b) * 0.45], [x, t], [x + w * 0.55, b + (t - b) * 0.45], [x, b + (t - b) * 0.55]]), 0xffffff, 0.2035 + i * 0.003, {cast: false});});}
// Schneemann rechts
{const x = 0.775; cut(circ(x, 0.15, 0.055), 0xffffff, 0.2); cut(circ(x, 0.24, 0.04), 0xffffff, 0.203); cut(circ(x, 0.31, 0.03), 0xffffff, 0.206);
  cut(poly([[x - 0.003, 0.31], [x - 0.04, 0.302], [x - 0.003, 0.298]]), 0xe9853b, 0.209);
  for (const s of [-1, 1]) cut(circ(x + s * 0.01 - 0.004, 0.318, 0.004), 0x3a3a46, 0.209, {cast: false});
  for (const y of [0.25, 0.225]) cut(circ(x, y, 0.005), 0x3a3a46, 0.206, {cast: false});
  cut(rrect(x - 0.028, 0.328, x + 0.028, 0.338, 0.003), NAVY, 0.209); cut(rrect(x - 0.019, 0.336, x + 0.019, 0.37, 0.004), NAVY, 0.21);
  cut(rrect(x - 0.034, 0.27, x + 0.034, 0.284, 0.006), PINK, 0.208); cut(rrect(x + 0.012, 0.22, x + 0.026, 0.28, 0.005), PINK, 0.2085);
  cut(strip([x + 0.035, 0.25], [x + 0.075, 0.29], 0.006), 0x8a5a3c, 0.2); cut(strip([x - 0.035, 0.25], [x - 0.062, 0.29], 0.006), 0x8a5a3c, 0.2);}
// Schneeflocken vorne (nur außerhalb des Hauses)
for (let i = 0; i < 26; i++) {const x = -0.88 + R() * 1.76, y = 0.4 + R() * 1.2; if (Math.abs(x) < 0.76 && y < 1.47) continue; if (Math.abs(x) < 0.3) continue; cut(circ(x, y, 0.005 + R() * 0.004), 0xffffff, 0.22, {cast: false});}

// ------------------------------------------------------------------ Roter Faden mit 24 Wimpeln zwischen den Laternen
{const xa = -0.79, xb = 0.79, ya = 1.598, sag = 0.07; const P = u => [xa + (xb - xa) * u, ya - sag * 4 * u * (1 - u)];
  const pts = []; for (let i = 0; i <= 60; i++) {const [x, y] = P(i / 60); pts.push(new THREE.Vector3(x, y, 0.24));}
  const thread = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, 0.004, 8), new THREE.MeshStandardMaterial({color: RED, roughness: 0.7}));
  scene.add(thread);
  const cols = [YEL, MINT, PINK, SKY];
  const check = canvasTex(128, 160, (g) => {g.strokeStyle = '#2f5fd0'; g.lineWidth = 14; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(30, 60); g.lineTo(56, 88); g.lineTo(100, 34); g.stroke();});
  for (let i = 0; i < 24; i++) {const u = (i + 0.5) / 24, [x, y] = P(u), [x2, y2] = P(u + 0.01), a = Math.atan2(y2 - y, x2 - x);
    at(cut(poly([[-0.021, 0], [0.021, 0], [0, -0.052]]), cols[i % 4], 0.236, {cast: false}), x, y, a);
    if (i === 0) {const p = new THREE.Mesh(new THREE.PlaneGeometry(0.034, 0.042), new THREE.MeshStandardMaterial({map: check, transparent: true, roughness: 1})); p.position.set(x, y - 0.019, 0.2435); p.rotation.z = a; scene.add(p);}}}

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 20), W / H, 0.1, 50);
cam.position.set(+(q.get('cx') || 0), +(q.get('cy') || 0.9), +(q.get('cz') || 9.5)); cam.lookAt(+(q.get('cx') || 0), +(q.get('cy') || 0.9), 0);
renderer.render(scene, cam); window.ready = true;
