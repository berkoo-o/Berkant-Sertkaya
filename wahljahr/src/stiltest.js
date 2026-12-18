// „Superwahljahr 2027: Fünf Länder wählen neu“: drei Stiltests als Standbilder (18.12.2026).
// Alle drei zeigen dieselbe Karte über das ganze Bild: 16 Länder (Natural Earth 10m, gemeinfrei), die Nachbarländer flach drumherum,
// die fünf Wahlländer (SH, SL, NW, HB, NI) gehoben. Karte vorbereitet in wahljahr/karte.json (Formkoordinaten, mit feinen Fugen).
// s=1 „Wahlabend“: dunkles Studio, gläserne Länder mit leuchtenden Kanten, die Wahlländer heben sich hell ab, NRW in Rot.
// s=2 „Stimmzettel“: Karte aus Papierschichten auf Karton, Fähnchen mit den Terminen, roter Wollfaden, ein Stimmzettel mit rotem Kreuz.
// s=3 „Architekturmodell“: farbiges Modell auf Holztisch, die Wahlländer als bunte Sockel mit kleinen Landtagsgebäuden, Bäume, Städte, roter Faden mit Stecknadeln.
// Zweite Runde (18.12.2026, „Weitere Test“): s=4 „Pinnwand“ (gedruckte Karte auf Kork, Polaroids, Stecknadeln, roter Faden), s=5 „Bauklötze“ (Voxel-Karte, Türme = Wahlberechtigte),
// s=6 „Brettspiel“ (Spielbrett mit Spielweg aus rot umrandeten Feldern, Spielfiguren, Würfel, Ereigniskarten).
import * as THREE from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';

const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const Q = new URLSearchParams(location.search), STYLE = +(Q.get('s') || 1);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 60px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'].map(f => document.fonts.load(f)));
const MAP = await (await fetch('./wahljahr/karte.json')).json();
const WAPPEN = {};   // Landeswappen (Wikimedia Commons) in wahljahr/wappen/<ISO>.svg, nur für s=7
if (STYLE === 7) await Promise.all(['DE-SH', 'DE-SL', 'DE-NW', 'DE-HB', 'DE-NI'].map(async iso => {for (const ext of ['png', 'svg']) {try {const im = new Image(); im.src = `./wahljahr/wappen/${iso}.${ext}`; await im.decode(); WAPPEN[iso] = im; break;} catch (e) {}}}));
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const cam = new THREE.PerspectiveCamera(28, W / H, 0.05, 300);
let BLOOM = null;
const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; par.add(o); return o;};
const grp = (par, x = 0, y = 0, z = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); par.add(g); return g;};
const rbox = (w, h, d, r = 0.02) => new RoundedBoxGeometry(w, h, d, 3, Math.max(0.0005, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001)));
const std = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.6, metalness: 0, ...o});
const T2 = (g, s, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(s, x, y);};
const grad = (stops) => tex(16, 1024, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); stops.forEach(([o, c]) => gr.addColorStop(o, c)); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
const $ = id => document.getElementById(id);
function overlay({title, small, num, numSmall, sub, src, light}) {
  if (title) $('title').innerHTML = title + (small ? `<small>${small}</small>` : ''); else $('title').style.display = 'none';
  if (num) $('num').innerHTML = num + `<small>${numSmall}</small>`; else $('num').style.display = 'none';
  $('sub').textContent = sub; $('src').textContent = src;
  if (light) document.body.classList.add('light');}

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
  cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld();}
const neighbours = (par, h, matFn, y0 = 0) => MAP.neighbors.forEach((c, i) => slab(par, shapes(c.polys), h, matFn(i, c.name), y0, Math.min(0.004, h * 0.3)));
// roter Faden als Röhre durch Punkte, zwischen zwei Punkten leicht durchhängend
function thread(par, heads, sag, r = 0.007) {const P = []; heads.forEach((p, i) => {P.push(p); if (i < heads.length - 1) {const q = heads[i + 1]; P.push(p.clone().lerp(q, 0.5).setY(Math.min(p.y, q.y) - sag));}});
  return add(par, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, false, 'centripetal'), 400, r, 10, false), std(RED, {roughness: 0.55}));}
// Schild als Textur: Datum groß, Land klein
const chip = (v, o = {}) => tex(512, 220, (g, w, h) => {g.fillStyle = o.bg || '#ffffff'; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, o.r ?? 36); g.fill();
  if (o.edge) {g.strokeStyle = o.edge; g.lineWidth = 5; g.stroke();}
  T2(g, v.date, w / 2, h * 0.39, `800 84px "Inter Tight"`, o.ink || '#16161c'); T2(g, v.name, w / 2, h * 0.77, `600 ${v.name.length > 14 ? 40 : 46}px Poppins`, o.ink2 || o.ink || '#16161c');});
function billboard(par, t, w, h, pos) {const p = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({map: t, transparent: true, toneMapped: false}));
  p.position.copy(pos); p.quaternion.copy(cam.quaternion); p.renderOrder = 10; par.add(p); return p;}

// ================================================================== s=1 Wahlabend
function wahlabend() {
  fitCam(-6, 55, {x0: 30, x1: 1050, y0: 520, y1: 1720, xOnly: true});   // zuerst die Kamera, damit die Schilder zur Kamera zeigen
  BLOOM = [0.22, 0.45, 0.93]; scene.environmentIntensity = 0.55;
  scene.background = grad([[0, '#04060d'], [0.3, '#0a1330'], [0.65, '#0c173a'], [1, '#03050b']]);
  scene.add(new THREE.HemisphereLight(0x6c86c8, 0x05060a, 0.5));
  const key = new THREE.DirectionalLight(0xc8d8ff, 1.0); key.position.set(-4, 9, 5); key.castShadow = true; key.shadow.mapSize.set(4096, 4096);
  Object.assign(key.shadow.camera, {left: -5, right: 5, top: 6, bottom: -6, near: 1, far: 30}); key.shadow.bias = -0.0004; scene.add(key);
  const warm = new THREE.DirectionalLight(0xffd7a8, 0.55); warm.position.set(5, 4, 3); scene.add(warm);
  const S = grp(scene);
  const grid = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#060a17'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(90,125,210,0.14)'; g.lineWidth = 2;
    for (let i = 0; i <= 16; i++) {g.beginPath(); g.moveTo(i * 64, 0); g.lineTo(i * 64, h); g.stroke(); g.beginPath(); g.moveTo(0, i * 64); g.lineTo(w, i * 64); g.stroke();}});
  grid.wrapS = grid.wrapT = THREE.RepeatWrapping; grid.repeat.set(10, 10);
  add(S, new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), std(0xffffff, {map: grid, roughness: 0.3, metalness: 0.5}), 0, -0.002, 0);
  neighbours(S, 0.03, () => std(0x141d38, {roughness: 0.5, metalness: 0.25}));
  for (const c of MAP.neighbors) edges(S, c.polys, 0.031, new THREE.LineBasicMaterial({color: 0x3b5590, transparent: true, opacity: 0.55}));
  const glass = std(0x22304f, {roughness: 0.28, metalness: 0.35}), edgeM = new THREE.LineBasicMaterial({color: 0x7fa6ff, transparent: true, opacity: 0.85});
  const lit = [std(0xc8d2e6, {roughness: 0.32, emissive: 0x9fb6e8, emissiveIntensity: 0.05}), std(0xe0ad5a, {roughness: 0.4, emissive: 0xffb347, emissiveIntensity: 0.06})];
  const redM = [std(RED, {roughness: 0.32, emissive: RED, emissiveIntensity: 0.12}), std(0x9e101b, {roughness: 0.45})];
  const TOP = {};
  for (const s of STATES) {
    if (!s.vote) {slab(S, s.shp, 0.09, glass); edges(S, s.polys, 0.091, edgeM); continue;}
    const h = s.iso === 'DE-NW' ? 0.46 : 0.3; TOP[s.iso] = h;
    slab(S, s.shp, h, s.iso === 'DE-NW' ? redM : lit, 0, 0.007); edges(S, s.polys, h + 0.001, new THREE.LineBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.9}));}
  // Lichtpunkte für die Landeshauptstädte und Großstädte auf den dunklen Ländern
  for (const [lo, la] of [[13.4, 52.52], [10.0, 53.55], [11.58, 48.14], [8.68, 50.11], [9.18, 48.78], [12.37, 51.34], [13.74, 51.05], [11.08, 49.45], [11.03, 50.98], [11.63, 52.13], [11.4, 53.63], [8.24, 50.08], [8.27, 50.0], [13.06, 52.4]]) {
    const [x, z] = at(lo, la), sp = new THREE.Sprite(new THREE.SpriteMaterial({map: tex(64, 64, (g, w, h) => {const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,236,200,1)'); gr.addColorStop(0.25, 'rgba(255,210,150,0.55)'); gr.addColorStop(1, 'rgba(255,200,140,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);}), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending}));
    sp.position.set(x, 0.125, z); sp.scale.setScalar(0.07); S.add(sp);
    add(S, new THREE.CircleGeometry(0.009, 20).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: 0xffe9c4}), x, 0.0915, z).castShadow = false;}
  // Termin-Schilder schweben über den Ländern, dünne Linie nach unten
  for (const s of VOTED) {const [x, z] = at(...s.vote.a), h = TOP[s.iso], up = {'DE-HB': 0.75, 'DE-NI': 0.4, 'DE-SH': 0.32, 'DE-NW': 0.36, 'DE-SL': 0.3}[s.iso];
    const line = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, up, 8), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.7})); line.position.set(x, h + up / 2, z); S.add(line);
    billboard(S, chip(s.vote, {bg: s.iso === 'DE-NW' ? '#E01E2B' : '#0b1124', ink: '#ffffff', edge: s.iso === 'DE-NW' ? null : 'rgba(255,255,255,0.4)'}), 0.58, 0.25, V3(x, h + up + 0.12, z));}
  overlay({title: 'Superwahljahr 2027', small: 'Fünf Länder wählen neu', sub: 'Und in einem davon lebt mehr als jeder fünfte Deutsche.', src: 'Quelle: Bundeswahlleiterin, Landesregierungen · Stand 18.12.2026 · Modell vereinfacht'});}

// ================================================================== s=2 Stimmzettel (Papier)
function papier(DET = false) {   // DET: Fassung mit Landeswappen und Papier-Details (s=7)
  fitCam(3, 58, {x0: 30, x1: 1050, y0: 450, y1: 1700});   // zuerst die Kamera, damit die Schilder zur Kamera zeigen
  scene.environmentIntensity = 0.35;
  scene.background = new THREE.Color(0xefe7d8);
  scene.add(new THREE.HemisphereLight(0xfffaf0, 0xb9ad98, 0.85));
  const key = new THREE.DirectionalLight(0xfff3df, 1.55); key.position.set(-3.5, 9, 3.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 6;
  Object.assign(key.shadow.camera, {left: -6, right: 6, top: 7, bottom: -7, near: 1, far: 30}); key.shadow.bias = -0.0003; scene.add(key);
  const S = grp(scene);
  const fiber = (base, seed) => tex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); const r = rng(seed);
    for (let i = 0; i < 2600; i++) {g.fillStyle = `rgba(${r() < 0.5 ? '255,255,255' : '90,70,40'},${0.03 + r() * 0.05})`; g.fillRect(r() * w, r() * h, 1 + r() * 2, 1 + r() * 2);}
    for (let i = 0; i < 60; i++) {g.strokeStyle = `rgba(120,100,70,${0.04 + r() * 0.05})`; g.lineWidth = 1; g.beginPath(); const x = r() * w, y = r() * h; g.moveTo(x, y); g.quadraticCurveTo(x + r() * 30 - 15, y + r() * 30 - 15, x + r() * 40 - 20, y + r() * 40 - 20); g.stroke();}});
  const paper = (c, seed) => {const t = fiber(c, seed); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return std(0xffffff, {map: t, roughness: 0.92});};
  const sea = fiber('#c9d9d6', 4); sea.wrapS = sea.wrapT = THREE.RepeatWrapping; sea.repeat.set(10, 10);
  add(S, new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), std(0xffffff, {map: sea, roughness: 0.95}), 0, 0, 0);
  const nbM = paper('#ebe4d6', 7); neighbours(S, 0.022, () => nbM);
  const greyM = ['#e8dfcf', '#dfd5c2', '#ece4d4', '#dcd1bd'].map((c, i) => paper(c, 10 + i));
  const VC = {'DE-SH': '#3f7fb6', 'DE-SL': '#7a62b5', 'DE-NW': '#2f9b7c', 'DE-HB': '#e08a3c', 'DE-NI': '#e2b23a'};
  const TOP = {};
  STATES.forEach((s, i) => {
    if (!s.vote) {slab(S, s.shp, 0.045, greyM[i % 4], 0, 0.004); return;}
    const base = new THREE.Color(VC[s.iso]); TOP[s.iso] = 0.2;   // vier gestapelte Papierlagen, die oberste in kräftiger Farbe
    for (let k = 0; k < 4; k++) {const c = base.clone().lerp(new THREE.Color('#f3ecdf'), (3 - k) * 0.22); slab(S, s.shp, 0.046, paper('#' + c.getHexString(), 30 + k), k * 0.05, 0.004);}});
  // Papieretiketten mit dem Termin liegen schräg auf den Ländern (wie aufgeklebt), Zahnstocher halten den roten Wollfaden (Süden nach Norden)
  const TAG = {'DE-SL': [8.0, 48.8, 0.1, 0.045], 'DE-NW': DET ? [7.45, 51.95, -0.05, 0.2] : [6.88, 51.05, -0.06, 0.2], 'DE-HB': [7.2, 54.15, 0.08, 0], 'DE-NI': [10.3, 52.3, -0.06, 0.2], 'DE-SH': [9.55, 54.55, 0.07, 0.2]};   // Länge, Breite, Drehung, Auflagehöhe
  const heads = [];
  for (const s of VOTED) {const [tx, tz] = at(TAG[s.iso][0], TAG[s.iso][1]);
    const WP = DET && WAPPEN[s.iso], TW = WP ? 680 : 560, X0 = WP ? 186 : 56;
    const lab = tex(TW, 240, (g, w, h) => {g.fillStyle = '#fffdf7'; g.fillRect(0, 0, w, h); g.fillStyle = VC[s.iso]; g.fillRect(0, 0, 24, h);
      if (WP) {const k = Math.min(132 / WP.width, 176 / WP.height); g.drawImage(WP, 104 - WP.width * k / 2, h / 2 - WP.height * k / 2, WP.width * k, WP.height * k);}
      T2(g, s.vote.date, X0, h * 0.39, '800 86px "Inter Tight"', '#1b1b22', 'left'); T2(g, s.vote.name, X0 + 2, h * 0.78, `600 ${s.vote.name.length > 14 ? 40 : 46}px Poppins`, '#3a3a44', 'left');});
    const lm = std(0xfffdf7, {roughness: 0.9}), y = TAG[s.iso][3];
    const L = add(S, new THREE.BoxGeometry(0.56 * TW / 560, 0.005, 0.24), [lm, lm, std(0xffffff, {map: lab, roughness: 0.9}), lm, lm, lm], tx, y + 0.003, tz); L.rotation.y = TAG[s.iso][2];
    const [x, z] = at(...(s.iso === 'DE-NW' ? (DET ? [8.3, 51.35] : [8.6, 51.75]) : s.vote.pin)), hp = 0.17; add(S, new THREE.CylinderGeometry(0.007, 0.007, hp, 10), std(0xe8d3a8, {roughness: 0.8}), x, TOP[s.iso] + hp / 2, z);
    heads.push(V3(x, TOP[s.iso] + hp - 0.012, z));}
  thread(S, heads, 0.05, 0.007);
  // Stimmzettel oben rechts in der Ostsee, mit rotem Kreuz
  {const ballot = tex(720, 1000, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); T2(g, 'Stimmzettel', w / 2, 74, '700 60px "Inter Tight"', '#22222a');
      T2(g, 'für die Landtagswahl 2027', w / 2, 134, '500 32px Poppins', '#55555f'); g.fillStyle = '#22222a'; g.fillRect(40, 172, w - 80, 4);
      for (let i = 0; i < 6; i++) {const y = 240 + i * 126; g.strokeStyle = '#c9c2b4'; g.lineWidth = 3; g.strokeRect(40, y - 52, w - 80, 112);
        g.fillStyle = '#d8d1c3'; g.fillRect(80, y - 22, 300 - i * 25, 18); g.fillRect(80, y + 10, 200 - i * 12, 12);
        g.beginPath(); g.arc(w - 120, y + 4, 34, 0, PI * 2); g.lineWidth = 4; g.strokeStyle = '#22222a'; g.stroke();
        if (i === 1) {g.strokeStyle = '#E01E2B'; g.lineWidth = 14; g.lineCap = 'round'; g.beginPath(); g.moveTo(w - 150, y - 26); g.lineTo(w - 90, y + 34); g.moveTo(w - 90, y - 26); g.lineTo(w - 150, y + 34); g.stroke();}}});
    const pm = std(0xf6f1e6, {roughness: 0.9}), b = add(S, new THREE.BoxGeometry(0.72, 0.006, 1.0), [pm, pm, std(0xffffff, {map: ballot, roughness: 0.9}), pm, pm, pm], 1.22, 0.03, -1.95);
    b.rotation.y = -0.22; b.scale.setScalar(0.85);}
  if (DET) paperDetails(S, TOP);
  overlay({num: '5', numSmall: 'Landtagswahlen in einem Jahr', sub: 'Den Anfang machen Schleswig-Holstein und das Saarland am 18. April.', src: 'Quelle: Bundeswahlleiterin, Landesregierungen · Stand 18.12.2026 · Modell vereinfacht', light: true});}

// ---------- Papier-Details für s=7: ausgeschnittene Wahrzeichen mit weißem Papierrand, Bäume, Alpen, Saarschleife ----------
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
  if (!o.noBase) {const bs = add(G, new THREE.BoxGeometry(W2 * 0.5, 0.004, 0.05), std(0xf3ecdf, {roughness: 0.9}), 0, 0.002, 0.02); bs.rotation.x = -(o.lean ?? -0.38);}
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
function paperDetails(S, TOP) {const yOf = (lo, la) => {const [x, z] = at(lo, la), s = stateAt(x, z); return [x, s ? (s.vote ? TOP[s.iso] : 0.045) : 0.0, z];};
  const put = (k, w, h, lo, la, o = {}) => {const [x, y, z] = yOf(lo, la); return paperCut(S, w, h, o.draw || DRAW[k], x, y, z, o);};
  put('dom', 0.3, 0.38, 6.96, 50.94); put('leuchtturm', 0.085, 0.32, 8.62, 54.22); put('holstentor', 0.24, 0.2, 10.69, 53.87); put('muehle', 0.26, 0.34, 7.45, 52.72); put('musikanten', 0.21, 0.26, 8.6, 53.24);
  put('turm', 0.11, 0.5, 13.4, 52.52);
  for (const [iso, lo, la] of [['DE-SH', 9.3, 53.98], ['DE-NI', 9.25, 52.42], ['DE-NW', 7.6, 51.2], ['DE-SL', 6.84, 49.38]]) {const im = WAPPEN[iso]; if (!im) continue;
    const hh = iso === 'DE-HB' ? 0.19 : 0.22; put(null, hh * im.width / im.height, hh, lo, la, {draw: (g, w, h) => g.drawImage(im, 0, 0, w, h), px: 900});}
  put('alpen2', 1.5, 0.24, 11.4, 47.62, {px: 400}); put('alpen', 1.4, 0.2, 11.6, 47.5, {px: 400});
  // Papierbäume in den großen Waldgebieten
  const r = rng(33), gauss = () => (r() + r() + r() - 1.5) / 1.5;
  for (const [lo, la, slo, sla, cnt] of [[8.15, 48.3, 0.3, 0.45, 12], [13.2, 49.0, 0.4, 0.3, 10], [10.75, 50.65, 0.35, 0.2, 9], [13.0, 50.6, 0.45, 0.15, 7], [7.85, 49.3, 0.2, 0.2, 6], [9.4, 50.0, 0.25, 0.2, 6],
    [12.8, 53.3, 0.6, 0.3, 9], [13.9, 52.0, 0.5, 0.35, 9], [11.6, 49.6, 0.35, 0.25, 6], [14.3, 51.3, 0.3, 0.2, 5], [11.0, 51.75, 0.2, 0.12, 5], [9.4, 48.4, 0.5, 0.2, 7]])
    for (let k = 0; k < cnt; k++) {const lo2 = lo + gauss() * slo, la2 = la + gauss() * sla, [x, z] = at(lo2, la2), s = stateAt(x, z); if (!s || s.vote || ['DE-BE', 'DE-HH'].includes(s.iso)) continue;
      if ([[8.0, 48.8], [6.88, 51.05]].some(([a, b]) => {const [tx, tz] = at(a, b); return Math.abs(x - tx) < 0.36 && Math.abs(z - tz) < 0.2;})) continue;
      const sc = 0.8 + r() * 0.5; put(r() < 0.5 ? 'baum' : 'tanne', 0.055 * sc, 0.085 * sc, lo2, la2, {px: 500, noBase: true});}}

// ================================================================== s=3 Architekturmodell (farbig)
function modell() {
  fitCam(-12, 46, {x0: 30, x1: 1050, y0: 430, y1: 1660, xOnly: true});   // zuerst die Kamera, damit die Schilder zur Kamera zeigen
  scene.environmentIntensity = 0.55;
  scene.background = grad([[0, '#cfd8de'], [0.45, '#e6e2d8'], [1, '#bdb5a8']]);
  scene.add(new THREE.HemisphereLight(0xf4f7ff, 0x9c8f7c, 0.75));
  const key = new THREE.DirectionalLight(0xfff1dc, 1.75); key.position.set(-4, 7.5, 4.5); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 4;
  Object.assign(key.shadow.camera, {left: -6, right: 6, top: 7, bottom: -7, near: 1, far: 30}); key.shadow.bias = -0.0003; scene.add(key);
  const fill = new THREE.DirectionalLight(0xcfe0ff, 0.45); fill.position.set(5, 4, -3); scene.add(fill);
  const S = grp(scene);
  const wood = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#d9b98f'; g.fillRect(0, 0, w, h); const r = rng(9);
    for (let i = 0; i < 160; i++) {const y = r() * h; g.strokeStyle = `rgba(${r() < 0.5 ? '150,105,60' : '240,215,175'},${0.12 + r() * 0.18})`; g.lineWidth = 1 + r() * 3; g.beginPath(); g.moveTo(0, y);
      for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + r() * 2); g.stroke();}});
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping; wood.repeat.set(3, 3);
  add(S, new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), std(0xffffff, {map: wood, roughness: 0.7}), 0, -0.05, 0);
  add(S, new THREE.BoxGeometry(12, 0.05, 14), std(0x9cc3d6, {roughness: 0.18, metalness: 0.05}), 0, -0.025, 0);
  neighbours(S, 0.05, (i) => std([0xf3f0e9, 0xece8df, 0xf0ece4][i % 3], {roughness: 0.85}));
  const foam = [0xfbfaf6, 0xf3f1ea, 0xf7f5ef, 0xefede6].map(c => std(c, {roughness: 0.82}));
  const VC = {'DE-SH': 0x4b8fd0, 'DE-SL': 0x8f6fd6, 'DE-NW': 0x2fae8a, 'DE-HB': 0xf08a4b, 'DE-NI': 0xf0bf3c};
  const TOP = {}, H0 = 0.1;
  STATES.forEach((s, i) => {
    if (!s.vote) {slab(S, s.shp, H0, foam[i % 4], 0, 0.006); return;}
    const h = 0.3, c = new THREE.Color(VC[s.iso]); TOP[s.iso] = h;   // Deckfläche heller, Seiten kräftig
    slab(S, s.shp, h, [std(c.clone().lerp(new THREE.Color(0xffffff), 0.45), {roughness: 0.6}), std(c, {roughness: 0.55})], 0, 0.01);});
  // Wälder an ihren echten Orten (Kegel und Kugeln), Alpen am Südrand, Flüsse als blaue Bänder, kleine Städte aus weißen Häuschen
  {const r = rng(21), trunk = std(0x8a6a4a), leaves = [0x6fae6a, 0x5d9f62, 0x88bb72, 0x4f8f5a].map(c => std(c, {roughness: 0.8}));
    const sph = new THREE.IcosahedronGeometry(1, 2), cone = new THREE.ConeGeometry(1, 2.4, 10), cyl = new THREE.CylinderGeometry(0.0035, 0.0045, 0.03, 6);
    const gauss = () => (r() + r() + r() - 1.5) / 1.5;
    const FOREST = [[8.15, 48.3, 0.3, 0.5, 70], [13.2, 49.0, 0.4, 0.3, 60], [10.75, 50.65, 0.35, 0.2, 45], [13.0, 50.6, 0.5, 0.15, 40], [7.85, 49.3, 0.25, 0.25, 35], [9.4, 50.0, 0.25, 0.2, 30],
      [9.4, 48.4, 0.6, 0.2, 40], [11.2, 47.75, 1.3, 0.15, 60], [12.8, 53.3, 0.6, 0.3, 40], [13.9, 52.2, 0.6, 0.4, 50], [11.9, 50.05, 0.2, 0.15, 20], [7.1, 50.0, 0.45, 0.25, 40], [8.3, 50.25, 0.25, 0.12, 20],
      [10.0, 50.45, 0.2, 0.15, 15], [11.6, 49.6, 0.35, 0.25, 30], [14.3, 51.3, 0.3, 0.2, 25], [12.2, 52.9, 0.4, 0.3, 25], [11.0, 51.75, 0.25, 0.15, 15], [9.2, 47.9, 0.3, 0.15, 15]];
    let n = 0; for (const [lo, la, slo, sla, cnt] of FOREST) for (let k = 0; k < cnt; k++) {const [x, z] = at(lo + gauss() * slo, la + gauss() * sla), s = stateAt(x, z);
      if (!s || s.vote || ['DE-BE', 'DE-HH'].includes(s.iso)) continue; const tr = 0.013 + r() * 0.011;
      add(S, cyl, trunk, x, H0 + 0.015, z); if (r() < 0.45) {const b = add(S, sph, leaves[n % 4], x, H0 + 0.03 + tr * 0.8, z); b.scale.setScalar(tr);}
      else {const b = add(S, cone, leaves[(n + 1) % 4], x, H0 + 0.03 + tr * 1.1, z); b.scale.setScalar(tr);} n++;}
    const rock = std(0xb9b4ab, {roughness: 0.9}), snow = std(0xffffff, {roughness: 0.7});
    for (let i = 0; i < 26; i++) {const lo = 9.9 + i * 0.13 + (r() - 0.5) * 0.06, la = 47.47 + r() * 0.12, [x, z] = at(lo, la), s = stateAt(x, z); if (!s || s.iso !== 'DE-BY') continue;
      const hh = 0.05 + r() * 0.05, w = 0.035 + r() * 0.02; add(S, new THREE.ConeGeometry(w, hh, 7), rock, x, H0 + hh / 2, z).rotation.y = r() * 3;
      add(S, new THREE.ConeGeometry(w * 0.38, hh * 0.38, 7), snow, x, H0 + hh * 0.81 + 0.001, z);}
    const RIV = {rhein: [[7.59, 47.58], [7.55, 47.85], [7.8, 48.6], [8.4, 49.05], [8.47, 49.49], [8.27, 50.0], [7.6, 50.36], [7.1, 50.73], [6.96, 50.94], [6.78, 51.22], [6.6, 51.6], [6.12, 51.86]],
      elbe: [[14.25, 50.88], [13.74, 51.05], [13.47, 51.16], [13.0, 51.56], [12.65, 51.87], [12.25, 51.86], [11.63, 52.13], [11.75, 53.0], [10.6, 53.35], [9.99, 53.54], [8.7, 53.87]],
      donau: [[8.5, 47.95], [9.22, 48.09], [10.0, 48.4], [11.42, 48.76], [12.1, 49.01], [13.47, 48.57]], main: [[11.6, 50.1], [10.9, 50.0], [10.2, 50.05], [9.93, 49.79], [9.5, 50.0], [9.15, 49.95], [8.68, 50.11], [8.27, 50.0]],
      weser: [[9.65, 51.42], [9.45, 51.8], [9.2, 52.15], [8.9, 52.6], [8.8, 53.08], [8.57, 53.55]], mosel: [[6.37, 49.47], [6.64, 49.75], [7.0, 49.95], [7.3, 50.1], [7.6, 50.36]]};
    const riverM = std(0x6fa8c8, {roughness: 0.25});
    for (const pts of Object.values(RIV)) {const c = new THREE.CatmullRomCurve3(pts.map(([lo, la]) => {const [x, z] = at(lo, la); return V3(x, 0, z);}), false, 'centripetal').getSpacedPoints(300);
      let run = []; const flush = () => {if (run.length > 3) {const pos = [], idx = []; run.forEach((p, i) => {const a = run[Math.max(0, i - 1)], b = run[Math.min(run.length - 1, i + 1)]; let dx = b.x - a.x, dz = b.z - a.z; const l = Math.hypot(dx, dz) || 1, w = 0.007;
        pos.push(p.x - dz / l * w, H0 + 0.0015, p.z + dx / l * w, p.x + dz / l * w, H0 + 0.0015, p.z - dx / l * w); if (i) idx.push((i - 1) * 2, i * 2, (i - 1) * 2 + 1, (i - 1) * 2 + 1, i * 2, i * 2 + 1);});
        const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals(); const m = add(S, g, riverM); m.castShadow = false; m.material.side = THREE.DoubleSide;} run = [];};
      for (const p of c) {const s = stateAt(p.x, p.z); if (s && !s.vote) run.push(p); else flush();} flush();}
    const house = rbox(0.022, 0.018, 0.022, 0.002), roof = new THREE.ConeGeometry(0.018, 0.014, 4).rotateY(PI / 4), wM = std(0xffffff, {roughness: 0.7}), rM = [std(0xd9826b), std(0x8f9aa4), std(0xc9a46b)];
    for (const [lo, la, nH] of [[13.4, 52.52, 26], [10.0, 53.55, 16], [11.58, 48.14, 18], [8.68, 50.11, 14], [9.18, 48.78, 12], [12.37, 51.34, 10], [13.74, 51.05, 10], [11.08, 49.45, 9], [11.03, 50.98, 6], [11.63, 52.13, 6], [11.4, 53.63, 5], [8.27, 50.0, 6], [8.47, 49.49, 7]]) {
      const [cx, cz] = at(lo, la); for (let i = 0; i < nH; i++) {const a = i * 2.4, rr = 0.012 * Math.sqrt(i) * 1.6, x = cx + Math.cos(a) * rr, z = cz + Math.sin(a) * rr; const s = stateAt(x, z); if (!s || s.vote) continue;
        const hh = 1 + r() * (i < 4 ? 2.2 : 0.8); const b = add(S, house, wM, x, H0 + 0.009 * hh, z); b.scale.y = hh; b.rotation.y = r() * 0.5; add(S, roof, rM[i % 3], x, H0 + 0.018 * hh + 0.007, z).rotation.y = b.rotation.y;}}}
  // kleine Landtagsgebäude auf den Sockeln
  const white = std(0xfdfcf8, {roughness: 0.6}), glassM = std(0x9fc4dc, {roughness: 0.15, metalness: 0.3}), roofM = std(0x6f7b86, {roughness: 0.6}), brick = std(0xc9785a, {roughness: 0.8}), copper = std(0x7fb59f, {roughness: 0.5}), sand = std(0xefe4cf);
  const bld = {
    'DE-NW': G => {add(G, new THREE.CylinderGeometry(0.11, 0.11, 0.06, 40), glassM, 0, 0.03, 0); add(G, new THREE.CylinderGeometry(0.12, 0.12, 0.008, 40), white, 0, 0.064, 0);   // Rundbau am Rhein
      add(G, new THREE.CylinderGeometry(0.075, 0.075, 0.05, 40), glassM, -0.02, 0.093, 0.01); add(G, new THREE.CylinderGeometry(0.085, 0.085, 0.008, 40), white, -0.02, 0.122, 0.01);},
    'DE-SH': G => {add(G, rbox(0.26, 0.07, 0.07, 0.004), brick, 0, 0.035, 0); add(G, rbox(0.27, 0.012, 0.08, 0.004), roofM, 0, 0.076, 0);   // Landeshaus mit Turm
      add(G, rbox(0.05, 0.17, 0.05, 0.004), brick, -0.07, 0.085, 0.01); add(G, new THREE.ConeGeometry(0.04, 0.06, 4).rotateY(PI / 4), copper, -0.07, 0.2, 0.01);},
    'DE-NI': G => {add(G, rbox(0.3, 0.07, 0.12, 0.004), sand, 0, 0.035, 0); add(G, rbox(0.31, 0.012, 0.13, 0.004), roofM, 0, 0.076, 0);   // Leineschloss mit Säulen
      for (let i = 0; i < 6; i++) add(G, new THREE.CylinderGeometry(0.008, 0.008, 0.065, 10), white, -0.05 + i * 0.02, 0.033, 0.07);
      const pd = new THREE.Shape(); pd.moveTo(-0.065, 0); pd.lineTo(0.065, 0); pd.lineTo(0, 0.035); pd.closePath(); add(G, new THREE.ExtrudeGeometry(pd, {depth: 0.02, bevelEnabled: false}), white, 0, 0.068, 0.06);},
    'DE-HB': G => {add(G, rbox(0.1, 0.06, 0.07, 0.003), glassM, 0.03, 0.03, 0); add(G, rbox(0.08, 0.05, 0.06, 0.003), brick, -0.06, 0.025, 0);   // Bürgerschaft neben dem Rathaus
      add(G, new THREE.ConeGeometry(0.05, 0.05, 4).rotateY(PI / 4), copper, -0.06, 0.075, 0);},
    'DE-SL': G => {add(G, rbox(0.2, 0.07, 0.09, 0.004), sand, 0, 0.035, 0); add(G, rbox(0.21, 0.012, 0.1, 0.004), roofM, 0, 0.076, 0);
      for (let i = 0; i < 4; i++) add(G, new THREE.CylinderGeometry(0.008, 0.008, 0.065, 10), white, -0.03 + i * 0.02, 0.033, 0.05);}};
  const SC = {'DE-NW': 1.2, 'DE-SH': 1.2, 'DE-NI': 1.4, 'DE-HB': 0.7, 'DE-SL': 0.95};
  for (const s of VOTED) {const [x, z] = at(...s.vote.a), G = grp(S, x, TOP[s.iso], z); G.scale.setScalar(SC[s.iso]); G.rotation.y = -0.15; bld[s.iso](G);}
  // roter Faden: Stecknadeln mit rotem Kopf, Wollfaden von Nadel zu Nadel (Süden nach Norden)
  const heads = [];
  for (const s of VOTED) {const [x, z] = s.iso === 'DE-HB' ? at(8.62, 53.22) : at(...s.vote.pin), y = TOP[s.iso];
    add(S, new THREE.CylinderGeometry(0.004, 0.004, 0.17, 8), std(0xd8dde2, {metalness: 0.8, roughness: 0.3}), x, y + 0.085, z);
    add(S, new THREE.SphereGeometry(0.03, 24, 16), std(RED, {roughness: 0.3}), x, y + 0.18, z); heads.push(V3(x, y + 0.165, z));}
  thread(S, heads, 0.05, 0.006);
  // Termin-Schilder über den Gebäuden
  for (const s of VOTED) {const [x, z] = at(...s.vote.a), up = {'DE-HB': 0.62, 'DE-NI': 0.42, 'DE-SH': 0.5, 'DE-NW': 0.45, 'DE-SL': 0.36}[s.iso], dx = s.iso === 'DE-HB' ? -0.35 : s.iso === 'DE-NI' ? 0.3 : 0;
    billboard(S, chip(s.vote, {bg: '#ffffff', ink: '#1d1d24', ink2: '#55555f', r: 28}), 0.54, 0.232, V3(x + dx, TOP[s.iso] + up, z));}
  overlay({num: '13 Mio.', numSmall: 'Wahlberechtigte allein in Nordrhein-Westfalen', sub: 'Das sind mehr als in den anderen vier Ländern zusammen.', src: 'Quelle: Landeswahlleiterin NRW, Bundeswahlleiterin · Stand 18.12.2026 · Modell vereinfacht', light: true});}

// ---------- gemeinsame Teile für s=4..6 ----------
// Punkt-in-Polygon mit Begrenzungsrahmen (für die Bauklötze), Nachbarländer
const bboxOf = r => r.reduce((b, [x, y]) => [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)], [1e9, 1e9, -1e9, -1e9]);
const ZONES = [...STATES.map(s => ({kind: 'de', s, polys: s.polys.map(p => ({p, b: bboxOf(p[0])}))})), ...MAP.neighbors.map(c => ({kind: 'nb', c, polys: c.polys.map(p => ({p, b: bboxOf(p[0])}))}))];
const zoneAt = (x, z) => {const y = -z; for (const Z of ZONES) for (const {p, b} of Z.polys) if (x >= b[0] && x <= b[2] && y >= b[1] && y <= b[3] && inRing(x, y, p[0]) && !p.slice(1).some(h => inRing(x, y, h))) return Z; return null;};
const VCOL = {'DE-SH': '#4b8fd0', 'DE-SL': '#8f6fd6', 'DE-NW': '#2fae8a', 'DE-HB': '#f08a4b', 'DE-NI': '#f0bf3c'};
const VOTERS = {'DE-NW': 13.0, 'DE-NI': 6.1, 'DE-SH': 2.3, 'DE-SL': 0.75, 'DE-HB': 0.46};   // Wahlberechtigte der letzten Landtagswahl in Mio. (gerundet, für den Stiltest)
// Form eines Landes auf ein Canvas zeichnen (Formkoordinaten -> Pixel)
const pathPolys = (g, polys, X, Y) => {g.beginPath(); for (const rings of polys) for (const r of rings) {r.forEach(([x, y], i) => i ? g.lineTo(X(x), Y(y)) : g.moveTo(X(x), Y(y))); g.closePath();}};

// ================================================================== s=4 Pinnwand (Ermittler-Look)
function pinnwand() {
  fitCam(0, 74, {x0: 60, x1: 1020, y0: 455, y1: 1420, pts: [...GER_PTS.filter(p => p.z < 1.32), V3(1.75, 0, -2.45)]});   // wichtig ist der Norden und Westen bis zum Saarland
  scene.environmentIntensity = 0.3;
  scene.background = new THREE.Color(0x3a2a1c);
  scene.add(new THREE.HemisphereLight(0xfff1dd, 0x3a2a1c, 0.35));
  const lamp = new THREE.SpotLight(0xffe2b8, 62, 30, 0.66, 0.7, 1.6); lamp.position.set(-1.8, 7.5, -1.5); lamp.target.position.set(0.2, 0, 0.2); lamp.castShadow = true;
  lamp.shadow.mapSize.set(4096, 4096); lamp.shadow.bias = -0.0002; lamp.shadow.radius = 3; scene.add(lamp, lamp.target);
  const S = grp(scene);
  // Korkplatte
  const cork = tex(1024, 1024, (g, w, h) => {g.fillStyle = '#b98a5a'; g.fillRect(0, 0, w, h); const r = rng(5);
    for (let i = 0; i < 26000; i++) {const v = r(); g.fillStyle = v < 0.45 ? `rgba(110,70,35,${0.2 + r() * 0.35})` : v < 0.8 ? `rgba(230,190,140,${0.15 + r() * 0.3})` : `rgba(70,40,20,${0.25 + r() * 0.3})`; const s = 1 + r() * 3.2; g.fillRect(r() * w, r() * h, s, s * (0.6 + r()));}});
  cork.wrapS = cork.wrapT = THREE.RepeatWrapping; cork.repeat.set(5, 5);
  add(S, new THREE.PlaneGeometry(30, 30).rotateX(-PI / 2), std(0xffffff, {map: cork, roughness: 0.95}), 0, 0, 0);
  // gedruckte Karte als Papierbogen
  const SW = 4.5, SHh = 6.0, PPU = 460;
  const mapTex = tex(SW * PPU, SHh * PPU, (g, w, h) => {const X = x => (x + SW / 2) * PPU, Y = y => (SHh / 2 - y) * PPU;
    g.fillStyle = '#dfe9ea'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(120,140,150,0.25)'; g.lineWidth = 2; for (let lo = 4; lo <= 17; lo++) {g.beginPath(); g.moveTo(X(0.4014 * (lo - 10.45)), 0); g.lineTo(X(0.4014 * (lo - 10.45)), h); g.stroke();}
    for (let la = 46; la <= 56; la++) {g.beginPath(); g.moveTo(0, Y(0.64 * (la - 51.15))); g.lineTo(w, Y(0.64 * (la - 51.15))); g.stroke();}
    for (const c of MAP.neighbors) {pathPolys(g, c.polys, X, Y); g.fillStyle = '#efe9dc'; g.fill('evenodd'); g.strokeStyle = '#c9bfa9'; g.lineWidth = 3; g.stroke();}
    for (const s of STATES) {pathPolys(g, s.polys, X, Y); g.fillStyle = s.vote ? VCOL[s.iso] : '#e2d9c6'; g.fill('evenodd'); g.strokeStyle = '#fbf8f0'; g.lineWidth = 5; g.stroke();}
    for (const s of STATES.filter(q => q.vote)) {pathPolys(g, s.polys, X, Y); g.strokeStyle = 'rgba(30,30,40,0.55)'; g.lineWidth = 3; g.stroke();}
    for (const [n, lo, la, al] of [['Berlin', 13.4, 52.52, 'left'], ['Hamburg', 10.0, 53.55, 'left'], ['München', 11.58, 48.14, 'left'], ['Köln', 6.96, 50.94, 'left'], ['Frankfurt', 8.68, 50.11, 'left'], ['Stuttgart', 9.18, 48.78, 'left'],
      ['Dresden', 13.74, 51.05, 'left'], ['Leipzig', 12.37, 51.34, 'left'], ['Hannover', 9.73, 52.37, 'left'], ['Kiel', 10.13, 54.32, 'left'], ['Saarbrücken', 7.0, 49.24, 'left'], ['Bremen', 8.8, 53.08, 'right'], ['Düsseldorf', 6.78, 51.22, 'left'], ['Nürnberg', 11.08, 49.45, 'left'], ['Erfurt', 11.03, 50.98, 'left'], ['Magdeburg', 11.63, 52.13, 'left'], ['Schwerin', 11.4, 53.63, 'left'], ['Potsdam', 13.06, 52.4, 'right'], ['Mainz', 8.27, 50.0, 'right'], ['Wiesbaden', 8.24, 50.08, 'left']]) {
      const px = X(0.4014 * (lo - 10.45)), py = Y(0.64 * (la - 51.15)); g.fillStyle = '#2b2b33'; g.beginPath(); g.arc(px, py, 9, 0, PI * 2); g.fill(); g.fillStyle = '#fbf8f0'; g.beginPath(); g.arc(px, py, 4, 0, PI * 2); g.fill();
      g.font = '500 34px Poppins'; g.lineWidth = 7; g.strokeStyle = 'rgba(251,248,240,0.85)'; g.textAlign = al; g.textBaseline = 'middle'; const tx = px + (al === 'left' ? 16 : -16); g.strokeText(n, tx, py); g.fillStyle = '#2b2b33'; g.fillText(n, tx, py);}
    g.strokeStyle = '#fbf8f0'; g.lineWidth = 40; g.strokeRect(0, 0, w, h);});
  const paperSide = std(0xf6f2e8, {roughness: 0.9}), sheet = add(S, new THREE.BoxGeometry(SW, 0.004, SHh), [paperSide, paperSide, std(0xffffff, {map: mapTex, roughness: 0.85}), paperSide, paperSide, paperSide], 0.05, 0.004, 0.1);
  sheet.rotation.y = 0.015;
  // Stecknadel: Nadel aus Metall, roter Kopf
  const needleM = std(0xd8dde2, {metalness: 0.85, roughness: 0.3}), headM = std(RED, {roughness: 0.28});
  const pin = (x, y, z, tilt = 0.25) => {const G = grp(S, x, y, z); G.rotation.set(tilt, 0, -tilt * 0.6); add(G, new THREE.CylinderGeometry(0.005, 0.003, 0.09, 8), needleM, 0, 0.045, 0);
    add(G, new THREE.CylinderGeometry(0.03, 0.022, 0.03, 20), headM, 0, 0.1, 0); add(G, new THREE.SphereGeometry(0.033, 24, 16), headM, 0, 0.13, 0); return G.localToWorld(V3(0, 0.12, 0));};
  // Polaroids rechts, jeweils mit Umriss des Landes und Termin, angepinnt; roter Faden von der Nadel auf dem Land zur Nadel am Foto
  const POL = {'DE-SH': [1.3, -2.0, 0.06], 'DE-HB': [1.38, -1.24, -0.05], 'DE-NI': [1.28, -0.48, 0.04], 'DE-NW': [1.36, 0.28, -0.06], 'DE-SL': [1.28, 1.04, 0.05]};
  const MAPPIN = {'DE-SL': [6.95, 49.35], 'DE-NW': [7.6, 51.5], 'DE-HB': [8.8, 53.08], 'DE-NI': [10.0, 52.35], 'DE-SH': [9.75, 54.2]};
  S.updateMatrixWorld(true);
  for (const s of VOTED) {const [px, pz, rot] = POL[s.iso], G = grp(S, px, 0.012, pz); G.rotation.y = rot;
    const photo = tex(720, 860, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 40, 0, 640); gr.addColorStop(0, '#d7e3ea'); gr.addColorStop(1, '#b9ccd6'); g.fillStyle = gr; g.fillRect(40, 40, w - 80, 600);
      const b = s.polys.map(p => bboxOf(p[0])).reduce((a, q) => [Math.min(a[0], q[0]), Math.min(a[1], q[1]), Math.max(a[2], q[2]), Math.max(a[3], q[3])]); const sc = Math.min(560 / (b[2] - b[0]), 480 / (b[3] - b[1]));
      const X = x => w / 2 + (x - (b[0] + b[2]) / 2) * sc, Y = y => 340 - (y - (b[1] + b[3]) / 2) * sc;
      g.save(); g.translate(10, 14); pathPolys(g, s.polys, X, Y); g.fillStyle = 'rgba(20,30,40,0.25)'; g.fill('evenodd'); g.restore(); pathPolys(g, s.polys, X, Y); g.fillStyle = VCOL[s.iso]; g.fill('evenodd'); g.strokeStyle = '#ffffff'; g.lineWidth = 6; g.stroke();
      T2(g, s.vote.date, w / 2, 718, '800 84px "Inter Tight"', '#1d1d24'); T2(g, s.vote.name, w / 2, 800, `600 ${s.vote.name.length > 14 ? 40 : 46}px Poppins`, '#4a4a55');});
    G.scale.set(0.86, 1, 0.86); const fr = std(0xfbfaf6, {roughness: 0.8}); add(G, new THREE.BoxGeometry(0.72, 0.006, 0.86), [fr, fr, std(0xffffff, {map: photo, roughness: 0.6}), fr, fr, fr], 0, 0.003, 0);
    G.updateMatrixWorld(true); const top = G.localToWorld(V3(0, 0.006, -0.36));
    const a = pin(top.x, 0.016, top.z, 0.18), [mx, mz] = at(...MAPPIN[s.iso]), b = pin(mx, 0.008, mz, 0.3);
    thread(S, [b, a], 0.004, 0.0055);}
  // Zettel mit der großen Zahl, schräg angepinnt
  {const note = tex(512, 512, (g, w, h) => {g.fillStyle = '#f7dd5a'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(0,0,0,0.05)'; g.fillRect(0, 0, w, 70);
      T2(g, 'Wer', w / 2, 200, '800 118px "Inter Tight"', '#26262c'); T2(g, 'gewinnt?', w / 2, 320, '800 118px "Inter Tight"', '#26262c');});
    const N = grp(S, -0.36, 0.012, 0.56); N.rotation.y = -0.09; N.scale.set(0.78, 1, 0.78); const nm = std(0xf2d550, {roughness: 0.85}); add(N, new THREE.BoxGeometry(0.66, 0.004, 0.66), [nm, nm, std(0xffffff, {map: note, roughness: 0.85}), nm, nm, nm], 0, 0.002, 0);
    N.updateMatrixWorld(true); const p = N.localToWorld(V3(0, 0, -0.27)); pin(p.x, 0.014, p.z, 0.2);}
  overlay({num: '5', numSmall: 'Landtagswahlen in einem Jahr', sub: 'Den Anfang machen Schleswig-Holstein und das Saarland am 18. April.', src: 'Quelle: Bundeswahlleiterin, Landeswahlleitungen · Stand 18.12.2026 · Modell vereinfacht'});}

// ================================================================== s=5 Bauklötze (Voxel-Karte, Höhe = Wahlberechtigte)
function bloecke() {
  fitCam(-10, 50, {x0: 30, x1: 1050, y0: 500, y1: 1700, xOnly: true});
  scene.environmentIntensity = 0.6;
  scene.background = grad([[0, '#bfe1f2'], [0.5, '#e7f2f4'], [1, '#d3e3e6']]);
  scene.add(new THREE.HemisphereLight(0xf6fbff, 0x95a7ae, 0.8));
  const key = new THREE.DirectionalLight(0xfff2de, 1.9); key.position.set(-4.5, 8, 4); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 3;
  Object.assign(key.shadow.camera, {left: -6, right: 6, top: 7, bottom: -7, near: 1, far: 30}); key.shadow.bias = -0.0004; scene.add(key);
  const S = grp(scene);
  const water = tex(512, 512, (g, w, h) => {g.fillStyle = '#7fc0dc'; g.fillRect(0, 0, w, h); const r = rng(3); for (let i = 0; i < 400; i++) {g.fillStyle = `rgba(255,255,255,${0.05 + r() * 0.1})`; g.fillRect(r() * w, r() * h, 10 + r() * 30, 2);}});
  water.wrapS = water.wrapT = THREE.RepeatWrapping; water.repeat.set(12, 12);
  add(S, new THREE.PlaneGeometry(40, 40).rotateX(-PI / 2), std(0xffffff, {map: water, roughness: 0.25, metalness: 0.05}), 0, -0.004, 0);
  const C = 0.1, cube = new RoundedBoxGeometry(C * 0.93, C * 0.93, C * 0.93, 2, C * 0.14), cells = [];
  const LAY = iso => 1 + Math.ceil(VOTERS[iso] * 0.62);
  const PAL = ['#efbfa9', '#c3dcb1', '#f2d896', '#bdd0eb', '#e2bfe0', '#c7e3d5', '#ecc7a2', '#cfc6ee', '#f2c9c9', '#bfdfdf', '#ddd6b6'], NBP = ['#eef0ec', '#e6e9e4', '#f2f3ef'], r = rng(17);
  const nameIdx = {}; MAP.neighbors.forEach((c, i) => nameIdx[c.name] = i);
  for (let i = -30; i <= 30; i++) for (let j = -44; j <= 46; j++) {const x = i * C, z = j * C, Z = zoneAt(x, z); if (!Z) continue;
    if (Z.kind === 'nb') {cells.push([x, z, 0, 0.45, NBP[nameIdx[Z.c.name] % 3]]); continue;}
    const s = Z.s; if (!s.vote) {cells.push([x, z, 0, 1, PAL[STATES.indexOf(s) % PAL.length]]); continue;}
    const n = LAY(s.iso), base = new THREE.Color(VCOL[s.iso]); for (let k = 0; k < n; k++) cells.push([x, z, k, 1, '#' + (k === n - 1 ? base.clone().lerp(new THREE.Color('#ffffff'), 0.18) : base.clone().multiplyScalar(k % 2 ? 0.93 : 1)).getHexString()]);}
  // ganz kleine Länder (Bremen) bekommen mindestens ihre Türme am Mittelpunkt
  for (const s of VOTED) if (!cells.some(c => c[4] && zoneAt(c[0], c[1])?.s === s)) {const [ax, az] = at(...s.vote.a), x = Math.round(ax / C) * C, z = Math.round(az / C) * C, n = LAY(s.iso), base = new THREE.Color(VCOL[s.iso]);
    for (let q = cells.length - 1; q >= 0; q--) if (Math.abs(cells[q][0] - x) < 1e-6 && Math.abs(cells[q][1] - z) < 1e-6) cells.splice(q, 1);
    for (let k = 0; k < n; k++) cells.push([x, z, k, 1, '#' + (k === n - 1 ? base.clone().lerp(new THREE.Color('#ffffff'), 0.18) : base).getHexString()]);}
  const IM = new THREE.InstancedMesh(cube, std(0xffffff, {roughness: 0.42}), cells.length); IM.castShadow = IM.receiveShadow = true;
  const m4 = new THREE.Matrix4(), col = new THREE.Color();
  cells.forEach(([x, z, k, sy, c], i) => {const y = k === 0 ? C * sy / 2 : k * C + C * (sy < 1 ? sy / 2 : 0.5) - (sy < 1 ? 0.0 : 0) ; m4.makeScale(sy < 1 && k > 0 ? 0.55 : 1, sy, sy < 1 && k > 0 ? 0.55 : 1).setPosition(x, y, z); IM.setMatrixAt(i, m4); IM.setColorAt(i, col.set(c));});
  S.add(IM);
  for (const s of VOTED) {const [x, z] = at(...s.vote.a), top = LAY(s.iso) * C, up = s.iso === 'DE-HB' ? 0.5 : 0.24, dx = s.iso === 'DE-HB' ? -0.42 : 0;
    billboard(S, chip(s.vote, {bg: '#ffffff', ink: '#1d1d24', ink2: '#55555f', r: 28}), 0.56, 0.24, V3(x + dx, top + up, z));}
  overlay({title: 'Superwahljahr 2027', small: 'Je höher, desto mehr Wahlberechtigte', sub: 'Allein in Nordrhein-Westfalen dürfen rund 13 Millionen Menschen wählen.', src: 'Quelle: Landeswahlleitungen (letzte Landtagswahlen) · Stand 18.12.2026 · Modell vereinfacht', light: true});}

// ================================================================== s=6 Brettspiel
function brettspiel() {
  fitCam(-8, 54, {x0: 30, x1: 1050, y0: 500, y1: 1700, xOnly: true});
  scene.environmentIntensity = 0.55;
  scene.background = grad([[0, '#2c3a66'], [1, '#141b33']]);
  scene.add(new THREE.HemisphereLight(0xfff6e8, 0x30364a, 0.75));
  const key = new THREE.DirectionalLight(0xfff0da, 1.9); key.position.set(-4, 8, 4.5); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 3;
  Object.assign(key.shadow.camera, {left: -6, right: 6, top: 7, bottom: -7, near: 1, far: 30}); key.shadow.bias = -0.0004; scene.add(key);
  const S = grp(scene);
  // Spielbrett: dunkelblauer Rahmen, Spielfeld als Meer
  add(S, rbox(7.5, 0.16, 10.5, 0.06), std(0x22305c, {roughness: 0.5}), 0, -0.08, 0);
  add(S, new THREE.BoxGeometry(7.1, 0.01, 10.1), std(0x9fd3e3, {roughness: 0.5}), 0, -0.004, 0);
  neighbours(S, 0.025, (i) => std([0xf1e6cc, 0xeadcbf, 0xf4ead4][i % 3], {roughness: 0.6}));
  const BRD = ['#f2c9b6', '#cfe3bf', '#f5e1a8', '#c9d9ef', '#e8cde6', '#d5eadf', '#f0d3b3', '#d9d2f0', '#f6d6d6', '#cde6e6', '#e5e0c7'], TOP = {};
  STATES.forEach((s, i) => {if (!s.vote) {slab(S, s.shp, 0.06, std(BRD[i % BRD.length], {roughness: 0.55}), 0, 0.008); return;}
    const c = new THREE.Color(VCOL[s.iso]); TOP[s.iso] = 0.16; slab(S, s.shp, 0.16, [std(c.clone().lerp(new THREE.Color(0xffffff), 0.12), {roughness: 0.45}), std(c.clone().multiplyScalar(0.85), {roughness: 0.5})], 0, 0.012);});
  // Spielweg: weiße Felder mit rotem Rand durch die fünf Wahlländer (roter Faden)
  const way = [[6.95, 49.3], [7.3, 49.9], [7.5, 50.5], [7.55, 51.2], [7.9, 51.9], [8.4, 52.5], [8.8, 53.08], [9.4, 52.95], [9.95, 52.65], [10.25, 53.1], [10.0, 53.7], [9.9, 54.25]].map(([lo, la]) => {const [x, z] = at(lo, la); return V3(x, 0, z);});
  const curve = new THREE.CatmullRomCurve3(way, false, 'centripetal'), L = curve.getLength(), nF = Math.floor(L / 0.17);
  const ringG = new THREE.TorusGeometry(0.052, 0.011, 10, 36).rotateX(PI / 2), discG = new THREE.CylinderGeometry(0.056, 0.056, 0.014, 32), redM = std(RED, {roughness: 0.4}), whiteM = std(0xfbf8f2, {roughness: 0.5});
  for (let i = 0; i <= nF; i++) {const p = curve.getPointAt(i / nF), s = stateAt(p.x, p.z), y = s ? (s.vote ? TOP[s.iso] : 0.06) : 0.025; add(S, discG, whiteM, p.x, y + 0.007, p.z); add(S, ringG, redM, p.x, y + 0.016, p.z);}
  // Spielfiguren in der Farbe ihres Landes
  const pawnG = new THREE.LatheGeometry([[0, 0], [0.07, 0], [0.072, 0.015], [0.06, 0.028], [0.04, 0.045], [0.028, 0.11], [0.045, 0.125], [0.03, 0.138], [0, 0.14]].map(([a, b]) => new THREE.Vector2(a, b)), 32);
  for (const s of VOTED) {const [x, z] = at(...s.vote.a), c = new THREE.Color(VCOL[s.iso]).multiplyScalar(0.8), m = std(c, {roughness: 0.25}), G = grp(S, x + 0.08, TOP[s.iso], z + 0.05); G.scale.setScalar(s.iso === 'DE-HB' ? 0.8 : 1.15);
    add(G, pawnG, m, 0, 0, 0); add(G, new THREE.SphereGeometry(0.048, 24, 16), m, 0, 0.175, 0);
    const up = s.iso === 'DE-HB' ? 0.62 : 0.42, dx = s.iso === 'DE-HB' ? -0.4 : 0; billboard(S, chip(s.vote, {bg: '#ffffff', ink: '#1d1d24', ink2: '#55555f', r: 28}), 0.56, 0.24, V3(x + dx, TOP[s.iso] + up, z));}
  // zwei Würfel und ein Stapel Ereigniskarten auf Bayern
  const pipM = std(0x1d1d24, {roughness: 0.4}), pipG = new THREE.CircleGeometry(0.014, 16), PIPS = {1: [[0, 0]], 3: [[-0.5, -0.5], [0, 0], [0.5, 0.5]], 5: [[-0.5, -0.5], [0.5, -0.5], [0, 0], [-0.5, 0.5], [0.5, 0.5]], 6: [[-0.5, -0.55], [-0.5, 0], [-0.5, 0.55], [0.5, -0.55], [0.5, 0], [0.5, 0.55]], 4: [[-0.5, -0.5], [0.5, -0.5], [-0.5, 0.5], [0.5, 0.5]], 2: [[-0.5, -0.5], [0.5, 0.5]]};
  const die = (x, z, ry, faces) => {const D = grp(S, x, 0.06, z); D.rotation.y = ry; const s = 0.21; add(D, rbox(s, s, s, 0.035), std(0xfdfdfb, {roughness: 0.35}), 0, s / 2, 0);
    for (const [n, n3, u3, v3] of [[faces[0], V3(0, 1, 0), V3(1, 0, 0), V3(0, 0, 1)], [faces[1], V3(0, 0, 1), V3(1, 0, 0), V3(0, -1, 0)], [faces[2], V3(-1, 0, 0), V3(0, 0, 1), V3(0, -1, 0)]])
      for (const [u, v] of PIPS[n]) {const p = add(D, pipG, pipM, 0, s / 2, 0); p.position.addScaledVector(n3, s / 2 + 0.0008).addScaledVector(u3, u * s * 0.3).addScaledVector(v3, v * s * 0.3); p.lookAt(D.localToWorld(p.position.clone().add(n3))); p.castShadow = false;}};
  S.updateMatrixWorld(true); die(0.5, 0.85, 0.35, [5, 3, 6]); die(0.88, 1.05, -0.4, [2, 1, 4]);
  const card = (v, t) => tex(500, 720, (g, w, h) => {g.fillStyle = '#22305c'; g.fillRect(0, 0, w, h); g.fillStyle = '#fbf8f2'; g.beginPath(); g.roundRect(22, 22, w - 44, h - 44, 24); g.fill();
    T2(g, t, w / 2, 100, '700 38px "Inter Tight"', '#E01E2B'); g.fillStyle = '#22305c'; g.fillRect(70, 140, w - 140, 4);
    T2(g, v.date, w / 2, 330, '800 92px "Inter Tight"', '#1d1d24'); T2(g, v.name, w / 2, 430, `600 ${v.name.length > 14 ? 36 : 44}px Poppins`, '#4a4a55'); T2(g, 'Landtagswahl', w / 2, 600, '500 34px Poppins', '#6a6a75');});
  const cs = std(0xfbf8f2, {roughness: 0.6}), back = tex(500, 720, (g, w, h) => {g.fillStyle = '#22305c'; g.fillRect(0, 0, w, h); T2(g, 'WAHL', w / 2, h / 2, '800 110px "Inter Tight"', '#fbf8f2');});
  for (let k = 0; k < 4; k++) {const c = add(S, new THREE.BoxGeometry(0.42, 0.008, 0.6), [cs, cs, std(0xffffff, {map: back, roughness: 0.6}), cs, cs, cs], 1.42 + k * 0.004, 0.064 + k * 0.009, -0.05 - k * 0.003); c.rotation.y = 0.18 + k * 0.03;}
  {const c = add(S, new THREE.BoxGeometry(0.42, 0.008, 0.6), [cs, cs, std(0xffffff, {map: card(VOTED[1].vote, 'WAHLTERMIN'), roughness: 0.6}), cs, cs, cs], 0.9, 0.075, -0.12); c.rotation.y = -0.12;}
  overlay({title: 'Superwahljahr 2027', small: 'Fünf Länder wählen neu', sub: 'Und in einem davon lebt mehr als jeder fünfte Deutsche.', src: 'Quelle: Bundeswahlleiterin, Landeswahlleitungen · Stand 18.12.2026 · Modell vereinfacht'});}

({1: wahlabend, 2: () => papier(false), 3: modell, 4: pinnwand, 5: bloecke, 6: brettspiel, 7: () => papier(true)})[STYLE]();
if (BLOOM) {const rt = new THREE.WebGLRenderTarget(W, H, {type: THREE.HalfFloatType, samples: 4}); const comp = new EffectComposer(renderer, rt); comp.setPixelRatio(1); comp.setSize(W, H);
  comp.addPass(new RenderPass(scene, cam)); comp.addPass(new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), BLOOM[0], BLOOM[1], BLOOM[2])); comp.addPass(new OutputPass()); comp.render();}
else renderer.render(scene, cam);
window.ready = true;
