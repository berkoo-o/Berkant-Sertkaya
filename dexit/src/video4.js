// „Was wäre, wenn Deutschland aus der EU austritt?“, Fassung 4 (15.12.2026): eigene Szene mit eigener Animation für jede Stelle
// (Wunsch des Nutzers: „Kannst du keine eigenen Animationen machen für die Stellen …? Muss das alles in einer Animation sein?“).
// Look aus Stiltest A3: helles Studio, EU-Blau, Gold für Deutschland, Rot nur für das, was fehlt. Die Scheibe aus 27 Teilen steht nur am Anfang und am Schluss.
// 14 Einstellungen mit harten Schnitten; jede Szene ist eine eigene „Bühne“ (Gruppe im Ursprung), sichtbar ist immer nur die Bühne der laufenden Einstellung.
// Einheiten: 1 Goldbarren = 1 Mrd. €, 1 Würfel = 1 % Wirtschaftsleistung, 1 Figur = 100.000 Jobs. Stimme und Text wie Fassung 2 (voice/words.json, Take 1).
// v = Stimm-Zeit; alle Zeiten hängen an Wörtern der Stimme (A.…). ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render.
import {THREE, W, H, PI, RED, V3, setup, canvasTex, T, rbox, boxPts, fontsReady} from './common.js';
import {EU, flagTex, starGeo, dashPath, rrect2} from './eu.js';
import {LineSegments2} from 'three/addons/lines/LineSegments2.js';
import {LineSegmentsGeometry} from 'three/addons/lines/LineSegmentsGeometry.js';
import {LineMaterial} from 'three/addons/lines/LineMaterial.js';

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
// Schnitte: jede Einstellung beginnt kurz vor dem ersten Wort, zu dem sie gehört
const C = {c2: A.es - 0.15, c3: S.s2, c4: A.inD - 0.12, c5: S.s3, c6: A.roam - 0.1, c7: A.wer - 0.1, c8: S.s4, c9: A.inst - 0.1, c10: A.zus - 0.1, c11: S.s5, c12: A.etwa157 - 0.1, c13: A.ueber - 0.1, c14: S.s6};

// ------------------------------------------------------------------ Szene, Materialien, Helfer
const {renderer, scene, cam, key} = setup({env: 0.45, hemi: 0.72, key: 2.4, sky: 0xffffff, ground: 0xcfc4b3, shadowR: 6});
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
function mkFlag(tex, w, h, par, x, y, z, ry) {const g = grp(par, x, y, z), geo = new THREE.PlaneGeometry(w, h, 14, 1); geo.translate(w / 2 + 0.007, 0, 0);
  add(geo, new THREE.MeshStandardMaterial({map: tex, roughness: 0.75, side: THREE.DoubleSide}), 0, 0, 0, g).receiveShadow = false;
  flags.push({g, geo, base: geo.attributes.position.array.slice(), w, ph: flags.length * 1.7, ry}); return g;}
function wave(t, az) {for (const f of flags) {const p = f.geo.attributes.position; for (let i = 0; i < p.count; i++) {const x = f.base[i * 3]; p.setZ(i, Math.sin(x * 24 - t * 4.5 + f.ph) * 0.011 * Math.max(0, x) / f.w);}
    p.needsUpdate = true; f.geo.computeVertexNormals(); f.g.rotation.y = az - f.ry;}}
const pole = (par, x, z, y0, len, ry, tex, fw = 0.22, fh = 0.147) => {add(new THREE.CylinderGeometry(0.022, 0.026, 0.012, 20), steel, x, y0 + 0.006, z, par); add(new THREE.CylinderGeometry(0.0055, 0.0055, len, 10), steel, x, y0 + len / 2, z, par);
  add(new THREE.SphereGeometry(0.011, 12, 8), gold, x, y0 + len + 0.006, z, par); return mkFlag(tex, fw, fh, par, x, y0 + len - fh / 2 - 0.0115, z, ry);};
const euFlag = canvasTex(360, 240, (g, w, h) => {g.fillStyle = '#1f3f9e'; g.fillRect(0, 0, w, h); euStars(g, w / 2, h / 2, 74, 13); g.strokeStyle = 'rgba(20,24,52,.5)'; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);});

// ------------------------------------------------------------------ Bühnen: jede Szene ist eine Gruppe im Ursprung, sichtbar ist nur die der laufenden Einstellung
const STG = {};
const stage = name => {const g = grp(scene); g.userData.ry = 0; g.visible = false; STG[name] = g; return g;};
flat(add(new THREE.PlaneGeometry(60, 60), M(0xddd5c8, {roughness: 0.95})));

// ------------------------------------------------------------------ Bühne „scheibe“ (Einstieg und Schluss): die EU als runde Scheibe aus 27 Teilen auf dunkelblauem Teppich
const DSC = stage('scheibe'), RC = 1.78;
flat(add(new THREE.CircleGeometry(RC, 160), M(0x1d2b55, {roughness: 1}), 0, 0.002, 0, DSC));
flat(add(new THREE.RingGeometry(RC - 0.085, RC - 0.05, 160), M(0xd2ac3e, {roughness: 0.7}), 0, 0.003, 0, DSC));
const HT = 0.26, R1 = 0.63, R2 = 1.32, GAPW = 0.02, N = 27, STEP = 2 * PI / N, iDE = EU.indexOf('DE'), A0 = -STEP / 2 + GAPW / 2, A1 = STEP / 2 - GAPW / 2, DR = 0.7;
const angOf = code => -(EU.indexOf(code) - iDE) * STEP;
add(lathe([[0, 0], [0.6, 0], [0.6, HT + 0.02], [0.585, HT + 0.035], [0, HT + 0.035]], 128), blue, 0, 0, 0, DSC); add(new THREE.TorusGeometry(0.59, 0.007, 10, 128), gold, 0, HT + 0.032, 0, DSC).rotation.x = PI / 2;
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.066, 0.012), gold, Math.sin(a) * 0.4, HT + 0.036, -Math.cos(a) * 0.4, DSC).rotation.x = -PI / 2;}
const wGeo = (() => {const sh = new THREE.Shape(); sh.absarc(0, 0, R2, A0, A1, false); sh.absarc(0, 0, R1, A1, A0, true); sh.closePath();
  const g = new THREE.ExtrudeGeometry(sh, {depth: HT - 0.024, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelOffset: -0.012, bevelSegments: 3}); g.rotateX(-PI / 2); g.translate(0, 0.012, 0); return g;})();
const pieces = EU.map(code => {const th = angOf(code), g = grp(DSC, 0, 0, 0, th - PI / 2), m = code === 'DE' ? wBlue.clone() : wBlue; add(wGeo, m, 0, 0, 0, g); pole(g, 1.17, 0, HT, 0.29, th - PI / 2, flagTex(code)); return {g, m, th};});
const de = pieces[iDE], C0 = de.m.color.clone(), CREAMCOL = new THREE.Color(0xf6efdc), GOLDCOL = new THREE.Color(0xeeae14), WHITECOL = new THREE.Color(0xf6f2ea);
// Lücke: roter gestrichelter Umriss am Boden und rotes Leuchten
const outline = (() => {const o = []; for (let i = 0; i <= 8; i++) {const a = lerp(A0, A1, i / 8); o.push(V3(Math.sin(a) * (R2 - 0.02), 0.008, Math.cos(a) * (R2 - 0.02)));} for (let i = 0; i <= 8; i++) {const a = lerp(A1, A0, i / 8); o.push(V3(Math.sin(a) * (R1 + 0.03), 0.008, Math.cos(a) * (R1 + 0.03)));}
  const d = dashPath(o, 0.045, 0.03, 0.018, redB); DSC.add(d); return d;})();
const fill = (() => {const gs = new THREE.Shape(); gs.absarc(0, 0, R2 - 0.02, A0, A1, false); gs.absarc(0, 0, R1 + 0.03, A1, A0, true); gs.closePath();
  const f = new THREE.Mesh(new THREE.ShapeGeometry(gs, 10), new THREE.MeshBasicMaterial({color: RED, transparent: true, opacity: 0, toneMapped: false, depthWrite: false})); f.rotation.set(-PI / 2, 0, -PI / 2); f.position.y = 0.006; DSC.add(f); return f;})();

// ------------------------------------------------------------------ Goldbarren (1 Barren = 1 Mrd. €): echte Stapel in Gold, fehlendes Geld als rote durchsichtige Barren mit gestricheltem Umriss
const BW = 0.062, BH = 0.043, BL = 0.15, PX = 0.066, PY = 0.0445, PZ = 0.155, TI = 0.74, TL = 0.9;
const barGeo = (() => {const g = new THREE.BoxGeometry(BW, BH, BL), p = g.attributes.position; for (let i = 0; i < p.count; i++) if (p.getY(i) > 0) {p.setX(i, p.getX(i) * TI); p.setZ(i, p.getZ(i) * TL);} g.translate(0, BH / 2, 0); g.computeVertexNormals(); return g;})();
const barPos = (k, nx, nz) => {const per = nx * nz, L = Math.floor(k / per), r = k % per, iz = Math.floor(r / nx), ix = r % nx; return [(ix - (nx - 1) / 2) * PX, L * PY, (iz - (nz - 1) / 2) * PZ];};
function goldStack(par, nx, nz, max) {const im = new THREE.InstancedMesh(barGeo, goldBar, max); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; par.add(im); const d = new THREE.Object3D();
  return {set: n => {const c = Math.min(max, Math.ceil(n - 1e-6)); im.count = c; for (let k = 0; k < c; k++) {const [x, y, z] = barPos(k, nx, nz), f = cl(n - k); d.position.set(x, y + (1 - eo(f)) * 0.24, z); d.scale.setScalar(cl(f * 4)); d.updateMatrix(); im.setMatrixAt(k, d.matrix);} im.instanceMatrix.needsUpdate = true;}};}
function ghostStack(par, nx, nz, max) {const im = new THREE.InstancedMesh(barGeo, ghostM, max); im.frustumCulled = false; im.castShadow = im.receiveShadow = false; im.renderOrder = 2; par.add(im); const d = new THREE.Object3D();
  for (let k = 0; k < max; k++) {const [x, y, z] = barPos(k, nx, nz); d.position.set(x, y, z); d.updateMatrix(); im.setMatrixAt(k, d.matrix);}
  const ol = dashPath(rrect2(nx * PX + 0.07, nz * PZ + 0.07, 0.03).map(([x, z]) => V3(x, 0.008, z)), 0.045, 0.03, 0.014, redB); par.add(ol);
  return {set: (n, o = 1) => {const c = Math.min(max, Math.floor(n + 1e-6)); im.count = c; im.visible = c > 0; ol.show(o);}};}
// ------------------------------------------------------------------ Figuren (1 Figur = 100.000 Jobs)
const pawnGeo = lathe([[0, 0], [0.086, 0], [0.092, 0.012], [0.086, 0.032], [0.062, 0.062], [0.042, 0.2], [0.031, 0.31], [0.056, 0.326], [0.056, 0.342], [0.03, 0.356], [0, 0.356]], 32), headGeo = new THREE.SphereGeometry(0.064, 24, 16);
function pawn(par, x, z, s, mat, shadow = true) {const G = grp(par, x, 0, z); G.scale.setScalar(s); for (const m of [add(pawnGeo, mat, 0, 0, 0, G), add(headGeo, mat, 0, 0.412, 0, G)]) m.castShadow = m.receiveShadow = shadow; return G;}
const ringPts = (r, n = 24) => Array.from({length: n}, (_, i) => V3(Math.cos(i / n * 2 * PI) * r, 0.007, Math.sin(i / n * 2 * PI) * r));
const PS = 0.6, JP = 0.15;
const mkJobs = par => Array.from({length: 25}, (_, k) => {const x = (k % 5 - 2) * JP, z = (Math.floor(k / 5) - 2) * JP, solid = pawn(par, x, z, PS, figM), ghost = pawn(par, x, z, PS, ghostP, false), ring = dashPath(ringPts(0.066), 0.026, 0.016, 0.009, redB);
  ghost.children.forEach(m => {m.renderOrder = 2;}); ring.position.set(x, 0, z); par.add(ring); return {solid, ghost, ring};});

// ------------------------------------------------------------------ Bühne „waage“: links 13 Goldbarren (Ersparnis im Jahr), rechts 138 fehlende Barren (Schaden im Jahr); die Waage kippt zum Schaden
const WG = stage('waage'), WH = 1.16, WL = 0.8, WD = 0.62, PR = 0.47;
add(new THREE.CylinderGeometry(0.24, 0.27, 0.035, 48), navy, 0, 0.0175, 0, WG); add(new THREE.CylinderGeometry(0.026, 0.036, WH - 0.035, 24), navy, 0, 0.035 + (WH - 0.035) / 2, 0, WG); add(new THREE.SphereGeometry(0.05, 24, 16), gold, 0, WH, 0, WG);
const beam = grp(WG, 0, WH, 0); add(rbox(2 * WL + 0.08, 0.034, 0.05, 0.012), navy, 0, 0, 0, beam); for (const s of [-1, 1]) add(new THREE.SphereGeometry(0.028, 16, 12), gold, s * WL, 0, 0, beam);
const rod = (par, a, b) => {const d = b.clone().sub(a), m = add(new THREE.CylinderGeometry(0.006, 0.006, d.length(), 8), steel, 0, 0, 0, par); m.position.copy(a).addScaledVector(d, 0.5); m.quaternion.setFromUnitVectors(V3(0, 1, 0), d.clone().normalize()); return m;};
const pan = s => {const g = grp(WG); for (const q of [-1, 1]) rod(g, V3(0, 0, 0), V3(q * (PR - 0.012), -WD, 0)); add(new THREE.CylinderGeometry(PR, PR - 0.03, 0.022, 64), navy, 0, -WD - 0.011, 0, g); add(new THREE.TorusGeometry(PR - 0.004, 0.006, 8, 64), gold, 0, -WD, 0, g).rotation.x = PI / 2; return {g, top: grp(g, 0, -WD, 0), s};};
const panL = pan(-1), panR = pan(1), wSave = goldStack(panL.top, 5, 2, 13), wLoss = ghostStack(panR.top, 8, 4, 138);
sign(WG, 'Ersparnis', -WL, 0.72, 0.62, 0.14); sign(WG, 'Schaden', WL, 0.72, 0.62, 0.14);
function setScale(th) {beam.rotation.z = -th; for (const p of [panL, panR]) p.g.position.set(p.s * WL * Math.cos(th), WH - p.s * WL * Math.sin(th), 0);}

// ------------------------------------------------------------------ Bühne „vertrag“: der EU-Vertrag klappt hoch, ein goldener Marker läuft über Artikel 50
const VT = stage('vertrag'), VTH = []; let vtDoc;
{add(rbox(0.92, 0.05, 0.3, 0.012), navy, 0, 0.025, 0, VT); vtDoc = grp(VT, 0, 0.05, -0.02); add(rbox(0.82, 1.08, 0.028, 0.01), cream, 0, 0.54, 0, vtDoc);
  const lines = ['(1) Jeder Mitgliedstaat kann im Einklang', 'mit seinen verfassungsrechtlichen', 'Vorschriften beschließen, aus der', 'Union auszutreten.'], lw = [];
  const tt = canvasTex(1080, 1440, (g, w, h) => {g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, w, h); g.fillStyle = NAVYC; g.fillRect(0, 0, w, 393); euStars(g, w / 2, 168, 111, 21); T(g, 'VERTRAG ÜBER DIE EUROPÄISCHE UNION', w / 2, 339, F8(45), '#ffffff');
    T(g, 'Artikel 50', w / 2, 558, F8(192), INK); lines.forEach((s, k) => {T(g, s, 105, 729 + k * 69, P5(46), GREY, 'left'); g.font = P5(46); lw.push(g.measureText(s).width);});
    [0.92, 0.8, 0.88, 0.5].forEach((f, k) => rr(g, 105, 1050 + k * 54, 870 * f * 0.72, 21, 10, 'rgba(20,24,38,.13)')); g.fillStyle = '#e2b32c'; g.beginPath(); g.arc(885, 1200, 84, 0, PI * 2); g.fill(); g.strokeStyle = '#fbf7ec'; g.lineWidth = 7; g.beginPath(); g.arc(885, 1200, 63, 0, PI * 2); g.stroke(); star2d(g, 885, 1200, 36, '#fbf7ec');});
  const PW = 0.79, PHt = 1.05, k2 = PW / 1080; plane(PW, PHt, texMat(tt), 0, 0.54, 0.0145, vtDoc);
  lines.forEach((s, k) => {const w = (lw[k] + 24) * k2, geo = new THREE.PlaneGeometry(w, 60 * k2); geo.translate(w / 2, 0, 0);
    const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({color: 0xf1c232, transparent: true, opacity: 0.42, toneMapped: false, depthWrite: false})); m.position.set(-PW / 2 + 93 * k2, 0.54 + PHt / 2 - (729 + k * 69) * k2, 0.0152); m.visible = false; vtDoc.add(m); VTH.push(m);});
  const tb = canvasTex(540, 720, (g, w, h) => {g.fillStyle = NAVYC; g.fillRect(0, 0, w, h); euStars(g, w / 2, h / 2, 144, 26);}); plane(PW, PHt, texMat(tb), 0, 0.54, -0.0145, vtDoc).rotation.y = PI;
}

// ------------------------------------------------------------------ Bühne „mehrheit“: zwei Scheiben für Bundestag und Bundesrat, je zwei von drei Teilen werden gold
const MH = stage('mehrheit');
function parl2(x, name) {const D = grp(MH, x, 0, 0); add(new THREE.CylinderGeometry(0.205, 0.205, 0.014, 64), navy, 0, 0.007, 0, D);
  const segs = [[150, 270], [270, 390], [30, 150]].map(([a0, a1]) => {const s = new THREE.Shape(), b0 = (a0 + 2.5) * DEG, b1 = (a1 - 2.5) * DEG; s.absarc(0, 0, 0.172, b0, b1, false); s.absarc(0, 0, 0.04, b1, b0, true); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {depth: 0.04, curveSegments: 16, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.008, bevelOffset: -0.008, bevelSegments: 3}); g.rotateX(-PI / 2); return add(g, white.clone(), 0, 0.022, 0, D);});
  return {D, segs, sg: sign(MH, name, x, 0.57, 0.5, 0.11)};}
const PARL = [parl2(-0.5, 'Bundestag'), parl2(0.5, 'Bundesrat')];
pole(MH, -0.19, -0.66, 0, 0.82, 0, flagTex('DE'), 0.38, 0.253);

// ------------------------------------------------------------------ Bühne „grenze“: Grenzstation, die Schranke klappt herunter, Lkw stauen sich, Waren werden teurer
const BRD = stage('grenze'), BY = 0.03, VEH = [];
let barrier, priceTag;
{const L = 1.3, D = 0.46; add(rbox(L / 2 - 0.004, BY, D, 0.01), goldBase, -L / 4, BY / 2, 0, BRD); add(rbox(L / 2 - 0.004, BY, D, 0.01), wBlue, L / 4, BY / 2, 0, BRD);
  const RZ = 0.03, lineW = M(0xf4f1e8, {roughness: 0.8}), road = add(new THREE.BoxGeometry(L - 0.012, 0.004, 0.2), M(0x3b3f4c, {roughness: 0.9}), 0, BY + 0.002, RZ, BRD); road.castShadow = false;
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(L - 0.012, 0.0046, 0.006), lineW, 0, BY + 0.0023, RZ + s * 0.092, BRD).castShadow = false;
  for (let x = -0.61; x < 0.62; x += 0.07) if (Math.abs(x) > 0.05) add(new THREE.BoxGeometry(0.034, 0.0046, 0.005), lineW, x, BY + 0.0023, RZ, BRD).castShadow = false;
  add(new THREE.BoxGeometry(0.012, 0.0047, 0.2), lineW, 0, BY + 0.00235, RZ, BRD).castShadow = false;
  // Zollhäuschen mit Schild
  const bx = -0.15, bz = -0.155; add(rbox(0.12, 0.12, 0.1, 0.008), white, bx, BY + 0.06, bz, BRD); add(rbox(0.15, 0.014, 0.13, 0.005), navy, bx, BY + 0.127, bz, BRD); plane(0.08, 0.05, glassM, bx, BY + 0.075, bz + 0.0505, BRD);
  const zt = canvasTex(512, 170, (g, w, h) => {rr(g, 0, 0, w, h, 24, NAVYC); T(g, 'ZOLL', w / 2, h * 0.55, F8(124), '#ffffff');});
  add(rbox(0.16, 0.054, 0.012, 0.004), navy, bx, BY + 0.185, bz, BRD); plane(0.154, 0.05, texMat(zt), bx, BY + 0.185, bz + 0.0063, BRD); for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.006, 0.03, 0.006), steel, bx + s * 0.05, BY + 0.146, bz, BRD);
  // Schranke: Fuß hinter der Straße, der Arm klappt über die waagerechte Achse nach unten
  add(rbox(0.024, 0.1, 0.024, 0.004), white, 0.03, BY + 0.05, -0.1, BRD); barrier = grp(BRD, 0.03, BY + 0.088, -0.1);
  const st = canvasTex(64, 512, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? NAVYC : '#f6f2ea'; g.fillRect(0, i * h / 8, w, h / 8 + 1);}});
  const armM = [0, 1, 2, 3, 4, 5].map(i => i === 2 || i === 3 ? texMat(st, {roughness: 0.5}) : i < 2 ? (() => {const t2 = st.clone(); t2.rotation = PI / 2; t2.center.set(0.5, 0.5); t2.needsUpdate = true; return texMat(t2, {roughness: 0.5});})() : white);
  const arm = new THREE.Mesh(new THREE.BoxGeometry(0.014, 0.014, 0.27), armM); arm.position.set(0, 0, 0.115); arm.castShadow = true; barrier.add(arm); add(rbox(0.03, 0.03, 0.03, 0.005), dark, 0, 0, -0.03, barrier);
  pole(BRD, -0.52, -0.18, BY, 0.3, BRD.userData.ry, flagTex('DE')); pole(BRD, 0.52, -0.18, BY, 0.3, BRD.userData.ry, euFlag);
  // Fahrzeuge
  const wheel = (g, x, z, r) => {const w = add(new THREE.CylinderGeometry(r, r, 0.012, 16), tyre, x, r, z, g); w.rotation.x = PI / 2;};
  const truck = col => {const g = grp(BRD); add(new THREE.BoxGeometry(0.184, 0.012, 0.05), dark, 0, 0.024, 0, g); add(rbox(0.128, 0.082, 0.07, 0.006), white, -0.028, 0.03 + 0.041, 0, g); add(rbox(0.05, 0.06, 0.066, 0.009), M(col, {roughness: 0.5}), 0.068, 0.03 + 0.03, 0, g);
    plane(0.03, 0.026, glassM, 0.0935, 0.068, 0, g).rotation.y = PI / 2; for (const x of [-0.07, -0.032, 0.062]) for (const z of [-0.031, 0.031]) wheel(g, x, z, 0.016); return g;};
  const car = col => {const g = grp(BRD); add(rbox(0.11, 0.03, 0.052, 0.011), M(col, {roughness: 0.45}), 0, 0.012 + 0.015, 0, g); add(rbox(0.058, 0.024, 0.046, 0.009), M(0x26314a, {roughness: 0.3, metalness: 0.3}), -0.006, 0.052, 0, g); for (const x of [-0.034, 0.034]) for (const z of [-0.023, 0.023]) wheel(g, x, z, 0.013); return g;};
  const veh = (g, dir, lane, stop, d, t0) => {g.rotation.y = dir > 0 ? 0 : PI; VEH.push({g, dir, z: RZ + lane * 0.047, stop, d, t0});};
  veh(truck(0x3a8f7b), 1, 1, -0.135, 0.09, 0); veh(truck(0xe08a2f), 1, 1, -0.37, 0.06, 0.2); veh(car(0xf2c14e), 1, 1, -0.56, 0.03, 0.4); veh(car(0x8fb3e0), -1, -1, 0.115, 0.1, 0.1); veh(truck(0x5d6f9e), -1, -1, 0.36, 0.08, 0.35);
  // Waren mit Preisschild
  add(new THREE.BoxGeometry(0.11, 0.012, 0.075), M(0xc9a26b), -0.43, BY + 0.006, 0.185, BRD); for (const [x, y, z] of [[-0.455, 0.032, 0.185], [-0.405, 0.032, 0.185], [-0.43, 0.072, 0.185]]) add(rbox(0.046, 0.04, 0.05, 0.004), M(0xd9b98a, {roughness: 0.9}), x, BY + y, z, BRD);
  priceTag = grp(BRD, -0.31, BY, 0.185); add(new THREE.CylinderGeometry(0.004, 0.004, 0.12, 8), steel, 0, 0.06, 0, priceTag); add(rbox(0.12, 0.085, 0.008, 0.004), white, 0, 0.16, 0, priceTag);
  const pt = canvasTex(360, 255, (g, w, h) => {rr(g, 0, 0, w, h, 26, '#fbf8f0'); T(g, '€', w * 0.34, h * 0.54, F8(190), INK); g.fillStyle = NAVYC; g.beginPath(); g.moveTo(w * 0.74, h * 0.14); g.lineTo(w * 0.93, h * 0.5); g.lineTo(w * 0.81, h * 0.5); g.lineTo(w * 0.81, h * 0.86); g.lineTo(w * 0.67, h * 0.86); g.lineTo(w * 0.67, h * 0.5); g.lineTo(w * 0.55, h * 0.5); g.closePath(); g.fill();});
  plane(0.114, 0.08, texMat(pt), 0, 0.16, 0.0043, priceTag);}
// ------------------------------------------------------------------ Bühne „roaming“: Handy, „0 €“ wird zum roten gestrichelten Umriss
const PH = stage('roaming'); let phone2;
{add(rbox(0.24, 0.02, 0.14, 0.008), navy, 0, 0.01, 0, PH); add(rbox(0.05, 0.14, 0.012, 0.004), dark, 0, 0.085, -0.05, PH).rotation.x = 0.5; const B = grp(PH, 0, 0.02, 0.01); B.rotation.x = -0.16; add(rbox(0.17, 0.34, 0.018, 0.02), ink, 0, 0.17, 0, B);
  const scr = two => canvasTex(456, 960, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2c50b4'); gr.addColorStop(1, '#162d6e'); g.fillStyle = gr; g.beginPath(); g.roundRect(0, 0, w, h, 44); g.fill();
    for (let i = 0; i < 4; i++) rr(g, 50 + i * 20, 86 - i * 9, 13, 16 + i * 9, 3, '#ffffff'); T(g, 'EU', 150, 80, F8(34), '#ffffff', 'left'); rr(g, 340, 62, 66, 32, 8, 'rgba(255,255,255,.9)');
    T(g, 'Roaming', w / 2, 300, F8(88), '#ffffff'); T(g, 'Aufpreis in der EU', w / 2, 690, P5(38), 'rgba(255,255,255,.88)');
    if (!two) {rr(g, 68, 400, 320, 210, 34, GOLDC); T(g, '0 €', w / 2, 512, F8(150), INK);}
    else {g.strokeStyle = REDC; g.lineWidth = 12; g.setLineDash([34, 22]); g.lineCap = 'round'; g.beginPath(); g.roundRect(74, 406, 308, 198, 30); g.stroke(); g.setLineDash([]);}
    for (let i = 0; i < 3; i++) rr(g, 70, 780 + i * 44, 316 * [1, 0.8, 0.55][i], 16, 8, 'rgba(255,255,255,.22)');});
  plane(0.152, 0.32, texMat(scr(false), {roughness: 0.25}), 0, 0.17, 0.0093, B); phone2 = plane(0.152, 0.32, new THREE.MeshStandardMaterial({map: scr(true), roughness: 0.25, transparent: true, opacity: 0}), 0, 0.17, 0.0096, B);}
// ------------------------------------------------------------------ Bühne „spanien“: eine Figur mit Koffer kommt an eine geschlossene Schranke, daneben der Antrag mit Stempel
const SP = stage('spanien'), spPawn = grp(SP, -0.02, 0, 0.06); let stamp, permit;
{add(rbox(0.92, 0.02, 0.42, 0.01), wBlue, 0, 0.01, -0.37, SP); pole(SP, -0.32, -0.44, 0.02, 0.42, 0, flagTex('ES'), 0.27, 0.18);
  for (const s of [-1, 1]) add(rbox(0.024, 0.13, 0.024, 0.005), white, s * 0.21, 0.065, -0.12, SP);
  const st = canvasTex(512, 64, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? NAVYC : '#f6f2ea'; g.fillRect(i * w / 8, 0, w / 8 + 1, h);}}); add(new THREE.BoxGeometry(0.44, 0.018, 0.016), texMat(st, {roughness: 0.5}), 0, 0.118, -0.12, SP);
  pawn(spPawn, 0, 0, 0.56, figM); add(rbox(0.066, 0.076, 0.028, 0.006), M(0x8a5a3c, {roughness: 0.6}), 0.1, 0.038, 0.02, spPawn); add(new THREE.TorusGeometry(0.015, 0.0037, 8, 16, PI), dark, 0.1, 0.076, 0.02, spPawn);
  permit = grp(SP, 0.4, 0, 0.1); add(rbox(0.2, 0.024, 0.08, 0.006), navy, 0, 0.012, 0, permit); const P = grp(permit, 0, 0.024, 0); P.rotation.x = -0.1; add(rbox(0.27, 0.35, 0.012, 0.006), navy, 0, 0.165, -0.004, P); add(rbox(0.25, 0.33, 0.012, 0.005), cream, 0, 0.165, 0, P);
  const pt = canvasTex(600, 792, (g, w, h) => {g.fillStyle = '#fbf7ec'; g.fillRect(0, 0, w, h); T(g, 'ANTRAG', 56, 96, F8(92), INK, 'left'); T(g, 'auf Arbeitserlaubnis', 56, 170, P6(42), INK, 'left'); T(g, 'Spanien', 56, 226, P5(36), GREY, 'left');
    rr(g, 56, 290, 150, 180, 14, 'rgba(31,58,138,.14)'); g.fillStyle = 'rgba(31,58,138,.35)'; g.beginPath(); g.arc(131, 352, 32, 0, PI * 2); g.fill(); rr(g, 84, 398, 94, 52, 26, 'rgba(31,58,138,.35)');
    [0.9, 0.7, 0.8, 0.5].forEach((f, k) => rr(g, 240, 304 + k * 44, 300 * f, 18, 9, 'rgba(20,24,38,.13)')); [0.95, 0.85, 0.9].forEach((f, k) => rr(g, 56, 520 + k * 44, 488 * f, 18, 9, 'rgba(20,24,38,.13)'));});
  plane(0.238, 0.318, texMat(pt), 0, 0.165, 0.0065, P);
  const stt = canvasTex(600, 300, (g, w, h) => {g.translate(w / 2, h / 2); g.rotate(-0.13); g.lineWidth = 13; g.strokeStyle = NAVYC; g.beginPath(); g.roundRect(-262, -78, 524, 156, 22); g.stroke(); T(g, 'IN PRÜFUNG', 0, 6, F8(82), NAVYC);});
  stamp = plane(0.22, 0.11, new THREE.MeshStandardMaterial({map: stt, transparent: true, roughness: 0.8}), 0.01, 0.075, 0.0072, P);}

// ------------------------------------------------------------------ Bühne „export“: zehn Container, fünf fahren von Deutschland (vorn) auf die blaue EU-Fläche (hinten)
const CON = stage('export'), CONT = [], ALLC = [];
add(rbox(1.34, 0.006, 0.44, 0.003), wBlue, 0, 0.003, -0.78, CON); pole(CON, 0.6, -0.92, 0.006, 0.32, 0, euFlag);
{add(rbox(1.34, 0.02, 0.3, 0.008), goldBase, 0, 0.01, 0.22, CON); pole(CON, 0.6, 0.32, 0.02, 0.3, 0, flagTex('DE'));   // rechts außen, damit die Flagge keinen Container verdeckt
  const CC = [0x2f6fb3, 0xe08a2f, 0x3a8f7b, 0x8d99ae, 0xf2c14e, 0x4b5d8a, 0x5fa3d9, 0xc9793a, 0x6fae9b, 0x7d8697], cg = rbox(0.085, 0.085, 0.2, 0.005);
  const rib = canvasTex(256, 64, (g, w, h) => {g.fillStyle = '#fff'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) {g.fillStyle = 'rgba(0,0,0,.16)'; g.fillRect(i * 16 + 10, 0, 5, h);}});
  for (let i = 0; i < 10; i++) {const go = i < 5, x = ((i % 5) - 2) * 0.25, g = grp(CON, x, go ? 0 : 0.02, go ? -0.06 : 0.22), m = M(CC[(i * 3 + 1) % 10], {roughness: 0.55, map: rib});
    if (go) {add(new THREE.BoxGeometry(0.07, 0.012, 0.19), dark, 0, 0.024, 0, g); for (const z of [-0.07, 0.07]) for (const xx of [-0.036, 0.036]) {const w = add(new THREE.CylinderGeometry(0.016, 0.016, 0.012, 16), tyre, xx, 0.016, z, g); w.rotation.z = PI / 2;}}
    add(cg, m, 0, (go ? 0.03 : 0) + 0.0425, 0, g); add(new THREE.BoxGeometry(0.07, 0.07, 0.003), M(0x23262f, {roughness: 0.6}), 0, (go ? 0.03 : 0) + 0.0425, 0.1, g); ALLC.push(g); if (go) CONT.push({g, k: CONT.length});}}
// ------------------------------------------------------------------ Bühne „wuerfel“: 100 Würfel = die Wirtschaftsleistung, 5,6 werden rot
const CUB = stage('wuerfel'), CP = 0.076, CS = 0.06, cubeIM = new THREE.InstancedMesh(rbox(CS, CS, CS, 0.007), goldBar, 100), cubeGhost = [];
{add(rbox(0.86, 0.02, 0.86, 0.01), navy, 0, 0.01, 0, CUB); cubeIM.castShadow = cubeIM.receiveShadow = true; cubeIM.frustumCulled = false; CUB.add(cubeIM); sign(CUB, '1 Würfel = 1 %', 0, 0.53, 0.4, 0.085);
  // die Würfel, die fehlen werden: vordere Reihe rechts, fünf ganze und sechs Zehntel des nächsten
  const wire = (w, x) => {const e = w / 2, h = CS / 2, c = [[-e, -h, -h], [e, -h, -h], [e, -h, h], [-e, -h, h]], pos = []; for (let i = 0; i < 4; i++) {const a = c[i], b = c[(i + 1) % 4]; pos.push(a[0], a[1], a[2], b[0], b[1], b[2], a[0], -a[1], a[2], b[0], -b[1], b[2], a[0], a[1], a[2], a[0], -a[1], a[2]);}
    const geo = new LineSegmentsGeometry(); geo.setPositions(pos); const G = grp(CUB, x, 0.02 + h, 4.5 * CP), ls = new LineSegments2(geo, lineM); ls.computeLineDistances(); ls.renderOrder = 3; G.add(ls);
    const f = new THREE.Mesh(new THREE.BoxGeometry(w, CS, CS), ghostP); f.renderOrder = 2; G.add(f); G.visible = false; return G;};
  for (let j = 0; j < 5; j++) cubeGhost.push(wire(CS, (4.5 - j) * CP)); cubeGhost.push(wire(CS * 0.6, -0.5 * CP + CS * 0.2));}
const cubeD = new THREE.Object3D();
function setCubes(u, b = 9) {for (let iz = 0; iz < 10; iz++) for (let ix = 0; ix < 10; ix++) {const f = cl((b - iz * 0.09 - ix * 0.012) / 0.32); let sx = 1, s = cl(f * 3), dx = 0; /* b = Sekunden seit Szenenbeginn: die Würfel fallen Reihe für Reihe ein */ if (iz === 9 && ix >= 5) {s *= 1 - sm(cl(u - (9 - ix)));} else if (iz === 9 && ix === 4) {sx = 1 - 0.6 * sm(cl((u - 5) / 0.6)); dx = -CS * (1 - sx) / 2;}
    cubeD.position.set((ix - 4.5) * CP + dx, 0.02 + CS / 2 + (1 - eo(f)) * 0.3, (iz - 4.5) * CP); cubeD.scale.set(sx * s, s, s); cubeD.updateMatrix(); cubeIM.setMatrixAt(iz * 10 + ix, cubeD.matrix);}
  cubeIM.instanceMatrix.needsUpdate = true; cubeGhost.forEach((g, j) => {g.visible = u > j + 0.35;});}

// ------------------------------------------------------------------ Bühne „schaden“: der rote Stapel wächst auf 690 Barren, daneben werden 25 Figuren zu roten Umrissen
const SD = stage('schaden'), sdT = grp(SD, -0.46, 0, 0), sdJ = grp(SD, 0.5, 0, 0), loss = ghostStack(sdT, 10, 5, 690), jobs = mkJobs(sdJ);
sign(SD, '1 Barren = 1 Mrd. €', -0.46, 0.58, 0.64, 0.115); sign(SD, '1 Figur = 100.000 Jobs', 0.5, 0.58, 0.72, 0.115);

// ------------------------------------------------------------------ Bühne „netto“: Münzen fliegen von Deutschland zur EU und (weniger) zurück; übrig bleiben 13 Barren Nettobeitrag
const NT = stage('netto');
const NX = 0.44;
add(rbox(0.46, 0.26, 0.46, 0.03), M(0xeeae14, {metalness: 0.5, roughness: 0.36}), -NX, 0.13, 0, NT); add(rbox(0.46, 0.26, 0.46, 0.03), wBlue, NX, 0.13, 0, NT);
pole(NT, -NX - 0.2, -0.2, 0.26, 0.36, 0, flagTex('DE'), 0.28, 0.187); pole(NT, NX + 0.02, -0.2, 0.26, 0.36, 0, euFlag, 0.28, 0.187);   // Flaggen hinten außen, die Münzen fliegen innen davor
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.022, 0.006), gold, NX + Math.sin(a) * 0.12, 0.261, 0.1 - Math.cos(a) * 0.12, NT).rotation.x = -PI / 2;}
sign(NT, 'Deutschland', -NX, 0.37, 0.5, 0.11); sign(NT, 'EU', NX, 0.37, 0.26, 0.11);
const NOUT = 6, NBACK = 3, coinGeo = new THREE.CylinderGeometry(0.05, 0.05, 0.014, 32), COINS = Array.from({length: NOUT + NBACK}, (_, k) => {const m = add(coinGeo, goldBar, 0, 0, 0, NT); m.visible = false; return {m, out: k < NOUT, k: k < NOUT ? k : k - NOUT};});
const CA = V3(-NX + 0.12, 0.32, 0.15), CB = V3(NX - 0.12, 0.32, 0.15), CC2 = V3(NX - 0.12, 0.32, 0.03), CD = V3(-NX + 0.12, 0.32, 0.03);
const ntG = grp(NT, 0, 0, 0.66), ntStack = goldStack(ntG, 7, 2, 13), ntSign = sign(NT, '1 Barren = 1 Mrd. €', 0, 0.94, 0.64, 0.115);

// ------------------------------------------------------------------ Bühne „kopf“: eine Figur mit dem Schild „157 €“
const KP = stage('kopf'), kpP = grp(KP), kpTag = grp(KP, 0, 0, -0.17), kpCoins = [];
{pawn(kpP, 0, 0, 1.25, figM); add(new THREE.CylinderGeometry(0.008, 0.008, 0.78, 8), steel, 0, 0.39, 0, kpTag); const P = grp(kpTag, 0, 0.86, 0); kpTag.userData.P = P; add(rbox(0.5, 0.21, 0.016, 0.01), white, 0, 0, 0, P);
  const t = canvasTex(1000, 420, (g, w, h) => {rr(g, 0, 0, w, h, 50, '#fbf8f0'); T(g, '157 €', w / 2, h * 0.54, F8(260), INK);}); plane(0.488, 0.2, texMat(t), 0, 0, 0.0085, P);
  for (let i = 0; i < 6; i++) {const m = add(new THREE.CylinderGeometry(0.06, 0.06, 0.017, 32), goldBar, 0.27, 0.0085 + i * 0.0175, 0.1, KP); m.visible = false; kpCoins.push(m);}}

// ------------------------------------------------------------------ Bühne „vergleich“: 65 Goldbarren Ersparnis gegen 690 fehlende Barren, beide über fünf Jahre
const VG = stage('vergleich'), vgS = grp(VG, -0.58, 0, 0.1), vgL = grp(VG, 0.3, 0, 0), save5 = goldStack(vgS, 5, 2, 65), loss5 = ghostStack(vgL, 10, 5, 690);
sign(VG, 'Ersparnis', -0.58, 0.44, 0.52, 0.12); sign(VG, 'Schaden', 0.3, 0.6, 0.52, 0.12);

// ------------------------------------------------------------------ Kamera: je Einstellung eine Pose, die Kamera fährt langsam heran; ein Wechsel in SHOTS ist ein harter Schnitt
const dirOf = (az, el) => {const Az = az * DEG, E = el * DEG; return V3(Math.cos(E) * Math.sin(Az), Math.sin(E), Math.cos(E) * Math.cos(Az));};
function pose(pts, az, el, band = {}) {const B = {x0: 60, x1: 1020, y0: 560, y1: 1380, ...band}, dir = dirOf(az, el), box = new THREE.Box3().setFromPoints(pts); let t = box.getCenter(V3(0, 0, 0)), d = 10;
  for (let it = 0; it < 60; it++) {cam.position.copy(t).addScaledVector(dir, d); cam.lookAt(t); cam.updateMatrixWorld(); let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
    for (const p of pts) {const q = p.clone().project(cam), px = (q.x + 1) / 2 * W, py = (1 - q.y) / 2 * H; x0 = Math.min(x0, px); x1 = Math.max(x1, px); y0 = Math.min(y0, py); y1 = Math.max(y1, py);}
    const s = Math.max((x1 - x0) / (B.x1 - B.x0), (y1 - y0) / (B.y1 - B.y0)), vh = 2 * d * Math.tan(cam.fov / 2 * DEG), right = V3(1, 0, 0).applyQuaternion(cam.quaternion), up = V3(0, 1, 0).applyQuaternion(cam.quaternion);
    t = t.clone().addScaledVector(right, ((x0 + x1) / 2 - (B.x0 + B.x1) / 2) / H * vh * 0.8).addScaledVector(up, -((y0 + y1) / 2 - (B.y0 + B.y1) / 2) / H * vh * 0.8); d *= 1 + (s - 1) * 0.6;}
  return {p: t.clone().addScaledVector(dir, d), t, az};}
const mix = (a, b, u) => ({p: a.p.clone().lerp(b.p, u), t: a.t.clone().lerp(b.t, u), az: lerp(a.az, b.az, u)});
const lp = (g, x0, x1, y0, y1, z0, z1) => {g.updateMatrixWorld(true); return boxPts(x0, x1, y0, y1, z0, z1).map(p => g.localToWorld(p));};
const circ = (r, y = 0, n = 28) => Array.from({length: n}, (_, i) => V3(Math.cos(i / n * 2 * PI) * r, y, Math.sin(i / n * 2 * PI) * r));
const DISC = [...circ(R2, 0), ...circ(1.3, 0.57), V3(-0.16, 0, 2.04), V3(0.16, 0, 2.04)], BND = {x0: 50, x1: 1030, y0: 600, y1: 1310};
const PO = {
  scheibe: pose(DISC, -7, 43, BND),
  waage: pose(boxPts(-1.3, 1.3, 0, 1.24, -0.48, 0.84), -8, 18, BND),
  vertrag: pose(boxPts(-0.5, 0.5, 0, 1.16, -0.15, 0.2), 12, 12, {x0: 130, x1: 950, y0: 570, y1: 1310}),
  mehrheit: pose([...boxPts(-0.95, 0.95, 0, 0.12, -0.45, 0.72), V3(-0.19, 0.84, -0.66), V3(0.2, 0.84, -0.66)], 0, 36, BND),
  grenze: pose(boxPts(-0.7, 0.7, 0, 0.36, -0.26, 0.3), -10, 33, {...BND, y0: 700}),
  roaming: pose(boxPts(-0.14, 0.14, 0, 0.37, -0.08, 0.08), -14, 16, {x0: 300, x1: 780, y0: 640, y1: 1310}),
  spanien: pose(boxPts(-0.48, 0.58, 0, 0.5, -0.5, 0.25), 14, 22, BND),
  export: pose(boxPts(-0.7, 0.84, 0, 0.34, -1.02, 0.4), -14, 38, BND),
  wuerfel: pose(boxPts(-0.5, 0.5, 0, 0.1, -0.46, 0.62), -10, 42, {...BND, y0: 700}),
  schaden: pose(boxPts(-0.86, 0.9, 0, 0.64, -0.42, 0.7), 12, 30, BND),
  netto: pose(boxPts(-0.7, 0.78, 0, 0.86, -0.3, 1.02), 0, 24, BND),
  kopf: pose(boxPts(-0.3, 0.36, 0, 0.98, -0.2, 0.2), -10, 12, {x0: 250, x1: 830, y0: 600, y1: 1310}),
  vergleich: pose(boxPts(-0.88, 0.72, 0, 0.64, -0.42, 0.7), 14, 28, BND),
  frage: pose(DISC, 4, 46, {x0: 70, x1: 1010, y0: 470, y1: 1090})};
// [Beginn, Bühne, Pose, Heranfahren]
const SHOTS = [[-1, 'scheibe', 'scheibe', 0.07], [C.c2, 'waage', 'waage', 0.05], [C.c3, 'vertrag', 'vertrag', 0.05], [C.c4, 'mehrheit', 'mehrheit', 0.05], [C.c5, 'grenze', 'grenze', 0.06], [C.c6, 'roaming', 'roaming', 0.05],
  [C.c7, 'spanien', 'spanien', 0.05], [C.c8, 'export', 'export', 0.06], [C.c9, 'wuerfel', 'wuerfel', 0.06], [C.c10, 'schaden', 'schaden', 0.06], [C.c11, 'netto', 'netto', 0.06], [C.c12, 'kopf', 'kopf', 0.04],
  [C.c13, 'vergleich', 'vergleich', 0.06], [C.c14, 'scheibe', 'frage', 0.04]];
const shotAt = v => {let k = 0; while (k < SHOTS.length - 1 && v >= SHOTS[k + 1][0]) k++; return k;};
let lastShot = -1, AZ = 0;
function camAt(v) {const k = shotAt(v), [t0, st, pn, push] = SHOTS[k], t1 = k < SHOTS.length - 1 ? SHOTS[k + 1][0] : OUT0 + 1, ps = PO[pn], f = 1 + push * (1 - seg(v, Math.max(t0, 0), t1));
  cam.position.copy(ps.t).addScaledVector(ps.p.clone().sub(ps.t), f); cam.lookAt(ps.t); cam.updateMatrixWorld(); AZ = ps.az * DEG;
  if (k !== lastShot) {lastShot = k; for (const n in STG) STG[n].visible = n === st;
    // Schluss: die Scheibe reicht weiter nach oben, deshalb endet der helle Verlauf über dem Titel dort früher (sonst wirken die hinteren Flaggen ausgewaschen)
    document.getElementById('shadeT').style.background = pn === 'frage' ? 'linear-gradient(to bottom,rgba(233,226,214,1) 0,rgba(233,226,214,1) 320px,rgba(233,226,214,.5) 395px,rgba(233,226,214,0) 465px)' : ''; const e = st === 'scheibe' ? 3.6 : 2.3; key.position.set(-3.5, 7, 5); key.target.position.set(0, 0, 0); key.target.updateMatrixWorld();
    Object.assign(key.shadow.camera, {left: -e, right: e, top: e, bottom: -e, near: 1, far: 30}); key.shadow.camera.updateProjectionMatrix();}}

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), vizEl = $('viz'), vg = vizEl.getContext('2d');
const CUTS = SHOTS.map(s => s[0]), isCut = t => CUTS.some(c => Math.abs(c - t) < 0.08);
const fadeIn = (v, a, b, f = 0.22) => Math.min(isCut(a) ? 1 : seg(v, a, a + f), isCut(b) ? 1 : 1 - seg(v, b - f, b));   // an einem Schnitt steht der Text sofort
const TITLES = [[-1, C.c2, 'Deutschland raus<br>aus der EU?'], [A.hier - 0.05, C.c3, 'Hier ist<br>die Rechnung'],
  [C.c5, A.zoll - 0.3, 'Das würdest<br>du merken'], [A.zoll - 0.25, A.waren - 0.05, 'Wieder<br>Zollkontrollen'], [A.waren, C.c6, 'Waren könnten<br>teurer werden'],
  [C.c6, C.c7, 'Roaming<small>wäre nicht mehr garantiert kostenlos</small>'], [C.c7, C.c8, 'Arbeiten<br>in Spanien<small>bräuchte womöglich eine Genehmigung</small>'],
  [C.c8, A.denn + 0.15, 'Am härtesten:<br>die Wirtschaft'], [C.c9, A.um + 0.05, 'Studie des<br>IW Köln<small>Institut der deutschen Wirtschaft, 2024</small>'],
  [C.c11, A.n131 - 0.1, 'Der Nettobeitrag<small>was Deutschland mehr einzahlt,<br>als zurückkommt</small>'], [C.c14, Q_CARD, 'Was meinst du?']];
const NUMS = [[C.c2, A.und1 - 0.03, '13 Mrd. €', 'würde Deutschland im Jahr sparen'], [A.und1, A.hier - 0.1, `<span style="color:${REDC}">gut 10-mal</span>`, 'so viel würde es verlieren,<br>laut einer Studie'],
  [C.c3, C.c4, 'Artikel 50', 'EU-Vertrag: Jedes Mitglied<br>darf austreten'], [C.c4, C.c5, '2/3', 'Mehrheit in Bundestag und Bundesrat,<br>nach Ansicht vieler Juristen'],
  [A.denn + 0.2, C.c9, 'rund 50 %', 'der deutschen Exporte gehen<br>in andere EU-Länder'],
  [A.um + 0.1, C.c10, '−5,6 %', 'Wirtschaftsleistung nach fünf Jahren'], [C.c10, A.jobs - 0.03, '690 Mrd. €', 'weniger Wirtschaftsleistung,<br>in fünf Jahren zusammengerechnet'],
  [A.jobs, C.c11, '2,5 Mio.', 'Jobs weniger, schätzt die Studie'], [A.n131 - 0.05, C.c12, '13,1 Mrd. €', 'Nettobeitrag Deutschlands 2024'], [C.c12, C.c13, '157 €', 'pro Kopf im Jahr'],
  [C.c13, A.der - 0.03, '65 Mrd. €', 'Ersparnis über fünf Jahre<br>(5 × 13,1 Mrd. €, gerundet)'], [A.der, C.c14, `<span style="color:${REDC}">gut 10-mal</span>`, 'so groß wäre der geschätzte Schaden:<br>690 Mrd. € in fünf Jahren']];
const SRCS = [[-1, C.c3, 'Quellen: IW Köln (IW-Trends 2/2024), bpb · Modell vereinfacht'], [C.c3, C.c5, 'Quellen: Art. 50 EUV, Art. 23 und 79 GG, LTO, Uni Erfurt · Modell vereinfacht'],
  [C.c5, C.c8, 'Quelle: EU-Roamingverordnung · Modell vereinfacht'], [C.c8, C.c11, 'Quellen: Destatis, IW Köln (IW-Trends 2/2024) · Modell vereinfacht'],
  [C.c11, C.c14, 'Quellen: bpb, IW Köln · Stand 15.12.2026 · Geldflüsse vereinfacht'], [C.c14, OUT0, 'Quellen: IW Köln, bpb, Destatis · Stand 15.12.2026 · Modell vereinfacht']];
const BARS690 = v => 690 * eo(seg(v, C.c10 + 0.15, A.n690E + 0.3));   // der Stapel und der Zähler laufen gleich
const SUBS = (() => {const groups = ['Was wäre, wenn Deutschland', 'aus der EU austritt?', 'Es würde 13 Milliarden Euro', 'im Jahr sparen', 'und laut einer Studie', 'gut zehnmal so viel verlieren.', 'Hier ist die Rechnung.',
  'Erlaubt wäre das nach Artikel 50', 'des EU-Vertrags,', 'in Deutschland bräuchte es dafür', 'aber wohl eine Zweidrittelmehrheit.', 'Das würdest du merken:', 'An der Grenze könnten wieder', 'Zollkontrollen kommen,',
  'und viele Waren', 'könnten teurer werden.', 'Kostenloses Roaming wäre', 'nicht mehr garantiert,', 'und wer in Spanien arbeiten will,', 'bräuchte womöglich eine Genehmigung.',
  'Am härtesten träfe es die Wirtschaft,', 'denn rund die Hälfte', 'der deutschen Exporte', 'geht in andere EU-Länder.', 'Das Institut der deutschen Wirtschaft', 'schätzt, dass die Wirtschaftsleistung', 'nach fünf Jahren',
  'um 5,6 Prozent niedriger läge.', 'Zusammengerechnet wären das', 'rund 690 Milliarden Euro', 'und etwa zweieinhalb Millionen Jobs.', 'Sparen würde Deutschland', 'seinen Nettobeitrag:',
  '2024 zahlte es 13,1 Milliarden Euro', 'mehr an die EU, als zurückkam,', 'etwa 157 Euro pro Kopf.', 'Über fünf Jahre sind das', 'rund 65 Milliarden.', 'Der geschätzte Schaden', 'wäre gut zehnmal so groß.',
  'Was meinst du:', 'Stünde Deutschland ohne die EU', 'besser oder schlechter da?', 'Schreib es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const n = g.split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, g];}).map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
const SUB_HIDE = new Set(['Hier ist die Rechnung.', 'Das würdest du merken:', 'Was meinst du:']);   // dieselben Worte stehen dort schon groß als Titel
let lastT = '', lastN = '', lastS = '', lastR = '';
function texts(v) {
  const t = TITLES.find(x => v >= x[0] && v < x[1]); if ((t ? t[2] : '') !== lastT) {lastT = t ? t[2] : ''; titleEl.innerHTML = lastT;} titleEl.style.opacity = t ? fadeIn(v, t[0], t[1]) : 0;
  const n = NUMS.find(x => v >= x[0] && v < x[1]); if (n) {const big = n[2] === '690 Mrd. €' ? Math.round(BARS690(v)) + ' Mrd. €' : n[2], h = big + '<small>' + n[3] + '</small>'; if (h !== lastN) {lastN = h; numEl.innerHTML = h;}} numEl.style.opacity = n ? fadeIn(v, n[0], n[1]) : 0;
  const s = SUBS.find(x => v >= x[0] && v < x[1]); if ((s ? s[2] : '') !== lastS) {lastS = s ? s[2] : ''; subEl.textContent = lastS;} subEl.style.opacity = s && v < Q_CARD && !SUB_HIDE.has(s[2]) ? 1 : 0;   // ab der Frage-Karte steht der Text in der Karte
  const r = SRCS.find(x => v >= x[0] && v < x[1]); if ((r ? r[2] : '') !== lastR) {lastR = r ? r[2] : ''; srcEl.textContent = lastR;} srcEl.style.opacity = v < OUT0 ? 1 : 0;}
// Frage an die Zuschauer (2D): Karte mit der Frage, zwei große Antwort-Kacheln, ein Wort reicht als Kommentar
function viz(v) {const g = vg; g.clearRect(0, 0, W, H); const a = fadeIn(v, Q_CARD, OUT0 + 0.3, 0.3); if (a <= 0) return; g.save(); g.globalAlpha = a; const y0 = 1150 + (1 - eo(seg(v, Q_CARD, Q_CARD + 0.5))) * 40;
  g.shadowColor = 'rgba(30,30,50,.18)'; g.shadowBlur = 30; g.shadowOffsetY = 8; rr(g, 80, y0, 920, 170, 34, 'rgba(255,255,255,.97)'); g.shadowColor = 'transparent';
  T(g, 'Stünde Deutschland ohne die EU', 540, y0 + 58, F8(48), INK); T(g, 'besser oder schlechter da?', 540, y0 + 116, F8(48), INK);
  [[A.besser, 80, 'BESSER', '#2a4fb0', '#ffffff'], [A.schlechter, 560, 'SCHLECHTER', GOLDC, INK]].forEach(([t0, x, txt, bg, fg]) => {const q = back(seg(v, t0, t0 + 0.4)); if (q <= 0) return;
    g.save(); g.globalAlpha = a * Math.min(1, q * 1.5); g.translate(x + 220, y0 + 280); g.scale(0.8 + 0.2 * q, 0.8 + 0.2 * q); rr(g, -220, -80, 440, 160, 30, bg); T(g, txt, 0, 4, F8(txt.length > 7 ? 60 : 70), fg); g.restore();});
  g.globalAlpha = a * seg(v, A.schreib + 0.05, A.schreib + 0.45); rr(g, 240, y0 + 400, 600, 84, 42, 'rgba(20,24,38,.86)'); T(g, 'Schreib es in die Kommentare', 540, y0 + 444, P6(36), '#ffffff'); g.restore();}
// ------------------------------------------------------------------ Outro (2D): Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; for (let k = 0; k < 8; k++) LETX.push(LX + endG.measureText('function'.slice(0, k)).width);
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Zustand aller Bühnen zur Stimm-Zeit v
const pp = (g, s) => {g.visible = s > 0.001; g.scale.setScalar(Math.max(0.001, s));};
const arc = (a, b, s, hgt) => {const p = a.clone().lerp(b, s); p.y += 4 * hgt * s * (1 - s); return p;};
function model(v) {
  // Scheibe: ab dem ersten Bild fährt Deutschlands Teil heraus und wird über Creme gold (kein grauer Zwischenton), dann leuchtet die Lücke rot
  de.g.position.set(0, 0, DR * sm(seg(v, -0.1, 1.5))); {const g2 = sm(seg(v, 0.15, 0.7)); de.m.color.copy(C0).lerp(CREAMCOL, sm(seg(v, -0.1, 0.25))).lerp(GOLDCOL, g2); de.m.metalness = 0.5 * g2; de.m.roughness = lerp(0.5, 0.36, g2); de.m.clearcoat = 0.2 * (1 - g2);} fill.material.opacity = 0.42 * sm(seg(v, 0.8, 1.9)); outline.show(seg(v, 0.8, 2.0));
  // Waage: erst fallen 13 Goldbarren links (die Waage neigt sich zur Ersparnis), dann füllen 138 fehlende Barren die rechte Schale und sie kippt zum Schaden
  {const g = seg(v, A.n13 - 0.1, A.sparen1 + 0.2), r = eo(seg(v, A.gut1 - 0.2, A.gut1 + 1.3)), w1 = v - (A.sparen1 + 0.2), w2 = v - (A.gut1 + 1.3); wSave.set(13 * g); wLoss.set(138 * r, seg(v, A.gut1 - 0.5, A.gut1 + 0.3));
    let th = -7 * sm(g) + 17 * sm(r); if (w1 > 0) th -= 1.5 * Math.exp(-2.4 * w1) * Math.sin(7 * w1); if (w2 > 0) th += 2.2 * Math.exp(-2.2 * w2) * Math.sin(7 * w2); setScale(th * DEG);}
  // Vertrag: klappt über die untere Kante hoch, dann läuft der Marker Zeile für Zeile über Absatz 1
  {const u = back(seg(v, C.c3 - 0.05, C.c3 + 0.65)); vtDoc.rotation.x = -(1 - u) * 1.42 - 0.07 * u; VTH.forEach((m, k) => {const s = sm(seg(v, A.art + 0.55 + k * 0.26, A.art + 0.95 + k * 0.26)); m.visible = s > 0.001; m.scale.x = Math.max(0.001, s);});}
  // Mehrheit: die Scheiben ploppen auf, je zwei von drei Teilen werden gold und heben sich
  PARL.forEach((p, i) => {const s = pop(v, C.c4 - 0.12 + i * 0.16); pp(p.D, 2.1 * s); pp(p.sg, s); p.segs.forEach((m, k) => {const g2 = k < 2 ? sm(seg(v, A.zweiD - 0.25 + i * 0.3 + k * 0.22, A.zweiD + 0.1 + i * 0.3 + k * 0.22)) : 0; m.material.color.copy(WHITECOL).lerp(GOLDCOL, g2); m.material.metalness = 0.5 * g2; m.position.y = 0.022 + 0.02 * g2;});});
  // Grenze
  {const lo = sm(seg(v, A.zoll - 0.3, A.zoll + 0.4)); barrier.rotation.x = -(1 - lo) * 1.3;
    for (const c of VEH) c.g.position.set(c.stop - c.dir * c.d * Math.pow(1 - seg(v, A.an - 0.4 + c.t0, A.zoll + 0.5 + c.t0), 2), BY + 0.004, c.z); pp(priceTag, pop(v, A.teurer - 0.3));}
  // Roaming
  phone2.material.opacity = sm(seg(v, A.nicht - 0.05, A.nicht + 0.3));
  // Spanien: die Figur rückt an die Schranke, der Antrag ploppt auf, dann der Stempel
  spPawn.position.z = lerp(0.52, 0.06, eo(seg(v, C.c7 - 0.1, C.c7 + 0.9))); pp(permit, 1.2 * pop(v, A.geneh - 1.1)); permit.rotation.y = AZ; pp(stamp, pop(v, A.geneh + 0.1, 0.3));
  // Export: fünf von zehn Containern fahren auf die EU-Fläche
  ALLC.forEach((g, i) => pp(g, pop(v, C.c8 + 0.05 + (i < 5 ? i + 5 : i - 5) * 0.08, 0.3)));
  for (const c of CONT) {const u = eio(seg(v, A.haelfte - 0.1 + c.k * 0.24, A.haelfte + 1.3 + c.k * 0.24)), z = lerp(-0.06, -0.72, u); c.g.position.z = z; c.g.position.y = 0.006 * sm(seg(-z, 0.5, 0.6));}
  // Würfel
  setCubes(5.6 * seg(v, A.n56 - 0.1, A.n56 + 1.5), v - C.c9 - 0.1);
  // Schaden: der Stapel wächst auf 690, dann werden die 25 Figuren zu roten Umrissen
  loss.set(BARS690(v), 1); jobs.forEach((j, k) => {const f = seg(v, A.zweiein + k * 0.05, A.zweiein + 0.3 + k * 0.05); pp(j.solid, PS * (1 - sm(f))); pp(j.ghost, PS * back(f)); j.ring.show(f);});
  // Netto: Münzen hin und (weniger) zurück, dann 13 Barren als Unterschied
  for (const c of COINS) {const rate = 0.55, n = c.out ? NOUT : NBACK, t0 = C.c11 + 0.25, s = (v - t0) * rate - c.k / n, m = Math.floor(s), f = s - m, launch = t0 + (m + c.k / n) / rate, ok = s >= 0 && launch <= A.als + 0.3;
    c.m.visible = ok; if (!ok) continue; c.m.position.copy(c.out ? arc(CA, CB, f, 0.5) : arc(CC2, CD, f, 0.28)); c.m.rotation.set(PI / 2, 0, f * PI * 2); c.m.scale.setScalar(Math.max(0.001, sm(seg(f, 0, 0.1)) * (1 - sm(seg(f, 0.9, 1)))));}
  ntStack.set(13 * seg(v, A.n131 - 0.1, A.n131 + 1.5)); pp(ntSign, pop(v, A.n131 - 0.2));
  // Pro Kopf
  pp(kpP, pop(v, C.c12 - 0.15)); pp(kpTag, pop(v, C.c12 + 0.12)); kpTag.userData.P.rotation.y = AZ; kpCoins.forEach((m, i) => {const s = pop(v, C.c12 + 0.5 + i * 0.12, 0.25); m.visible = s > 0.001; m.scale.setScalar(Math.max(0.001, s));});
  // Vergleich: der Goldstapel wächst von 13 auf 65, daneben stehen die 690 fehlenden Barren
  save5.set(13 + 52 * sm(seg(v, A.ueber + 0.1, A.n65 + 0.6))); loss5.set(690 * eo(seg(v, A.der - 0.1, A.gut2 + 0.7)), 1);
  wave(v, AZ);}
function setT(v) {camAt(v); model(v); texts(v); viz(v); outro(v);}
window.TOTAL = Math.round((END_V + VO) * FPSQ);
window.setT = setT; window.SHOTS = SHOTS.map(s => s[0]); window.ANCH = {A, S, C, OUT0, END_V, Q_CARD};
window.DBG = {renderer, scene, cam, THREE, PO, STG};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {const v = f / FPSQ - VO; setT(v); renderer.render(scene, cam);};
{const v0 = Q.has('t') ? +Q.get('t') : 0; setT(v0); renderer.render(scene, cam);} window.ready = true;
