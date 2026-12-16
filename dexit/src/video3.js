// „Was wäre, wenn Deutschland aus der EU austritt?“, Fassung 3 (15.12.2026): Look aus Stiltest A3, den der Nutzer gewählt hat („Nimm styl Test 3“).
// Helles Studio, dunkelblauer Teppich, die EU als runde blaue Scheibe aus 27 Teilen; Deutschlands Teil wird gold und fährt heraus, die Lücke leuchtet rot.
// Alle Zahlen stehen als Dinge im Modell rund um die Scheibe: 1 Goldbarren = 1 Mrd. €, 1 Würfel = 1 % Wirtschaftsleistung, 1 Figur = 100.000 Jobs. Rot gestrichelt ist alles, was fehlt.
// Stimme und Text wie Fassung 2 (voice/words.json, Take 1). v = Stimm-Zeit; alle Zeiten hängen an Wörtern der Stimme (A.…). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
// Winkel im Modell: 0° zeigt nach vorn (+z, dort fährt Deutschland heraus), positive Winkel nach rechts (+x). Stationen stehen auf dem Ring um die Scheibe und zeigen nach außen.
import {THREE, W, H, PI, RED, V3, setup, canvasTex, T, rbox, boxPts, fontsReady} from './common.js';
import {EU as EU0, flagTex, starGeo, dashPath, rrect2} from './eu.js';
import {LineSegments2} from 'three/addons/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';

// Reihenfolge der Teile: Spanien liegt zwölf Teile links von Deutschland (bei −160°), dort steht die Station „Arbeiten in Spanien“
const EU = (() => {const e = [...EU0], j = (e.indexOf('DE') + 12) % e.length, k = e.indexOf('ES'); [e[k], e[j]] = [e[j], e[k]]; return e;})();
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, DEG = PI / 180;
await fontsReady();
const WORDS = (await (await fetch('./voice/words.json')).json()).words;
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => cl((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eo = u => 1 - Math.pow(1 - u, 3), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const pop = (v, t0, d = 0.4) => back(seg(v, t0, t0 + d));

// ------------------------------------------------------------------ Zeitplan: Anker an den Wörtern der Stimme
const word = (txt, k = 0) => {const L = W_.filter(w => w.text === txt); if (!L[k]) {console.error('Wort fehlt in der Stimme:', txt, k); return {start: 0, end: 0};} return L[k];};
const ts = (txt, k = 0) => word(txt, k).start, te = (txt, k = 0) => word(txt, k).end;
const A = {es: ts('Es'), n13: ts('13'), sparen1: te('sparen'), und1: ts('und', 0), gut1: ts('gut', 0), hier: ts('Hier'), erlaubt: ts('Erlaubt'), art: ts('Artikel'), inD: ts('in', 0), zweiD: ts('Zweidrittelmehrheit.'), zweiE: te('Zweidrittelmehrheit.'),
  das1: ts('Das', 0), an: ts('An'), zoll: ts('Zollkontrollen'), waren: ts('und', 1), teurer: ts('teurer'), roam: ts('Kostenloses'), nicht: ts('nicht'), wer: ts('und', 2), spanien: ts('Spanien'), geneh: ts('Genehmigung.'),
  am: ts('Am'), denn: ts('denn'), haelfte: ts('Hälfte'), geht: ts('geht'), inst: ts('Das', 1), um: ts('um'), n56: ts('5,6'), zus: ts('Zusammengerechnet'), n690: ts('690'), n690E: te('690'), jobs: ts('und', 3), zweiein: ts('zweieinhalb'),
  sparen: ts('Sparen'), n2024: ts('2024'), n131: ts('13,1'), als: ts('als'), etwa157: ts('etwa', 1), ueber: ts('Über'), n65: ts('65'), der: ts('Der'), gut2: ts('gut', 1), was2: ts('Was', 1),
  stuende: ts('Stünde'), besser: ts('besser'), schlechter: ts('schlechter'), schreib: ts('Schreib'), end: W_[W_.length - 1].end};
const OUT0 = A.end + 0.4, END_V = OUT0 + 3.0, N690 = A.zus + 0.65, Q_CARD = A.stuende - 0.07;
const S = {s2: A.erlaubt - 0.12, s3: A.das1 - 0.1, s4: A.am - 0.1, s5: A.sparen - 0.08, s6: A.was2 - 0.15};

// ------------------------------------------------------------------ Szene, Materialien, Helfer
const {renderer, scene, cam, key} = setup({env: 0.45, hemi: 0.72, key: 2.4, sky: 0xffffff, ground: 0xcfc4b3, shadowR: 6});
// ?pr=2: doppelte Auflösung rechnen und auf 1080 × 1920 verkleinern (ruhigere Kanten bei sehr kleinen Details, vor allem im Schlussbild); die Seite zeigt die Fläche immer in 1080 × 1920
if (Q.has('pr')) renderer.setPixelRatio(+Q.get('pr'));
const M = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...o});
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
const grp = (par = scene, x = 0, y = 0, z = 0, ry = 0) => {const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = ry; par.add(g); return g;};
const flat = m => {m.rotation.x = -PI / 2; m.castShadow = false; return m;};
const lathe = (pts, n = 96) => new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(...p)), n);
const pol = (th, r, y = 0) => V3(Math.sin(th) * r, y, Math.cos(th) * r);
const station = (d, r) => {const g = grp(scene); g.position.copy(pol(d * DEG, r)); g.rotation.y = d * DEG; g.userData.ry = d * DEG; g.updateMatrixWorld(true); return g;};
const blue = new THREE.MeshPhysicalMaterial({color: 0x1f409a, roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.4, envMapIntensity: 0.5});
const wBlue = new THREE.MeshPhysicalMaterial({color: 0x2a4fb0, roughness: 0.5, clearcoat: 0.2, clearcoatRoughness: 0.4, envMapIntensity: 0.5});
const navy = M(0x18306f, {roughness: 0.5}), ink = M(0x1b2033, {roughness: 0.55}), gold = M(0xf0bf2c, {metalness: 0.55, roughness: 0.32}), goldBar = M(0xf2b824, {metalness: 0.6, roughness: 0.3}), goldBase = M(0xe3ad27, {roughness: 0.6}),
  white = M(0xf6f2ea, {roughness: 0.42}), cream = M(0xf1eadb, {roughness: 0.8}), figM = M(0x22305f, {roughness: 0.42}), steel = M(0xb4b7be, {metalness: 0.7, roughness: 0.35}), dark = M(0x2b2f3d, {roughness: 0.75}), tyre = M(0x1c1d24, {roughness: 0.9}),
  glassM = M(0x9fc4e0, {roughness: 0.15, metalness: 0.3});
const redB = new THREE.MeshBasicMaterial({color: RED, toneMapped: false});
// was fehlt: durchscheinend rot, dazu ein roter gestrichelter Umriss am Boden
const ghostM = new THREE.MeshStandardMaterial({color: RED, emissive: RED, emissiveIntensity: 0.38, transparent: true, opacity: 0.5, roughness: 0.45}), ghostP = ghostM;
const lineM = new LineMaterial({color: RED, linewidth: 2.0, dashed: true, dashSize: 0.02, gapSize: 0.013, toneMapped: false}); lineM.resolution.set(W, H);
const F8 = s => `800 ${s}px "Inter Tight"`, P6 = s => `600 ${s}px Poppins`, P5 = s => `500 ${s}px Poppins`;
const INK = '#141826', GREY = '#4a4f5e', NAVYC = '#1f3a8a', GOLDC = '#f1c232', CREAMC = '#f8f3e6', REDC = '#E01E2B';
const rr = (g, x, y, w, h, r, c) => {g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, Math.max(0.1, h), r); g.fill();};
const star2d = (g, cx, cy, R, c) => {g.fillStyle = c; g.beginPath(); for (let i = 0; i < 10; i++) {const a = -PI / 2 + i * PI / 5, r = i % 2 ? R * 0.4 : R; g.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);} g.closePath(); g.fill();};
const euStars = (g, cx, cy, r, sr, c = '#ffcc00') => {for (let i = 0; i < 12; i++) star2d(g, cx + Math.sin(i * PI / 6) * r, cy - Math.cos(i * PI / 6) * r, sr, c);};
const texMat = (t, o = {}) => new THREE.MeshStandardMaterial({map: t, roughness: 0.8, ...o});
const plane = (w, h, mat, x, y, z, par) => {const m = add(new THREE.PlaneGeometry(w, h), mat, x, y, z, par); m.castShadow = false; return m;};

// Kleiner Aufsteller mit Text (wie eine Tischkarte), zeigt in der Station nach außen
function sign(par, txt, x, z, w = 0.36, h = 0.085, o = {}) {const G = grp(par, x, 0, z, o.ry || 0), tilt = 0.34, dz = h * Math.sin(tilt);
  const t = canvasTex(Math.round(w * 2400), Math.round(h * 2400), (g, cw, ch) => {rr(g, 0, 0, cw, ch, ch * 0.14, o.bg || '#1b2a5c'); T(g, txt, cw / 2, ch * 0.54, F8(Math.round(ch * (o.fs || 0.5))), o.col || '#ffffff');});
  const P = grp(G); P.rotation.x = -tilt; add(rbox(w, h, 0.008, 0.003), navy, 0, h / 2, -0.0042, P); plane(w - 0.004, h - 0.004, texMat(t), 0, h / 2, 0.0002, P);
  const B = grp(G, 0, 0, -2 * dz); B.rotation.x = tilt; add(rbox(w, h, 0.008, 0.003), navy, 0, h / 2, 0.0042, B); return G;}

// Flaggen: wehen leicht und zeigen immer zur Kamera
const flags = [];
function mkFlag(tex, w, h, par, x, y, z, ry, side = 1) {const g = grp(par, x, y, z), geo = new THREE.PlaneGeometry(w, h, 14, 1); geo.translate(side * (w / 2 + 0.007), 0, 0);
  add(geo, new THREE.MeshStandardMaterial({map: tex, roughness: 0.75, side: THREE.DoubleSide}), 0, 0, 0, g).receiveShadow = false;
  flags.push({g, geo, base: geo.attributes.position.array.slice(), w, ph: flags.length * 1.7, ry}); return g;}
function wave(t, az) {for (const f of flags) {const p = f.geo.attributes.position; for (let i = 0; i < p.count; i++) {const x = Math.abs(f.base[i * 3]); p.setZ(i, Math.sin(x * 24 - t * 4.5 + f.ph) * 0.011 * Math.max(0, x) / f.w);}
    p.needsUpdate = true; f.geo.computeVertexNormals(); f.g.rotation.y = az - f.ry;}}
const pole = (par, x, z, y0, len, ry, tex, fw = 0.22, fh = 0.147, side = 1) => {add(new THREE.CylinderGeometry(0.022, 0.026, 0.012, 20), steel, x, y0 + 0.006, z, par); add(new THREE.CylinderGeometry(0.0055, 0.0055, len, 10), steel, x, y0 + len / 2, z, par);
  add(new THREE.SphereGeometry(0.011, 12, 8), gold, x, y0 + len + 0.006, z, par); return mkFlag(tex, fw, fh, par, x, y0 + len - fh / 2 - 0.0115, z, ry, side);};
const euFlag = canvasTex(360, 240, (g, w, h) => {g.fillStyle = '#1f3f9e'; g.fillRect(0, 0, w, h); euStars(g, w / 2, h / 2, 74, 13); g.strokeStyle = 'rgba(20,24,52,.5)'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);});

// ------------------------------------------------------------------ Boden, Teppich und die Scheibe aus 27 Teilen
const RC = 1.78, RW = 2.95;   // Teppich nur um die Scheibe; die Stationen stehen draußen auf dem hellen Boden (RW = äußerster Rand des Modells)
flat(add(new THREE.PlaneGeometry(60, 60), M(0xddd5c8, {roughness: 0.95})));
flat(add(new THREE.CircleGeometry(RC, 160), M(0x1d2b55, {roughness: 1}), 0, 0.002, 0));
flat(add(new THREE.RingGeometry(RC - 0.085, RC - 0.05, 160), M(0xd2ac3e, {roughness: 0.7}), 0, 0.003, 0));
const HT = 0.26, R1 = 0.63, R2 = 1.32, GAPW = 0.02, N = 27, STEP = 2 * PI / N, iDE = EU.indexOf('DE'), A0 = -STEP / 2 + GAPW / 2, A1 = STEP / 2 - GAPW / 2, DR = 0.7;
const angOf = code => -(EU.indexOf(code) - iDE) * STEP;
add(lathe([[0, 0], [0.6, 0], [0.6, HT + 0.02], [0.585, HT + 0.035], [0, HT + 0.035]], 128), blue); add(new THREE.TorusGeometry(0.59, 0.007, 10, 128), gold, 0, HT + 0.032, 0).rotation.x = PI / 2;
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.066, 0.012), gold, Math.sin(a) * 0.4, HT + 0.036, -Math.cos(a) * 0.4).rotation.x = -PI / 2;}
const wGeo = (() => {const sh = new THREE.Shape(); sh.absarc(0, 0, R2, A0, A1, false); sh.absarc(0, 0, R1, A1, A0, true); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, {depth: HT - 0.024, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelOffset: -0.012, bevelSegments: 3}); g.rotateX(-PI / 2); g.translate(0, 0.012, 0); return g;})();
const pieces = EU.map(code => {const th = angOf(code), g = grp(scene, 0, 0, 0, th - PI / 2), m = code === 'DE' ? wBlue.clone() : wBlue; add(wGeo, m, 0, 0, 0, g); pole(g, 1.17, 0, HT, 0.29, th - PI / 2, flagTex(code)); return {g, m, th};});
const de = pieces[iDE], C0 = de.m.color.clone(), CREAMCOL = new THREE.Color(0xf6efdc), GOLDCOL = new THREE.Color(0xeeae14);
// Lücke: roter gestrichelter Umriss am Boden und rotes Leuchten
const outline = (() => {const o = []; for (let i = 0; i <= 8; i++) {const a = lerp(A0, A1, i / 8); o.push(V3(Math.sin(a) * (R2 - 0.02), 0.008, Math.cos(a) * (R2 - 0.02)));} for (let i = 0; i <= 8; i++) {const a = lerp(A1, A0, i / 8); o.push(V3(Math.sin(a) * (R1 + 0.03), 0.008, Math.cos(a) * (R1 + 0.03)));}
  const d = dashPath([...o.slice(4, 18), ...o.slice(0, 4)], 0.045, 0.03, 0.018, redB);   /* der Umriss beginnt vorn in der Mitte, so sind die Striche links und rechts gleich */
  d.show = u => d.children.forEach((m, k, all) => {m.visible = u * all.length > 2 * Math.min(k, all.length - 1 - k) + 0.5;});   // er zeichnet sich von der vorderen Mitte nach beiden Seiten zugleich
  scene.add(d); return d;})();
const fill = (() => {const gs = new THREE.Shape(); gs.absarc(0, 0, R2 - 0.02, A0, A1, false); gs.absarc(0, 0, R1 + 0.03, A1, A0, true); gs.closePath();
  const f = new THREE.Mesh(new THREE.ShapeGeometry(gs, 10), new THREE.MeshBasicMaterial({color: RED, transparent: true, opacity: 0, toneMapped: false, depthWrite: false})); f.rotation.set(-PI / 2, 0, -PI / 2); f.position.y = 0.006; scene.add(f); return f;})();

// ------------------------------------------------------------------ Recht: EU-Vertrag auf der Mitte der Scheibe, davor zwei kleine Scheiben für Bundestag und Bundesrat (zwei von drei Teilen werden gold)
const treaty = grp(scene, 0, HT + 0.035, 0);
{add(rbox(0.3, 0.03, 0.1, 0.008), navy, 0, 0.015, 0, treaty); const tp = grp(treaty, 0, 0.03, 0); tp.rotation.x = -0.1; add(rbox(0.36, 0.48, 0.016, 0.006), cream, 0, 0.24, 0, tp);
  const tt = canvasTex(720, 960, (g, w, h) => {g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, w, h); g.fillStyle = NAVYC; g.fillRect(0, 0, w, 262); euStars(g, w / 2, 112, 74, 14); T(g, 'VERTRAG ÜBER DIE EUROPÄISCHE UNION', w / 2, 226, F8(30), '#ffffff');
    T(g, 'Artikel 50', w / 2, 372, F8(128), INK); ['(1) Jeder Mitgliedstaat kann im Einklang', 'mit seinen verfassungsrechtlichen', 'Vorschriften beschließen, aus der', 'Union auszutreten.'].forEach((s, k) => T(g, s, 70, 486 + k * 46, P5(31), GREY, 'left'));
    [0.92, 0.8, 0.88, 0.5].forEach((f, k) => rr(g, 70, 700 + k * 36, 580 * f * 0.72, 14, 7, 'rgba(20,24,38,.13)')); g.fillStyle = '#e2b32c'; g.beginPath(); g.arc(590, 800, 56, 0, PI * 2); g.fill(); g.strokeStyle = '#fbf7ec'; g.lineWidth = 5; g.beginPath(); g.arc(590, 800, 42, 0, PI * 2); g.stroke(); star2d(g, 590, 800, 24, '#fbf7ec');});
  plane(0.346, 0.466, texMat(tt), 0, 0.24, 0.0085, tp);
  const tb = canvasTex(360, 480, (g, w, h) => {g.fillStyle = NAVYC; g.fillRect(0, 0, w, h); euStars(g, w / 2, h / 2, 96, 17);}); plane(0.346, 0.466, texMat(tb), 0, 0.24, -0.0085, tp).rotation.y = PI;}
function parl(d, name) {const c = pol(d * DEG, 2.3), G = grp(scene, c.x, 0, c.z, d * DEG); add(new THREE.CylinderGeometry(0.205, 0.205, 0.014, 64), navy, 0, 0.007, 0, G);
  const segs = [[150, 270], [270, 390], [30, 150]].map(([a0, a1]) => {const s = new THREE.Shape(), b0 = (a0 + 2.5) * DEG, b1 = (a1 - 2.5) * DEG; s.absarc(0, 0, 0.172, b0, b1, false); s.absarc(0, 0, 0.04, b1, b0, true); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {depth: 0.04, curveSegments: 16, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelOffset: -0.008, bevelSegments: 3}); g.rotateX(-PI / 2); return add(g, white.clone(), 0, 0.022, 0, G);});
  const q = pol(d * DEG, 2.62), sg = sign(scene, name, q.x, q.z, 0.34, 0.085, {ry: d * DEG}); return {G, segs, sg};}
const PARL = [parl(-47, 'Bundestag'), parl(-33, 'Bundesrat')], WHITECOL = new THREE.Color(0xf6f2ea);

// ------------------------------------------------------------------ Goldbarren (1 Barren = 1 Mrd. €): echte Stapel in Gold, fehlendes Geld als rote gestrichelte Barren
const BW = 0.062, BH = 0.043, BL = 0.15, PX = 0.066, PY = 0.0445, PZ = 0.155, TI = 0.74, TL = 0.9;
const barGeo = (() => {const g = new THREE.BoxGeometry(BW, BH, BL), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) {p.setX(i, p.getX(i) * TI); p.setZ(i, p.getZ(i) * TL);} g.translate(0, BH / 2, 0); g.computeVertexNormals(); return g;})();
const barPos = (k, nx, nz) => {const per = nx * nz, L = Math.floor(k / per), r = k % per, iz = Math.floor(r / nx), j = r % nx, ix = (nx - 1) / 2 + (nx % 2 ? (j % 2 ? -1 : 1) * Math.ceil(j / 2) : (j % 2 ? 1 : -1) * (Math.floor(j / 2) + 0.5)); return   /* jede Reihe füllt sich von der Mitte nach außen, so ist auch ein angefangener Stapel links und rechts gleich */ [(ix - (nx - 1) / 2) * PX, L * PY, (iz - (nz - 1) / 2) * PZ];};
function goldStack(par, nx, nz, max) {const im = new THREE.InstancedMesh(barGeo, goldBar, max); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; par.add(im); const d = new THREE.Object3D();
  return {set: n => {const c = Math.min(max, Math.ceil(n - 1e-6)); im.count = c; for (let k = 0; k < c; k++) {const [x, y, z] = barPos(k, nx, nz), f = cl(n - k); d.position.set(x, y + (1 - eo(f)) * 0.24, z); d.scale.setScalar(cl(f * 4)); d.updateMatrix(); im.setMatrixAt(k, d.matrix);} im.instanceMatrix.needsUpdate = true;}};}
function ghostStack(par, nx, nz, max) {const im = new THREE.InstancedMesh(barGeo, ghostM, max); im.frustumCulled = false; im.castShadow = im.receiveShadow = false; im.renderOrder = 2; par.add(im); const d = new THREE.Object3D();
  for (let k = 0; k < max; k++) {const [x, y, z] = barPos(k, nx, nz); d.position.set(x, y, z); d.updateMatrix(); im.setMatrixAt(k, d.matrix);}
  const ol = dashPath(rrect2(nx * PX + 0.07, nz * PZ + 0.07, 0.03).map(([x, z]) => V3(x, 0.008, z)), 0.045, 0.03, 0.014, redB); par.add(ol);
  return {set: (n, o = 1) => {const c = Math.min(max, Math.floor(n + 1e-6)); im.count = c; im.visible = c > 0; ol.show(o);}};}
// Die Stationen stehen auf einem symmetrischen Ring um die Scheibe, alle 40° (vor jedem dritten Teil): 0° Ersparnis, +40° Schaden, +80° Jobs, +120° Würfel, +160° Container,
// −40° Bundestag und Bundesrat, −80° Grenze, −120° Handy, −160° Spanien. Die Kamera fährt in dieser Reihenfolge einmal um das Modell.
const SAV = station(0, 2.36), LOS = station(40, 2.3);
const save = goldStack(SAV, 5, 2, 65), loss = ghostStack(LOS, 10, 5, 690);
const savSign = sign(SAV, '1 Barren = 1 Mrd. €', 0, 0.27, 0.46, 0.085), losSign = sign(LOS, '1 Barren = 1 Mrd. €', 0, 0.55, 0.46, 0.085);

// ------------------------------------------------------------------ Figuren (1 Figur = 100.000 Jobs)
const pawnGeo = lathe([[0, 0], [0.086, 0], [0.092, 0.012], [0.086, 0.032], [0.062, 0.062], [0.042, 0.2], [0.031, 0.31], [0.056, 0.326], [0.056, 0.342], [0.03, 0.356], [0, 0.356]], 32), headGeo = new THREE.SphereGeometry(0.064, 24, 16);
function pawn(par, x, z, s, mat, shadow = true) {const G = grp(par, x, 0, z); G.scale.setScalar(s); for (const m of [add(pawnGeo, mat, 0, 0, 0, G), add(headGeo, mat, 0, 0.412, 0, G)]) m.castShadow = m.receiveShadow = shadow; return G;}
const ringPts = (r, n = 24) => Array.from({length: n}, (_, i) => V3(Math.cos(i / n * 2 * PI) * r, 0.007, Math.sin(i / n * 2 * PI) * r));
const JOBS = station(80, 2.3), PS = 0.6, JP = 0.15;
const jobs = Array.from({length: 25}, (_, k) => {const x = (k % 5 - 2) * JP, z = (Math.floor(k / 5) - 2) * JP, solid = pawn(JOBS, x, z, PS, figM), ghost = pawn(JOBS, x, z, PS, ghostP, false), ring = dashPath(ringPts(0.066), 0.026, 0.016, 0.009, redB);
  ghost.children.forEach(m => {m.renderOrder = 2;}); ring.position.set(x, 0, z); JOBS.add(ring); return {solid, ghost, ring};});
const jobSign = sign(JOBS, '1 Figur = 100.000 Jobs', 0, 0.49, 0.5, 0.085);

// ------------------------------------------------------------------ Alltag (links): Grenzstation, Handy, Arbeiten in Spanien
const BRD = station(-80, 2.3), BY = 0.03, VEH = [];
let barrier, priceTag;
{const L = 1.3, D = 0.46; add(rbox(L / 2 - 0.004, BY, D, 0.01), goldBase, -L / 4, BY / 2, 0, BRD); add(rbox(L / 2 - 0.004, BY, D, 0.01), wBlue, L / 4, BY / 2, 0, BRD);
  const RZ = 0.03, lineW = M(0xf4f1e8, {roughness: 0.8}), road = add(new THREE.BoxGeometry(L - 0.012, 0.004, 0.2), M(0x3b3f4c, {roughness: 0.9}), 0, BY + 0.002, RZ, BRD); road.castShadow = false;
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(L - 0.012, 0.0046, 0.006), lineW, 0, BY + 0.0023, RZ + s * 0.092, BRD).castShadow = false;
  for (let k = 0; k < 8; k++) for (const x of [-0.105 - k * 0.07, 0.105 + k * 0.07]) add(new THREE.BoxGeometry(0.034, 0.0046, 0.005), lineW, x, BY + 0.0023, RZ, BRD).castShadow = false;
  add(new THREE.BoxGeometry(0.012, 0.0047, 0.2), lineW, 0, BY + 0.00235, RZ, BRD).castShadow = false;
  // Zollhäuschen mit Schild
  const bx = -0.15, bz = -0.155; add(rbox(0.12, 0.12, 0.1, 0.008), white, bx, BY + 0.06, bz, BRD); add(rbox(0.15, 0.014, 0.13, 0.005), navy, bx, BY + 0.127, bz, BRD); plane(0.08, 0.05, glassM, bx, BY + 0.075, bz + 0.0505, BRD);
  const zt = canvasTex(512, 170, (g, w, h) => {rr(g, 0, 0, w, h, 24, NAVYC); T(g, 'ZOLL', w / 2, h * 0.55, F8(124), '#ffffff');});
  add(rbox(0.16, 0.054, 0.012, 0.004), navy, bx, BY + 0.185, bz, BRD); plane(0.154, 0.05, texMat(zt), bx, BY + 0.185, bz + 0.0063, BRD); for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.006, 0.03, 0.006), steel, bx + s * 0.05, BY + 0.146, bz, BRD);
  // Schranke: Fuß hinter der Straße, der Arm klappt über die waagerechte Achse nach unten
  add(rbox(0.024, 0.1, 0.024, 0.004), white, 0, BY + 0.05, -0.1, BRD); barrier = grp(BRD, 0, BY + 0.088, -0.1);
  const st = canvasTex(64, 512, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? NAVYC : '#f6f2ea'; g.fillRect(0, i * h / 8, w, h / 8 + 1);}});
  const armM = [0, 1, 2, 3, 4, 5].map(i => i === 2 || i === 3 ? texMat(st, {roughness: 0.5}) : i < 2 ? (() => {const t2 = st.clone(); t2.rotation = PI / 2; t2.center.set(0.5, 0.5); t2.needsUpdate = true; return texMat(t2, {roughness: 0.5});})() : white);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.014, 0.27), armM); arm.position.set(0, 0, 0.115); arm.castShadow = true; barrier.add(arm); add(rbox(0.03, 0.03, 0.03, 0.005), dark, 0, 0, -0.03, barrier);
  pole(BRD, -0.52, -0.18, BY, 0.3, BRD.userData.ry, flagTex('DE'), 0.22, 0.147, -1); pole(BRD, 0.52, -0.18, BY, 0.3, BRD.userData.ry, euFlag);
  // Fahrzeuge
  const wheel = (g, x, z, r) => {const w = add(new THREE.CylinderGeometry(r, r, 0.012, 16), tyre, x, r, z, g); w.rotation.x = PI / 2;};
  const truck = col => {const g = grp(BRD); add(new THREE.BoxGeometry(0.184, 0.012, 0.05), dark, 0, 0.024, 0, g); add(rbox(0.128, 0.082, 0.07, 0.006), white, -0.028, 0.03 + 0.041, 0, g); add(rbox(0.05, 0.06, 0.066, 0.009), M(col, {roughness: 0.5}), 0.068, 0.03 + 0.03, 0, g);
    plane(0.03, 0.026, glassM, 0.0935, 0.068, 0, g).rotation.y = PI / 2; for (const x of [-0.07, -0.032, 0.062]) for (const z of [-0.031, 0.031]) wheel(g, x, z, 0.016); return g;};
  const car = col => {const g = grp(BRD); add(rbox(0.11, 0.03, 0.052, 0.011), M(col, {roughness: 0.45}), 0, 0.012 + 0.015, 0, g); add(rbox(0.058, 0.024, 0.046, 0.009), M(0x26314a, {roughness: 0.3, metalness: 0.3}), -0.006, 0.052, 0, g); for (const x of [-0.034, 0.034]) for (const z of [-0.023, 0.023]) wheel(g, x, z, 0.013); return g;};
  const veh = (g, dir, lane, stop, d, t0) => {g.rotation.y = dir > 0 ? 0 : PI; VEH.push({g, dir, z: RZ + lane * 0.047, stop, d, t0});};
  veh(truck(0x3a8f7b), 1, 1, -0.135, 0.09, 0); veh(truck(0xe08a2f), 1, 1, -0.37, 0.06, 0.2); veh(car(0xf2c14e), 1, 1, -0.56, 0.03, 0.4); veh(car(0x8fb3e0), -1, -1, 0.097, 0.1, 0.1); veh(truck(0x5d6f9e), -1, -1, 0.285, 0.08, 0.35);
  // Waren mit Preisschild
  add(new THREE.BoxGeometry(0.11, 0.012, 0.075), M(0xc9a26b), -0.43, BY + 0.006, 0.185, BRD); for (const [x, y, z] of [[-0.455, 0.032, 0.185], [-0.405, 0.032, 0.185], [-0.43, 0.072, 0.185]]) add(rbox(0.046, 0.04, 0.05, 0.004), M(0xd9b98a, {roughness: 0.9}), x, BY + y, z, BRD);
  priceTag = grp(BRD, -0.31, BY, 0.185); add(new THREE.CylinderGeometry(0.004, 0.004, 0.12, 8), steel, 0, 0.06, 0, priceTag); add(rbox(0.12, 0.085, 0.008, 0.004), white, 0, 0.16, 0, priceTag);
  const pt = canvasTex(360, 255, (g, w, h) => {rr(g, 0, 0, w, h, 26, '#fbf8f0'); T(g, '€', w * 0.34, h * 0.54, F8(190), INK); g.fillStyle = NAVYC; g.beginPath(); g.moveTo(w * 0.74, h * 0.14); g.lineTo(w * 0.93, h * 0.5); g.lineTo(w * 0.81, h * 0.5); g.lineTo(w * 0.81, h * 0.86); g.lineTo(w * 0.67, h * 0.86); g.lineTo(w * 0.67, h * 0.5); g.lineTo(w * 0.55, h * 0.5); g.closePath(); g.fill();});
  plane(0.114, 0.08, texMat(pt), 0, 0.16, 0.0043, priceTag);}
// Handy: „Roaming 0 €“, bei „nicht mehr garantiert“ wird der Preis zum roten gestrichelten Umriss
const PH = station(-120, 2.3); PH.scale.setScalar(1.4); let phone2;
{add(rbox(0.24, 0.02, 0.14, 0.008), navy, 0, 0.01, 0, PH); add(rbox(0.05, 0.14, 0.012, 0.004), dark, 0, 0.085, -0.05, PH).rotation.x = 0.5; const B = grp(PH, 0, 0.02, 0.01); B.rotation.x = -0.16; add(rbox(0.17, 0.34, 0.018, 0.02), ink, 0, 0.17, 0, B);
  const scr = two => canvasTex(456, 960, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2c50b4'); gr.addColorStop(1, '#162d6e'); g.fillStyle = gr; g.beginPath(); g.roundRect(0, 0, w, h, 44); g.fill();
    for (let i = 0; i < 4; i++) rr(g, 50 + i * 20, 86 - i * 9, 13, 16 + i * 9, 3, '#ffffff'); T(g, 'EU', 150, 80, F8(34), '#ffffff', 'left'); rr(g, 340, 62, 66, 32, 8, 'rgba(255,255,255,.9)');
    T(g, 'Roaming', w / 2, 300, F8(88), '#ffffff'); T(g, 'Aufpreis in der EU', w / 2, 690, P5(38), 'rgba(255,255,255,.88)');
    if (!two) {rr(g, 68, 400, 320, 210, 34, GOLDC); T(g, '0 €', w / 2, 512, F8(150), INK);}
    else {g.strokeStyle = REDC; g.lineWidth = 12; g.setLineDash([34, 22]); g.lineCap = 'round'; g.beginPath(); g.roundRect(74, 406, 308, 198, 30); g.stroke(); g.setLineDash([]);}
    for (let i = 0; i < 3; i++) rr(g, 70, 780 + i * 44, 316 * [1, 0.8, 0.55][i], 16, 8, 'rgba(255,255,255,.22)');});
  plane(0.152, 0.32, texMat(scr(false), {roughness: 0.25}), 0, 0.17, 0.0093, B); phone2 = plane(0.152, 0.32, new THREE.MeshStandardMaterial({map: scr(true), roughness: 0.25, transparent: true, opacity: 0}), 0, 0.17, 0.0096, B);}
// Spanien: eine Figur mit Koffer steht vor Spaniens Teil an einer geschlossenen Schranke, daneben der Antrag
const thES = angOf('ES'), ESG = grp(scene); ESG.position.copy(pol(thES, 1.56)); ESG.rotation.y = thES; ESG.scale.setScalar(1.45); const PERM = pol(thES - 9.17 * DEG, 2.0); let stamp, permit;
{pawn(ESG, 0, 0, 0.5, gold);   /* goldene Figur: jemand aus Deutschland, hebt sich vom blauen Rand der Scheibe ab */ add(rbox(0.06, 0.07, 0.026, 0.006), M(0x8a5a3c, {roughness: 0.6}), 0.085, 0.035, 0.02, ESG); add(new THREE.TorusGeometry(0.014, 0.0035, 8, 16, PI), dark, 0.085, 0.07, 0.02, ESG);
  for (const s of [-1, 1]) add(rbox(0.02, 0.11, 0.02, 0.004), white, s * 0.16, 0.055, -0.12, ESG);
  const st = canvasTex(512, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? NAVYC : '#f6f2ea'; g.fillRect(i * w / 8, 0, w / 8 + 1, h);}}); add(new THREE.BoxGeometry(0.34, 0.016, 0.014), texMat(st, {roughness: 0.5}), 0, 0.1, -0.12, ESG);
  permit = grp(scene); permit.position.copy(PERM); permit.scale.setScalar(1.2); add(rbox(0.2, 0.024, 0.08, 0.006), navy, 0, 0.012, 0, permit); const P = grp(permit, 0, 0.024, 0); P.rotation.x = -0.1; add(rbox(0.27, 0.35, 0.012, 0.006), navy, 0, 0.165, -0.004, P); add(rbox(0.25, 0.33, 0.012, 0.005), cream, 0, 0.165, 0, P);
  const pt = canvasTex(600, 792, (g, w, h) => {g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, w, h); T(g, 'ANTRAG', 56, 96, F8(92), INK, 'left'); T(g, 'auf Arbeitserlaubnis', 56, 170, P6(42), INK, 'left'); T(g, 'Spanien', 56, 226, P5(36), GREY, 'left');
    rr(g, 56, 290, 150, 180, 14, 'rgba(31,58,138,.14)'); g.fillStyle = 'rgba(31,58,138,.35)'; g.beginPath(); g.arc(131, 352, 32, 0, PI * 2); g.fill(); rr(g, 84, 398, 94, 52, 26, 'rgba(31,58,138,.35)');
    [0.9, 0.7, 0.8, 0.5].forEach((f, k) => rr(g, 240, 304 + k * 44, 300 * f, 18, 9, 'rgba(20,24,38,.13)')); [0.95, 0.85, 0.9].forEach((f, k) => rr(g, 56, 520 + k * 44, 488 * f, 18, 9, 'rgba(20,24,38,.13)'));});
  plane(0.238, 0.318, texMat(pt), 0, 0.165, 0.0065, P);
  const stt = canvasTex(600, 300, (g, w, h) => {g.translate(w / 2, h / 2); g.rotate(-0.13); g.lineWidth = 13; g.strokeStyle = NAVYC; g.beginPath(); g.roundRect(-262, -78, 524, 156, 22); g.stroke(); T(g, 'IN PRÜFUNG', 0, 6, F8(82), NAVYC);});
  stamp = plane(0.22, 0.11, new THREE.MeshStandardMaterial({map: stt, transparent: true, roughness: 0.8}), 0.01, 0.075, 0.0072, P);}

// ------------------------------------------------------------------ Wirtschaft (rechts): Container (Exporte), 100 Würfel (Wirtschaftsleistung)
const CON = station(160, 2.2), CONT = [];
{add(rbox(1.34, 0.02, 0.3, 0.008), goldBase, 0, 0.01, 0.22, CON);
  const CC = [0x2f6fb3, 0xe08a2f, 0x3a8f7b, 0x8d99ae, 0xf2c14e, 0x4b5d8a, 0x5fa3d9, 0xc9793a, 0x6fae9b, 0x7d8697], cg = rbox(0.085, 0.085, 0.2, 0.005);
  const rib = canvasTex(256, 64, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) {g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(i * 16 + 10, 0, 5, h);}});
  for (let i = 0; i < 10; i++) {const go = i < 5, x = ((i % 5) - 2) * 0.25, g = grp(CON, x, go ? 0 : 0.02, go ? -0.06 : 0.22), m = M(CC[(i * 3 + 1) % 10], {roughness: 0.55, map: rib});
    if (go) {add(new THREE.BoxGeometry(0.07, 0.012, 0.19), dark, 0, 0.024, 0, g); for (const z of [-0.07, 0.07]) for (const xx of [-0.036, 0.036]) {const w = add(new THREE.CylinderGeometry(0.016, 0.016, 0.012, 16), tyre, xx, 0.016, z, g); w.rotation.z = PI / 2;}}
    add(cg, m, 0, (go ? 0.03 : 0) + 0.0425, 0, g); add(new THREE.BoxGeometry(0.07, 0.07, 0.003), M(0x23262f, {roughness: 0.6}), 0, (go ? 0.03 : 0) + 0.0425, 0.1, g); if (go) CONT.push({g, k: CONT.length});}}
const CUB = station(120, 2.3), CP = 0.076, CS = 0.06, cubeIM = new THREE.InstancedMesh(rbox(CS, CS, CS, 0.007), goldBar, 100), cubeGhost = [];
{add(rbox(0.86, 0.02, 0.86, 0.01), navy, 0, 0.01, 0, CUB); cubeIM.castShadow = cubeIM.receiveShadow = true; cubeIM.frustumCulled = false; CUB.add(cubeIM); sign(CUB, '1 Würfel = 1 %', 0, 0.55, 0.4, 0.085);
  // die Würfel, die fehlen werden: vordere Reihe rechts, fünf ganze und sechs Zehntel des nächsten
  const wire = (w, x) => {const e = w / 2, h = CS / 2, c = [[-e, -h, -h], [e, -h, -h], [e, -h, h], [-e, -h, h]], pos = []; for (let i = 0; i < 4; i++) {const a = c[i], b = c[(i + 1) % 4]; pos.push(a[0], a[1], a[2], b[0], b[1], b[2], a[0], -a[1], a[2], b[0], -b[1], b[2], a[0], a[1], a[2], a[0], -a[1], a[2]);}
    const geo = new LineSegmentsGeometry(); geo.setPositions(pos); const G = grp(CUB, x, 0.02 + h, 4.5 * CP), lm = lineM.clone(), fm = ghostP.clone(), ls = new LineSegments2(geo, lm); lm.transparent = true; lm.resolution.set(W, H); ls.computeLineDistances(); ls.renderOrder = 3; G.add(ls);
    const f = new THREE.Mesh(new THREE.BoxGeometry(w, CS, CS), fm); f.renderOrder = 2; G.add(f); G.visible = false; G.userData.lm = lm; G.userData.fm = fm; return G;};
  for (let j = 0; j < 5; j++) cubeGhost.push(wire(CS, (4.5 - j) * CP)); cubeGhost.push(wire(CS * 0.6, -0.5 * CP + CS * 0.2));}
const cubeD = new THREE.Object3D();
function setCubes(u) {for (let iz = 0; iz < 10; iz++) for (let ix = 0; ix < 10; ix++) {let sx = 1, s = 1, dx = 0; if (iz === 9 && ix >= 5) {s = 1 - sm(cl(u - (9 - ix)));} else if (iz === 9 && ix === 4) {sx = 1 - 0.6 * sm(cl((u - 5) / 0.6)); dx = -CS * (1 - sx) / 2;}
    cubeD.position.set((ix - 4.5) * CP + dx, 0.02 + CS / 2, (iz - 4.5) * CP); cubeD.scale.set(sx * s, s, s); cubeD.updateMatrix(); cubeIM.setMatrixAt(iz * 10 + ix, cubeD.matrix);}
  cubeIM.instanceMatrix.needsUpdate = true; cubeGhost.forEach((g, j) => {const a = sm(cl((u - j - 0.2) / (j < 5 ? 0.5 : 0.35))); g.visible = a > 0.001; g.userData.fm.opacity = 0.5 * a; g.userData.lm.opacity = a;});}   // der rote Würfel blendet weich ein, während der goldene schrumpft (er sprang vorher in einem Bild ins Bild)

// ------------------------------------------------------------------ Nettobeitrag: Münzen fliegen von Deutschland zur Mitte und (weniger) zurück; eine Figur mit „157 €“
const NOUT = 6, NBACK = 3, coinGeo = new THREE.CylinderGeometry(0.046, 0.046, 0.012, 28), COINS = Array.from({length: NOUT + NBACK}, (_, k) => {const m = add(coinGeo, goldBar); m.visible = false; return {m, out: k < NOUT, k: k < NOUT ? k : k - NOUT};});
const CA = V3(-0.05, HT + 0.03, 1.42), CB = V3(-0.11, HT + 0.07, 0.5), CC2 = V3(0.11, HT + 0.07, 0.5), CD = V3(0.05, HT + 0.03, 1.42);
const HEAD = grp(scene, -0.32, 0, 2.03); pawn(HEAD, 0, 0, 0.8, figM); const headTag = grp(scene, -0.32, 0, 1.94);
{add(new THREE.CylinderGeometry(0.0045, 0.0045, 0.3, 8), steel, 0, 0.15, 0, headTag); const P = grp(headTag, 0, 0.34, 0); headTag.userData.P = P; add(rbox(0.24, 0.1, 0.01, 0.005), white, 0, 0, 0, P);
  const t = canvasTex(576, 240, (g, w, h) => {rr(g, 0, 0, w, h, 30, '#fbf8f0'); T(g, '157 €', w / 2, h * 0.54, F8(150), INK);}); plane(0.234, 0.094, texMat(t), 0, 0, 0.0055, P);}

// ------------------------------------------------------------------ Kamera: eine einzige durchgehende Fahrt um das Modell, keine Schnitte
const dirOf = (az, el) => {const Az = az * DEG, E = el * DEG; return V3(Math.cos(E) * Math.sin(Az), Math.sin(E), Math.cos(E) * Math.cos(Az));};
// Pose: Blickpunkt t, Richtung az (fortlaufend gezählt, damit die Fahrt immer in dieselbe Richtung um das Modell läuft), Höhe el, Abstand d, Richtung des Lichts la
function pose(pts, az, el, band = {}) {const B = {x0: 60, x1: 1020, y0: 560, y1: 1380, ...band}, dir = dirOf(az, el), box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 60; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(cam.fov / 2 * DEG), right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {p: t.clone().addScaledVector(dir, d), t, az, el, d, la: az - 35};}
// Zwischen zwei Posen fährt die Kamera auf einem Bogen: Richtung, Höhe und Abstand werden einzeln überblendet (der Abstand im Verhältnis, damit das Heran- und Wegfahren gleichmäßig wirkt)
const mixS = (a, b, u, lift = 0) => {const k = 4 * u * (1 - u), az = lerp(a.az, b.az, u), el = lerp(a.el, b.el, u) + 4 * lift * k, d = a.d * Math.pow(b.d / a.d, u) * (1 + 0.14 * lift * k), t = a.t.clone().lerp(b.t, u);
  return {t, az, el, d, la: lerp(a.la, b.la, u), p: t.clone().addScaledVector(dirOf(az, el), d)};};
const lp = (g, x0, x1, y0, y1, z0, z1) => {g.updateMatrixWorld(true); return boxPts(x0, x1, y0, y1, z0, z1).map(p => g.localToWorld(p));};
const circ = (r, y = 0, n = 28) => Array.from({length: n}, (_, i) => V3(Math.cos(i / n * 2 * PI) * r, y, Math.sin(i / n * 2 * PI) * r));
const camOff = (az, lat, fwd) => {const a = az * DEG; return V3(Math.cos(a) * lat + Math.sin(a) * fwd, 0, -Math.sin(a) * lat + Math.cos(a) * fwd);};   // Versatz aus Sicht der Kamera: nach rechts, zur Kamera hin
const DISC = [...circ(R2, 0), ...circ(1.3, 0.57)], BND = {x0: 40, x1: 1040, y0: 590, y1: 1310};
const PARLPTS = [-47, -33].flatMap(d => [pol((d - 5.4) * DEG, 2.1), pol((d + 5.4) * DEG, 2.1), pol((d - 4.2) * DEG, 2.68), pol((d + 4.2) * DEG, 2.68), pol(d * DEG, 2.3, 0.075), pol(d * DEG, 2.62, 0.1)]);
const LJ = [...lp(LOS, -0.4, 0.4, 0, 0.66, -0.44, 0.6), ...lp(JOBS, -0.42, 0.42, 0, 0.3, -0.4, 0.58)], AZES = thES / DEG - 6.67;   // Blick auf Spanien: zwischen Figur und Antrag
const NETPTS = [...lp(SAV, -0.26, 0.26, 0, 0.32, -0.2, 0.36), ...lp(LOS, -0.4, 0.4, 0, 0.66, -0.44, 0.62), ...lp(JOBS, -0.42, 0.42, 0, 0.3, -0.4, 0.58), V3(-0.5, 0, 2.03), V3(-0.56, 0.62, 1.94), V3(0, 0.56, 1.87), V3(0, HT + 0.14, 0.3), pol(-68 * DEG, 1.8), pol(-65 * DEG, 1.8)];   // mit dem linken Rand des Teppichs, damit der Kreis links nicht angeschnitten ist
const PO = {
  s1a: pose([...DISC, V3(-0.16, 0, 2.04), V3(0.16, 0, 2.04)], 0, 43, BND),                                                                      // Hook: die Scheibe genau von vorn
  s1b: pose([...DISC, ...circ(RC), ...lp(SAV, -0.2, 0.2, 0, 0.1, -0.18, 0.2), ...lp(LOS, -0.36, 0.36, 0, 0.14, -0.42, 0.42)], 15, 40, {...BND, x0: 30, x1: 1050}),   // die zwei Stapel vor der Scheibe
  s2a: pose([...circ(0.66, HT), V3(0, 0.86, 0), pol(-70 * DEG, 1.24, HT), pol(-40 * DEG, 1.24, HT), pol(-10 * DEG, 1.24, HT)], -40, 35, {...BND, x0: 215, x1: 865}),   // nah am Vertrag auf der Mitte; das goldene Teil bleibt als Block unten rechts im Bild (enger oder steiler wird daraus nur ein schmaler Streifen am Rand)
  s2b: pose(PARLPTS, -40, 38, {...BND, x0: 60, x1: 1020, y0: 676}),                                                                              // Bundestag und Bundesrat, genau von vorn
  s3a: pose(lp(BRD, -0.7, 0.7, 0, 0.36, -0.26, 0.3), -80, 27, {...BND, y0: 760}),
  s3b: pose(lp(PH, -0.2, 0.2, 0, 0.39, -0.1, 0.1), -120, 24, {x0: 270, x1: 810, y0: 690, y1: 1310}),
  s3c: pose([...lp(ESG, -0.16, 0.2, 0, 0.26, -0.14, 0.06), PERM.clone().add(camOff(AZES, 0.034, 0.18)), PERM.clone().add(V3(0, 0.44, 0)), pol(thES, 1.17, 0.45)], AZES, 26, {x0: 240, x1: 1020, y0: 700, y1: 1310}),   // Band nach rechts versetzt: die Passpunkte reichen rechts weiter als das Sichtbare, so sitzt das Motiv mittig
  s4a: pose(lp(CON, -0.7, 0.7, 0, 0.34, -0.86, 0.4), -200, 34, {...BND, y0: 700}),
  s4b: pose(lp(CUB, -0.5, 0.5, 0, 0.1, -0.46, 0.62), -240, 40, {...BND, y0: 740}),
  s4c: pose(LJ, -323, 32, {...BND, x0: 62, x1: 1062, y0: 700}),                                                                                                    // Schaden und Jobs zusammen, von der Seite des Stapels
  s4d: pose(LJ, -326, 33, {...BND, x0: 62, x1: 1062, y0: 700}),
  s5a: pose(NETPTS, -335, 37, {...BND, x0: 49, x1: 1069, y0: 705, y1: 1375}),                                                                                               // Nettobeitrag und Rechnung: Deutschlands Teil, die Ersparnis und der Schaden in einem Bild
  s5b: pose(NETPTS, -338, 37, {...BND, x0: 49, x1: 1069, y0: 705, y1: 1375}),   // die langsame Fahrt dreht in dieselbe Richtung weiter wie alle Flüge
  s6a: pose([...circ(RW), V3(0, 0.86, 0)], -360, 49, {x0: 24, x1: 1056, y0: 450, y1: 1120}),                                                      // Schluss: das ganze Modell genau von vorn, links und rechts gleich
  s6b: pose([...circ(RW), V3(0, 0.86, 0)], -360, 50, {x0: 6, x1: 1074, y0: 440, y1: 1136})};
for (const [a, b] of [['s1a', 's1b'], ['s4c', 's4d'], ['s5a', 's5b'], ['s6a', 's6b']]) PO[b].la = PO[a].la;   // bei den langsamen Fahrten bleibt das Licht stehen, sonst wandern die Schatten
if (Q.has('pose')) {const f = k => V3(...Q.get(k).split(',').map(Number)), o = {p: f('dp'), t: f('dt'), az: +(Q.get('daz') || 0)}, dv = o.p.clone().sub(o.t); o.d = dv.length(); o.el = Math.asin(dv.y / o.d) / DEG; o.la = o.az - 35; PO[Q.get('pose')] = o;}
const T3 = {c0: A.wer - 0.35};
// Fahrten (Beginn, Ende in Stimm-Zeit): sie liegen in den Pausen und Überleitungen der Stimme, dazwischen steht die Kamera ruhig
const MV = {hook: [2.2, 7.2], law: [A.hier + 0.3, A.art - 0.35], parl: [A.inD - 1.45, A.inD + 0.55], brd: [A.das1 - 0.3, A.an - 0.15], ph: [A.roam - 0.8, A.roam + 0.65], es: [A.wer - 0.5, A.wer + 1.0],   /* beide Schwenks länger: sie waren mit Abstand die schnellsten */ con: [A.am - 0.35, A.denn - 0.3],
  cub: [A.inst - 0.85, A.inst + 0.55], loss: [A.zus - 0.95, A.zus + 0.85], net: [A.sparen - 0.3, A.sparen + 1.2], fin: [A.was2 - 0.4, A.was2 + 1.3]};
const ss = u => u * u * u * (u * (6 * u - 15) + 10);   // weiches An- und Abfahren ohne Ruck
const TRACK = [[MV.hook, 's1b', sm], [MV.law, 's2a', ss], [MV.parl, 's2b', ss], [MV.brd, 's3a', ss], [MV.ph, 's3b', ss], [MV.es, 's3c', ss], [MV.con, 's4a', ss], [MV.cub, 's4b', ss], [MV.loss, 's4c', ss, 1],
  [[MV.loss[1], MV.net[0]], 's4d', sm], [MV.net, 's5a', ss], [[MV.net[1], MV.fin[0]], 's5b', sm], [MV.fin, 's6a', ss], [[MV.fin[1], END_V], 's6b', sm]];
const poseAt = v => {let cur = PO.s1a; for (const [[a, b], name, ease, lift = 0] of TRACK) {if (v <= a) break; cur = v >= b ? PO[name] : mixS(cur, PO[name], ease(seg(v, a, b)), lift);} return cur;};
Object.assign(key.shadow.camera, {left: -3.7, right: 3.7, top: 3.7, bottom: -3.7, near: 1, far: 30}); key.shadow.camera.updateProjectionMatrix(); key.target.position.set(0, 0, 0); key.target.updateMatrixWorld();
let AZ = 0;
// Tiefenpuffer: Die vordere Schnittebene liegt in jedem Bild so nah wie möglich am Modell, sonst flimmern in weiten Einstellungen alle aufgelegten Flächen (Schilder, Vertrag, Sterne)
const DEPTH_C = V3(0, 0.3, 0), DEPTH_R = 3.7, _fwd = V3(0, 0, 0);
function fitDepth() {cam.getWorldDirection(_fwd); const s = -_fwd.y, den = s + Math.tan(cam.fov * DEG / 2) * Math.sqrt(Math.max(0, 1 - s * s)), floor = den > 1e-3 ? cam.position.y / den : 1e9;
  cam.near = Math.max(0.05, 0.8 * Math.min(cam.position.distanceTo(DEPTH_C) - DEPTH_R, floor)); cam.updateProjectionMatrix();}
function camAt(v) {const ps = poseAt(v); cam.position.copy(ps.p); cam.lookAt(ps.t); AZ = ps.az * DEG;
  cam.updateMatrixWorld(); fitDepth();
  const la = ps.la * DEG; key.position.set(6.1 * Math.sin(la), 7, 6.1 * Math.cos(la));   // das Licht kommt immer von links vorn, wie auf einem Drehteller
  const f = ss(seg(v, MV.fin[0], MV.fin[1])); const o = -150 * f; shadeT.style.background = f > 0 ? `linear-gradient(to bottom,rgba(233,226,214,1) 0,rgba(233,226,214,1) ${470 + o}px,rgba(233,226,214,.96) ${505 + o}px,rgba(233,226,214,.5) ${550 + o}px,rgba(233,226,214,0) ${600 + o}px)` : '';}   // am Schluss gibt der obere Verlauf mehr Platz für das ganze Modell frei
const shadeT = document.getElementById('shadeT');

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), vizEl = $('viz'), vg = vizEl.getContext('2d');
const fadeIn = (v, a, b, f = 0.22) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const TITLES = [[-1, A.es - 0.15, 'Deutschland raus<br>aus der EU?'], [A.hier - 0.05, S.s2, 'Hier ist<br>die Rechnung'],
  [S.s3, A.zoll - 0.3, 'Das würdest<br>du merken'], [A.zoll - 0.25, A.waren - 0.05, 'Wieder<br>Zollkontrollen'], [A.waren, A.roam - 0.05, 'Waren könnten<br>teurer werden'],
  [A.roam, A.wer - 0.05, 'Roaming<small>wäre nicht mehr garantiert kostenlos</small>'], [A.wer, S.s4, 'Arbeiten<br>in Spanien<small>bräuchte womöglich eine Genehmigung</small>'],
  [S.s4, A.denn + 0.15, 'Am härtesten:<br>die Wirtschaft'], [A.inst, A.um + 0.05, 'Studie des<br>IW Köln<small>Institut der deutschen Wirtschaft, 2024</small>'],
  [S.s5, A.n131 - 0.1, 'Der Nettobeitrag<small>was Deutschland mehr einzahlt,<br>als zurückkommt</small>'], [S.s6, Q_CARD, 'Was meinst du?']];
const NUMS = [[A.es - 0.1, A.und1 - 0.03, '13 Mrd. €', 'würde Deutschland im Jahr sparen'], [A.und1, A.hier - 0.1, `<span style="color:${REDC}">gut 10-mal</span>`, 'so viel würde es verlieren,<br>laut einer Studie'],
  [S.s2, A.inD - 0.05, 'Artikel 50', 'EU-Vertrag: Jedes Mitglied<br>darf austreten'], [A.inD, S.s3, '2/3', 'Mehrheit in Bundestag und Bundesrat,<br>nach Ansicht vieler Juristen'],
  [A.denn + 0.2, A.inst - 0.05, 'rund 50 %', 'der deutschen Exporte gehen<br>in andere EU-Länder'],
  [A.um + 0.1, N690 - 0.05, '−5,6 %', 'Wirtschaftsleistung nach fünf Jahren'], [N690, A.jobs - 0.03, '690 Mrd. €', 'weniger Wirtschaftsleistung,<br>in fünf Jahren zusammengerechnet'],
  [A.jobs, S.s5, '2,5 Mio.', 'Jobs weniger, schätzt die Studie'], [A.n131 - 0.05, A.etwa157 - 0.03, '13,1 Mrd. €', 'Nettobeitrag Deutschlands 2024'], [A.etwa157, A.ueber - 0.03, '157 €', 'pro Kopf im Jahr'],
  [A.ueber, A.der - 0.03, '65 Mrd. €', 'Ersparnis über fünf Jahre<br>(5 × 13,1 Mrd. €, gerundet)'], [A.der, S.s6, `<span style="color:${REDC}">gut 10-mal</span>`, 'so groß wäre der geschätzte Schaden:<br>690 Mrd. € in fünf Jahren']];
const SRCS = [[-1, S.s2, 'Quellen: IW Köln (IW-Trends 2/2024), bpb · Modell vereinfacht'], [S.s2, S.s3, 'Quellen: Art. 50 EUV, Art. 23 und 79 GG, LTO, Uni Erfurt · Modell vereinfacht'],
  [S.s3, S.s4, 'Quelle: EU-Roamingverordnung · Modell vereinfacht'], [S.s4, S.s5, 'Quellen: Destatis, IW Köln (IW-Trends 2/2024) · Modell vereinfacht'],
  [S.s5, S.s6, 'Quellen: bpb, IW Köln · Stand 15.12.2026 · Geldflüsse vereinfacht'], [S.s6, OUT0, 'Quellen: IW Köln, bpb, Destatis · Stand 15.12.2026 · Modell vereinfacht']];
const SUBS = (() => {const groups = ['Was wäre, wenn Deutschland', 'aus der EU austritt?', 'Es würde 13 Milliarden Euro', 'im Jahr sparen', 'und laut einer Studie', 'gut zehnmal so viel verlieren.', 'Hier ist die Rechnung.',
  'Erlaubt wäre das nach Artikel 50', 'des EU-Vertrags,', 'in Deutschland bräuchte es dafür', 'aber wohl eine Zweidrittelmehrheit.', 'Das würdest du merken:', 'An der Grenze könnten wieder', 'Zollkontrollen kommen,',
  'und viele Waren', 'könnten teurer werden.', 'Kostenloses Roaming wäre', 'nicht mehr garantiert,', 'und wer in Spanien arbeiten will,', 'bräuchte womöglich eine Genehmigung.',
  'Am härtesten träfe es die Wirtschaft,', 'denn rund die Hälfte', 'der deutschen Exporte', 'geht in andere EU-Länder.', 'Das Institut der deutschen Wirtschaft', 'schätzt, dass die Wirtschaftsleistung', 'nach fünf Jahren',
  'um 5,6 Prozent niedriger läge.', 'Zusammengerechnet wären das', 'rund 690 Milliarden Euro', 'und etwa zweieinhalb Millionen Jobs.', 'Sparen würde Deutschland', 'seinen Nettobeitrag:',
  '2024 zahlte es 13,1 Milliarden Euro', 'mehr an die EU, als zurückkam,', 'etwa 157 Euro pro Kopf.', 'Über fünf Jahre sind das', 'rund 65 Milliarden.', 'Der geschätzte Schaden', 'wäre gut zehnmal so groß.',
  'Was meinst du:', 'Stünde Deutschland ohne die EU', 'besser oder schlechter da?', 'Schreib es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] < s[1] + 0.3 ? all[k + 1][0] : s[1], s[2]] : s);   // folgt die nächste Zeile gleich, bleibt die alte bis dahin stehen (sonst blinkt der Untertitel für ein Bild)
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
const SUB_HIDE = new Set(['Hier ist die Rechnung.', 'Das würdest du merken:', 'Was meinst du:']);   // dieselben Worte stehen dort schon groß als Titel
let lastT = '', lastN = '', lastS = '', lastR = '';
function texts(v) {
  const t = TITLES.find(x => v >= x[0] && v < x[1]); if ((t ? t[2] : '') !== lastT) {lastT = t ? t[2] : ''; titleEl.innerHTML = lastT;} titleEl.style.opacity = t ? fadeIn(v, t[0], t[1]) : 0;
  const n = NUMS.find(x => v >= x[0] && v < x[1]); if (n) {const big = n[2] === '690 Mrd. €' ? Math.round(690 * eo(seg(v, N690, A.n690E - 0.2))) + ' Mrd. €' : n[2], h = big + '<small>' + n[3] + '</small>'; if (h !== lastN) {lastN = h; numEl.innerHTML = h;}} numEl.style.opacity = n ? fadeIn(v, n[0], n[1]) : 0;
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < Q_CARD && !SUB_HIDE.has(s[2]) ? 1 : 0;   // ab der Frage-Karte steht der Text in der Karte
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = 1 - seg(v, OUT0, OUT0 + 0.3);}
// Frage an die Zuschauer (2D): Karte mit der Frage, zwei große Antwort-Kacheln, ein Wort reicht als Kommentar
function viz(v) {const g = vg; g.clearRect(0, 0, W, H); const a = fadeIn(v, Q_CARD, OUT0 + 0.3, 0.3); if (a <= 0) return; g.save(); g.globalAlpha = a; const y0 = 1150 + (1 - eo(seg(v, Q_CARD, Q_CARD + 0.5))) * 40;
  g.shadowColor = 'rgba(30,30,50,.18)'; g.shadowBlur = 30; g.shadowOffsetY = 8; rr(g, 80, y0, 920, 170, 34, 'rgba(255,255,255,.97)'); g.shadowColor = 'transparent';
  T(g, 'Stünde Deutschland ohne die EU', 540, y0 + 60, F8(48), INK); T(g, 'besser oder schlechter da?', 540, y0 + 119, F8(48), INK);
  [[A.besser, 80, 'BESSER', '#2a4fb0', '#ffffff'], [A.schlechter, 560, 'SCHLECHTER', GOLDC, INK]].forEach(([t0, x, txt, bg, fg]) => {const q = back(seg(v, t0, t0 + 0.4)); if (q <= 0) return;
    g.save(); g.globalAlpha = a * Math.min(1, q * 1.5); g.translate(x + 220, y0 + 280); g.scale(0.8 + 0.2 * q, 0.8 + 0.2 * q); rr(g, -220, -80, 440, 160, 30, bg); T(g, txt, 0, 4, F8(60), fg); g.restore();});
  g.globalAlpha = a * seg(v, A.schreib + 0.05, A.schreib + 0.45); rr(g, 240, y0 + 390, 600, 84, 42, 'rgba(20,24,38,.86)'); T(g, 'Schreib es in die Kommentare', 540, y0 + 437, P6(36), '#ffffff'); g.restore();}

// ------------------------------------------------------------------ Outro (2D): Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1372;   // das Logo steht unter dem Modell, nicht auf dem roten Stapel
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DOT.actualBoundingBoxRight - endG.measureText('f').actualBoundingBoxLeft) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let k = 0; k < 8; k++) LETX.push(LX + endG.measureText('function'.slice(0, k)).width);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zustand des Modells zur Stimm-Zeit v
const pp = (g, s) => {g.visible = s > 0.001; g.scale.setScalar(Math.max(0.001, s));};
// Stationen tauchen auf, wenn die Kamera hinfährt, und verschwinden, wenn sie weiterzieht; bei der Rückfahrt am Schluss erscheinen alle wieder, in der Reihenfolge der Geschichte
const ALL0 = MV.fin[0] + 0.2, rise = (v, t0, d = 0.45) => eo(seg(v, t0, t0 + d)), pres = (v, tin, tout, k, f = pop) => Math.max(Math.min(f(v, tin), 1 - sm(seg(v, tout, tout + 0.3))), f(v, ALL0 + k * 0.09)),
  vis = (v, tin, tout, k, f = pop) => Math.max(v < tout ? f(v, tin) : 0, f(v, ALL0 + k * 0.09));   // vis: verschwindet erst, wenn die Station nicht mehr im Bild ist
const arc = (a, b, s, hgt) => {const p = a.clone().lerp(b, s); p.y += 4 * hgt * s * (1 - s); return p;};
function model(v) {
  // Deutschland: ab dem ersten Bild fährt das Teil heraus und wird über Creme gold (kein grauer Zwischenton), dann leuchtet die Lücke rot
  de.g.position.set(0, 0, DR * sm(seg(v, -0.1, 1.5))); {const g2 = sm(seg(v, 0.15, 0.7)); de.m.color.copy(C0).lerp(CREAMCOL, sm(seg(v, -0.1, 0.25))).lerp(GOLDCOL, g2); de.m.metalness = 0.5 * g2; de.m.roughness = lerp(0.5, 0.36, g2); de.m.clearcoat = 0.2 * (1 - g2);} fill.material.opacity = 0.42 * sm(seg(v, 0.8, 1.9)); outline.show(seg(v, 0.8, 2.0));
  // Stapel: 13 Barren Ersparnis im Jahr, 138 fehlende Barren im Jahr; später 65 und 690 über fünf Jahre
  save.set(v < S.s5 ? 13 * seg(v, A.n13 - 0.1, A.sparen1 + 0.2) : 13 + 52 * sm(seg(v, A.ueber + 0.1, A.n65 + 0.6))); pp(savSign, v >= MV.law[1] ? 1 : 0);   // Schilder erst, wenn sie groß genug zum Lesen sind (sie kommen dazu, während der Stapel nicht im Bild ist)
  loss.set(v < S.s4 ? 138 * eo(seg(v, A.gut1 - 0.2, A.gut1 + 1.3)) : Math.max(138, 690 * eo(seg(v, N690, A.n690E + 0.5))), seg(v, A.gut1 - 0.5, A.gut1 + 0.3)); pp(losSign, v >= MV.loss[0] ? 1 : 0); LOS.visible = v < MV.law[1] || v >= MV.loss[0];
  // Recht
  pp(treaty, vis(v, A.art - 0.3, MV.parl[1], 0)); treaty.rotation.y = AZ;
  PARL.forEach((p, i) => {const s = vis(v, A.inD - 0.35 + i * 0.18, MV.brd[1], 1 + i * 0.5); pp(p.G, s); pp(p.sg, s); p.segs.forEach((m, k) => {const g2 = k < 2 ? sm(seg(v, A.zweiD - 0.15 + i * 0.3 + k * 0.22, A.zweiD + 0.2 + i * 0.3 + k * 0.22)) : 0; m.material.color.copy(WHITECOL).lerp(GOLDCOL, g2); m.material.metalness = 0.5 * g2;});});
  // Alltag
  const on3 = v >= MV.brd[0]; pp(BRD, vis(v, MV.brd[0] + 0.1, MV.ph[1], 2, rise)); pp(PH, 1.4 * vis(v, MV.ph[0] + 0.1, MV.es[1], 3, rise)); pp(ESG, 1.45 * pres(v, T3.c0, MV.con[0] + 0.12, 4)); pp(permit, 1.2 * pres(v, A.spanien - 0.35, MV.con[0] + 0.2, 4.5));   // Spanien läge sonst am Rand des Container-Bilds
  if (on3) {const lo = sm(seg(v, A.zoll - 0.3, A.zoll + 0.4)); barrier.rotation.x = -(1 - lo) * 1.3;
    for (const c of VEH) c.g.position.set(c.stop - c.dir * c.d * Math.pow(1 - seg(v, A.an - 0.4 + c.t0, A.zoll + 0.5 + c.t0), 2), BY + 0.004, c.z);
    pp(priceTag, pop(v, A.teurer - 0.3)); phone2.material.opacity = sm(seg(v, A.nicht - 0.05, A.nicht + 0.3)); permit.rotation.y = AZ; pp(stamp, pop(v, A.geneh + 0.1, 0.3)); PH.rotation.y = v >= ALL0 ? AZ : PH.userData.ry;}   // im Schlussbild dreht sich das Handy zur Kamera (es ist bis dahin ausgeblendet), sonst sähe man nur die Rückseite
  // Wirtschaft
  const on4 = v >= MV.con[0]; pp(CON, vis(v, MV.con[0] + 0.1, MV.cub[1], 5.2, rise)); pp(CUB, pres(v, MV.cub[0] + 0.1, MV.loss[0] + 0.1, 6.2, rise)); JOBS.visible = v >= MV.loss[0];
  if (on4) {for (const c of CONT) {const u = seg(v, A.haelfte - 0.1 + c.k * 0.24, A.haelfte + 1.3 + c.k * 0.24); c.g.position.z = lerp(-0.06, -0.72, eio(u)); pp(c.g, 1 - sm(seg(u, 0.86, 1)));}
    setCubes(5.6 * seg(v, A.n56 - 0.1, A.n56 + 1.5));
    jobs.forEach((j, k) => {const f = seg(v, A.zweiein + k * 0.05, A.zweiein + 0.3 + k * 0.05); pp(j.solid, PS * (1 - sm(f))); pp(j.ghost, PS * back(f)); j.ring.show(f);});}
  // Nettobeitrag
  const on5 = v >= S.s5 && v < S.s6 + 99; const hk = v >= S.s5 ? 1 - sm(seg(v, A.ueber - 0.45, A.ueber - 0.15)) : 0; pp(HEAD, hk * pop(v, A.etwa157 - 0.2)); pp(headTag, 1.6 * hk * pop(v, A.etwa157 - 0.05)); headTag.userData.P.rotation.y = AZ;
  for (const c of COINS) {const rate = 0.6, n = c.out ? NOUT : NBACK, s = (v - (A.n2024 - 0.3)) * rate - c.k / n, m = Math.floor(s), f = s - m, launch = A.n2024 - 0.3 + (m + c.k / n) / rate, ok = on5 && s >= 0 && launch <= A.etwa157 - 1.2;
    c.m.visible = ok; if (!ok) continue; c.m.position.copy(c.out ? arc(CA, CB, f, 0.4) : arc(CC2, CD, f, 0.4)); c.m.rotation.set(f * PI * 3, 0, 0.3); c.m.scale.setScalar(Math.max(0.001, 1.3 * sm(seg(f, 0, 0.12)) * (1 - sm(seg(f, 0.88, 1)))));}
  wave(v, AZ);}
function setT(v) {camAt(v); model(v); texts(v); viz(v); outro(v);}
if (Q.has('clean')) ['ov', 'viz', 'shade', 'shadeT', 'end'].forEach(id => {document.getElementById(id).style.display = 'none';});
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = TRACK.map(m => m[0]); window.ANCH = {A, S, OUT0, END_V, Q_CARD, N690, T3, MV};
window.DBG = {renderer, scene, cam, THREE, PO, poseAt, G: {wedge: de.g, treaty, parl0: PARL[0].G, parl1: PARL[1].G, BRD, PH, ESG, permit, CON, CUB, SAV, LOS, JOBS, HEAD}};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {const v = f / FPSQ - VO; setT(v); renderer.render(scene, cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; setT(v0); renderer.render(scene, cam);} window.ready = true;
