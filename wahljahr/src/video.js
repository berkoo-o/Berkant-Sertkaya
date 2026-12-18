// „Superwahljahr 2027: Fünf Länder wählen neu“ (18.12.2026), Stil 2 (Papierkarte mit Landeswappen, gewählt am 18.12.2026).
// Eine einzige Papierkarte von Deutschland über das ganze Bild, die Kamera gleitet ruhig von Station zu Station:
// Einstieg: die fünf Wahlländer heben sich als Papierstapel, der rote Wollfaden spannt sich (37 %) · SH (18. April) · langer Flug zum Saarland (18. April)
// · NRW (25. April, 13 Mio. Wahlberechtigte gegen 9,6 Mio., Umfrage) · Bremen (30. Mai) · Niedersachsen (Herbst, Umfrage)
// · „ganz Deutschland“: eine Lichtwelle läuft über alle 16 Länder, die Kamera zieht auf · Bundesrat als Halbkreis in der Ostsee (22 von 69 Stimmen) · Frage · Outro.
// Wahrzeichen, Wappen und Regierungskarten klappen wie in einem Pop-up-Buch hoch, sobald ihr Land dran ist.
// Zeiten: v = Stimm-Zeit (voice/words.json, Take 2); ohne Stimme gelten die geplanten Zeiten in DEF. Im Video beginnt die Stimme bei VO = 0,15 s.
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15;
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));
const MAP = await (await fetch('./wahljahr/karte.json')).json();
let WORDS = null; try {const r = await fetch('wahljahr/voice/words.json'); if (r.ok) WORDS = (await r.json()).words;} catch (e) {}
const WAPPEN = {};   // Landeswappen (Wikimedia Commons, gemeinfrei, siehe wappen/QUELLEN.md)
await Promise.all(['DE-SH', 'DE-SL', 'DE-NW', 'DE-HB', 'DE-NI'].map(async iso => {for (const ext of ['png', 'svg']) {try {const im = new Image(); im.src = `./wahljahr/wappen/${iso}.${ext}`; await im.decode(); WAPPEN[iso] = im; break;} catch (e) {}}}));

// ------------------------------------------------------------------ easing
const clamp = u => Math.max(0, Math.min(1, u)), seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), smr = u => u * u * u * (u * (u * 6 - 15) + 10), eo = u => 1 - Math.pow(1 - u, 3), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const backS = (u, c1 = 1.2) => {if (u <= 0) return 0; if (u >= 1) return 1; const c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};   // sanftes Überschwingen (etwa 4 %)
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const bump = (v, t, d = 0.5) => {const u = (v - t) / d; return u > 0 && u < 1 ? Math.sin(PI * u) : 0;};

// ------------------------------------------------------------------ timeline (voice time)
const DEF = {y2027: 0.08, fuenf: 2.0, neu: 3.04, drittel: 5.4, anfang: 7.68, sh: 9.36, guenther: 11.12, selben: 13.88, saarland: 15.88, rehlinger: 17.6, woche: 20.32, f25: 21.4, groesste: 23.2,
  nrw: 24.24, dreizehn: 26.4, anderen: 29.08, umfragen: 31.12, wuest: 32.72, platz: 34.2, afd: 35.68, mai: 36.88, bremen: 38.0, herbst: 40.16, nds: 40.8, lies: 42.76, spd: 43.28, cduafd: 44.48,
  gleichauf: 45.88, warum: 47.07, diese: 49.33, z22: 50.88, z69: 51.92, bundesrat: 53.12, gesetze: 54.52, welche: 57.0, spannend: 58.84, end: 61.12};
const TM = {...DEF};
if (WORDS) {const W_ = WORDS.filter(w => !/^\[|\]$/.test(w.text)), norm = s => s.toLowerCase().replace(/[^a-zäöüß0-9]/g, '');
  const at = (word, n = 0, end = false) => {let k = -1; for (const w of W_) if (norm(w.text).startsWith(word) && ++k === n) return end ? w.end : w.start; console.error('word not found', word, n); return null;};
  Object.assign(TM, {y2027: at('zweitausend'), fuenf: at('fünf'), neu: at('neu'), drittel: at('drittel'), anfang: at('anfang'), sh: at('schleswig'), guenther: at('günther'), selben: at('selben'),
    saarland: at('saarland'), rehlinger: at('rehlinger'), woche: at('woche'), f25: at('fünfundzwanzigsten'), groesste: at('größte'), nrw: at('nordrhein'), dreizehn: at('dreizehn'), anderen: at('anderen'),
    umfragen: at('umfragen'), wuest: at('wüst'), platz: at('platz'), afd: at('afd'), mai: at('dreißigsten'), bremen: at('bremen'), herbst: at('herbst'), nds: at('niedersachsen'), lies: at('lies'),
    spd: at('spd', 1), cduafd: at('cdu', 2), gleichauf: at('gleichauf'), warum: at('warum'), diese: at('diese'), z22: at('zweiundzwanzig'), z69: at('neunundsechzig'), bundesrat: at('bundesrat'),
    gesetze: at('gesetze'), welche: at('welche'), spannend: at('spannendsten'), end: W_[W_.length - 1].end});}
const OUT0 = TM.end + 0.45, END_V = OUT0 + 3.0;

// ------------------------------------------------------------------ renderer, scene, camera, light
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.35;
scene.background = new THREE.Color(0xefe7d8);
const cam = new THREE.PerspectiveCamera(28, W / H, 0.05, 300);
scene.add(new THREE.HemisphereLight(0xfffaf0, 0xb9ad98, 0.85));
const key = new THREE.DirectionalLight(0xfff3df, 1.55); key.position.set(-3.5, 9, 3.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 6;
Object.assign(key.shadow.camera, {left: -6, right: 6, top: 7, bottom: -7, near: 1, far: 30}); key.shadow.bias = -0.0003; scene.add(key);
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.userData.c = c; t.userData.draw = draw; return t;};
const redraw = t => {const c = t.userData.c, g = c.getContext('2d'); g.clearRect(0, 0, c.width, c.height); t.userData.draw(g, c.width, c.height); t.needsUpdate = true;};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const S = grp(scene);

// ---------- Karte: Formkoordinaten (x, y) mit y = Norden; nach rotateX(−90°) liegt die Form flach, Norden = −z ----------
const at = (lon, lat) => [0.4014 * (lon - 10.45), -0.64 * (lat - 51.15)];      // Weltkoordinaten x, z
const shapes = polys => polys.map(rings => {const v = r => r.map(([x, y]) => new THREE.Vector2(x, y)); const s = new THREE.Shape(v(rings[0])); for (const h of rings.slice(1)) s.holes.push(new THREE.Path(v(h))); return s;});
// Platte: Unterkante y0, Höhe h; die Fase rückt die Deckfläche um b ein (die Fugen sind schon in karte.json)
function slab(par, shp, h, mat, y0 = 0, bevel = 0.004) {const b = Math.min(bevel, h * 0.3);
  const g = new THREE.ExtrudeGeometry(shp, {depth: Math.max(0.0005, h - 2 * b), bevelEnabled: b > 0, bevelThickness: b, bevelSize: b, bevelOffset: -b, bevelSegments: 2, curveSegments: 1});
  g.rotateX(-PI / 2); g.translate(0, y0 + b, 0); return add(par, g, mat);}
// Kanten einer Form als feine Linie in Höhe y
function edges(par, polys, y, mat) {for (const rings of polys) for (const r of rings) {const pts = r.map(([x, yy]) => V3(x, y, -yy)); pts.push(pts[0]);
  par.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat));}}
const VOTE = {   // Wahlländer: Termin, Mittelpunkt für Schild/Gebäude (Länge, Breite), Stecknadel, Reihenfolge des roten Fadens (Süden nach Norden)
  'DE-SL': {date: '18. April', name: 'Saarland', a: [6.98, 49.38], pin: [7.2, 49.5], ord: 0},
  'DE-NW': {date: '25. April', name: 'Nordrhein-Westfalen', a: [7.5, 51.45], pin: [7.75, 51.75], ord: 1},
  'DE-HB': {date: '30. Mai', name: 'Bremen', a: [8.78, 53.1], pin: [8.78, 53.1], ord: 2},
  'DE-NI': {date: 'Herbst', name: 'Niedersachsen', a: [9.7, 52.5], pin: [10.3, 52.85], ord: 3},
  'DE-SH': {date: '18. April', name: 'Schleswig-Holstein', a: [9.7, 54.2], pin: [10.1, 54.05], ord: 4}};
const STATES = MAP.states.map(s => ({...s, shp: shapes(s.polys), vote: VOTE[s.iso]}));
const VOTED = STATES.filter(s => s.vote).sort((a, b) => a.vote.ord - b.vote.ord);
const GER_PTS = []; for (const s of MAP.states) for (const p of s.polys) for (const [x, y] of p[0]) GER_PTS.push(V3(x, 0, -y));
const inRing = (x, y, r) => {let c = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) {const [xi, yi] = r[i], [xj, yj] = r[j]; if (((yi > y) !== (yj > y)) && (x < (xj - xi) * (y - yi) / (yj - yi) + xi)) c = !c;} return c;};
const stateAt = (x, z) => STATES.find(s => s.polys.some(p => inRing(x, -z, p[0]) && !p.slice(1).some(h => inRing(x, -z, h))));
// Kamera so stellen, dass Deutschland die Bildbreite füllt (Rand x0..x1) und senkrecht im Band y0..y1 sitzt
function fitCam(az, el, B) {const A = az * PI / 180, E = el * PI / 180, dir = V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A));
  let t = V3(0, 0, 0), d = 12;
  for (let it = 0; it < 80; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();
    let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of (B.pts || GER_PTS)) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = B.xOnly ? (x1 - x0) / (B.x1 - B.x0) : Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(cam.fov / 2 * PI / 180);
    const right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld(); return {t, d, az, el};}
const neighbours = (par, h, matFn, y0 = 0) => MAP.neighbors.forEach((c, i) => slab(par, shapes(c.polys), h, matFn(i, c.name), y0, Math.min(0.004, h * 0.3)));

// ------------------------------------------------------------------ Papier-Ausschnitte: Wahrzeichen mit weißem Papierrand (wie im Stiltest 7)
// Ausschnitt: draw zeichnet die Figur auf ein Canvas (w × h in Welt-Einheiten), drumherum entsteht ein weißer Papierrand; steht leicht nach hinten gelehnt zur Kamera
function paperCut(par, w, h, draw, x, y, z, o = {}) {const PX = o.px || 700, cw = Math.round(w * PX), ch = Math.round(h * PX), pad = Math.round(PX * 0.022), rim = pad * 0.7;
  const src = document.createElement('canvas'); src.width = cw; src.height = ch; draw(src.getContext('2d'), cw, ch);
  const t = tex(cw + 2 * pad, ch + 2 * pad, (g, W2, H2) => {for (let a = 0; a < 24; a++) g.drawImage(src, pad + Math.cos(a / 24 * PI * 2) * rim, pad + Math.sin(a / 24 * PI * 2) * rim);
    g.globalCompositeOperation = 'source-in'; g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, W2, H2); g.globalCompositeOperation = 'source-over'; g.drawImage(src, pad, pad);
    g.globalCompositeOperation = 'source-atop'; const r = rng(cw + ch); for (let i = 0; i < W2 * H2 / 60; i++) {g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '80,60,40'},${0.04 + r() * 0.05})`; g.fillRect(r() * W2, r() * H2, 2, 2);} g.globalCompositeOperation = 'source-over';});
  const m = new THREE.MeshStandardMaterial({map: t, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9});
  const G = grp(par, x, y, z); G.rotation.set(o.lean ?? -0.38, (o.yaw ?? 0.05), 0, 'YXZ');
  const W2 = w * (cw + 2 * pad) / cw, H2 = h * (ch + 2 * pad) / ch, p = new THREE.Mesh(new THREE.PlaneGeometry(W2, H2), m); p.position.y = H2 / 2 - pad / PX * 0.6; p.castShadow = true; p.receiveShadow = true;
  p.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5}); G.add(p);
  G.userData = {lean: o.lean ?? -0.38, yaw: o.yaw ?? 0.05, plane: p};
  if (!o.noBase) {const bs = add(G, new THREE.BoxGeometry(W2 * 0.5, 0.004, 0.05), std(0xf3ecdf, {roughness: 0.9}), 0, 0.002, 0.02); bs.rotation.x = -(o.lean ?? -0.38); G.userData.bs = bs;}
  return G;}
const poly = (g, pts, col) => {g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fillStyle = col; g.fill();};
const DRAW = {
  dom: (g, w, h) => {const st = '#7b7f89', dk = '#4b4f59', lt = '#9a9ea8';   // Kölner Dom: zwei Türme mit Spitzen, Langhaus
    poly(g, [[w * 0.06, h], [w * 0.06, h * 0.7], [w * 0.5, h * 0.52], [w * 0.94, h * 0.7], [w * 0.94, h]], st);
    for (const [a, b] of [[0.1, 0.38], [0.62, 0.9]]) {poly(g, [[w * a, h], [w * a, h * 0.3], [w * b, h * 0.3], [w * b, h]], st); poly(g, [[w * a, h * 0.3], [w * (a + b) / 2, h * 0.015], [w * b, h * 0.3]], st);
      g.fillStyle = dk; g.fillRect(w * ((a + b) / 2 - 0.006), 0, w * 0.012, h * 0.05);
      for (const [yy, hh] of [[0.36, 0.14], [0.56, 0.16], [0.78, 0.15]]) for (const dx of [-0.065, 0.065]) {const cx = w * ((a + b) / 2 + dx); g.fillStyle = dk; g.beginPath(); g.moveTo(cx - w * 0.032, h * (yy + hh)); g.lineTo(cx - w * 0.032, h * (yy + 0.03)); g.lineTo(cx, h * yy); g.lineTo(cx + w * 0.032, h * (yy + 0.03)); g.lineTo(cx + w * 0.032, h * (yy + hh)); g.fill();}
      g.strokeStyle = lt; g.lineWidth = w * 0.006; for (const t of [0.42, 0.62, 0.86]) {g.beginPath(); g.moveTo(w * a, h * t * 0.3 + h * 0.3 * (1 - t) * 0 + h * 0.3 - h * 0.3 * t); g.stroke();}}
    g.fillStyle = dk; g.beginPath(); g.arc(w * 0.5, h * 0.72, w * 0.06, 0, PI * 2); g.fill(); g.fillStyle = lt; g.beginPath(); g.arc(w * 0.5, h * 0.72, w * 0.03, 0, PI * 2); g.fill();
    g.fillStyle = dk; g.beginPath(); g.moveTo(w * 0.44, h); g.lineTo(w * 0.44, h * 0.86); g.lineTo(w * 0.5, h * 0.8); g.lineTo(w * 0.56, h * 0.86); g.lineTo(w * 0.56, h); g.fill();},
  leuchtturm: (g, w, h) => {const yT = h * 0.24, bw = w * 0.8, tw = w * 0.5, X = (t, side) => w / 2 + side * (bw + (tw - bw) * t) / 2;   // rot-weißer Leuchtturm
    for (let i = 0; i < 5; i++) {const t0 = i / 5, t1 = (i + 1) / 5, y0 = h - (h - yT) * t0, y1 = h - (h - yT) * t1; poly(g, [[X(t0, -1), y0], [X(t1, -1), y1], [X(t1, 1), y1], [X(t0, 1), y0]], i % 2 ? '#fbf8f1' : '#d8333c');}
    g.fillStyle = '#2b2b33'; g.fillRect(w * 0.16, yT - h * 0.025, w * 0.68, h * 0.025); g.fillStyle = '#f6d36b'; g.fillRect(w * 0.3, h * 0.12, w * 0.4, yT - h * 0.145);
    g.strokeStyle = '#2b2b33'; g.lineWidth = w * 0.03; g.strokeRect(w * 0.3, h * 0.12, w * 0.4, yT - h * 0.145); poly(g, [[w * 0.24, h * 0.125], [w * 0.5, h * 0.03], [w * 0.76, h * 0.125]], '#d8333c');
    g.fillStyle = '#2b2b33'; g.fillRect(w * 0.47, 0, w * 0.06, h * 0.04); g.fillStyle = '#2b2b33'; g.fillRect(w * 0.42, h * 0.86, w * 0.16, h * 0.14);},
  muehle: (g, w, h) => {const hx = w * 0.5, hy = h * 0.34;   // Windmühle mit vier Flügeln
    poly(g, [[w * 0.3, h], [w * 0.38, h * 0.42], [w * 0.62, h * 0.42], [w * 0.7, h]], '#5d7e66'); g.fillStyle = '#f3ecdf'; g.fillRect(w * 0.27, h * 0.66, w * 0.46, h * 0.03);
    g.fillStyle = '#3d3f47'; g.beginPath(); g.ellipse(hx, h * 0.42, w * 0.15, h * 0.08, 0, PI, 0); g.fill(); g.fillStyle = '#3d3f47'; g.fillRect(w * 0.45, h * 0.84, w * 0.1, h * 0.16);
    g.fillStyle = '#f3ecdf'; g.fillRect(w * 0.46, h * 0.52, w * 0.08, h * 0.07);
    if (g.noBlades) return;
    for (let k = 0; k < 4; k++) {g.save(); g.translate(hx, hy); g.rotate(0.35 + k * PI / 2); g.fillStyle = '#e9dcc2'; g.fillRect(w * 0.03, -w * 0.045, h * 0.3, w * 0.09);
      g.strokeStyle = '#8a6a4a'; g.lineWidth = w * 0.012; g.strokeRect(w * 0.03, -w * 0.045, h * 0.3, w * 0.09); for (let i = 1; i < 6; i++) {g.beginPath(); g.moveTo(w * 0.03 + i * h * 0.05, -w * 0.045); g.lineTo(w * 0.03 + i * h * 0.05, w * 0.045); g.stroke();}
      g.fillStyle = '#8a6a4a'; g.fillRect(0, -w * 0.012, h * 0.33, w * 0.024); g.restore();}
    g.fillStyle = '#3d3f47'; g.beginPath(); g.arc(hx, hy, w * 0.035, 0, PI * 2); g.fill();},
  turm: (g, w, h) => {poly(g, [[w * 0.38, h], [w * 0.45, h * 0.34], [w * 0.55, h * 0.34], [w * 0.62, h]], '#9aa0ad');   // Berliner Fernsehturm
    g.fillStyle = '#7c8494'; g.beginPath(); g.arc(w * 0.5, h * 0.28, w * 0.36, 0, PI * 2); g.fill(); g.fillStyle = '#4f5563'; g.fillRect(w * 0.15, h * 0.28 - h * 0.012, w * 0.7, h * 0.024);
    g.fillStyle = '#9aa0ad'; g.fillRect(w * 0.47, h * 0.06, w * 0.06, h * 0.16); for (let i = 0; i < 4; i++) {g.fillStyle = i % 2 ? '#fbf8f1' : '#d8333c'; g.fillRect(w * 0.475, h * (0.0 + i * 0.016), w * 0.05, h * 0.016);}},
  holstentor: (g, w, h) => {const br = '#a8503a', dk = '#6e2f22';   // Holstentor: zwei Rundtürme mit Spitzhelmen, Tor in der Mitte
    poly(g, [[w * 0.3, h], [w * 0.3, h * 0.45], [w * 0.5, h * 0.3], [w * 0.7, h * 0.45], [w * 0.7, h]], br);
    for (const c of [0.2, 0.8]) {g.fillStyle = br; g.fillRect(w * (c - 0.15), h * 0.38, w * 0.3, h * 0.62); poly(g, [[w * (c - 0.17), h * 0.4], [w * c, h * 0.02], [w * (c + 0.17), h * 0.4]], '#4f5a5e');
      g.fillStyle = dk; for (const yy of [0.5, 0.66, 0.82]) g.fillRect(w * (c - 0.05), h * yy, w * 0.1, h * 0.06);}
    g.fillStyle = dk; g.beginPath(); g.moveTo(w * 0.42, h); g.lineTo(w * 0.42, h * 0.74); g.arc(w * 0.5, h * 0.74, w * 0.08, PI, 0); g.lineTo(w * 0.58, h); g.fill();
    g.fillStyle = '#e9dcc2'; g.fillRect(w * 0.36, h * 0.54, w * 0.28, h * 0.04);},
  alpen: (g, w, h) => {const pk = [[0, 1], [0.06, 0.55], [0.12, 0.7], [0.2, 0.25], [0.28, 0.6], [0.36, 0.35], [0.44, 0.65], [0.52, 0.1], [0.6, 0.5], [0.68, 0.3], [0.76, 0.62], [0.84, 0.2], [0.92, 0.55], [1, 0.4], [1, 1]];
    poly(g, pk.map(([a, b]) => [a * w, b * h]), '#8e9cae'); for (let i = 1; i < pk.length - 2; i++) {const [a, b] = pk[i]; if (b > 0.4) continue; poly(g, [[(a - 0.035) * w, (b + 0.13) * h], [a * w, b * h], [(a + 0.035) * w, (b + 0.13) * h], [a * w, (b + 0.09) * h]], '#fbf8f1');}},
  alpen2: (g, w, h) => {const pk = [[0, 1], [0.08, 0.4], [0.18, 0.62], [0.3, 0.2], [0.42, 0.55], [0.55, 0.3], [0.66, 0.6], [0.78, 0.15], [0.9, 0.5], [1, 0.35], [1, 1]];
    poly(g, pk.map(([a, b]) => [a * w, b * h]), '#b4bfcd'); for (let i = 1; i < pk.length - 2; i++) {const [a, b] = pk[i]; if (b > 0.35) continue; poly(g, [[(a - 0.03) * w, (b + 0.11) * h], [a * w, b * h], [(a + 0.03) * w, (b + 0.11) * h]], '#fbf8f1');}},
  musikanten: (g, w, h) => {const E = (x, y, rx, ry, c, r = 0) => {g.fillStyle = c; g.beginPath(); g.ellipse(x * w, y * h, rx * w, ry * h, r, 0, PI * 2); g.fill();};   // Bremer Stadtmusikanten
    for (const lx of [0.3, 0.42, 0.6, 0.72]) {g.fillStyle = '#8a8f98'; g.fillRect(lx * w, 0.66 * h, 0.06 * w, 0.34 * h);}
    E(0.52, 0.66, 0.3, 0.12, '#8a8f98'); poly(g, [[0.26 * w, 0.62 * h], [0.14 * w, 0.42 * h], [0.24 * w, 0.4 * h], [0.34 * w, 0.58 * h]], '#8a8f98'); E(0.14, 0.46, 0.08, 0.05, '#8a8f98', -0.5);
    E(0.15, 0.32, 0.025, 0.08, '#8a8f98', -0.2); E(0.21, 0.32, 0.025, 0.08, '#8a8f98', 0.25);
    E(0.55, 0.49, 0.2, 0.06, '#a5713f'); E(0.35, 0.44, 0.07, 0.05, '#a5713f'); E(0.31, 0.4, 0.02, 0.04, '#7c5230', 0.3); poly(g, [[0.73 * w, 0.48 * h], [0.84 * w, 0.4 * h], [0.86 * w, 0.43 * h], [0.75 * w, 0.52 * h]], '#a5713f');
    E(0.57, 0.36, 0.12, 0.05, '#2f2f36'); E(0.45, 0.31, 0.05, 0.04, '#2f2f36'); poly(g, [[0.41 * w, 0.29 * h], [0.42 * w, 0.24 * h], [0.45 * w, 0.28 * h]], '#2f2f36'); poly(g, [[0.46 * w, 0.28 * h], [0.49 * w, 0.24 * h], [0.5 * w, 0.29 * h]], '#2f2f36');
    poly(g, [[0.68 * w, 0.36 * h], [0.78 * w, 0.28 * h], [0.8 * w, 0.31 * h], [0.7 * w, 0.38 * h]], '#2f2f36');
    E(0.58, 0.22, 0.07, 0.045, '#f3ecdf'); E(0.52, 0.15, 0.03, 0.04, '#f3ecdf'); poly(g, [[0.5 * w, 0.1 * h], [0.52 * w, 0.06 * h], [0.55 * w, 0.1 * h]], '#d8333c'); poly(g, [[0.47 * w, 0.15 * h], [0.43 * w, 0.165 * h], [0.47 * w, 0.175 * h]], '#e8a33c');
    for (const [a, c] of [[-0.9, '#3f7f55'], [-0.6, '#2f5f8f'], [-0.3, '#d8333c']]) {g.save(); g.translate(0.64 * w, 0.21 * h); g.rotate(a); E(0, -0.06, 0.018, 0.06, c); g.restore();}
    E(0.56, 0.27, 0.008, 0.03, '#e8a33c');},
  baum: (g, w, h) => {g.fillStyle = '#8a6a4a'; g.fillRect(w * 0.44, h * 0.6, w * 0.12, h * 0.4); g.fillStyle = '#5d9f62'; g.beginPath(); g.arc(w * 0.5, h * 0.38, w * 0.42, 0, PI * 2); g.fill(); g.fillStyle = 'rgba(255,255,255,0.12)'; g.beginPath(); g.arc(w * 0.38, h * 0.3, w * 0.16, 0, PI * 2); g.fill();},
  tanne: (g, w, h) => {g.fillStyle = '#8a6a4a'; g.fillRect(w * 0.44, h * 0.78, w * 0.12, h * 0.22); for (const [y0, y1, s] of [[0.42, 0.82, 0.5], [0.22, 0.6, 0.4], [0.02, 0.38, 0.28]]) poly(g, [[w * (0.5 - s), h * y1], [w * 0.5, h * y0], [w * (0.5 + s), h * y1]], '#3f7f55');}};

// ------------------------------------------------------------------ Papierkarte (Meer, Nachbarländer, 16 Länder; die Wahlländer als Stapel aus vier Papierlagen)
const fiber = (base, seed) => tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(seed);
  for (let i = 0; i < 2600; i++) {g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '90,70,40'},${0.03 + r() * 0.05})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);}
  for (let i = 0; i < 60; i++) {g.strokeStyle = `rgba(120,100,70,${0.04 + r() * 0.05})`; g.lineWidth = 1; g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.quadraticCurveTo(x + r() * 30 - 15, y + r() * 30 - 15, x + r() * 40 - 20, y + r() * 40 - 20); g.stroke();}});
const paper = (c, seed) => {const t = fiber(c, seed); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return std(0xffffff, {map: t, roughness: 0.92, emissive: 0xfff3dc, emissiveIntensity: 0});};
{const sea = fiber('#c9d9d6', 4); sea.wrapS = sea.wrapT = THREE.RepeatWrapping; sea.repeat.set(10, 10); add(S, new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), std(0xffffff, {map: sea, roughness: 0.95}), 0, 0, 0);}
const nbM = paper('#ebe4d6', 7); neighbours(S, 0.022, () => nbM);
const VC = {'DE-SH': '#3f7fb6', 'DE-SL': '#7a62b5', 'DE-NW': '#2f9b7c', 'DE-HB': '#e08a3c', 'DE-NI': '#e2b23a'};
const TOPH = 0.2, LOWH = 0.045, NBH = 0.022;
const WAVE = [], STACK = {}, TOPG = {};   // WAVE: Materialien mit Lichtwelle (Süd → Nord), STACK: Papierstapel der Wahlländer, TOPG: alles, was oben auf einem Wahlland steht
const cz = s => {let a = 0, n = 0; for (const p of s.polys) for (const [, y] of p[0]) {a -= y; n++;} return a / n;};
STATES.forEach((s, i) => {
  if (!s.vote) {const m = paper(['#e8dfcf', '#dfd5c2', '#ece4d4', '#dcd1bd'][i % 4], 10 + i); slab(S, s.shp, LOWH, m, 0, 0.004); WAVE.push({m, z: cz(s)}); return;}
  const G = grp(S), base = new THREE.Color(VC[s.iso]); STACK[s.iso] = G; G.scale.y = LOWH / TOPH;
  for (let k = 0; k < 4; k++) {const c = base.clone().lerp(new THREE.Color('#f3ecdf'), (3 - k) * 0.22), m = paper('#' + c.getHexString(), 30 + k + i * 4); slab(G, s.shp, 0.046, m, k * 0.05, 0.004); WAVE.push({m, z: cz(s)});}
  TOPG[s.iso] = grp(S, 0, LOWH, 0);});
const NBB = MAP.neighbors.map(c => c.polys.map(p => {let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const [x, y] of p[0]) {x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y);} return {p, x0, x1, y0, y1};}));
const onNeighbour = (x, z) => NBB.some(ps => ps.some(({p, x0, x1, y0, y1}) => x >= x0 && x <= x1 && -z >= y0 && -z <= y1 && inRing(x, -z, p[0])));
// wohin gehört ein Punkt: Wahlland (Gruppe oben auf dem Stapel), anderes Land, Nachbarland oder Meer
const place = (lo, la) => {const [x, z] = at(lo, la), s = stateAt(x, z); if (s && s.vote) return {par: TOPG[s.iso], x, y: 0, z, iso: s.iso};
  return {par: S, x, z, y: s ? LOWH : onNeighbour(x, z) ? NBH : 0};};

// ------------------------------------------------------------------ Pop-up: ein Ausschnitt liegt flach und klappt hoch (Klapptafel über die waagerechte Achse)
const POPS = [];
const pop = (G, t0, d = 0.62) => {POPS.push({G, t0, d}); G.visible = false; G.userData.y0 = G.position.y; return G;};
function setPop({G, t0, d}, v) {const u = seg(v, t0, t0 + d), e = backS(u, 1.0); G.visible = u > 0; if (!G.visible) return;
  G.rotation.x = -PI / 2 + (PI / 2 + G.userData.lean) * e; G.scale.setScalar(0.55 + 0.45 * Math.min(1, e)); if (G.userData.bs) G.userData.bs.rotation.x = -G.rotation.x;}
const cutAt = (k, w, h, lo, la, o = {}) => {const q = place(lo, la); return paperCut(q.par, w, h, o.draw || DRAW[k], q.x, q.y, q.z, o);};
// Papier-Textur mit weißem Rand (für Teile, die sich drehen, z. B. die Mühlenflügel)
const rimTex = (cw, ch, draw, PX) => {const pad = Math.round(PX * 0.022), rim = pad * 0.7, src = document.createElement('canvas'); src.width = cw; src.height = ch; draw(src.getContext('2d'), cw, ch);
  return tex(cw + 2 * pad, ch + 2 * pad, (g, W2, H2) => {for (let a = 0; a < 24; a++) g.drawImage(src, pad + Math.cos(a / 24 * PI * 2) * rim, pad + Math.sin(a / 24 * PI * 2) * rim);
    g.globalCompositeOperation = 'source-in'; g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, W2, H2); g.globalCompositeOperation = 'source-over'; g.drawImage(src, pad, pad);});};

// ------------------------------------------------------------------ Termin-Etiketten (mit Wappen), Zahnstocher, roter Wollfaden
const TAG = {'DE-SL': [8.0, 48.8, 0.1, LOWH], 'DE-NW': [7.45, 51.95, -0.05], 'DE-HB': [7.2, 54.15, 0.08], 'DE-NI': [10.3, 52.3, -0.06], 'DE-SH': [9.55, 54.55, 0.07]};
const TAGS = [], PINS = [], heads = [];
for (const s of VOTED) {const q = place(TAG[s.iso][0], TAG[s.iso][1]), WP = WAPPEN[s.iso], TW = WP ? 680 : 560, X0 = WP ? 186 : 56;
  const lab = tex(TW, 240, (g, w, h) => {g.fillStyle = '#fffdf7'; g.fillRect(0, 0, w, h); g.fillStyle = VC[s.iso]; g.fillRect(0, 0, 24, h);
    if (WP) {const k = Math.min(132 / WP.width, 176 / WP.height); g.drawImage(WP, 104 - WP.width * k / 2, h / 2 - WP.height * k / 2, WP.width * k, WP.height * k);}
    T2(g, s.vote.date, X0, h * 0.39, '800 86px "Inter Tight"', '#1b1b22', 'left'); T2(g, s.vote.name, X0 + 2, h * 0.78, `600 ${s.vote.name.length > 14 ? 40 : 46}px Poppins`, '#3a3a44', 'left');});
  const lm = std(0xfffdf7, {roughness: 0.9}), G = grp(q.par, q.x, (TAG[s.iso][3] ?? q.y) + 0.003, q.z);   // das Saarland-Etikett liegt auf Baden-Württemberg und ragt etwas über den Rhein G.rotation.y = TAG[s.iso][2];
  add(G, new THREE.BoxGeometry(0.56 * TW / 560, 0.005, 0.24), [lm, lm, std(0xffffff, {map: lab, roughness: 0.9}), lm, lm, lm], 0, 0.0025, 0); G.scale.setScalar(0.001); TAGS.push({G, iso: s.iso});
  const [x, z] = at(...(s.iso === 'DE-NW' ? [8.3, 51.35] : s.vote.pin)), hp = 0.17;
  const P = add(TOPG[s.iso], new THREE.CylinderGeometry(0.007, 0.007, hp, 10).translate(0, hp / 2, 0), std(0xe8d3a8, {roughness: 0.8}), x, 0, z); P.scale.y = 0.001; PINS.push(P);
  heads.push(V3(x, TOPH + hp - 0.012, z));}
const THREAD = (() => {const P = []; heads.forEach((p, i) => {P.push(p); if (i < heads.length - 1) {const q = heads[i + 1]; P.push(p.clone().lerp(q, 0.5).setY(Math.min(p.y, q.y) - 0.05));}});
  const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, false, 'centripetal'), 400, 0.007, 10, false); geo.setDrawRange(0, 0); return add(S, geo, std(RED, {roughness: 0.55}));})();

// ------------------------------------------------------------------ Wahrzeichen und Wappen (klappen hoch, wenn ihr Land dran ist), Regierungskarten
const LM = {};
LM.leuchtturm = cutAt('leuchtturm', 0.085, 0.32, 8.62, 54.22); LM.holstentor = cutAt('holstentor', 0.24, 0.2, 10.69, 53.87);
LM.dom = cutAt('dom', 0.3, 0.38, 6.96, 50.94); LM.musikanten = cutAt('musikanten', 0.21, 0.26, 8.6, 53.24);
LM.muehle = cutAt('muehle', 0.26, 0.34, 8.3, 52.75, {draw: (g, w, h) => {g.noBlades = true; DRAW.muehle(g, w, h);}});
{const PXB = 1400, s = 0.25, cwb = Math.round(s * PXB), t = rimTex(cwb, cwb, (g, w, h) => {const hx = w / 2, hy = h / 2;
    for (let k = 0; k < 4; k++) {g.save(); g.translate(hx, hy); g.rotate(0.35 + k * PI / 2); g.fillStyle = '#e9dcc2'; g.fillRect(w * 0.04, -w * 0.047, w * 0.42, w * 0.094);
      g.strokeStyle = '#8a6a4a'; g.lineWidth = w * 0.012; g.strokeRect(w * 0.04, -w * 0.047, w * 0.42, w * 0.094); for (let i = 1; i < 6; i++) {g.beginPath(); g.moveTo(w * 0.04 + i * w * 0.07, -w * 0.047); g.lineTo(w * 0.04 + i * w * 0.07, w * 0.047); g.stroke();}
      g.fillStyle = '#8a6a4a'; g.fillRect(0, -w * 0.013, w * 0.47, w * 0.026); g.restore();}
    g.fillStyle = '#3d3f47'; g.beginPath(); g.arc(hx, hy, w * 0.035, 0, PI * 2); g.fill();}, PXB);
  const m = new THREE.MeshStandardMaterial({map: t, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.9}), sz = s * (cwb + 2 * Math.round(PXB * 0.022)) / cwb;
  const B = new THREE.Mesh(new THREE.PlaneGeometry(sz, sz), m); B.castShadow = true; B.customDepthMaterial = new THREE.MeshDepthMaterial({depthPacking: THREE.RGBADepthPacking, map: t, alphaTest: 0.5});
  B.position.set(0, 0.66 * 0.34 + 0.4 * 0.022, 0.006); LM.muehle.add(B); LM.blades = B;}
const WP_AT = {'DE-SH': [9.3, 53.98], 'DE-NI': [9.25, 52.42], 'DE-NW': [7.6, 51.2], 'DE-SL': [6.84, 49.38]}, WPG = {};
for (const iso in WP_AT) {const im = WAPPEN[iso]; if (!im) continue; WPG[iso] = cutAt(null, 0.22 * im.width / im.height, 0.22, ...WP_AT[iso], {draw: (g, w, h) => g.drawImage(im, 0, 0, w, h), px: 900});}
// Regierungskarten: Name, Amt und Parteien als kleine Papierkarte auf einem Aufsteller
const PC = {CDU: '#2e2e34', 'Grüne': '#4f9a45', SPD: '#c64b52', Linke: '#b8336a', AfD: '#2f8fd0'};
const govDraw = (name, role, parties, solo) => (g, w, h) => {g.fillStyle = '#fffdf7'; g.beginPath(); g.roundRect(0, 0, w, h, h * 0.08); g.fill();
  parties.forEach((p, i) => {g.fillStyle = PC[p]; g.fillRect(0, i * h / parties.length, w * 0.045, h / parties.length + 1);});
  T2(g, role, w * 0.095, h * 0.2, `500 ${Math.round(h * 0.115)}px Poppins`, '#6b6b75', 'left');
  let fs = Math.round(h * 0.2); g.font = `800 ${fs}px "Inter Tight"`; while (g.measureText(name).width > w * 0.86 && fs > 10) {fs--; g.font = `800 ${fs}px "Inter Tight"`;}
  T2(g, name, w * 0.095, h * 0.44, `800 ${fs}px "Inter Tight"`, '#1b1b22', 'left');
  let x = w * 0.095; g.font = `600 ${Math.round(h * 0.115)}px Poppins`;
  for (const p of parties) {const cw = g.measureText(p).width + h * 0.16; g.fillStyle = PC[p]; g.beginPath(); g.roundRect(x, h * 0.64, cw, h * 0.21, h * 0.105); g.fill();
    T2(g, p, x + cw / 2, h * 0.75, `600 ${Math.round(h * 0.115)}px Poppins`, '#ffffff'); x += cw + h * 0.06;}
  if (solo) T2(g, solo, x + h * 0.02, h * 0.75, `500 ${Math.round(h * 0.115)}px Poppins`, '#6b6b75', 'left');};
const GOV = {
  'DE-SH': cutAt(null, 0.46, 0.25, 11.6, 54.3, {draw: govDraw('Daniel Günther', 'Ministerpräsident', ['CDU', 'Grüne']), px: 1500, lean: -0.32, yaw: -0.08}),
  'DE-SL': cutAt(null, 0.46, 0.25, 5.95, 48.95, {draw: govDraw('Anke Rehlinger', 'Ministerpräsidentin', ['SPD'], 'regiert allein'), px: 1500, lean: -0.32, yaw: 0.1}),
  'DE-NW': cutAt(null, 0.46, 0.25, 5.4, 52.0, {draw: govDraw('Hendrik Wüst', 'Ministerpräsident', ['CDU', 'Grüne']), px: 1500, lean: -0.32, yaw: 0.06}),
  'DE-HB': cutAt(null, 0.5, 0.25, 7.2, 54.6, {draw: govDraw('Andreas Bovenschulte', 'Bürgermeister', ['SPD', 'Grüne', 'Linke']), px: 1500, lean: -0.32, yaw: 0.04}),
  'DE-NI': cutAt(null, 0.46, 0.25, 12.1, 53.25, {draw: govDraw('Olaf Lies', 'Ministerpräsident', ['SPD', 'Grüne']), px: 1500, lean: -0.32, yaw: -0.08})};
// wann klappt was hoch (Stimm-Zeit)
pop(LM.leuchtturm, TM.sh - 0.15); pop(LM.holstentor, TM.sh + 0.1); pop(WPG['DE-SH'], TM.sh + 0.35); pop(GOV['DE-SH'], TM.guenther - 0.2);
pop(WPG['DE-SL'], TM.saarland - 0.15); pop(GOV['DE-SL'], TM.rehlinger - 0.2);
pop(LM.dom, TM.nrw - 0.2); pop(WPG['DE-NW'], TM.nrw + 0.1); pop(GOV['DE-NW'], TM.nrw + 0.45);
pop(LM.musikanten, TM.bremen - 0.15); pop(GOV['DE-HB'], TM.bremen + 0.3);
pop(LM.muehle, TM.nds - 0.2); pop(WPG['DE-NI'], TM.nds + 0.1); pop(GOV['DE-NI'], TM.lies - 0.2);
// feste Kulisse: Fernsehturm, Alpen
cutAt('turm', 0.11, 0.5, 13.4, 52.52); cutAt('alpen2', 1.5, 0.24, 11.4, 47.62, {px: 400}); cutAt('alpen', 1.4, 0.2, 11.6, 47.5, {px: 400});

// ------------------------------------------------------------------ Balken aus Papier: flache Grundkarte, Säulen wachsen, Zahlen und Namen als Schildchen zur Kamera
const BB = [];   // Schildchen, die zur Kamera zeigen
const label = (par, txt, font, w, h, pos, col = '#1b1b22') => {const t = tex(Math.round(w * 2000), Math.round(h * 2000), (g, cw, ch) => {const [wt, sz, ...fam] = font.split(' '); let s = parseInt(sz), f = font;
    for (;;) {f = `${wt} ${s}px ${fam.join(' ')}`; g.font = f; if (g.measureText(txt()).width <= cw * 0.94 || s < 10) break; s -= 2;} T2(g, txt(), cw / 2, ch / 2 + 2, f, col);});
  const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({map: t, transparent: true, toneMapped: false, depthWrite: false})); p.position.copy(pos); p.renderOrder = 10; par.add(p); BB.push(p); p.userData.t = t; return p;};
function chart(lo, la, cw, cd, items, o = {}) {const q = place(lo, la), G = grp(q.par, q.x, q.y, q.z);
  G.userData.base = add(G, new THREE.BoxGeometry(cw, 0.008, cd), paper('#fbf8f1', 77), 0, 0.004, 0);
  const n = items.length, bw = o.bw || 0.1, gap = o.gap || 0.035, x0 = -(n * bw + (n - 1) * gap) / 2 + bw / 2, zb = -cd / 2 + bw / 2 + 0.04;
  const bars = items.map((it, i) => {const x = x0 + i * (bw + gap), col = grp(G, x, 0.008, zb), segs = [];
    let y = 0; for (const [val, c] of it.parts) {const hh = val * o.k, m = add(col, new THREE.BoxGeometry(bw, hh, bw).translate(0, hh / 2, 0), paper(c, 80 + i), 0, y, 0); m.scale.y = 0.001; segs.push({m, y, hh}); y += hh;}
    const num = {v: 0}, nl = label(G, () => it.fmt(num.v), '800 112px "Inter Tight"', o.lw || 0.2, 0.075, V3(x, 0.05, zb)), nm = label(G, () => it.name, `600 ${it.name.length > 6 ? 64 : 80}px Poppins`, 0.24, 0.06, V3(x, 0.045, cd / 2 - 0.06), '#3a3a44');
    nl.visible = nm.visible = false; return {it, col, segs, total: y, num, nl, nm};});
  return {G, bars};}
// u: 0..1 je Säule (Segmente wachsen nacheinander), Zahl zählt mit
function setChart(C, us) {C.bars.forEach((b, i) => {const u = us[i]; let grown = 0;
  b.segs.forEach((s, k) => {const a = b.segs.length > 1 ? seg(u, k / b.segs.length, (k + 1) / b.segs.length) : u, e = smr(a); s.m.scale.y = Math.max(0.001, e); s.m.position.y = grown; s.m.visible = e > 0.002; grown += s.hh * e;});
  const vis = u > 0.002; b.nl.visible = b.nm.visible = vis; b.nl.material.opacity = b.nm.material.opacity = sm(seg(u, 0, 0.25));
  b.nl.position.y = 0.008 + grown + 0.055; const val = b.it.value * smr(u); if (Math.abs(val - b.num.v) > 1e-6 || !b.drawn) {b.num.v = val; redraw(b.nl.userData.t); b.drawn = true;}});}
const MIO = v => (Math.round(v * 10) / 10).toFixed(1).replace('.', ',') + ' Mio.', PCT = v => Math.round(v) + ' %';
// NRW: 13,0 Mio. Wahlberechtigte gegen 9,6 Mio. in den vier anderen Ländern (Belgien, links vor NRW); danach die Umfrage auf derselben Karte
const CMP = chart(5.15, 50.78, 0.56, 0.4, [{name: 'NRW', value: 13.0, fmt: MIO, parts: [[13.0, VC['DE-NW']]]},
  {name: '4 andere', value: 9.6, fmt: MIO, parts: [[6.06, VC['DE-NI']], [2.31, VC['DE-SH']], [0.75, VC['DE-SL']], [0.47, VC['DE-HB']]]}], {k: 0.036, bw: 0.15, gap: 0.08, lw: 0.3});
const PNW = chart(5.15, 50.78, 0.56, 0.4, [['CDU', 30], ['AfD', 18], ['Grüne', 17], ['SPD', 16]].map(([p, v]) => ({name: p, value: v, fmt: PCT, parts: [[v, PC[p]]]})), {k: 0.014, bw: 0.095, gap: 0.035, lw: 0.13});
PNW.G.children[0].visible = false;   // dieselbe Grundkarte wie CMP
// Niedersachsen: Umfrage in Sachsen-Anhalt, rechts neben Niedersachsen
const PNI = chart(11.85, 52.33, 0.46, 0.4, [['SPD', 27], ['CDU', 21], ['AfD', 21]].map(([p, v]) => ({name: p, value: v, fmt: PCT, parts: [[v, PC[p]]]})), {k: 0.014, bw: 0.1, gap: 0.045, lw: 0.14});

// ------------------------------------------------------------------ Bundesrat: Halbkreis aus 69 Papierscheiben auf einem Bogen Papier in der Ostsee
const HX = 1.0, HZ = -2.36, HR = 0.98, HEMIG = grp(S);   // HEMIG: der Papierbogen, er rollt sich bei „Warum“ von der Mitte der geraden Kante aus
{const t = tex(1400, 720, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); T2(g, 'BUNDESRAT', w / 2, h - 150, '800 66px "Inter Tight"', '#2a2a32'); T2(g, '69 Stimmen', w / 2, h - 80, '500 46px Poppins', '#6b6b75');});
  const geo = new THREE.CircleGeometry(HR, 64, 0, PI); const uv = geo.attributes.uv, pos = geo.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) / HR + 1) / 2, pos.getY(i) / HR * (700 / 720) + 20 / 720);
  geo.rotateX(-PI / 2); const sh = add(HEMIG, geo, std(0xffffff, {map: t, roughness: 0.92}), HX, 0.03, HZ); sh.castShadow = false;
  const edge = add(HEMIG, new THREE.CylinderGeometry(HR, HR, 0.008, 64, 1, true, PI / 2, PI).translate(0, -0.004, 0), std(0xf3ecdf, {roughness: 0.9, side: THREE.DoubleSide}), HX, 0.03, HZ); edge.castShadow = false;
  add(HEMIG, new THREE.BoxGeometry(2 * HR, 0.008, 0.004), std(0xf3ecdf, {roughness: 0.9}), HX, 0.026, HZ + 0.002).castShadow = false;
  HEMIG.children.forEach(c => c.position.sub(V3(HX, 0, HZ))); HEMIG.position.set(HX, 0, HZ);}
const SEATS = [];
{const ROWS = [[0.52, 13], [0.64, 16], [0.76, 19], [0.88, 21]], all = [];
  for (const [r, n] of ROWS) for (let i = 0; i < n; i++) {const th = PI - i / (n - 1) * PI; all.push({r, th});}
  all.sort((a, b) => b.th - a.th || a.r - b.r);
  const colOrder = [['DE-SH', 4], ['DE-HB', 3], ['DE-NI', 6], ['DE-NW', 6], ['DE-SL', 3]], cols = []; for (const [iso, n] of colOrder) for (let k = 0; k < n; k++) cols.push(VC[iso]);
  const cream = std(0xd8cfbf, {roughness: 0.9}), side = std(0xc4baa8, {roughness: 0.9});
  all.forEach((s, i) => {const c = cols[i] || null, m = add(S, new THREE.CylinderGeometry(0.045, 0.045, 0.012, 28), [side, cream, c ? std(c, {roughness: 0.85}) : cream], HX + s.r * Math.cos(s.th), 0.036, HZ - s.r * Math.sin(s.th));
    m.scale.setScalar(0.001); m.visible = false; SEATS.push({m, i, colored: !!c, k: c ? i : -1});});}

// ------------------------------------------------------------------ Papierbäume in den großen Waldgebieten (nicht unter Karten, Diagrammen und Etiketten)
{const KEEP = [[5.15, 50.78, 0.34, 0.26], [11.85, 52.33, 0.3, 0.26], [12.1, 53.25, 0.3, 0.16], [8.0, 48.8, 0.36, 0.2], [6.88, 51.05, 0.36, 0.2]].map(([lo, la, a, b]) => {const [x, z] = at(lo, la); return [x, z, a, b];});
  const r = rng(33), gauss = () => (r() + r() + r() - 1.5) / 1.5;
  for (const [lo, la, slo, sla, cnt] of [[8.15, 48.3, 0.3, 0.45, 12], [13.2, 49.0, 0.4, 0.3, 10], [10.75, 50.65, 0.35, 0.2, 9], [13.0, 50.6, 0.45, 0.15, 7], [7.85, 49.3, 0.2, 0.2, 6], [9.4, 50.0, 0.25, 0.2, 6],
    [12.8, 53.3, 0.6, 0.3, 9], [13.9, 52.0, 0.5, 0.35, 9], [11.6, 49.6, 0.35, 0.25, 6], [14.3, 51.3, 0.3, 0.2, 5], [11.0, 51.75, 0.2, 0.12, 5], [9.4, 48.4, 0.5, 0.2, 7]])
    for (let k = 0; k < cnt; k++) {const lo2 = lo + gauss() * slo, la2 = la + gauss() * sla, [x, z] = at(lo2, la2), s = stateAt(x, z); if (!s || s.vote || ['DE-BE', 'DE-HH'].includes(s.iso)) continue;
      if (KEEP.some(([kx, kz, a, b]) => Math.abs(x - kx) < a && Math.abs(z - kz) < b)) continue;
      const sc = 0.8 + r() * 0.5; cutAt(r() < 0.5 ? 'baum' : 'tanne', 0.055 * sc, 0.085 * sc, lo2, la2, {px: 500, noBase: true});}}

// ------------------------------------------------------------------ ein Papierschiff fährt in der Nordsee seine Runde
const SHIP = grp(S, 0, 0, 0);
{const hull = new THREE.Shape(); hull.moveTo(-0.075, -0.022); hull.lineTo(0.05, -0.022); hull.quadraticCurveTo(0.09, 0, 0.05, 0.022); hull.lineTo(-0.075, 0.022); hull.closePath();
  const g = new THREE.ExtrudeGeometry(hull, {depth: 0.018, bevelEnabled: false}); g.rotateX(-PI / 2); add(SHIP, g, paper('#fbf8f1', 91), 0, 0.002, 0);
  add(SHIP, new THREE.BoxGeometry(0.04, 0.02, 0.03), paper('#c64b52', 92), -0.035, 0.03, 0); add(SHIP, new THREE.BoxGeometry(0.03, 0.016, 0.026), paper('#3f7fb6', 93), 0.005, 0.028, 0);}
const shipAt = v => {const a = 0.11 * v + 1.0, x = -1.92 + 0.22 * Math.cos(a), z = -2.56 + 0.1 * Math.sin(a); return [x, z, a];};

// ------------------------------------------------------------------ Kamera: wenige lange, ruhige Fahrten zwischen Standbildern
const P0 = fitCam(3, 58, {x0: 30, x1: 1050, y0: 450, y1: 1700});
const HEMI = []; for (let i = 0; i <= 24; i++) HEMI.push(V3(HX + HR * Math.cos(PI * i / 24), 0.03, HZ - HR * Math.sin(PI * i / 24)));
const PBR = fitCam(3, 56, {x0: 40, x1: 1040, y0: 560, y1: 1690, pts: [...GER_PTS, ...HEMI]});
const pose = (x, z, az, el, d) => ({t: V3(x, 0, z), az, el, d});
const P = (p, o = {}) => ({t: p.t.clone().add(o.dt || V3(0, 0, 0)), az: p.az + (o.daz || 0), el: p.el + (o.del || 0), d: p.d * (o.k || 1)});
const PSH = pose(-0.05, -2.06, 0, 54, 5.6), PSL = pose(-1.42, 1.28, 2, 50, 5.0), PNWc = pose(-1.6, -0.22, -2, 50, 6.0), PHB = pose(-1.12, -1.8, 0, 54, 5.3), PNIc = pose(-0.4, -1.0, 2, 52, 5.6), PNId = pose(0.3, -1.02, -2, 52, 5.6);
const KEYS = [[-VO, P(P0, {k: 1.05, del: -12})], [3.3, P0],   // Einstieg flacher, damit man sieht, wie die Länder wachsen; die Kamera steigt dabei langsam auf [TM.anfang - 0.3, P(P0, {k: 0.97})],
  [TM.sh - 0.05, PSH], [TM.selben - 0.1, P(PSH, {k: 0.95, daz: 3})],
  [TM.saarland - 0.05, PSL], [TM.woche - 0.3, P(PSL, {k: 0.95, daz: -3})],
  [TM.f25 + 0.9, PNWc], [TM.mai - 0.3, P(PNWc, {daz: 5, k: 0.97})],
  [TM.bremen - 0.05, PHB], [TM.herbst - 0.15, P(PHB, {k: 0.96, daz: 2})],
  [TM.nds + 0.55, PNIc], [TM.lies - 0.75, P(PNIc, {k: 0.98})], [TM.lies + 0.45, PNId], [TM.warum - 0.35, P(PNId, {k: 0.97, daz: -2})],
  [TM.diese + 0.05, PBR], [END_V, P(PBR, {k: 0.965})]];
const camPose = v => {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const [a, A] = KEYS[i], [b, B] = KEYS[i + 1], u = smr(seg(v, a, b));
  const dist = A.t.distanceTo(B.t), arc = Math.min(0.32, 0.075 * dist) * Math.sin(PI * u);   // weite Fahrten heben die Kamera in einem flachen Bogen
  return {t: A.t.clone().lerp(B.t, u), az: A.az + (B.az - A.az) * u, el: A.el + (B.el - A.el) * u + 6 * arc, d: (A.d + (B.d - A.d) * u) * (1 + arc)};};
function placeCam(p) {const A = p.az * PI / 180, E = p.el * PI / 180; cam.position.copy(p.t).add(V3(Math.cos(E) * Math.sin(A), Math.sin(E), Math.cos(E) * Math.cos(A)).multiplyScalar(p.d)); cam.lookAt(p.t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ Einblendungen (heller Look)
const $ = id => document.getElementById(id);
document.body.classList.add('light');
$('shade').style.background = 'linear-gradient(to bottom,rgba(250,246,238,.94) 0,rgba(250,246,238,.84) 330px,rgba(250,246,238,.42) 480px,rgba(250,246,238,0) 600px),linear-gradient(to top,rgba(250,246,238,.82) 0,rgba(250,246,238,.6) 330px,rgba(250,246,238,0) 560px)';   // oben etwas deckender, damit Titel und Zahlen vor der Karte gut lesbar bleiben
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src');
const TITLES = [[-1, TM.drittel - 0.25, 'Superwahljahr 2027<small>Fünf Länder wählen neu</small>'],
  [TM.umfragen - 0.25, TM.mai - 0.25, 'Umfrage NRW<small>CDU vorn, AfD auf Platz zwei</small>'],
  [TM.lies - 0.3, TM.warum - 0.3, 'Umfrage Niedersachsen<small>SPD vorn, CDU und AfD gleichauf</small>'],
  [TM.warum - 0.3, TM.z22 - 0.3, 'Der Bundesrat<small>Hier wirken alle 16 Länder an Gesetzen mit</small>'],
  [TM.welche - 0.2, OUT0 + 0.3, 'Welche Wahl wird am spannendsten?<small>Schreib es in die Kommentare</small>']];
const NUMS = [[TM.drittel - 0.25, TM.anfang - 0.1, '37 %', 'der Menschen in Deutschland<br>leben in diesen fünf Ländern'],
  [TM.anfang - 0.1, TM.selben - 0.2, '18. April', 'wählt Schleswig-Holstein'],
  [TM.selben - 0.2, TM.woche - 0.2, '18. April', 'wählt auch das Saarland'],
  [TM.woche - 0.2, TM.dreizehn - 0.25, '25. April', 'wählt Nordrhein-Westfalen'],
  [TM.dreizehn - 0.25, TM.umfragen - 0.25, '13 Mio.', 'Wahlberechtigte in NRW,<br>in den vier anderen Ländern 9,6 Mio.'],
  [TM.mai - 0.25, TM.herbst - 0.2, '30. Mai', 'wählt Bremen, das kleinste Land'],
  [TM.herbst - 0.2, TM.lies - 0.3, 'Herbst', 'wählt Niedersachsen,<br>der genaue Termin steht noch aus'],
  [TM.z22 - 0.3, TM.gesetze - 0.2, '22 von 69', 'Stimmen im Bundesrat<br>haben diese fünf Länder'],
  [TM.gesetze - 0.2, TM.welche - 0.2, '35', 'Stimmen braucht eine Mehrheit<br>im Bundesrat']];
const SRCS = [[-1, TM.anfang - 0.1, 'Quellen: Bundeswahlleiterin, Destatis · Stand 18.12.2026 · Modell vereinfacht'],
  [TM.anfang - 0.1, TM.dreizehn - 0.25, 'Quellen: Landesregierungen, Landeswahlleiter · Stand 18.12.2026 · Modell vereinfacht'],
  [TM.dreizehn - 0.25, TM.umfragen - 0.25, 'Quelle: Landeswahlleiter (Wahlberechtigte der letzten Landtagswahlen) · Modell vereinfacht'],
  [TM.umfragen - 0.25, TM.mai - 0.25, 'Quelle: Infratest dimap für den WDR, 9. bis 12.11.2026 · Modell vereinfacht'],
  [TM.mai - 0.25, TM.lies - 0.3, 'Quellen: Landesregierungen, Landeswahlleiter · Stand 18.12.2026 · Modell vereinfacht'],
  [TM.lies - 0.3, TM.warum - 0.3, 'Quelle: Infratest dimap für den NDR, 12. bis 17.11.2026 · Modell vereinfacht'],
  [TM.warum - 0.3, OUT0, 'Quelle: Bundesrat (Stimmenverteilung, Art. 51 und 52 GG) · Modell vereinfacht']];
const SUBS = (() => {if (!WORDS) return []; const groups = [['2027 wählen fünf Bundesländer neu,', 5], 'und in ihnen lebt mehr als ein Drittel', 'aller Menschen in Deutschland.',
  ['Den Anfang macht am 18. April', 6], 'Schleswig-Holstein, wo Daniel Günther', 'mit CDU und Grünen regiert.', 'Am selben Tag wählt', 'ganz im Südwesten das Saarland,', 'dort regiert Anke Rehlinger', 'mit der SPD allein.',
  ['Nur eine Woche später, am 25. April,', 7], 'folgt das größte Land:', 'Nordrhein-Westfalen.', ['Dort dürfen rund 13 Millionen Menschen wählen,', 7], 'mehr als in den anderen vier Ländern zusammen.',
  'In den Umfragen liegt die CDU', 'von Hendrik Wüst vorn,', 'auf Platz zwei steht inzwischen die AfD.', ['Am 30. Mai wählt Bremen,', 5], 'das kleinste Land.', 'Und im Herbst ist Niedersachsen dran.',
  'Dort liegt Olaf Lies mit der SPD vorn,', 'CDU und AfD sind gleichauf.', 'Warum das ganz Deutschland angeht?', 'Diese fünf Länder haben zusammen', ['22 der 69 Stimmen im Bundesrat,', 6],
  'und viele Gesetze brauchen dort eine Mehrheit.', 'Welche dieser fünf Wahlen', 'findest du am spannendsten?', 'Schreib es in die Kommentare.'];
  const W_ = WORDS.filter(w => !/^\[|\]$/.test(w.text)); let i = 0;
  const out = groups.map(g => {const txt = Array.isArray(g) ? g[0] : g, n = Array.isArray(g) ? g[1] : g.split(' ').length, a = W_[i].start, b = W_[Math.min(W_.length, i + n) - 1].end; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); return out;})();
window.SUBS = SUBS;
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';

// ------------------------------------------------------------------ Outro (2D): das Bild wird dunkler, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
const back = u => backS(u, 1.9);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
const ORDER = ['DE-SL', 'DE-NW', 'DE-HB', 'DE-NI', 'DE-SH'];   // Reihenfolge, in der sich die Länder heben (wie der Faden, von Süden nach Norden)
const RISE0 = -0.08, RISE_DT = 0.26, RISE_D = 0.85;
const zs = WAVE.map(w => w.z), ZMIN = Math.min(...zs), ZMAX = Math.max(...zs);
function setT(v) {
  placeCam(Q.has('cam') ? (([x, z, az, el, d]) => pose(x, z, az, el, d))(Q.get('cam').split(',').map(Number)) : camPose(v)); for (const b of BB) b.quaternion.copy(cam.quaternion);
  // Einstieg: die fünf Wahlländer heben sich nacheinander, dann Zahnstocher, Etiketten und der rote Faden
  ORDER.forEach((iso, i) => {const e = backS(seg(v, RISE0 + i * RISE_DT, RISE0 + i * RISE_DT + RISE_D), 1.1), s = LOWH / TOPH + (1 - LOWH / TOPH) * e; STACK[iso].scale.y = s; TOPG[iso].position.y = TOPH * s;});
  PINS.forEach((P, i) => {const t0 = RISE0 + 4 * RISE_DT + RISE_D - 0.1 + i * 0.08; P.scale.y = Math.max(0.001, eo(seg(v, t0, t0 + 0.3)));});
  TAGS.forEach(({G}, k) => {const i = ORDER.indexOf(VOTED[k].iso), t0 = RISE0 + i * RISE_DT + RISE_D - 0.05, e = backS(seg(v, t0, t0 + 0.45), 1.3); G.scale.setScalar(Math.max(0.001, e));});
  {const t0 = RISE0 + 4 * RISE_DT + RISE_D + 0.35, u = eio(seg(v, t0, t0 + 1.6)); THREAD.geometry.setDrawRange(0, 60 * Math.floor(400 * u)); THREAD.visible = u > 0;}
  {const e = smr(seg(v, TM.warum - 0.2, TM.warum + 0.6)); HEMIG.visible = e > 0.001; HEMIG.scale.set(Math.max(0.001, e), 1, Math.max(0.001, e));}
  for (const [C, t0] of [[CMP, TM.dreizehn - 0.45], [PNI, TM.spd - 0.5]]) {const e = backS(seg(v, t0, t0 + 0.4), 1.0), b = C.G.userData.base; b.visible = e > 0.001; b.scale.set(Math.max(0.001, e), 1, Math.max(0.001, e));}
  // Pop-ups, Mühlenflügel, Schiff
  for (const p of POPS) setPop(p, v);
  LM.blades.rotation.z = -0.9 * Math.max(0, v - TM.nds);
  {const [x, z, a] = shipAt(v); SHIP.position.set(x, 0, z); SHIP.rotation.y = -(a + PI / 2) + PI;}
  // NRW: Vergleich der Wahlberechtigten, danach die Umfrage (der Vergleich sinkt vorher ganz in die Karte zurück)
  {const down = 1 - seg(v, TM.umfragen - 0.55, TM.umfragen - 0.05);
    setChart(CMP, [seg(v, TM.dreizehn - 0.1, TM.dreizehn + 0.9) * down, seg(v, TM.anderen - 0.1, TM.anderen + 1.6) * down]);
    CMP.bars.forEach(b => {if (down < 1) {b.nl.material.opacity *= down; b.nm.material.opacity *= down;}});
    setChart(PNW, [seg(v, TM.umfragen, TM.umfragen + 0.8), seg(v, TM.platz - 0.1, TM.platz + 0.7), seg(v, TM.platz + 0.35, TM.platz + 1.05), seg(v, TM.platz + 0.6, TM.platz + 1.3)]);}
  setChart(PNI, [seg(v, TM.spd - 0.15, TM.spd + 0.75), seg(v, TM.cduafd - 0.1, TM.cduafd + 0.8), seg(v, TM.cduafd - 0.1, TM.cduafd + 0.8)]);
  // „ganz Deutschland“: eine helle Welle läuft von Süden nach Norden über alle 16 Länder
  for (const w of WAVE) {const t0 = TM.warum + 0.1 + (ZMAX - w.z) / (ZMAX - ZMIN) * 1.1; w.m.emissiveIntensity = 0.42 * bump(v, t0, 0.7);}
  // Bundesrat: die 69 Scheiben legen sich von links nach rechts in den Halbkreis, 22 drehen sich auf die Farbe ihres Landes
  for (const s of SEATS) {const t0 = TM.diese + 0.05 + s.i * 0.012, e = backS(seg(v, t0, t0 + 0.4), 1.2); s.m.visible = e > 0.001; s.m.scale.setScalar(Math.max(0.001, e));
    if (s.colored) {const f0 = TM.z22 - 0.15 + s.k * 0.035, u = smr(seg(v, f0, f0 + 0.5)); s.m.rotation.x = PI * u; s.m.position.y = 0.036 + 0.06 * Math.sin(PI * u);}}
  // Frage: die fünf Wappen (in Bremen die Stadtmusikanten) hüpfen nacheinander kurz hoch
  [WPG['DE-SH'], WPG['DE-SL'], WPG['DE-NW'], LM.musikanten, WPG['DE-NI']].forEach((G, i) => {if (G) G.position.y = G.userData.y0 + 0.05 * bump(v, TM.welche + 0.05 + i * 0.16, 0.45);});
  // Einblendungen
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

// ------------------------------------------------------------------ Render-Vertrag
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.TM = TM; window.setT = setT; window.DBG = {renderer, scene, cam, THREE, camPose, KEYS};
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
window.CHECK = () => ({TOTAL: window.TOTAL, words: !!WORDS, OUT0: +OUT0.toFixed(2), END_V: +END_V.toFixed(2), subs: SUBS.length});
setT(Q.has('t') ? +Q.get('t') : 0); renderer.render(scene, cam); window.ready = true;
