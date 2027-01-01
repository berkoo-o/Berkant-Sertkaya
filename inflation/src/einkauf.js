// „So viel ist dein Geld in 10 Jahren noch wert“ – Look Knolling (Stil 2, gewählt am 02.12.2026).
// Alles von oben auf gelbem Papier mit harten Sonnenschatten. Station A: ein Einkauf für 100 € (17 Artikel und Kassenbon), drei Teile verschwinden und lassen rote gestrichelte Umrisse zurück.
// Der Kassenbon zählt zehn Jahre mit 2 % hoch. Stationen B, C, D: je 100 Münzen zu 1 €, die verlorenen werden rot und verschwinden (82, 77 und 51 € bleiben).
// Alle Zeiten sind Stimm-Zeiten (voice/words.json, Take 1); im Video beginnt die Stimme bei 0,15 s.
import {THREE, W, H, RED, REDS, PI, R, canvasTex, T, fit, product, lay} from './common.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const Q = new URLSearchParams(location.search);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, u) => a + (b - a) * u, seg = (t, a, b) => clamp((t - a) / (b - a));
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3), ei = u => u * u * u, eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const popIn = (t, a, d = 0.35) => back(seg(t, a, a + d));
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '500 170px Poppins', '600 40px "Inter Tight"', '800 96px "Inter Tight"', '900 96px "Inter Tight"'].map(f => document.fonts.load(f)));
const VO = 0.15, OUT0 = 57.2, END_V = 60.85;
const WORDS = (await (await fetch('voice/words.json')).json()).words;
const $ = id => document.getElementById(id);
document.body.className = 'light'; {const st = document.body.style, bg = '242,204,91'; st.setProperty('--bg', `rgba(${bg},.72)`); st.setProperty('--bg8', `rgba(${bg},.48)`); st.setProperty('--bg3', `rgba(${bg},.2)`); st.setProperty('--bg4', `rgba(${bg},.28)`);}

// ------------------------------------------------------------------ Renderer, Licht, Papier
const renderer = new THREE.WebGLRenderer({canvas: $('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.setPixelRatio(1); renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.3;
const cam = new THREE.PerspectiveCamera(22, W / H, 0.3, 30);
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, map: o.map || null, roughness: o.rough ?? 0.6, metalness: o.metal ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1});
scene.add(new THREE.HemisphereLight(0xffffff, 0xf2cc5b, 1.3));
const CX = 0, CZ = 0.6;   // Mitte aller Stationen (Schattenkamera)
const sun = new THREE.DirectionalLight(0xfff4e0, 3.0); sun.position.set(CX - 1.6, 3.2, CZ - 1.2); sun.target.position.set(CX, 0, CZ); sun.castShadow = true;
sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 1.5; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.006;
Object.assign(sun.shadow.camera, {left: -1.45, right: 1.45, top: 1.45, bottom: -1.45, near: 1, far: 7}); scene.add(sun, sun.target);
const paper = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#f2cc5b'; g.fillRect(0, 0, w, h); for (let i = 0; i < 26000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.05)' : 'rgba(120,80,0,0.05)'; g.fillRect(R() * w, R() * h, 1 + R() * 2, 1 + R() * 2);}}, {rep: [5, 5]});
const floor = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), M(0xffffff, {map: paper, rough: 0.95})); floor.rotation.x = -PI / 2; floor.position.z = CZ; floor.receiveShadow = true; scene.add(floor);
// gestrichelter roter Umriss (Rechteck, Dreieck oder Kreis), flach auf dem Papier
function ghost(w, d, x, z, shape = 'rect', ry = 0) {
  const pad = shape === 'circle' ? 0.002 : 0.014, pw = w + pad * 2, pd = d + pad * 2, S = shape === 'circle' ? 4200 : 1400;
  const t = canvasTex(Math.round(S * pw), Math.round(S * pd), (g, cw, ch) => {g.strokeStyle = REDS; g.lineCap = 'round'; g.lineJoin = 'round';
    if (shape === 'circle') {g.lineWidth = 13; g.setLineDash([17, 11]); g.beginPath(); g.arc(cw / 2, ch / 2, cw / 2 - 6, 0, PI * 2); g.stroke(); return;}
    g.lineWidth = 7; g.setLineDash([22, 14]); const p = 8; g.beginPath(); if (shape === 'tri') {g.moveTo(p, ch / 2); g.lineTo(cw - p, p); g.lineTo(cw - p, ch - p); g.closePath();} else g.roundRect(p, p, cw - p * 2, ch - p * 2, 16); g.stroke();});
  const m = new THREE.Mesh(new THREE.PlaneGeometry(pw, pd), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.9, opacity: 0, depthWrite: false}));
  m.rotation.x = -PI / 2; m.rotation.z = ry; m.position.set(x, 0.0008, z); m.receiveShadow = true; m.renderOrder = 1; scene.add(m); return m;
}

// ------------------------------------------------------------------ Station A: der Einkauf
const LAYOUT = [['milch', -0.346, -0.30], ['saft', -0.231, -0.30], ['nudeln', -0.116, -0.30], ['schoko', -0.001, -0.30], ['oel', 0.114, -0.30], ['kaffee', 0.229, -0.30, 0, 1], ['wein', 0.344, -0.30, 0, 0],
  ['wasch', -0.30, 0.02], ['klopapier', -0.05, 0.02], ['fleisch', 0.2, 0.02], ['butter', 0.37, 0.02, PI / 2],
  ['brot', -0.27, 0.25], ['eier', 0.03, 0.25], ['kaese', 0.29, 0.25, 0, 2],
  ['apfel', -0.2, 0.47], ['bananen', 0.045, 0.47], ['joghurt', 0.275, 0.47]];
const ITEMS = [], GONE = [];
for (const [k, x, z, ry = 0, out = -1] of LAYOUT) {const P = lay(product(k, M)); P.position.set(x, 0, z); P.rotation.y = ry; scene.add(P); ITEMS.push(P);
  if (out >= 0) {const s = P.userData.size; GONE.push({P, x, z, k: out, g: ghost(s.x, s.z, x, z, k === 'kaese' ? 'tri' : 'rect')});}}
// Kassenbon: zählt von 2026 bis 2036 hoch (2 % pro Jahr)
const BON = {x: -0.4, z: 0.47, w: 0.1, d: 0.26};
const NAMES = ['Milch', 'Orangensaft', 'Spaghetti', 'Schokolade', 'Rapsöl', 'Kaffee', 'Weißwein', 'Waschmittel', 'Toilettenpapier', 'Hähnchenbrust', 'Butter', 'Brot', 'Eier', 'Käse', 'Äpfel', 'Bananen', 'Joghurt'];
const euro = x => x.toFixed(2).replace('.', ',') + ' €';
const BONT = [...Array(11).keys()].map(k => canvasTex(400, 1040, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
  T(g, 'EINKAUF', w / 2, 52, '800 44px "Inter Tight"', '#2a2a2a'); T(g, 'Jahr ' + (2026 + k), w / 2, 108, '800 46px "Inter Tight"', k ? '#1b5fbf' : '#2a2a2a');
  g.fillStyle = '#c9c4b8'; g.fillRect(24, 140, w - 48, 3);
  NAMES.forEach((n, i) => {T(g, '1 × ' + n, 30, 172 + i * 38, '500 25px Poppins', '#555', 'left');});
  g.fillStyle = '#2a2a2a'; g.fillRect(24, 838, w - 48, 4);
  T(g, 'SUMME', 28, 894, '800 26px "Inter Tight"', '#2a2a2a', 'left'); T(g, euro(100 * Math.pow(1.02, k)), w - 24, 892, fit(g, euro(100 * Math.pow(1.02, k)), 236, 800, 52), k ? '#1b5fbf' : '#2a2a2a', 'right');
  T(g, '17 Artikel', 28, 950, '500 26px Poppins', '#777', 'left');
  g.fillStyle = '#f2cc5b'; for (let x = 0; x < w; x += 20) {g.beginPath(); g.moveTo(x, h + 1); g.lineTo(x + 10, h - 13); g.lineTo(x + 20, h + 1); g.fill();}}));
const bonTop = M(0xffffff, {map: BONT[0], rough: 0.9}); bonTop.transparent = true;
const bon = new THREE.Mesh(new THREE.BoxGeometry(BON.w, 0.0012, BON.d), [M(0xfbfaf6), M(0xfbfaf6), bonTop, M(0xfbfaf6), M(0xfbfaf6), M(0xfbfaf6)]);
bon.position.set(BON.x, 0.0006, BON.z); bon.castShadow = bon.receiveShadow = true; scene.add(bon);

// ------------------------------------------------------------------ Stationen B, C, D: je 100 Münzen
const GZ = 0.98, SP = 0.03, CR = 0.01163, CH = 0.00233, TRAY = 0.32, TH = 0.006;   // GZ = Mitte der Münzfelder; Zählbrett 32 × 32 cm, 6 mm hoch
const coinTex = red => canvasTex(256, 256, (g, w, h) => {const c = w / 2;
  if (red) {g.fillStyle = '#b3121d'; g.beginPath(); g.arc(c, c, c, 0, 7); g.fill(); g.fillStyle = REDS; g.beginPath(); g.arc(c, c, c * 0.92, 0, 7); g.fill(); g.fillStyle = '#c9161f'; g.beginPath(); g.arc(c, c, c * 0.66, 0, 7); g.fill();
    T(g, '1', c, c + 6, '800 120px "Inter Tight"', '#f6d2d4'); return;}
  g.fillStyle = '#9ea3aa'; g.beginPath(); g.arc(c, c, c, 0, 7); g.fill(); const r = g.createRadialGradient(c * 0.7, c * 0.6, 10, c, c, c); r.addColorStop(0, '#eef0f2'); r.addColorStop(1, '#b8bcc2'); g.fillStyle = r; g.beginPath(); g.arc(c, c, c * 0.95, 0, 7); g.fill();
  g.fillStyle = '#a8812c'; g.beginPath(); g.arc(c, c, c * 0.68, 0, 7); g.fill(); const r2 = g.createRadialGradient(c * 0.75, c * 0.65, 6, c, c, c * 0.66); r2.addColorStop(0, '#f6dc8e'); r2.addColorStop(1, '#cfa448'); g.fillStyle = r2; g.beginPath(); g.arc(c, c, c * 0.64, 0, 7); g.fill();
  T(g, '1', c, c + 8, '800 140px "Inter Tight"', '#9c7424'); g.fillStyle = 'rgba(80,80,90,0.5)'; for (let i = 0; i < 12; i++) {const a = i * PI / 6; g.beginPath(); g.arc(c + Math.cos(a) * c * 0.81, c + Math.sin(a) * c * 0.81, 5, 0, 7); g.fill();}});
const CT = coinTex(false), CTR = coinTex(true), coinGeo = new THREE.CylinderGeometry(CR, CR, CH, 48);
const STN = [
  // steps: [Zeit, verlorene Münzen bis dahin (ganze Euro, die fehlen), Zeile 2 der Karte]; dt = Versatz der Münzen innerhalb eines Schritts, tg/dtg = Wegschrumpfen, res = Ergebnis auf der Karte
  // 1) 2 % über zehn Jahre in einer Welle: 100 / 1,02^10 = 82,03 €
  {x: -0.42, l1: '2 % pro Jahr', l20: 'nach 10 Jahren', steps: [[22.2, 18, 'nach 10 Jahren']], dt: 0.028, tg: 23.0, dtg: 0.028, card: 20.75, res: 23.65, r: '82 €'},
  // 2) Deutschland Jahr für Jahr (Verbraucherpreisindex 2020 = 100: 2015 94,5 · 2016 95,0 · 2017 96,4 · 2018 98,1 · 2019 99,5 · 2020 100 · 2021 103,1 · 2022 110,2 · 2023 116,7 · 2024 119,3 · 2025 121,9);
  //    übrig sind die ganzen Euro von 100 · 94,5 / Index, 2022 fehlen auf einen Schlag sechs Münzen (auf „neunundzwanzig Prozent“)
  {x: 0.0, l1: 'Deutschland', l20: '2015', steps: [1, 2, 4, 6, 6, 9, 15, 20, 21, 23].map((n, i) => [27.9 + i * 0.6, n, '2015 bis ' + (2016 + i)]), dt: 0.05, tg: 35.3, dtg: 0.026, card: 26.75, res: 36.0, r: '77 €'},
  // 3) 6,9 % pro Jahr, zehn schnelle Schritte auf „Bliebe sie zehn Jahre so hoch“: übrig die ganzen Euro von 100 / 1,069^n (93, 87, 81, 76, 71, 67, 62, 58, 54, 51)
  {x: 0.42, l1: '6,9 % pro Jahr', l20: 'heute', steps: [7, 13, 19, 24, 29, 33, 38, 42, 46, 49].map((n, i) => [43.0 + i * 0.3, n, 'nach ' + (i + 1) + (i ? ' Jahren' : ' Jahr')]), dt: 0.035, tg: 45.95, dtg: 0.012, card: 39.75, res: 46.45, r: '51 €'}];
for (const S of STN) S.lost = S.steps[S.steps.length - 1][1];
// dunkles Zählbrett mit 100 runden Mulden (gibt den silbernen und goldenen Münzen Kontrast auf dem gelben Papier)
const trayTex = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#2f3b54'; g.fillRect(0, 0, w, h); const s = w / TRAY;
  for (let i = 0; i < 100; i++) {const x = w / 2 + ((i % 10) - 4.5) * SP * s, y = h / 2 + (Math.floor(i / 10) - 4.5) * SP * s, r = CR * 1.1 * s;
    g.fillStyle = '#232d42'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.strokeStyle = 'rgba(255,255,255,0.13)'; g.lineWidth = 2; g.beginPath(); g.arc(x, y, r, 0.2 * PI, 0.8 * PI); g.stroke();}});
const trayGeo = (() => {const sh = new THREE.Shape(), a = TRAY / 2, rr = 0.012; sh.moveTo(-a + rr, -a); sh.lineTo(a - rr, -a); sh.quadraticCurveTo(a, -a, a, -a + rr); sh.lineTo(a, a - rr); sh.quadraticCurveTo(a, a, a - rr, a); sh.lineTo(-a + rr, a); sh.quadraticCurveTo(-a, a, -a, a - rr); sh.lineTo(-a, -a + rr); sh.quadraticCurveTo(-a, -a, -a + rr, -a);
  const g = new THREE.ExtrudeGeometry(sh, {depth: TH, bevelEnabled: false, curveSegments: 6}); g.rotateX(-PI / 2);
  const uv = g.attributes.uv, pos = g.attributes.position; for (let i = 0; i < uv.count; i++) uv.setXY(i, pos.getX(i) / TRAY + 0.5, 0.5 - pos.getZ(i) / TRAY); return g;})();
const cardTex = (l1, l2, r, done) => canvasTex(1160, 340, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
  T(g, l1, 52, 120, '800 80px "Inter Tight"', '#222', 'left'); T(g, l2, 52, 228, '500 60px Poppins', '#555', 'left');
  g.fillStyle = '#d8d2c4'; g.fillRect(640, 46, 4, h - 92); T(g, r, w - 52, h / 2 + 6, fit(g, r, 440, 900, 190), done ? '#222' : '#888', 'right');});
// Bretter und Münzen kommen erst auf den Tisch, wenn die Kamera am Kassenbon ist (vorher lägen sie unter Quellenzeile und Logo); man sieht das nie, sie liegen dann außerhalb des Bildes
const BOARD = new THREE.Group(), BOARD_ON = 12.0; scene.add(BOARD);
for (const S of STN) {
  S.coins = [];
  const tray = new THREE.Mesh(trayGeo, [M(0xffffff, {map: trayTex, rough: 0.85}), M(0x27324a, {rough: 0.8})]); tray.position.set(S.x, 0, GZ); tray.castShadow = tray.receiveShadow = true; BOARD.add(tray); S.tray = tray;
  for (let i = 0; i < 100; i++) {const r = Math.floor(i / 10), c = i % 10, x = S.x + (c - 4.5) * SP, z = GZ + (r - 4.5) * SP;
    const mat = [M(0xb9bdc4, {metal: 0.85, rough: 0.35}), M(0xffffff, {map: CT, metal: 0.55, rough: 0.32}), M(0xb9bdc4, {metal: 0.85, rough: 0.35})];
    const m = new THREE.Mesh(coinGeo, mat); m.position.set(x, TH + CH / 2, z); m.rotation.y = PI / 2 + (R() - 0.5) * 0.35; m.castShadow = m.receiveShadow = true; BOARD.add(m);
    const k = i, lost = k < S.lost; let a = 0;
    if (lost) {const j = S.steps.findIndex(q => q[1] > k), p0 = j > 0 ? S.steps[j - 1][1] : 0; a = S.steps[j][0] + (k - p0) * S.dt;}   // Zeitpunkt, an dem die Münze rot wird   // k = 0 ist die Münze oben links; die Welle läuft Reihe für Reihe von oben, übrig bleibt ein Füllstand von unten
    const g = lost ? ghost(CR * 2, CR * 2, x, z, 'circle') : null; if (g) {g.position.y = TH + 0.0004; BOARD.add(g);}
    S.coins.push({m, mat, k, lost, x, z, g, a});}
  S.TS = [S.l20, ...S.steps.map(q => q[2])].map(l2 => cardTex(S.l1, l2, '100 €', false)); S.T1 = cardTex(S.l1, S.steps[S.steps.length - 1][2], S.r, true);
  S.cm = M(0xffffff, {map: S.TS[0], rough: 0.9});
  S.cardM = new THREE.Mesh(new THREE.BoxGeometry(0.29, 0.0012, 0.085), [M(0xfbfaf6), M(0xfbfaf6), S.cm, M(0xfbfaf6), M(0xfbfaf6), M(0xfbfaf6)]);
  S.cardM.position.set(S.x, 0.0006, GZ + TRAY / 2 + 0.06); S.cardM.castShadow = S.cardM.receiveShadow = true; scene.add(S.cardM);
}
const REDMAT = M(0xffffff, {map: CTR, metal: 0.15, rough: 0.45});

// ------------------------------------------------------------------ Kamera (von oben, x/z = Mitte des Bildes, h = Höhe, rot = Drehung um die Senkrechte)
const SZ = GZ + 0.062, PULL = 48.35, CARD_B = GZ + TRAY / 2 + 0.06 + 0.0425;   // PULL: Rückfahrt auf den ganzen Tisch, CARD_B: Unterkante der Karten   // Bildmitte an den Münzfeldern: Brett oben bei 22 %, Karte unten bei 75 % des Bildes, der Kassenbon liegt knapp über dem Bildrand
const KEYS = [[0, 0.0, 0.1, 5.65, 0], [6.0, 0.0, 0.1, 5.35, 0], [6.85, 0.0, 0.1, 5.35, 0], [9.2, BON.x, BON.z + 0.0216, 1.5, 0.07], [18.95, BON.x, BON.z + 0.0136, 1.42, 0.055],
  [20.9, -0.42, SZ, 2.15, -0.035], [24.8, -0.42, SZ, 2.09, -0.035], [26.55, 0.0, SZ, 2.15, 0.03], [37.95, 0.0, SZ, 2.08, 0.03],
  [39.65, 0.42, SZ, 2.15, -0.03], [48.35, 0.42, SZ, 2.08, -0.03], [51.4, 0.0, 0.42, 8.5, 0], [END_V + 0.2, 0.0, 0.42, 8.85, 0]];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const a = KEYS[i], b = KEYS[i + 1], u = eio(seg(v, a[0], b[0]));
  const x = lerp(a[1], b[1], u), lh = lerp(Math.log(a[3]), Math.log(b[3]), u), h = Math.exp(lh), r = lerp(a[4], b[4], u); let z = lerp(a[2], b[2], u);
  if (a[0] === PULL) {const Vh = 2 * Math.tan(11 * PI / 180), pin = hh => CARD_B - 0.25 * Vh * hh; z = pin(h) + lerp(a[2] - pin(a[3]), b[2] - pin(b[3]), u);}
  cam.position.set(x, h, z + 0.0001); cam.up.set(Math.sin(r), 0, -Math.cos(r)); cam.lookAt(x, 0, z);}

// ------------------------------------------------------------------ Texte im Bild
const wordsN = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBG = [['Dieser Einkauf kostet heute 100 Euro.', 6], ['In zehn Jahren bekommst du', 5], ['für 100 Euro nur noch das hier.', 7], ['Denn die Preise steigen fast jedes Jahr.', 7],
  ['Die Europäische Zentralbank', 3], ['peilt sogar zwei Prozent pro Jahr an.', 7], ['Das klingt nach wenig.', 4], ['Aber nach zehn Jahren kostet derselbe Einkauf', 7], ['fast 122 Euro.', 3],
  ['Oder andersherum:', 2], ['Deine 100 Euro sind dann', 5], ['nur noch 82 Euro wert.', 5], ['Und das ist keine Theorie.', 5], ['Von 2015 bis 2025', 4], ['sind die Preise in Deutschland', 5],
  ['um 29 Prozent gestiegen.', 4], ['100 Euro von damals waren am Ende', 7], ['nur noch gut 77 Euro wert.', 6], ['2022 lag die Inflation sogar', 5], ['bei 6,9 Prozent.', 5],
  ['Bliebe sie zehn Jahre so hoch,', 6], ['wären deine 100 Euro', 4], ['nur noch 51 Euro wert.', 5], ['Geld, das ohne Zinsen auf dem Konto liegt,', 8], ['verliert also jedes Jahr ein Stück an Wert.', 8],
  ['Was ist bei dir in den letzten Jahren', 8], ['am meisten teurer geworden?', 4]];
const SUBS = []; {let i = 0; SUBG.forEach(([s, n]) => {SUBS.push([wordsN[i].start - 0.05, wordsN[i + n - 1].end + 0.25, s]); i += n;}); if (i !== wordsN.length) console.log('LOG Wortzahl passt nicht', i, wordsN.length); for (let k = 0; k < SUBS.length - 1; k++) SUBS[k][1] = Math.min(SUBS[k][1], SUBS[k + 1][0]);}
const TITLES = [[-1, 3.25, 'So viel ist dein Geld<br>in 10 Jahren noch wert'], [53.35, OUT0, 'Was ist bei dir am meisten<br>teurer geworden?']];
const NUMS = [[3.3, 6.75, '100 €', 'kostet dieser Einkauf heute'], [11.35, 14.85, '2 %', 'pro Jahr: das Inflationsziel der EZB'], [17.6, 19.75, '122 €', 'kostet derselbe Einkauf nach 10 Jahren'],
  [22.7, 24.8, '82 €', 'sind deine 100 € dann noch wert'], [31.1, 33.4, '+29 %', 'Preise in Deutschland von 2015 bis 2025'], [36.1, 37.95, '77 €', 'waren 100 € von 2015 im Jahr 2025 noch wert'],
  [40.8, 44.5, '6,9 %', 'Inflation in Deutschland 2022'], [46.35, 48.3, '51 €', 'nach 10 Jahren mit 6,9 % pro Jahr']];
const SRC = 'Quellen: Statistisches Bundesamt (Verbraucherpreisindex 2015–2025, Inflation 2022: 6,9 %), EZB (Inflationsziel 2 %) · eigene Rechnung · Modell vereinfacht';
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
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2e2718'); bg.addColorStop(0.55, '#1d180e'); bg.addColorStop(1, '#080705');   // warmes Dunkel statt Violett, sonst wird das gelbe Papier schlammig
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(14,11,6,${0.4 * f})`); g.addColorStop(1, 'rgba(14,11,6,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = REDS; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = REDS; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ das Bild zur Stimm-Zeit v
const TICKS = [11.75, ...[...Array(9).keys()].map(i => 15.0 + i * 0.33)];   // Jahr 2027 auf „pro Jahr“, 2028 bis 2036 ab „nach zehn Jahren“ (2036 bei 17,64 s)
const OUTT = 5.55;   // Kaffee, Wein und Käse werden auf „nur noch das hier“ nach rechts aus dem Bild gezogen
function setT(v) {camAt(v); BOARD.visible = v >= BOARD_ON;
  for (const G of GONE) {const t0 = OUTT + G.k * 0.12, lift = sm(seg(v, t0, t0 + 0.16)), u = eio(seg(v, t0 + 0.1, t0 + 0.72));
    G.P.position.set(G.x + u * 0.75, lift * 0.1, G.z); G.P.visible = u < 1; G.g.material.opacity = sm(seg(v, t0 + 0.3, t0 + 0.6));}
  {const k = TICKS.filter(t => v >= t).length; if (bonTop.map !== BONT[k]) {bonTop.map = BONT[k]; bonTop.needsUpdate = true;}
    const tk = TICKS[k - 1], b = k > 0 ? Math.sin(PI * seg(v, tk, tk + 0.18)) * 0.025 : 0; bon.scale.set(1 + b, 1, 1 + b);}
  for (const S of STN) {
    const cp = popIn(v, S.card, 0.4), rb = Math.sin(PI * seg(v, S.res, S.res + 0.3)) * 0.08; S.cardM.visible = cp > 0.01; S.cardM.scale.set(Math.max(1e-3, cp) * (1 + rb), 1, Math.max(1e-3, cp) * (1 + rb));
    const want = v >= S.res + 0.15 ? S.T1 : S.TS[S.steps.filter(q => v >= q[0]).length]; if (S.cm.map !== want) {S.cm.map = want; S.cm.needsUpdate = true;}
    for (const c of S.coins) {if (!c.lost) continue;
      const a = c.a, p = seg(v, a, a + 0.24), g0 = S.tg + c.k * S.dtg, u = seg(v, g0, g0 + 0.3);
      c.m.material[1] = p >= 0.5 ? REDMAT : c.mat[1];
      const s = (1 + 0.2 * Math.sin(PI * p)) * (1 - ei(u)); c.m.visible = u < 1; c.m.scale.set(Math.max(1e-3, s), 1, Math.max(1e-3, s)); c.m.position.y = TH + CH / 2 + 0.012 * Math.sin(PI * p) + 0.02 * sm(u);
      c.g.material.opacity = sm(seg(v, g0 + 0.12, g0 + 0.38));}}
  overlays(v); outro(v);}
window.setT = setT;
// Prüfung: Grundflächen der Artikel dürfen sich nicht überschneiden (Abstand in m, negativ = Überschneidung)
window.CHECK = () => {const bx = [...ITEMS, bon, ...STN.flatMap(S => [S.tray, S.cardM])].map(o => {o.updateMatrixWorld(true); return new THREE.Box3().setFromObject(o);}), out = [];
  for (let i = 0; i < bx.length; i++) for (let j = i + 1; j < bx.length; j++) {const a = bx[i], b = bx[j], dx = Math.max(a.min.x - b.max.x, b.min.x - a.max.x), dz = Math.max(a.min.z - b.max.z, b.min.z - a.max.z), d = Math.max(dx, dz); if (d < 0.02) out.push([i, j, +d.toFixed(3)]);}
  return out;};
window.TOTAL = Math.round((END_V + VO) * 30);
const FPSQ = +(Q.get('fps') || 30);
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
const q0 = Q.get('t'); window.renderFrame(Math.round(((q0 != null ? +q0 : 0) + VO) * FPSQ));
window.ready = true;
