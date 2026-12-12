// „Dein Gutschein läuft ab“ – Look Knolling auf Mint-Papier (Stil A, gewählt am 04.12.2026).
// Alles streng von oben, harte Sonnenschatten, echte Alltagsdinge. Der rote Faden ist der rote Stift (Kreise, Striche, Stempel „ABGELAUFEN“).
// Station A: Geschenktisch (Gutschein rutscht aus dem Umschlag, Abreißkalender verliert die Tage 24 bis 31).
// Station B: 37 Monatsblätter von Dezember 2026 bis Dezember 2029 (Kreis um den 31.12.2026, Welle über 36 Monate, Kreis um den 31.12.2029).
// Station C: Gutschein mit „1 Jahr“, Richterhammer, Strich durch „1 Jahr“. Zurück an A: Stempel, dann 17 vergessene Gutscheine.
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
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
let seed = 7; const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const VO = 0.15, OUT0 = 26.55, END_V = 29.85;
const WORDS = (await (await fetch('voice/words.json')).json()).words;
const $ = id => document.getElementById(id);
const BG = '199,232,216';
document.body.className = 'light'; {const st = document.body.style; st.setProperty('--bg', `rgba(${BG},.8)`); st.setProperty('--bg8', `rgba(${BG},.55)`); st.setProperty('--bg3', `rgba(${BG},.22)`); st.setProperty('--bg4', `rgba(${BG},.3)`);
  $('sub').style.textShadow = `0 0 2px rgba(${BG},1),0 0 6px rgba(${BG},.95),0 0 14px rgba(${BG},.85),0 0 26px rgba(${BG},.6)`;}

const tex = (w, h, draw, rep) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; if (rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(rep[0], rep[1]);} return t;};
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const rb = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0003, Math.min(r, w / 2 - 0.0003, h / 2 - 0.0003, d / 2 - 0.0003)));
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (par, geo, m, x = 0, y = 0, z = 0, sh = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = sh; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const NZ = (() => {const t = tex(512, 512, g => {g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512); for (let i = 0; i < 30000; i++) {const v = R() < 0.5 ? 255 : 0; g.fillStyle = `rgba(${v},${v},${v},0.3)`; g.fillRect(R() * 512, R() * 512, 1 + R() * 2, 1 + R() * 2);}}, [1, 1]); t.colorSpace = THREE.NoColorSpace; return t;})();
// flache Karte mit runden Ecken, Textur oben (Leinwand oben = -z, also oben im Bild)
const roundCard = (w, d, r, th) => {const sh = new THREE.Shape(), a = w / 2, b = d / 2; sh.moveTo(-a + r, -b); sh.lineTo(a - r, -b); sh.quadraticCurveTo(a, -b, a, -b + r); sh.lineTo(a, b - r); sh.quadraticCurveTo(a, b, a - r, b); sh.lineTo(-a + r, b); sh.quadraticCurveTo(-a, b, -a, b - r); sh.lineTo(-a, -b + r); sh.quadraticCurveTo(-a, -b, -a + r, -b);
  const g = new THREE.ExtrudeGeometry(sh, {depth: th, bevelEnabled: false, curveSegments: 6}); g.rotateX(-PI / 2);
  const uv = g.attributes.uv, pos = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / w + 0.5, 0.5 - pos.getZ(i) / d); return g;};

// ------------------------------------------------------------------ Renderer, Licht, Papier
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(PR); renderer.setSize(W, H); renderer.toneMapping = THREE.NeutralToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3; scene.background = new THREE.Color(0xb7e0cf);
const cam = new THREE.PerspectiveCamera(22, W / H, 0.05, 30);
scene.add(new THREE.HemisphereLight(0xffffff, 0xb7e0cf, 1.25));
const CX = 0.3, CZ = 0.55;   // Mitte aller Stationen (Schattenkamera)
const sun = new THREE.DirectionalLight(0xfff4e0, 3.1); sun.position.set(CX - 1.5, 3.2, CZ - 1.1); sun.target.position.set(CX, 0, CZ); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.004;
Object.assign(sun.shadow.camera, {left: -1.15, right: 1.15, top: 1.15, bottom: -1.15, near: 1, far: 7}); scene.add(sun, sun.target);
{const paper = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#b7e0cf'; g.fillRect(0, 0, w, h); for (let i = 0; i < 40000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(60,40,10,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 2.5, 1 + R() * 2.5);}}, [4.5, 4.5]);
  add(scene, new THREE.PlaneGeometry(6, 6).rotateX(-PI / 2), M(0xffffff, {map: paper, roughness: 0.95}), CX, 0, CZ, false);}
const S = scene;

// ------------------------------------------------------------------ roter Stift und Tinte
const inkMat = new THREE.MeshStandardMaterial({color: RED, roughness: 0.55, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
function ink(pts, w, y) {const n = pts.length, pos = new Float32Array(n * 6), nor = new Float32Array(n * 6), idx = [];
  for (let i = 0; i < n; i++) {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)]; let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    const nx = -tz * w / 2, nz = tx * w / 2; pos.set([pts[i][0] + nx, y, pts[i][1] + nz, pts[i][0] - nx, y, pts[i][1] - nz], i * 6); nor.set([0, 1, 0, 0, 1, 0], i * 6);}
  for (let i = 0; i < n - 1; i++) idx.push(2 * i, 2 * i + 2, 2 * i + 1, 2 * i + 1, 2 * i + 2, 2 * i + 3);   // Vorderseite nach oben
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); geo.setIndex(idx); geo.setDrawRange(0, 0);
  const mesh = new THREE.Mesh(geo, inkMat); mesh.receiveShadow = true; S.add(mesh);
  return {mesh, pts, set(u) {geo.setDrawRange(0, Math.floor(clamp(u) * (n - 1)) * 6);}, head(u) {const f = clamp(u) * (n - 1), i = Math.min(n - 2, Math.floor(f)), r = f - i; return [lerp(pts[i][0], pts[i + 1][0], r), lerp(pts[i][1], pts[i + 1][1], r)];},
    get p0() {return pts[0];}, get p1() {return pts[n - 1];}};}
// Kreis wie von Hand: beginnt oben rechts, läuft gegen den Uhrzeigersinn etwas mehr als einmal herum
const circ = (cx, cz, rx, rz, n = 90) => [...Array(n)].map((_, i) => {const u = i / (n - 1), a = -0.75 - u * 1.12 * 2 * PI, k = 1 + 0.05 * Math.sin(u * 8) + 0.1 * u; return [cx + Math.cos(a) * rx * k, cz + Math.sin(a) * rz * k];});
const line = (x0, z0, x1, z1, n = 40, bow = 0.0008) => [...Array(n)].map((_, i) => {const u = i / (n - 1); return [lerp(x0, x1, u), lerp(z0, z1, u) - Math.sin(PI * u) * bow];});
// der Stift: Spitze im Ursprung, Schaft nach -x; Drehung um y (psi, Spitze zeigt nach (cos psi, -sin psi)), Neigung tau hebt das hintere Ende
const PEN = new THREE.Group(); PEN.rotation.order = 'YXZ'; S.add(PEN);
{const body = M(RED, {roughness: 0.35});
  add(PEN, new THREE.CylinderGeometry(0.0085, 0.0085, 0.11, 32).rotateZ(PI / 2), body, -0.069, 0, 0); add(PEN, new THREE.CylinderGeometry(0.0092, 0.0092, 0.045, 32).rotateZ(PI / 2), M(0xb5141f, {roughness: 0.3}), -0.139, 0, 0);
  add(PEN, new THREE.BoxGeometry(0.03, 0.002, 0.004), M(0xb5141f), -0.144, 0.0098, 0); add(PEN, new THREE.CylinderGeometry(0.0086, 0.0086, 0.026, 32).rotateZ(PI / 2), M(0xf2f2f2, {roughness: 0.5}), -0.044, 0, 0);
  add(PEN, new THREE.ConeGeometry(0.0085, 0.014, 32).rotateZ(-PI / 2), M(0x2a2a30), -0.007, 0, 0);}
const TAU = 0.65;   // Schreibhaltung: ab 0,55 berührt nur noch die Spitze das Papier

// ------------------------------------------------------------------ Station A: Geschenktisch
const voucherTex = (w = 1400, h = 700) => tex(w, h, (g) => {g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h);
  g.fillStyle = '#1f6f6a'; g.fillRect(0, 0, w * 0.3, h); for (let i = 0; i < 14; i++) {g.beginPath(); g.arc(w * 0.15, h * 0.5, 30 + i * 34, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.13)'; g.stroke();}
  g.fillStyle = '#f3e6c9'; g.fillRect(w * 0.15 - 70, h * 0.5 - 40, 140, 110); g.fillRect(w * 0.15 - 82, h * 0.5 - 72, 164, 40); g.fillStyle = '#1f6f6a'; g.fillRect(w * 0.15 - 9, h * 0.5 - 72, 18, 142);
  g.strokeStyle = '#f3e6c9'; g.lineWidth = 14; g.beginPath(); g.ellipse(w * 0.15 - 34, h * 0.5 - 92, 34, 20, 0.3, 0, 7); g.stroke(); g.beginPath(); g.ellipse(w * 0.15 + 34, h * 0.5 - 92, 34, 20, -0.3, 0, 7); g.stroke();
  g.setLineDash([16, 14]); g.strokeStyle = '#b9b2a3'; g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.3 + 2, 30); g.lineTo(w * 0.3 + 2, h - 30); g.stroke(); g.setLineDash([]);
  T2(g, 'GUTSCHEIN', w * 0.65, h * 0.22, '800 110px "Inter Tight"', '#1f6f6a'); T2(g, '50 €', w * 0.65, h * 0.5, '900 230px "Inter Tight"', '#24242c');
  T2(g, 'Frohe Weihnachten 2026', w * 0.65, h * 0.76, '500 50px Poppins', '#6d675c'); T2(g, 'Nr. 2026-1224-0815', w * 0.65, h * 0.86, '500 30px Poppins', '#a39c8f');});
// Umschlag: Rückseite unten, Gutschein dazwischen, Vorderseite oben, offene Lasche liegt flach über der Öffnung
const ENV = {x: -0.01, z: 0.075, w: 0.23, d: 0.118};
const ENVG = grp(S, ENV.x, 0, ENV.z);
const kraft = (w, h, base, txt) => tex(w, h, (g) => {g.fillStyle = base; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.06)' : 'rgba(80,50,20,0.07)'; g.fillRect(R() * w, R() * h, 2, 1 + R() * 3);}
  if (txt) T2(g, 'Für dich', w * 0.8, h * 0.78, '500 40px Poppins', 'rgba(90,60,30,0.55)');});
add(ENVG, new THREE.BoxGeometry(ENV.w, 0.0012, ENV.d), M(0xd2ad7c, {roughness: 0.9}), 0, 0.0006, 0);
add(ENVG, new THREE.BoxGeometry(ENV.w, 0.0012, ENV.d - 0.006), [M(0xd2ad7c), M(0xd2ad7c), M(0xffffff, {map: kraft(920, 448, '#d2ad7c', true), roughness: 0.9}), M(0xd2ad7c), M(0xd2ad7c), M(0xd2ad7c)], 0, 0.0042, 0.003);
{const sh = new THREE.Shape(); sh.moveTo(-ENV.w / 2, 0); sh.lineTo(ENV.w / 2, 0); sh.lineTo(0.004, 0.044); sh.quadraticCurveTo(0, 0.047, -0.004, 0.044); sh.closePath();
  const f = add(ENVG, new THREE.ExtrudeGeometry(sh, {depth: 0.0006, bevelEnabled: false}), M(0xc39a66, {roughness: 0.9}), 0, 0, -ENV.d / 2); f.rotation.x = -PI / 2;}
const VZ0 = 0.03 - ENV.z, VZ1 = -0.025 - ENV.z;   // Gutschein-Mitte relativ zum Umschlag: am Anfang halb drin, dann herausgezogen (Unterkante bleibt 9 mm im Umschlag)
const VOU = add(ENVG, new THREE.BoxGeometry(0.2, 0.0008, 0.1), [M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: voucherTex(), roughness: 0.55}), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0)], 0, 0.0024, VZ0);
// Stempelabdruck „ABGELAUFEN“ auf dem Gutschein
const STAMP = {x: 0.02, z: -0.03, ry: 0.2};
const IMP = (() => {const t = tex(1200, 400, (g, w, h) => {g.strokeStyle = REDS; g.lineWidth = 22; g.strokeRect(20, 20, w - 40, h - 40); g.lineWidth = 8; g.strokeRect(50, 50, w - 100, h - 100); T2(g, 'ABGELAUFEN', w / 2, h / 2 + 6, '900 190px "Inter Tight"', REDS);
    g.globalCompositeOperation = 'destination-out'; for (let i = 0; i < 2600; i++) {g.fillStyle = `rgba(0,0,0,${0.3 + R() * 0.7})`; g.beginPath(); g.arc(R() * w, R() * h, 1 + R() * 4, 0, 7); g.fill();}});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.04), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2}));
  m.rotation.set(-PI / 2, 0, STAMP.ry); m.position.set(STAMP.x, 0.0031, STAMP.z); m.receiveShadow = true; m.visible = false; S.add(m); return m;})();
// Abreißkalender: Heiligabend 2026, verliert im Einstieg die Tage bis Silvester
const CAL = {x: -0.135, z: -0.17};
const DAYN = {24: 'Donnerstag · Heiligabend', 25: 'Freitag · 1. Weihnachtstag', 26: 'Samstag · 2. Weihnachtstag', 27: 'Sonntag', 28: 'Montag', 29: 'Dienstag', 30: 'Mittwoch', 31: 'Donnerstag · Silvester'};
const dateTex = (d, crop = 0) => tex(800, 800 - crop, (g, w, h) => {g.translate(0, -crop); g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, 800);
  g.fillStyle = '#2b7a72'; g.fillRect(0, 0, w, 236); T2(g, 'DEZEMBER', w / 2, 118, '800 88px "Inter Tight"', '#ffffff'); T2(g, '2026', w / 2, 188, '600 52px "Inter Tight"', '#d6efe9');
  T2(g, String(d), w / 2, 470, '900 330px "Inter Tight"', '#24242c'); T2(g, DAYN[d], w / 2, 700, '500 46px Poppins', '#6d675c');});
const DT = {}, PT = {}; for (let d = 24; d <= 31; d++) {DT[d] = dateTex(d); PT[d] = dateTex(d, 50);}
const CALG = grp(S, CAL.x, 0, CAL.z), calTop = M(0xffffff, {map: DT[24], roughness: 0.85});
add(CALG, rb(0.112, 0.024, 0.112, 0.002), [M(0xf4f1e9), M(0xf4f1e9), calTop, M(0xf4f1e9), M(0xf4f1e9), M(0xf4f1e9)], 0, 0.012, 0);
add(CALG, new THREE.BoxGeometry(0.114, 0.005, 0.007), M(0x2a2a30, {roughness: 0.4, metalness: 0.5}), 0, 0.026, -0.0525);
const FLIPS = [1.1, 1.42, 1.7, 1.94, 2.15, 2.34, 2.52];   // 24 → 25 … 31, immer schneller ab „läuft ab“
const PAGES = FLIPS.map((t0, i) => {const G = grp(S, CAL.x, 0.0246, CAL.z - 0.049); const m = add(G, new THREE.BoxGeometry(0.112, 0.0005, 0.105), [M(0xf4f1e9), M(0xf4f1e9), M(0xffffff, {map: PT[24 + i], roughness: 0.85}), M(0xf4f1e9), M(0xf4f1e9), M(0xf4f1e9)], 0, 0, 0.0525); G.visible = false; return {G, t0};});
// Geschenk mit Schleife
const BOX = grp(S, 0.05, 0, -0.175);
{const G = BOX; const pap = M(0xffffff, {map: tex(512, 512, (g, w, h) => {g.fillStyle = '#26456f'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,0.85)';
    for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {const cx = x * 64 + (y % 2) * 32 + 16, cy = y * 64 + 24; g.beginPath(); for (let k = 0; k < 10; k++) {const r = k % 2 ? 4 : 10, a = k * PI / 5 - PI / 2; g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);} g.fill();}}), roughness: 0.6});
  add(G, rb(0.124, 0.07, 0.124, 0.004), pap, 0, 0.035, 0); const rib = M(0xf1e3c2, {roughness: 0.35, metalness: 0.15});
  add(G, new THREE.BoxGeometry(0.02, 0.0718, 0.1255), rib, 0, 0.0352, 0); add(G, new THREE.BoxGeometry(0.1255, 0.0718, 0.02), rib, 0, 0.0352, 0);
  const tear = (L, Wd) => {const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.bezierCurveTo(L * 0.25, Wd * 0.75, L * 0.85, Wd, L, 0); sh.bezierCurveTo(L * 0.85, -Wd, L * 0.25, -Wd * 0.75, 0, 0); return sh;};
  for (const a of [0.55, 0.55 + PI]) {const b = add(G, new THREE.ExtrudeGeometry(tear(0.046, 0.026), {depth: 0.006, bevelEnabled: true, bevelThickness: 0.004, bevelSize: 0.003, bevelSegments: 4, curveSegments: 24}), rib, 0, 0.074, 0);
    b.rotation.set(-PI / 2, 0, a); const f = add(G, new THREE.ExtrudeGeometry(tear(0.026, 0.012), {depth: 0.001, bevelEnabled: false, curveSegments: 20}), M(0xcdb88d, {roughness: 0.6}), Math.cos(a) * 0.014, 0.0845, -Math.sin(a) * 0.014, false); f.rotation.set(-PI / 2, 0, a);}
  add(G, new THREE.SphereGeometry(0.011, 20, 14), rib, 0, 0.081, 0).scale.set(1, 0.7, 1.15);
  for (const a of [-0.95, -2.2]) {const sh = new THREE.Shape(); sh.moveTo(0, -0.006); sh.lineTo(0.05, -0.008); sh.lineTo(0.044, 0); sh.lineTo(0.05, 0.008); sh.lineTo(0, 0.006); sh.closePath();
    const t = add(G, new THREE.ExtrudeGeometry(sh, {depth: 0.0015, bevelEnabled: false}), rib, 0, 0.0718, 0); t.rotation.set(-PI / 2, 0, a);}}
// Klebeband
const TAPE = grp(S, 0.19, 0, -0.2);
{const prof = [[0.026, 0], [0.037, 0], [0.037, 0.019], [0.026, 0.019]].map(p => new THREE.Vector2(...p)); add(TAPE, new THREE.LatheGeometry([...prof, prof[0]], 64), M(0xe9e2cf, {roughness: 0.25, transparent: true, opacity: 0.92}));
  const core = [[0.022, 0], [0.026, 0], [0.026, 0.0195], [0.022, 0.0195]].map(p => new THREE.Vector2(...p)); add(TAPE, new THREE.LatheGeometry([...core, core[0]], 64), M(0xb08a5a, {roughness: 0.9}));}
// Schere
const SCIS = grp(S, 0.19, 0, 0.0);
{const G = SCIS, steel = M(0xd6dbe1, {roughness: 0.22, metalness: 1}), grip = M(0x2c2f36, {roughness: 0.5});
  for (const s of [-1, 1]) {const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(s * 0.011, -0.004); sh.lineTo(s * 0.004, -0.1); sh.lineTo(0, -0.104); sh.closePath();
    const b = add(G, new THREE.ExtrudeGeometry(sh, {depth: 0.0018, bevelEnabled: false}), steel, 0, s > 0 ? 0.0036 : 0.0018, 0); b.rotation.x = PI / 2;
    const r = add(G, new THREE.TorusGeometry(0.018, 0.0055, 12, 32), grip, s * 0.017, 0.006, 0.036); r.rotation.x = PI / 2; r.scale.set(0.8, 1.15, 1);
    add(G, new THREE.BoxGeometry(0.007, 0.006, 0.02), grip, s * 0.009, 0.005, 0.012).rotation.y = s * 0.45;}
  add(G, new THREE.CylinderGeometry(0.0035, 0.0035, 0.008, 16), steel, 0, 0.004, 0);}
// Zimtsterne mit Zuckerguss
const COOK = [[0.1, 0.2, 0.2], [0.165, 0.205, -0.3], [0.2, 0.135, 0.9]].map(([x, z, r]) => {const G = grp(S, x, 0, z, r);
  const star = (ro, ri) => {const s = new THREE.Shape(); for (let k = 0; k < 10; k++) {const q = k % 2 ? ri : ro, a = k * PI / 5 - PI / 2; k ? s.lineTo(Math.cos(a) * q, Math.sin(a) * q) : s.moveTo(Math.cos(a) * q, Math.sin(a) * q);} s.closePath(); return s;};
  const c = add(G, new THREE.ExtrudeGeometry(star(0.024, 0.012), {depth: 0.006, bevelEnabled: true, bevelThickness: 0.0025, bevelSize: 0.002, bevelSegments: 3}), M(0xd49a58, {roughness: 0.85, bumpMap: NZ, bumpScale: 0.6}), 0, 0.0025, 0); c.rotation.x = -PI / 2;
  const i = add(G, new THREE.ExtrudeGeometry(star(0.02, 0.0095), {depth: 0.0012, bevelEnabled: true, bevelThickness: 0.0008, bevelSize: 0.0008, bevelSegments: 2}), M(0xfbf6ee, {roughness: 0.6}), 0, 0.0108, 0); i.rotation.x = -PI / 2; return G;});
// Tannenzweige oben rechts und unten links
const sprig = (x0, z0, ang, len) => {const G = grp(S, 0, 0, 0), NE = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0016, 0.0012, 0.016), M(0x2f6a46, {roughness: 0.7}), 260); NE.castShadow = true; NE.receiveShadow = true;
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), dx = Math.cos(ang), dz = Math.sin(ang);
  add(G, new THREE.CylinderGeometry(0.0016, 0.0022, len, 8).rotateZ(PI / 2), M(0x6b4a2b), x0 + dx * len / 2, 0.003, z0 + dz * len / 2).rotation.y = -ang;
  for (let i = 0; i < 260; i++) {const u = i / 260, s = (i % 2 ? 1 : -1), a = ang + s * (0.9 + R() * 0.4), x = x0 + dx * u * len, z = z0 + dz * u * len, r = 0.008 * (1 - u * 0.4);
    e.set(0, -a + PI / 2, 0); q.setFromEuler(e); m4.compose(V3(x + Math.cos(a) * r, 0.004 + R() * 0.003, z + Math.sin(a) * r), q, V3(1, 1, 1 - u * 0.35)); NE.setMatrixAt(i, m4);}
  G.add(NE); return G;};
const SPR = [];   // Tannenzweige ragten nur als grüne Spitzen ins Bild (unklar), deshalb weggelassen
// die Dinge, die am Ende weggezogen werden (Richtung, Weg)
const GOING = [[CALG, -1, -0.35, 0.5], [BOX, 0, -1, 0.55], [TAPE, 1, 0, 0.45], [SCIS, 1, 0, 0.45], ...COOK.map(G => [G, 1, 0, 0.5])].map(([G, dx, dz, d]) => {const l = Math.hypot(dx, dz); return {G, x: G.position.x, z: G.position.z, dx: dx / l * d, dz: dz / l * d};});
const GO0 = 21.45;   // drei Jahre später: der Weihnachtstisch ist abgeräumt, nur der vergessene Gutschein liegt noch da

// ------------------------------------------------------------------ Station B: 37 Monatsblätter (Dezember 2026, dann Januar 2027 bis Dezember 2029)
const YC = {2026: '#8a9a95', 2027: '#2b7a72', 2028: '#c98a1e', 2029: '#3b5b8c'};
const MON = ['JAN', 'FEB', 'MÄR', 'APR', 'MAI', 'JUN', 'JUL', 'AUG', 'SEP', 'OKT', 'NOV', 'DEZ'];
const SW = 0.064, SH = 0.074, PX = 0.072, BZ = 0.75;
const firstDow = (y, m) => (new Date(y, m, 1).getDay() + 6) % 7, daysIn = (y, m) => new Date(y, m + 1, 0).getDate();
const GXf = c => 0.06 + (c + 0.5) * 0.88 / 7, GYf = r => 0.52 + r * 0.078;
function monthTex(y, m, res, slash) {const w = res, h = Math.round(res * SH / SW);
  return tex(w, h, (g) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); g.fillStyle = YC[y]; g.fillRect(0, 0, w, h * 0.2);
    T2(g, String(y), w / 2, h * 0.106, `800 ${Math.round(h * 0.12)}px "Inter Tight"`, '#ffffff'); T2(g, MON[m], w / 2, h * 0.33, `800 ${Math.round(h * 0.165)}px "Inter Tight"`, '#24242c');
    'MDMDFSS'.split('').forEach((c, i) => T2(g, c, w * GXf(i), h * 0.445, `600 ${Math.round(h * 0.04)}px Poppins`, '#9a958a'));
    const f = firstDow(y, m), n = daysIn(y, m); for (let d = 1; d <= n; d++) {const k = f + d - 1; T2(g, String(d), w * GXf(k % 7), h * GYf(Math.floor(k / 7)), `600 ${Math.round(h * 0.05)}px Poppins`, k % 7 === 6 ? '#aaa397' : '#3a3a40');}
    if (slash) {g.strokeStyle = REDS; g.lineCap = 'round'; g.lineWidth = w * 0.05; g.beginPath(); g.moveTo(w * 0.2, h * 0.9); g.quadraticCurveTo(w * 0.47, h * 0.58, w * 0.82, h * 0.27); g.stroke();}});}
// Weltposition eines Tages auf einem Blatt
const dayPos = (s, d) => {const k = firstDow(s.y, s.m) + d - 1; return [s.x + (GXf(k % 7) - 0.5) * SW, s.z + (GYf(Math.floor(k / 7)) - 0.5) * SH];};
const rowZ = r => BZ + r * 0.082 + (r >= 1) * 0.041 + (r >= 3) * 0.016 + (r >= 5) * 0.016;
const SHEETS = [], sideM = M(0xf4f1e9, {roughness: 0.85});
const mkSheet = (y, m, r, c) => {const big = (y === 2026 || (y === 2029 && m === 11)), x = (c - 2.5) * PX, z = rowZ(r), G = grp(S, x, 0, z);
  const front = M(0xffffff, {map: monthTex(y, m, big ? 768 : 384, false), roughness: 0.85}), backM = big ? sideM : M(0xffffff, {map: monthTex(y, m, 384, true), roughness: 0.85});
  const mesh = add(G, new THREE.BoxGeometry(SW, 0.0012, SH), [sideM, sideM, front, backM, sideM, sideM], 0, 0.0006, 0); const s = {y, m, r, c, x, z, G, mesh}; SHEETS.push(s); return s;};
const D26 = mkSheet(2026, 11, 0, 5);
for (let r = 1; r <= 6; r++) for (let c = 0; c < 6; c++) mkSheet(2027 + Math.floor((r - 1) / 2), ((r - 1) % 2) * 6 + c, r, c);
const D29 = SHEETS[SHEETS.length - 1], D29S = [13.1, 13.55], D29DZ = 0.095;   // der Dezember 2029 rutscht vor dem Heranzoomen aus dem Raster nach unten (frei liegend, nichts darüber)
// Auftauchen: Dezember 2026 zuerst, dann alle 36 Monate als Welle bis „drei Jahre“
D26.pop = 3.5; SHEETS.slice(1).forEach((s, i) => {s.pop = 3.8 + i * 0.036;});   // schon während der Fahrt, damit das Bild nie leer ist
// Welle: 35 Monate werden umgedreht und sind abgehakt, der Dezember 2029 bleibt liegen
const FLIP0 = 11.95; SHEETS.slice(1, -1).forEach((s, i) => {s.flip = FLIP0 + i * 0.032;});
// Kreis um den 31.12.2026, Aufkleber auf dem 24.12.2026, Kreis um den 31.12.2029
const P31a = dayPos(D26, 31), P24 = dayPos(D26, 24), P31b = dayPos({...D29, z: D29.z + D29DZ}, 31);
const INK1 = ink(circ(P31a[0], P31a[1], 0.0054, 0.0041), 0.00075, 0.00145), INK2 = ink(circ(P31b[0], P31b[1], 0.0054, 0.0041), 0.00075, 0.00145);
const DRAW1 = [7.55, 8.2], DRAW2 = [13.9, 14.55], STICK = 9.6;
const STK = (() => {const t = tex(300, 210, (g, w, h) => {g.fillStyle = '#1f6f6a'; g.beginPath(); g.roundRect(0, 0, w, h, 46); g.fill(); T2(g, '24', w / 2, h / 2 + 4, '800 150px "Inter Tight"', '#ffffff');});
  const m = new THREE.Mesh(roundCard(0.0074, 0.0052, 0.0016, 0.0003), [M(0xffffff, {map: t, roughness: 0.4}), M(0x1f6f6a, {roughness: 0.4})]); m.position.set(P24[0], 0.0012, P24[1]); m.castShadow = true; m.receiveShadow = true; S.add(m); return m;})();

// ------------------------------------------------------------------ Station C: Gutschein mit „1 Jahr“ und Richterhammer
const C = {x: 0.7, z: 1.303}, CARD2 = {x: 0.7, z: 1.2, w: 0.2, d: 0.1};
let STRIKE;
{const w = 1400, h = 700, t = tex(w, h, (g) => {g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.fillStyle = '#6b5b95'; g.fillRect(0, 0, w * 0.3, h);
    for (let i = 0; i < 14; i++) {g.beginPath(); g.arc(w * 0.15, h * 0.5, 30 + i * 34, 0, 7); g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,0.13)'; g.stroke();}
    g.fillStyle = '#f3e6c9'; g.beginPath(); for (let k = 0; k < 10; k++) {const r = k % 2 ? 34 : 82, a = k * PI / 5 - PI / 2; g.lineTo(w * 0.15 + Math.cos(a) * r, h * 0.5 + Math.sin(a) * r);} g.fill();
    g.setLineDash([16, 14]); g.strokeStyle = '#b9b2a3'; g.lineWidth = 5; g.beginPath(); g.moveTo(w * 0.3 + 2, 30); g.lineTo(w * 0.3 + 2, h - 30); g.stroke(); g.setLineDash([]);
    T2(g, 'GUTSCHEIN', w * 0.65, h * 0.17, '800 96px "Inter Tight"', '#6b5b95'); T2(g, '25 €', w * 0.65, h * 0.43, '900 190px "Inter Tight"', '#24242c');
    g.font = '700 104px Poppins'; const a = 'gültig: ', b = '1 Jahr', wa = g.measureText(a).width, wb = g.measureText(b).width, x0 = w * 0.65 - (wa + wb) / 2;
    g.font = '500 104px Poppins'; const wa2 = g.measureText(a).width; T2(g, a, x0 + wa - wa2, h * 0.76, '500 104px Poppins', '#6d675c', 'left'); T2(g, b, x0 + wa, h * 0.76, '700 104px Poppins', '#24242c', 'left');
    const X = px => CARD2.x + (px / w - 0.5) * CARD2.w, Z = py => CARD2.z + (py / h - 0.5) * CARD2.d;
    STRIKE = [X(x0 + wa - 22), Z(h * 0.775), X(x0 + wa + wb + 24), Z(h * 0.755)];});
  const m = add(S, new THREE.BoxGeometry(CARD2.w, 0.0012, CARD2.d), [M(0xfbf8f0), M(0xfbf8f0), M(0xffffff, {map: t, roughness: 0.55}), M(0xfbf8f0), M(0xfbf8f0), M(0xfbf8f0)], CARD2.x, 0.0006, CARD2.z); CARD2.m = m;}
const INK3 = ink(line(STRIKE[0], STRIKE[1], STRIKE[2], STRIKE[3]), 0.0016, 0.00145), DRAW3 = [19.62, 19.98];
// Richterhammer auf dem runden Klangholz: Drehpunkt am Griffende, der Kopf liegt in Ruhe auf dem Holz
const GV = {px: 0.838, pz: 1.37, L: 0.2}, TH0 = Math.asin(0.027 / 0.2);
const wood = M(0x9a6a3c, {roughness: 0.55, bumpMap: NZ, bumpScale: 0.3}), woodD = M(0x5e3b1f, {roughness: 0.5});
const BLOCK = add(S, new THREE.CylinderGeometry(0.048, 0.05, 0.014, 64), wood, GV.px - GV.L * Math.cos(TH0), 0.007, GV.pz);
const GAV = grp(S, GV.px, 0.007, GV.pz);
{add(GAV, new THREE.CylinderGeometry(0.0065, 0.007, GV.L, 24).rotateZ(PI / 2), wood, -GV.L / 2, 0, 0); add(GAV, new THREE.SphereGeometry(0.0085, 20, 14), woodD, -0.002, 0, 0);
  add(GAV, new THREE.CylinderGeometry(0.02, 0.02, 0.085, 40).rotateX(PI / 2), wood, -GV.L, 0, 0);
  for (const s of [-1, 1]) {add(GAV, new THREE.CylinderGeometry(0.0204, 0.0204, 0.006, 40).rotateX(PI / 2), woodD, -GV.L, 0, s * 0.03); add(GAV, new THREE.CylinderGeometry(0.0175, 0.02, 0.004, 40).rotateX(PI / 2), wood, -GV.L, 0, s * 0.0445);}}
const GLIFT = [17.6, 18.55], GHIT = 19.1;

// ------------------------------------------------------------------ Stempel „ABGELAUFEN“
const STG = grp(S, 0, 0, 0); STG.rotation.y = STAMP.ry;
{add(STG, new THREE.BoxGeometry(0.124, 0.004, 0.042), M(0x2c2c32, {roughness: 0.8}), 0, 0.002, 0); add(STG, rb(0.13, 0.022, 0.048, 0.004), M(0xc89a64, {roughness: 0.6, bumpMap: NZ, bumpScale: 0.2}), 0, 0.015, 0);
  add(STG, new THREE.CylinderGeometry(0.011, 0.014, 0.045, 32), M(0x7a4a2a, {roughness: 0.5}), 0, 0.048, 0); add(STG, new THREE.SphereGeometry(0.019, 32, 20), M(0x7a4a2a, {roughness: 0.45}), 0, 0.078, 0).scale.set(1, 0.8, 1);}
const STY0 = 0.0028, STHI = 0.13;   // Unterkante beim Abdruck (Oberseite des Gutscheins), Flughöhe
function stampAt(v) {let x = 0.5, y = STHI; const hit = 22.93; IMP.visible = v >= hit;   // Abdruck unabhängig vom vorher gezeigten Bild
  if (v < 21.75 || v > 23.8) {STG.visible = false; return;} STG.visible = true;
  if (v < 22.5) x = lerp(0.5, STAMP.x, eio(seg(v, 21.75, 22.5)));
  else if (v < 23.3) {x = STAMP.x; y = v < hit ? lerp(STHI, STY0, ei(seg(v, 22.72, hit))) : v < 23.08 ? STY0 : lerp(STY0, STHI, eo(seg(v, 23.08, 23.3)));}
  else x = lerp(STAMP.x, 0.5, ei(seg(v, 23.3, 23.8)));
  STG.position.set(x, y, STAMP.z);}

// ------------------------------------------------------------------ Ende: 17 vergessene Gutscheine rund um den Umschlag
const CARDS = [];
{const kinds = [['Buchhandlung', '20 €', '#3b5b8c'], ['Kino', '2 Tickets', '#24242c'], ['Pizzeria', '15 €', '#d08f22'], ['Mode', '50 €', '#f2c4ce'], ['Wellness', '1 Massage', '#8fb8de'], ['Café', '10 €', '#c9a27e'],
    ['Musik', '3 Monate', '#6b5b95'], ['Tankstelle', '30 €', '#2b7a72'], ['Spiele', '25 €', '#a5c882'], ['Blumen', '20 €', '#e8a0b4'], ['Fitness', '1 Monat', '#4a4f5c'], ['Drogerie', '15 €', '#f0d58c'],
    ['Elektronik', '50 €', '#5d7fb0'], ['Reisen', '100 €', '#7fb7a4'], ['Baumarkt', '25 €', '#e3a15f'], ['Parfümerie', '40 €', '#b9a3d6'], ['Schuhe', '30 €', '#3d6b5a']];
  const light = c => {const n = parseInt(c.slice(1), 16); return ((n >> 16) * 0.3 + ((n >> 8) & 255) * 0.59 + (n & 255) * 0.11) > 160;};
  const cardT = (k, i) => tex(860, 540, (g, w, h) => {const [lab, amt, col] = k, dark = light(col) ? '#24242c' : '#ffffff', st = i % 3;
    if (st === 1) {g.fillStyle = '#fbf8f0'; g.fillRect(0, 0, w, h); g.fillStyle = col; g.fillRect(0, 0, w * 0.28, h); g.setLineDash([12, 10]); g.strokeStyle = '#b9b2a3'; g.lineWidth = 4; g.beginPath(); g.moveTo(w * 0.28 + 2, 20); g.lineTo(w * 0.28 + 2, h - 20); g.stroke(); g.setLineDash([]);
      T2(g, 'GUTSCHEIN', w * 0.64, h * 0.24, '800 62px "Inter Tight"', light(col) ? '#6d675c' : col); T2(g, amt, w * 0.64, h * 0.52, `900 ${amt.length > 5 ? 84 : 120}px "Inter Tight"`, '#24242c'); T2(g, lab, w * 0.64, h * 0.8, '500 44px Poppins', '#6d675c'); return;}
    g.fillStyle = col; g.fillRect(0, 0, w, h);
    if (st === 0) {g.fillStyle = 'rgba(255,255,255,0.13)'; g.beginPath(); g.arc(w * 0.86, h * 0.1, 300, 0, 7); g.fill(); g.beginPath(); g.arc(w * 0.86, h * 0.1, 190, 0, 7); g.fill();}
    else {g.fillStyle = 'rgba(0,0,0,0.1)'; g.beginPath(); g.moveTo(w * 0.55, 0); g.lineTo(w, 0); g.lineTo(w, h); g.lineTo(w * 0.3, h); g.fill();}
    T2(g, 'GESCHENKKARTE', 56, 74, '700 34px Poppins', dark, 'left'); T2(g, lab, 56, 136, '800 64px "Inter Tight"', dark, 'left'); T2(g, amt, w - 56, h - 92, `900 ${amt.length > 5 ? 86 : 120}px "Inter Tight"`, dark, 'right');});
  const POS = [[-0.16, -0.135, 0], [-0.06, -0.135, 0], [0.04, -0.135, 0], [0.14, -0.135, 0], [-0.21, -0.045, 1], [-0.21, 0.06, 1], [-0.21, 0.165, 1], [0.19, -0.045, 1], [0.19, 0.06, 1], [0.19, 0.165, 1],
    [-0.065, 0.205, 0], [0.045, 0.205, 0], [-0.21, -0.215, 0], [-0.11, -0.215, 0], [-0.01, -0.215, 0], [0.09, -0.215, 0], [0.19, -0.215, 0]];
  const geo = roundCard(0.086, 0.054, 0.004, 0.0008), cx = -0.01, cz = 0.03;
  POS.forEach(([x, z, rot], i) => {const k = kinds[i], m = new THREE.Mesh(geo, [M(0xffffff, {map: cardT(k, i), roughness: i % 3 === 1 ? 0.8 : 0.4}), M(new THREE.Color(i % 3 === 1 ? '#fbf8f0' : k[2]), {roughness: 0.5})]);
    m.castShadow = m.receiveShadow = true; m.rotation.y = rot ? (i % 2 ? PI / 2 : -PI / 2) : 0; m.position.set(x, 0, z); m.visible = false; S.add(m); CARDS.push({m, x, z, d: Math.hypot(x - cx, z - cz)});});
  [...CARDS].sort((a, b) => a.d - b.d).forEach((c, i) => {c.t0 = 24.15 + i * 0.062;});}

// Start so hoch, dass der Titel auf freiem Papier steht und nicht auf dem Geschenk
// ------------------------------------------------------------------ Kamera (von oben; x/z = Bildmitte, h = Höhe, rot = Drehung, hop = Bogen nach oben während der Fahrt)
const BO = [0, 1.121, 3.0];
const KEYS = [[0, -0.01, -0.095, 1.35, 0.015], [2.4, 0, 0.018, 2.2, 0], [3.2, 0, 0.022, 2.17, 0], [4.35, ...BO, 0, 0.1], [5.95, 0, 1.119, 2.94, 0],
  [6.95, D26.x, D26.z + 0.003, 0.46, 0], [11.1, D26.x, D26.z + 0.003, 0.4, 0], [11.85, ...BO, 0], [13.1, 0, 1.119, 2.94, 0],
  [13.8, D29.x, D29.z + D29DZ + 0.002, 0.46, 0], [15.15, D29.x, D29.z + D29DZ + 0.002, 0.44, 0], [16.15, C.x, C.z, 1.6, 0, 0.3], [20.85, C.x, C.z, 1.55, 0],
  [21.85, -0.01, -0.03, 1.45, 0, 0.45], [23.45, -0.01, -0.03, 1.4, 0], [24.45, -0.01, 0.03, 2.6, 0], [END_V + 0.2, -0.01, 0.03, 2.72, 0]];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], u = eio(seg(v, a[0], b[0]));
  const x = lerp(a[1], b[1], u), z = lerp(a[2], b[2], u), h = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), u) + (b[5] || 0) * Math.sin(PI * u)), r = lerp(a[4], b[4], u);
  cam.position.set(x, h, z + 0.0001); cam.up.set(Math.sin(r), 0, -Math.cos(r)); cam.lookAt(x, 0, z);}

// ------------------------------------------------------------------ Stift: Schlüsselstellen [t, x, z, psi, tau, Höhe, Bogen]; beim Schreiben folgt die Spitze der Tinte
const PSI_W = 3 * PI / 4, PB1 = [0.252, D26.z + 0.03], PB2 = [0.252, D29.z + 0.03], PC = [0.565, 1.13];
const PK = [[0, 0.0, 0.205, 0, 0, 0], [2.95, 0.0, 0.205, 0, 0, 0], [4.2, ...PB1, PI / 2, 0, 0, 0.03], [7.05, ...PB1, PI / 2, 0, 0],
  [7.45, INK1.p0[0] + 0.003, INK1.p0[1] + 0.003, PSI_W, TAU, 0.006], [DRAW1[0], ...INK1.p0, PSI_W, TAU, 0], [DRAW1[1], ...INK1.p1, PSI_W, TAU, 0], [8.35, INK1.p1[0] + 0.004, INK1.p1[1] + 0.004, PSI_W, TAU, 0.008], [8.85, ...PB1, PI / 2, 0, 0],
  [11.95, ...PB1, PI / 2, 0, 0], [13.2, ...PB2, PI / 2, 0, 0], [13.45, ...PB2, PI / 2, 0, 0], [13.8, INK2.p0[0] + 0.003, INK2.p0[1] + 0.003, PSI_W, TAU, 0.006], [DRAW2[0], ...INK2.p0, PSI_W, TAU, 0], [DRAW2[1], ...INK2.p1, PSI_W, TAU, 0],
  [14.7, INK2.p1[0] + 0.004, INK2.p1[1] + 0.004, PSI_W, TAU, 0.008], [15.15, ...PB2, PI / 2, 0, 0], [16.2, ...PC, PI / 2, 0, 0, 0.03], [19.25, ...PC, PI / 2, 0, 0],
  [19.55, INK3.p0[0] - 0.003, INK3.p0[1] + 0.003, PSI_W, TAU, 0.006], [DRAW3[0], ...INK3.p0, PSI_W, TAU, 0], [DRAW3[1], ...INK3.p1, PSI_W, TAU, 0], [20.12, INK3.p1[0] + 0.004, INK3.p1[1] + 0.004, PSI_W, TAU, 0.008], [20.5, ...PC, PI / 2, 0, 0], [99, ...PC, PI / 2, 0, 0]];
const DRAWS = [[DRAW1, INK1], [DRAW2, INK2], [DRAW3, INK3]];
function penAt(v) {let x, z, psi, tau, lift; const D = DRAWS.find(([d]) => v >= d[0] && v <= d[1]);
  let i = 0; while (i < PK.length - 2 && v > PK[i + 1][0]) i++; const a = PK[i], b = PK[i + 1], u = D ? 0 : eio(seg(v, a[0], b[0]));
  if (D) {[x, z] = D[1].head(sm(seg(v, D[0][0], D[0][1]))); psi = PSI_W; tau = TAU; lift = 0;}
  else {x = lerp(a[1], b[1], u); z = lerp(a[2], b[2], u); psi = lerp(a[3], b[3], u); tau = lerp(a[4], b[4], u); lift = lerp(a[5], b[5], u) + (b[6] || 0) * Math.sin(PI * u);}
  const k = tau / TAU; PEN.position.set(x, 0.0092 * (1 - k) + 0.00145 * k + lift, z); PEN.rotation.set(0, psi, -tau);}

// ------------------------------------------------------------------ Texte im Bild
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = [['Dieser Gutschein läuft ab,', 4], ['und du merkst es nicht.', 5], ['Ein Gutschein ohne Datum', 4], ['gilt drei Jahre.', 3], ['Die Frist startet aber erst', 5], ['am Ende des Jahres.', 4],
  ['Bekommst du ihn an Weihnachten 2026,', 6], ['gilt er bis zum 31. Dezember 2029.', 7], ['Und steht nur ein Jahr drauf?', 6], ['Gerichte haben so kurze Fristen schon gekippt,', 7], ['zum Beispiel bei Amazon.', 4],
  ['Nach drei Jahren', 3], ['kann der Laden aber ablehnen.', 5], ['Wie viele vergessene Gutscheine', 4], ['liegen bei dir?', 3]];
const SUBS = []; {let i = 0; SUBG.forEach(([s, n]) => {SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;}); if (i !== wordsN.length) console.log('LOG Wortzahl passt nicht', i, wordsN.length); for (let k = 0; k < SUBS.length - 1; k++) SUBS[k][1] = Math.min(SUBS[k][1], SUBS[k + 1][0]);}
const TITLES = [[-1, 3.25, 'Dein Gutschein läuft ab'], [23.9, OUT0, 'Wie viele Gutscheine<br>liegen bei dir?']];
const NUMS = [[4.9, 7.35, '3 Jahre', 'gilt ein Gutschein ohne Datum'], [7.6, 9.35, '31.12.2026', 'Ende des Jahres: Hier startet die Frist'], [11.9, 13.25, '36 Monate', 'von Januar 2027 bis Dezember 2029'],
  [13.8, 15.4, '31.12.2029', 'letzter Tag für einen Gutschein von Weihnachten 2026'], [15.8, 17.4, '1 Jahr', 'steht auf manchen Gutscheinen'],
  [17.55, 21.0, 'unwirksam', 'urteilte das OLG München 2008 über ein Jahr Frist bei Amazon-Gutscheinen'], [21.5, 23.75, 'nach 3 Jahren', 'darf der Laden das Einlösen ablehnen']];
const SRC = 'Quellen: §§ 195, 199 BGB · OLG München, Urteil vom 17.01.2008, 29 U 3193/07 · Verbraucherzentrale · Modell vereinfacht';
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
let lastNum = '', lastTitle = '', lastSub = '';
$('src').textContent = SRC;
function overlays(v) {const ti = TITLES.find(q => v >= q[0] && v < q[1]); const tt = ti ? ti[2] : ''; if (tt !== lastTitle) {$('title').innerHTML = tt; lastTitle = tt;}
  $('title').style.opacity = ti ? (ti[0] < 0 ? 1 - seg(v, ti[1] - 0.22, ti[1]) : fadeIn(v, ti[0], ti[1])) : 0; $('title').style.transform = ti && ti[0] >= 0 ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {$('num').innerHTML = html; lastNum = html;} $('num').style.opacity = fadeIn(v, n[0], n[1]); $('num').style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else $('num').style.opacity = 0;
  const s = SUBS.find(q => v >= q[0] && v < q[1]); const st = s ? s[2] : ''; if (st !== lastSub) {$('sub').textContent = st; lastSub = st;}
  $('sub').style.opacity = s ? Math.min(1, (v - s[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0;
  $('src').style.opacity = 1 - seg(v, OUT0 - 0.1, OUT0 + 0.25); $('logo').style.opacity = 1 - seg(v, OUT0, OUT0 + 0.35);}
// Outro: das Bild wird dunkler, „function“ blendet Buchstabe für Buchstabe ein, der rote Punkt ploppt auf
const endG = $('end').getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010; endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LWID = endG.measureText('function').width, DW = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LWID + DW) / 2, DOTX = LX + LWID + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#1d3a33'); bg.addColorStop(0.55, '#122822'); bg.addColorStop(1, '#050c0a');   // dunkles Tannengrün passend zum Mint-Papier
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(6,14,12,${0.4 * f})`); g.addColorStop(1, 'rgba(6,14,12,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = REDS; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = REDS; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ das Bild zur Stimm-Zeit v
function setT(v) {camAt(v);
  // A: Gutschein rutscht heraus, Kalenderblätter fliegen nach links weg
  VOU.position.z = lerp(VZ0, VZ1, eo(seg(v, 0.0, 0.85)));
  const nf = FLIPS.filter(t => v >= t).length; if (calTop.map !== DT[24 + nf]) {calTop.map = DT[24 + nf]; calTop.needsUpdate = true;}
  for (const P of PAGES) {const u1 = seg(v, P.t0, P.t0 + 0.14), u2 = seg(v, P.t0 + 0.1, P.t0 + 0.55); P.G.visible = v >= P.t0 && u2 < 1;
    if (!P.G.visible) continue; P.G.position.set(CAL.x - 0.45 * ei(u2) - 0.02 * u2, 0.0246 + 0.09 * eo(u2), CAL.z - 0.049 + 0.03 * u2); P.G.rotation.set(-(0.55 * sm(u1) + 0.35 * u2), 0.5 * u2, 0);}
  for (const O of GOING) {const u = eio(seg(v, GO0, GO0 + 0.6)); O.G.position.set(O.x + O.dx * u, 0, O.z + O.dz * u); O.G.visible = u < 1;}
  // B: Blätter tauchen auf und werden in einer Welle umgedreht
  for (const s of SHEETS) {const p = popIn(v, s.pop, 0.35); s.G.visible = p > 0.01; if (!s.G.visible) continue;
    const th = s.flip ? PI * eio(seg(v, s.flip, s.flip + 0.32)) : 0; if (s === D29) s.G.position.z = D29.z + D29DZ * eio(seg(v, D29S[0], D29S[1])); s.G.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); s.G.rotation.x = th;
    s.G.position.y = 0.037 * Math.sin(th) + 0.0012 * Math.max(0, -Math.cos(th)) + 0.012 * (1 - Math.min(1, p));}
  INK1.set(sm(seg(v, DRAW1[0], DRAW1[1]))); INK2.set(sm(seg(v, DRAW2[0], DRAW2[1]))); INK3.set(sm(seg(v, DRAW3[0], DRAW3[1])));
  {const p = popIn(v, STICK, 0.3); STK.visible = p > 0.01; STK.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); STK.position.y = 0.0012 + 0.004 * (1 - Math.min(1, p));}
  // C: Gutschein erscheint, Hammer hebt sich und schlägt zu
  {const p = popIn(v, 15.95, 0.38); CARD2.m.visible = p > 0.01; CARD2.m.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); CARD2.m.position.y = 0.0006 + 0.01 * (1 - Math.min(1, p));}
  {let th = TH0; if (v >= GLIFT[0] && v < GHIT - 0.14) th = lerp(TH0, 0.85, eio(seg(v, GLIFT[0], GLIFT[1]))); else if (v >= GHIT - 0.14 && v < GHIT) th = lerp(0.85, TH0, ei(seg(v, GHIT - 0.14, GHIT))); else if (v >= GHIT) th = TH0 + 0.07 * Math.sin(PI * seg(v, GHIT, GHIT + 0.2));
    GAV.rotation.z = -th;}
  stampAt(v); penAt(v);
  for (const c of CARDS) {const p = popIn(v, c.t0, 0.34); c.m.visible = p > 0.01; c.m.scale.set(Math.max(1e-3, p), 1, Math.max(1e-3, p)); c.m.position.y = 0.014 * (1 - Math.min(1, p));}
  overlays(v); outro(v);}
window.setT = setT;
// Prüfung: Grundflächen fester Dinge dürfen sich nicht überschneiden (Abstand in m, negativ = Überschneidung); CHECK(v) prüft den Zustand zur Zeit v
const SOLID = [['Kalender', CALG], ['Geschenk', BOX], ['Klebeband', TAPE], ['Schere', SCIS], ...COOK.map((G, i) => ['Stern' + i, G]), ['Umschlag', ENVG], ['Stift', PEN], ...SPR.map((G, i) => ['Zweig' + i, G]),
  ...SHEETS.map(s => [`Blatt ${MON[s.m]} ${s.y}`, s.G]), ['Gutschein 1 Jahr', CARD2.m], ['Klangholz', BLOCK], ['Hammer', GAV], ...CARDS.map((c, i) => ['Karte' + i, c.m])];
window.CHECK = (v, thr = 0.004) => {setT(v); const vis = SOLID.filter(([, o]) => {let p = o; while (p) {if (!p.visible) return false; p = p.parent;} return true;});
  const bx = vis.map(([n, o]) => {o.updateMatrixWorld(true); return [n, new THREE.Box3().setFromObject(o)];}), out = [];
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) {const a = bx[i][1], b = bx[j][1], dx = Math.max(a.min.x - b.max.x, b.min.x - a.max.x), dz = Math.max(a.min.z - b.max.z, b.min.z - a.max.z), d = Math.max(dx, dz); if (d < thr) out.push([bx[i][0], bx[j][0], +d.toFixed(4)]);}
  return out;};
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
