// „Was wäre, wenn die Grünen allein regieren würden?“ – Stiltest s=1 „Modellland“ (19.12.2026).
// Helles Architekturmodell eines Landschaftsausschnitts auf einer dicken Schichtholzplatte, zart koloriert wie ein Kartonmodell:
// Felder in blassem Salbeigrün, Stroh und Sand, Bäume in hellem Grün, Dächer in blassem Ziegelton, Kraftwerk in warmem Hellgrau.
// Das kräftige Grün zeigt alles, was die Regierung verändert (Windräder, Solarfeld, Solardächer, Zug), Rot nur der Ring des Tempolimit-Schilds.
// Eine sechsspurige Autobahn zieht schräg durch das Modell, über ihr eine Schilderbrücke mit runder Klapptafel:
// erst das Aufhebungszeichen, dann (0,8–1,6 s) klappt sie über die waagerechte Achse auf „130“.
// Kamera: beginnt nah an der Tafel (kein Windrad im Bild) und fährt in 4 s zurück und nach oben, bis das ganze Modell zu sehen ist.
// ?t=<Sekunde 0–4> für ein Standbild, window.renderFrame(f) für Clips (30 fps, 120 Bilder). Alles hängt nur von der Zeit ab.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {VignetteShader} from 'three/addons/shaders/VignetteShader.js';
import {N8AOPass} from 'n8ao';

const W = 1080, H = 1920, PI = Math.PI, RED = '#E01E2B', GREEN = '#1E9E46';
const Q = new URLSearchParams(location.search);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));

// ---------- Renderer ----------
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMappingExposure = 1.0; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(28, W / H, 1, 600);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw, srgb = true) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0, cast = true) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = cast; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.01, s = 2) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.85, metalness: 0, ...o});
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, smooth = x => x * x * (3 - 2 * x);
const $ = id => document.getElementById(id);
const rng = s => () => {s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
const paint = (geo, hex) => {const c = new THREE.Color(hex), n = geo.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) {a[i * 3] = c.r; a[i * 3 + 1] = c.g; a[i * 3 + 2] = c.b;} geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); return geo;};
const moved = (geo, x, y, z) => {geo.translate(x, y, z); return geo;};
const merge = list => mergeGeometries(list.map(g => g.index ? g.toNonIndexed() : g), false);
const inst = (par, geo, mat, list, cast = true) => {const m = new THREE.InstancedMesh(geo, mat, list.length), d = new THREE.Object3D();   // list: {p:[x,y,z], r:[rx,ry,rz], s:[sx,sy,sz], c}
  list.forEach((o, i) => {d.position.set(...o.p); d.rotation.set(...(o.r || [0, 0, 0])); const s = o.s || [1, 1, 1]; d.scale.set(...(typeof s === 'number' ? [s, s, s] : s)); d.updateMatrix(); m.setMatrixAt(i, d.matrix); if (o.c) m.setColorAt(i, new THREE.Color(o.c));});
  m.castShadow = cast; m.receiveShadow = true; m.frustumCulled = false; par.add(m); return m;};

// ---------- Maße und Koordinaten ----------
// Welt: x nach rechts, z nach vorn (zur Kamera), y nach oben. Die Landschaftsplatte reicht von −BX…BX und −BZ…BZ, Oberkante bei y = G.
// Autobahn-Koordinaten (a, b): b läuft die Autobahn entlang (auf die Kamera zu), a quer dazu (von der Kamera aus nach rechts).
const BX = 7.5, BZ = 6, G = 0.12;
const HA = -40 * PI / 180, hx = Math.sin(HA), hz = Math.cos(HA), C0 = -0.5, C1 = 1.0;
const Wp = (a, b) => [C0 + b * hx + a * hz, C1 + b * hz - a * hx];
const Lp = (x, z) => {const dx = x - C0, dz = z - C1; return [dx * hz - dz * hx, dx * hx + dz * hz];};
const W3 = (a, y, b) => {const p = Wp(a, b); return V3(p[0], y, p[1]);};
function lineRange(a, m = 0) {let lo = -1e9, hi = 1e9;   // Bereich von b, in dem die Linie a = const auf der Platte liegt
  for (const [p, d, B] of [[C0 + a * hz, hx, BX - m], [C1 - a * hx, hz, BZ - m]]) {const t1 = (-B - p) / d, t2 = (B - p) / d; lo = Math.max(lo, Math.min(t1, t2)); hi = Math.min(hi, Math.max(t1, t2));}
  return [lo, hi];}
function clip(poly, X = BX, Z = BZ) {   // Sutherland–Hodgman gegen das Rechteck der Platte
  const planes = [[1, 0, X], [-1, 0, X], [0, 1, Z], [0, -1, Z]]; let out = poly;
  for (const [nx, nz, d] of planes) {const inp = out; out = []; if (!inp.length) break;
    for (let i = 0; i < inp.length; i++) {const a = inp[i], b = inp[(i + 1) % inp.length], da = d - (a[0] * nx + a[1] * nz), db = d - (b[0] * nx + b[1] * nz);
      if (da >= 0) out.push(a); if ((da >= 0) !== (db >= 0)) {const u = da / (da - db); out.push([a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u]);}}}
  return out;}
const rectL = (a0, a1, b0, b1) => clip([Wp(a0, b0), Wp(a1, b0), Wp(a1, b1), Wp(a0, b1)]);
const area = p => {let s = 0; for (let i = 0; i < p.length; i++) {const a = p[i], b = p[(i + 1) % p.length]; s += a[0] * b[1] - b[0] * a[1];} return Math.abs(s) / 2;};
function slab(poly, y0, y1, uv = (x, z) => [x, z]) {   // Platte mit senkrechten Kanten über einem (sternförmigen) Grundriss
  const n = poly.length; let cx = 0, cz = 0; for (const p of poly) {cx += p[0]; cz += p[1];} cx /= n; cz /= n;
  const P = [], N = [], U = [], v = (x, y, z, nx, ny, nz) => {P.push(x, y, z); N.push(nx, ny, nz); const q = uv(x, z); U.push(q[0], q[1]);};
  for (let i = 0; i < n; i++) {let a = poly[i], b = poly[(i + 1) % n];
    if ((a[1] - cz) * (b[0] - cx) - (a[0] - cx) * (b[1] - cz) < 0) [a, b] = [b, a];
    v(cx, y1, cz, 0, 1, 0); v(a[0], y1, a[1], 0, 1, 0); v(b[0], y1, b[1], 0, 1, 0);
    a = poly[i]; b = poly[(i + 1) % n]; let nx = b[1] - a[1], nz = -(b[0] - a[0]); const l = Math.hypot(nx, nz) || 1; nx /= l; nz /= l;
    if (nx * ((a[0] + b[0]) / 2 - cx) + nz * ((a[1] + b[1]) / 2 - cz) < 0) {nx = -nx; nz = -nz;}
    const flip = -(b[1] - a[1]) * nx + (b[0] - a[0]) * nz < 0;
    for (const [p, y] of flip ? [[a, y0], [b, y1], [b, y0], [a, y0], [a, y1], [b, y1]] : [[a, y0], [b, y0], [b, y1], [a, y0], [b, y1], [a, y1]]) v(p[0], y, p[1], nx, 0, nz);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); return g;}
const uvL = (fa, fb = fa) => (x, z) => {const q = Lp(x, z); return [q[0] * fa, q[1] * fb];};

// ---------- Materialien ----------
const M = {
  card: std('#f4f0e7', {roughness: 0.92}), card2: std('#ebe5d8', {roughness: 0.92}), gips: std('#f7f5f0', {roughness: 0.8}),
  sand: std('#e3dac8', {roughness: 0.9}), wood: std('#dcc59c', {roughness: 0.7}), grey: std('#c8c3b9', {roughness: 0.7}), steel: std('#bdbab3', {roughness: 0.45, metalness: 0.35}),
  dark: std('#55534f', {roughness: 0.7}), glass: std('#4b525b', {roughness: 0.25, metalness: 0.2}), green: std(GREEN, {roughness: 0.55}), greenL: std('#35b35c', {roughness: 0.5}),
  white: std('#fbfaf6', {roughness: 0.6}), tyre: std('#3b3a39', {roughness: 0.8})};

// ---------- Texturen ----------
const R0 = rng(11);
const plyT = tex(512, 256, (g, w, h) => {const n = 9, bh = h / n;   // Schichtholz-Kante: helle und dunkle Furnierlagen
  for (let i = 0; i < n; i++) {g.fillStyle = i % 2 ? '#b8935f' : '#e2c999'; g.fillRect(0, i * bh, w, bh + 1);
    for (let k = 0; k < 220; k++) {g.fillStyle = `rgba(${i % 2 ? '90,60,30' : '150,110,60'},${0.05 + R0() * 0.1})`; g.fillRect(R0() * w, i * bh + R0() * bh, 6 + R0() * 40, 1);}}
  g.fillStyle = 'rgba(70,45,20,0.25)'; for (let i = 1; i < n; i++) g.fillRect(0, i * bh - 1, w, 1.5);});
plyT.wrapS = THREE.RepeatWrapping;
const veneerT = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#e4cfa6'; g.fillRect(0, 0, w, h);   // Deckfurnier mit feiner Maserung
  for (let k = 0; k < 900; k++) {const y = R0() * h, a = 0.03 + R0() * 0.07; g.strokeStyle = R0() < 0.5 ? `rgba(150,110,60,${a})` : `rgba(255,240,205,${a})`; g.lineWidth = 0.6 + R0() * 1.6;
    g.beginPath(); g.moveTo(0, y); const d = (R0() - 0.5) * 16; g.bezierCurveTo(w * 0.3, y + d, w * 0.6, y - d, w, y + (R0() - 0.5) * 10); g.stroke();}});
veneerT.wrapS = veneerT.wrapT = THREE.RepeatWrapping; veneerT.repeat.set(3, 3);
const roadT = tex(1024, 512, (g, w, h) => {const X = a => (a + 1.08) / 2.16 * w;   // Fahrbahn quer: a = −1,08…1,08; längs: 0,9 Einheiten je Wiederholung
  g.fillStyle = '#bdb7ab'; g.fillRect(0, 0, w, h); g.fillStyle = '#8d8a84'; g.fillRect(X(-0.9), 0, X(-0.1) - X(-0.9), h); g.fillRect(X(0.1), 0, X(0.9) - X(0.1), h);
  for (let k = 0; k < 5000; k++) {g.fillStyle = R0() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(60,55,50,0.05)'; g.fillRect(R0() * w, R0() * h, 2, 2);}
  g.fillStyle = '#fbfaf5'; for (const a of [-0.885, -0.115, 0.115, 0.885]) g.fillRect(X(a) - 5, 0, 10, h);   // Randlinien durchgezogen
  for (const a of [-0.628, -0.372, 0.372, 0.628]) g.fillRect(X(a) - 4, h * 0.08, 8, h * 0.36);});               // Leitlinien gestrichelt
roadT.wrapT = THREE.RepeatWrapping;
const furrowT = tex(256, 256, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) {const gr = g.createLinearGradient(0, i * 16, 0, i * 16 + 16);
  gr.addColorStop(0, 'rgba(60,50,30,0)'); gr.addColorStop(0.5, 'rgba(60,50,30,0.3)'); gr.addColorStop(1, 'rgba(60,50,30,0)'); g.fillStyle = gr; g.fillRect(0, i * 16, w, 16);}});
furrowT.wrapS = furrowT.wrapT = THREE.RepeatWrapping;
const railT = tex(128, 128, (g, w, h) => {g.fillStyle = '#b9b2a4'; g.fillRect(0, 0, w, h); for (let k = 0; k < 900; k++) {g.fillStyle = R0() < 0.5 ? 'rgba(255,255,255,0.25)' : 'rgba(90,80,65,0.18)'; g.fillRect(R0() * w, R0() * h, 2, 2);}
  g.fillStyle = '#877f71'; for (let i = 0; i < 2; i++) g.fillRect(w * 0.14, h * (0.12 + i * 0.5), w * 0.72, h * 0.2);});   // Schwellen
railT.wrapT = THREE.RepeatWrapping;
const wallT = tex(256, 128, (g, w, h) => {g.fillStyle = '#f6f3ec'; g.fillRect(0, 0, w, h); g.fillStyle = '#b9b2a4'; for (let i = 0; i < 3; i++) g.fillRect(30 + i * 76, 34, 44, 54); g.fillStyle = '#f6f3ec'; for (let i = 0; i < 3; i++) {g.fillRect(30 + i * 76 + 20, 34, 4, 54); g.fillRect(30 + i * 76, 58, 44, 4);}});
const pvT = tex(512, 128, (g, w, h) => {g.fillStyle = '#1c9a43'; g.fillRect(0, 0, w, h); g.strokeStyle = '#7fd69a'; g.lineWidth = 3; for (let i = 0; i <= 12; i++) {g.beginPath(); g.moveTo(i * w / 12, 0); g.lineTo(i * w / 12, h); g.stroke();}
  g.lineWidth = 2; g.strokeStyle = '#48b86a'; g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); g.strokeStyle = '#e9f6ec'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);});
function signTex(kind) {return tex(1024, 1024, (g, w) => {const c = w / 2, R = w / 2 - 6;
  g.clearRect(0, 0, w, w); g.fillStyle = '#fdfdfb'; g.beginPath(); g.arc(c, c, R, 0, PI * 2); g.fill();
  if (kind === 130) {   // Zeichen 274: roter Ring, schwarze Zahl
    const rw = R * 0.31; g.strokeStyle = RED; g.lineWidth = rw; g.beginPath(); g.arc(c, c, R * 0.975 - rw / 2, 0, PI * 2); g.stroke();
    g.fillStyle = '#111'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; let fs = 100; g.font = `800 ${fs}px "Inter Tight"`;
    const tw = R * 2 * 0.535; fs *= tw / g.measureText('130').width; g.font = `800 ${fs}px "Inter Tight"`;
    const m = g.measureText('130'), hgt = m.actualBoundingBoxAscent + m.actualBoundingBoxDescent, cx = c - (m.actualBoundingBoxRight - m.actualBoundingBoxLeft) / 2;
    g.fillText('130', cx, c + hgt / 2 - m.actualBoundingBoxDescent);
  } else {   // Zeichen 282: Ende sämtlicher Streckenverbote, fünf schwarze Schrägstriche
    g.save(); g.beginPath(); g.arc(c, c, R * 0.9, 0, PI * 2); g.clip(); g.translate(c, c); g.rotate(-PI / 4); g.fillStyle = '#1a1a1a';
    for (let i = -2; i <= 2; i++) g.fillRect(-R, i * R * 0.078 - R * 0.019, 2 * R, R * 0.038); g.restore();
    g.strokeStyle = '#161616'; g.lineWidth = R * 0.034; g.beginPath(); g.arc(c, c, R * 0.972, 0, PI * 2); g.stroke();}});}

// ---------- Hintergrund, Platte ----------
// Der Studioboden ist um die Platte hell und läuft nach außen in einen ruhigen Mittelton, der am Horizont in eine Hohlkehle übergeht.
const BG = '#e1dcd2', MID = '#b3ada1'; scene.background = new THREE.Color(BG); scene.fog = new THREE.Fog(MID, 150, 400);
const mixHex = (a, b, u) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), u).getHexString();
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.3;
{const FL0 = '#ddd7cc', FL1 = '#9e988d', RF = 150;   // der Boden nimmt keine Schatten an: neben der Platte liegt nur ihr eigener weicher Schatten
  const ft = tex(1024, 1024, (g, w) => {const c = w / 2, gr = g.createRadialGradient(c, c, 0, c, c, c); for (let i = 0; i <= 12; i++) gr.addColorStop(0.14 + i / 12 * 0.5, mixHex(FL0, FL1, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, w);});
  const fi = add(scene, new THREE.CircleGeometry(RF, 128), std('#ffffff', {map: ft, roughness: 0.95}), 0, -0.98, 0, false); fi.rotation.x = -PI / 2; fi.receiveShadow = false;
  const fo = add(scene, new THREE.RingGeometry(RF, 820, 128, 1), std(FL1, {roughness: 0.95}), 0, -0.98, 0, false); fo.rotation.x = -PI / 2; fo.receiveShadow = false;
  const bt = tex(8, 512, (g, w, h) => {const gr = g.createLinearGradient(0, h, 0, 0); for (let i = 0; i <= 12; i++) gr.addColorStop(0.01 + i / 12 * 0.43, mixHex(MID, BG, smooth(i / 12))); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const bd = new THREE.Mesh(new THREE.CylinderGeometry(520, 520, 170, 96, 1, true), new THREE.MeshBasicMaterial({map: bt, side: THREE.BackSide, fog: false})); bd.position.y = 84; scene.add(bd);}
const plyM = (rep) => {const t = plyT.clone(); t.repeat.set(rep, 1); t.needsUpdate = true; return std('#ffffff', {map: t, roughness: 0.62});};
const veneerM = std('#ffffff', {map: veneerT, roughness: 0.6});
const BW = 15.9, BD = 13.9, BCZ = 0.5;   // Holzplatte: vorn ein breiterer Rand für den Maßstabsbalken
add(scene, new THREE.BoxGeometry(BW, 0.72, BD), [plyM(5), plyM(5), veneerM, veneerM, plyM(6), plyM(6)], 0, -0.36, BCZ);
add(scene, new THREE.BoxGeometry(BW - 0.7, 0.26, BD - 0.7), std('#9c8f78', {roughness: 0.9}), 0, -0.85, BCZ);   // zurückgesetzter Sockel (Schattenfuge)
add(scene, new THREE.BoxGeometry(BX * 2, G, BZ * 2), M.card, 0, G / 2, 0);   // Landschaftsplatte aus weißem Karton
{const S = 32, st = tex(1024, 1024, (g, w) => {const k = w / S, c = w / 2; g.clearRect(0, 0, w, w); g.fillStyle = '#ffffff';   // weicher Schatten der Platte auf dem Boden (nach rechts hinten versetzt)
    for (const [bl, ox, oz, al, gr] of [[30, 0.5, -0.4, 0.62, 0.1], [9, 0.16, -0.12, 0.55, 0]]) {g.filter = `blur(${bl}px)`; g.globalAlpha = al; g.fillRect(c + (ox - BW / 2 - gr) * k, c + (oz - BD / 2 - gr) * k, (BW + 2 * gr) * k, (BD + 2 * gr) * k);} g.filter = 'none'; g.globalAlpha = 1;});
  const sp = add(scene, new THREE.PlaneGeometry(S, S), new THREE.MeshBasicMaterial({color: '#8b867d', map: st, transparent: true, depthWrite: false}), 0, -0.972, BCZ, false); sp.rotation.x = -PI / 2; sp.receiveShadow = false;}
// Maßstabsbalken, Beschriftung, Nordpfeil auf dem Holzrand vorn
{const sx = 1.2, sz = BZ + 0.72, n = 5, sl = 0.6;
  for (let i = 0; i < n; i++) add(scene, new THREE.BoxGeometry(sl, 0.03, 0.11), i % 2 ? M.white : M.dark, sx + sl * (i + 0.5), 0.015, sz);
  add(scene, new THREE.BoxGeometry(n * sl + 0.05, 0.012, 0.16), M.grey, sx + n * sl / 2, 0.006, sz);
  const lt = tex(1024, 128, (g, w, h) => {g.clearRect(0, 0, w, h); g.fillStyle = '#5b4a30'; g.font = '600 78px "Inter Tight"'; g.textBaseline = 'middle';
    g.textAlign = 'left'; g.fillText('0', 10, h / 2 + 4); g.textAlign = 'center'; g.fillText('25', w / 2, h / 2 + 4); g.textAlign = 'right'; g.fillText('50 m', w - 10, h / 2 + 4);});
  const lp = add(scene, new THREE.PlaneGeometry(3.42, 3.42 / 8), new THREE.MeshBasicMaterial({map: lt, transparent: true, depthWrite: false}), sx + n * sl / 2 + 0.16, 0.004, sz - 0.36, false); lp.rotation.x = -PI / 2; lp.receiveShadow = false;
  const ng = grp(scene, -6.9, 0, BZ + 0.66);   // Nordpfeil: Ring mit Dreieck
  const ring = add(ng, new THREE.TorusGeometry(0.3, 0.018, 8, 48), M.dark, 0, 0.012, 0); ring.rotation.x = PI / 2;
  const tri = new THREE.Shape([new THREE.Vector2(0, 0.26), new THREE.Vector2(0.13, -0.2), new THREE.Vector2(0, -0.1), new THREE.Vector2(-0.13, -0.2)]);
  const tm = add(ng, new THREE.ExtrudeGeometry(tri, {depth: 0.02, bevelEnabled: false}), M.dark, 0, 0.001, 0); tm.rotation.x = -PI / 2; tm.rotation.z = 0.5;}

// ---------- Gelände: Hügel aus Kartonschichten ----------
const HILLS = [{cx: -2.3, cz: -5.35, rx: 2.6, rz: 1.5, n: 4, p1: 0.4, p2: 1.9}, {cx: 7.45, cz: -1.6, rx: 1.3, rz: 4.4, n: 3, p1: 2.1, p2: 0.3}, {cx: -6.95, cz: 1.35, rx: 1.35, rz: 1.6, n: 3, p1: 1.2, p2: 2.6}];
const LAYER = 0.1, blobR = (h, th) => 1 + 0.07 * Math.sin(2 * th + h.p1) + 0.05 * Math.sin(3 * th + h.p2), layerF = (h, k) => 1 - k * 0.72 / h.n;
function hillH(x, z) {let best = 0; for (const h of HILLS) {const dx = (x - h.cx) / h.rx, dz = (z - h.cz) / h.rz, rho = Math.hypot(dx, dz) / blobR(h, Math.atan2(dz, dx)); let c = 0; for (let k = 0; k < h.n; k++) if (rho < layerF(h, k)) c++; best = Math.max(best, c * LAYER);} return best;}
{const geos = [[], []];
  for (const h of HILLS) for (let k = 0; k < h.n; k++) {const pts = []; for (let i = 0; i < 96; i++) {const th = i / 96 * PI * 2, r = blobR(h, th) * layerF(h, k); pts.push([h.cx + Math.cos(th) * r * h.rx, h.cz + Math.sin(th) * r * h.rz]);}
    const c = clip(pts); if (c.length > 2) geos[k % 2].push(slab(c, G, G + (k + 1) * LAYER));}
  add(scene, merge(geos[0]), std('#e4e9d6', {roughness: 0.92})); add(scene, merge(geos[1]), std('#d8e0c8', {roughness: 0.92}));}
const gy = (x, z) => G + hillH(x, z);

// ---------- Autobahn ----------
const HY = G + 0.05;   // Oberkante Fahrbahn
add(scene, slab(rectL(-1.24, 1.24, -14, 12), G, G + 0.028), M.sand);                                                    // Damm
add(scene, slab(rectL(-1.08, 1.08, -14, 12), G, HY, (x, z) => {const q = Lp(x, z); return [(q[0] + 1.08) / 2.16, q[1] / 0.9];}), std('#ffffff', {map: roadT, roughness: 0.88}));
const longBox = (a, y, w, h, mat, m = 0.02, cast = true) => {const [b0, b1] = lineRange(a, m), o = add(scene, new THREE.BoxGeometry(w, h, b1 - b0), mat, 0, y, 0, cast); o.position.copy(W3(a, y, (b0 + b1) / 2)); o.rotation.y = HA; return o;};
const along = (a, step, m = 0.1, off = 0) => {const [b0, b1] = lineRange(a, m), out = []; for (let b = Math.ceil((b0 - off) / step) * step + off; b <= b1; b += step) out.push(b); return out;};
longBox(0, HY + 0.04, 0.055, 0.08, M.gips);                                                                              // Betonschutzwand in der Mitte
for (const a of [-0.985, 0.985]) {longBox(a, HY + 0.07, 0.012, 0.03, M.steel);                                           // Leitplanken
  inst(scene, new THREE.BoxGeometry(0.014, 0.075, 0.014), M.steel, along(a, 0.22).map(b => {const p = W3(a, HY + 0.035, b); return {p: [p.x, p.y, p.z], r: [0, HA, 0]};}));}
{const pg = merge([paint(moved(new THREE.BoxGeometry(0.024, 0.085, 0.024), 0, 0.0425, 0), '#fbfaf6'), paint(moved(new THREE.BoxGeometry(0.026, 0.022, 0.026), 0, 0.066, 0), '#3d3c3a')]);   // Leitpfosten
  const list = []; for (const a of [-1.16, 1.16]) for (const b of along(a, 0.6, 0.12, a > 0 ? 0.3 : 0)) {const p = W3(a, G + 0.028, b); list.push({p: [p.x, p.y, p.z], r: [0, HA, 0]});}
  inst(scene, pg, std('#ffffff', {vertexColors: true, roughness: 0.7}), list);}

// ---------- Felder ----------
const SOLAR = {a0: 1.75, a1: 3.95, b0: -5.25, b1: -2.75}, PLANT = {x0: -7.2, x1: -4.3, z0: -4.6, z1: -1.0};
{const R = rng(5), geos = [], tones = ['#dde5ca', '#cddab6', '#ecdcae', '#e9e0cb', '#e2cd98', '#d5dfc0', '#ded2b6', '#eee2bb', '#e6dcc4'];
  const cols = [[-4.7, -3.05], [-6.6, -4.75], [-8.7, -6.65], [-11.5, -8.75], [1.32, 2.9], [2.95, 4.9], [4.95, 7.0], [7.05, 9.3], [9.35, 12]];
  cols.forEach(([a0, a1], ci) => {let b = -13 + R() * 1.5; while (b < 11) {const len = 1.5 + R() * 2.1, p = rectL(a0, a1, b, b + len - 0.055); b += len;
    if (p.length < 3 || area(p) < 0.25) {R(); R(); R(); continue;}
    const hgt = 0.018 + Math.floor(R() * 4) * 0.009, dir = R() < 0.5, f = [0, 2.2, 3.2, 4.4][Math.floor(R() * 4)], tone = tones[Math.floor(R() * tones.length)];
    geos.push(paint(slab(p, G, G + hgt, f ? (x, z) => {const q = Lp(x, z); return dir ? [q[0] * 0.5, q[1] * f] : [q[1] * 0.5, q[0] * f];} : () => [0.5, 0.02]), tone));}});
  geos.push(paint(slab(rectL(-2.42, -1.27, -14, 12), G, G + 0.034, () => [0.5, 0.02]), '#dae2c8'));   // Streifen zwischen Autobahn und Bahn
  add(scene, merge(geos), std('#ffffff', {vertexColors: true, map: furrowT, bumpMap: furrowT, bumpScale: 0.6, roughness: 0.93}));}

// ---------- Bahntrasse mit Oberleitung und Zug ----------
const RA = -2.7, RY = G + 0.06;
add(scene, slab(rectL(RA - 0.3, RA + 0.3, -14, 12), G, RY, (x, z) => {const q = Lp(x, z); return [(q[0] - RA + 0.3) / 0.6, q[1] / 0.25];}), std('#ffffff', {map: railT, roughness: 0.95}));
for (const s of [-1, 1]) longBox(RA + s * 0.085, RY + 0.011, 0.018, 0.022, std('#8f8c86', {roughness: 0.4, metalness: 0.5}));
{const MA = RA + 0.37, masts = along(MA, 1.3, 0.25, 0.4), list = [], arms = [];
  for (const b of masts) {const p = W3(MA, G + 0.034, b); list.push({p: [p.x, p.y + 0.34, p.z], r: [0, HA, 0]}); const q = W3(MA - 0.2, G + 0.034 + 0.6, b); arms.push({p: [q.x, q.y, q.z], r: [0, HA, 0]});}
  inst(scene, new THREE.BoxGeometry(0.03, 0.68, 0.03), M.steel, list); inst(scene, new THREE.BoxGeometry(0.44, 0.016, 0.016), M.steel, arms);
  longBox(RA, G + 0.034 + 0.56, 0.008, 0.008, M.dark, 0.25, false);}
const TRAIN = grp(scene); TRAIN.rotation.y = HA;
{const CL = 1.15, GAP = 0.045, NC = 4, y0 = RY + 0.022 + 0.045, bw = 0.23, bh = 0.2;
  for (let i = 0; i < NC; i++) {const cg = grp(TRAIN, 0, y0, (i - (NC - 1) / 2) * (CL + GAP)), end = i === 0 ? -1 : i === NC - 1 ? 1 : 0;
    const bl = end ? 0.78 : CL, bz = end ? -end * (CL - bl) / 2 : 0;
    add(cg, rbox(bw, bh, bl, 0.06, 4), M.white, 0, bh / 2, bz);
    add(cg, new THREE.BoxGeometry(bw + 0.004, 0.055, bl - (end ? 0.1 : 0.16)), M.glass, 0, bh * 0.64, bz - (end ? end * 0.03 : 0));
    add(cg, new THREE.BoxGeometry(bw + 0.006, 0.022, bl - 0.04), M.green, 0, bh * 0.34, bz);
    add(cg, new THREE.BoxGeometry(bw * 0.5, 0.012, bl - 0.2), M.grey, 0, bh + 0.003, bz);
    for (const s of [-1, 1]) add(cg, new THREE.BoxGeometry(bw * 0.8, 0.04, 0.2), M.dark, 0, -0.02, s * (CL / 2 - 0.22));
    if (end) {const nz = bz + end * (bl / 2 - 0.05), ng = new THREE.SphereGeometry(1, 32, 20); ng.scale(bw / 2, bh / 2, 0.44);
      add(cg, ng, M.white, 0, bh / 2, nz);
      const wg = new THREE.SphereGeometry(1, 24, 14); wg.scale(0.078, 0.046, 0.17); add(cg, wg, M.glass, 0, bh * 0.68, nz + end * 0.2);
     }}}

// ---------- Schilderbrücke mit Klapptafel ----------
const GB = 1.0, SR = 1.15, BEAM = 1.66, SY = BEAM + 0.24 + SR;   // Lage auf der Autobahn, Radius der Tafel, Oberkante Träger, Höhe der Tafelmitte
const GAN = grp(scene); GAN.position.copy(W3(0, HY, GB)); GAN.rotation.y = HA;
const ARROW = std('#ffffff', {roughness: 0.5, emissive: '#ffffff', emissiveIntensity: 0.3});
const strut = (par, a, b, r, mat) => {const d = b.clone().sub(a), o = add(par, new THREE.CylinderGeometry(r, r, d.length(), 8), mat); o.position.copy(a).addScaledVector(d, 0.5); o.quaternion.setFromUnitVectors(V3(0, 1, 0), d.normalize()); return o;};
{const PXp = 1.44, y0 = G + 0.028 - HY;   // Pfosten stehen außen auf dem Damm
  for (const s of [-1, 1]) {add(GAN, rbox(0.12, BEAM - y0, 0.12, 0.012), M.gips, s * PXp, (BEAM + y0) / 2, 0); add(GAN, rbox(0.26, 0.05, 0.26, 0.01), M.grey, s * PXp, y0 + 0.025, 0);
    add(GAN, rbox(0.16, 0.03, 0.16, 0.008), M.grey, s * PXp, BEAM + 0.015, 0);}
  const yT = BEAM - 0.02, yB = BEAM - 0.3, zc = 0.1;   // Fachwerkträger: vier Gurte, Pfosten und Diagonalen
  for (const y of [yT, yB]) for (const z of [-zc, zc]) add(GAN, rbox(PXp * 2, 0.04, 0.04, 0.006), M.gips, 0, y, z);
  const NP = 10, dx = PXp * 2 / NP;
  for (let i = 0; i <= NP; i++) {const x = -PXp + i * dx; for (const z of [-zc, zc]) {if (i > 0 && i < NP) strut(GAN, V3(x, yB, z), V3(x, yT, z), 0.011, M.gips);
    if (i < NP) strut(GAN, V3(x, i % 2 ? yT : yB, z), V3(x + dx, i % 2 ? yB : yT, z), 0.011, M.gips);}
    if (i > 0 && i < NP) for (const y of [yT, yB]) strut(GAN, V3(x, y, -zc), V3(x, y, zc), 0.011, M.gips);}
  for (const a of [-0.75, -0.49, -0.23, 0.23, 0.49, 0.75]) {add(GAN, rbox(0.19, 0.19, 0.03, 0.01), M.dark, a, (yT + yB) / 2, zc + 0.036);   // Anzeigen über jeder Spur
    add(GAN, rbox(0.215, 0.215, 0.02, 0.01), M.grey, a, (yT + yB) / 2, zc + 0.024);
    const ag = grp(GAN, a, (yT + yB) / 2 + 0.0025, zc + 0.0527); add(ag, new THREE.BoxGeometry(0.014, 0.092, 0.003), ARROW, 0, 0.004, 0, false);   // feiner weißer Pfeil nach unten
    for (const s of [-1, 1]) {const hd = add(ag, new THREE.BoxGeometry(0.014, 0.06, 0.003), ARROW, s * 0.0185, -0.0285, 0, false); hd.rotation.z = -s * PI / 4;}}
  // Gabel, in der die Tafel hängt: zwei Stützen außerhalb des Schwenkkreises, Zapfen auf der Drehachse
  const FX = SR + 0.16;
  for (const s of [-1, 1]) {add(GAN, rbox(0.075, SY + 0.14 - BEAM, 0.1, 0.012), M.gips, s * FX, (SY + 0.14 + BEAM) / 2, 0);
    const pin = add(GAN, new THREE.CylinderGeometry(0.035, 0.035, 0.2, 16), M.steel, s * (SR + 0.075), SY, 0); pin.rotation.z = PI / 2;
    const cap = add(GAN, new THREE.CylinderGeometry(0.06, 0.06, 0.03, 20), M.steel, s * (FX + 0.05), SY, 0); cap.rotation.z = PI / 2;
    strut(GAN, V3(s * FX, BEAM, 0), V3(s * (FX - 0.42), BEAM, 0), 0.02, M.gips);}}
const FLAP = grp(GAN, 0, SY, 0);
{const rim = add(FLAP, new THREE.CylinderGeometry(SR, SR, 0.06, 96, 1, true), std('#d9d6cf', {roughness: 0.5, metalness: 0.2})); rim.rotation.x = PI / 2;
  const fm = t => std('#ffffff', {map: t, roughness: 0.42, transparent: false, alphaTest: 0.5});
  add(FLAP, new THREE.CircleGeometry(SR, 96), fm(signTex(282)), 0, 0, 0.0301);
  const back = add(FLAP, new THREE.CircleGeometry(SR, 96), fm(signTex(130)), 0, 0, -0.0301); back.rotation.x = PI;
  FLAP.traverse(o => {o.castShadow = false;});
  const n = 512, cv = document.createElement('canvas'); cv.width = cv.height = n; const g = cv.getContext('2d'), im = g.createImageData(n, n), R = rng(303);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {const r = Math.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2), p = 1 - smooth(clamp((r - 0.55) / 0.33)), i = (y * n + x) * 4; im.data[i] = im.data[i + 1] = im.data[i + 2] = 255; im.data[i + 3] = R() < p ? 255 : 0;}
  g.putImageData(im, 0, 0); const dt = new THREE.CanvasTexture(cv); dt.magFilter = dt.minFilter = THREE.NearestFilter; dt.generateMipmaps = false;
  const caster = add(FLAP, new THREE.CircleGeometry(SR, 48), new THREE.MeshBasicMaterial({map: dt, alphaTest: 0.5, colorWrite: false, depthWrite: false, side: THREE.DoubleSide}), 0, 0, 0, true); caster.receiveShadow = false;}
const SIGN = W3(0, HY + SY, GB);

// ---------- Fahrzeuge ----------
const carGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.036, 0.036, 0.034, 14); g.rotateZ(PI / 2); g.translate(x, 0.036, z); return g;};
  const body = merge([moved(rbox(0.19, 0.072, 0.44, 0.028, 3), 0, 0.068, 0), moved(rbox(0.166, 0.062, 0.24, 0.026, 3), 0, 0.128, -0.02)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.17, 0.034, 0.19), 0, 0.128, -0.02), '#454b53'), paint(moved(new THREE.BoxGeometry(0.146, 0.034, 0.244), 0, 0.128, -0.02), '#454b53'),
    ...[[-0.083, 0.135], [0.083, 0.135], [-0.083, -0.135], [0.083, -0.135]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.218), '#fff3c4')), ...[-0.062, 0.062].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.016, 0.01), x, 0.08, -0.218), '#8d8a85'))]);
  return {body, det};})();
const truckGeo = (() => {const cyl = (x, z) => {const g = new THREE.CylinderGeometry(0.044, 0.044, 0.04, 14); g.rotateZ(PI / 2); g.translate(x, 0.044, z); return g;};
  const body = merge([moved(rbox(0.2, 0.17, 0.17, 0.02, 3), 0, 0.135, 0.33), moved(rbox(0.21, 0.215, 0.62, 0.012, 2), 0, 0.172, -0.085)]);
  const det = merge([paint(moved(new THREE.BoxGeometry(0.18, 0.034, 0.78), 0, 0.055, 0.0), '#55524e'), paint(moved(new THREE.BoxGeometry(0.17, 0.06, 0.012), 0, 0.17, 0.412), '#454b53'),
    ...[[-0.085, 0.33], [0.085, 0.33], [-0.085, -0.2], [0.085, -0.2], [-0.085, -0.31], [0.085, -0.31]].map(([x, z]) => paint(cyl(x, z), '#3a3938')),
    ...[-0.066, 0.066].map(x => paint(moved(new THREE.BoxGeometry(0.04, 0.02, 0.01), x, 0.078, 0.417), '#fff3c4'))]);
  return {body, det};})();
const LANES = [{a: -0.245, dir: 1, v: 2.5}, {a: -0.5, dir: 1, v: 1.95}, {a: -0.757, dir: 1, v: 1.4}, {a: 0.245, dir: -1, v: 2.5}, {a: 0.5, dir: -1, v: 1.95}, {a: 0.757, dir: -1, v: 1.4}];
const CARS = [], TRUCKS = [];
{const R = rng(23), cc = ['#fbfaf6', '#f3efe6', '#e6e1d6', '#d9d4c8', '#c7c9ca', '#b7babc', '#fbfaf6', '#eeeae0', '#c7c9ca', '#4d4f53', '#44464a', '#35445c', '#e6e1d6', '#d0b55f', '#6c879d', '#f3efe6'];
  LANES.forEach((L, li) => {const [b0, b1] = lineRange(L.a, 0); L.b0 = b0; L.b1 = b1; L.per = b1 - b0 + 1.2; let p = R() * 1.5;
    while (p < L.per - 1.6) {const truck = li % 3 === 2 && R() < 0.26; (truck ? TRUCKS : CARS).push({L, p: p + (truck ? 0.2 : 0), c: truck ? ['#fbfaf6', '#ece7dc', '#ddd6c7'][Math.floor(R() * 3)] : cc[Math.floor(R() * cc.length)]});
      p += (truck ? 1.7 : 1.05) + R() * (li % 3 === 0 ? 3.2 : 1.9);}});}
const vMat = std('#ffffff', {roughness: 0.42}), dMat = std('#ffffff', {vertexColors: true, roughness: 0.5});
const mk = (geo, list) => {const b = new THREE.InstancedMesh(geo.body, vMat, list.length), d = new THREE.InstancedMesh(geo.det, dMat, list.length);
  for (const m of [b, d]) {m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; scene.add(m);} list.forEach((c, i) => b.setColorAt(i, new THREE.Color(c.c))); return [b, d];};
const carI = mk(carGeo, CARS), truckI = mk(truckGeo, TRUCKS), dum = new THREE.Object3D();
function driveAll(t) {for (const [list, I, half] of [[CARS, carI, 0.24], [TRUCKS, truckI, 0.44]]) {list.forEach((c, i) => {const L = c.L, q = ((c.p + L.v * t) % L.per + L.per) % L.per, b = L.dir > 0 ? L.b0 - 0.6 + q : L.b1 + 0.6 - q;
    const k = smooth(clamp(Math.min(b - L.b0 - half, L.b1 - half - b) / 0.22)), p = Wp(L.a, b);
    dum.position.set(p[0], HY, p[1]); dum.rotation.set(0, L.dir > 0 ? HA : HA + PI, 0); dum.scale.setScalar(Math.max(k, 1e-4)); dum.updateMatrix(); I[0].setMatrixAt(i, dum.matrix); I[1].setMatrixAt(i, dum.matrix);});
    I[0].instanceMatrix.needsUpdate = true; I[1].instanceMatrix.needsUpdate = true;}}

// ---------- Windräder ----------
const TURB = [[-2.9, -5.3, 0.3], [-1.3, -5.3, 1.7], [6.95, -1.45, 0.9], [6.95, 1.7, 2.2]];   // im Einstiegsbild (t = 0) liegt jedes ganz außerhalb des Bildes
const TURB0 = [[-2.95, -5.05], [-0.45, -5.2], [6.75, -4.35], [6.95, -2.0], [6.95, 1.25]];     // frühere Standorte: halten die Baumverteilung unverändert
const ROTORS = [];
{const TH = 3.3, RR = 1.32, YAW = -30 * PI / 180;
  const sh = new THREE.Shape(); sh.moveTo(0.028, 0.02); sh.splineThru([new THREE.Vector2(0.036, RR * 0.2), new THREE.Vector2(0.026, RR * 0.6), new THREE.Vector2(0.008, RR * 0.97), new THREE.Vector2(0, RR)]);
  sh.splineThru([new THREE.Vector2(-0.012, RR * 0.96), new THREE.Vector2(-0.05, RR * 0.6), new THREE.Vector2(-0.1, RR * 0.24), new THREE.Vector2(-0.075, RR * 0.1), new THREE.Vector2(-0.03, 0.02)]); sh.lineTo(0.028, 0.02);
  const bl = new THREE.ExtrudeGeometry(sh, {depth: 0.016, bevelEnabled: true, bevelThickness: 0.007, bevelSize: 0.007, bevelSegments: 2, curveSegments: 24}); bl.translate(0, 0, -0.008);
  const rot = merge([0, 1, 2].map(i => {const g = bl.clone(); g.rotateY(0.12); g.rotateZ(i * PI * 2 / 3); return g;}));
  const nac = new THREE.CapsuleGeometry(0.082, 0.24, 8, 20); nac.rotateX(PI / 2);
  const hub = new THREE.SphereGeometry(0.075, 20, 14); hub.scale(1, 1, 1.5);
  TURB.forEach(([x, z, ph]) => {const g = grp(scene, x, gy(x, z), z); g.rotation.y = YAW;
    add(g, new THREE.CylinderGeometry(0.14, 0.16, 0.035, 24), M.gips, 0, 0.0175, 0);
    add(g, new THREE.CylinderGeometry(0.036, 0.078, TH, 24), M.green, 0, TH / 2, 0);
    add(g, nac, M.green, 0, TH + 0.04, -0.02); add(g, hub, M.greenL, 0, TH + 0.04, 0.235);
    const r = add(g, rot, M.greenL, 0, TH + 0.04, 0.25); ROTORS.push({r, ph});});}

// ---------- Solarfeld ----------
{add(scene, slab(rectL(SOLAR.a0 - 0.14, SOLAR.a1 + 0.14, SOLAR.b0 - 0.14, SOLAR.b1 + 0.14), G, G + 0.06), M.card2);
  const PL = (SOLAR.a1 - SOLAR.a0 - 0.1) / 2, rows = 8, tilt = 0.5, list = [], legs = [], pg = new THREE.BoxGeometry(PL - 0.05, 0.014, 0.2);
  for (let r = 0; r < rows; r++) for (let k = 0; k < 2; k++) {const a = SOLAR.a0 + 0.05 + PL * (k + 0.5), b = SOLAR.b0 + 0.18 + r * (SOLAR.b1 - SOLAR.b0 - 0.3) / (rows - 1), p = W3(a, G + 0.06 + 0.115, b);
    list.push({p: [p.x, p.y, p.z], r: [0, HA, 0]}); for (const s of [-1, 1]) {const q = W3(a + s * (PL / 2 - 0.12), G + 0.06 + 0.05, b - 0.02); legs.push({p: [q.x, q.y, q.z], r: [0, HA, 0]});}}
  const pm = new THREE.InstancedMesh(pg, [M.white, M.white, std('#ffffff', {map: pvT, roughness: 0.35}), M.grey, M.white, M.white], list.length), d = new THREE.Object3D();
  list.forEach((o, i) => {d.position.set(...o.p); d.rotation.set(0, 0, 0); d.rotateY(HA); d.rotateX(tilt); d.updateMatrix(); pm.setMatrixAt(i, d.matrix);}); pm.castShadow = pm.receiveShadow = true; pm.frustumCulled = false; scene.add(pm);
  inst(scene, new THREE.BoxGeometry(0.02, 0.1, 0.02), M.grey, legs);
  // niedriger Zaun: Pfosten an den Ecken und Seiten
  const fp = []; for (const [a, b] of [[SOLAR.a0 - 0.09, null], [SOLAR.a1 + 0.09, null], [null, SOLAR.b0 - 0.09], [null, SOLAR.b1 + 0.09]]) for (let i = 0; i <= 8; i++) {
    const aa = a ?? SOLAR.a0 - 0.09 + i * (SOLAR.a1 - SOLAR.a0 + 0.18) / 8, bb = b ?? SOLAR.b0 - 0.09 + i * (SOLAR.b1 - SOLAR.b0 + 0.18) / 8, p = W3(aa, G + 0.06 + 0.045, bb); fp.push({p: [p.x, p.y, p.z], r: [0, HA, 0]});}
  inst(scene, new THREE.BoxGeometry(0.014, 0.09, 0.014), M.grey, fp);}

// ---------- Kohlekraftwerk ----------
const STEAM = [], NSTEAM = 6;
{add(scene, slab([[PLANT.x0, PLANT.z0], [PLANT.x1, PLANT.z0], [PLANT.x1, PLANT.z1], [PLANT.x0, PLANT.z1]], G, G + 0.07), M.card2);
  const Y = G + 0.07, wall = std('#d6d0c5', {roughness: 0.85}), pl = std('#dcd6cb', {roughness: 0.8}), pd = std('#c4beb2', {roughness: 0.9});
  const tower = (x, z, Ht, sc) => {const g = grp(scene, x, Y, z), yt = Ht * 0.72, rt = 0.5 * sc, c = yt / Math.sqrt((0.88 * sc / rt) ** 2 - 1), pts = [];
    for (let i = 0; i <= 40; i++) {const y = Ht * i / 40; pts.push(new THREE.Vector2(rt * Math.sqrt(1 + ((y - yt) / c) ** 2), y));}
    add(g, new THREE.LatheGeometry(pts, 72), std('#dad4c9', {roughness: 0.8, side: THREE.DoubleSide}));
    const rTop = pts[40].x; const rim = add(g, new THREE.TorusGeometry(rTop, 0.018, 8, 72), pl, 0, Ht, 0); rim.rotation.x = PI / 2;
    const lid = add(g, new THREE.CircleGeometry(rTop * 0.97, 48), std('#bdb7ab', {roughness: 1}), 0, Ht - 0.16, 0, false); lid.rotation.x = -PI / 2;
    add(g, new THREE.CylinderGeometry(pts[0].x + 0.012, pts[0].x + 0.03, 0.09, 72, 1, true), std('#a9a498', {roughness: 0.9}), 0, 0.045, 0);
    const n = 28; inst(g, new THREE.BoxGeometry(0.02, 0.1, 0.03), pl, Array.from({length: n}, (_, i) => {const a = i / n * PI * 2, r = pts[0].x + 0.028; return {p: [Math.cos(a) * r, 0.05, Math.sin(a) * r], r: [0, -a, 0]};}));
    return {x, y: Y + Ht, z, r: rTop};};
  const t1 = tower(-6.2, -3.55, 2.15, 1), t2 = tower(-6.35, -1.85, 1.8, 0.82);
  // Dampf: je Turm wenige weiche, leicht durchscheinende Bäusche, die gestaffelt aufsteigen und nach oben kleiner werden
  const sm = std('#ffffff', {roughness: 1, transparent: true, opacity: 0.86}), R = rng(77);
  for (const tw of [t1, t2]) for (let i = 0; i < NSTEAM; i++) {const s = add(scene, new THREE.SphereGeometry(1, 28, 18), sm, 0, 0, 0, false); STEAM.push({s, tw, i, a: R() * 6.28, k: 0.94 + R() * 0.12});}
  // Kesselhaus, Maschinenhaus, Bunker, Schornstein, Förderband, Kohlehalde
  add(scene, rbox(0.85, 1.55, 1.05, 0.015), wall, -4.95, Y + 0.775, -3.45); add(scene, rbox(0.6, 0.12, 0.8, 0.01), pd, -4.95, Y + 1.61, -3.45);
  for (let i = 0; i < 5; i++) add(scene, new THREE.BoxGeometry(0.03, 1.3, 0.012), pd, -5.27 + i * 0.16, Y + 0.72, -2.92);
  add(scene, rbox(0.7, 0.62, 1.35, 0.015), wall, -4.95, Y + 0.31, -2.15); add(scene, rbox(0.74, 0.04, 1.39, 0.01), pd, -4.95, Y + 0.64, -2.15);
  for (let i = 0; i < 6; i++) add(scene, new THREE.BoxGeometry(0.012, 0.3, 0.12), std('#bdb7ab'), -5.303, Y + 0.34, -2.7 + i * 0.22);
  const CH = 2.9, ch = grp(scene, -4.62, Y, -4.3);   // Schornstein hinter dem Kesselhaus, frei neben dem Dampf der Kühltürme
  add(ch, new THREE.CylinderGeometry(0.075, 0.125, CH, 28), pl, 0, CH / 2, 0); add(ch, new THREE.CylinderGeometry(0.16, 0.18, 0.1, 28), pd, 0, 0.05, 0);
  for (const y of [CH - 0.55, CH - 0.25]) add(ch, new THREE.CylinderGeometry(0.089, 0.094, 0.1, 28), std('#9d978c'), 0, y, 0); add(ch, new THREE.CylinderGeometry(0.06, 0.06, 0.01, 20), M.dark, 0, CH, 0, false);
  const heap = (x, z, r, h) => add(scene, new THREE.ConeGeometry(r, h, 28), std('#77746e', {roughness: 0.95}), x, Y + h / 2, z);
  heap(-5.0, -1.32, 0.27, 0.19); heap(-4.66, -1.36, 0.17, 0.13);
  strut(scene, V3(-5.5, Y + 0.12, -1.45), V3(-5.25, Y + 0.95, -3.0), 0.035, M.steel);
  for (const [x, z, h] of [[-5.5, -1.45, 0.12], [-5.42, -1.97, 0.4], [-5.33, -2.5, 0.68]]) add(scene, new THREE.BoxGeometry(0.03, h, 0.03), M.steel, x, Y + h / 2, z);}

// ---------- Dorf ----------
const HOUSES = [], STREETS = [[[3.0, 6.3], [3.85, 4.75]], [[3.85, 4.75], [5.0, 3.9]], [[5.0, 3.9], [6.3, 3.5]], [[6.3, 3.5], [7.8, 3.3]], [[5.0, 3.9], [4.75, 2.75]]];
const segDist = (x, z, [[ax, az], [bx, bz]]) => {const dx = bx - ax, dz = bz - az, u = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz)); return Math.hypot(x - ax - dx * u, z - az - dz * u);};
{const sm = std('#b7b1a5', {roughness: 0.9}), sg = [];
  for (const [[ax, az], [bx, bz]] of STREETS) {const dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz), nx = -dz / l * 0.12, nz = dx / l * 0.12, ex = dx / l * 0.1, ez = dz / l * 0.1;
    const p = clip([[ax - ex + nx, az - ez + nz], [bx + ex + nx, bz + ez + nz], [bx + ex - nx, bz + ez - nz], [ax - ex - nx, az - ez - nz]]); if (p.length > 2) sg.push(slab(p, G, G + 0.056));}
  add(scene, merge(sg), sm);
  const R = rng(41), roofG = (() => {const s = new THREE.Shape([new THREE.Vector2(-0.5, 0), new THREE.Vector2(0.5, 0), new THREE.Vector2(0, 1)]); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); g.rotateY(PI / 2); return g;})();
  const wallM = std('#ffffff', {map: wallT, roughness: 0.85}), roofM = [std('#d3a48c', {roughness: 0.85}), std('#c99a84', {roughness: 0.85}), std('#dcb39d', {roughness: 0.85})];
  const house = (x, z, rot, w, d, hw, hr, solar, rm) => {const g = grp(scene, x, G, z); g.rotation.y = rot; HOUSES.push([x, z]);
    add(g, new THREE.BoxGeometry(w, hw, d), [M.gips, M.gips, M.gips, M.gips, wallM, wallM], 0, hw / 2, 0);
    const rf = add(g, roofG, roofM[rm], 0, hw, 0); rf.scale.set(w + 0.05, hr, d + 0.06);
    add(g, new THREE.BoxGeometry(0.05, hr * 0.7, 0.05), M.gips, w * 0.25, hw + hr * 0.75, -d * 0.12);
    if (solar) {const half = d / 2 + 0.03, phi = Math.atan2(hr, half), sl = Math.hypot(hr, half), side = Math.cos(rot) >= 0 ? 1 : -1;
      const pv = add(g, new THREE.BoxGeometry(w * 0.74, 0.014, sl * 0.66), M.green, 0, hw + hr / 2 + Math.cos(phi) * 0.008, side * (half / 2 + Math.sin(phi) * 0.008)); pv.rotation.x = side * phi;}};
  HOUSES.push([5.3, 4.35], [5.6, 4.45], [5.9, 4.55], [6.2, 4.62], [5.7, 4.15], [5.8, 4.85]);   // Platz für die Kirche freihalten
  for (const sgm of STREETS) {const [[ax, az], [bx, bz]] = sgm, dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz), rot = -Math.atan2(dz, dx);
    for (let u = 0.36; u < l - 0.2; u += 0.66) for (const s of [-1, 1]) {const off = 0.42 + R() * 0.06, x = ax + dx / l * u - dz / l * off * s, z = az + dz / l * u + dx / l * off * s, w = 0.44 + R() * 0.14, d = 0.34 + R() * 0.08, hw = 0.26 + R() * 0.1, hr = 0.18 + R() * 0.08, sol = R() < 0.6, rm = Math.floor(R() * 3);
      if (Math.abs(x) > BX - 0.35 || Math.abs(z) > BZ - 0.35 ) continue; if (STREETS.some(o => o !== sgm && segDist(x, z, o) < 0.38)) continue; if (HOUSES.some(h => Math.hypot(h[0] - x, h[1] - z) < 0.6)) continue;
      house(x, z, rot + (R() < 0.2 ? PI / 2 : 0), w, d, hw, hr, sol, rm);}}
  // Kirche am Abzweig
  const cg = grp(scene, 5.75, G, 4.5); cg.rotation.y = 0.3; cg.scale.setScalar(1.3);
  house(-5.35, -0.42, 0.25, 0.62, 0.36, 0.26, 0.2, true, 0); add(scene, new THREE.CylinderGeometry(0.1, 0.1, 0.5, 20), M.gips, -4.86, G + 0.25, -0.3); add(scene, new THREE.SphereGeometry(0.1, 20, 10, 0, PI * 2, 0, PI / 2), M.card2, -4.86, G + 0.5, -0.3); HOUSES.push([-4.86, -0.3]);   // Hof mit Silo
  add(cg, new THREE.BoxGeometry(0.62, 0.34, 0.3), M.gips, 0.1, 0.17, 0); const cr = add(cg, roofG, roofM[1], 0.1, 0.34, 0); cr.scale.set(0.66, 0.2, 0.34);
  add(cg, new THREE.BoxGeometry(0.22, 0.72, 0.22), M.gips, -0.3, 0.36, 0); const sp = add(cg, new THREE.ConeGeometry(0.17, 0.42, 4), roofM[1], -0.3, 0.93, 0); sp.rotation.y = PI / 4;}

// ---------- Modellbäume ----------
{const R = rng(9), trees = [];
  const ok = (x, z, r) => {if (Math.abs(x) > BX - 0.25 || Math.abs(z) > BZ - 0.25) return false; const [a, b] = Lp(x, z);
    if (Math.abs(a) < 1.34 + r || Math.abs(a - RA) < 0.52 + r) return false; if (Math.abs(a) < 2.0 && Math.abs(b - GB) < 0.7) return false;
    if (a > SOLAR.a0 - 0.3 - r && a < SOLAR.a1 + 0.3 + r && b > SOLAR.b0 - 0.3 - r && b < SOLAR.b1 + 0.3 + r) return false;
    if (x > PLANT.x0 - 0.1 - r && x < PLANT.x1 + 0.1 + r && z > PLANT.z0 - 0.1 - r && z < PLANT.z1 + 0.1 + r) return false;
    if (HOUSES.some(h => Math.hypot(h[0] - x, h[1] - z) < 0.46 + r) || STREETS.some(s => segDist(x, z, s) < 0.17 + r) || TURB0.some(t => Math.hypot(t[0] - x, t[1] - z) < 0.42 + r)) return false;
    return !trees.some(t => Math.hypot(t.x - x, t.z - z) < (t.r + r) * 0.82);};
  const put = (x, z, r, con) => {if (ok(x, z, r)) trees.push({x, z, r, con, th: 0.1 + R() * 0.1, c: ['#b9cf9e', '#a4c189', '#b9cf9e', '#a4c189'][Math.floor(R() * 4)]});};
  const cluster = (cx, cz, rad, n, con = 0.3, rz = rad) => {for (let i = 0; i < n * 3 && n > 0; i++) {const a = R() * PI * 2, d = Math.sqrt(R()), k = trees.length; put(cx + Math.cos(a) * d * rad, cz + Math.sin(a) * d * rz, 0.12 + R() * 0.1, R() < con); if (trees.length > k) n--;}};
  for (const b of along(-1.86, 0.52, 0.3)) put(...Wp(-1.86 + (R() - 0.5) * 0.3, b + (R() - 0.5) * 0.2), 0.13 + R() * 0.06, false);   // Baumreihe zwischen Autobahn und Bahn
  for (const b of along(1.56, 0.74, 0.3)) if (R() < 0.75) put(...Wp(1.56 + (R() - 0.5) * 0.14, b), 0.12 + R() * 0.05, false);
  cluster(-6.95, 1.35, 1.1, 46, 0.55, 1.35); cluster(-4.6, 0.3, 0.7, 12, 0.3); cluster(-3.9, -4.3, 0.55, 8, 0.6); cluster(-7.0, -5.3, 0.4, 5, 0.4); cluster(-1.6, -3.2, 0.6, 9, 0.2);
  cluster(1.3, 4.7, 0.7, 12, 0.2); cluster(5.7, 1.7, 0.75, 14, 0.5); cluster(3.3, -4.2, 0.5, 7, 0.3); cluster(4.9, 4.0, 2.1, 16, 0.1, 1.7); cluster(7.0, 5.2, 0.5, 7, 0.6); cluster(2.4, 1.6, 0.45, 6, 0.3); cluster(6.9, -0.4, 0.5, 6, 0.6);
  const shown = trees.filter(t => !TURB.some(u => Math.hypot(u[0] - t.x, u[1] - t.z) < 0.42 + t.r));
  const tm = std('#ffffff', {roughness: 0.95}), round = shown.filter(t => !t.con), con = shown.filter(t => t.con);
  inst(scene, new THREE.IcosahedronGeometry(1, 3), tm, round.map(t => ({p: [t.x, gy(t.x, t.z) + t.th + t.r * 0.82, t.z], s: [t.r, t.r * 0.95, t.r], c: t.c})));
  const cgm = new THREE.ConeGeometry(1, 1, 16); cgm.translate(0, 0.5, 0);
  inst(scene, cgm, tm, con.map(t => ({p: [t.x, gy(t.x, t.z) + t.th * 0.6, t.z], s: [t.r * 0.72, t.r * 3.3, t.r * 0.72], c: t.c})));
  inst(scene, new THREE.CylinderGeometry(0.014, 0.018, 1, 6), std('#b7a585', {roughness: 0.8}), shown.map(t => ({p: [t.x, gy(t.x, t.z) + t.th / 2, t.z], s: [1, t.th + 0.04, 1]})));}

// ---------- Licht ----------
scene.add(new THREE.HemisphereLight('#f4f6ff', '#cfc4b0', 0.5));
const key = new THREE.DirectionalLight('#fff0db', 3.4); key.position.set(-11, 17, 8.5); key.target.position.set(0, 0, 0); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
Object.assign(key.shadow.camera, {left: -12, right: 12, top: 11, bottom: -11, near: 2, far: 50}); key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.radius = 3.5; scene.add(key, key.target);
const fill = new THREE.DirectionalLight('#e6eeff', 0.35); fill.position.set(9, 6, 6); scene.add(fill);

// ---------- Kamera: von der Tafel zurück und nach oben auf das ganze Modell ----------
const END = V3(-0.1, 0.85, 0.39);
const K = (t, tg, az, el, d, fov, ap) => ({t, tg, az, el, d, fov, ap});
const KEYS = [K(0, SIGN.clone().add(V3(0, -0.42, 0)), -37, 2.5, 14.2, 28, 0.005), K(1.5, SIGN.clone().add(V3(0.05, -0.45, 0)), -36, 5, 16.2, 28, 0.004),
  K(2.8, SIGN.clone().lerp(END, 0.7), -32, 23, 38, 27, 0.0003), K(4.0, END, -29, 31, 68, 26, 0.00002)];   // Schluss: Tafel rund 143 px breit, Modell zwischen y 600 und 1400
function mono(ts, ys, t) {const n = ts.length; if (t <= ts[0]) return ys[0]; if (t >= ts[n - 1]) return ys[n - 1];
  const dl = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) dl.push((ys[i + 1] - ys[i]) / (ts[i + 1] - ts[i]));
  for (let i = 1; i < n - 1; i++) m[i] = dl[i - 1] * dl[i] <= 0 ? 0 : 3 * (ts[i + 1] - ts[i - 1]) / ((2 * ts[i + 1] - ts[i] - ts[i - 1]) / dl[i - 1] + (ts[i + 1] + ts[i] - 2 * ts[i - 1]) / dl[i]);
  let i = 0; while (t > ts[i + 1]) i++; const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * ys[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * ys[i + 1] + (u3 - u2) * h * m[i + 1];}
function camAt(t) {const ts = KEYS.map(k => k.t), f = g => mono(ts, KEYS.map(g), t);
  const k = {tg: V3(f(k => k.tg.x), f(k => k.tg.y), f(k => k.tg.z)), az: f(k => k.az), el: f(k => k.el), d: Math.exp(f(k => Math.log(k.d))), fov: f(k => k.fov), ap: Math.exp(f(k => Math.log(k.ap)))};
  const A = k.az * PI / 180, E = k.el * PI / 180;
  cam.position.copy(k.tg).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(k.d)); cam.fov = k.fov;
  cam.near = clamp(k.d * 0.25, 1.5, 30); cam.far = 620; cam.updateProjectionMatrix(); cam.lookAt(k.tg); cam.updateMatrixWorld(); return k;}

// ---------- Nachbearbeitung: Kontaktschatten (N8AO), Tiefenschärfe, leichte Vignette; doppelte Auflösung gegen Treppchen ----------
const SS = +(Q.get('ss') || 2);
const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W * SS, H * SS, {type: THREE.HalfFloatType})); composer.setPixelRatio(SS); composer.setSize(W, H);
const ao = new N8AOPass(scene, cam, W * SS, H * SS); Object.assign(ao.configuration, {aoRadius: 0.55, distanceFalloff: 1, intensity: 3.4, aoSamples: 16, denoiseSamples: 8, denoiseRadius: 10, gammaCorrection: false, color: new THREE.Color('#3a2f22')});
composer.addPass(ao);
// Kräftige Unschärfe vor und hinter der Tafel beruhigt die Untertitelzone; zwei Durchgänge hintereinander, damit kein Abtastmuster sichtbar wird.
const BOKEH = [0, 1].map(() => {const b = new BokehPass(scene, cam, {focus: 10, aperture: 0, maxblur: 0.015}); composer.addPass(b);
  const r0 = b.render.bind(b); b.render = (...a) => {const bg = scene.background; scene.background = null; r0(...a); scene.background = bg;}; return b;});
composer.addPass(new OutputPass());
composer.addPass(new ShaderPass({uniforms: {tDiffuse: {value: null}}, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: 'uniform sampler2D tDiffuse; varying vec2 vUv; void main(){ vec4 c = texture2D(tDiffuse, vUv); vec3 x = clamp((c.rgb - 0.5) * 1.06 + 0.5, 0.0, 1.0); float l = dot(x, vec3(0.2126, 0.7152, 0.0722)); x = mix(vec3(l), x, 1.08); gl_FragColor = vec4(clamp(x, 0.0, 1.0), c.a); }'}));
{const vg = new ShaderPass(VignetteShader); vg.uniforms.offset.value = 0.85; vg.uniforms.darkness.value = 0.55; composer.addPass(vg);}

// ---------- Overlay ----------
document.body.classList.add('light');
$('title').innerHTML = 'Was wäre, wenn die<br>Grünen allein regieren?';
$('sub').textContent = 'Stell dir vor, die Grünen regieren ab morgen allein.';
$('src').textContent = 'Quelle: Bundestagswahlprogramm Bündnis 90/Die Grünen 2025 · Modell vereinfacht';

// ---------- Zeit ----------
function setT(t) {
  // Klapptafel: kippt 0,8–1,6 s über die waagerechte Achse, federt kurz nach
  const u = seg(t, 0.8, 1.6), after = t - 1.6; FLAP.rotation.x = PI * eio(u) + (after > 0 ? 0.09 * Math.exp(-after * 7) * Math.sin(after * 19) : 0);
  driveAll(t);
  for (const o of ROTORS) o.r.rotation.z = o.ph - t * 1.5;
  {const b = -3.5 + t * 1.75, p = Wp(RA, b); TRAIN.position.set(p[0], 0, p[1]);}
  for (const s of STEAM) {const ph = (((s.i + 0.3) / NSTEAM + t * 0.04) % 1 + 1) % 1, r = s.tw.r * (0.6 - 0.34 * ph) * s.k, w = s.tw.r * (0.12 + 0.14 * ph);   // steigt auf, wird kleiner, zieht leicht nach links hinten (weg vom Schornstein)
    s.s.position.set(s.tw.x + Math.cos(s.a) * w - ph * ph * 0.3, s.tw.y + ph * 1.25, s.tw.z + Math.sin(s.a) * w - ph * ph * 0.1); const q = Math.max(1e-4, r * smooth(clamp((1 - ph) * 3.5)) * smooth(clamp(ph * 7 + 0.45))); s.s.scale.set(q, q * 0.9, q);}
  const k = camAt(t), fp = SIGN.clone().lerp(END, smooth(seg(t, 1.7, 3.6)));
  for (const b of BOKEH) {b.uniforms.focus.value = cam.position.distanceTo(fp); b.uniforms.aperture.value = k.ap * 0.7;}}
window.TOTAL = 120;
window.renderFrame = f => {setT(f / 30); composer.render();};
window.DBG = {renderer, scene, cam, THREE, setT, composer};
setT(Q.has('t') ? +Q.get('t') : 4); composer.render();
if (Q.has('bench')) {const gl = renderer.getContext(), px = new Uint8Array(4), t0 = performance.now(); for (let i = 0; i < 5; i++) {setT(i * 0.7); composer.render(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);} console.warn('ms je Bild', ((performance.now() - t0) / 5).toFixed(0)); setT(+Q.get('t') || 4); composer.render();}
window.ready = true;
