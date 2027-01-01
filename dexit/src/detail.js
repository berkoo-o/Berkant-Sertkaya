// Karten-Details für Fassung 2 des Dexit-Videos (15.12.2026, Wunsch „Verbessere einfach alles“): Die Karte war zu leer, das goldene Deutschland fast eine glatte Fläche.
// Hier kommen dazu: Flüsse und Seen, Autobahnen (nur Deutschland), Städte als kleine weiße Häuser, Wahrzeichen (Fernsehturm, Kölner Dom, Frankfurter Skyline, Hamburger Hafen,
// Frauenkirche, Eiffelturm, Big Ben, Schiefer Turm, Windmühle), Alpen und andere Gebirge als helle Gipfel, Windräder an der Küste und auf See (drehen sich).
// Ruhiger Modell-Look (Weiß, Hellgrau, Hellblau, Dunkelblau), kein Knete-Look; Rot bleibt dem Umriss vorbehalten.
// Regeln: Nichts steckt ineinander (free() prüft jeden Platz gegen Flüsse, Straßen und alles schon Gesetzte). Was auf Deutschland steht, liegt ganz im Umriss und fährt in DEG mit;
// in den Nachbarländern bleibt Abstand zum roten Umriss. In der Nahaufnahme am Grenzübergang (BORDER sichtbar) blendet video.js die Details aus, dort steht das feinere Modell.
// Eigene Zufallsfolge (rnd), damit sich an der Zufallsfolge von world.js und damit am geprüften Grenzübergang nichts ändert.
import {THREE, scene, C, P, DEG, GI, SEA_Y, gcx, gcz, topY, mat, wallM, roofM, nearDE, STACK, BRU, HOUSES, ARCS, ARC_FROM} from './world.js';
import {add, grp, rbox, V3, PI, clamp} from '../../kit/knete_kit.js';
import {countryAt, CAPITALS} from './europe.js';

let s_ = 20261215;
const rnd = () => {s_ = s_ + 0x6D2B79F5 | 0; let t = Math.imul(s_ ^ s_ >>> 15, 1 | s_); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296;};
export const DET_DE = new THREE.Group(); DET_DE.position.set(-gcx, 0, -gcz); DEG.add(DET_DE);   // Kinder in Kartenkoordinaten, fahren mit Deutschland
export const DET_EU = grp(scene);
export const DET = [DET_DE, DET_EU];
const LOG = {skipped: [], lm: [], removed: 0, houses: 0, peaks: 0, rivers: 0, roads: 0, lakes: 0, turbines: 0};
const parOf = ci => ci === GI ? DET_DE : DET_EU;

// ---------- Abstände ----------
const distRing = (x, z, ring) => {let best = 1e9; for (let i = 0; i < ring.length; i++) {const [ax, az] = ring[i], [cx, cz] = ring[(i + 1) % ring.length], dx = cx - ax, dz = cz - az;
  const t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1e-12)), d = Math.hypot(x - ax - t * dx, z - az - t * dz); if (d < best) best = d;} return best;};
const edgeDist = (ci, x, z) => {let b = 1e9; for (const r of C[ci].rings) {const d = distRing(x, z, r); if (d < b) b = d;} return b;};
const landNear = (ci, x, z, d) => {for (let k = 0; k < 8; k++) {const a = k * PI / 4, cj = countryAt(C, x + Math.cos(a) * d, z + Math.sin(a) * d); if (cj >= 0 && cj !== ci) return true;} return false;};
// Platz in einem Land: Abstand zur Landesgrenze, in den Nachbarländern außerdem Abstand zum roten Umriss (liegt bis etwa 0,018 außerhalb der deutschen Grenze)
const roomIn = (ci, x, z, r) => edgeDist(ci, x, z) >= r + 0.005 && (ci === GI || !nearDE(x, z, 0.022 + r + 0.006));
const LINES = [];   // Punkte aller Flüsse und Straßen: [x, z, halbe Breite]
const lineDist = (x, z) => {let b = 1e9; for (const [lx, lz, hw] of LINES) {const d = Math.hypot(x - lx, z - lz) - hw; if (d < b) b = d;} return b;};
const OBS = [];     // Kreise [x, z, r]: alles, was schon steht oder frei bleiben muss
const free = (x, z, r, gap = 0.003) => OBS.every(([ox, oz, or]) => Math.hypot(x - ox, z - oz) > r + or + gap) && lineDist(x, z) > r + gap;

// ---------- Bänder (Flüsse, Straßen): flach auf der Oberseite, zu den Enden hin schmaler ----------
function ribbonT(pts, w, y) {const pos = [], nor = [], idx = [], N = pts.length;
  for (let i = 0; i < N; i++) {const a = pts[Math.max(0, i - 1)], b = pts[Math.min(N - 1, i + 1)]; let dx = b[0] - a[0], dz = b[1] - a[1]; const l = Math.hypot(dx, dz) || 1;
    const k = Math.min(1, i / 6, (N - 1 - i) / 6), ww = w / 2 * Math.sqrt(Math.max(0.03, k)), sx = -dz / l * ww, sz = dx / l * ww, [x, z] = pts[i];
    pos.push(x + sx, y, z + sz, x - sx, y, z - sz); nor.push(0, 1, 0, 0, 1, 0);}
  for (let i = 0; i < N - 1; i++) {const a = i * 2, b = a + 2; idx.push(a, b, a + 1, a + 1, b, b + 1);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setIndex(idx); return g;}
const flat = (c, o) => new THREE.MeshStandardMaterial({color: c, side: THREE.DoubleSide, polygonOffset: true, ...o});
const waterM = flat(0x9fd2f7, {roughness: 0.3, polygonOffsetFactor: -2, polygonOffsetUnits: -2}), roadM = flat(0xfff4d6, {roughness: 0.75, polygonOffsetFactor: -4, polygonOffsetUnits: -4});
function sample(lonlat, step = 0.004) {const c = new THREE.CatmullRomCurve3(lonlat.map(([lo, la]) => {const [x, z] = P(lo, la); return V3(x, 0, z);}), false, 'centripetal');
  return c.getSpacedPoints(Math.max(8, Math.round(c.getLength() / step))).map(p => [p.x, p.z]);}
function lay(lonlat, w, dy, m, okFn, key) {const pts = sample(lonlat); let run = [], rc = -1;
  const flush = () => {if (run.length >= 9) {const o = add(parOf(rc), ribbonT(run, w, topY(C[rc]) + dy), m); o.castShadow = false; for (const [x, z] of run) LINES.push([x, z, w / 2]); LOG[key]++;} run = [];};
  for (const [x, z] of pts) {const ci = countryAt(C, x, z), ok = ci >= 0 && okFn(ci, x, z); if (!ok || ci !== rc) flush(); if (ok) {rc = ci; run.push([x, z]);}}
  flush();}
const [RX, RZ] = P(13.4, 52.52);   // Reichstag
// Flüsse enden vor Landgrenzen (dort liegen Kanten, und um Deutschland der rote Umriss), reichen aber bis fast an die Küste
const riverOk = (ci, x, z) => {const e = edgeDist(ci, x, z); if (ci === GI) return e >= (landNear(ci, x, z, 0.02) ? 0.014 : 0.003); if (nearDE(x, z, 0.034)) return false; return e >= (landNear(ci, x, z, 0.016) ? 0.01 : 0.003);};
const RIVERS = [
  [0.0075, [[7.59, 47.58], [7.55, 47.85], [7.8, 48.6], [8.4, 49.05], [8.47, 49.49], [8.27, 50.0], [7.6, 50.36], [7.1, 50.73], [6.96, 50.94], [6.78, 51.22], [6.6, 51.6], [6.12, 51.86], [5.6, 51.9], [4.9, 51.85], [4.3, 51.9], [3.95, 51.98]]],   // Rhein
  [0.0075, [[15.78, 50.04], [15.2, 50.03], [14.47, 50.35], [14.04, 50.66], [14.25, 50.88], [13.74, 51.05], [13.47, 51.16], [13.0, 51.56], [12.65, 51.87], [12.25, 51.86], [11.63, 52.13], [11.75, 53.0], [10.6, 53.35], [9.99, 53.54], [9.3, 53.75], [8.7, 53.87]]],   // Elbe
  [0.0075, [[8.5, 47.95], [9.22, 48.09], [10.0, 48.4], [11.42, 48.76], [12.1, 49.01], [13.47, 48.57], [14.29, 48.31], [15.4, 48.35], [16.37, 48.21], [17.11, 48.14], [18.2, 47.75], [19.04, 47.5], [18.9, 46.2], [19.3, 45.3], [20.46, 44.82], [21.6, 44.7], [22.6, 44.5], [23.6, 43.8], [25.0, 43.7], [26.6, 44.05], [27.7, 44.3], [28.1, 45.3], [29.4, 45.2]]],   // Donau
  [0.0052, [[8.27, 50.0], [8.68, 50.1], [9.15, 49.98], [9.5, 49.75], [9.93, 49.79], [10.23, 50.05], [10.89, 49.89], [11.4, 50.0]]],   // Main
  [0.0052, [[9.65, 51.4], [9.4, 51.7], [9.2, 52.0], [9.1, 52.3], [8.95, 52.75], [8.8, 53.08], [8.55, 53.55]]],   // Weser
  [0.0052, [[6.37, 49.47], [6.64, 49.75], [7.0, 50.0], [7.3, 50.2], [7.6, 50.36]]],   // Mosel
  [0.0052, [[8.5, 48.3], [9.05, 48.55], [9.18, 48.78], [9.22, 49.14], [8.95, 49.4], [8.47, 49.49]]],   // Neckar
  [0.0052, [[11.9, 50.3], [11.6, 50.9], [11.95, 51.48], [11.8, 51.9]]],   // Saale
  [0.0052, [[14.4, 48.75], [14.47, 48.97], [14.35, 49.5], [14.42, 50.08], [14.47, 50.35]]],   // Moldau
  [0.0052, [[18.2, 50.1], [17.93, 50.67], [17.03, 51.11], [16.08, 51.66], [15.4, 51.95], [14.9, 52.07]]],   // Oder (Oberlauf in Polen)
  [0.0075, [[19.2, 49.9], [19.94, 50.05], [20.9, 50.35], [21.75, 50.65], [21.6, 51.5], [21.03, 52.23], [20.3, 52.4], [19.4, 52.55], [18.6, 53.02], [18.8, 53.75], [18.95, 54.3]]],   // Weichsel
  [0.0075, [[4.6, 47.85], [3.9, 48.3], [3.0, 48.55], [2.35, 48.86], [1.75, 49.05], [1.1, 49.44], [0.45, 49.48], [0.1, 49.45]]],   // Seine
  [0.0075, [[4.05, 45.0], [4.2, 45.75], [3.2, 46.95], [2.85, 47.55], [1.9, 47.9], [0.7, 47.4], [-0.55, 47.4], [-1.55, 47.2], [-2.2, 47.28]]],   // Loire
  [0.0075, [[6.2, 46.18], [5.8, 45.95], [4.85, 45.75], [4.8, 44.9], [4.75, 44.1], [4.65, 43.6], [4.75, 43.35]]],   // Rhône
  [0.0052, [[1.44, 43.6], [0.6, 44.2], [-0.1, 44.55], [-0.58, 44.84], [-0.75, 45.2]]],   // Garonne
  [0.0075, [[7.3, 44.75], [7.7, 45.07], [8.6, 45.15], [9.7, 45.05], [10.6, 45.05], [11.6, 44.95], [12.3, 44.97]]],   // Po
  [0.0075, [[-2.45, 42.47], [-1.6, 42.1], [-0.88, 41.65], [0.2, 41.2], [0.52, 40.8], [0.85, 40.72]]],   // Ebro
  [0.0075, [[-2.0, 40.6], [-3.6, 40.05], [-4.02, 39.86], [-5.5, 39.8], [-6.9, 39.65], [-8.0, 39.47], [-8.9, 38.95], [-9.2, 38.7]]],   // Tajo
  [0.0052, [[-1.9, 51.68], [-1.25, 51.75], [-0.97, 51.46], [-0.3, 51.42], [-0.12, 51.5], [0.45, 51.47]]]];   // Themse
for (const [w, pts] of RIVERS) lay(pts, w, 0.0008, waterM, riverOk, 'rivers');
// Autobahnen (vereinfacht über die großen Städte, wie autobahn/src/common.js), nur auf Deutschland; rund um Reichstag und Münzstapel frei
const ROUTES = [
  [[11.0, 54.37], [10.69, 53.87], [10.05, 53.55], [8.8, 53.08], [8.05, 52.28], [7.63, 51.96], [7.47, 51.51], [7.18, 51.26], [6.96, 50.94], [6.7, 50.45], [6.64, 49.75], [7.0, 49.23]],
  [[6.85, 51.47], [7.47, 51.55], [8.53, 52.02], [9.73, 52.37], [10.52, 52.27], [11.63, 52.13], [12.6, 52.38], [13.1, 52.4]],
  [[6.25, 51.83], [6.85, 51.47], [6.78, 51.22], [6.96, 50.94], [8.1, 50.3], [8.68, 50.11], [9.93, 49.79], [11.08, 49.45], [12.1, 49.01], [13.43, 48.57]],
  [[6.08, 50.78], [6.96, 50.94], [7.85, 51.03], [9.6, 50.83], [10.32, 50.98], [11.03, 50.98], [11.59, 50.93], [12.92, 50.83], [13.74, 51.05], [14.99, 51.15]],
  [[9.6, 50.83], [8.68, 50.58], [8.68, 50.11], [8.65, 49.87], [8.69, 49.4], [8.4, 49.01], [7.85, 48.0], [7.59, 47.6]],
  [[7.0, 49.23], [7.77, 49.44], [8.47, 49.49], [9.22, 49.14], [10.0, 49.25], [11.08, 49.45], [11.86, 49.44], [12.5, 49.64]],
  [[9.33, 54.8], [9.67, 54.3], [9.98, 54.07], [9.95, 53.55], [9.8, 52.37], [9.93, 51.53], [9.5, 51.31], [9.68, 50.55], [9.93, 49.79], [10.0, 48.4], [10.3, 47.73], [10.7, 47.57]],
  [[6.38, 49.47], [7.17, 49.35], [8.4, 49.01], [9.18, 48.78], [10.0, 48.4], [10.9, 48.37], [11.58, 48.14], [12.13, 47.86], [12.95, 47.77]],
  [[13.2, 52.3], [12.24, 51.84], [12.2, 51.4], [11.85, 50.9], [11.92, 50.31], [11.58, 49.95], [11.08, 49.45], [11.42, 48.76], [11.58, 48.14]]];
const roadOk = (ci, x, z) => ci === GI && edgeDist(ci, x, z) >= 0.007 && Math.hypot(x - RX, z - RZ) > 0.078 && Math.hypot(x - STACK.de.x, z - STACK.de.z) > 0.05;
for (const pts of ROUTES) lay(pts, 0.003, 0.0013, roadM, roadOk, 'roads');
LOG.stackLine = +Math.min(lineDist(STACK.de.x, STACK.de.z), lineDist(STACK.eu.x, STACK.eu.z)).toFixed(4);   // muss größer sein als der Münzradius 0,03
// Häuser der Hauptstädte, die jetzt auf einem Fluss oder einer Straße stünden, kommen weg (und werden unten an freier Stelle ersetzt)
for (const h of HOUSES) {if (lineDist(h.x, h.z) < h.r + 0.003) {h.H.parent.remove(h.H); h.gone = true; LOG.removed++;} else OBS.push([h.x, h.z, h.r]);}
OBS.push([RX, RZ, 0.056], [STACK.de.x, STACK.de.z, 0.08], [STACK.eu.x, STACK.eu.z, 0.08], [BRU.x, BRU.z, 0.11], [ARC_FROM.x, ARC_FROM.z, 0.085]); for (const A of ARCS) OBS.push([A.to.x, A.to.z, 0.05]);

// ---------- Seen: [Länge, Breite, halbe Länge, halbe Breite (in Längengraden), Drehung] ----------
for (const [lo, la, a, b, rot] of [[12.45, 47.87, 0.1, 0.06, 0], [12.7, 53.45, 0.11, 0.1, 0.4], [11.32, 47.9, 0.045, 0.09, 0.15], [9.35, 47.62, 0.3, 0.09, -0.35], [6.55, 46.45, 0.38, 0.09, -0.3], [17.75, 46.85, 0.42, 0.06, 0.42],
  [10.7, 45.65, 0.07, 0.2, 0.1], [13.3, 58.9, 0.6, 0.38, 0.5], [14.55, 58.35, 0.14, 0.55, 0.1], [8.65, 45.95, 0.05, 0.2, 0.3], [-6.45, 54.6, 0.2, 0.14, 0]]) {
  const [x, z] = P(lo, la), ci = countryAt(C, x, z), ra = a * 0.1204 * 1.5, rb = b * 0.1204 * 1.5; if (ci < 0) continue; let ok = lineDist(x, z) > Math.max(ra, rb) + 0.004;
  for (let k = 0; k < 16 && ok; k++) {const t = k * PI / 8, ex = Math.cos(t) * ra * 1.12, ez = Math.sin(t) * rb * 1.12, px = x + ex * Math.cos(rot) + ez * Math.sin(rot), pz = z - ex * Math.sin(rot) + ez * Math.cos(rot);
    if (countryAt(C, px, pz) !== ci || edgeDist(ci, px, pz) < 0.004 || (ci !== GI && nearDE(px, pz, 0.03))) ok = false;}
  if (!ok) {LOG.skipped.push('See ' + lo + ',' + la); continue;}
  const m = add(parOf(ci), new THREE.CircleGeometry(1, 36).rotateX(-PI / 2), waterM, x, topY(C[ci]) + 0.0008, z); m.scale.set(ra, 1, rb); m.rotation.y = rot; m.castShadow = false; OBS.push([x, z, Math.max(ra, rb)]); LOG.lakes++;}

// ---------- Bausteine ----------
const stoneM = mat(0xeef0f4, {roughness: 0.8}), navyM = mat(0x4a5a86, {roughness: 0.6}), lightM = mat(0xfbfbf8, {roughness: 0.5}), glassM = mat(0xdde6f1, {roughness: 0.32, metalness: 0.25, bumpScale: 0.05}),
  domeM = new THREE.MeshStandardMaterial({color: 0xcfe4f2, roughness: 0.15, metalness: 0.2}), ironM = mat(0xe3e6ec, {roughness: 0.6}), rockM = mat(0xd3d9e5, {roughness: 0.9}), snowM = mat(0xffffff, {roughness: 0.6});
const ROOF = (() => {const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0, 0.5); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();
const UBOX = rbox(1, 1, 1, 0.075), CONE = new THREE.ConeGeometry(1, 1, 7, 1); CONE.translate(0, 0.5, 0);
const BLADE = new THREE.BoxGeometry(0.027, 0.0032, 0.0008); BLADE.translate(0.0145, 0, 0);
const WBLADE = new THREE.BoxGeometry(0.024, 0.0052, 0.0008); WBLADE.translate(0.0135, 0, 0);
export const SPIN = [];   // [Rotor, Phase, Tempo]
export const spin = v => {for (const [o, ph, w] of SPIN) o.rotation.z = ph + v * w;};
// Häuser als Instanzen (wie house() in world.js: Wand 0,8 breit, Satteldach 0,9 × 0,82, hohe Häuser ohne Dach)
const HB = new Map(), _q = new THREE.Quaternion(), _e = new THREE.Euler();
function putHouse(par, x, z, y, s, ry, tall) {if (!HB.has(par)) HB.set(par, {wall: [], roof: [[], [], []]}); const B = HB.get(par), hh = tall ? 1.6 + rnd() * 1.6 : 0.7 + rnd() * 0.3; _q.setFromEuler(_e.set(0, ry, 0));
  B.wall.push(new THREE.Matrix4().compose(V3(x, y + hh * s / 2, z), _q, V3(0.8 * s, hh * s, 0.8 * s)));
  if (!tall) B.roof[Math.floor(rnd() * 3)].push(new THREE.Matrix4().compose(V3(x, y + hh * s, z), _q, V3(0.9 * s, 0.9 * s, 0.82 * s))); LOG.houses++;}
function flushHouses() {for (const [par, B] of HB) {const mk = (geo, m, L) => {if (!L.length) return; const im = new THREE.InstancedMesh(geo, m, L.length); L.forEach((M, i) => im.setMatrixAt(i, M));
  im.instanceMatrix.needsUpdate = true; im.castShadow = im.receiveShadow = true; im.frustumCulled = false; par.add(im);}; mk(UBOX, wallM, B.wall); B.roof.forEach((L, k) => mk(ROOF, roofM[k], L));}}
function cluster(lo, la, n, {s0 = 0.022, s1 = 0.03, dMax = 0.05, towers = 0, d0 = 0.004} = {}) {const [cx, cz] = P(lo, la), ci = countryAt(C, cx, cz); if (ci < 0) return 0; let k = 0;
  for (let i = 0; i < 140 && k < n; i++) {const a = rnd() * PI * 2, d = d0 + Math.sqrt(rnd()) * (dMax - d0), x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d, s = s0 + rnd() * (s1 - s0), r = 0.62 * s;
    if (countryAt(C, x, z) !== ci || !roomIn(ci, x, z, r) || !free(x, z, r)) continue;
    putHouse(parOf(ci), x, z, topY(C[ci]), s, (rnd() < 0.5 ? 0 : PI / 2) + (rnd() - 0.5) * 0.5, k < towers); OBS.push([x, z, r]); k++;}
  return k;}
// Wahrzeichen: Platz in der Nähe der Stadt suchen (Spirale), nur im selben Land
function place(name, lo, la, build, maxD = 0.09) {const [cx, cz] = P(lo, la), want = countryAt(C, cx, cz), {G, r} = build();
  for (let k = 0; k < 500 && want >= 0; k++) {const d = k ? 0.004 + maxD * Math.sqrt(k / 500) : 0, a = k * 2.399963, x = cx + Math.cos(a) * d, z = cz + Math.sin(a) * d;
    if (countryAt(C, x, z) !== want || !roomIn(want, x, z, r) || !free(x, z, r, 0.004)) continue;
    G.position.set(x, topY(C[want]), z); parOf(want).add(G); OBS.push([x, z, r]); LOG.lm.push(name + ' ' + d.toFixed(3)); return G;}
  LOG.skipped.push(name); return null;}
function fernsehturm() {const G = new THREE.Group(); add(G, rbox(0.016, 0.005, 0.016, 0.0015), stoneM, 0, 0.0025, 0); add(G, new THREE.CylinderGeometry(0.0021, 0.0042, 0.085, 14), stoneM, 0, 0.0475, 0);
  add(G, new THREE.SphereGeometry(0.0105, 22, 14), domeM, 0, 0.09, 0); add(G, new THREE.CylinderGeometry(0.0007, 0.0018, 0.042, 8), lightM, 0, 0.1205, 0); return {G, r: 0.013};}
function dom() {const G = new THREE.Group(); add(G, rbox(0.017, 0.026, 0.04, 0.0015), stoneM, 0, 0.013, -0.008); const rf = add(G, ROOF, roofM[1], 0, 0.026, -0.008); rf.scale.set(0.017, 0.022, 0.04);
  for (const sx of [-1, 1]) {add(G, rbox(0.0092, 0.052, 0.0092, 0.001), stoneM, sx * 0.0052, 0.026, 0.0162); const sp = add(G, new THREE.ConeGeometry(0.0064, 0.036, 4), roofM[1], sx * 0.0052, 0.07, 0.0162); sp.rotation.y = PI / 4;}
  return {G, r: 0.031};}
function frauenkirche() {const G = new THREE.Group(); add(G, rbox(0.018, 0.022, 0.038, 0.0015), stoneM, 0, 0.011, -0.007); const rf = add(G, ROOF, roofM[0], 0, 0.022, -0.007); rf.scale.set(0.018, 0.02, 0.038);
  for (const sx of [-1, 1]) {add(G, rbox(0.0088, 0.046, 0.0088, 0.001), stoneM, sx * 0.005, 0.023, 0.0158); const d = add(G, new THREE.SphereGeometry(0.0052, 16, 12), roofM[1], sx * 0.005, 0.0478, 0.0158); d.scale.y = 1.2;
    add(G, new THREE.CylinderGeometry(0.0004, 0.0004, 0.006, 6), roofM[1], sx * 0.005, 0.0565, 0.0158);}
  return {G, r: 0.03};}
function skyline() {const G = new THREE.Group(); for (const [x, z, w, h] of [[-0.016, 0.004, 0.012, 0.055], [-0.002, -0.006, 0.014, 0.088], [0.013, 0.005, 0.012, 0.07], [-0.003, 0.016, 0.011, 0.045], [-0.016, -0.014, 0.011, 0.062]]) add(G, rbox(w, h, w, 0.0015), glassM, x, h / 2, z);
  add(G, new THREE.CylinderGeometry(0.0006, 0.0006, 0.016, 6), lightM, -0.002, 0.096, -0.006); return {G, r: 0.031};}
function hafen() {const G = new THREE.Group(), cols = [lightM, mat(0x8fa0bf), navyM, mat(0xb9c3d6)];
  for (const [cx, cz] of [[-0.012, 0], [0.012, 0.002]]) {const K = grp(G, cx, 0, cz); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(K, new THREE.BoxGeometry(0.0016, 0.03, 0.0016), navyM, sx * 0.005, 0.015, sz * 0.006);
    add(K, new THREE.BoxGeometry(0.013, 0.0022, 0.0145), navyM, 0, 0.0311, 0); add(K, new THREE.BoxGeometry(0.0022, 0.0022, 0.04), navyM, 0, 0.0333, 0.008); add(K, rbox(0.0045, 0.0045, 0.0055, 0.0008), lightM, 0, 0.0367, -0.002);}
  [[-0.012, 0], [0, 0], [0.012, 0], [-0.006, 1], [0.006, 1]].forEach(([x, lv], k) => add(G, new THREE.BoxGeometry(0.011, 0.0045, 0.0048), cols[k % 4], x, 0.00225 + lv * 0.0045, -0.018));
  return {G, r: 0.035};}
function eiffel() {const G = new THREE.Group(), up = V3(0, 1, 0);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) {const a = V3(sx * 0.02, 0, sz * 0.02), b = V3(sx * 0.0085, 0.03, sz * 0.0085), d = b.clone().sub(a), o = add(G, new THREE.CylinderGeometry(0.003, 0.0044, d.length(), 8), ironM); o.position.copy(a).lerp(b, 0.5); o.quaternion.setFromUnitVectors(up, d.clone().normalize());}
  const f = (rt, rb, h, y) => {const o = add(G, new THREE.CylinderGeometry(rt, rb, h, 4), ironM, 0, y + h / 2, 0); o.rotation.y = PI / 4;};
  add(G, rbox(0.025, 0.0026, 0.025, 0.0008), ironM, 0, 0.0308, 0); f(0.0058, 0.0115, 0.032, 0.0321); add(G, rbox(0.0105, 0.002, 0.0105, 0.0006), ironM, 0, 0.0651, 0); f(0.0011, 0.0052, 0.05, 0.0661); return {G, r: 0.032};}
function bigben() {const G = new THREE.Group(); add(G, rbox(0.0115, 0.062, 0.0115, 0.001), stoneM, 0.02, 0.031, 0); add(G, rbox(0.0135, 0.013, 0.0135, 0.001), lightM, 0.02, 0.0685, 0);
  const cl = add(G, new THREE.CircleGeometry(0.0043, 20), navyM, 0.02, 0.0685, 0.0069); cl.castShadow = false; const rf = add(G, new THREE.ConeGeometry(0.0098, 0.024, 4), roofM[1], 0.02, 0.087, 0); rf.rotation.y = PI / 4;
  add(G, rbox(0.04, 0.014, 0.012, 0.001), stoneM, -0.007, 0.007, 0); const hr = add(G, ROOF, roofM[1], -0.007, 0.014, 0); hr.rotation.y = PI / 2; hr.scale.set(0.012, 0.012, 0.04); return {G, r: 0.03};}
function pisa() {const G = new THREE.Group(); add(G, new THREE.CylinderGeometry(0.013, 0.013, 0.002, 22), stoneM, 0, 0.001, 0); const T = grp(G, 0, 0.0015, 0); T.rotation.z = -0.09;
  add(T, new THREE.CylinderGeometry(0.0072, 0.0072, 0.046, 18), lightM, 0, 0.023, 0); for (let k = 1; k <= 5; k++) add(T, new THREE.CylinderGeometry(0.0079, 0.0079, 0.0012, 18), stoneM, 0, k * 0.0075, 0);
  add(T, new THREE.CylinderGeometry(0.0055, 0.0055, 0.007, 16), lightM, 0, 0.0495, 0); return {G, r: 0.02};}
function windmill() {const G = new THREE.Group(); add(G, new THREE.CylinderGeometry(0.0062, 0.0105, 0.034, 8), lightM, 0, 0.017, 0); add(G, new THREE.ConeGeometry(0.0076, 0.009, 8), roofM[1], 0, 0.0385, 0);
  const ax = add(G, new THREE.CylinderGeometry(0.0009, 0.0009, 0.007, 6), roofM[1], 0, 0.034, 0.0092); ax.rotation.x = PI / 2;
  const rot = grp(G, 0, 0.034, 0.0128); for (let k = 0; k < 4; k++) {const b = add(rot, WBLADE, roofM[1]); b.rotation.z = k * PI / 2;} SPIN.push([rot, 0.4, 0.8]); return {G, r: 0.03};}
function peak(lo, la, rad, h) {const [x, z] = P(lo + (rnd() - 0.5) * 0.16, la + (rnd() - 0.5) * 0.1), ci = countryAt(C, x, z); if (ci < 0) return;
  for (const f of [1, 0.8, 0.62]) {const r = rad * f, hh = h * f; if (!roomIn(ci, x, z, r) || !free(x, z, r * 0.7, 0.0005)) continue; const par = parOf(ci), y = topY(C[ci]), ry = rnd() * PI;
    const b = add(par, CONE, rockM, x, y, z); b.scale.set(r, hh, r); b.rotation.y = ry; const c = add(par, CONE, snowM, x, y + hh * 0.56, z); c.scale.set(r * 0.455, hh * 0.455, r * 0.455); c.rotation.y = ry; OBS.push([x, z, r]); LOG.peaks++; return;}}
function turbine(lo, la, sea = false) {const [x, z] = P(lo, la), ci = countryAt(C, x, z), r = 0.03;
  if (sea ? (ci >= 0 || nearDE(x, z, 0.06) || !free(x, z, r)) : (ci < 0 || !roomIn(ci, x, z, 0.012) || !free(x, z, r))) {LOG.skipped.push('Windrad ' + lo + ',' + la); return;}
  const G = grp(sea ? DET_EU : parOf(ci), x, sea ? SEA_Y : topY(C[ci]), z); if (sea) add(G, new THREE.CylinderGeometry(0.004, 0.0046, 0.004, 12), navyM, 0, 0.002, 0);
  add(G, new THREE.CylinderGeometry(0.0013, 0.0021, 0.062, 10), lightM, 0, 0.031, 0); add(G, rbox(0.004, 0.004, 0.009, 0.001), lightM, 0, 0.063, 0.001);
  const rot = grp(G, 0, 0.063, 0.0062); for (let k = 0; k < 3; k++) {const b = add(rot, BLADE, lightM); b.rotation.z = k * 2 * PI / 3;} add(rot, new THREE.SphereGeometry(0.0022, 10, 8), lightM);
  SPIN.push([rot, rnd() * 6, 1.5 + rnd() * 0.5]); OBS.push([x, z, r]); LOG.turbines++;}

// ---------- Deutschland ----------
place('Fernsehturm', 13.4, 52.52, fernsehturm, 0.12); place('Kölner Dom', 6.96, 50.94, dom); place('Skyline Frankfurt', 8.68, 50.11, skyline); place('Hafen Hamburg', 9.99, 53.54, hafen); place('Frauenkirche', 11.58, 48.14, frauenkirche);
for (const [lo, la, rad, h] of [[10.3, 47.44, 0.016, 0.04], [10.98, 47.5, 0.018, 0.048], [11.45, 47.55, 0.015, 0.036], [12.2, 47.68, 0.014, 0.032], [12.92, 47.6, 0.016, 0.04], [10.65, 47.62, 0.013, 0.03], [11.85, 47.63, 0.013, 0.03]]) peak(lo, la, rad, h);
for (const [lo, la] of [[8.95, 54.6], [9.25, 54.2], [7.55, 53.5], [8.5, 52.72], [11.9, 53.95], [13.7, 53.2], [11.45, 52.68], [13.0, 51.9]]) turbine(lo, la);
for (const [lo, la] of [[6.3, 54.25], [6.75, 54.42], [7.2, 54.22], [13.95, 54.8]]) turbine(lo, la, true);
for (const [lo, la, n, o] of [[9.99, 53.55, 6, {towers: 1}], [11.58, 48.14, 6, {}], [6.96, 50.94, 5, {}], [8.68, 50.11, 3, {}], [9.18, 48.78, 4, {}], [6.78, 51.22, 3, {}], [12.37, 51.34, 4, {}], [7.47, 51.51, 3, {}], [7.01, 51.45, 2, {}],
  [8.8, 53.08, 3, {}], [13.74, 51.05, 4, {}], [9.73, 52.37, 4, {}], [11.08, 49.45, 4, {}], [13.4, 52.52, 5, {dMax: 0.16, d0: 0.11}], [10.13, 54.32, 2, {}], [12.1, 54.09, 2, {}], [11.63, 52.13, 2, {}], [9.5, 51.31, 2, {}], [7.85, 48.0, 2, {}],
  [7.0, 49.23, 2, {}], [8.4, 49.01, 2, {}], [8.47, 49.49, 2, {}], [7.63, 51.96, 2, {}], [8.53, 52.02, 2, {}], [10.52, 52.27, 2, {}], [12.92, 50.83, 2, {}], [12.1, 49.01, 2, {}], [10.9, 48.37, 2, {}], [11.03, 50.98, 2, {}], [9.93, 49.79, 2, {}],
  [10.69, 53.87, 2, {}], [11.42, 53.63, 1, {}], [8.05, 52.28, 1, {}], [10.0, 48.4, 2, {}], [13.43, 48.57, 1, {}], [14.33, 51.76, 1, {}], [8.2, 53.14, 1, {}], [9.43, 54.78, 1, {}], [12.13, 47.86, 1, {}], [6.64, 49.75, 1, {}], [11.97, 51.48, 2, {}]])
  cluster(lo, la, n, {dMax: 0.02 + 0.007 * n, ...o});

// ---------- Nachbarländer ----------
place('Eiffelturm', 2.2, 48.86, eiffel, 0.1); place('Big Ben', -0.12, 51.5, bigben, 0.1); place('Schiefer Turm', 10.4, 43.72, pisa); place('Windmühle', 4.85, 52.8, windmill, 0.1);
const RANGES = [   // [Radius, Höhe, [[Länge, Breite], …]]
  [0.027, 0.058, [[6.9, 44.3], [6.6, 44.9], [6.9, 45.5], [7.1, 45.95], [7.7, 46.0], [8.0, 46.45], [8.6, 46.6], [9.3, 46.5], [9.9, 46.75], [10.4, 46.6], [10.6, 47.0], [11.2, 46.9], [11.6, 47.05], [12.2, 47.1], [12.7, 47.1], [13.3, 47.2], [13.9, 47.4],
    [14.6, 47.35], [15.1, 47.55], [11.0, 46.4], [11.9, 46.45], [12.6, 46.6], [13.6, 46.5], [9.6, 47.1], [8.9, 46.9], [7.6, 46.45], [6.4, 45.2], [14.2, 46.4]]],   // Alpen
  [0.024, 0.048, [[-1.0, 43.1], [-0.2, 42.95], [0.6, 42.85], [1.5, 42.8], [-0.8, 42.6], [0.0, 42.45], [0.9, 42.35], [1.7, 42.3]]],   // Pyrenäen
  [0.034, 0.06, [[6.5, 60.0], [7.3, 60.6], [8.0, 61.3], [8.6, 61.9], [7.0, 61.2], [9.2, 62.3], [7.8, 59.5], [6.8, 59.2], [8.4, 60.4]]],   // Norwegen
  [0.024, 0.045, [[19.9, 49.2], [20.3, 49.15], [24.6, 47.6], [25.3, 46.6], [24.6, 45.55], [23.0, 45.4]]],   // Tatra und Karpaten
  [0.022, 0.04, [[10.3, 44.3], [11.2, 44.05], [12.6, 43.2], [13.5, 42.45], [14.1, 41.9]]],   // Apennin
  [0.024, 0.042, [[-4.8, 56.8], [-4.2, 57.1], [-5.2, 57.3]]]];   // Schottland
for (const [rad, h, pts] of RANGES) for (const [lo, la] of pts) peak(lo, la, rad * (0.8 + rnd() * 0.4), h * (0.75 + rnd() * 0.5));
for (const [lo, la] of [[8.8, 56.0], [9.3, 56.6], [5.9, 53.2], [-3.0, 54.6]]) turbine(lo, la);
for (const [lo, la, n] of [[4.85, 45.75, 3], [5.37, 43.3, 3], [1.44, 43.6, 3], [-0.58, 44.84, 3], [-1.55, 47.22, 2], [3.06, 50.63, 2], [7.26, 43.7, 2], [-1.68, 48.11, 2], [2.17, 41.39, 4], [-0.38, 39.47, 3], [-5.98, 37.39, 3], [-2.93, 43.26, 2], [-0.88, 41.65, 2],
  [-8.61, 41.15, 3], [7.69, 45.07, 3], [14.27, 40.85, 3], [11.25, 43.77, 2], [12.33, 45.44, 2], [11.34, 44.49, 2], [8.93, 44.41, 2], [13.36, 38.12, 2], [19.94, 50.06, 3], [18.65, 54.35, 3], [17.03, 51.11, 3], [16.93, 52.41, 3], [19.46, 51.76, 2],
  [14.55, 53.43, 2], [4.48, 51.92, 3], [5.47, 51.44, 2], [6.57, 53.22, 2], [4.4, 51.22, 2], [5.57, 50.63, 2], [15.44, 47.07, 2], [14.29, 48.31, 2], [11.39, 47.27, 2], [16.61, 49.2, 2], [18.28, 49.83, 2], [10.2, 56.15, 2], [10.39, 55.4, 2],
  [11.97, 57.71, 3], [13.0, 55.6, 2], [21.63, 47.53, 2], [20.15, 46.25, 2], [8.54, 47.37, 3], [6.14, 46.2, 2], [-2.24, 53.48, 3], [-1.9, 52.48, 3], [-4.25, 55.86, 2], [-3.19, 55.95, 2], [-1.55, 53.8, 2], [-3.18, 51.48, 2], [-8.47, 51.9, 2],
  [5.32, 60.39, 2], [16.44, 43.51, 2], [23.6, 46.77, 2], [21.23, 45.75, 2], [22.94, 40.64, 2], [23.9, 54.9, 2], [21.26, 48.72, 2], [24.03, 49.84, 2], [15.65, 46.55, 1], [27.6, 47.16, 2], [9.19, 45.3, 2], [12.5, 57.1, 1], [-5.93, 54.6, 2]])
  cluster(lo, la, n, {s0: 0.026, s1: 0.034, dMax: 0.024 + 0.008 * n});
// Hauptstädte wieder auffüllen, denen ein Fluss oder eine Straße Häuser genommen hat
for (const [n, [lo, la]] of Object.entries(CAPITALS)) {const lost = HOUSES.filter(h => h.n === n && h.gone).length; if (lost) cluster(lo, la, lost, {s0: 0.028, s1: 0.036, dMax: n === 'Berlin' ? 0.13 : 0.075, d0: n === 'Berlin' ? 0.07 : 0.012});}
flushHouses();
if (typeof window !== 'undefined') window.DETLOG = LOG;
