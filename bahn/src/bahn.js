// „Warum ist die Bahn so oft zu spät?“ (17.12.2026): ein langes Papierpanorama mit fünf Stationen, die Kamera fährt seitlich mit dem Papier-ICE mit.
// A Bahnhof (5 Minuten zu spät = pünktlich, Ausfälle zählen nicht, 55 %) · B Weichenstörung (80 % Netz) · C Stellwerk mit Hebeln und Formsignal
// D Baustelle (28.000) · E drei Züge in drei Ebenen vor Rot, Verspätung steckt an, Sonne „2029“, Frage.
// Zeiten: v = Stimm-Zeit (voice/words.json); ohne Stimme gelten die geplanten Zeiten in DEF.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const W = 1080, H = 1920, PI = Math.PI;
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15;
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));
let WORDS = null; try {const r = await fetch('bahn/voice/words.json'); if (r.ok) WORDS = (await r.json()).words;} catch (e) {}

// ------------------------------------------------------------------ easing
const clamp = u => Math.max(0, Math.min(1, u)), seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), smr = u => u * u * u * (u * (u * 6 - 15) + 10), eo = u => 1 - Math.pow(1 - u, 3), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
// a hanging thing that drops in and swings out (damped), returns [drop 0..1, swing angle]
const swing = (v, t0, amp = 0.09) => {const u = v - t0; if (u < 0) return [0, 0]; return [eo(seg(u, 0, 0.55)), amp * Math.exp(-u * 2.6) * Math.sin(u * 9) * seg(u, 0.3, 0.55)];};
const flip = (v, t0) => {const u = v - t0; if (u < 0) return -PI / 2; return -PI / 2 * (1 - back(seg(u, 0, 0.42))) + 0.05 * Math.exp(-u * 3) * Math.sin(u * 11) * seg(u, 0.3, 0.45);};

// ------------------------------------------------------------------ timeline (voice time)
const DEF = {fuenf: 0.75, punkt1: 3.3, sechs: 7.0, ausfall: 9.6, novem: 13.0, f55: 16.4, woran: 18.1, netz: 21.0, achtzig: 22.6, kritik: 25.1, hoch: 27.3, stellw: 30.2, hebeln: 34.0, draht: 34.6,
  bau: 37.6, fern: 40.0, regio: 40.9, gueter: 41.9, verspaeteter: 44.3, naechsten: 45.3, besser: 46.9, y2029: 49.5, frage: 51.0, end: 55.0};
const TM = {...DEF};
if (WORDS) {const W_ = WORDS.filter(w => !/^\[.*\]$/.test(w.text)), norm = s => s.toLowerCase().replace(/[^a-zäöüß0-9]/g, '');
  const at = (word, n = 0, end = false) => {let k = -1; for (const w of W_) if (norm(w.text).startsWith(word) && ++k === n) return end ? w.end : w.start; console.error('word not found', word, n); return null;};
  Object.assign(TM, {fuenf: at('fünf'), punkt1: at('pünktlich'), sechs: at('sechs'), ausfall: at('ausfallen'), novem: at('november'), f55: at('fünfundfünfzig'), woran: at('woran'), netz: at('netz', 0, true),
    achtzig: at('achtzig'), kritik: at('kritiker'), hoch: at('hoch', 0, true), stellw: at('stellwerke'), hebeln: at('hebeln'), draht: at('drahtseilen', 0, true), bau: at('achtundzwanzigtausend'),
    fern: at('fernzüge'), regio: at('regionalzüge'), gueter: at('güterzüge'), verspaeteter: at('verspäteter'), naechsten: at('nächsten'), besser: at('spürbar'), y2029: at('zweitausendneunundzwanzig'),
    frage: at('was'), end: W_[W_.length - 1].end});}
const OUT0 = TM.end + 0.45, END_V = OUT0 + 3.0;

// ------------------------------------------------------------------ renderer, scene, camera, light
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
const cam = new THREE.PerspectiveCamera(24, W / H, 0.1, 100);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData.c = c; return t;};
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
scene.background = tex(270, 480, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#8cc4dc'); gr.addColorStop(0.42, '#c3e1e6'); gr.addColorStop(0.7, '#f1e8d4'); gr.addColorStop(1, '#f1e8d4'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  const r = rng(5); for (let i = 0; i < 2500; i++) {g.fillStyle = `rgba(255,255,255,${0.05 + r() * 0.08})`; g.fillRect(r() * w, r() * h, 0.7, 0.7);}});
scene.add(new THREE.HemisphereLight(0xffffff, 0xd7cbb3, 0.62));
const key = new THREE.DirectionalLight(0xfff3e0, 1.75); key.position.set(-2.2, 4.6, 9); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.01; key.shadow.intensity = 0.6;
Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 30}); scene.add(key, key.target);

// ------------------------------------------------------------------ paper helpers
const grain = (col, seed) => tex(256, 256, (g, w, h) => {g.fillStyle = col; g.fillRect(0, 0, w, h); const r = rng(seed);
  for (let i = 0; i < 2200; i++) {g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '70,50,30'},${0.035 + r() * 0.05})`; const s = 0.8 + r() * 1.6; g.fillRect(r() * w, r() * h, s, s);}});
const pm = {}; const paper = (col, seed = 1) => {const k = col + '|' + seed; if (!pm[k]) {const t = grain(col, seed); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1.5, 1.5); pm[k] = new THREE.MeshStandardMaterial({map: t, roughness: 0.95});} return pm[k];};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const ext = (sh, d = 0.035) => new THREE.ExtrudeGeometry(sh, {depth: d, bevelEnabled: false, curveSegments: 12});
const shp = pts => {const sh = new THREE.Shape(); sh.moveTo(pts[0][0], pts[0][1]); for (const [x, y] of pts.slice(1)) sh.lineTo(x, y); sh.closePath(); return sh;};
const rect = (x0, y0, x1, y1) => shp([[x0, y0], [x1, y0], [x1, y1], [x0, y1]]);
const circ = r => {const s = new THREE.Shape(); s.absarc(0, 0, r, 0, PI * 2, false); return s;};
const rrect = (w, h, r) => {const s = new THREE.Shape(), x = -w / 2, y = -h / 2; s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;};
const cut = (par, sh, col, seed, x, y, z, d = 0.03) => add(par, ext(sh, d), paper(col, seed), x, y, z);
// a flat card with a canvas picture on its front (the picture can be redrawn)
const card = (par, w, h, t, x, y, z, d = 0.012) => {const G = grp(par, x, y, z); add(G, ext(rrect(w, h, Math.min(w, h) * 0.08), d), paper('#fbf8f0', 90), 0, 0, 0);
  const m = new THREE.MeshStandardMaterial({map: t, roughness: 0.9, transparent: true}); const p = add(G, new THREE.PlaneGeometry(w, h), m, 0, 0, d + 0.0015); p.castShadow = false; return G;};
const thread = (par, x, y0, len = 6) => add(par, new THREE.CylinderGeometry(0.0035, 0.0035, len, 4), new THREE.MeshStandardMaterial({color: 0x8a8578, roughness: 0.9}), x, y0 + len / 2, 0.0);
const S = grp(scene);
const X0 = -6.5, X1 = 22.5;
const layer = (z, col, seed, f, bottom = -1.5, a = X0, b = X1) => {const sh = new THREE.Shape(); sh.moveTo(a, bottom); for (let x = a; x <= b + 1e-6; x += 0.05) sh.lineTo(x, f(x)); sh.lineTo(b, bottom); sh.closePath(); return add(S, ext(sh), paper(col, seed), 0, 0, z);};

// ------------------------------------------------------------------ stations
const CX = [0.32, 4.32, 8.32, 12.32, 16.32], NOSE = CX.map(c => c + 0.3), TY = 1.98;
const smooth = (a, b, x) => sm(clamp((x - a) / (b - a)));
const inE = x => smooth(13.2, 14.0, x) * (1 - smooth(19.2, 20.0, x));
const fM = x => 4.0 + 0.5 * Math.max(0, 1 - Math.abs(x + 0.9) / 1.3) + 0.38 * Math.max(0, 1 - Math.abs(x - 1.3) / 1.0) + 0.55 * Math.max(0, 1 - Math.abs(x - 5.2) / 1.6) + 0.4 * Math.max(0, 1 - Math.abs(x - 9.4) / 1.2)
  + 0.5 * Math.max(0, 1 - Math.abs(x - 13.0) / 1.5) + 0.45 * Math.max(0, 1 - Math.abs(x - 15.6) / 1.0) + 0.5 * Math.max(0, 1 - Math.abs(x - 18.4) / 1.1) + 0.12 * Math.sin(x * 2.1);
const f3 = x => 3.55 + 0.22 * Math.sin(x * 1.1 + 0.6) + 0.07 * Math.sin(x * 3.3);
const f2raw = x => 3.1 + 0.25 * Math.sin(x * 0.9 + 2.2) + 0.06 * Math.sin(x * 4.1), f2 = x => {const y = f2raw(x); return y - inE(x) * Math.max(0, y - 3.18);};
const f1raw = x => 2.62 + 0.14 * Math.sin(x * 1.4 + 1.0) + 0.05 * Math.sin(x * 5.0), f1 = x => {const y = f1raw(x); return y - inE(x) * Math.max(0, y - 2.58);};
// mountains with snow caps
layer(-3.4, '#8fa9c2', 11, fM);
{const xs = []; for (let x = X0; x <= X1; x += 0.02) xs.push(x); let run = [];
  const flush = () => {if (run.length > 3) {const sh = new THREE.Shape(); sh.moveTo(run[0], 4.32); for (const x of run) sh.lineTo(x, fM(x)); sh.lineTo(run[run.length - 1], 4.32);
    for (let k = 8; k >= 0; k--) {const x = run[0] + (run[run.length - 1] - run[0]) * k / 8; sh.lineTo(x, 4.32 - 0.045 * (k % 2));} sh.closePath(); add(S, ext(sh), paper('#f7f6f1', 12), 0, 0, -3.35);} run = [];};
  for (const x of xs) {if (fM(x) > 4.34) run.push(x); else flush();} flush();}
// the 2029 sun rises behind the mountains at E (it is the only sun in the panorama)
const SUN = grp(S, 17.95, 3.3, -3.6);
{cut(SUN, circ(0.4), '#f3c75a', 2, 0, 0, 0); cut(SUN, circ(0.31), '#f7d97f', 3, 0, 0, 0.032);
  const t = tex(256, 256, (g, w, h) => T2(g, '2029', w / 2, h / 2 + 4, '800 74px "Inter Tight"', '#8a5a12')); const p = add(SUN, new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9}), 0, 0, 0.064); p.castShadow = false;}
// clouds on threads (they sway a little), birds
const CLOUDS = [];
const cloud = (x, y, z, s, th = true) => {const C = grp(S, x, y, z); C.scale.setScalar(s); const sh = new THREE.Shape(); sh.moveTo(-0.62, 0); sh.lineTo(0.62, 0); sh.absarc(0.38, 0.17, 0.24, -PI / 2.6, PI * 0.85, false); sh.absarc(0.0, 0.28, 0.32, 0.15, PI * 0.95, false); sh.absarc(-0.42, 0.15, 0.22, 0.35, PI * 1.45, false); sh.closePath();
  add(C, ext(sh, 0.03), paper('#fbfaf5', 40), 0, 0, 0); if (th) add(C, new THREE.CylinderGeometry(0.004, 0.004, 5, 4), new THREE.MeshStandardMaterial({color: 0x8a8578, roughness: 0.9}), 0.0, 2.8, 0.015); CLOUDS.push(C);};
cloud(-1.05, 5.0, -2.0, 0.9); cloud(1.35, 5.6, -2.6, 0.7); cloud(3.0, 3.95, -2.9, 0.55, false); cloud(4.9, 5.3, -2.2, 0.8); cloud(7.6, 5.7, -2.6, 0.75); cloud(9.4, 4.05, -2.9, 0.5, false);
cloud(10.6, 5.15, -2.0, 0.85); cloud(13.3, 5.65, -2.6, 0.7); cloud(15.3, 5.2, -2.2, 0.8); cloud(18.0, 5.7, -2.6, 0.65);
const BIRDS = grp(S, 0, 0, -2.4);
for (const [bx, by] of [[1.75, 4.05], [1.98, 4.18], [1.6, 4.22], [6.9, 4.5], [7.15, 4.62]]) cut(BIRDS, shp([[-0.07, 0.02], [0, -0.015], [0.07, 0.02], [0.07, 0.005], [0, -0.03], [-0.07, 0.005]]), '#4b5560', 4, bx, by, 0, 0.01);
// hills, villages, trees
layer(-2.6, '#b2d4ab', 13, f3); layer(-1.9, '#8cc58e', 14, f2); layer(-1.2, '#6bb27c', 15, f1);
const V = grp(S, 0, 0, -1.85);
const house = (x, w, h, wall, roof) => {const y = f2(x) - 0.03; cut(V, rect(-w / 2, 0, w / 2, h), wall, 21, x, y, 0, 0.02);
  cut(V, shp([[-w / 2 - 0.03, h], [w / 2 + 0.03, h], [0, h + w * 0.55]]), roof, 22, x, y, 0.005, 0.02); cut(V, rect(-0.02, 0, 0.02, 0.05), '#4a4f58', 23, x, y + h * 0.45, 0.022, 0.005);};
const church = x => {const y = f2(x) - 0.03; cut(V, rect(-0.05, 0, 0.05, 0.3), '#efe1c6', 24, x, y, 0, 0.02); cut(V, shp([[-0.06, 0.3], [0.06, 0.3], [0, 0.48]]), '#6c7a8c', 25, x, y, 0.005, 0.02);};
house(-1.2, 0.18, 0.13, '#f3ead8', '#c97c5d'); house(-0.95, 0.15, 0.11, '#efe1c6', '#8c6a5a'); church(-0.72); house(1.1, 0.17, 0.12, '#f3ead8', '#c97c5d');
house(3.5, 0.16, 0.12, '#efe1c6', '#c97c5d'); house(3.75, 0.18, 0.13, '#f3ead8', '#8c6a5a'); house(6.0, 0.17, 0.12, '#f3ead8', '#c97c5d'); church(10.3); house(10.55, 0.16, 0.12, '#efe1c6', '#c97c5d'); house(10.0, 0.17, 0.12, '#f3ead8', '#8c6a5a');
const pine = (x, s, col, seed, z = -1.15) => {const T = grp(S, x, f1(x) - 0.03, z); T.scale.setScalar(s); cut(T, rect(-0.025, 0, 0.025, 0.14), '#8a6a4a', seed, 0, 0, 0, 0.015);
  for (let i = 0; i < 3; i++) {const wd = 0.2 - i * 0.045; cut(T, shp([[-wd, 0], [wd, 0], [0, 0.26]]), col, seed + i, 0, 0.1 + i * 0.12, 0.006 * i, 0.015);}};
const round = (x, s, col, seed, z = -1.15) => {const T = grp(S, x, f1(x) - 0.03, z); T.scale.setScalar(s); cut(T, rect(-0.02, 0, 0.02, 0.18), '#8a6a4a', seed, 0, 0, 0, 0.015); cut(T, circ(0.16), col, seed + 1, 0, 0.3, 0.01, 0.02);};
for (const [x, s, k] of [[-1.55, 1.1, 0], [-1.3, 0.8, 1], [1.5, 0.9, 2], [1.25, 0.7, 0], [2.7, 1.0, 1], [3.1, 0.8, 0], [5.9, 0.95, 2], [6.25, 0.75, 0], [9.6, 1.0, 0], [9.9, 0.8, 2], [11.3, 0.9, 1], [12.0, 0.7, 0], [13.3, 0.9, 2], [19.2, 1.0, 0], [19.5, 0.8, 2]])
  (k === 2 ? round : pine)(x, s, k === 1 ? '#4f9d6c' : k === 2 ? '#5aa874' : '#3f8f62', 30 + Math.round(x * 7));

// ------------------------------------------------------------------ the main line: embankment, rails, sleepers, catenary
layer(-0.5, '#d8c7a2', 16, x => TY + 0.005 * Math.sin(x * 20));
const railM = paper('#5d5956', 17);
for (const [a, b] of [[X0, 12.68], [14.05, X1]]) add(S, new THREE.BoxGeometry(b - a, 0.045, 0.02), railM, (a + b) / 2, TY + 0.035, -0.44);
for (let x = X0 + 0.1; x < X1; x += 0.2) {const gap = x > 12.7 && x < 14.0; add(S, new THREE.BoxGeometry(0.07, 0.035, 0.015), paper(gap ? '#8c7a66' : '#7a6a58', 18), x, TY + 0.012, gap ? -0.43 : -0.425);}
const WIRE_Y = 2.735, MASTS = [-5.2, -3.25, -1.3, 1.7, 3.6, 5.6, 6.45, 9.35, 11.0, 13.85, 15.05, 17.95, 19.9, 21.8];
add(S, new THREE.BoxGeometry(X1 - X0, 0.008, 0.008), new THREE.MeshStandardMaterial({color: 0x45474a, roughness: 0.6}), (X0 + X1) / 2, WIRE_Y, -0.34).castShadow = true;
for (const x of MASTS) {const M = grp(S, x, 0, -0.62); cut(M, rect(-0.018, 1.9, 0.018, 3.02), '#7d858c', 26, 0, 0, 0, 0.02); cut(M, rect(-0.018, 2.88, 0.2, 2.905), '#7d858c', 26, 0, 0, 0.0, 0.02);
  cut(M, shp([[0.0, 2.80], [0.2, 2.88], [0.2, 2.895], [0.0, 2.815]]), '#7d858c', 26, 0, 0, 0.0, 0.02);}

// ------------------------------------------------------------------ trains (flat paper cut-outs, nose at local x = 0, wheels can turn)
const WHEELS = [];
let TRAIN = null;
const wheel = (par, x, y, z, r, col = '#2b2c2e') => {const G = grp(par, x, y, z); cut(G, circ(r), col, 56, 0, 0, 0, 0.008); cut(G, circ(r * 0.32), '#8b8d90', 57, r * 0.45, 0, 0.0085, 0.003); WHEELS.push({G, r, T: TRAIN}); return G;};
const darker = (c, f = 0.72) => '#' + new THREE.Color(c).multiplyScalar(f).getHexString();
function ice(par, x, y, z, len = 4.2) {const TOP = grp(par, x, y, z), TR = grp(TOP, -0.62, 0, 0), nose = 0.62, bodyH = 0.5, x0 = -len; TRAIN = TOP;
  const body = new THREE.Shape(); body.moveTo(x0, 0.06); body.lineTo(0, 0.06); body.bezierCurveTo(0.35, 0.06, nose, 0.1, nose, 0.17); body.bezierCurveTo(nose - 0.05, 0.32, 0.25, bodyH, 0, bodyH); body.lineTo(x0, bodyH); body.closePath();
  cut(TR, body, '#fbfaf6', 50, 0, 0, 0, 0.04);
  cut(TR, rect(x0, 0.29, -0.05, 0.4), '#2c333c', 51, 0, 0, 0.041, 0.006); cut(TR, shp([[0.08, 0.3], [0.34, 0.3], [0.2, 0.43], [0.05, 0.45]]), '#2c333c', 51, 0, 0, 0.041, 0.006);
  for (let jx = -1.45; jx > x0 + 0.1; jx -= 1.55) cut(TR, rect(jx - 0.02, 0.06, jx + 0.02, bodyH), '#cfccc4', 52, 0, 0, 0.041, 0.004);
  for (let wx = x0 + 0.1; wx < -0.15; wx += 0.22) {if (Math.abs(((wx + 1.45) % 1.55 + 1.55) % 1.55) < 0.08 || Math.abs(((wx + 1.45) % 1.55 + 1.55) % 1.55 - 1.55) < 0.08) continue; cut(TR, rect(wx, 0.3, wx + 0.012, 0.39), '#e9e6de', 53, 0, 0, 0.048, 0.003);}
  cut(TR, shp([[x0, 0.16], [0.45, 0.16], [0.5, 0.19], [x0, 0.19]]), '#E01E2B', 54, 0, 0, 0.041, 0.006);
  for (let dx = -0.55; dx > x0 + 0.2; dx -= 0.72) {cut(TR, shp([[dx - 0.2, -0.02], [dx + 0.2, -0.02], [dx + 0.17, 0.07], [dx - 0.17, 0.07]]), '#46474a', 55, 0, 0, 0.042, 0.01); for (const wx of [-0.1, 0.1]) wheel(TR, dx + wx, 0.0, 0.052, 0.045);}
  cut(TR, shp([[-0.9, bodyH], [-0.55, bodyH + 0.16], [-0.53, bodyH + 0.15], [-0.86, bodyH]]), '#5d5956', 57, 0, 0, 0.02, 0.008); cut(TR, rect(-0.62, bodyH + 0.15, -0.42, bodyH + 0.17), '#5d5956', 57, 0, 0, 0.02, 0.008);
  cut(TR, circ(0.025), '#fff6c8', 58, 0.52, 0.13, 0.042, 0.006); return TOP;}
function regio(par, x, y, z, len = 2.2) {const TOP = grp(par, x, y, z), TR = grp(TOP, -0.2, 0, 0), hgt = 0.52; TRAIN = TOP;
  cut(TR, shp([[-len - 0.2, 0.06], [0.0, 0.06], [0.16, 0.12], [0.2, 0.3], [0.12, hgt], [-len - 0.12, hgt], [-len - 0.2, 0.3], [-len - 0.16, 0.12]]), '#f4f2ec', 60, 0, 0, 0, 0.04);
  cut(TR, shp([[-len, 0.3], [-len - 0.17, 0.3], [-len - 0.12, 0.45], [-len, 0.45]]), '#2c333c', 51, 0, 0, 0.041, 0.006);
  cut(TR, rect(-len, 0.3, -0.06, 0.41), '#2c333c', 51, 0, 0, 0.041, 0.006); cut(TR, shp([[0.0, 0.3], [0.17, 0.3], [0.12, 0.45], [0.0, 0.45]]), '#2c333c', 51, 0, 0, 0.041, 0.006);
  cut(TR, rect(-len - 0.17, 0.14, 0.17, 0.2), '#8aa3bd', 61, 0, 0, 0.041, 0.006);
  for (let dx = -0.55; dx > -len + 0.2; dx -= 1.1) {cut(TR, rect(dx - 0.09, 0.1, dx + 0.09, 0.42), '#d9d5cb', 62, 0, 0, 0.047, 0.003);}
  for (const dx of [-0.35, -len + 0.15]) {cut(TR, shp([[dx - 0.18, -0.02], [dx + 0.18, -0.02], [dx + 0.15, 0.07], [dx - 0.15, 0.07]]), '#46474a', 55, 0, 0, 0.042, 0.01); for (const wx of [-0.09, 0.09]) wheel(TR, dx + wx, 0.0, 0.052, 0.042);}
  cut(TR, circ(0.022), '#fff6c8', 58, 0.15, 0.16, 0.042, 0.006); return TOP;}
function freight(par, x, y, z) {const TOP = grp(par, x, y, z), TR = grp(TOP, -0.06, 0, 0); TRAIN = TOP;
  cut(TR, shp([[-1.0, 0.06], [0.0, 0.06], [0.06, 0.12], [0.06, 0.46], [0.0, 0.5], [-1.0, 0.5]]), '#4b6a8a', 63, 0, 0, 0, 0.04); cut(TR, rect(-0.2, 0.3, -0.02, 0.43), '#2c333c', 51, 0, 0, 0.041, 0.006);
  cut(TR, rect(-0.98, 0.18, -0.02, 0.22), '#f4f2ec', 64, 0, 0, 0.041, 0.005);
  for (const [a, col] of [[-1.05, '#d9a441'], [-1.8, '#4f8f8a']]) {cut(TR, rect(a - 0.71, 0.08, a, 0.13), '#3f4042', 65, 0, 0, 0, 0.035); cut(TR, rect(a - 0.69, 0.13, a - 0.02, 0.47), col, 66, 0, 0, 0.0, 0.035);
    for (let k = 1; k < 5; k++) cut(TR, rect(a - 0.69 + k * 0.134 - 0.004, 0.15, a - 0.69 + k * 0.134 + 0.004, 0.45), darker(col), 67, 0, 0, 0.036, 0.002);
    for (const wx of [-0.58, -0.13]) wheel(TR, a + wx, 0.02, 0.036, 0.04);}
  for (const wx of [-0.8, -0.2]) wheel(TR, wx, 0.02, 0.042, 0.045);
  cut(TR, circ(0.022), '#fff6c8', 58, 0.04, 0.16, 0.042, 0.006); return TOP;}
const ICE = ice(S, NOSE[0], TY + 0.07, -0.32);

// ------------------------------------------------------------------ signals and tags
const SIGNALS = [];
function lightSignal(x, y, z, s = 1) {const G = grp(S, x, y, z); G.scale.setScalar(s); cut(G, rect(-0.018, 0, 0.018, 0.75), '#5d6670', 60, 0, 0, 0, 0.02);
  cut(G, rect(-0.07, 0.62, 0.07, 0.95), '#2a2e33', 61, 0, 0, 0.02, 0.02);
  const red = new THREE.MeshStandardMaterial({color: 0x050505, emissive: 0xff1c2a, emissiveIntensity: 1.6, roughness: 0.4}), grn = new THREE.MeshStandardMaterial({color: 0x050505, emissive: 0x2fe07a, emissiveIntensity: 0, roughness: 0.4});
  const l1 = add(G, new THREE.CylinderGeometry(0.038, 0.038, 0.01, 24), red, 0, 0.86, 0.045); l1.rotation.x = PI / 2; const l2 = add(G, new THREE.CylinderGeometry(0.036, 0.036, 0.01, 24), grn, 0, 0.71, 0.045); l2.rotation.x = PI / 2;
  const off = new THREE.Color(0x43484e); const S_ = {G, red, grn, set(r, g) {red.emissiveIntensity = 1.6 * r; red.color.copy(off).multiplyScalar(1 - r); grn.emissiveIntensity = 1.4 * g; grn.color.copy(off).multiplyScalar(1 - g);}}; SIGNALS.push(S_); return S_;}
// a hanging tag: hinge on top, flips down from flat (edge-on) to hanging
function tag(x, y, z, text, col = '#E01E2B', w = 0.3, h = 0.17, fs = 66) {const G = grp(S, x, y, z); const T = grp(G, 0, 0, 0);
  const t = tex(Math.round(w * 600), Math.round(h * 600), (g, ww, hh) => {T2(g, text, ww / 2, hh / 2 + 3, `800 ${fs}px "Inter Tight"`, '#ffffff');});
  cut(T, rrect(w, h, 0.03), col, 70, 0, -h / 2 - 0.02, 0, 0.012).castShadow = false; const p = add(T, new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9}), 0, -h / 2 - 0.02, 0.0135); p.castShadow = false;
  add(G, new THREE.CylinderGeometry(0.012, 0.012, 0.02, 12), new THREE.MeshStandardMaterial({color: 0x6b6f73}), 0, 0, 0.006).rotation.x = PI / 2; G.userData.T = T; G.visible = false; return G;}
const setTag = (G, v, t0, t1 = 1e9) => {const u = v - t0; G.visible = u > 0 && v < t1; if (!G.visible) return; G.userData.T.rotation.x = flip(v, t0); const o = 1 - seg(v, t1 - 0.3, t1); G.scale.setScalar(Math.max(0.001, o));};

// ------------------------------------------------------------------ A: station with clock, board, platform, people, 55 % card
const NA = NOSE[0];
{const B = grp(S, -0.05, TY, -0.9); cut(B, rect(-1.0, 0, 1.0, 1.3), '#f1e6cf', 100, 0, 0, 0, 0.03); cut(B, shp([[-1.08, 1.3], [1.08, 1.3], [0.0, 1.66]]), '#6d7f93', 101, 0, 0, 0.002, 0.03);
  cut(B, rect(-1.02, 1.27, 1.02, 1.31), '#d9c9a8', 102, 0, 0, 0.031, 0.004);
  for (const x of [-0.8, -0.45, 0.45, 0.8]) cut(B, rect(x - 0.09, 0.32, x + 0.09, 0.62), '#4a5563', 103, 0, 0, 0.031, 0.004);
  const nm = tex(420, 96, (g, w, h) => {g.fillStyle = '#f7f3e8'; g.fillRect(0, 0, w, h); T2(g, 'Bahnhof', w / 2, h / 2 + 3, '700 62px "Inter Tight"', '#2c3e57');});
  const np = add(B, new THREE.PlaneGeometry(0.5, 0.115), new THREE.MeshStandardMaterial({map: nm, roughness: 0.9}), 0, 1.44, 0.033); np.castShadow = false;}
const BOARD = tex(980, 330, () => {}); const boardM = new THREE.MeshStandardMaterial({map: BOARD, roughness: 0.85});
{const G = grp(S, -0.15, 3.04, -0.86); cut(G, rrect(1.44, 0.46, 0.03), '#253549', 104, 0, 0, 0, 0.012); const p = add(G, new THREE.PlaneGeometry(1.4, 0.42), boardM, 0, 0, 0.0135); p.castShadow = false;}
let boardState = -1;
const dashRR = (g, x, y, w, h, r, d = 22) => {g.setLineDash([d, d * 0.7]); g.beginPath(); g.roundRect(x, y, w, h, r); g.stroke(); g.setLineDash([]);};
function drawBoard(p) {const k = Math.round(p * 40) / 40; if (k === boardState) return; boardState = k; const g = BOARD.userData.c.getContext('2d'), w = 980, h = 330;
  g.fillStyle = '#253549'; g.fillRect(0, 0, w, h); T2(g, 'Abfahrt', 34, 46, '700 40px "Inter Tight"', '#f2efe6', 'left'); g.fillStyle = 'rgba(255,255,255,0.18)'; g.fillRect(30, 80, w - 60, 3);
  const row = (y, a, b, c, d, dc, alpha) => {g.globalAlpha = alpha; T2(g, a, 34, y, '600 46px "Inter Tight"', '#f2efe6', 'left'); T2(g, b, 190, y, '600 46px "Inter Tight"', '#f2efe6', 'left'); T2(g, c, 400, y, '600 46px "Inter Tight"', '#f2efe6', 'left'); T2(g, d, w - 34, y, '700 46px "Inter Tight"', dc, 'right'); g.globalAlpha = 1;};
  row(150, '17:42', 'ICE', 'Hamburg', '+5', '#ff6b72', 1); row(252, '17:51', 'IC', 'Stuttgart', 'fällt aus', '#ff6b72', 1 - 0.55 * k);
  if (k > 0) {g.globalAlpha = k; g.strokeStyle = '#ff4651'; g.lineWidth = 6; dashRR(g, 18, 206, w - 36, 92, 14); g.globalAlpha = 1;}
  BOARD.needsUpdate = true;}
drawBoard(0);
// station clock on a post, a small arm for the „+5“ tag
const CLK = grp(S, NA + 0.48, 0, -0.22);
cut(CLK, rect(-0.02, TY - 0.05, 0.02, 3.05), '#5d6670', 105, 0, 0, 0, 0.02); cut(CLK, rect(0.0, 2.93, 0.2, 2.955), '#5d6670', 105, 0, 0, 0, 0.02);
const CLKF = grp(CLK, 0, 3.27, 0.02); cut(CLKF, circ(0.25), '#4d5a66', 106, 0, 0, 0, 0.03);
{const t = tex(256, 256, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.beginPath(); g.arc(w / 2, h / 2, w * 0.45, 0, PI * 2); g.fill(); g.fillStyle = '#2a2a2a'; for (let i = 0; i < 60; i++) {g.save(); g.translate(w / 2, h / 2); g.rotate(i * PI / 30); if (i % 5) g.fillRect(-1.5, -108, 3, 8); else g.fillRect(-4.5, -110, 9, 22); g.restore();}});
  const p = add(CLKF, new THREE.PlaneGeometry(0.5, 0.5), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9}), 0, 0, 0.031); p.castShadow = false;}
const hand = (len, wd, z) => {const g = new THREE.BoxGeometry(wd, len, 0.006); g.translate(0, len / 2 - 0.025, 0); return add(CLKF, g, paper('#2a2a2a', 107), 0, 0, z);};
const HH = hand(0.13, 0.026, 0.036), MH = hand(0.19, 0.018, 0.042); add(CLKF, new THREE.CylinderGeometry(0.016, 0.016, 0.012, 16), paper('#2a2a2a', 107), 0, 0, 0.047).rotation.x = PI / 2;
const TAG5 = tag(NA + 0.6, 2.93, -0.2, '+5', '#E01E2B', 0.24, 0.15, 74);
// green badge „pünktlich ✓“ (pops)
const OK = grp(S, NA + 0.6, 2.6, -0.17); OK.visible = false;
{cut(OK, rrect(0.5, 0.17, 0.05), '#3f9a5a', 71, 0, 0, 0, 0.012); const t = tex(500, 170, (g, w, h) => {T2(g, 'pünktlich', w / 2 - 38, h / 2 + 4, '700 68px Poppins', '#ffffff');
  g.strokeStyle = '#ffffff'; g.lineWidth = 13; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath(); g.moveTo(w - 86, h / 2 + 2); g.lineTo(w - 66, h / 2 + 22); g.lineTo(w - 30, h / 2 - 22); g.stroke();});
  add(OK, new THREE.PlaneGeometry(0.5, 0.17), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9}), 0, 0, 0.0135).castShadow = false;}
// platform with waiting people
cut(S, rect(-2.2, TY, NA + 1.6, TY + 0.13), '#b9b4aa', 108, 0, 0, -0.72, 0.03); cut(S, rect(-2.2, TY + 0.115, NA + 1.6, TY + 0.13), '#f2eee4', 109, 0, 0, -0.689, 0.004);
const person = (x, y, z, s, coat, hair, extra) => {const P = grp(S, x, y, z); P.scale.setScalar(s);
  cut(P, rect(-0.03, 0, -0.005, 0.1), '#3d4350', 110, 0, 0, 0, 0.012); cut(P, rect(0.005, 0, 0.03, 0.1), '#3d4350', 110, 0, 0, 0, 0.012);
  cut(P, shp([[-0.05, 0.09], [0.05, 0.09], [0.045, 0.24], [0.02, 0.26], [-0.02, 0.26], [-0.045, 0.24]]), coat, 111, 0, 0, 0.004, 0.012);
  cut(P, circ(0.038), '#d9b08c', 112, 0, 0.3, 0.004, 0.012); cut(P, shp([[-0.04, 0.3], [0.04, 0.3], [0.035, 0.335], [0.0, 0.345], [-0.035, 0.335]]), hair, 113, 0, 0, 0.0165, 0.004);
  if (extra === 'case') {cut(P, rrect(0.07, 0.1, 0.012), '#6b7a8f', 114, 0.08, 0.05, 0.0, 0.012); cut(P, rect(0.077, 0.1, 0.083, 0.16), '#4a4f58', 115, 0, 0, 0.0, 0.006);}
  if (extra === 'phone') cut(P, rect(-0.065, 0.17, -0.045, 0.21), '#2c333c', 116, 0, 0, 0.0165, 0.004); return P;};
person(NA + 0.88, TY + 0.13, -0.69, 1.0, '#c98d5b', '#3b2a20', 'case'); person(NA + 1.12, TY + 0.13, -0.69, 0.78, '#5f8fb5', '#6b4a2a', ''); person(NA + 1.36, TY + 0.13, -0.69, 1.05, '#7a6aa0', '#1f1a17', 'phone');
// hanging card: bars „Ziel 60 %“ (dashed) and „November 55 %“
const CARD55 = tex(1200, 480, () => {}); const C55 = card(S, 2.0, 0.8, CARD55, CX[0], 4.15, -0.16); C55.visible = false; C55.traverse(o => {o.castShadow = false;});
// the card's threads fade out upwards, so they never run through the number text above it
const FADE = tex(8, 128, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(138,133,120,0)'); gr.addColorStop(1, 'rgba(138,133,120,1)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
for (const x of [-0.85, 0.85]) {const m = add(C55, new THREE.PlaneGeometry(0.008, 0.42), new THREE.MeshBasicMaterial({map: FADE, transparent: true, depthWrite: false}), x, 0.4 + 0.21, 0.004); m.castShadow = false; m.receiveShadow = false;}
let c55State = -1;
function drawCard55(p) {const k = Math.round(p * 60) / 60; if (k === c55State) return; c55State = k; const g = CARD55.userData.c.getContext('2d'), w = 1200, h = 480; g.clearRect(0, 0, w, h);
  const x0 = 330, x1 = 1120, bw = x1 - x0, bh = 92;
  T2(g, 'Ziel 2026', 60, 150, '600 46px Poppins', '#3d3a36', 'left'); T2(g, 'November', 60, 330, '600 46px Poppins', '#3d3a36', 'left');
  g.strokeStyle = '#8f8a80'; g.lineWidth = 5; dashRR(g, x0, 150 - bh / 2, bw * 0.6, bh, 16, 20); T2(g, '60 %', x0 + bw * 0.6 + 26, 150, '700 52px "Inter Tight"', '#8f8a80', 'left');
  const p55 = eo(k); g.fillStyle = '#2c3e57'; g.beginPath(); g.roundRect(x0, 330 - bh / 2, Math.max(bh * 0.3, bw * 0.55 * p55), bh, 16); g.fill();
  g.globalAlpha = sm(seg(k, 0.7, 1)); T2(g, '55 %', x0 + bw * 0.55 + 26, 330, '800 52px "Inter Tight"', '#E01E2B', 'left'); g.globalAlpha = 1;
  g.strokeStyle = 'rgba(224,30,43,0.85)'; g.lineWidth = 5; g.setLineDash([12, 10]); g.beginPath(); g.moveTo(x0 + bw * 0.6, 92); g.lineTo(x0 + bw * 0.6, 392); g.stroke(); g.setLineDash([]);
  CARD55.needsUpdate = true;}
drawCard55(0);

// ------------------------------------------------------------------ B: switch failure with a worker
const NB = NOSE[1];
const SW = grp(S, NB + 0.52, TY - 0.03, -0.26); SW.scale.setScalar(1.7);
cut(SW, rrect(0.24, 0.11, 0.015), '#8b939b', 120, 0, 0.055, 0, 0.03); cut(SW, rect(-0.2, 0.05, -0.12, 0.065), '#5d6670', 121, 0, 0, 0.01, 0.01);
const swPlate = tex(220, 90, (g, w, h) => {g.fillStyle = '#f2eee4'; g.fillRect(0, 0, w, h); T2(g, 'W 12', w / 2, h / 2 + 3, '700 58px "Inter Tight"', '#2a2e33');}); add(SW, new THREE.PlaneGeometry(0.11, 0.045), new THREE.MeshStandardMaterial({map: swPlate, roughness: 0.9}), 0.0, 0.055, 0.032).castShadow = false;
cut(SW, rect(0.085, 0.11, 0.1, 0.3), '#5d6670', 122, 0, 0, 0.0, 0.012);
const swLampR = new THREE.MeshStandardMaterial({color: 0x050505, emissive: 0xff1c2a, emissiveIntensity: 1.6, roughness: 0.4});
const SWL = add(SW, new THREE.CylinderGeometry(0.03, 0.03, 0.012, 20), swLampR, 0.0925, 0.32, 0.01); SWL.rotation.x = PI / 2;
const CRACK = grp(S, NB + 0.17, TY + 0.035, -0.425); CRACK.scale.setScalar(1.4);
{const pts = [[-0.06, 0.02], [-0.03, -0.01], [0.0, 0.018], [0.03, -0.012], [0.06, 0.016]]; const m = new THREE.MeshStandardMaterial({color: 0xE01E2B, roughness: 0.6, transparent: true});
  for (let i = 0; i < pts.length - 1; i++) {const [x1, y1] = pts[i], [x2, y2] = pts[i + 1], L = Math.hypot(x2 - x1, y2 - y1); const s = add(CRACK, new THREE.BoxGeometry(L, 0.008, 0.004), m, (x1 + x2) / 2, (y1 + y2) / 2, 0); s.rotation.z = Math.atan2(y2 - y1, x2 - x1); s.castShadow = false;}}
const WRK = grp(S, NB + 1.02, TY - 0.02, -0.24); WRK.scale.setScalar(1.5);
const TAGB = tag(NB + 0.4, WIRE_Y - 0.008, -0.3, 'Störung', '#E01E2B', 0.46, 0.16, 62);   // hooked onto the contact wire
{const P = WRK; cut(P, shp([[-0.05, 0], [0.03, 0], [0.04, 0.05], [-0.03, 0.06]]), '#3d4b66', 123, 0, 0, 0, 0.012); cut(P, shp([[-0.045, 0.05], [0.035, 0.05], [0.03, 0.17], [-0.035, 0.17]]), '#f08a3a', 124, 0, 0, 0.002, 0.012);
  cut(P, rect(-0.04, 0.1, 0.03, 0.115), '#f4efe4', 125, 0, 0, 0.0145, 0.003); cut(P, circ(0.03), '#d9b08c', 126, -0.005, 0.2, 0.002, 0.012); cut(P, shp([[-0.04, 0.205], [0.03, 0.205], [0.022, 0.235], [-0.032, 0.235]]), '#f2c14e', 127, 0, 0, 0.004, 0.012);}
const ARM = grp(WRK, -0.02, 0.15, 0.016); cut(ARM, rect(-0.09, -0.012, 0.0, 0.012), '#f08a3a', 124, 0, 0, 0, 0.008); cut(ARM, rect(-0.13, -0.008, -0.08, 0.008), '#8b939b', 128, 0, 0, 0.001, 0.008);

// ------------------------------------------------------------------ C: interlocking tower with levers and a semaphore signal
const NC = NOSE[2];
const STW = grp(S, 7.62, TY, -0.92);
cut(STW, rect(-0.62, 0, 0.62, 1.42), '#c9a083', 130, 0, 0, 0, 0.03); cut(STW, rect(-0.64, 0.7, 0.64, 0.74), '#efe6d2', 131, 0, 0, 0.031, 0.004);
cut(STW, shp([[-0.7, 1.42], [0.7, 1.42], [0.48, 1.68], [-0.48, 1.68]]), '#5f6f80', 132, 0, 0, 0.002, 0.03);
cut(STW, rect(-0.52, 0.78, 0.52, 1.24), '#f4efe4', 133, 0, 0, 0.031, 0.004); cut(STW, rect(-0.49, 0.81, 0.49, 1.21), '#2f3640', 134, 0, 0, 0.0355, 0.002);
for (const x of [-0.165, 0.165]) cut(STW, rect(x - 0.012, 0.81, x + 0.012, 1.21), '#f4efe4', 133, 0, 0, 0.044, 0.003);
cut(STW, rect(-0.49, 0.9, 0.49, 0.93), '#4a5563', 135, 0, 0, 0.038, 0.004);
const LEVERS = [];
for (let i = 0; i < 9; i++) {const x = -0.4 + i * 0.1, L = grp(STW, x, 0.9, 0.039); const col = ['#3d5f8f', '#f4efe4', '#3d5f8f', '#1f2328', '#3d5f8f', '#f4efe4', '#1f2328', '#3d5f8f', '#f4efe4'][i];
  cut(L, rect(-0.011, 0, 0.011, 0.22), col, 136 + i, 0, 0, 0, 0.004); cut(L, circ(0.02), col, 136 + i, 0, 0.23, 0.0, 0.004); L.rotation.z = 0.18; LEVERS.push(L);}
{const t = tex(560, 100, (g, w, h) => {g.fillStyle = '#f7f3e8'; g.fillRect(0, 0, w, h); T2(g, 'Stellwerk', w / 2, h / 2 + 3, '700 64px "Inter Tight"', '#2c3e57');});
  add(STW, new THREE.PlaneGeometry(0.56, 0.1), new THREE.MeshStandardMaterial({map: t, roughness: 0.9}), 0, 1.33, 0.033).castShadow = false;}
// semaphore signal: arm horizontal = stop, up = go (shown side-on, like in a picture book)
const SEM = grp(S, NC + 0.12, TY, -0.4);
cut(SEM, rect(-0.016, 0, 0.016, 1.05), '#5d6670', 140, 0, 0, 0, 0.02); cut(SEM, circ(0.025), '#5d6670', 140, 0, 1.07, 0, 0.02);
const SARM = grp(SEM, 0.0, 0.98, 0.022);
{const t = tex(340, 64, (g, w, h) => {g.fillStyle = '#E01E2B'; g.fillRect(0, 0, w, h); g.fillStyle = '#fbfaf6'; for (let i = 0; i < 3; i++) g.fillRect(40 + i * 100, 0, 46, h);});
  cut(SARM, rect(0.0, -0.03, 0.3, 0.03), '#E01E2B', 141, 0, 0, 0, 0.008); add(SARM, new THREE.PlaneGeometry(0.3, 0.06), new THREE.MeshStandardMaterial({map: t, roughness: 0.9}), 0.15, 0, 0.0085).castShadow = false;
  cut(SARM, circ(0.045), '#E01E2B', 142, 0.33, 0, 0, 0.008); cut(SARM, circ(0.028), '#fbfaf6', 143, 0.33, 0, 0.0085, 0.003); cut(SARM, circ(0.018), '#2a2e33', 144, 0, 0, 0.009, 0.004);}

// ------------------------------------------------------------------ D: construction site, more site signs on the hills
const ND = NOSE[3];
const SIG_D = lightSignal(ND + 0.12, TY, -0.38);
{const G = grp(S, ND - 0.62, TY, -0.36); const bar = tex(256, 48, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#fbfaf6' : '#f2b233'; g.beginPath(); g.moveTo(i * 36, 0); g.lineTo(i * 36 + 36, 0); g.lineTo(i * 36 + 12, h); g.lineTo(i * 36 - 24, h); g.fill();}});
  for (const x of [1.02, 1.42]) cut(G, rect(-0.015, 0, 0.015, 0.36), '#f4efe4', 63, x, 0, 0, 0.015);
  add(G, new THREE.BoxGeometry(0.52, 0.09, 0.015), new THREE.MeshStandardMaterial({map: bar, roughness: 0.95}), 1.22, 0.3, 0.02);
  for (const [x, s] of [[1.6, 1], [1.72, 0.8]]) {const K = grp(G, x, 0, 0.03); K.scale.setScalar(s); cut(K, shp([[-0.05, 0], [0.05, 0], [0.012, 0.2], [-0.012, 0.2]]), '#f08a3a', 64, 0, 0, 0, 0.015); cut(K, shp([[-0.03, 0.07], [0.03, 0.07], [0.022, 0.11], [-0.022, 0.11]]), '#fbfaf6', 65, 0, 0, 0.016, 0.004);}
  cut(G, shp([[1.1, 0], [1.75, 0], [1.6, 0.14], [1.3, 0.16]]), '#a99a83', 66, 0, 0, -0.06, 0.02);
  const dg = grp(G, 1.52, 0.1, -0.1); cut(dg, rect(-0.2, 0, 0.22, 0.17), '#f2c14e', 67, 0, 0.05, 0, 0.03); cut(dg, rect(-0.02, 0.22, 0.16, 0.36), '#f2c14e', 67, 0, 0, 0, 0.03);
  cut(dg, rect(0.01, 0.25, 0.13, 0.33), '#2c333c', 51, 0, 0, 0.031, 0.004); cut(dg, rect(-0.24, -0.04, 0.26, 0.05), '#3f4042', 68, 0, 0, 0.005, 0.03);
  const a1 = cut(dg, rect(0, -0.02, 0.36, 0.02), '#e0a93a', 69, -0.18, 0.2, 0.034, 0.02); a1.rotation.z = 2.4; const a2 = cut(dg, rect(0, -0.018, 0.24, 0.018), '#e0a93a', 69, -0.44, 0.43, 0.036, 0.02); a2.rotation.z = 4.3;
  const wk = grp(G, 0.93, 0, 0.0); cut(wk, rect(-0.025, 0, 0.025, 0.12), '#3d4b66', 70, 0, 0, 0, 0.015); cut(wk, rect(-0.035, 0.12, 0.035, 0.24), '#f08a3a', 71, 0, 0, 0, 0.015);
  cut(wk, circ(0.03), '#d9b08c', 72, 0, 0.28, 0, 0.015); cut(wk, shp([[-0.038, 0.29], [0.038, 0.29], [0.03, 0.32], [-0.03, 0.32]]), '#f2c14e', 67, 0, 0, 0.002, 0.015);}
const SITES = [];
for (const [x, z, f, s] of [[11.05, -1.15, f1, 1.2], [13.2, -1.15, f1, 1.1], [11.8, -1.85, f2, 0.95], [12.65, -1.85, f2, 0.9], [10.6, -2.55, f3, 0.75]]) {const G = grp(S, x, f(x) - 0.02, z); const I = grp(G, 0, 0, 0); I.scale.setScalar(s);
  cut(I, rect(-0.012, 0, 0.012, 0.2), '#d9d4c8', 150, 0, 0, 0, 0.01); cut(I, shp([[-0.11, 0.18], [0.11, 0.18], [0, 0.37]]), '#E01E2B', 151, 0, 0, 0.002, 0.012); cut(I, shp([[-0.075, 0.2], [0.075, 0.2], [0, 0.33]]), '#fbfaf6', 152, 0, 0, 0.0145, 0.003);
  cut(I, rect(-0.03, 0.215, 0.03, 0.24), '#2a2e33', 153, 0, 0, 0.0177, 0.002); cut(I, circ(0.013), '#2a2e33', 153, 0.0, 0.26, 0.0177, 0.002); G.userData.I = I; SITES.push(G);}

// ------------------------------------------------------------------ E: three tracks on three levels, tunnels on the left, the delay spreads
const NE = NOSE[4], MY = 2.72, BY = 3.32;
layer(-1.0, '#74b281', 160, x => MY - 0.035, 1.9, 14.2, X1); add(S, new THREE.BoxGeometry(X1 - 14.2, 0.05, 0.05), paper('#d8c7a2', 168), (X1 + 14.2) / 2, MY - 0.01, -0.975); add(S, new THREE.BoxGeometry(X1 - 14.2, 0.04, 0.02), railM, (X1 + 14.2) / 2, MY + 0.032, -0.955);
layer(-1.6, '#8cc297', 161, x => BY - 0.035, 2.6, 14.2, X1); add(S, new THREE.BoxGeometry(X1 - 14.2, 0.05, 0.05), paper('#d8c7a2', 169), (X1 + 14.2) / 2, BY - 0.01, -1.575); add(S, new THREE.BoxGeometry(X1 - 14.2, 0.035, 0.02), railM, (X1 + 14.2) / 2, BY + 0.03, -1.555);
for (let x = 14.3; x < X1; x += 0.2) add(S, new THREE.BoxGeometry(0.065, 0.03, 0.012), paper('#7a6a58', 18), x, MY + 0.01, -0.957);
for (let x = 14.3; x < X1; x += 0.2) add(S, new THREE.BoxGeometry(0.06, 0.028, 0.012), paper('#7a6a58', 18), x, BY + 0.01, -1.557);
// a hill the upper tracks come out of: a short soft rise, then a flat top up to the stone portal
const mound = (z, xs, xp, ytop, ybase, col, seed) => {const sh = new THREE.Shape(); sh.moveTo(xs, ybase - 0.6); for (let i = 0; i <= 40; i++) {const x = xs + (xp - xs) * i / 40, u = Math.min(1, (x - xs) / 0.36); sh.lineTo(x, ybase + (ytop - ybase) * Math.sin(PI / 2 * u) - 0.02 * Math.sin(x * 9));}
  sh.lineTo(xp, ybase - 0.6); sh.closePath(); add(S, ext(sh), paper(col, seed), 0, 0, z);
  const P = grp(S, xp, ybase, z + 0.036); cut(P, rect(-0.085, -0.02, 0.0, 0.66), '#b9b2a4', seed + 1, 0, 0, 0, 0.01); cut(P, rect(-0.11, 0.62, 0.02, 0.69), '#a39c8f', seed + 2, 0, 0, 0.01, 0.008);
  for (let k = 1; k < 6; k++) cut(P, rect(-0.085, k * 0.11 - 0.004, 0.0, k * 0.11 + 0.004), '#9c9588', seed + 3, 0, 0, 0.0105, 0.002);};
mound(-0.85, 13.84, 15.25, 3.56, MY, '#5ea86f', 162); mound(-1.45, 13.88, 15.5, 4.1, BY, '#7fbd88', 165);
const REG = regio(S, NE, TY + 0.07, -0.32, 2.0), FRT = freight(S, NE + 0.28, MY + 0.07, -0.94), ICE2 = ice(S, NE + 0.53, BY + 0.07, -1.54, 2.2);
const SIG_E = [lightSignal(NE + 0.12, TY, -0.38), lightSignal(NE + 0.4, MY, -0.985, 0.95), lightSignal(NE + 0.65, BY, -1.585, 0.9)];
// the delay tags hang from small arms on the signal masts, right of each train's nose
const sigArm = (x, y, z, len) => cut(S, rect(x, y - 0.009, x + len, y + 0.009), '#5d6670', 60, 0, 0, z, 0.012);
sigArm(NE + 0.12, TY + 0.62, -0.37, 0.24); sigArm(NE + 0.4, MY + 0.59, -0.975, 0.24); sigArm(NE + 0.65, BY + 0.56, -1.575, 0.24);
const TAGS_E = [tag(NE + 0.335, TY + 0.62, -0.345, '+19', '#E01E2B', 0.3, 0.16, 70), tag(NE + 0.615, MY + 0.59, -0.95, '+12', '#E01E2B', 0.3, 0.16, 70), tag(NE + 0.865, BY + 0.56, -1.55, '+5', '#E01E2B', 0.3, 0.16, 70)];
const TAGQ = tag(NE + 0.36, TY + 0.62, -0.345, '+ ?', '#E01E2B', 0.42, 0.18, 76);   // the question takes the place of „+19“

// ------------------------------------------------------------------ front meadow, fence, bushes, bottom grass
layer(0.3, '#5ba56f', 80, x => 1.74 + 0.05 * Math.sin(x * 2.2 + 0.4) + 0.025 * Math.sin(x * 7));
for (let x = X0 + 0.4; x < X1; x += 0.9 + 0.35 * Math.sin(x * 3.1)) {const s = 0.6 + 0.35 * (0.5 + 0.5 * Math.sin(x * 5.3)), c = Math.sin(x * 2.7) > 0 ? '#4e9a68' : '#5aa874'; const B = grp(S, x, 1.66, 0.36); B.scale.setScalar(s);
  cut(B, circ(0.12), c, 81, 0, 0.06, 0, 0.02); cut(B, circ(0.09), c, 82, -0.12, 0.02, 0.01, 0.02); cut(B, circ(0.09), c, 83, 0.13, 0.03, 0.012, 0.02);}
{const F = grp(S, 0, 1.62, 0.4); for (let x = X0; x < X1; x += 0.145) cut(F, shp([[-0.012, 0], [0.012, 0], [0.012, 0.13], [0, 0.15], [-0.012, 0.13]]), '#fbfaf6', 84, x, 0, 0, 0.008);
  cut(F, rect(X0, 0.08, X1, 0.1), '#fbfaf6', 85, 0, 0, 0.01, 0.006);}
layer(0.75, '#4f9466', 86, x => 0.62 + 0.07 * Math.sin(x * 1.8 + 2) + 0.03 * Math.sin(x * 6.5));
// meadow life: paper flowers and a few grazing sheep just in front of the fence
{let r = 7; const rnd = () => ((r = (r * 16807) % 2147483647) / 2147483647); const cols = ['#fbfaf6', '#f6d36b', '#f2a9b8', '#c9b6e4'];
  for (let i = 0; i < 260; i++) {const x = X0 + (X1 - X0) * rnd(), y = 0.85 + 0.72 * rnd(), z = 0.33 + 0.38 * rnd(), c = cols[Math.floor(rnd() * 4)], q = 0.012 + 0.01 * rnd();
    const Fl = grp(S, x, y, z); cut(Fl, circ(q), c, 87, 0, 0, 0, 0.004); cut(Fl, circ(q * 0.42), '#e9b33f', 88, 0, 0, 0.0045, 0.002);}}
const SHEEP = [];
for (const [x, s, f] of [[-1.05, 1.0, 1], [1.55, 0.85, -1], [3.05, 0.95, 1], [5.85, 1.0, -1], [7.05, 0.8, 1], [9.75, 0.95, -1], [11.25, 0.9, 1], [13.6, 1.0, -1], [15.1, 0.85, 1], [17.65, 0.95, -1]]) {
  const G = grp(S, x, 1.5, 0.5); G.scale.set(s * f, s, s); for (const lx of [-0.07, -0.03, 0.04, 0.08]) cut(G, rect(lx - 0.009, 0, lx + 0.009, 0.06), '#3b3a38', 89, 0, 0, 0, 0.006);
  for (const [cx, cy, cr] of [[-0.06, 0.1, 0.05], [0.0, 0.115, 0.055], [0.06, 0.1, 0.05], [-0.03, 0.075, 0.045], [0.04, 0.075, 0.045]]) cut(G, circ(cr), '#f7f4ec', 90, cx, cy, 0.006, 0.012);
  const H = grp(G, 0.1, 0.11, 0.02); cut(H, shp([[0, 0.012], [0.06, -0.01], [0.075, -0.035], [0.05, -0.05], [0.0, -0.02]]), '#3b3a38', 91, 0, 0, 0, 0.006); cut(H, rect(0.005, -0.004, 0.03, 0.006), '#3b3a38', 91, 0, 0, -0.002, 0.004);
  SHEEP.push(H);}

// ------------------------------------------------------------------ motion: camera, ICE
const PANS = [[TM.woran - 0.15, TM.woran + 1.45], [TM.hoch + 0.3, TM.hoch + 1.8], [TM.draht + 0.35, TM.draht + 1.85], [TM.fern - 0.85, TM.fern + 0.65]];
const camX = v => {let x = CX[0]; PANS.forEach(([a, b], i) => {x += (CX[i + 1] - CX[i]) * smr(seg(v, a, b));}); return x;};
const iceX = v => {if (v < PANS[0][0]) {const u = seg(v, -VO, 1.35); return NA - 2.2 * (1 - u) * (1 - u);} return Math.min(camX(v) + 0.3, ND);};

// ------------------------------------------------------------------ overlays (light look)
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src');
const TITLES = [[-1, TM.punkt1 + 0.75, 'Warum ist die Bahn so oft zu spät?'],
  [TM.fern - 0.4, TM.besser - 0.2, 'Alle auf denselben Gleisen<small>Fern-, Regional- und Güterzüge</small>'],
  [TM.frage - 0.15, OUT0 + 0.3, 'Was war deine längste Verspätung?<small>Schreib die Minuten in die Kommentare</small>']];
const NUMS = [[TM.punkt1 + 0.9, TM.ausfall + 2.4, '5:59', 'Minuten Verspätung gelten bei der Bahn<br>noch als pünktlich'],
  [TM.novem - 0.3, PANS[0][0], '55 %', 'der Fernzüge waren im November 2026 pünktlich'],
  [TM.netz - 0.3, PANS[1][0], '80 %', 'der Verspätungen kommen laut Bahn vom Netz,<br>Kritiker halten den Wert für zu hoch'],
  [TM.stellw - 0.6, PANS[2][0] + 0.2, '2.000', 'von rund 4.000 Stellwerken<br>müssten erneuert werden'],
  [TM.bau - 0.3, PANS[3][0], '28.000', 'Baustellen im Jahr 2026'],
  [TM.y2029 - 0.4, TM.frage - 0.25, '2029', 'erst dann soll es spürbar besser werden']];
const SRCS = [[-1, PANS[0][0], 'Quelle: Deutsche Bahn (Pünktlichkeit November 2026, vorläufig) · Modell vereinfacht'], [PANS[0][0], PANS[1][0], 'Quellen: Deutsche Bahn, dpa, Verkehrsforscher Böttger · Modell vereinfacht'],
  [PANS[1][0], PANS[2][0] + 0.3, 'Quellen: Deutsche Bahn, Stuttgarter Zeitung · Modell vereinfacht'], [PANS[2][0] + 0.3, TM.besser - 0.2, 'Quelle: DB InfraGO · Modell vereinfacht'], [TM.besser - 0.2, OUT0, 'Quellen: DB InfraGO, dpa · Modell vereinfacht']];
const SUBS = (() => {if (!WORDS) return []; const groups = ['Dieser Zug ist fünf Minuten zu spät.', 'Für die Bahn ist er trotzdem pünktlich.', 'Denn pünktlich heißt bei der Bahn:', 'weniger als sechs Minuten Verspätung.',
  'Und Züge, die ganz ausfallen,', 'zählen in dieser Quote gar nicht mit.', 'Trotzdem war im November', 'nur gut jeder zweite Fernzug pünktlich,', ['nämlich 55 Prozent.', 3], 'Woran liegt das?', 'Meistens nicht am Zug,', 'sondern am Netz.',
  ['Laut Bahn gehen rund 80 Prozent', 6], 'der Verspätungen darauf zurück,', 'Kritiker halten den Wert', 'allerdings für zu hoch.', ['Jedes zweite der rund 4.000 Stellwerke', 6], 'müsste erneuert werden,', 'und Hunderte arbeiten noch mechanisch,', 'mit Hebeln und Drahtseilen.',
  'Dazu kommen in diesem Jahr', ['mehr als 28.000 Baustellen.', 4], 'Und weil sich Fernzüge, Regionalzüge', 'und Güterzüge oft dieselben Gleise teilen,', 'zieht ein verspäteter Zug die nächsten mit.', 'Spürbar besser werden soll es', ['erst ab 2029.', 3],
  'Was war deine längste Verspätung?', 'Schreib die Minuten in die Kommentare.'];
  const W_ = WORDS.filter(w => !/^\[.*\]$/.test(w.text)); let i = 0;
  const out = groups.map(g => {const txt = Array.isArray(g) ? g[0] : g, n = Array.isArray(g) ? g[1] : g.split(' ').length, a = W_[i].start, b = W_[Math.min(W_.length, i + n) - 1].end; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); return out;})();
window.SUBS = SUBS;
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';

// ------------------------------------------------------------------ outro (2D): the picture gets darker, „function“ letter by letter, then the red dot pops in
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
const bump = (v, t) => {const u = v - t; return u > 0 && u < 0.5 ? Math.sin(PI * u / 0.5) : 0;};
function setT(v) {
  // camera and the light that follows it (snapped to the shadow texel grid, so shadows do not shimmer)
  const cx = camX(v); cam.position.set(cx, 3.0, 14); cam.lookAt(cx, 3.0, 0);
  const snap = 10 / 4096, lx = Math.round(cx / snap) * snap; key.position.set(lx - 2.2, 4.6, 9); key.target.position.set(lx, 2.6, 0);
  // gentle life: clouds sway on their threads, birds glide
  CLOUDS.forEach((C, i) => {C.rotation.z = 0.025 * Math.sin(v * 0.9 + i * 1.7);}); SHEEP.forEach((H, i) => {H.rotation.z = -0.55 * sm(0.5 + 0.5 * Math.sin(v * 0.7 + i * 2.3));}); BIRDS.position.x = 0.06 * v; BIRDS.position.y = 0.02 * Math.sin(v * 1.3);
  // ICE
  const ix = iceX(v); ICE.position.x = ix; WHEELS.forEach(({G, r, T}) => {G.rotation.z = -T.position.x / r;});
  // A: clock 17:42 → 17:47, „+5“, green badge, board, card
  const mins = 17 * 60 + 42 + 5 * eio(seg(v, 0.1, TM.fuenf + 0.5)); HH.rotation.z = -(mins / 720) * 2 * PI; MH.rotation.z = -((mins % 60) / 60) * 2 * PI;
  setTag(TAG5, v, TM.fuenf + 0.05, PANS[0][0] + 0.2);
  {const u = back(seg(v, TM.punkt1 - 0.05, TM.punkt1 + 0.35)), o = 1 - seg(v, PANS[0][0], PANS[0][0] + 0.3); OK.visible = u > 0 && o > 0; OK.scale.setScalar(Math.max(0.001, u * o));}
  drawBoard(sm(seg(v, TM.ausfall - 0.1, TM.ausfall + 0.5)));
  {const [d, a] = swing(v, TM.novem - 0.2), up = sm(seg(v, PANS[0][0] - 0.55, PANS[0][0])); C55.visible = d > 0 && up < 1; C55.position.y = 4.15 + (1 - d) * 3.2 + up * 3.2; C55.rotation.z = a; drawCard55(seg(v, TM.novem + 0.3, TM.f55 + 0.2));}
  // B: switch lamp red until the worker has fixed it, crack fades, the worker's arm works
  const fixed = sm(seg(v, TM.kritik + 0.8, TM.kritik + 1.3)); swLampR.emissive.setHex(fixed > 0.5 ? 0x2fe07a : 0xff1c2a); swLampR.emissiveIntensity = 1.6 * (fixed > 0.5 ? 1 : 0.55 + 0.45 * (Math.sin(v * 6) > 0 ? 1 : 0.25));
  CRACK.children.forEach(c => {c.material.opacity = 1 - fixed;}); CRACK.visible = fixed < 0.999;
  setTag(TAGB, v, TM.netz - 0.05, TM.kritik + 1.45);
  ARM.rotation.z = (1 - fixed) * 0.35 * Math.sin(v * 7.5) * seg(v, TM.netz - 0.3, TM.netz + 0.2);
  // C: lever 4 is pulled, the semaphore arm rises
  const pull = eio(seg(v, TM.hebeln - 0.05, TM.hebeln + 0.45)); LEVERS[4].rotation.z = 0.18 - 0.52 * pull; SARM.rotation.z = 0.78 * back(seg(v, TM.hebeln + 0.25, TM.hebeln + 0.85));
  // D: red signal, more site signs pop up
  SIG_D.set(1, 0); SITES.forEach((G, i) => {const t0 = TM.bau + 0.15 + i * 0.14, u = back(seg(v, t0, t0 + 0.4)); G.visible = u > 0; G.scale.set(1, Math.max(0.001, u), 1);});
  // E: trains named one after another hop a little, the delay spreads (+5 → +12 → +19), the sun 2029 rises
  SIG_E.forEach(s => s.set(1, 0));
  REG.position.y = TY + 0.07 + 0.035 * bump(v, TM.regio); FRT.position.y = MY + 0.07 + 0.035 * bump(v, TM.gueter); ICE2.position.y = BY + 0.07 + 0.035 * bump(v, TM.fern);
  setTag(TAGS_E[2], v, TM.verspaeteter - 0.1, TM.besser - 0.1); setTag(TAGS_E[1], v, TM.verspaeteter + 0.45, TM.besser - 0.1); setTag(TAGS_E[0], v, TM.naechsten + 0.1, TM.besser - 0.1);
  SUN.position.y = 3.3 + 1.45 * eo(seg(v, TM.besser - 0.2, TM.y2029 + 0.6));
  setTag(TAGQ, v, TM.frage + 0.2, OUT0 + 4);
  // overlays
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? ti[2] : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const si = SUBS.findIndex(q => v >= q[0] && v < q[1]), sb = SUBS[si]; const st_ = sb ? sb[2] : '';
  const jA = sb && si > 0 && sb[0] - SUBS[si - 1][1] < 0.001, jB = sb && si < SUBS.length - 1 && SUBS[si + 1][0] - sb[1] < 0.001; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? (jA ? 1 : seg(v, sb[0], sb[0] + 0.15)) * (jB ? 1 : 1 - seg(v, sb[1] - 0.12, sb[1])) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) * (1 - seg(v, OUT0, OUT0 + 0.3)) : 0;
  outro(v);}

// ------------------------------------------------------------------ render contract and checks
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.TM = TM; window.setT = setT; window.DBG = {renderer, scene, cam, THREE, camX, iceX, PANS};
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
// check: the ICE nose must stay behind every signal mast it stops at, the tags never touch each other
// (the ICE may pass the semaphore at C only with the arm fully up, it must stop in front of the red signal at D)
window.CHECK = (step = 0.02) => {let gap = 9, at = 0, semBad = 0; const sd = NOSE[3] + 0.12 - 0.018, sc = NOSE[2] + 0.12 - 0.016;
  for (let v = -VO; v <= END_V; v += step) {const x = iceX(v); if (sd - x < gap) {gap = sd - x; at = v;}
    if (x > sc - 0.02 && back(seg(v, TM.hebeln + 0.25, TM.hebeln + 0.85)) < 0.98) semBad++;}
  return {noseToSignalD: +gap.toFixed(3), at: +at.toFixed(2), semaphoreNotUp: semBad, TOTAL: window.TOTAL, words: !!WORDS, OUT0: +OUT0.toFixed(2)};};
setT(Q.has('t') ? +Q.get('t') : 0); renderer.render(scene, cam); window.ready = true;
