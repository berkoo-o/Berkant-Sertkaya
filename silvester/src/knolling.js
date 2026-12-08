// „So viel Geld verballert Deutschland an Silvester“ – Look Knolling auf dunkelblauem Papier
// (Wunsch vom 07.12.2026: „Knolling, aber dunkelblau so wie der Himmel in der Silvesternacht“; das Nacht-Diorama modell.html ist abgelehnt).
// Alles streng von oben, harte Schatten. Roter Faden ist die rote Rakete: Sie startet im Hook, platzt direkt vor der Kamera und hinterlässt
// einen roten gestrichelten Umriss; im Diagramm ist die rote Rakete das Jahr 2025/26.
// Station A: Silvester-Einkauf (fünf Raketen, Batterie, Böller, Wunderkerzen, Feuerzeug, Sekt, Geldscheine), Kassenbon über 192 Mio. €.
// Station B: fünf Papierfiguren vom Baby bis zur Oma, vor jeder 2,30 € in Münzen.
// Station C: drei Raketen als Balken (180, 197 und 192 Mio. €), Rekordstern auf 197.
// Station D: Karton mit 99 Böllern, ein Platz leer (rot gestrichelt), der hundertste liegt daneben, Etikett „Herkunft: China“.
// Ende: Die Kamera zeigt alles, Rauch zieht über den Tisch.
// Station E (seit 08.12.2026): Umfrage als Tortendiagramm (69 % für ein Böllerverbot für Privatleute), Petition auf dem Klemmbrett, Abstimmungskarte „Kontrolliertes Böllern?“.
// Zeiten in TL sind Stimm-Zeiten aus voice/words.json (Tom, Take 2); im Video beginnt die Stimme bei 0,15 s.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '500 170px Poppins', '600 40px "Inter Tight"', '800 96px "Inter Tight"', '900 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const Q = new URLSearchParams(location.search), PR = +(Q.get('pr') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B, REDS = '#E01E2B';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3), ei = u => u * u * u, eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const popIn = (t, a, d = 0.35) => back(seg(t, a, a + d));
let seed = 11; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const $ = id => document.getElementById(id);
// vorläufige Stimm-Zeiten der Sätze (s2 „So viel haben wir …“, s3 „Das sind rund 2,30 Euro …“, s4 „Ein Jahr davor …“, s5 „Und die Raketen …“, s6 „Mit dem Geld …“, s7 Frage, O Outro)
const TL = {s2: 5.63, s3: 12.5, s4: 17.66, s5: 22.68, s6: 26.6, s7: 33.1, s8: 38.1, O: 43.85}; const VO = 0.15, OUT0 = TL.O, END_V = TL.O + 3.3; window.TL = TL;

const tex = (w, h, draw, rep) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);} return t;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const star = (g, x, y, ro, ri) => {g.beginPath(); for (let k = 0; k < 10; k++) {const r = k % 2 ? ri : ro, a = k * PI / 5 - PI / 2; g.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);} g.closePath(); g.fill();};
const rb = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0003, Math.min(r, w / 2 - 0.0003, h / 2 - 0.0003, d / 2 - 0.0003)));
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const topBox = (w, h, d, map, side, o = {}) => [side, side, M(0xffffff, {map, roughness: o.r ?? 0.6}), side, side, side];   // Textur nur oben
// flache Form aus einer THREE.Shape (Bild-oben = -z), Dicke th nach oben
const flat = (sh, th) => new THREE.ExtrudeGeometry(sh, {depth: th, bevelEnabled: false, curveSegments: 16}).rotateX(-PI / 2);
const rrS = (x, y, w, h, r, s = new THREE.Shape()) => {r = Math.min(r, w / 2, h / 2); s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y); return s;};
const circS = (x, y, r) => {const s = new THREE.Shape(); s.absarc(x, y, r, 0, PI * 2, false); return s;};
const NZ_ = (() => {const t = tex(512, 512, g => {g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 30000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},0.3)`; g.fillRect(R() * 512, R() * 512, 1 + R() * 2, 1 + R() * 2);}}, [1, 1]); t.colorSpace = THREE.NoColorSpace; return t;})();
// Papierkarte mit Text (Dicke 0.8 mm, liegt 2 mm über dem Papier wie auf Abstandshaltern, damit sie einen weichen Schatten wirft)
const CY = 0.0024;
const card = (par, w, d, draw, x, z, ry = 0, px = 3200) => {const t = tex(Math.round(w * px), Math.round(d * px), draw); const s = M(0xf3efe6, {roughness: 0.8});
  const m = add(par, new THREE.BoxGeometry(w, 0.0008, d), [s, s, M(0xffffff, {map: t, roughness: 0.75, bumpMap: NZ_, bumpScale: 0.15}), s, s, s], x, CY, z); m.rotation.y = ry; return m;};

// ------------------------------------------------------------------ Renderer, Licht, dunkelblaues Papier
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.NeutralToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const PAPER = '#1b2a5c';
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.32; scene.background = new THREE.Color(0x111a3a);
const cam = new THREE.PerspectiveCamera(22, W / H, 0.05, 30);
scene.add(new THREE.HemisphereLight(0xe4e9ff, 0x1b2a5c, 0.95));
const sun = new THREE.DirectionalLight(0xfff2de, 2.9); sun.position.set(-1.6, 3.0, -0.95); sun.target.position.set(0, 0, 0.25); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.004;
Object.assign(sun.shadow.camera, {left: -1.25, right: 1.25, top: 1.25, bottom: -1.25, near: 1, far: 7}); scene.add(sun, sun.target);
const FOC = new THREE.SpotLight(0xfff1dd, 0.8, 0, 0.17, 1, 0); scene.add(FOC, FOC.target);   // die gezeigte Stelle ist etwas heller (folgt der Kamera)
{const moon = new THREE.DirectionalLight(0x9db8ff, 0.45); moon.position.set(1.5, 0.8, 1.2); scene.add(moon);}   // kühles Mondlicht trennt die Schattenseiten vom dunklen Papier
{const paper = tex(1024, 1024, (g, w, h) => {g.fillStyle = PAPER; g.fillRect(0, 0, w, h); for (let i = 0; i < 40000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.035)' : 'rgba(0,0,20,0.08)'; g.fillRect(R() * w, R() * h, 1 + R() * 2.5, 1 + R() * 2.5);}
    for (let i = 0; i < 60; i++) {g.fillStyle = `rgba(235,240,255,${0.08 + R() * 0.12})`; g.beginPath(); g.arc(R() * w, R() * h, 0.8 + R() * 1.4, 0, 7); g.fill();}}, [5, 5]);
  add(scene, new THREE.PlaneGeometry(6, 6).rotateX(-PI / 2), M(0xffffff, {map: paper, roughness: 0.95}), 0, 0, 0, false);}
const S = scene;

// ------------------------------------------------------------------ Bausteine
const rocketTex = (col, band, dot) => tex(256, 128, (g, w, h) => {g.fillStyle = col; g.fillRect(0, 0, w, h); g.fillStyle = band; g.fillRect(0, h * 0.1, w, h * 0.12); g.fillRect(0, h * 0.78, w, h * 0.12);
  g.fillStyle = dot; for (let i = 0; i < 6; i++) star(g, (i + 0.5) * w / 6, h * 0.5, 11, 4.5);});
// Rakete liegt flach: Stabende im Ursprung, Kopf zeigt nach -z (oben im Bild), Länge 0.272 m
const ROCKET_L = 0.272;
function mkRocket(par, col, band, dot, coneCol, x, z, s = 1) {const G = grp(par, x, 0, z); G.scale.setScalar(s); const r = 0.011;
  add(G, new THREE.CylinderGeometry(r, r, 0.077, 40).rotateX(PI / 2), M(0xffffff, {map: rocketTex(col, band, dot), roughness: 0.5}), 0, r, -0.2015);
  add(G, new THREE.ConeGeometry(r * 1.08, 0.032, 40).rotateX(-PI / 2), M(coneCol, {roughness: 0.45}), 0, r, -0.256);
  add(G, new THREE.CylinderGeometry(r * 0.93, r * 0.93, 0.004, 40).rotateX(PI / 2), M(0x34343c), 0, r, -0.161);
  add(G, new THREE.CylinderGeometry(0.0011, 0.0011, 0.014, 8).rotateX(PI / 2), M(0x3f8a52), 0, r, -0.152);
  add(G, new THREE.BoxGeometry(0.0036, 0.0036, 0.2), M(0xcaa271, {roughness: 0.85}), r + 0.0019, 0.0018, -0.1);
  for (const zz of [-0.172, -0.226]) add(G, new THREE.CylinderGeometry(r * 1.12, r * 1.12, 0.004, 40).rotateX(PI / 2), M(0xe8e2d2, {roughness: 0.5, transparent: true, opacity: 0.55}), 0, r, zz, false);
  return G;}
// gestrichelter roter Umriss (Platz, wo etwas fehlt): pts in Metern relativ zur Mitte
function dashed(par, w, d, path, x, z, ry = 0) {const px = 4000, t = tex(Math.round(w * px), Math.round(d * px), (g, cw, ch) => {g.strokeStyle = REDS; g.lineWidth = 0.0017 * px; g.lineJoin = 'round'; g.setLineDash([0.004 * px, 0.0026 * px]);
    g.beginPath(); path.forEach(([a, b], i) => {const X = (a / w + 0.5) * cw, Y = (b / d + 0.5) * ch; i ? g.lineTo(X, Y) : g.moveTo(X, Y);}); g.closePath(); g.stroke();});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, opacity: 0, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}));
  m.position.set(x, 0.0004, z); m.rotation.y = ry; m.receiveShadow = true; par.add(m); return m;}

// ------------------------------------------------------------------ Station A: Silvester-Einkauf
const A = {x: -0.27, z: -0.3};
const RK = [['#6f9fe6', '#e9edf5', '#ffffff', 0x4f78c0], ['#d9a63a', '#2a2f45', '#fff3d0', 0x8a6a22], ['#E01E2B', '#f2d27a', '#ffffff', 0xb5141f], ['#2f8f6a', '#f2d27a', '#eafff4', 0x1f5f45], ['#7a5ab8', '#e9edf5', '#ffffff', 0x4e3a80]];
const ROCKETS = RK.map((c, i) => mkRocket(S, ...c, -0.39 + i * 0.06, -0.13));
const HERO = ROCKETS[2], HERO0 = {x: HERO.position.x, z: HERO.position.z};
const HEROGONE = dashed(S, 0.046, 0.29, [[-0.011, 0.145 - 0.163], [-0.011, 0.145 - 0.24], [0, 0.145 - 0.272], [0.011, 0.145 - 0.24], [0.011, 0.145 - 0.2], [0.0148, 0.145 - 0.2], [0.0148, 0.145], [-0.011 + 0.022, 0.145], [0.011, 0.145 - 0.163]], HERO0.x, HERO0.z - 0.145);
// Batterie mit 25 Schuss
const CAKE = grp(S, -0.42, 0, -0.49);
{const top = tex(512, 512, (g, w, h) => {g.fillStyle = '#2b8a83'; g.fillRect(0, 0, w, h); g.fillStyle = '#f3d57a'; g.fillRect(0, 0, w, 46); g.fillRect(0, h - 46, w, 46);
    T2(g, 'BATTERIE · 25 SCHUSS', w / 2, 24, '700 27px Poppins', '#1d2a44'); T2(g, 'SUPERNOVA', w / 2, h - 23, '800 30px "Inter Tight"', '#1d2a44');
    for (let r = 0; r < 5; r++) for (let c = 0; c < 5; c++) {const x = 70 + c * 93, y = 84 + r * 86; g.fillStyle = '#efe6d2'; g.beginPath(); g.arc(x, y, 36, 0, 7); g.fill(); g.fillStyle = '#26262e'; g.beginPath(); g.arc(x, y, 27, 0, 7); g.fill();}});
  const side = M(0x6b4fa0, {roughness: 0.6}); add(CAKE, rb(0.11, 0.07, 0.11, 0.003), [side, side, M(0xffffff, {map: top, roughness: 0.6}), side, side, side], 0, 0.035, 0);
  add(CAKE, new THREE.CylinderGeometry(0.0012, 0.0012, 0.03, 8).rotateZ(PI / 2), M(0x3f8a52), -0.07, 0.004, 0.035);}
// Böller-Packung
const BPACK = grp(S, -0.29, 0, -0.49);
add(BPACK, rb(0.1, 0.014, 0.065, 0.003), topBox(0, 0, 0, tex(800, 520, (g, w, h) => {g.fillStyle = '#f2c94c'; g.fillRect(0, 0, w, h); g.fillStyle = '#e5a92e';
  g.beginPath(); for (let k = 0; k < 24; k++) {const r = k % 2 ? 90 : 250, a = k * PI / 12; g.lineTo(w * 0.78 + Math.cos(a) * r, h * 0.42 + Math.sin(a) * r);} g.fill();
  T2(g, 'BÖLLER', 52, h * 0.36, '900 120px "Inter Tight"', '#1d2a5c', 'left'); T2(g, '20 Stück · Kategorie F2', 56, h * 0.64, '600 44px Poppins', '#1d2a5c', 'left'); T2(g, 'CE  ·  ab 18 Jahren', 56, h * 0.86, '700 38px Poppins', '#1d2a5c', 'left');}), M(0xe0b43e)), 0, 0.007, 0);
// Feuerzeug
const LIGHT = grp(S, -0.19, 0, -0.5, PI / 2);
add(LIGHT, rb(0.022, 0.012, 0.064, 0.004), M(0x86b4ee, {roughness: 0.35}), 0, 0.006, 0.006); add(LIGHT, rb(0.022, 0.013, 0.014, 0.002), M(0xc9ced6, {roughness: 0.25, metalness: 0.9}), 0, 0.0065, -0.033);
{const wheelT = tex(64, 256, g => {g.fillStyle = '#5a5a66'; g.fillRect(0, 0, 64, 256); g.fillStyle = '#2f2f38'; for (let y = 0; y < 256; y += 12) g.fillRect(0, y, 64, 5);}); add(LIGHT, new THREE.CylinderGeometry(0.0042, 0.0042, 0.011, 24).rotateZ(PI / 2), M(0xffffff, {map: wheelT, roughness: 0.5, metalness: 0.6}), 0, 0.0145, -0.036);
  add(LIGHT, rb(0.012, 0.003, 0.008, 0.001), M(0x2a2f45, {roughness: 0.5}), 0, 0.0128, -0.026); add(LIGHT, rb(0.012, 0.0006, 0.034, 0.002), M(0xd6ecff, {roughness: 0.15, transparent: true, opacity: 0.6}), 0, 0.0122, 0.01, false);}
// Wunderkerzen-Packung (hochkant)
const SPARK = grp(S, -0.465, 0, -0.27);
add(SPARK, rb(0.035, 0.006, 0.2, 0.002), topBox(0, 0, 0, tex(176, 1000, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, '#c9ced8'); gr.addColorStop(0.5, '#f4f6fa'); gr.addColorStop(1, '#b8beca'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = '#d9a63a'; for (let i = 0; i < 7; i++) star(g, w / 2, 90 + i * 30, 10, 4); g.save(); g.translate(w / 2, h * 0.5); g.rotate(-PI / 2); T2(g, 'WUNDERKERZEN', 0, 0, '800 56px "Inter Tight"', '#1d2a5c'); g.restore();}), M(0xd5d9e1)), 0, 0.003, 0);
// Sektflasche (liegt quer)
const BOTTLE = grp(S, -0.48, 0.03, -0.085);
{const prof = [[0, 0], [0.028, 0], [0.03, 0.005], [0.03, 0.148], [0.026, 0.172], [0.0145, 0.198], [0.0125, 0.234], [0.0138, 0.238], [0.0118, 0.242], [0, 0.242]].map(p => new THREE.Vector2(...p));
  add(BOTTLE, new THREE.LatheGeometry(prof, 48).rotateZ(-PI / 2), M(0x2e6b46, {roughness: 0.2, metalness: 0.1}));
  const foil = [[0, 0.244], [0.0141, 0.243], [0.0141, 0.222], [0.0158, 0.196], [0.0175, 0.188], [0.0172, 0.186]].map(p => new THREE.Vector2(...p)); add(BOTTLE, new THREE.LatheGeometry(foil, 48).rotateZ(-PI / 2), M(0xd8b252, {roughness: 0.3, metalness: 0.8}));
  const lab = tex(1024, 384, (g, w, h) => {g.fillStyle = '#efe3c4'; g.fillRect(0, 0, w, h); g.fillStyle = '#c9a24a'; g.fillRect(0, 14, w, 8); g.fillRect(0, h - 22, w, 8);
    for (let i = 0; i < 4; i++) {g.save(); g.translate((i + 0.5) * w / 4, h / 2); g.rotate(-PI / 2); T2(g, 'SEKT', 0, 0, '800 92px "Inter Tight"', '#1d2a44'); g.restore();}});
  lab.wrapS = THREE.RepeatWrapping; const lm = add(BOTTLE, new THREE.CylinderGeometry(0.0304, 0.0304, 0.07, 48, 1, true).rotateZ(-PI / 2), M(0xffffff, {map: lab, roughness: 0.7}), 0.085, 0, 0); lm.rotation.x = -PI / 4;}
// Geldscheine (20 € unten, 50 € oben)
const noteTex = (val, col, col2) => tex(1120, 616, (g, w, h) => {g.fillStyle = col; g.fillRect(0, 0, w, h); g.fillStyle = col2; g.beginPath(); g.ellipse(w * 0.62, h * 0.55, 230, 200, 0, 0, 7); g.fill();
  g.strokeStyle = 'rgba(255,255,255,0.35)'; g.lineWidth = 6; for (let i = 0; i < 5; i++) {g.beginPath(); g.arc(w * 0.62, h * 1.05, 150 + i * 40, PI * 1.05, PI * 1.95); g.stroke();}
  g.fillStyle = 'rgba(255,255,255,0.75)'; for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2; star(g, w * 0.2 + Math.cos(a) * 70, h * 0.36 + Math.sin(a) * 70, 11, 4.5);}
  T2(g, val, w * 0.07, h * 0.82, '900 150px "Inter Tight"', 'rgba(255,255,255,0.92)', 'left'); T2(g, val, w * 0.93, h * 0.16, '800 96px "Inter Tight"', 'rgba(255,255,255,0.85)', 'right'); T2(g, 'EURO', w * 0.2, h * 0.58, '700 52px Poppins', 'rgba(255,255,255,0.85)');});
const NOTES = grp(S, -0.13, 0, -0.07);
{const p = M(0xf0e6d4); const n20 = add(NOTES, new THREE.BoxGeometry(0.133, 0.0005, 0.072), [p, p, M(0xffffff, {map: noteTex('20', '#3f6fb0', '#5f8ccc'), roughness: 0.8}), p, p, p], -0.005, 0.00025, -0.004); n20.rotation.y = 0.12;
  const n50 = add(NOTES, new THREE.BoxGeometry(0.14, 0.0005, 0.077), [p, p, M(0xffffff, {map: noteTex('50', '#d98a3a', '#e9a85e'), roughness: 0.8}), p, p, p], 0.004, 0.0009, 0.004); n50.rotation.y = -0.05;}
// Kassenbon rollt sich nach unten aus
const RC = {x: -0.08, z0: -0.555, w: 0.07, L: 0.2333};   // 6000 Pixel pro Meter, 420 × 1400
// Kassenbon: die Haken kommen nacheinander, die Summe zählt hoch (der Bon wird neu gezeichnet, wenn sich etwas ändert)
const RCITEMS = ['Raketen', 'Batterien', 'Böller', 'Fontänen', 'Wunderkerzen', 'Knallerbsen'];
function drawRC(g, w, h, nChk, sum) {g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, w, h); g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); const L = (s, y, f = '500 30px Poppins', a = 'center', x = w / 2, c = '#2a2a32') => T2(g, s, x, y, f, c, a);
  L('SILVESTER', 90, '800 56px "Inter Tight"'); L('Jahreswechsel 2025/26', 150); L('Deutschland', 190); L('Verkauf 29.–31.12.2025', 228, '500 24px Poppins', 'center', w / 2, '#6a6a72');
  const dl = y => {g.setLineDash([10, 8]); g.strokeStyle = '#8b8b93'; g.lineWidth = 3; g.beginPath(); g.moveTo(30, y); g.lineTo(w - 30, y); g.stroke(); g.setLineDash([]);};
  dl(262); RCITEMS.forEach((s, i) => {const y = 332 + i * 62; L(s, y, '500 32px Poppins', 'left', 40); g.strokeStyle = '#b9b6ae'; g.lineWidth = 2.5; g.strokeRect(w - 70, y - 16, 32, 32);
    if (i < nChk) {g.strokeStyle = '#2a2a32'; g.lineWidth = 5; g.beginPath(); g.moveTo(w - 64, y); g.lineTo(w - 56, y + 9); g.lineTo(w - 40, y - 12); g.stroke();}});
  dl(732); L('SUMME', 812, '800 44px "Inter Tight"', 'left', 40); {const st = sum.toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2}) + ' €'; g.font = '800 44px "Inter Tight"'; const fs = Math.min(44, Math.floor(44 * (w - 70) / g.measureText(st).width)); L(st, 892, `800 ${fs}px "Inter Tight"`, 'right', w - 30);} dl(962);
  L('Quelle: Verband der', 1022, '500 26px Poppins', 'center', w / 2, '#6a6a72'); L('pyrotechnischen Industrie', 1058, '500 26px Poppins', 'center', w / 2, '#6a6a72');
  for (let i = 0; i < 46; i++) {g.fillStyle = '#2a2a32'; g.fillRect(40 + i * 7.5, 1132, (i * 7) % 3 + 2, 120);} L('Frohes neues Jahr!', 1312, '600 30px Poppins');
  g.globalCompositeOperation = 'destination-out'; for (let x = 0; x < w; x += 14) {g.beginPath(); g.moveTo(x, h); g.lineTo(x + 7, h - 10); g.lineTo(x + 14, h); g.fill();} g.globalCompositeOperation = 'source-over';}
const RCT = tex(420, 1400, (g, w, h) => drawRC(g, w, h, 0, 0)); let RCSTATE = '0|0';
function rcState(v) {const n = Math.max(0, Math.min(6, Math.floor((v - 6.0) / 0.25) + 1)), sum = Math.round(192e6 * eo(seg(v, 7.7, 9.3)) / 1e4) * 1e4, key = n + '|' + sum;
  if (key !== RCSTATE) {RCSTATE = key; const c = RCT.image; drawRC(c.getContext('2d'), c.width, c.height, n, sum); RCT.needsUpdate = true;}}
// Stempel des Branchenverbands auf dem Bon (blau und gold, nicht rot)
const STAMP = (() => {const t = tex(600, 290, (g, w, h) => {g.translate(w / 2, h / 2); g.strokeStyle = '#2b4a9a'; g.lineWidth = 12; g.beginPath(); g.roundRect(-w / 2 + 10, -h / 2 + 10, w - 20, h - 20, 26); g.stroke(); g.lineWidth = 4; g.beginPath(); g.roundRect(-w / 2 + 28, -h / 2 + 28, w - 56, h - 56, 16); g.stroke();
    T2(g, 'VPI', 0, -22, '900 110px "Inter Tight"', '#2b4a9a'); T2(g, 'Angabe der Branche', 0, 70, '700 40px Poppins', '#2b4a9a'); g.fillStyle = '#d9a63a'; for (const sx of [-1, 1]) star(g, sx * 200, -24, 20, 8);
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 1400; i++) {g.fillStyle = `rgba(0,0,0,${0.25 + R() * 0.6})`; g.beginPath(); g.arc(R() * w, R() * h, 0.8 + R() * 3, 0, 7); g.fill();}});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.058, 0.028).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, opacity: 0, roughness: 0.8, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3}));
  m.position.set(RC.x + 0.002, 0.0009, RC.z0 + 1190 / 6000); m.rotation.y = 0.18; m.receiveShadow = true; S.add(m); return m;})();
const RCM = add(S, new THREE.PlaneGeometry(RC.w, RC.L).rotateX(-PI / 2).translate(0, 0, RC.L / 2), M(0xffffff, {map: RCT, roughness: 0.85, transparent: true, polygonOffset: true, polygonOffsetFactor: -1}), RC.x, 0.0005, RC.z0, false);
const ROLL = add(S, new THREE.CylinderGeometry(1, 1, RC.w + 0.002, 32).rotateZ(PI / 2), M(0xf3f1ea, {roughness: 0.8}), RC.x, 0, RC.z0);
const RCS = [3.3, 5.5];   // Bon rollt aus, während die Kamera heranfährt

// ------------------------------------------------------------------ Station B: fünf Papierfiguren und je 2,30 €
const B = {x: 0.27, z: -0.3}, FEET = -0.2;
const SKIN = M(0xf0d3b8, {roughness: 0.8});
function mkFig(x, hgt, col, kind) {const G = grp(S, x, 0, FEET), m = M(col, {roughness: 0.85}), th = 0.0018, k = hgt, hr = 0.11 * k;
  const part = (sh, mat, y = 0) => add(G, flat(sh, th), mat, 0, y, 0);
  if (kind === 'baby') {part(rrS(-0.2 * k, 0, 0.4 * k, 0.62 * k, 0.16 * k), m); part(rrS(-0.34 * k, 0.22 * k, 0.68 * k, 0.12 * k, 0.06 * k), m, 0.0005);
    part(circS(0, 0.74 * k, 0.16 * k), SKIN, 0.0003); part(circS(0, 0.66 * k, 0.035 * k), M(0x9fd3c7), 0.0022); add(G, flat(circS(0, 0.66 * k, 0.018 * k), 0.0004), M(0xf4f1e8), 0, 0.0041, 0, false);
  face(G, 0, 0.74 * k, 0.16 * k, 'baby'); part(circS(0, 0.9 * k, 0.045 * k), M(0xb07a4a), 0.0001);
    // Kapselgehörschutz (Silvester ist laut): zwei Mint-Kapseln und ein Bügel über dem Kopf
    {const cy = 0.74 * k, ro = 0.16 * k + 0.0042, ri = ro - 0.0022, band = new THREE.Shape(); band.absarc(0, cy, ro, 0, PI, false); band.absarc(0, cy, ri, PI, 0, true);
      add(G, flat(band, 0.0004), M(0x7fbfb1, {roughness: 0.5}), 0, 0.0026, 0, false); for (const sx of [-1, 1]) add(G, flat(circS(sx * (0.16 * k + 0.0012), cy, 0.0045), 0.0012), M(0x9fd3c7, {roughness: 0.45}), 0, 0.0022, 0);}
    G.userData.w = 0.68 * k; return G;}
  const dress = kind === 'mum' || kind === 'oma', bw = 0.26 * k, by = 0.4 * k, bh = 0.36 * k;
  if (dress) {const s = new THREE.Shape(); s.moveTo(-bw / 2, by + bh); s.lineTo(bw / 2, by + bh); s.lineTo(bw * 0.78, by - 0.08 * k); s.lineTo(-bw * 0.78, by - 0.08 * k); s.closePath(); part(s, m);}
  else part(rrS(-bw / 2, by, bw, bh, 0.05 * k), m);
  const legC = kind === 'dad' ? M(0x5f729e) : kind === 'kid' ? M(0x6d80a6) : SKIN;
  part(rrS(-bw / 2 + 0.01 * k, 0, 0.1 * k, by + 0.02 * k, 0.04 * k), legC, -0.0002); part(rrS(bw / 2 - 0.11 * k, 0, 0.1 * k, by + 0.02 * k, 0.04 * k), legC, -0.0002);
  part(rrS(-bw / 2 - 0.085 * k, by + 0.06 * k, 0.08 * k, bh - 0.04 * k, 0.04 * k), m, -0.0001); part(rrS(bw / 2 + 0.005 * k, by + 0.06 * k, 0.08 * k, bh - 0.04 * k, 0.04 * k), m, -0.0001);
  part(circS(0, by + bh + hr + 0.015 * k, hr), SKIN, 0.0002);
  if (kind === 'oma') {part(circS(0, by + bh + 2 * hr + 0.03 * k, 0.055 * k), M(0xc9c9cf), 0.0004); part(rrS(bw / 2 + 0.088 * k, 0, 0.03 * k, by + 0.22 * k, 0.015 * k), M(0x7a5a3e), 0.0001);}
  if (kind === 'mum') part(rrS(-hr - 0.02 * k, by + bh + 0.02 * k, 2 * hr + 0.04 * k, hr * 1.4, hr), M(0x6b4a2e), -0.0003);
  const hy = by + bh + hr + 0.015 * k; face(G, 0, hy, hr, kind);
  if (kind === 'dad') {part(circS(0, hy + 0.028 * k, hr * 1.03), M(0x4a3426), -0.0004); const t = new THREE.Shape(); t.moveTo(-0.014 * k, by + bh - 0.004 * k); t.lineTo(0.014 * k, by + bh - 0.004 * k); t.lineTo(0.008 * k, by + bh * 0.45); t.lineTo(0, by + bh * 0.38); t.lineTo(-0.008 * k, by + bh * 0.45); t.closePath(); part(t, M(0x23365e), 0.0003);}
  if (kind === 'kid') {const t = new THREE.Shape(), b0 = hy + hr * 0.62; t.moveTo(-0.07 * k, b0); t.lineTo(0.07 * k, b0); t.lineTo(0.01 * k, b0 + 0.19 * k); t.closePath(); part(t, M(0xf2c94c), 0.0004);
    for (const u of [0.3, 0.6]) {const st = new THREE.Shape(), y0 = b0 + u * 0.19 * k, hw = 0.07 * k * (1 - u); st.moveTo(-hw - 0.006 * k, y0); st.lineTo(hw + 0.006 * k, y0); st.lineTo(hw - 0.004 * k, y0 + 0.025 * k); st.lineTo(-hw + 0.004 * k, y0 + 0.025 * k); st.closePath(); add(G, flat(st, 0.0003), M(0x3d7bd9), 0, 0.0022, 0, false);}
    add(G, flat(circS(0.01 * k, b0 + 0.19 * k, 0.025 * k), 0.0018), M(0xf4f1e8), 0, 0.0005, 0);}
  if (kind === 'mum') for (const sx of [-1, 1]) add(G, flat(circS(sx * hr * 0.98, hy - hr * 0.25, 0.012 * k), 0.0004), M(0xe2b84a, {metalness: 0.6, roughness: 0.3}), 0, 0.0021, 0, false);
  // Schuhe an allen Beinen
  for (const lx of [-bw / 2 + 0.06 * k, bw / 2 - 0.06 * k]) part(rrS(lx - 0.06 * k, -0.012 * k, 0.12 * k, 0.045 * k, 0.02 * k), M(0x2a2f45, {roughness: 0.6}), 0.0002);
  // Knöpfe: Hemd beim Vater, Strickjacke bei der Oma
  if (kind === 'dad' || kind === 'oma') for (let i = 0; i < 3; i++) add(G, flat(circS(kind === 'dad' ? 0.03 * k : 0, by + bh * (0.22 + i * 0.25), 0.0018), 0.0003), M(kind === 'dad' ? 0xe9edf5 : 0xf2e6c8), 0, 0.0021, 0, false);
  // das Kind hält eine brennende Wunderkerze, die Mutter ein Sektglas
  if (kind === 'kid') {const sx = bw / 2 + 0.045 * k; part(rrS(sx - 0.0006, by + 0.05 * k, 0.0012, 0.58 * k, 0.0005), M(0x9aa0ad, {roughness: 0.5}), 0.0012); const st = new THREE.Shape(), cy = by + 0.05 * k + 0.6 * k;
    for (let j = 0; j < 16; j++) {const r = j % 2 ? 0.0032 : 0.0085, a = j * PI / 8; j ? st.lineTo(sx + Math.cos(a) * r, cy + Math.sin(a) * r) : st.moveTo(sx + Math.cos(a) * r, cy + Math.sin(a) * r);} st.closePath();
    add(G, flat(st, 0.0004), M(0xf6e7a6, {emissive: 0xffd98a, emissiveIntensity: 0.6, roughness: 0.4}), 0, 0.0016, 0, false);}
  if (kind === 'mum') {const gx = bw / 2 + 0.045 * k, y0 = by + 0.045 * k, gl = M(0xe6f0ff, {roughness: 0.15, transparent: true, opacity: 0.85}); part(rrS(gx - 0.005, y0, 0.01, 0.0016, 0.0008), gl, 0.0012); part(rrS(gx - 0.0007, y0, 0.0014, 0.02, 0.0006), gl, 0.0012);
    const bowl = new THREE.Shape(); bowl.moveTo(gx - 0.0035, y0 + 0.02); bowl.lineTo(gx + 0.0035, y0 + 0.02); bowl.lineTo(gx + 0.0045, y0 + 0.042); bowl.lineTo(gx - 0.0045, y0 + 0.042); bowl.closePath(); add(G, flat(bowl, 0.0005), gl, 0, 0.0012, 0, false);
    const fz = new THREE.Shape(); fz.moveTo(gx - 0.0034, y0 + 0.021); fz.lineTo(gx + 0.0034, y0 + 0.021); fz.lineTo(gx + 0.0041, y0 + 0.036); fz.lineTo(gx - 0.0041, y0 + 0.036); fz.closePath(); add(G, flat(fz, 0.0003), M(0xf2d27a, {roughness: 0.3}), 0, 0.0018, 0, false);}
  G.userData.w = bw + 0.18 * k; return G;}
// Gesicht aus winzigen Papierpunkten: Augen, Lächeln, rote Wangen fehlen bewusst (Rot nur für den roten Faden), Oma mit Brille
function face(G, x, hy, r, kind) {const dk = M(0x2a2733, {roughness: 0.6}), y = 0.0021, th = 0.0003;
  const dot = (dx, dy, rr, m = dk) => add(G, flat(circS(x + dx, hy + dy, rr), th), m, 0, y, 0, false);
  const ey = kind === 'baby' ? 0.18 * r : 0.14 * r, ex = kind === 'baby' ? 0.36 * r : 0.34 * r;
  dot(-ex, ey, 0.1 * r); dot(ex, ey, 0.1 * r);
  if (kind !== 'baby') {const m = new THREE.Shape(), cy = hy - 0.02 * r; m.absarc(x, cy, 0.44 * r, -PI * 0.8, -PI * 0.2, false); m.absarc(x, cy, 0.32 * r, -PI * 0.2, -PI * 0.8, true); add(G, flat(m, th), dk, 0, y, 0, false);}
  const blush = M(0xf0b9a8, {roughness: 0.8}); dot(-0.56 * r, -0.12 * r, 0.12 * r, blush); dot(0.56 * r, -0.12 * r, 0.12 * r, blush);
  if (kind === 'oma') {const gl = M(0x4a4a55, {roughness: 0.4, metalness: 0.4}); for (const sx of [-1, 1]) {const ring = circS(x + sx * ex, hy + ey, 0.26 * r); ring.holes.push(new THREE.Path().absarc(x + sx * ex, hy + ey, 0.19 * r, 0, PI * 2, true)); add(G, flat(ring, th), gl, 0, y + 0.0001, 0, false);}
    add(G, flat(rrS(x - ex + 0.24 * r, hy + ey - 0.02 * r, 2 * ex - 0.48 * r, 0.05 * r, 0.02 * r), th), gl, 0, y + 0.0001, 0, false);}}
const FIGS = [[0.08, 0.085, 0xf3c6d3, 'baby'], [0.172, 0.13, 0x9fd3c7, 'kid'], [0.266, 0.185, 0xf2b880, 'mum'], [0.366, 0.205, 0x8fb3e8, 'dad'], [0.462, 0.18, 0xc9b6e4, 'oma']].map(([x, h, c, k], i) => ({G: mkFig(x, h, c, k), x, t0: TL.s3 + 0.05 + i * 0.16}));
const coinTex = (outer, inner, txt, sub) => tex(256, 256, (g, w, h) => {g.fillStyle = outer; g.beginPath(); g.arc(128, 128, 128, 0, 7); g.fill(); if (inner) {g.fillStyle = inner; g.beginPath(); g.arc(128, 128, 92, 0, 7); g.fill();}
  g.strokeStyle = 'rgba(0,0,0,0.18)'; g.lineWidth = 4; g.beginPath(); g.arc(128, 128, 120, 0, 7); g.stroke(); g.fillStyle = 'rgba(60,40,10,0.45)'; for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2; star(g, 128 + Math.cos(a) * (inner ? 108 : 104), 128 + Math.sin(a) * (inner ? 108 : 104), 7, 3);}
  T2(g, txt, 128, 118, '800 96px "Inter Tight"', 'rgba(60,40,10,0.7)'); T2(g, sub, 128, 186, '700 28px Poppins', 'rgba(60,40,10,0.6)');});
const COINT = {e2: coinTex('#cfd4db', '#d9b35a', '2', 'EURO'), c20: coinTex('#d4a84a', null, '20', 'CENT'), c10: coinTex('#d8ae52', null, '10', 'CENT')};
const coin = (r, th, map, x, z) => {const side = M(0xc9a24a, {roughness: 0.35, metalness: 0.8}); const m = add(S, new THREE.CylinderGeometry(r, r, th, 48), [side, M(0xffffff, {map, roughness: 0.35, metalness: 0.6}), side], x, th / 2, z); m.rotation.y = PI / 2; return m;};
const COINS = []; FIGS.forEach((f, i) => {const z = FEET + 0.042, t = TL.s3 + 1.6 + i * 0.22;
  COINS.push({m: coin(0.0129, 0.0022, COINT.e2, f.x - 0.012, z), t}, {m: coin(0.0111, 0.0021, COINT.c20, f.x + 0.018, z - 0.006), t: t + 0.07}, {m: coin(0.0099, 0.0019, COINT.c10, f.x + 0.014, z + 0.019), t: t + 0.14});});

// ------------------------------------------------------------------ Station C: drei Raketen als Balken
const C = {x: -0.27, z: 0.33}, BASE = 0.53;
const BARS = [[180, '2023/24', RK[1]], [197, '2024/25', RK[1]], [192, '2025/26', RK[2]]].map(([v, yr, c], i) => {const x = -0.41 + i * 0.14, s = v / 197 * 1.1, G = mkRocket(S, ...c, x - 0.002, BASE, s);
  const head = BASE - ROCKET_L * s, red = i === 2;
  const tag = card(S, 0.086, 0.034, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); T2(g, `${v} Mio. €`, w / 2, h / 2 + 3, '800 50px "Inter Tight"', red ? REDS : '#1d2a44');}, x, head - 0.035);
  const yt = card(S, 0.07, 0.024, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); T2(g, yr, w / 2, h / 2 + 2, '700 46px Poppins', '#4a4a55');}, x, BASE + 0.03);
  return {G, tag, yt, v, t0: [TL.s4 + 1.3, TL.s4 + 0.35, TL.s4 + 2.3][i]};});
const BASEL = add(S, new THREE.BoxGeometry(0.4, 0.0006, 0.0025), M(0xe9e6de, {roughness: 0.8}), C.x, 0.0003, BASE + 0.008, false);
const RECORD = (() => {const sh = new THREE.Shape(); for (let k = 0; k < 10; k++) {const r = k % 2 ? 0.009 : 0.0204, a = k * PI / 5 + PI / 2; k ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r);} sh.closePath();
  const t = BARS[1].tag.position; return add(S, flat(sh, 0.0012), M(0xf2c14e, {roughness: 0.35, metalness: 0.4, emissive: 0xffd36a, emissiveIntensity: 0}), t.x + 0.06, 0.0008, t.z - 0.016);})();
const RECT0 = TL.s4 + 3.3;

// ------------------------------------------------------------------ Station D: Karton mit 99 Böllern
const D = {x: 0.27, z: 0.32}, SLOT = 0.026, NIN = 0.13;
const BOXG = grp(S, D.x, 0, D.z);
{const cb = M(0xb8875a, {roughness: 0.85}), cbi = M(0x9a6c45, {roughness: 0.9}); add(BOXG, new THREE.BoxGeometry(2 * NIN, 0.003, 2 * NIN), cbi, 0, 0.0015, 0, false);
  for (const [w, d, x, z] of [[2 * NIN + 0.012, 0.006, 0, -NIN - 0.003], [2 * NIN + 0.012, 0.006, 0, NIN + 0.003], [0.006, 2 * NIN, -NIN - 0.003, 0], [0.006, 2 * NIN, NIN + 0.003, 0]]) add(BOXG, new THREE.BoxGeometry(w, 0.045, d), cb, x, 0.0225, z);}
const BOL = (() => {const n = 100, body = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0095, 0.0095, 0.018, 24).rotateZ(PI / 2), M(0xffffff, {roughness: 0.6}), n),
    fuse = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0009, 0.0009, 0.005, 6).rotateZ(PI / 2), M(0x3f8a52), n), band = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.0097, 0.0097, 0.004, 24).rotateZ(PI / 2), M(0x1d2a5c, {roughness: 0.5}), n);
  const cols = ['#f2c94c', '#3d7bd9', '#f4f1e8', '#3aa57a'], list = [];
  for (let r = 0; r < 10; r++) for (let c = 0; c < 10; c++) {const out = r === 9 && c === 9; list.push({x: out ? 0.442 : D.x + (c - 4.5) * SLOT - 0.0025, z: out ? 0.445 : D.z + (r - 4.5) * SLOT, y: out ? 0.0095 : 0.003 + 0.0095, t0: out ? TL.s5 + 1.9 : TL.s5 + 0.3 + (r + c) * 0.045, out});
    body.setColorAt(r * 10 + c, new THREE.Color(cols[(r * 3 + c) % 4]));}
  for (const m of [body, fuse, band]) {m.castShadow = m.receiveShadow = true; m.frustumCulled = false; S.add(m);} return {body, fuse, band, list};})();
const SLOTGONE = dashed(S, 0.03, 0.03, [[-0.0115, -0.0115], [0.0115, -0.0115], [0.0115, 0.0115], [-0.0115, 0.0115]], D.x + 4.5 * SLOT, D.z + 4.5 * SLOT);
SLOTGONE.position.y = 0.0032;
const LABEL = card(S, 0.17, 0.036, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); for (let x = -h; x < w; x += 46) {g.fillStyle = '#3d7bd9'; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 20, 0); g.lineTo(x + 20 + h * 0.3, h * 0.3); g.lineTo(x + h * 0.3, h * 0.3); g.fill();}
  T2(g, 'HERKUNFT: CHINA', w / 2, h * 0.64, '800 54px "Inter Tight"', '#1d2a44');}, D.x, 0.497);
const ONE = card(S, 0.044, 0.02, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); T2(g, '1 %', w / 2, h / 2 + 2, '800 44px "Inter Tight"', '#1d2a44');}, 0.457, 0.412);

// ------------------------------------------------------------------ mehr Details (Wunsch 08.12.2026: „brauche viel mehr Details“)
// Preis-Aufkleber auf dem Einkauf
const sticker = (par, txt, x, y, z, ry = 0, col = '#f6c445', w = 0.036, d = 0.018) => {const t = tex(288, 144, (g, cw, ch) => {g.fillStyle = col; g.beginPath(); g.roundRect(2, 2, cw - 4, ch - 4, 30); g.fill();
    g.strokeStyle = 'rgba(29,42,68,0.35)'; g.lineWidth = 3; g.setLineDash([8, 6]); g.beginPath(); g.roundRect(11, 11, cw - 22, ch - 22, 22); g.stroke(); g.setLineDash([]); T2(g, txt, cw / 2, ch / 2 + 4, '800 64px "Inter Tight"', '#1d2a44');});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -2})); m.position.set(x, y, z); m.rotation.y = ry; m.receiveShadow = true; par.add(m); return m;};
sticker(CAKE, '24,99 €', 0.03, 0.0706, 0.04, 0.12); sticker(BPACK, '6,99 €', 0.033, 0.0143, -0.016, -0.1); sticker(SPARK, '1,99 €', 0.0, 0.0062, 0.075, PI / 2, '#f6c445', 0.032, 0.016);
// Station C: gestricheltes Raster mit Werten (aufs Papier gedruckt, die Raketen liegen darüber)
const GRID = (() => {const x0 = -0.5, x1 = -0.06, z0 = BASE - 0.33, z1 = BASE + 0.005, w = x1 - x0, d = z1 - z0, px = 3000;
  const t = tex(Math.round(w * px), Math.round(d * px), (g, cw, ch) => {const Z = z => (z - z0) / d * ch, X = x => (x - x0) / w * cw;
    for (const val of [50, 100, 150]) {const z = BASE - ROCKET_L * val / 197 * 1.1; g.strokeStyle = 'rgba(214,224,255,0.36)'; g.lineWidth = 3; g.setLineDash([14, 10]); g.beginPath(); g.moveTo(X(-0.452), Z(z)); g.lineTo(X(x1), Z(z)); g.stroke(); g.setLineDash([]);}});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, opacity: 0, roughness: 0.9, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1}));
  m.position.set((x0 + x1) / 2, 0.0002, (z0 + z1) / 2); m.receiveShadow = true; S.add(m); return m;})();
// Station D: Pappgitter im Karton (zwischen den Böllern) und Versandetikett statt schlichtem Schild
{const dv = M(0xa9794e, {roughness: 0.9}); for (let k = 1; k < 10; k++) {const off = (k - 5) * SLOT; add(BOXG, new THREE.BoxGeometry(0.0012, 0.02, 2 * NIN), dv, off, 0.013, 0); add(BOXG, new THREE.BoxGeometry(2 * NIN, 0.02, 0.0012), dv, 0, 0.013, off);}
  for (const [x, z, w, d] of [[0, -NIN - 0.003, 0.05, 0.0068], [0, NIN + 0.003, 0.05, 0.0068]]) add(BOXG, new THREE.BoxGeometry(w, 0.0005, d), M(0xd9c7a0, {roughness: 0.35, transparent: true, opacity: 0.85}), x, 0.0453, z, false);}
LABEL.material[2].map = tex(Math.round(0.17 * 3200), Math.round(0.036 * 3200), (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); g.fillStyle = '#3d7bd9'; g.fillRect(0, 0, w, 12);
  T2(g, 'HERKUNFT: CHINA', 18, h * 0.42, '800 42px "Inter Tight"', '#1d2a44', 'left'); T2(g, 'Ningbo nach Hamburg · Kat. F2', 20, h * 0.79, '600 21px Poppins', '#4a4a56', 'left');
  for (let i = 0; i < 34; i++) {g.fillStyle = '#1d2a44'; g.fillRect(w - 150 + i * 4, 24, (i * 7) % 3 + 1, h - 44);}}); LABEL.material[2].map.colorSpace = THREE.SRGBColorSpace;

// Wimpelkette über den Figuren (flach aufs Papier gelegt, leicht durchhängend)
const GX = 0.27, GZ = -0.455, GARL = grp(S, GX, 0, GZ);   // Gruppe in der Mitte der Kette, damit sie beim Aufploppen an ihrem Platz wächst
{const zc = x => -0.46 + 0.012 * (1 - ((x - 0.27) / 0.22) ** 2), cur = new THREE.CatmullRomCurve3([...Array(23)].map((_, i) => {const x = 0.05 + i * 0.02; return V3(x - GX, 0.0007, zc(x) - GZ);}));
  add(GARL, new THREE.TubeGeometry(cur, 80, 0.0006, 6, false), M(0xe9edf5, {roughness: 0.6}));
  const PC = ['#f2c94c', '#8fb3e8', '#9fd3c7', '#f3c6d3', '#c9b6e4', '#f4f1e8'];
  for (let i = 0; i < 11; i++) {const x = 0.07 + i * 0.04, z = zc(x), t = new THREE.Shape(); t.moveTo(-0.014, 0); t.lineTo(0.014, 0); t.lineTo(0, -0.022); t.closePath();
    add(GARL, flat(t, 0.0006), M(PC[i % PC.length], {roughness: 0.7}), x - GX, 0.0002, z - GZ);}}
// Containerschiff „Ningbo nach Hamburg“ fährt neben dem Karton nach unten (Bug zeigt Richtung Hamburg)
const SHIP = grp(S, 0.465, 0, 0.28);
{const hw = 0.021, L = 0.18, hull = new THREE.Shape(); hull.moveTo(-hw, L / 2); hull.lineTo(hw, L / 2); hull.lineTo(hw, -L / 2 + 0.05); hull.quadraticCurveTo(hw * 0.85, -L / 2 + 0.012, 0, -L / 2); hull.quadraticCurveTo(-hw * 0.85, -L / 2 + 0.012, -hw, -L / 2 + 0.05); hull.closePath();
  add(SHIP, flat(hull, 0.011), M(0x5b8bd9, {roughness: 0.5}));
  const di = 0.0035, deck = new THREE.Shape(); deck.moveTo(-hw + di, L / 2 - di); deck.lineTo(hw - di, L / 2 - di); deck.lineTo(hw - di, -L / 2 + 0.05); deck.quadraticCurveTo(hw * 0.65, -L / 2 + 0.018, 0, -L / 2 + 0.01); deck.quadraticCurveTo(-hw * 0.65, -L / 2 + 0.018, -hw + di, -L / 2 + 0.05); deck.closePath();
  add(SHIP, flat(deck, 0.0006), M(0x34508a, {roughness: 0.7}), 0, 0.011, 0);
  const CC = ['#f2c94c', '#9fd3c7', '#f3c6d3', '#f4f1e8', '#c9b6e4', '#8fb3e8', '#f2b880'];
  for (let r = 0; r < 6; r++) for (let c = 0; c < 3; c++) add(SHIP, new THREE.BoxGeometry(0.0098, 0.007 + ((r * 3 + c) % 3) * 0.0015, 0.0165), M(CC[(r * 5 + c * 3) % CC.length], {roughness: 0.6}), (c - 1) * 0.0112, 0.0116 + 0.0035 + ((r * 3 + c) % 3) * 0.00075, -0.044 + r * 0.0182);
  add(SHIP, new THREE.BoxGeometry(0.036, 0.016, 0.014), M(0xf4f1e8, {roughness: 0.6}), 0, 0.019, -0.072); add(SHIP, new THREE.BoxGeometry(0.034, 0.0015, 0.003), M(0x2a2f45), 0, 0.0272, -0.0665);
  add(SHIP, rb(0.012, 0.01, 0.008, 0.002), M(0xf2c94c, {roughness: 0.5}), 0, 0.03, -0.0815); add(SHIP, new THREE.BoxGeometry(0.012, 0.0006, 0.0025), M(0x2a2f45), 0, 0.0353, -0.0815);
  add(SHIP, new THREE.CylinderGeometry(0.0022, 0.0022, 0.002, 12), M(0xf4f1e8), 0, 0.0119, 0.074);}
// Wecker in der Tischmitte: läuft in der Gesamtansicht von 23:57 auf Mitternacht
const CLOCK = grp(S, 0.04, 0, 0.02);
const HANDS = {}, CLK0 = 29.3, CLK1 = 29.8, CLK2 = 32.4;
{const gold = M(0xf2c94c, {roughness: 0.45, metalness: 0.15}); add(CLOCK, new THREE.CylinderGeometry(0.07, 0.07, 0.022, 64), gold, 0, 0.011, 0);
  const ft = tex(512, 512, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.beginPath(); g.arc(256, 256, 256, 0, 7); g.fill(); g.strokeStyle = '#1d2a44';
    for (let i = 0; i < 60; i++) {const a = i / 60 * PI * 2, r0 = i % 5 ? 222 : 200; g.lineWidth = i % 5 ? 4 : 10; g.beginPath(); g.moveTo(256 + Math.sin(a) * r0, 256 - Math.cos(a) * r0); g.lineTo(256 + Math.sin(a) * 238, 256 - Math.cos(a) * 238); g.stroke();}
    [['12', 0], ['3', 3], ['6', 6], ['9', 9]].forEach(([t, k]) => {const a = k / 12 * PI * 2; T2(g, t, 256 + Math.sin(a) * 160, 262 - Math.cos(a) * 160, '800 70px "Inter Tight"', '#1d2a44');});});
  add(CLOCK, new THREE.CylinderGeometry(0.06, 0.06, 0.0012, 64), [M(0xf7f5ef), M(0xffffff, {map: ft, roughness: 0.5}), M(0xf7f5ef)], 0, 0.0226, 0);
  for (const sx of [-1, 1]) {const b = add(CLOCK, new THREE.SphereGeometry(0.017, 24, 16), gold, sx * 0.04, 0.018, -0.062); b.scale.y = 0.75;}
  add(CLOCK, new THREE.BoxGeometry(0.03, 0.004, 0.004), M(0xc9ced6, {metalness: 0.8, roughness: 0.3}), 0, 0.026, -0.074);
  const hand = (len, wd, col, y) => {const H = grp(CLOCK, 0, y, 0); add(H, new THREE.BoxGeometry(wd, 0.0012, len), M(col, {roughness: 0.4}), 0, 0, -len / 2 + 0.006); return H;};
  HANDS.h = hand(0.034, 0.0045, 0x1d2a44, 0.0242); HANDS.m = hand(0.05, 0.003, 0x1d2a44, 0.0256); HANDS.s = hand(0.054, 0.0013, 0x5b8bd9, 0.027);
  add(CLOCK, new THREE.CylinderGeometry(0.004, 0.004, 0.002, 20), M(0x1d2a44), 0, 0.0278, 0);}
// ------------------------------------------------------------------ Station E: Umfrage (Tortendiagramm), Umfragebogen, Abstimmungskarte (weiter unten, damit oben nichts von C und D angeschnitten ins Bild ragt)
const E = {x: 0, z: 1.03};
const PIE = {x: -0.12, z: 0.97, r: 0.088}, PIEF = [[0.69, '#f2c94c', '69 %', '#1d2a44'], [0.24, '#5b8bd9', '24 %', '#ffffff'], [0.07, '#c9ccd6', '7 %', '#1d2a44']];
const WEDGES = []; {let a = PI / 2; PIEF.forEach(([f, col, txt, tc], i) => {const a1 = a - f * 2 * PI, mid = (a + a1) / 2, sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(Math.cos(a) * PIE.r, Math.sin(a) * PIE.r); sh.absarc(0, 0, PIE.r, a, a1, true); sh.lineTo(0, 0);
  const G = grp(S, PIE.x, 0, PIE.z); add(G, flat(sh, 0.003), M(new THREE.Color(col), {roughness: 0.6}));
  const lr = f > 0.2 ? PIE.r * 0.56 : PIE.r * 0.8, lx = Math.cos(mid) * lr, lz = -Math.sin(mid) * lr, lw = f > 0.2 ? 0.05 : 0.03;
  const lt = tex(400, 200, (g, w, h) => T2(g, txt, w / 2, h / 2 + 6, `800 ${f > 0.2 ? 120 : 110}px "Inter Tight"`, tc));
  const L = new THREE.Mesh(new THREE.PlaneGeometry(lw, lw / 2).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: lt, transparent: true, roughness: 0.6, polygonOffset: true, polygonOffsetFactor: -2})); L.position.set(lx, 0.0031, lz); G.add(L);
  WEDGES.push({G, dx: Math.cos(mid), dz: -Math.sin(mid), t0: [33.95, 34.3, 34.6][i]}); a = a1;});}
// Legende: Breiten werden gemessen, damit nichts über den Kartenrand läuft
const fitF = (g, txt, wt, size, max) => {let s = size; do {g.font = `${wt} ${s}px Poppins`; if (g.measureText(txt).width <= max) break; s--;} while (s > 10); return `${wt} ${s}px Poppins`;};
const LEGEND = card(S, 0.22, 0.066, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); const items = ['69 % dafür', '24 % dagegen', '7 % weiß nicht'], pad = 26, sq = 28, gap = 10;
  const f = fitF(g, items.join(''), 600, 28, w - 2 * pad - 3 * (sq + gap) - 2 * 22); g.font = f; const ws = items.map(t => g.measureText(t).width), sp = (w - 2 * pad - ws.reduce((a, b) => a + b, 0) - 3 * (sq + gap)) / 2;
  let x = pad; items.forEach((t, i) => {g.fillStyle = PIEF[i][1]; g.beginPath(); g.roundRect(x, 34, sq, sq, 6); g.fill(); g.font = f; g.fillStyle = '#1d2a44'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(t, x + sq + gap, 50); x += sq + gap + ws[i] + sp;});
  g.fillStyle = '#d8d4ca'; g.fillRect(pad, 86, w - 2 * pad, 2); const l1 = 'Frage: Böllerverbot für Privatleute? YouGov, 13.–16.11.2026', l2 = '2.329 Befragte, im Auftrag von GdP Berlin und innn.it', f2 = fitF(g, l1, 500, 20, w - 2 * pad);
  g.fillStyle = '#6a6a72'; g.font = f2; g.fillText(l1, pad, 128); g.fillText(l2, pad, 162);}, PIE.x, 1.11);
// Klemmbrett mit einem Umfragebogen (neutral: zeigt die gesprochene Umfrage, keine Petition) und ein Kugelschreiber
const CLIP = grp(S, 0.13, 0, 1.0);
{add(CLIP, rb(0.15, 0.004, 0.2, 0.006), M(0x9b6b3e, {roughness: 0.7, bumpMap: NZ_, bumpScale: 0.3}), 0, 0.002, 0);
  const pap = tex(Math.round(0.136 * 3200), Math.round(0.18 * 3200), (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); T2(g, 'UMFRAGE', 24, 88, '800 40px "Inter Tight"', '#1d2a44', 'left');
    T2(g, 'Sollen private Böller an', 24, 128, '600 23px Poppins', '#1d2a44', 'left'); T2(g, 'Silvester verboten werden?', 24, 156, '600 23px Poppins', '#1d2a44', 'left');
    const cx = [w - 196, w - 128, w - 60]; ['Ja', 'Nein', '?'].forEach((t, i) => T2(g, t, cx[i], 196, '700 20px Poppins', '#4a4a56')); const ans = [0, 0, 1, 0, 0, 2, 0, 1, 0];
    ans.forEach((an, r) => {const y = 230 + r * 30; T2(g, 'Nr. ' + String(1043 + r * 257).padStart(4, '0'), 26, y, '500 18px Poppins', '#8a8a92', 'left'); g.strokeStyle = '#b9b6ae'; g.lineWidth = 2;
      cx.forEach(x => g.strokeRect(x - 10, y - 10, 20, 20)); g.strokeStyle = '#2f4a8a'; g.lineWidth = 3.2; const x = cx[an], j = (r % 3) * 1.5; g.beginPath(); g.moveTo(x - 9 + j, y - 9); g.lineTo(x + 9, y + 9 - j); g.moveTo(x + 9 - j, y - 9); g.lineTo(x - 9, y + 9); g.stroke();});
    g.fillStyle = '#1d2a44'; g.fillRect(24, h - 86, w - 48, 3); T2(g, '2.329 Befragte · YouGov', 24, h - 58, '800 24px "Inter Tight"', '#1d2a44', 'left'); T2(g, '13.–16.11.2026', 24, h - 28, '500 19px Poppins', '#5a5a66', 'left');});
  const s_ = M(0xf3efe6); add(CLIP, new THREE.BoxGeometry(0.136, 0.0008, 0.18), [s_, s_, M(0xffffff, {map: pap, roughness: 0.8}), s_, s_, s_], 0, 0.0044, 0.008);
  const met = M(0xc9ced6, {roughness: 0.25, metalness: 0.9}); add(CLIP, rb(0.07, 0.008, 0.02, 0.003), met, 0, 0.0085, -0.088); add(CLIP, new THREE.TorusGeometry(0.009, 0.0016, 10, 24).rotateX(PI / 2), met, 0, 0.0125, -0.094);
  const pen = grp(CLIP, 0.015, 0.0055, 0.03, 0.6); add(pen, new THREE.CylinderGeometry(0.0042, 0.0042, 0.11, 24).rotateZ(PI / 2), M(0x1d2a5c, {roughness: 0.35}), 0, 0.0042, 0);
  add(pen, new THREE.ConeGeometry(0.0042, 0.014, 24).rotateZ(PI / 2), M(0xc9ced6, {metalness: 0.8, roughness: 0.3}), 0.062, 0.0042, 0); add(pen, new THREE.BoxGeometry(0.035, 0.002, 0.003), M(0xc9ced6, {metalness: 0.8, roughness: 0.3}), -0.03, 0.0088, 0);}
// Abstimmungskarte für die Schlussfrage: A oder B, die Kästchen bleiben leer (die Antwort kommt in die Kommentare); der Stift zeigt erst auf A, dann auf B
const VZ = 1.245, VW = 0.34, VD = 0.125, VTOP = VZ - VD / 2, ULW = [], VR = [172, 264];
const VOTE = card(S, VW, VD, (g, w, h) => {g.fillStyle = '#f7f5ef'; g.fillRect(0, 0, w, h); g.fillStyle = '#f2c94c'; g.fillRect(0, 0, w, 16);
  T2(g, 'Kontrolliertes Böllern?', w / 2, 78, '800 62px "Inter Tight"', '#1d2a44');
  [['A', 'Ja, nur an festen Plätzen', VR[0]], ['B', 'Nein, jeder darf selbst zünden', VR[1]]].forEach(([l, t, y]) => {g.strokeStyle = '#1d2a44'; g.lineWidth = 5; g.beginPath(); g.roundRect(140, y - 28, 56, 56, 11); g.stroke();
    T2(g, l, 168, y + 2, '800 40px "Inter Tight"', '#1d2a44'); T2(g, t, 224, y + 2, '600 42px Poppins', '#1d2a44', 'left'); ULW.push(g.measureText(t).width);});}, 0, VZ);
const ULINE = VR.map((y, i) => {const w = ULW[i] / 3200, m = new THREE.Mesh(new THREE.PlaneGeometry(w, 0.0026).rotateX(-PI / 2).translate(w / 2, 0, 0), new THREE.MeshStandardMaterial({color: 0xf2c94c, roughness: 0.5, polygonOffset: true, polygonOffsetFactor: -3}));
  m.position.set(-VW / 2 + 224 / 3200, CY + 0.0006, VTOP + (y + 32) / 3200); m.receiveShadow = true; S.add(m); return m;});
const VFOOT = (() => {const t = tex(Math.round(VW * 3200), Math.round(VD * 3200), (g, w, h) => T2(g, 'Antworte mit A oder B in den Kommentaren', w / 2, 352, '700 31px Poppins', '#3a4a6a'));
  const m = new THREE.Mesh(new THREE.PlaneGeometry(VW, VD).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: t, transparent: true, opacity: 0, roughness: 0.75, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3}));
  m.position.set(0, CY + 0.0005, VZ); S.add(m); return m;})();
const VOTEPEN = grp(S, -0.215, 0.0, 1.24, 1.3);
{add(VOTEPEN, new THREE.CylinderGeometry(0.0042, 0.0042, 0.11, 24).rotateZ(PI / 2), M(0x2f8f6a, {roughness: 0.35}), 0, 0.0042, 0); add(VOTEPEN, new THREE.ConeGeometry(0.0042, 0.014, 24).rotateZ(PI / 2), M(0xc9ced6, {metalness: 0.8, roughness: 0.3}), 0.062, 0.0042, 0);
  add(VOTEPEN, new THREE.BoxGeometry(0.035, 0.002, 0.003), M(0xc9ced6, {metalness: 0.8, roughness: 0.3}), -0.03, 0.0088, 0);}
const PENA = {x: -0.1949, z: VTOP + VR[0] / 3200 + 0.023}, PENB = {x: -0.1949, z: VTOP + VR[1] / 3200 + 0.023};
// Glücksbringer rechts neben der Karte: Marzipanschwein und Kleeblatt
const PIG = grp(S, 0.205, 0, 1.225, -0.3);
{const pk = M(0xf3c6d3, {roughness: 0.6}); add(PIG, new THREE.SphereGeometry(0.017, 28, 18), pk, 0, 0.009, 0).scale.set(1, 0.6, 0.72); add(PIG, new THREE.CylinderGeometry(0.0062, 0.0062, 0.005, 20).rotateZ(PI / 2), M(0xeab0c2, {roughness: 0.55}), -0.017, 0.009, 0);
  for (const sz of [-1, 1]) {add(PIG, new THREE.SphereGeometry(0.0012, 8, 6), M(0x8a5a6a), -0.0194, 0.009, sz * 0.002); add(PIG, new THREE.ConeGeometry(0.004, 0.007, 12), pk, -0.008, 0.016, sz * 0.006).rotation.z = 0.5; add(PIG, new THREE.SphereGeometry(0.0013, 8, 6), M(0x2a2733), -0.0125, 0.0135, sz * 0.0045);}
  add(PIG, new THREE.TorusGeometry(0.0035, 0.0012, 8, 16, PI * 1.5).rotateX(PI / 2), pk, 0.0185, 0.009, 0);}
const CLOVER = grp(S, 0.205, 0, 1.275, 0.4);
{const gr = M(0x8fd3a8, {roughness: 0.6}); for (let i = 0; i < 4; i++) {const a = i * PI / 2 + PI / 4; add(CLOVER, flat(circS(Math.cos(a) * 0.0068, Math.sin(a) * 0.0068, 0.0068), 0.0012), gr, 0, 0, 0);}
  add(CLOVER, flat(rrS(-0.0008, -0.022, 0.0016, 0.02, 0.0007), 0.001), M(0x6fb98a), 0, 0, 0);}

// ------------------------------------------------------------------ Hook: Start der roten Rakete und Explosion direkt vor der Kamera
// Die Rakete fliegt schräg nach oben (etwa 57°) in ihrer eigenen Spalte zwischen den Nachbarraketen und platzt oberhalb der Bildmitte, damit man den Flug im Raum sieht und sie über keine andere Rakete zieht
const L0 = 0.05, L1 = 0.42, L2 = 0.45, L3 = 1.2, BY = 0.5, BP = V3(HERO0.x, BY, HERO0.z - 0.324);
const P0 = V3(HERO0.x, 0, HERO0.z), DIR1 = BP.clone().sub(P0).normalize(), OEND = BP.clone().addScaledVector(DIR1, -0.285), HN = new THREE.Vector3().crossVectors(DIR1, V3(0, 1, 0)).normalize();
const EL1 = Math.asin(DIR1.y), PSI1 = Math.atan2(DIR1.x, -DIR1.z), BR = 0.13, YUP = V3(0, 1, 0), RM = new THREE.Matrix4();
const aim = (P, d) => {const zA = d.clone().negate(), xA = new THREE.Vector3().crossVectors(YUP, zA).normalize(), yA = new THREE.Vector3().crossVectors(zA, xA); RM.makeBasis(xA, yA, zA); P.quaternion.setFromRotationMatrix(RM);};
const hrand = i => {const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x);};   // eigener Zufall, damit Konfetti und Rauch unverändert bleiben
const PTS = (n) => {const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('pcol', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('psize', new THREE.BufferAttribute(new Float32Array(n), 1));
  const m = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {scale: {value: H / (2 * Math.tan(11 * PI / 180)) * PR}},
    vertexShader: 'attribute vec3 pcol;attribute float psize;varying vec3 vC;uniform float scale;void main(){vC=pcol;vec4 mv=modelViewMatrix*vec4(position,1.0);gl_PointSize=psize*scale/-mv.z;gl_Position=projectionMatrix*mv;}',
    fragmentShader: 'varying vec3 vC;void main(){vec2 d=gl_PointCoord-0.5;float r2=dot(d,d)*4.0;if(r2>1.0)discard;gl_FragColor=vec4(vC*exp(-r2*3.0)*(1.0-r2),1.0);}'});
  const p = new THREE.Points(g, m); p.frustumCulled = false; S.add(p); return p;};
const NB = 380, NTR = 9, BURST = PTS(NB * NTR), DIRS = [...Array(NB)].map(() => {const u = R() * 2 - 1, a = R() * PI * 2, s = Math.sqrt(1 - u * u); return [Math.cos(a) * s, u * 0.35, Math.sin(a) * s, 0.78 + 0.22 * R(), R()];});
const NT = 170, TRAIL = PTS(NT), TRD = [...Array(NT)].map((_, i) => ({te: L2 - 0.15 + i * (L3 - L2 + 0.15) / NT, vx: (R() - 0.5) * 0.12, vz: (R() - 0.5) * 0.12, vy: -0.15 - R() * 0.2, k: R()}));
const FLASH = new THREE.PointLight(0xff6a50, 0, 0, 2); FLASH.position.copy(BP); S.add(FLASH);
// heller Rauchstreifen hinter der Rakete: zeigt die schräge Flugbahn im Raum
const SMOKET0 = tex(128, 128, (g, w, h) => {for (let i = 0; i < 14; i++) {const x = 64 + (hrand(i + 200) - 0.5) * 40, y = 64 + (hrand(i + 300) - 0.5) * 40, r = 22 + hrand(i + 400) * 22, gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, 'rgba(255,255,255,0.5)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}});
const NTS = 18, TSMK = [...Array(NTS)].map((_, i) => {const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: SMOKET0, color: 0xd9dcea, transparent: true, opacity: 0, depthWrite: false}));
  m.rotation.y = hrand(i) * 6; m.renderOrder = 4; m.visible = false; S.add(m); return {m, te: L2 + 0.04 + (i + 0.5) / NTS * (L3 - L2 - 0.06), dx: (hrand(i + 40) - 0.5) * 0.006, dz: (hrand(i + 80) - 0.5) * 0.006};});
// brennende Zündschnur ab dem ersten Bild: kleine Funken und ein warmes Flackern
const NF = 80, FUSE = PTS(NF), FD = [...Array(NF)].map(() => {const a = R() * PI * 2, sp = 0.05 + R() * 0.09; return {ph: R(), vx: Math.cos(a) * sp, vz: Math.sin(a) * sp, vy: 0.04 + R() * 0.08, k: R()};});
const FUSEL = new THREE.PointLight(0xffb060, 0, 0, 2); S.add(FUSEL); const FT = V3(0, 0.011, -0.146);
const heroPath = u => P0.clone().lerp(OEND, u).addScaledVector(HN, 0.01 * Math.sin(PI * u) ** 2);
function hook(v) {const P = HERO; let pos = P0.clone(), dir;
  if (v < L2) {const u = eio(seg(v, L0, L1)), el = EL1 * u + 0.035 * Math.sin(PI * seg(v, L1, L2)), ps = PSI1 * eio(seg(u, 0.35, 1));   // erst anheben, dann zur Seite drehen (sonst stößt der Kopf an die Nachbarrakete)
    dir = V3(Math.cos(el) * Math.sin(ps), Math.sin(el), -Math.cos(el) * Math.cos(ps));}
  else {const s0 = ei(seg(v, L2, L3)), s1 = Math.min(1, s0 + 0.002); pos = heroPath(s0); dir = heroPath(s1).sub(heroPath(Math.max(0, s1 - 0.004))).normalize();
    dir.lerp(DIR1, 1 - sm(seg(v, L2, L2 + 0.12))).normalize();}
  P.position.copy(pos); aim(P, dir); P.visible = v < L3;
  {P.updateMatrixWorld(true); const tip = P.localToWorld(FT.clone()), on = v < L2 + 0.04, a = FUSE.geometry.attributes;
    for (let i = 0; i < NF; i++) {const d = FD[i], age = ((v + 0.3 + d.ph * 0.28) % 0.28), f = on ? Math.pow(1 - age / 0.28, 1.4) : 0;
      a.position.setXYZ(i, tip.x + d.vx * age, Math.max(0.002, tip.y + d.vy * age - 0.6 * age * age), tip.z + d.vz * age); a.pcol.setXYZ(i, 1.0 * f, 0.78 * f, 0.42 * f); a.psize.setX(i, on ? 0.0026 + 0.0026 * d.k : 0);}
    a.position.needsUpdate = a.pcol.needsUpdate = a.psize.needsUpdate = true; FUSEL.position.set(tip.x, tip.y + 0.012, tip.z); FUSEL.intensity = on ? 0.0028 * (0.8 + 0.2 * Math.sin(v * 63) * Math.sin(v * 41 + 1)) : 0;}
  // Funkenspur hinter der steigenden Rakete
  {const a = TRAIL.geometry.attributes; for (let i = 0; i < NT; i++) {const d = TRD[i], age = v - d.te; let on = age > 0 && age < 0.5 && d.te < L3 && d.te > L2 - 0.12;
      const p = heroPath(ei(seg(d.te, L2, L3))); const x = p.x + d.vx * age, y = Math.max(0.002, p.y + d.vy * age - 0.5 * age * age), z = p.z + d.vz * age, f = on ? Math.pow(1 - age / 0.5, 1.6) : 0;
      a.position.setXYZ(i, x, y, z); a.pcol.setXYZ(i, 1.0 * f, 0.72 * f, 0.36 * f); a.psize.setX(i, on ? 0.006 + 0.004 * d.k : 0);}
    a.position.needsUpdate = a.pcol.needsUpdate = a.psize.needsUpdate = true;}
  // Explosion: Kugel aus Sternen, von oben gesehen ein voller Kreis, mit kurzen Schweifen
  {const a = BURST.geometry.attributes, tau = v - L3; for (let i = 0; i < NB; i++) for (let k = 0; k < NTR; k++) {const j = i * NTR + k, tt = tau - k * 0.022, d = DIRS[i];
      if (tau <= 0 || tt <= 0 || tt > 2.0) {a.psize.setX(j, 0); a.pcol.setXYZ(j, 0, 0, 0); continue;}
      const rr = BR * d[3] * (1 - Math.exp(-9 * tt)), x = BP.x + d[0] * rr, y = BP.y + d[1] * rr - 0.09 * tt * tt, z = BP.z + d[2] * rr;
      const life = 1.25 + 0.6 * d[4], f = Math.pow(clamp(1 - tt / life), 1.3) * Math.pow(1 - k / NTR, 1.6) * Math.min(1, 0.1 + tt / 0.08) * 1.25, hot = Math.exp(-tt * 11);
      a.position.setXYZ(j, x, y, z); a.pcol.setXYZ(j, f, f * (0.2 + 0.45 * hot), f * (0.08 + 0.3 * hot)); a.psize.setX(j, (k ? 0.0055 * (1 - 0.5 * k / NTR) : 0.0085) * (tt < life ? 1 : 0));}
    a.position.needsUpdate = a.pcol.needsUpdate = a.psize.needsUpdate = true; FLASH.intensity = tau > 0 ? 2.2 * Math.exp(-tau * 3.2) * Math.min(1, tau / 0.04) : 0;}
  for (const o of TSMK) {const age = v - o.te; if (age <= 0 || age > 2.6) {o.m.visible = false; continue;} const p = heroPath(ei(seg(o.te, L2, L3))), sz = 0.016 + 0.04 * eo(clamp(age / 1.4));
    o.m.visible = true; o.m.material.opacity = 0.5 * Math.min(1, age / 0.08) * (1 - sm(clamp(age / 2.6))); o.m.scale.set(sz, 1, sz); o.m.position.set(p.x + o.dx * age * 10, Math.max(0.003, p.y - 0.012 * age), p.z + o.dz * age * 10);}
  HEROGONE.material.opacity = sm(seg(v, 2.0, 2.4));}

// ------------------------------------------------------------------ Ende: Rauch (Feinstaub) zieht über den Tisch
const SMOKET = tex(256, 256, (g, w, h) => {for (let i = 0; i < 26; i++) {const x = 128 + (R() - 0.5) * 110, y = 128 + (R() - 0.5) * 110, r = 40 + R() * 50, gr = g.createRadialGradient(x, y, 0, x, y, r);
  gr.addColorStop(0, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}});
const NOTEMAT = []; NOTES.traverse(o => {if (o.material) for (const m of [].concat(o.material)) if (!NOTEMAT.includes(m)) {m.transparent = true; NOTEMAT.push(m);}});
const NOTESGONE = dashed(S, 0.17, 0.11, [[-0.077, -0.047], [0.077, -0.047], [0.077, 0.047], [-0.077, 0.047]], -0.13, -0.07, 0.03);
const NX = -0.13, NZ = -0.07, ND0 = 27.7, ND1 = 28.9, SMK1 = 32.4, SMK2 = 33.3;
const mkSm = o => {const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2), new THREE.MeshBasicMaterial({map: SMOKET, color: 0x8a97c6, transparent: true, opacity: 0, depthWrite: false})); m.rotation.y = o.rot; m.renderOrder = 5; S.add(m); o.m = m; return o;};
const RISE = [...Array(5)].map((_, i) => mkSm({t0: ND0 + 0.05 + i * 0.13, dx: (R() - 0.5) * 0.08, dz: (R() - 0.5) * 0.05, rot: R() * 6}));
const SMOKE = []; for (let i = 0; i < 36; i++) {const x = -0.66 + (i % 6) * 0.264 + (R() - 0.5) * 0.08, z = -0.72 + Math.floor(i / 6) * 0.3 + (R() - 0.5) * 0.08; if (Math.hypot(x - 0.04, z - 0.02) < 0.3) continue;
  SMOKE.push(mkSm({x, z, y: 0.12 + R() * 0.2, s: 0.36 + R() * 0.2, t0: ND0 + 0.25 + Math.hypot(x - NX, z - NZ) * 1.6 + R() * 0.3, rot: R() * 6}));}
const M4 = new THREE.Matrix4(), QI = new THREE.Quaternion(), VS = new THREE.Vector3();
function smoke(v) {const out = 1 - sm(seg(v, SMK1, SMK2));
  for (const o of RISE) {const u = Math.max(0, v - o.t0), f = sm(seg(v, o.t0, o.t0 + 0.35)) * (1 - 0.5 * sm(seg(u, 0.8, 2.2))) * out, s = 0.06 + 0.3 * eo(clamp(u / 2.2));
    o.m.material.opacity = 0.5 * f; o.m.visible = f > 0.003; o.m.scale.set(s, 1, s); o.m.position.set(NX + o.dx - 0.03 * u, 0.01 + 0.25 * eo(clamp(u / 2.5)), NZ + o.dz - 0.015 * u); o.m.rotation.y = o.rot + 0.2 * u;}
  for (const o of SMOKE) {const u = v - o.t0, f = sm(seg(v, o.t0, o.t0 + 1.4)) * out;
    o.m.material.opacity = 0.4 * f; o.m.visible = f > 0.003; const s = o.s * (1 + 0.06 * Math.max(0, u)); o.m.scale.set(s, 1, s); o.m.position.set(o.x - 0.012 * Math.max(0, u), o.y, o.z - 0.006 * Math.max(0, u)); o.m.rotation.y = o.rot + 0.03 * u;}
  // die Geldscheine lösen sich in Rauch auf, zurück bleibt der rote Umriss
  const nf = 1 - sm(seg(v, ND0, ND1)); for (const m of NOTEMAT) m.opacity = nf; NOTES.visible = nf > 0.005; NOTES.position.y = 0.004 * (1 - nf); NOTESGONE.material.opacity = sm(seg(v, ND1 - 0.2, ND1 + 0.25));}

// ------------------------------------------------------------------ Kamera (von oben; x/z = Bildmitte, h = Höhe, hop = Bogen nach oben während der Fahrt)
const KEYS = [[0, A.x, -0.29, 2.75, 0], [3.1, A.x, -0.29, 2.72, 0], [5.6, RC.x, -0.4237, 1.2, 0], [TL.s3 - 0.45, RC.x, -0.4237, 1.16, 0], [TL.s3 + 0.6, B.x + 0.015, B.z, 2.32, 0, 0.12], [TL.s4 - 0.3, B.x + 0.015, B.z - 0.005, 2.26, 0],
  [TL.s4 + 0.55, C.x + 0.005, C.z + 0.05, 2.15, 0, 0.12], [TL.s5 - 0.3, C.x + 0.005, C.z + 0.05, 2.05, 0], [TL.s5 + 0.55, D.x + 0.035, D.z + 0.02, 1.98, 0, 0.12], [TL.s6 - 0.15, D.x + 0.035, D.z + 0.02, 1.9, 0],
  [TL.s6 + 1.5, 0, 0.03, 6.0, 0], [SMK1, 0, 0.03, 6.15, 0], [33.6, E.x, E.z, 2.3, 0], [TL.s8 - 0.1, E.x, E.z, 2.2, 0], [TL.s8 + 0.9, E.x, 1.115, 2.5, 0], [OUT0, E.x, 1.115, 2.44, 0], [END_V + 0.2, E.x, 1.13, 2.62, 0]];
let CAMH = 3;
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], u = eio(seg(v, a[0], b[0]));
  const x = lerp(a[1], b[1], u), z = lerp(a[2], b[2], u), h = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), u) + (b[5] || 0) * Math.sin(PI * u)), r = lerp(a[4], b[4], u);
  cam.position.set(x, h, z + 0.0001); cam.up.set(Math.sin(r), 0, -Math.cos(r)); cam.lookAt(x, 0, z); CAMH = h; FOC.position.set(x, 0.9 * h, z); FOC.target.position.set(x, 0, z);}

// ------------------------------------------------------------------ Texte im Bild
const SUBS = [[0.1, 2.3, 'In einer einzigen Nacht schießt Deutschland'], [2.3, 5.4, '192 Millionen Euro in den Himmel.'], [5.63, 7.67, 'So viel haben wir zum letzten Jahreswechsel'], [7.67, 9.67, 'für Böller und Raketen ausgegeben,'],
  [9.67, 12.4, 'sagt der Verband der pyrotechnischen Industrie.'], [12.43, 15.63, 'Das sind rund 2,30 Euro für jeden Menschen im Land,'], [15.63, 17.6, 'vom Baby bis zur Oma.'], [17.63, 21.07, 'Ein Jahr davor waren es sogar 197 Millionen,'],
  [21.07, 22.63, 'so viel wie noch nie.'], [22.63, 24.71, 'Und die Raketen, die Deutschland einführt,'], [24.71, 26.4, 'kommen fast alle aus China.'], [26.62, 28.11, 'Mit dem Geld gehen übrigens auch'],
  [28.11, 30.75, 'rund 2.000 Tonnen Feinstaub in die Luft,'], [30.75, 32.9, 'das meiste davon in der Silvesternacht.'], [33.07, 35.71, 'In einer neuen Umfrage sind 69 Prozent'], [35.71, 37.95, 'für ein Böllerverbot für Privatleute.'],
  [38.08, 38.75, 'Und du?'], [38.75, 41.67, 'Bist du für kontrolliertes Böllern an festen Plätzen,'], [41.67, 43.8, 'oder soll jeder selbst zünden dürfen?']];
const TITLES = [[-1, 1.5, 'So viel verballern<br>wir an Silvester'], [5.7, 12.3, 'Der Kassenbon<br>für ganz Deutschland'], [TL.s8, OUT0, 'Bist du für<br>kontrolliertes Böllern?']];
const CNT = [1.55, 3.5];   // 192 Mio. € zählt hoch
const NUMS = [[CNT[0], 5.5, '192 Mio. €', 'für Feuerwerk, Silvester 2025/26'], [TL.s3 + 0.2, TL.s4 - 0.3, '2,30 €', 'pro Kopf, vom Baby bis zur Oma'], [TL.s4 + 0.4, TL.s5 - 0.25, '197 Mio. €', 'Rekord: Silvester 2024/25'],
  [TL.s5 + 0.5, TL.s6 - 0.2, '99 %', 'der Feuerwerks-Importe kamen 2024 aus China'], [TL.s6 + 1.2, SMK1 - 0.1, 'ca. 2.000 t', 'Feinstaub pro Jahr, das meiste an Silvester'], [34.3, TL.s8 - 0.15, '69 %', 'befürworten ein Böllerverbot für Privatleute (YouGov, 11/2026)']];
const SRC = 'Quellen: VPI (Jahreswechsel 2025/26), Destatis, Umweltbundesamt, YouGov im Auftrag von GdP Berlin und innn.it (11/2026) · Stand 08.12.2026 · Modell vereinfacht';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
let lastNum = '', lastTitle = '', lastSub = '';
$('src').textContent = SRC;
function overlays(v) {const ti = TITLES.find(q => v >= q[0] && v < q[1]); const tt = ti ? ti[2] : ''; if (tt !== lastTitle) {$('title').innerHTML = tt; lastTitle = tt;}
  $('title').style.opacity = ti ? (ti[0] < 0 ? 1 - seg(v, ti[1] - 0.22, ti[1]) : fadeIn(v, ti[0], ti[1])) : 0; $('title').style.transform = ti && ti[0] >= 0 ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const big = n[0] === CNT[0] ? `${Math.round(192 * eo(seg(v, CNT[0], CNT[1])))} Mio. €` : n[2]; const html = big + '<small>' + n[3] + '</small>'; if (html !== lastNum) {$('num').innerHTML = html; lastNum = html;}
    $('num').style.opacity = fadeIn(v, n[0], n[1]); $('num').style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else $('num').style.opacity = 0;
  const s = SUBS.find(q => v >= q[0] && v < q[1]); const st = s ? s[2] : ''; if (st !== lastSub) {$('sub').textContent = st; lastSub = st;}
  $('sub').style.opacity = s ? Math.min(1, (v - s[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  $('src').style.opacity = 1 - seg(v, OUT0 - 0.1, OUT0 + 0.25); $('logo').style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);}
// Outro: Bild wird auf etwa 72 % abgedunkelt (Nachtblau), „function“ blendet Buchstabe für Buchstabe ein, der rote Punkt ploppt auf
const endG = $('end').getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010; endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LWID = endG.measureText('function').width, DW = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LWID + DW) / 2, DOTX = LX + LWID + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#1b2750'); bg.addColorStop(0.55, '#101a3a'); bg.addColorStop(1, '#050915');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(5,9,24,${0.4 * f})`); g.addColorStop(1, 'rgba(5,9,24,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = REDS; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = REDS; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ das Bild zur Stimm-Zeit v
const pop = (o, p, y0 = 0, lift = 0.012) => {o.visible = p > 0.01; o.scale.set(Math.max(1e-3, p), o.scale.y, Math.max(1e-3, p)); o.position.y = y0 + lift * (1 - Math.min(1, p));};
function setT(v) {camAt(v); hook(v);
  // Kassenbon
  {const u = lerp(0.09, 1, sm(seg(v, RCS[0], RCS[1]))); RCM.visible = u > 0.002; RCM.scale.z = Math.max(1e-3, u); RCT.repeat.set(1, Math.max(1e-3, u)); RCT.offset.set(0, 1 - Math.max(1e-3, u));
    rcState(v); const rr = lerp(0.0075, 0.0005, u); ROLL.visible = u < 0.999; ROLL.scale.set(1, rr, rr); ROLL.position.set(RC.x, rr, RC.z0 + u * RC.L + rr * 0.6); ROLL.rotation.x = -u * RC.L / 0.005;
    {const p = seg(v, 10.08, 10.2); STAMP.material.opacity = 0.9 * p; STAMP.visible = p > 0; const sc = 1 + 0.3 * (1 - eo(p)); STAMP.scale.set(sc, 1, sc);}}
  // Figuren und Münzen
  for (const f of FIGS) {const p = popIn(v, f.t0, 0.38); f.G.visible = p > 0.01; f.G.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); f.G.position.y = 0.0035 + 0.012 * (1 - Math.min(1, p));}
  for (const c of COINS) {const p = popIn(v, c.t, 0.3); c.m.visible = p > 0.01; c.m.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); c.m.position.y = c.m.geometry.parameters.height / 2 + 0.01 * (1 - Math.min(1, p));}
  // Balken-Raketen
  for (const b of BARS) {const p = popIn(v, b.t0, 0.4), s = b.v / 197 * 1.1; b.G.visible = p > 0.01; b.G.scale.setScalar(Math.max(1e-3, p) * s); b.G.position.y = 0.012 * (1 - Math.min(1, p));
    pop(b.tag, popIn(v, b.t0 + 0.25, 0.3), CY); pop(b.yt, popIn(v, Math.min(b.t0, TL.s4) + 0.05, 0.3), CY);}
  {const p = popIn(v, TL.s4 - 0.05, 0.4); BASEL.visible = p > 0.01; BASEL.scale.x = Math.max(1e-3, p);}
  pop(RECORD, popIn(v, RECT0, 0.35), CY + 0.0012); RECORD.material.emissiveIntensity = v > RECT0 ? 0.9 * Math.exp(-(v - RECT0) * 2.5) : 0;
  // Karton mit Böllern
  {const p = popIn(v, TL.s5 + 0.05, 0.4); BOXG.visible = p > 0.01; BOXG.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p));}
  BOL.list.forEach((b, i) => {const p = popIn(v, b.t0, 0.3), s = Math.max(1e-4, p); const y = b.y + 0.01 * (1 - Math.min(1, p));
    M4.compose(V3(b.x, y, b.z), QI, VS.set(s, s, s)); BOL.body.setMatrixAt(i, M4); M4.compose(V3(b.x + 0.0115 * s, y, b.z), QI, VS.set(s, s, s)); BOL.fuse.setMatrixAt(i, M4); M4.compose(V3(b.x - 0.004 * s, y, b.z), QI, VS.set(s, s, s)); BOL.band.setMatrixAt(i, M4);});
  for (const m of [BOL.body, BOL.fuse, BOL.band]) m.instanceMatrix.needsUpdate = true;
  SLOTGONE.material.opacity = sm(seg(v, TL.s5 + 1.5, TL.s5 + 1.8)); pop(LABEL, popIn(v, TL.s5 + 2.3, 0.3), CY); pop(ONE, popIn(v, TL.s5 + 2.05, 0.3), CY);
  // Station E
  GRID.material.opacity = sm(seg(v, TL.s4, TL.s4 + 0.5));
  for (const w of WEDGES) {const p = popIn(v, w.t0, 0.4), o = 0.05 * (1 - eo(seg(v, w.t0, w.t0 + 0.45))); w.G.visible = p > 0.01; w.G.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); w.G.position.set(PIE.x + w.dx * o, 0.002 + 0.008 * (1 - Math.min(1, p)), PIE.z + w.dz * o);}
  pop(LEGEND, popIn(v, 34.95, 0.3), CY);
  for (const [G, t] of [[CLIP, TL.s7 + 0.2], [VOTEPEN, TL.s8 + 0.6], [GARL, TL.s3 + 0.9], [CLOCK, CLK0], [PIG, 38.9], [CLOVER, 39.0]]) {const p = popIn(v, t, 0.4); G.visible = p > 0.01; G.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); G.position.y = 0.012 * (1 - Math.min(1, p));}
  pop(VOTE, popIn(v, TL.s8 + 0.35, 0.35), CY);
  // Containerschiff gleitet in Richtung Hamburg
  {const p = popIn(v, 25.2, 0.4); SHIP.visible = p > 0.01; SHIP.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); SHIP.position.set(0.465, 0.012 * (1 - Math.min(1, p)), lerp(0.25, 0.3, eio(seg(v, 25.2, 26.4))));}
  // Wecker: 23:57 → 24:00
  {const m = 57 + 3 * eio(seg(v, CLK1, CLK2)), sec = 60 * 3 * seg(v, CLK1, CLK2); HANDS.m.rotation.y = -m / 60 * PI * 2; HANDS.h.rotation.y = -(11 + m / 60) / 12 * PI * 2; HANDS.s.rotation.y = -sec / 60 * PI * 2;}
  // Stift zeigt erst auf A, dann auf B; die Antwort wird gelb unterstrichen
  {const lift = sm(seg(v, 39.3, 39.55)), ua = eio(seg(v, 39.4, 39.85)), ub = eio(seg(v, 42.1, 42.45)); if (v > 39.3) {
      const x = lerp(lerp(-0.215, PENA.x, ua), PENB.x, ub), z = lerp(lerp(1.24, PENA.z, ua), PENB.z, ub), th = lerp(1.3, 0.25, ua); VOTEPEN.position.set(x, 0.014 * lift, z); VOTEPEN.rotation.y = th;} else {VOTEPEN.position.x = -0.215; VOTEPEN.position.z = 1.24; VOTEPEN.rotation.y = 1.3;}}
  {const a = eo(seg(v, 39.55, 39.9)) * (1 - sm(seg(v, 42.1, 42.3))), b = eo(seg(v, 42.25, 42.6)); ULINE[0].scale.x = Math.max(1e-3, a); ULINE[0].visible = a > 0.002; ULINE[1].scale.x = Math.max(1e-3, b); ULINE[1].visible = b > 0.002;}
  VFOOT.material.opacity = sm(seg(v, 43.1, 43.4));
  smoke(v); overlays(v); outro(v);}
window.setT = setT;
// Prüfung: Grundflächen fester Dinge dürfen sich nicht überschneiden (Abstand in m, negativ = Überschneidung); CHECK(v) prüft den Zustand zur Zeit v
const SOLID = [...ROCKETS.map((G, i) => ['Rakete' + i, G]), ['Batterie', CAKE], ['Böllerpackung', BPACK], ['Feuerzeug', LIGHT], ['Wunderkerzen', SPARK], ['Sekt', BOTTLE], ['Geldscheine', NOTES], ['Bon', RCM], ['Bonrolle', ROLL],
  ...FIGS.map((f, i) => ['Figur' + i, f.G]), ...COINS.map((c, i) => ['Münze' + i, c.m]), ...BARS.map((b, i) => ['Balken' + i, b.G]), ...BARS.map((b, i) => ['Wert' + i, b.tag]), ...BARS.map((b, i) => ['Jahr' + i, b.yt]), ['Stern', RECORD], ['Karton', BOXG], ['Etikett', LABEL], ['Schild 1 %', ONE], ...WEDGES.map((w, i) => ['Torte' + i, w.G]), ['Legende', LEGEND], ['Klemmbrett', CLIP], ['Abstimmung', VOTE], ['Stift', VOTEPEN], ['Girlande', GARL], ['Schiff', SHIP], ['Wecker', CLOCK], ['Schwein', PIG], ['Kleeblatt', CLOVER], ['Stempel', STAMP]];
const OK = new Set(['Stern|Wert1', 'Bon|Bonrolle', 'Bon|Stempel', 'Abstimmung|Stift', 'Torte0|Torte1', 'Torte0|Torte2', 'Torte1|Torte2']);
window.CHECK = (v, thr = 0.003) => {setT(v); const vis = SOLID.filter(([, o]) => {let p = o; while (p) {if (!p.visible) return false; p = p.parent;} return true;});
  const bx = vis.map(([n, o]) => {o.updateMatrixWorld(true); return [n, new THREE.Box3().setFromObject(o)];}), out = [];
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) {if (OK.has(bx[i][0] + '|' + bx[j][0]) || OK.has(bx[j][0] + '|' + bx[i][0])) continue; const a = bx[i][1], b = bx[j][1], dx = Math.max(a.min.x - b.max.x, b.min.x - a.max.x), dz = Math.max(a.min.z - b.max.z, b.min.z - a.max.z), d = Math.max(dx, dz); if (d < thr) out.push([bx[i][0], bx[j][0], +d.toFixed(4)]);}
  // der hundertste Böller liegt außerhalb des Kartons
  const ob = BOL.list.find(b => b.out); if (ob.x - 0.0115 < D.x + NIN + 0.006 + thr) out.push(['Böller außen', 'Karton', +(ob.x - 0.0115 - D.x - NIN - 0.006).toFixed(4)]);
  return out;};
// ------------------------------------------------------------------ Konfetti, Pailletten und Luftschlangen auf dem freien Papier (nie unter oder in einem Gegenstand)
{const occ = []; for (const t of [0, 12, 20, 25, 26.5, 31, TL.s8 + 1.6, 43.5]) {setT(t); for (const [, o] of SOLID) {let p = o, vis = true; while (p) {if (!p.visible) vis = false; p = p.parent;} if (!vis) continue; o.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(o); if (isFinite(b.min.x)) occ.push(b);}}
  occ.push(new THREE.Box3(V3(HERO0.x - 0.02, 0, HERO0.z - 0.3), V3(HERO0.x + 0.02, 0.1, HERO0.z + 0.01)), new THREE.Box3(V3(0.42, 0, 0.43), V3(0.465, 0.1, 0.46)), new THREE.Box3(V3(-0.5, 0, 0.2), V3(-0.06, 0.1, 0.54)), new THREE.Box3(V3(-0.236, 0, 1.17), V3(-0.194, 0.1, 1.31)), new THREE.Box3(V3(0.44, 0, 0.155), V3(0.49, 0.1, 0.395)), new THREE.Box3(V3(-0.215, 0, -0.125), V3(-0.045, 0.1, -0.015)));
  const free = (x, z, m) => !occ.some(b => x > b.min.x - m && x < b.max.x + m && z > b.min.z - m && z < b.max.z + m);
  const COLS = ['#f2c94c', '#d5dae3', '#9fd3c7', '#f3c6d3', '#8fb3e8', '#c9b6e4', '#f4f1e8', '#f2c94c'].map(c => new THREE.Color(c));
  const starS = (ro, ri) => {const sh = new THREE.Shape(); for (let k = 0; k < 10; k++) {const r = k % 2 ? ri : ro, a = k * PI / 5 + PI / 2; k ? sh.lineTo(Math.cos(a) * r, Math.sin(a) * r) : sh.moveTo(Math.cos(a) * r, Math.sin(a) * r);} sh.closePath(); return sh;};
  const kinds = [[new THREE.BoxGeometry(0.0075, 0.0004, 0.0036), 520, 0.45, 0.1], [flat(circS(0, 0, 0.0029), 0.0004), 380, 0.3, 0.5], [flat(starS(0.0048, 0.002), 0.0005), 160, 0.3, 0.7]];
  for (const [geo, n, rough, metal] of kinds) {const m = new THREE.InstancedMesh(geo, M(0xffffff, {roughness: rough, metalness: metal}), n); m.receiveShadow = true; m.castShadow = false; let k = 0, tries = 0;
    while (k < n && tries < 40000) {tries++; const x = (R() - 0.5) * 1.32, z = -0.75 + R() * 2.4; if (!free(x, z, 0.008)) continue;
      M4.compose(V3(x, 0.0003 + R() * 0.0003, z), QI.clone().setFromEuler(new THREE.Euler(0, R() * PI * 2, 0)), VS.set(1, 1, 1)); m.setMatrixAt(k, M4); m.setColorAt(k, COLS[Math.floor(R() * COLS.length)]); k++;}
    m.count = k; S.add(m);}
  // Luftschlangen: lockere Locken als flaches Band
  const ribbon = (pts, w, col) => {const n = pts.length, pos = new Float32Array(n * 6), idx = []; for (let i = 0; i < n; i++) {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
      pos.set([pts[i][0] - tz * w / 2, pts[i][2], pts[i][1] + tx * w / 2, pts[i][0] + tz * w / 2, pts[i][2], pts[i][1] - tx * w / 2], i * 6);} for (let i = 0; i < n - 1; i++) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 1, 2 * i + 3, 2 * i + 2);
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); const mesh = new THREE.Mesh(g, M(col, {roughness: 0.5, side: THREE.DoubleSide})); mesh.castShadow = true; mesh.receiveShadow = true; S.add(mesh);};
  // keine Luftschlange hinter den Texten oben (Titel, große Zahl mit Erklärzeile) an den Haltepunkten der Kamera
  const TZ = [[-0.27, -0.29, 2.75], [0.285, -0.3, 2.3], [-0.265, 0.38, 2.1], [0.305, 0.34, 1.95], [0, 1.03, 2.25], [0, 1.115, 2.5]].map(([cx, cz, h]) => {const hh = h * Math.tan(11 * PI / 180), hw = hh * 0.5625;
    return [cx - hw + 60 / 1080 * 2 * hw, cx - hw + 1020 / 1080 * 2 * hw, cz - hh + 190 / 1920 * 2 * hh, cz - hh + 500 / 1920 * 2 * hh];});
  const txt = (x, z) => TZ.some(([a, b, c, d]) => x > a && x < b && z > c && z < d);
  let made = 0; for (let tr = 0; tr < 900 && made < 22; tr++) {const x0 = (R() - 0.5) * 1.28, z0 = -0.72 + R() * 2.3, a = R() * PI * 2, L = 0.07 + R() * 0.08, rr = 0.007 + R() * 0.006, turns = 2.5 + R() * 2.5, ph = R() * 6;
    const pts = [...Array(140)].map((_, i) => {const u = i / 139, w = u * turns * 2 * PI + ph; return [x0 + Math.cos(a) * u * L + Math.cos(w) * rr, z0 + Math.sin(a) * u * L + Math.sin(w) * rr, 0.0006 + 0.0018 * (0.5 + 0.5 * Math.sin(w))];});
    if (!pts.every(([x, z]) => free(x, z, 0.015) && !txt(x, z))) continue; ribbon(pts, 0.0032, COLS[made % 6]); made++;}}
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
