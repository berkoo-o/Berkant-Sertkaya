// „Siegmunds 100-Tage-Plan“ als weißes Architekturmodell (Stil 1 überarbeitet, gewählt am 10.12.2026), erzählt zu Toms Stimme (Take 2).
// Stationen in einer Reihe: Landtag mit Punkteplan und Kalender dahinter, Staatskanzlei mit Ministerien, Haushalt (Waage, Koffer), Funkturm und Bund.
// Blau für die 39 AfD-Sitze, die „39“ und die 39 Spielsteine, die übrigen 44 Sitze und Steine in den Farben ihrer Fraktionen (Wunsch vom 10.12.2026: „mehr Farbe“).
// Kräftiges Rot nur für den Stift, der zwei Punkte abhakt (die SPD bekommt ein gedämpftes Ziegelrot). Kein Logo unten links.
// Einstieg seit 11.12.2026: zuerst die Frage „Kann der erste AfD-Ministerpräsident …“, dann „Zehn Punkte, hundert Tage …“ (Ton: voice/voice_v3.wav, Einstieg am 11.12.2026 neu gesprochen).
// v = Stimm-Zeit (voice/words.json). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
import {THREE, setup, canvasTex, T, V3, PI, R, rbox, boxPts, winDraw} from './common.js';
import {buildHall, ITEMS} from './hc.js';
import {AFD, AFDS, label, pen, figure} from './x.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eo = u => 1 - Math.pow(1 - u, 3);
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const OUT0 = 90.45, END_V = 93.45;

// ------------------------------------------------------------------ Szene und Licht (wie stiltest.html?s=11)
const {renderer, scene, cam, key} = setup({exposure: 0.92, env: 0.18, key: 4.2, hemi: 0.3, sky: 0xeef2ff, ground: 0x9a8c74, shadowR: 3, keyCol: 0xffe1bd});
cam.near = 1.0; cam.far = 250; cam.updateProjectionMatrix();   // mehr Tiefenauflösung: dünne Beschriftungen (Kalender, Tafel) flimmerten auf der Grafikkarte
key.position.set(-7, 6.5, 4.5); key.target.position.set(5.5, 0, -0.8); Object.assign(key.shadow.camera, {left: -10, right: 10, top: 6, bottom: -6, far: 40});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.5, 60, w / 2, h * 0.5, h * 0.72);
  gr.addColorStop(0, '#f2efe9'); gr.addColorStop(0.5, '#dcd6cb'); gr.addColorStop(1, '#a9a093'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const plaster = (c = 0xf4f2ee, r = 0.9) => new THREE.MeshStandardMaterial({color: c, roughness: r});
const W0 = plaster(0xf6f4f0), W1 = plaster(0xeceae4), acryl = new THREE.MeshPhysicalMaterial({color: 0xe8f0f4, roughness: 0.08, transmission: 0.85, thickness: 0.02, transparent: true, opacity: 0.45});
const WHITE = new THREE.Color(0xfbfaf7), BLUE = new THREE.Color(AFD);
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
const grp = (x = 0, y = 0, z = 0, p = scene) => {const g = new THREE.Group(); g.position.set(x, y, z); p.add(g); return g;};
// Sockel aus Birkensperrholz mit sichtbaren Schichten an der Kante
const birch = canvasTex(1024, 1024, (g, w, h) => {g.fillStyle = '#dcc49c'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 260; i++) {g.strokeStyle = `rgba(${150 + R() * 40},${110 + R() * 30},${70 + R() * 20},${0.05 + R() * 0.09})`; g.lineWidth = 1 + R() * 3; const y = R() * h; g.beginPath(); g.moveTo(0, y);
    for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.01 + i) * 6 + (R() - 0.5) * 3); g.stroke();}}, {rep: [4, 1.2]});
const ply = canvasTex(256, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#d9c39c' : '#c9ae82'; g.fillRect(0, i * h / 8, w, h / 8);}}, {rep: [30, 1]});
const PX0 = -3.1, PX1 = 13.4, PZ0 = -4.0, PZ1 = 1.75, side = new THREE.MeshStandardMaterial({map: ply, roughness: 0.8}), top = new THREE.MeshStandardMaterial({map: birch, roughness: 0.75});
add(new THREE.BoxGeometry(PX1 - PX0, 0.18, PZ1 - PZ0), [side, side, top, side, side, side], (PX0 + PX1) / 2, -0.09, (PZ0 + PZ1) / 2);
for (const [x0, x1, z0, z1] of [[2.95, 4.1, -3.8, 0.75], [6.65, 7.3, -3.8, 0.75], [10.1, 10.85, -3.8, 0.75]]) add(rbox(x1 - x0, 0.014, z1 - z0, 0.006), plaster(0xbfe2a0, 1), (x0 + x1) / 2, 0.007, (z0 + z1) / 2);
add(rbox(PX1 - PX0 - 0.3, 0.01, 0.62, 0.004), plaster(0xf5f2ec, 0.95), (PX0 + PX1) / 2, 0.005, 1.38);
{const sh = new THREE.Mesh(new THREE.PlaneGeometry(40, 20), new THREE.ShadowMaterial({opacity: 0.18})); sh.rotation.x = -PI / 2; sh.position.y = -0.18; sh.receiveShadow = true; scene.add(sh);}
const FLOOR = [], _lp = new THREE.Vector3();
const floorLabel = (s, x, z = 1.38, wd = 1.6) => {const l = label(s, '#4a4640', wd, {ar: 9}); l.rotation.x = -PI / 2; l.position.set(x, 0.012, z); scene.add(l); FLOOR.push(l); return l;};
// Bodenschilder nur zeigen, solange sie ganz im Bild und über dem Untertitel liegen; am Rand weich ausblenden (nie angeschnitten)
function updLabels() {for (const l of FLOOR) {const g = l.geometry.parameters; let m = 1e9; l.updateMatrixWorld();
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {_lp.set(sx * g.width / 2, sy * g.height / 2, 0).applyMatrix4(l.matrixWorld).project(cam);
    const x = (_lp.x + 1) / 2 * W, y = (1 - _lp.y) / 2 * H; m = Math.min(m, x - 40, 1040 - x, y - 180, 1440 - y, _lp.z < 1 ? 1e9 : -1);}
  l.material.opacity = sm(clamp(m / 70)); l.visible = l.material.opacity > 0.002;}}
const tree = (x, z, s = 1) => {add(new THREE.CylinderGeometry(0.014 * s, 0.02 * s, 0.3 * s, 8), plaster(0x9c8f7c), x, 0.15 * s, z);
  const c = add(new THREE.IcosahedronGeometry(0.15 * s, 1), plaster(0xa8d78a, 1), x, 0.36 * s, z); c.scale.y = 1.25; c.rotation.y = R() * 3;};
const DRESS = [0xf2c46d, 0x9fd6c6, 0xf3a98a, 0xc9b6e8, 0xe9d7a8, 0x8fc7a8, 0xf0b8c8, 0xa9c9e8].map(c => plaster(c, 0.8));
const person = (x, z, ry = 0, s = 0.42, p = scene, body = W0) => {const f = figure(body, W0, 0); f.position.set(x, 0, z); f.rotation.y = ry; f.scale.setScalar(s); p.add(f); return f;};

// ------------------------------------------------------------------ Station 1: Landtag
const P = {plinth: false, faceShadow: false, step: plaster(0xf2f0eb), desk: plaster(0xffffff, 0.85), seatA: plaster(0xfbfaf7, 0.6), seatB: plaster(0xfbfaf7, 0.6), presid: plaster(0xeeebe5),
  boardFrame: W0, boardMat: t => new THREE.MeshBasicMaterial({map: t}), boardC: {bg: '#fff', ink: '#000', box: '#000', line: '#000'},
  calBody: W0, calMat: t => new THREE.MeshBasicMaterial({map: t}), calC: {bg: '#fff', top: '#000', topInk: '#fff', ink: '#000'}, pen: W0, labelCol: '#000', labelMat: t => new THREE.MeshBasicMaterial({map: t})};
const hall = buildHall(scene, P); hall.board.visible = hall.cal.visible = false; hall.root.traverse(o => {if (o.userData.noEdge) o.visible = false;});
// jeder AfD-Sitz bekommt ein eigenes Material, damit die 39 im Hook nacheinander blau werden (von rechts nach links)
const AFDSEATS = hall.seats.filter(s => s.afd).sort((p, q) => p.a - q.a);
for (const s of AFDSEATS) {s.mat = plaster(0xfbfaf7, 0.6); s.mat.emissive = new THREE.Color(AFD); s.mat.emissiveIntensity = 0; s.mesh.children.forEach(m => m.material = s.mat);}
// die übrigen 44 Sitze in den Farben der Fraktionen, von der AfD aus nach links: CDU, BSW, SPD, Grüne, Linke (Sitzordnung vereinfacht)
const PARTIES = [['CDU', 15, '#3b3b44'], ['BSW', 5, '#7d2c68'], ['SPD', 8, '#d1544c'], ['Grüne', 8, '#5bb03d'], ['Linke', 8, '#d63d90']];
const PCSS = PARTIES.flatMap(([, n, c]) => Array(n).fill(c));
{const mats = {}; hall.seats.filter(s => !s.afd).sort((p, q) => p.a - q.a).forEach((s, k) => {const m = mats[PCSS[k]] ??= plaster(new THREE.Color(PCSS[k]).getHex(), 0.6); s.mesh.children.forEach(q => q.material = m);});}
const HX = 2.68, HZ0 = -2.78, HZ1 = 1.0, HH = 0.62;
const wall = (x0, z0, x1, z1) => {const L = Math.hypot(x1 - x0, z1 - z0), n = Math.round(L / 0.36), ry = Math.atan2(-(z1 - z0), x1 - x0);
  for (let i = 0; i <= n; i++) {const u = i / n; const p = add(new THREE.BoxGeometry(0.07, HH, 0.07), W0, x0 + (x1 - x0) * u, HH / 2, z0 + (z1 - z0) * u); p.rotation.y = ry;}
  const g = add(new THREE.BoxGeometry(L + 0.07, 0.06, 0.09), W0, (x0 + x1) / 2, HH + 0.03, (z0 + z1) / 2); g.rotation.y = ry;
  const s = add(new THREE.BoxGeometry(L, 0.05, 0.09), W1, (x0 + x1) / 2, 0.025, (z0 + z1) / 2); s.rotation.y = ry;
  const a = new THREE.Mesh(new THREE.BoxGeometry(L, HH - 0.05, 0.012), acryl); a.position.set((x0 + x1) / 2, HH / 2 + 0.02, (z0 + z1) / 2); a.rotation.y = ry; scene.add(a);};
wall(-HX, HZ0, HX, HZ0); wall(-HX, HZ0, -HX, HZ1); wall(HX, HZ0, HX, HZ1);
add(new THREE.BoxGeometry(2 * HX - 0.2, 0.22, 0.3), W1, 0, 0.11, HZ0 + 0.2);
{const rail = new THREE.Mesh(new THREE.BoxGeometry(2 * HX - 0.2, 0.08, 0.01), acryl); rail.position.set(0, 0.26, HZ0 + 0.35); scene.add(rail);}
for (let i = 0; i < 9; i++) {const f = person(-2.1 + i * 0.52 + (R() - 0.5) * 0.12, HZ0 + 0.2, 0, 0.32, scene, DRESS[i % 8]); f.position.y = 0.22;}
// Regierungsbank links vorn; bei „regiert“ tritt das Kabinett hinter die Stühle
add(rbox(0.95, 0.06, 0.22, 0.015), W1, -1.45, 0.03, 0.5); add(rbox(0.95, 0.03, 0.1, 0.008), plaster(0xffffff, 0.85), -1.45, 0.1, 0.42);
const GOV = [];
for (let i = 0; i < 8; i++) {const x = -1.85 + i * 0.115; add(rbox(0.085, 0.028, 0.075, 0.01), W0, x, 0.095, 0.52); add(rbox(0.085, 0.085, 0.02, 0.008), W0, x, 0.135, 0.565);
  GOV.push(person(x, 0.665, PI / 2, 0.3));}
person(0, 0.4, PI, 0.42); [[-2.3, 1.45, 0.4], [-2.05, 1.55, -0.5], [2.4, 1.5, 0.2], [3.5, 1.3, 1.4], [6.9, 1.5, -1.2], [7.1, 1.35, 1.9], [9.9, 1.45, 1.3], [10.6, 1.5, -0.4]].forEach(([x, z, ry], i) => person(x, z, ry, 0.42, scene, DRESS[(i * 3 + 1) % 8]));


// ------------------------------------------------------------------ Punkteplan und Kalender hinter dem Landtag
const S2 = 0.95, BW = 1024, BH = 1300, BY0 = 250, BDY = (BH - BY0 - 60) / 10;
const bd = grp(S2, 0.3, -3.45); bd.rotation.x = -0.12; bd.scale.setScalar(0.92);
add(rbox(1.5, 1.92, 0.05, 0.02), W0, 0, 1.12, 0, bd);
const BT = canvasTex(BW, BH, () => {}), BG = BT.image.getContext('2d');
{const bf = new THREE.Mesh(new THREE.PlaneGeometry(1.44, 1.84), new THREE.MeshStandardMaterial({map: BT, roughness: 0.9})); bf.material.polygonOffset = true; bf.material.polygonOffsetFactor = -4; bf.material.polygonOffsetUnits = -4; bf.position.set(0, 1.12, 0.029); bf.receiveShadow = true; bd.add(bf);}
for (const x of [-0.6, 0.6]) add(rbox(0.05, 1.5, 0.05, 0.01), W1, x, 0.45, -0.05, bd);
add(rbox(1.5, 0.04, 0.13, 0.012), W0, 0, 0.15, 0.06, bd);
const RP = pen(new THREE.MeshStandardMaterial({color: 0xE01E2B, roughness: 0.4}), plaster(0x222222, 0.5)); bd.add(RP);
// Kästchen i in Tafel-Koordinaten, Haken als Linienzug (Pixel relativ zur Kästchenmitte)
const boxY = i => BY0 + i * BDY + BDY / 2, BOXX = 86, TICK = [[-17, 0], [-5, 15], [24, -24]];
const TL = [Math.hypot(12, 15), Math.hypot(29, 39)], TLS = TL[0] + TL[1];
const pxToLocal = (px, py, z = 0.027) => V3((px / BW - 0.5) * 1.44, 1.12 + (0.5 - py / BH) * 1.84, z);
const tickPt = (i, p) => {const d = p * TLS, k = d < TL[0] ? 0 : 1, u = k ? (d - TL[0]) / TL[1] : d / TL[0], a = TICK[k], b = TICK[k + 1]; return [BOXX + lerp(a[0], b[0], u), boxY(i) + lerp(a[1], b[1], u)];};
let boardKey = '';
function drawBoard(rev, hi, tk) {const k = rev.map(x => x.toFixed(2)).join() + '|' + hi.map(x => x.toFixed(2)).join() + '|' + tk.map(x => x.toFixed(3)).join(); if (k === boardKey) return; boardKey = k;
  const g = BG; g.fillStyle = '#fbfaf7'; g.fillRect(0, 0, BW, BH); T(g, '100-Tage-Programm', 60, 92, '800 66px "Inter Tight"', '#2a2a30', 'left');
  g.fillStyle = 'rgba(0,0,0,.12)'; g.fillRect(60, 160, BW - 120, 4);
  ITEMS.forEach((s, i) => {const y = boxY(i), a = rev[i]; if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate((1 - eo(a)) * 40, 0);
    if (hi[i] > 0) {g.fillStyle = `rgba(247,228,150,${0.95 * hi[i]})`; g.beginPath(); g.roundRect(40, y - 44, BW - 80, 88, 16); g.fill();}
    g.strokeStyle = '#4a4a52'; g.lineWidth = 6; g.beginPath(); g.roundRect(60, y - 26, 52, 52, 8); g.stroke();
    g.font = '500 44px Poppins'; const fs = Math.min(44, Math.floor(44 * 820 / g.measureText(s).width)); T(g, s, 140, y + 2, `500 ${fs}px Poppins`, '#2a2a30', 'left'); g.fillStyle = 'rgba(0,0,0,.08)'; g.fillRect(60, y + BDY / 2 - 2, BW - 120, 3); g.restore();});
  [6, 7].forEach((i, j) => {const p = tk[j]; if (p <= 0) return; g.save(); g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.lineCap = g.lineJoin = 'round'; g.beginPath();
    g.moveTo(BOXX + TICK[0][0], boxY(i) + TICK[0][1]); const d = p * TLS; if (d > TL[0]) g.lineTo(BOXX + TICK[1][0], boxY(i) + TICK[1][1]); const q = tickPt(i, p); g.lineTo(q[0], q[1]); g.stroke(); g.restore();});
  BT.needsUpdate = true;}
// Kalender „100 Tage“ auf einem Sockel links hinter dem Saal; im Hook zählt er hoch
add(rbox(0.86, 0.5, 0.4, 0.02), W1, -1.45, 0.25, -3.3);
const CT = canvasTex(700, 820, () => {}), CG = CT.image.getContext('2d'); let calKey = null;
function drawCal(n) {if (n === calKey) return; calKey = n; const g = CG, w = 700, h = 820; g.fillStyle = '#fbfaf7'; g.fillRect(0, 0, w, h); g.fillStyle = AFDS; g.fillRect(0, 0, w, h * 0.22);
  T(g, 'TAGE', w / 2, h * 0.115, '700 64px Poppins', '#ffffff'); if (n !== '') T(g, n, w / 2, h * 0.6, `800 ${Math.round(w * 0.42)}px "Inter Tight"`, '#2a2a30');
  g.fillStyle = '#c9c3b8'; for (const x of [0.3, 0.7]) {g.beginPath(); g.arc(w * x, h * 0.03, 14, 0, PI * 2); g.fill();} CT.needsUpdate = true;}
{const c = grp(-1.45, 0.5, -3.3); c.rotation.set(-0.2, 0.12, 0); add(rbox(0.78, 0.92, 0.22, 0.03), W0, 0, 0.46, 0, c);
 const f = new THREE.Mesh(new THREE.PlaneGeometry(0.74, 0.87), new THREE.MeshStandardMaterial({map: CT, roughness: 0.9})); f.material.polygonOffset = true; f.material.polygonOffsetFactor = -4; f.material.polygonOffsetUnits = -4; f.position.set(0, 0.46, 0.117); c.add(f);}

// ------------------------------------------------------------------ Station 2: Staatskanzlei mit Ministerien und Kabinettstisch
const S3 = 5.4, wt = canvasTex(512, 256, winDraw('#f6f4f0', '#dedad2', 8, 3), {}), wt2 = canvasTex(256, 256, winDraw('#f6f4f0', '#dedad2', 3, 4));
{const sk = add(rbox(2.1, 0.62, 0.8, 0.02), [W0], S3, 0.31, -2.2); sk.material = [new THREE.MeshStandardMaterial({map: wt, roughness: 0.9})];}
add(rbox(2.2, 0.05, 0.9, 0.015), W1, S3, 0.645, -2.2);
for (let i = 0; i < 6; i++) add(new THREE.CylinderGeometry(0.03, 0.03, 0.5, 14), W0, S3 - 0.6 + i * 0.24, 0.25, -1.72);
add(rbox(1.5, 0.04, 0.2, 0.01), W1, S3, 0.52, -1.7);
{const t = label('STAATSKANZLEI', '#4a4640', 0.9, {ar: 9}); t.position.set(S3, 0.72, -2.2); t.rotation.x = -0.6; scene.add(t);}
const MIN = [], MX = i => S3 - 0.94 + i * 0.27, GONE = 4;
{const mm = new THREE.MeshStandardMaterial({map: wt2, roughness: 0.9});
 for (let i = 0; i < 8; i++) {const g = grp(MX(i), 0, -0.95); add(rbox(0.21, 0.34, 0.24, 0.012), mm, 0, 0.17, 0, g); add(rbox(0.23, 0.025, 0.26, 0.008), W1, 0, 0.352, 0, g); MIN.push(g);}}
add(rbox(0.8, 0.035, 0.34, 0.012), plaster(0xffffff, 0.85), S3, 0.13, 0.25);
for (const x of [-0.3, 0.3]) add(new THREE.BoxGeometry(0.04, 0.11, 0.28), W1, S3 + x, 0.055, 0.25);
for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {const x = S3 - 0.3 + i * 0.2, z = 0.25 + s * 0.26; add(rbox(0.085, 0.028, 0.075, 0.01), W0, x, 0.06, z); add(rbox(0.085, 0.085, 0.02, 0.008), W0, x, 0.1, z + s * 0.045);}
for (let i = 0; i < 3; i++) {const p = add(new THREE.BoxGeometry(0.1, 0.003, 0.13), plaster(0xffffff, 0.8), S3 - 0.22 + i * 0.22, 0.149, 0.25); p.rotation.y = (R() - 0.5) * 0.4;}
floorLabel('Staatskanzlei', S3, 1.38, 1.3);

// ------------------------------------------------------------------ Station 3: Haushalt (Waage 39 gegen 44, Koffer 2027, Führerschein, Sanduhr)
const S4 = 8.45, PY = 1.0, HL = 0.7, BZ = -0.9;
add(rbox(0.6, 0.06, 0.34, 0.02), W1, S4, 0.03, BZ); add(new THREE.CylinderGeometry(0.025, 0.035, PY - 0.06, 20), W0, S4, 0.06 + (PY - 0.06) / 2, BZ);
const beam = grp(S4, PY, BZ); add(new THREE.BoxGeometry(2 * HL, 0.035, 0.04), W0, 0, 0, 0, beam); add(new THREE.SphereGeometry(0.04, 20, 12), W0, 0, 0.01, 0, beam);
const chip = new THREE.CylinderGeometry(0.053, 0.053, 0.014, 28), PANS = [];
[-1, 1].forEach((s, j) => {const hg = grp(0, 0, BZ); const py = -0.6;
  for (let i = 0; i < 3; i++) {const a = i * PI * 2 / 3 + PI / 6, p = V3(Math.cos(a) * 0.25, py + 0.02, Math.sin(a) * 0.25), l = p.length();
    const c = add(new THREE.CylinderGeometry(0.004, 0.004, l, 6), plaster(0xbdb7ad), p.x / 2, p.y / 2, p.z / 2, hg); c.quaternion.setFromUnitVectors(V3(0, 1, 0), p.clone().normalize());}
  add(new THREE.CylinderGeometry(0.28, 0.24, 0.03, 40), W0, 0, py, 0, hg);
  const n = j ? 44 : 39, ns = 3, pos = [90, 210, 330].map(d => [Math.cos(d * PI / 180) * 0.095, Math.sin(d * PI / 180) * 0.095]);   // Stapel zwischen den drei Schnüren (30°, 150°, 270°), damit keine Schnur durch einen Stapel läuft
  const m1 = j ? plaster(0xfbfaf7, 0.6) : plaster(AFD, 0.5), m2 = j ? plaster(0xe6e2da, 0.6) : plaster(0x167fc4, 0.5), chips = [];
  const pm = {}, pmat = (c, k) => pm[c + k] ??= plaster(new THREE.Color(c).multiplyScalar(k ? 0.86 : 1).getHex(), 0.55);
  for (let i = 0; i < n; i++) {const st = i % ns, lv = Math.floor(i / ns); chips.push(add(chip, j ? pmat(PCSS[i], lv % 2) : lv % 2 ? m1 : m2, pos[st][0], py + 0.022 + lv * 0.0155, pos[st][1], hg));}
  PANS.push({s, hg, chips});});
// Wippe: einfache gedämpfte Schwingung, vorab berechnet (Neigung folgt dem Gewicht, pendelt einmal nach)
const chipT = (j, i) => j ? 49.75 + i * (1.75 / 44) : 47.0 + i * (1.6 / 39), chipS = (v, j, i) => back(seg(v, chipT(j, i), chipT(j, i) + 0.16));
const TILT = (() => {const out = [], dt = 1 / 240; let a = 0, w = 0; for (let v = 40; v <= 95; v += dt) {let nb = 0, nw = 0; for (let i = 0; i < 39; i++) nb += chipS(v, 0, i) > 0.5 ? 1 : 0; for (let i = 0; i < 44; i++) nw += chipS(v, 1, i) > 0.5 ? 1 : 0;
  const tgt = 0.11 * Math.tanh((nw - nb) / 4.5); w += ((tgt - a) * 34 - w * 4.2) * dt; a += w * dt; out.push(a);} return v => out[clamp(Math.round((v - 40) * 240), 0, out.length - 1)] ?? 0;})();
// Koffer mit Schloss und Anhänger „2027“, Führerscheinkarte, Sanduhr (erscheint bei „müssen warten“)
const KF = grp(S4 + 1.15, 0, -0.55); KF.rotation.y = -0.4;
add(rbox(0.56, 0.38, 0.16, 0.03), plaster(0xd8b289, 0.75), 0, 0.19, 0, KF); add(new THREE.TorusGeometry(0.06, 0.014, 10, 24, PI), plaster(0x8f6a48, 0.6), 0, 0.38, 0, KF);
const LOCK = grp(0, 0.27, 0.095, KF); add(rbox(0.09, 0.075, 0.03, 0.01), plaster(0xbfb9ae, 0.4), 0, -0.05, 0, LOCK); {const sh = add(new THREE.TorusGeometry(0.03, 0.007, 8, 20, PI), plaster(0x9e988d, 0.35), 0, -0.012, 0, LOCK);}
{const tg = label('2027', '#4a4640', 0.16, {ar: 2.2, bg: '#ffffff'}); tg.position.set(0.0, 0.1, 0.087); KF.add(tg);}
const CARD = add(rbox(0.3, 0.19, 0.012, 0.01), new THREE.MeshStandardMaterial({map: canvasTex(512, 320, (g, w, h) => {g.fillStyle = '#f3dfe3'; g.fillRect(0, 0, w, h); T(g, 'FÜHRERSCHEIN', w / 2, 70, '700 52px Poppins', '#6a5a60');
  g.fillStyle = '#e2c7cd'; g.fillRect(40, 120, 120, 150); for (let i = 0; i < 4; i++) g.fillRect(190, 130 + i * 36, 250 - i * 30, 14);}), roughness: 0.7}), -0.5, 0.1, 0.16, KF); CARD.rotation.set(-0.35, 0.35, 0);
const SAND = grp(0.46, 0, 0.2, KF), sandM = plaster(0xe2cfa4, 0.95);
{for (const y of [0.006, 0.204]) add(new THREE.CylinderGeometry(0.065, 0.065, 0.012, 28), W1, 0, y, 0, SAND);
 for (let i = 0; i < 3; i++) {const a = i * PI * 2 / 3; add(new THREE.CylinderGeometry(0.006, 0.006, 0.2, 8), W1, Math.cos(a) * 0.056, 0.105, Math.sin(a) * 0.056, SAND);}
 const gl = new THREE.MeshPhysicalMaterial({color: 0xf2f6f8, roughness: 0.05, transmission: 0.9, thickness: 0.01, transparent: true, opacity: 0.35, side: THREE.DoubleSide});
 const lo = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.092, 24, 1, true), gl); lo.position.y = 0.058; SAND.add(lo);
 const hi = new THREE.Mesh(new THREE.ConeGeometry(0.045, 0.092, 24, 1, true), gl); hi.position.y = 0.152; hi.rotation.x = PI; SAND.add(hi);}
const SANDT = add(new THREE.ConeGeometry(0.035, 0.07, 24), sandM, 0, 0.152, 0, SAND), SANDB = add(new THREE.ConeGeometry(0.04, 0.05, 24), sandM, 0, 0.037, 0, SAND);
SANDT.rotation.x = PI; SANDT.castShadow = SANDB.castShadow = false;
person(S4 - 0.95, 0.35, PI + 0.3);
floorLabel('Haushalt 2027', S4 + 0.2);

// ------------------------------------------------------------------ Station 4: Funkturm (MDR) mit Jahreskalender und Wegweiser zum Bund
const S5 = 12.2;
add(new THREE.CylinderGeometry(0.05, 0.085, 2.2, 24), W0, S5, 1.1, -1.6); add(new THREE.CylinderGeometry(0.2, 0.16, 0.16, 32), W0, S5, 1.72, -1.6);
add(new THREE.CylinderGeometry(0.23, 0.23, 0.03, 32), W1, S5, 1.81, -1.6); add(new THREE.CylinderGeometry(0.012, 0.02, 0.6, 10), W1, S5, 2.5, -1.6);
add(rbox(0.5, 0.05, 0.5, 0.015), W1, S5, 0.025, -1.6);
{const t = label('MDR', '#4a4640', 0.5, {ar: 2.6, bg: '#ffffff'}); t.position.set(S5, 0.32, -1.3); scene.add(t); add(rbox(0.52, 0.22, 0.03, 0.01), W1, S5, 0.32, -1.32);}
// Sendewellen am Turm (weiß, nur während der Rundfunk-Station)
const WAVES = [0, 1, 2].map(() => {const m = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 8, 64), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0, depthWrite: false}));
  m.rotation.x = PI / 2; m.position.set(S5, 2.62, -1.6); scene.add(m); return m;});
// Jahreskalender als Klapptafel: oben fest „JAHR“, darunter klappt die Jahreszahl über die waagerechte Mittelachse um (2026 → 2027 → 2028)
const YEARS = ['2026', '2027', '2028'].map(y => canvasTex(700, 640, (g, w, h) => {g.fillStyle = '#fbfaf7'; g.fillRect(0, 0, w, h); T(g, y, w / 2, h / 2 + 8, `800 ${Math.round(w * 0.36)}px "Inter Tight"`, '#2a2a30');
  g.fillStyle = 'rgba(0,0,0,.18)'; g.fillRect(0, h / 2 - 2, w, 4);}));
const half = (top, wd, ht) => {const g = new THREE.PlaneGeometry(wd, ht / 2), uv = g.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setY(i, top ? 0.5 + uv.getY(i) / 2 : uv.getY(i) / 2); return g;};
const YC = grp(S5 - 0.85, 0, -0.75); YC.rotation.set(-0.15, 0.3, 0); add(rbox(0.5, 0.58, 0.14, 0.02), W0, 0, 0.29, 0, YC);
const FW = 0.47, FH = 0.55, HB = FH * 0.22, DH = FH - HB, DY = 0.29 - FH / 2 + DH / 2, FZ = 0.076;
{const h = new THREE.Mesh(new THREE.PlaneGeometry(FW, HB), new THREE.MeshStandardMaterial({map: canvasTex(700, 180, (g, w, h) => {g.fillStyle = '#8c857b'; g.fillRect(0, 0, w, h); T(g, 'JAHR', w / 2, h / 2 + 3, '700 70px Poppins', '#ffffff');}), roughness: 0.9}));
 h.position.set(0, 0.29 + FH / 2 - HB / 2, FZ); YC.add(h);}
const ym = t => new THREE.MeshStandardMaterial({map: t, roughness: 0.9, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4});
const Y_TOP = new THREE.Mesh(half(true, FW, DH), ym(YEARS[0])), Y_BOT = new THREE.Mesh(half(false, FW, DH), ym(YEARS[0]));
Y_TOP.position.set(0, DY + DH / 4, FZ); Y_BOT.position.set(0, DY - DH / 4, FZ); YC.add(Y_TOP, Y_BOT);
const FLAP = grp(0, DY, FZ + 0.006, YC), F_FRONT = new THREE.Mesh(half(true, FW, DH), ym(YEARS[0])), F_BACK = new THREE.Mesh(half(false, FW, DH), ym(YEARS[1]));
F_FRONT.position.y = DH / 4; F_BACK.position.y = DH / 4; F_BACK.rotation.x = PI; FLAP.add(F_FRONT, F_BACK);
const FLIPS = [[69.95, 0], [70.55, 1]], FLIPD = 0.34;
// Wegweiser „Bundesgesetz“ mit zwei Anhängern (Abschiebungen, Arbeitspflicht), die beim Nennen sacht schwingen
const SP = grp(S5 + 0.55, 0, 0.1); SP.rotation.y = -0.35;
add(new THREE.CylinderGeometry(0.018, 0.018, 0.9, 12), W1, 0, 0.45, 0, SP);
{const ar = canvasTex(600, 140, (g, w, h) => {g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(0, 0); g.lineTo(w - 60, 0); g.lineTo(w, h / 2); g.lineTo(w - 60, h); g.lineTo(0, h); g.fill(); T(g, 'Bundesgesetz', (w - 60) / 2, h / 2 + 3, '700 62px Poppins', '#4a4640');});
 const am = new THREE.MeshStandardMaterial({map: ar, transparent: true, alphaTest: 0.5}); const a = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.15, 0.02), am); a.position.set(0.28, 0.8, 0.02); a.castShadow = true; SP.add(a);}
const TAGS = [['Abschiebungen', 0.15, 75.76], ['Arbeitspflicht', 0.44, 76.72]].map(([s, x, t]) => {const g = grp(x, 0.725, 0.02, SP);
  add(new THREE.CylinderGeometry(0.0025, 0.0025, 0.05, 6), plaster(0x9c968c), 0, -0.025, 0, g);
  const p = add(rbox(0.26, 0.08, 0.008, 0.008), W0, 0, -0.09, 0, g);
  const l = label(s, '#4a4640', 0.24, {ar: 3.4, font: '700 112px Poppins'}); l.position.set(0, -0.09, 0.0045); g.add(l); return {g, t};});
person(S5 - 0.2, 0.5, PI);
floorLabel('Rundfunk und Bund', S5);
// Modellflugzeug (Gips, ohne Logos), fliegt bei „Abschiebungen“ ruhig hinter dem Wegweiser vorbei; wirft keinen Schatten
const PLANE = grp(); PLANE.visible = false;
{const pm = plaster(0xf7f5f1, 0.85), pg = plaster(0xdcd8d0, 0.9), aq = (m, x, y, z, g, rz = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.rotation.z = rz; PLANE.add(o); return o;};
 aq(pm, 0, 0, 0, new THREE.CapsuleGeometry(0.046, 0.44, 8, 20), PI / 2);                      // Rumpf, Nase zeigt nach +x
 const wing = new THREE.Shape(); wing.moveTo(0.06, 0); wing.lineTo(-0.05, 0.27); wing.lineTo(-0.1, 0.27); wing.lineTo(-0.07, 0); wing.lineTo(-0.1, -0.27); wing.lineTo(-0.05, -0.27); wing.closePath();
 const wg = new THREE.ExtrudeGeometry(wing, {depth: 0.012, bevelEnabled: true, bevelSize: 0.004, bevelThickness: 0.004, bevelSegments: 2}); wg.rotateX(PI / 2);
 const wm = new THREE.Mesh(wg, pm); wm.position.set(0.02, -0.012, 0); PLANE.add(wm);
 const tail = new THREE.Shape(); tail.moveTo(0.02, 0); tail.lineTo(-0.035, 0.1); tail.lineTo(-0.065, 0.1); tail.lineTo(-0.05, 0); tail.lineTo(-0.065, -0.1); tail.lineTo(-0.035, -0.1); tail.closePath();
 const tg = new THREE.ExtrudeGeometry(tail, {depth: 0.008, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2}); tg.rotateX(PI / 2);
 const tm = new THREE.Mesh(tg, pm); tm.position.set(-0.2, 0.012, 0); PLANE.add(tm);
 const fin = new THREE.Shape(); fin.moveTo(0, 0); fin.lineTo(-0.075, 0.11); fin.lineTo(-0.105, 0.11); fin.lineTo(-0.085, 0); fin.closePath();
 const fg = new THREE.ExtrudeGeometry(fin, {depth: 0.008, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2}); fg.translate(0, 0, -0.004);
 const fm = new THREE.Mesh(fg, pg); fm.position.set(-0.16, 0.03, 0); PLANE.add(fm);
 for (const z of [-0.12, 0.12]) aq(pg, 0.06, -0.045, z, new THREE.CylinderGeometry(0.022, 0.019, 0.085, 16), PI / 2);   // Triebwerke unter den Flügeln
 for (let k = 0; k < 9; k++) for (const z of [-0.044, 0.044]) {const w_ = new THREE.Mesh(new THREE.CircleGeometry(0.0065, 10), plaster(0x9aa4ac, 0.5)); w_.position.set(0.15 - k * 0.032, 0.012, Math.sign(z) * 0.0455); w_.rotation.y = z > 0 ? 0 : PI; PLANE.add(w_);}
 PLANE.traverse(o => {if (o.isMesh) {o.castShadow = false; o.receiveShadow = false;}});}
PLANE.scale.setScalar(0.85);
const PL0 = 76.45, PL1 = 80.1;   // Flugzeit (Stimm-Zeit): „Abschiebungen“ @75,76, sichtbar ab der Ankunft der Kamera am Wegweiser
for (const [x, z, s] of [[-2.9, 0.9, 1], [-2.9, -3.7, 1.1], [3.2, -3.5, 1], [3.6, -2.4, 0.8], [3.35, -0.2, 0.9], [3.75, 0.45, 0.75], [6.9, -3.5, 1.05], [7.0, -2.2, 0.85], [6.95, 0.4, 0.75], [10.4, -3.4, 1], [10.5, -1.9, 0.85], [10.45, 0.5, 0.8], [13.1, 0.9, 0.9], [13.1, -3.6, 1]]) tree(x, z, s);
scene.traverse(o => {if (o.isMesh && o.material !== acryl && !o.material.transparent) {o.castShadow = true; o.receiveShadow = true;}});
PLANE.traverse(o => {if (o.isMesh) {o.castShadow = false; o.receiveShadow = false;}});   // Flugzeug ohne Schatten auf der Platte
for (const w of WAVES) w.castShadow = false; SANDT.castShadow = SANDB.castShadow = false;

// ------------------------------------------------------------------ Kamera: Bildausschnitte (fit) und Fahrplan
function fit(pts, az, el, band = {}) {const B = {x0: 60, x1: 1020, y0: 560, y1: 1385, ...band}, c = new THREE.PerspectiveCamera(26, W / H, 0.05, 80);
  const a = az * PI / 180, e = el * PI / 180, dir = V3(Math.cos(e) * Math.sin(a), Math.sin(e), Math.cos(e) * Math.cos(a)); let t = new THREE.Box3().setFromPoints(pts).getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 50; it++) {c.position.copy(t).addScaledVector(dir, d); c.lookAt(t); c.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(c), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(13 * PI / 180), right = V3(1, 0, 0).applyQuaternion(c.quaternion), up = V3(0, 1, 0).applyQuaternion(c.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {t, az, el, d};}
const wpt = (o, x, y, z) => {o.updateMatrixWorld(true); return V3(x, y, z).applyMatrix4(o.matrixWorld);};
const BOARD = [wpt(bd, -0.75, 0.16, 0.03), wpt(bd, 0.75, 0.16, 0.03), wpt(bd, -0.75, 2.08, 0.03), wpt(bd, 0.75, 2.08, 0.03)];
const CALP = [V3(-1.85, 0.5, -3.2), V3(-1.05, 0.5, -3.2), V3(-1.85, 1.45, -3.4), V3(-1.05, 1.45, -3.4)];
const HALL = boxPts(-2.35, 2.35, 0, 0.3, -2.75, 1.0);
const FS = {
  H0: [[...boxPts(-1.6, 2.35, 0, 0.3, -2.4, 0.7), ...BOARD.slice(2)], 10, 34, {x0: 20, x1: 1060, y0: 600, y1: 1400}],
  H: [[...HALL, ...BOARD.slice(2)], 6, 40, {x0: 30, x1: 1050, y0: 520, y1: 1390}],
  RB: [boxPts(-2.0, -0.9, 0, 0.25, 0.3, 0.75), -30, 30, {x0: 110, x1: 970, y0: 700, y1: 1320}],
  PB: [[...BOARD, ...CALP, V3(-1.9, 0.62, -2.8), V3(1.9, 0.62, -2.8)], 8, 18, {x0: 60, x1: 1020, y0: 560, y1: 1390}],
  BC: [BOARD, 0, 12, {x0: 70, x1: 1010, y0: 330, y1: 1392}],
  BC2: [BOARD.map(p => p.clone()), 2, 14, {x0: 50, x1: 1030, y0: 540, y1: 1395}],
  S3: [boxPts(S3 - 1.15, S3 + 1.15, 0, 0.7, -2.6, 0.5), -6, 27, {y0: 610, y1: 1390}],
  HB: [[...HALL, ...BOARD.slice(2)], 4, 38, {x0: 40, x1: 1040, y0: 690, y1: 1392}],
  BAL: [boxPts(S4 - 1.05, S4 + 1.05, 0, 1.08, BZ - 0.3, BZ + 0.3), -4, 16, {y0: 600, y1: 1390}],
  BAL2: [boxPts(S4 - 1.0, S4 + 1.0, 0.2, 1.08, BZ - 0.3, BZ + 0.3), 4, 18, {y0: 600, y1: 1390}],
  SUI: [boxPts(S4 + 0.45, S4 + 1.65, 0, 0.45, -0.85, -0.05), -18, 26, {x0: 90, x1: 990, y0: 620, y1: 1390}],
  SUI2: [boxPts(S4 + 0.47, S4 + 1.62, 0, 0.45, -0.8, -0.1), -10, 22, {x0: 70, x1: 1010, y0: 620, y1: 1390}],
  CARD: [boxPts(S4 + 0.45, S4 + 1.7, 0, 0.42, -0.85, -0.1), -8, 24, {x0: 80, x1: 1000, y0: 620, y1: 1390}],
  MDR: [[...boxPts(S5 - 1.15, S5 + 0.3, 0, 0.6, -1.85, -0.55), V3(S5, 2.85, -1.6), V3(S5 - 0.25, 1.8, -1.6), V3(S5 + 0.25, 1.8, -1.6), ...boxPts(S5 + 0.3, S5 + 1.1, 0.55, 0.95, -0.1, 0.35), V3(S5 + 0.55, 0, 0.1)], -20, 10, {x0: 70, x1: 1010, y0: 540, y1: 1390}],  // Wegweiser ganz im Bild (war am rechten Rand angeschnitten)
  CAL: [[...boxPts(S5 - 1.15, S5 - 0.55, 0, 0.6, -0.85, -0.65), V3(S5 - 0.25, 0.43, -1.3), V3(S5 + 0.25, 0.21, -1.3)], -14, 18, {x0: 110, x1: 970, y0: 620, y1: 1390}],
  MDR2: [[...boxPts(S5 - 1.15, S5 + 0.3, 0, 0.6, -1.85, -0.55), V3(S5, 2.85, -1.6)], -8, 14, {y0: 600, y1: 1390}],
  BUND: [[...boxPts(S5 + 0.3, S5 + 1.1, 0.55, 0.95, -0.1, 0.35), V3(S5 + 0.55, 0, 0.1)], -14, 12, {x0: 110, x1: 970, y0: 620, y1: 1390}],
  END: [[...boxPts(PX0, PX1, -0.18, 0.4, PZ0, PZ1), V3(S5, 2.85, -1.6), ...BOARD.slice(2)], -62, 30, {x0: 30, x1: 1050, y0: 470, y1: 1075}],
  END2: [[...boxPts(PX0, PX1, -0.18, 0.4, PZ0, PZ1), V3(S5, 2.85, -1.6), ...BOARD.slice(2)], -66, 34, {x0: 110, x1: 970, y0: 560, y1: 1150}]};
const F = Object.fromEntries(Object.entries(FS).map(([k, q]) => [k, fit(...q)]));
window.camTest = (k, az, el, band) => {if (az != null) FS[k][1] = az; if (el != null) FS[k][2] = el; if (band) FS[k][3] = {...FS[k][3], ...band}; F[k] = fit(...FS[k]);};
const KEYS = [[0, 'H0'], [4.8, 'H'], [9.45, 'H'], [10.6, 'RB'], [13.1, 'RB'], [14.4, 'PB'], [17.2, 'PB'], [18.5, 'BC'], [34.7, 'BC'], [35.7, 'BC2'], [37.95, 'BC2'], [39.15, 'S3'], [40.15, 'S3'], [41.35, 'HB'], [45.7, 'HB'],
  [47.6, 'BAL'], [53.7, 'BAL2'], [54.5, 'BAL2'], [55.6, 'SUI'], [61.4, 'SUI2'], [62.0, 'SUI2'], [62.9, 'CARD'], [65.1, 'CARD'], [66.4, 'MDR'], [69.2, 'MDR'], [69.85, 'CAL'], [72.3, 'CAL'], [73.3, 'MDR2'], [75.3, 'MDR2'],
  [76.5, 'BUND'], [81.0, 'BUND'], [82.9, 'END'], [OUT0, 'END'], [END_V, 'END2']];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const [ta, fa] = KEYS[i], [tb, fb] = KEYS[i + 1], u = eio(seg(v, ta, tb)), a = F[fa], b = F[fb];
  const t = a.t.clone().lerp(b.t, u), az = lerp(a.az, b.az, u) + Math.sin(v * 0.21) * 0.5, el = lerp(a.el, b.el, u), d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), u)) * (1 - 0.01 * Math.sin(v * 0.15));
  const A_ = az * PI / 180, E_ = el * PI / 180; cam.position.copy(t).add(V3(Math.cos(E_) * Math.sin(A_), Math.sin(E_), Math.cos(E_) * Math.cos(A_)).multiplyScalar(d)); cam.lookAt(t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const legEl = $('leg'); legEl.innerHTML = [['Linke', 8, '#d63d90'], ['Grüne', 8, '#5bb03d'], ['SPD', 8, '#d1544c'], ['BSW', 5, '#7d2c68'], ['CDU', 15, '#3b3b44'], ['AfD', 39, AFDS]].map(([n, k, c]) => `<span><i style="background:${c}"></i>${n} ${k}</span>`).join('');
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), barEl = $('bar'), barG = barEl.getContext('2d'), abEl = $('ab'), abA = $('abA'), abB = $('abB'), abF = $('abF'), shT = $('shT');
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const TITLES = [[-1, 4.3, 'Erster AfD-<br>Ministerpräsident'], [4.4, 7.12, '10 Punkte,<br>100 Tage'], [9.5, 13.3, 'Seit 8. Dezember<br>im Amt<small>Ministerpräsident Ulrich Siegmund (AfD)</small>'],
  [13.35, 17.75, 'Sofortprogramm<small>für die ersten 100 Tage, beschlossen im Sommer</small>'], [35.6, 38.0, 'Manches<br>geht schnell'],
  [38.05, 40.15, 'Ein Ministerium<br>weniger<small>vom Kabinett auf den Weg gebracht</small>'], [40.2, 44.4, 'Corona-Ausschuss<small>kann die AfD-Fraktion allein durchsetzen</small>'],
  [46.2, 52.05, 'Gesetze und<br>Haushalt<small>brauchen eine Mehrheit von 42 Stimmen</small>'], [54.25, 61.8, 'Kein Haushalt<br>für 2027<small>vorerst vor allem laufende Ausgaben</small>'],
  [61.85, 65.0, 'Neue Zuschüsse<br>müssen warten<small>zum Beispiel für den Führerschein</small>'], [65.05, 69.6, 'MDR-Staatsvertrag<small>Die Kündigung braucht die Zustimmung des Landtags</small>'],
  [72.25, 75.45, 'Rundfunkbeitrag<small>wird bis dahin ganz normal weiter bezahlt</small>'], [75.5, 81.15, 'Bundesrecht<small>Bei Abschiebungen und Arbeitspflicht hat das Land nur begrenzten Spielraum</small>'],
  [81.2, 83.4, 'Die 100 Tage enden<br>Mitte März'], [83.45, OUT0, 'Mehr als die<br>Hälfte geschafft?']];
const NUMS = [[7.17, 9.45, '<b>39</b> von 83', 'Sitzen hat die AfD im Landtag. Für eine Mehrheit braucht man 42.'], [44.45, 45.75, '¼ reicht', 'der Abgeordneten für einen Untersuchungsausschuss'],
  [52.1, 54.2, '44 : <b>39</b>', 'wenn alle anderen Fraktionen dagegen stimmen'], [69.65, 72.2, 'Ende 2028', 'würde die Kündigung frühestens wirksam']];
const SRCS = [[-1, 17.75, 'Quellen: Landtag Sachsen-Anhalt, Landeswahlleiterin · Modell vereinfacht'], [17.75, 35.2, 'Quellen: Tagesspiegel, dpa, Cicero · Auswahl aus dem Sofortprogramm der AfD Sachsen-Anhalt'],
  [35.2, 46.2, 'Quellen: ZDFheute, dpa, Landesverfassung Sachsen-Anhalt (Art. 54) · Modell vereinfacht'], [46.2, 65.05, 'Quellen: Landesverfassung, Verfassungsblog, Stuttgarter Zeitung (dpa) · Modell vereinfacht'],
  [65.05, 81.2, 'Quellen: Verfassungsblog, LTO, MDR-Staatsvertrag · Modell vereinfacht'], [81.2, OUT0, 'Stand: 10.12.2026 · Modell vereinfacht']];
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBS = (() => {const groups = ['Kann der erste AfD-Ministerpräsident', 'seinen Plan überhaupt umsetzen?', 'Zehn Punkte, hundert Tage,', 'aber nur 39 von 83 Stimmen.',
  'Seit dem 8. Dezember regiert Ulrich Siegmund', 'in Sachsen-Anhalt.', 'Seine Partei hat schon im Sommer', 'ein Sofortprogramm für die ersten 100 Tage beschlossen.', 'Darin stehen unter anderem',
  'die Kündigung der Rundfunkstaatsverträge,', 'mehr Abschiebehaftplätze,', 'eine Arbeitspflicht für Asylbewerber,', 'eigene Klassen für ihre Kinder,', 'weniger Geld für Demokratieprojekte,',
  'ein Führerscheinzuschuss für Azubis,', 'ein Ministerium weniger', 'und ein Untersuchungsausschuss zu Corona.', 'Manches geht schnell.', 'Die Streichung eines Ministeriums',
  'hat das Kabinett schon auf den Weg gebracht.', 'Und den Corona-Ausschuss', 'kann die AfD-Fraktion allein durchsetzen,', 'denn dafür reicht ein Viertel der Abgeordneten.',
  'Für Gesetze und den Haushalt', 'braucht Siegmund aber eine Mehrheit.', 'Stimmen alle anderen Fraktionen dagegen,', 'steht es 44 zu 39.', 'Einen Haushalt für 2027 gibt es noch nicht,',
  'und solange keiner beschlossen ist,', 'darf das Land vor allem', 'laufende Ausgaben weiterführen.', 'Neue Zuschüsse wie der für den Führerschein', 'müssen warten.',
  'Auch der Kündigung des MDR-Staatsvertrags', 'muss der Landtag zustimmen.', 'Wirksam würde sie frühestens Ende 2028,', 'bis dahin zahlt man den Rundfunkbeitrag', 'ganz normal weiter.',
  'Und bei Abschiebungen und der Arbeitspflicht', 'gelten Bundesgesetze,', 'da hat das Land nur begrenzten Spielraum.', 'Die 100 Tage enden Mitte März.', 'Was glaubst du:',
  'Schafft Siegmund bis dahin', 'mehr als die Hälfte seiner zehn Punkte?', 'Schreib A für ja oder B für nein.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
// Balken mit 83 Plätzen beim Corona-Ausschuss: 39 blau, Markierung beim Viertel (21)
function drawBar(v, alpha) {const g = barG; g.clearRect(0, 0, 1080, 170); if (alpha <= 0) return; g.save(); g.globalAlpha = alpha;
  g.fillStyle = 'rgba(250,248,244,0.92)'; g.beginPath(); g.roundRect(52, 4, 976, 160, 26); g.fill();
  const X = i => 80 + i * 11.08, n = Math.round(39 * sm(seg(v, 41.68, 42.5)));
  for (let i = 0; i < 83; i++) {g.fillStyle = i < n ? AFDS : i < 39 ? '#d6d0c5' : PCSS[i - 39]; g.beginPath(); g.roundRect(X(i), 52, 7.4, 40, 3.7); g.fill();}
  T(g, 'AfD-Fraktion: 39', X(0), 26, '600 27px Poppins', '#1b1b22', 'left');
  const q = sm(seg(v, 44.45, 44.85)); if (q > 0) {g.globalAlpha = alpha * q; const lx = X(21) - 1.84; g.fillStyle = '#1b1b22'; g.fillRect(lx - 1.5, 40, 3, 64); T(g, 'ein Viertel: 21', lx, 132, '600 27px Poppins', '#1b1b22', 'center');}
  g.restore();}
// Outro (2D): Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {for (let k = 0; k < 8; k++) LETX.push(LX + endG.measureText('function'.slice(0, k)).width);}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zeitpunkte der Animationen
const ITEM_T = [18.96, 21.28, 22.853, 24.96, 26.84, 28.96, 31.12, 32.56], TICKS = [37.36, 42.9];
const PEN_REST_P = V3(0.3, 0.195, 0.08), PEN_REST_Q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 0.05)), PEN_TIP = 0.27;
const PEN_W_Q = new THREE.Quaternion().setFromUnitVectors(V3(1, 0, 0), V3(-0.36, -0.5, -0.79).normalize());
const qTmp = new THREE.Quaternion(), XA = V3(1, 0, 0);
const restTip = PEN_REST_P.clone().add(XA.clone().applyQuaternion(PEN_REST_Q).multiplyScalar(PEN_TIP));
const bez = (a, c, b, u) => a.clone().multiplyScalar((1 - u) * (1 - u)).addScaledVector(c, 2 * u * (1 - u)).addScaledVector(b, u * u);
function penState(v) {// Spitze (lokal in der Tafel) und Ausrichtung, dazu der Fortschritt der beiden Haken
  const tk = TICKS.map(t => eio(seg(v, t, t + 0.5)));
  for (const [j, t] of TICKS.entries()) {if (v < t - 1.3 || v > t + 1.7) continue; const i = 6 + j, s0 = tickPt(i, 0), s1 = tickPt(i, 1), A = pxToLocal(...s0, 0.031), E = pxToLocal(...s1, 0.031);
    const hov = A.clone().setZ(0.17), lift = E.clone().setZ(0.15);
    if (v < t - 0.35) {const u = eio(seg(v, t - 1.3, t - 0.35)); return {tip: bez(restTip, restTip.clone().lerp(hov, 0.5).add(V3(0, 0.22, 0.25)), hov, u), q: qTmp.copy(PEN_REST_Q).slerp(PEN_W_Q, sm(seg(u, 0.1, 0.8))).clone(), tk};}
    if (v < t) return {tip: hov.clone().lerp(A, eio(seg(v, t - 0.35, t))), q: PEN_W_Q.clone(), tk};
    if (v < t + 0.5) {const q_ = tickPt(i, tk[j]); return {tip: pxToLocal(...q_, 0.031), q: PEN_W_Q.clone(), tk};}
    if (v < t + 0.75) return {tip: E.clone().lerp(lift, eio(seg(v, t + 0.5, t + 0.75))), q: PEN_W_Q.clone(), tk};
    const u = eio(seg(v, t + 0.75, t + 1.7)); return {tip: bez(lift, lift.clone().lerp(restTip, 0.5).add(V3(0, 0.22, 0.25)), restTip, u), q: qTmp.copy(PEN_W_Q).slerp(PEN_REST_Q, sm(seg(u, 0.2, 0.9))).clone(), tk};}
  return {tip: restTip.clone(), q: PEN_REST_Q.clone(), tk};}
const flapAt = v => {for (const [t, k] of FLIPS) if (v >= t && v < t + FLIPD) return {k, u: (v - t) / FLIPD}; return null;};
const yearAt = v => v < FLIPS[0][0] ? 0 : v < FLIPS[1][0] ? 1 : 2;

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';
function setT(v) {
  // Hook: Punkte erscheinen, Kalender zählt hoch, 39 Sitze werden blau
  const rev = ITEMS.map((_, i) => sm(seg(v, 4.62 + i * 0.105, 4.8 + i * 0.105)));   // bei „Zehn Punkte“ (neuer Einstieg: Zehn @4,68)
  const hi = ITEMS.map((_, i) => {if (i >= ITEM_T.length) return 0; const a = sm(seg(v, ITEM_T[i] - 0.1, ITEM_T[i] + 0.2)), nx = i + 1 < ITEM_T.length ? ITEM_T[i + 1] : 34.95; return a * (1 - sm(seg(v, nx - 0.1, nx + 0.25)));});
  const ps = penState(v); drawBoard(rev, hi, ps.tk);
  RP.quaternion.copy(ps.q); RP.position.copy(ps.tip).addScaledVector(XA.clone().applyQuaternion(ps.q), -PEN_TIP);
  drawCal(v < 5.62 ? '' : String(Math.round(100 * eo(seg(v, 5.62, 6.57)))));   // bei „hundert Tage“ (hundert @5,64)
  for (const [i, s] of AFDSEATS.entries()) {const a = sm(seg(v, 7.2 + i * 0.028, 7.4 + i * 0.028)), p = Math.sin(PI * seg(v, 41.68 + i * 0.012, 42.6 + i * 0.012));
    s.mat.color.copy(WHITE).lerp(BLUE, a); s.mat.emissiveIntensity = 0.45 * p;}
  for (const [i, f] of GOV.entries()) {const a = back(seg(v, 10.88 + i * 0.07, 11.2 + i * 0.07)); f.scale.setScalar(0.3 * Math.max(a, 0.0001)); f.visible = a > 0.001;}
  // Staatskanzlei: ein Ministerium verschwindet, die anderen rücken zusammen
  {const g = seg(v, 39.2, 39.62), s = 1 - (g <= 0 ? 0 : g >= 1 ? 1 : g * g * (2.7 * g - 1.7)); MIN[GONE].scale.set(Math.max(s, 0.0001), Math.max(s, 0.0001), Math.max(s, 0.0001)); MIN[GONE].visible = s > 0.002;
   const c = eio(seg(v, 39.65, 40.15)) * 0.135; MIN.forEach((m, i) => {if (i !== GONE) m.position.x = MX(i) + (i < GONE ? c : -c);});}
  // Waage
  {const a = TILT(v); beam.rotation.z = -a; for (const P_ of PANS) {const e = V3(S4 + P_.s * HL * Math.cos(a), PY - P_.s * HL * Math.sin(a), BZ); P_.hg.position.copy(e);
    P_.chips.forEach((c, i) => {const k = chipS(v, P_.s > 0 ? 1 : 0, i); c.scale.setScalar(Math.max(k, 0.0001)); c.visible = k > 0.001;});}}
  // Koffer: Schloss ruckelt bei „gibt es noch nicht“; Führerschein hebt sich, Sanduhr erscheint und läuft
  {const j = seg(v, 56.35, 57.15); LOCK.rotation.z = Math.sin(j * PI * 6) * 0.16 * (1 - j);
   const c = sm(seg(v, 62.1, 62.6)) * (1 - sm(seg(v, 64.0, 64.5))); CARD.position.y = 0.1 + 0.05 * c; CARD.rotation.x = -0.35 + 0.12 * c;
   const s = back(seg(v, 63.5, 63.85)); SAND.scale.setScalar(Math.max(s, 0.0001)); SAND.visible = s > 0.001;
   const f = clamp((v - 63.9) / 9); SANDT.scale.set(Math.max(0.02, 1 - f * 0.85) ** 0.5, Math.max(0.02, 1 - f * 0.85), Math.max(0.02, 1 - f * 0.85) ** 0.5); SANDT.position.y = 0.108 + 0.035 * SANDT.scale.y;
   SANDB.scale.set(0.55 + 0.45 * f, 0.4 + 0.6 * f, 0.55 + 0.45 * f); SANDB.position.y = 0.012 + 0.025 * SANDB.scale.y;}
  // Funkturm: Sendewellen; Jahreskalender klappt um
  {const on = sm(seg(v, 65.6, 66.3)) * (1 - sm(seg(v, 74.8, 75.6))); WAVES.forEach((w, k) => {const ph = ((v - 65.6) / 1.8 + k / 3) % 1; w.visible = on > 0.001; w.scale.setScalar(0.08 + ph * 0.5); w.material.opacity = on * Math.sin(PI * ph) * 0.75;});
   const yi = yearAt(v), fl = flapAt(v);
   if (fl) {Y_TOP.material.map = YEARS[fl.k + 1]; Y_BOT.material.map = YEARS[fl.k]; F_FRONT.material.map = YEARS[fl.k]; F_BACK.material.map = YEARS[fl.k + 1]; FLAP.visible = true;
     const u = fl.u; FLAP.rotation.x = PI * (u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u));}
   else {Y_TOP.material.map = YEARS[yi]; Y_BOT.material.map = YEARS[yi]; FLAP.visible = false; FLAP.rotation.x = 0;}}
  // Modellflugzeug bei „Abschiebungen“: fliegt ruhig von links nach rechts hinter dem Wegweiser vorbei und steigt leicht
  {const u = seg(v, PL0, PL1); PLANE.visible = v > PL0 && v < PL1;
   if (PLANE.visible) {PLANE.position.set(12.25 + 2.8 * u, 0.85, -2.6); PLANE.rotation.set(0.05 * Math.sin(u * PI), 0, 0.03);}}
  // Anhänger am Wegweiser
  for (const T_ of TAGS) {const u = v - T_.t; T_.g.rotation.x = u > 0 ? Math.sin(u * 7.5) * 0.22 * Math.exp(-u * 1.6) : 0;}
  camAt(v);
  // Overlays
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? ti[2] : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const sb = SUBS.find(q => v >= q[0] && v < q[1]); const st_ = sb ? sb[2] : ''; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? Math.min(1, (v - sb[0]) / 0.18 + 0.15) * (1 - seg(v, OUT0 - 0.1, OUT0 + 0.2)) : 0; subEl.style.transform = sb ? `translateY(${(1 - eo(seg(v, sb[0], sb[0] + 0.3))) * 8}px)` : 'none';
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) : 0;
  shT.style.opacity = (1 - 0.62 * fadeIn(v, 18.3, 35.1, 0.6)).toFixed(3);
  drawBar(v, fadeIn(v, 41.45, 45.75, 0.3));
  abEl.style.opacity = fadeIn(v, 83.95, OUT0 + 0.3, 0.3); abEl.style.transform = `translateY(${(1 - eo(seg(v, 83.95, 84.35))) * 24}px)`;
  const hl = (el, t) => {const a = sm(seg(v, t, t + 0.25)); el.style.background = `rgba(58,58,68,${0.1 * a})`; el.style.transform = `scale(${1 + 0.03 * a * (1 - seg(v, t + 0.25, t + 0.6))})`;};
  hl(abA, 88.08); hl(abB, 89.2); abF.style.opacity = 0.35 + 0.65 * sm(seg(v, 87.72, 88.1));
  legEl.style.opacity = fadeIn(v, 7.32, 9.45, 0.3).toFixed(3);
  updLabels(); outro(v);}

// ------------------------------------------------------------------ Render-Schnittstelle und Prüfungen
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.DBG = {renderer, scene, cam, key, THREE};   // für die Thumbnail-Motive (thumbs/modell_render.mjs)
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {setT(f / FPSQ - VO); renderer.render(scene, cam);};
window.EVENTS = {items: ITEM_T, ticks: TICKS, flips: FLIPS.map(f => f[0]), tags: TAGS.map(t => t.t)};
// Kollisionsprüfung: Stift gegen die Tafel (Achse in Tafel-Koordinaten), Ministerien untereinander, Waagschalen gegen Sockel, Anhänger untereinander
window.CHECK = (step = 0.02) => {const out = {pen: [], minPenZ: 9, min: [], pans: [], tags: [], plane: [], near: 9, far: 0}, bx = new THREE.Box3(), pb = new THREE.Box3(), meshes = []; scene.traverse(o => {if (o.isMesh) meshes.push(o);});
  for (let v = 0; v <= END_V; v += step) {setT(v);
    {const ax = XA.clone().applyQuaternion(RP.quaternion); for (let s = 0; s <= 1; s += 0.1) {const p = RP.position.clone().addScaledVector(ax, -0.22 + s * 0.49);
      const inFace = Math.abs(p.x) < 0.75 && p.y > 0.16 && p.y < 2.08; const onLedge = p.y < 0.2; if (inFace && !onLedge) {out.minPenZ = Math.min(out.minPenZ, p.z); if (p.z < 0.02) out.pen.push([v.toFixed(2), p.z.toFixed(3)]);}}}
    const xs = MIN.filter(m => m.visible).map(m => m.position.x).sort((a, b) => a - b); for (let i = 1; i < xs.length; i++) if (xs[i] - xs[i - 1] < 0.215) out.min.push([v.toFixed(2), (xs[i] - xs[i - 1]).toFixed(3)]);
    for (const o of meshes) {if (!o.visible) continue; let vis = true; o.traverseAncestors(a => {if (!a.visible) vis = false;}); if (!vis) continue; o.geometry.boundingBox ?? o.geometry.computeBoundingBox(); bx.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); out.near = Math.min(out.near, bx.distanceToPoint(cam.position)); const c_ = bx.getCenter(V3()), r_ = bx.getSize(V3()).length() / 2; out.far = Math.max(out.far, c_.distanceTo(cam.position) + r_);}
    if (PLANE.visible) {pb.setFromObject(PLANE); pb.expandByScalar(0.03); for (const o of meshes) {let mine = false, vis = o.visible; o.traverseAncestors(a => {if (a === PLANE) mine = true; if (!a.visible) vis = false;}); if (mine || !vis) continue;
      bx.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); if (bx.getSize(V3()).length() < 20 && bx.intersectsBox(pb)) out.plane.push([v.toFixed(2), o.geometry.type]);}}
    for (const P_ of PANS) {const lo = P_.hg.position.y - 0.6 - 0.015; if (lo < 0.07 || Math.abs(P_.hg.position.x - S4) - 0.28 < 0.31) out.pans.push([v.toFixed(2), lo.toFixed(3)]);}}
  const lim = a => ({n: a.length, first: a.slice(0, 10)}); return {pen: lim(out.pen), minPenZ: out.minPenZ.toFixed(3), ministries: lim(out.min), pans: lim(out.pans), plane: lim(out.plane), camNear: out.near.toFixed(3), camFar: out.far.toFixed(1), subs: window.SUBCOUNT};};
setT(Q.has('t') ? +Q.get('t') : 0); renderer.render(scene, cam); window.ready = true;
