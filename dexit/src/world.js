// Dexit-Video (12.12.2026): die Welt aus Stil 1b (s3.js) als Modul für video.js.
// Europa über das ganze Bild, EU-Länder blau, übrige Länder sandfarben, glatte Oberflächen. Deutschland (Gruppe DEG) hebt sich heraus und wird gold,
// der rote Umriss (roter Faden) liegt außen an der Grenze auf der Seite der Nachbarn, damit Deutschland beim Heraus- und Hineinfahren nie hineinstößt.
// Dazu: Grenzübergang Kehl–Straßburg (Zoll), Exportbögen, Münzstapel für den Nettobeitrag, Verhandlungsbogen Berlin–Brüssel.
import {THREE, scene, cam, renderer, focus, key, hemi, add, grp, rbox, tex, V3, PI, R, RED, clamp, seg, eio, eo, sm, lerp} from '../../kit/knete_kit.js';
import {loadEurope, shapes, simplify, countryAt, centroid, inRing, CAPITALS} from './europe.js';
export {THREE, scene, cam, renderer, focus, key, hemi};

const KF = 0.3, LO0 = -26, LO1 = 50, LA0 = 30, LA1 = 72;
const EU = await loadEurope('./europe.json', {lo0: LO0, lo1: LO1, la0: LA0, la1: LA1, k: KF});
const area = r => {let s = 0; for (let i = 0, j = r.length - 1; i < r.length; j = i++) s += (r[j][0] - r[i][0]) * (r[j][1] + r[i][1]); return Math.abs(s / 2);};
export const C = EU.countries.map(c => ({...c, rings: c.rings.map(r => simplify(r, 0.0025)).filter(r => r.length > 3 && area(r) > 0.0005)})).filter(c => c.rings.length);
C.forEach(c => {c.rings.sort((a, b) => area(b) - area(a)); c.main = c.rings[0]; if (c.name === 'Åland') c.eu = true;});
export const P = (lo, la) => [0.4014 * (lo - 10.45) * KF, -0.64 * (la - 51.15) * KF];
export const GI = C.findIndex(c => c.name === 'Deutschland'), DE = C[GI];
export const SEA_Y = 0.0, HE = 0.05, HN = 0.03, LIFT = 0.5, NORTH = 0.3, BEV = 0.006;
export const topY = c => SEA_Y + (c.eu ? HE : HN);
const grainT = tex(512, 512, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) {const v = R() < 0.5 ? 150 : 106; g.fillStyle = `rgba(${v},${v},${v},0.35)`; g.fillRect(R() * w, R() * h, 2, 2);}});
grainT.wrapS = grainT.wrapT = THREE.RepeatWrapping; grainT.repeat.set(6, 6); grainT.colorSpace = THREE.NoColorSpace;
export const mat = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.82, bumpMap: grainT, bumpScale: 0.25, ...o});
export const NOC = 0xdccfb8, EUC = new THREE.Color(0x4f78d6), GOLD = new THREE.Color(0xf2c64e), CREAM = new THREE.Color(0xf7f0de);

// ---------- Meer ----------
const seaT = tex(2048, 2048, (g, w, h) => {g.fillStyle = '#8fb9da'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 900; i++) {const x = R() * w, y = R() * h, l = 24 + R() * 60; g.strokeStyle = `rgba(255,255,255,${0.1 + R() * 0.14})`; g.lineWidth = 2.2; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + l / 2, y - 5, x + l, y); g.stroke();}});
seaT.wrapS = seaT.wrapT = THREE.RepeatWrapping; seaT.repeat.set(9, 9);
{const sea = add(scene, new THREE.PlaneGeometry(60, 60).rotateX(-PI / 2), new THREE.MeshStandardMaterial({color: 0xd2d8de, map: seaT, roughness: 0.95, envMapIntensity: 0.4}), 0, SEA_Y - 0.001, 0); sea.castShadow = false;}
scene.background = new THREE.Color(0x8fb9da);

// ---------- Länder ----------
export const DEG = grp(scene);   // Deutschland mit allem, was darauf steht
export const deMat = mat(EUC.clone());
export const euMat = mat(EUC), noMat = mat(NOC), sideEU = mat(0x3d63bf), sideNo = mat(0xc7b99f);
C.forEach((c, i) => {const h = topY(c) - SEA_Y; const gg = new THREE.ExtrudeGeometry(shapes(c), {depth: h - BEV, bevelEnabled: true, bevelThickness: BEV, bevelSize: BEV, bevelOffset: -BEV, bevelSegments: 2, curveSegments: 1});
  gg.rotateX(-PI / 2); gg.translate(0, SEA_Y, 0);
  add(i === GI ? DEG : scene, gg, i === GI ? [deMat, deMat] : c.eu ? [euMat, sideEU] : [noMat, sideNo]);});

// ---------- die Lücke und der rote Umriss ----------
{const s = new THREE.Shape(DE.main.map(([x, z]) => new THREE.Vector2(x, -z))); const g = new THREE.ShapeGeometry(s); g.rotateX(-PI / 2);
  const m = add(scene, g, mat(0xe9eef2), 0, SEA_Y + 0.0015, 0); m.castShadow = false;}
// Umriss um RO nach außen versetzt (geglättet, nie näher als RO an der Grenze), Höhe nach dem Land darunter
function segNear(x, z, ring) {let best = 1e9, bx = 0, bz = 0; for (let i = 0; i < ring.length; i++) {const [ax, az] = ring[i], [cx, cz] = ring[(i + 1) % ring.length], dx = cx - ax, dz = cz - az;
  const t = clamp(((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1e-12)), px = ax + t * dx, pz = az + t * dz, d = Math.hypot(x - px, z - pz); if (d < best) {best = d; bx = px; bz = pz;}} return [best, bx, bz];}
function makeRim(RO, RT, segs) {const r = DE.main, n = r.length; let o = r.map(([x, z], i) => {const a = r[(i + n - 1) % n], b = r[(i + 1) % n]; let tx = b[0] - a[0], tz = b[1] - a[1]; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l;
    let nx = tz, nz = -tx; if (inRing(x + nx * 0.003, z + nz * 0.003, r)) {nx = -nx; nz = -nz;} return [x + nx * RO, z + nz * RO];});
  for (let it = 0; it < 6; it++) {o = o.map((p, i) => [(o[(i + n - 1) % n][0] + 2 * p[0] + o[(i + 1) % n][0]) / 4, (o[(i + n - 1) % n][1] + 2 * p[1] + o[(i + 1) % n][1]) / 4]);
    o = o.map(([x, z]) => {const [d, px, pz] = segNear(x, z, r); const inside = inRing(x, z, r); if (!inside && d >= RO) return [x, z]; const s = (inside ? -1 : 1) / (d || 1e-9); return [px + (x - px) * s * RO, pz + (z - pz) * s * RO];});}
  // Höhe: höchstes Nachbarland knapp außerhalb, sonst Meer; leicht geglättet, aber nie tiefer als die Fläche direkt darunter
  const base = o.map(([x, z]) => {let h = SEA_Y + 0.004; for (const [dx, dz] of [[0, 0], [0.005, 0], [-0.005, 0], [0, 0.005], [0, -0.005]]) {const ci = countryAt(C, x + dx, z + dz); if (ci >= 0 && ci !== GI) h = Math.max(h, topY(C[ci]));} return h;});
  const ys = base.map((_, i) => {let s = 0; for (let k = -3; k <= 3; k++) s += base[(i + k + n) % n]; return Math.max(s / 7, base[i]) + 0.0045;});
  const curve = new THREE.CatmullRomCurve3(o.map(([x, z], i) => V3(x, ys[i], z)), true, 'centripetal');
  const geo = new THREE.TubeGeometry(curve, segs, RT, 10, true), mesh = add(scene, geo, mat(RED, {emissive: RED, emissiveIntensity: 0.12, bumpScale: 0}));
  mesh.visible = false; return {geo, mesh, N: geo.index.count, ring: o, curve};}
export const RIM = makeRim(0.0098, 0.0085, 1600);
export const RIMT = makeRim(0.0036, 0.0021, 2400);   // dünne Fassung für die Nahaufnahme am Grenzübergang (dort wäre der dicke Umriss zu wuchtig)
let thin = false; export const thinRim = t => {thin = t;};
export const setRim = r => {const A = thin ? RIMT : RIM, B = thin ? RIM : RIMT; B.mesh.visible = false; A.mesh.visible = r > 0; A.geo.setDrawRange(0, Math.floor(A.N * clamp(r) / 6) * 6);};
export const [gcx, gcz] = centroid(DE.main);
DEG.children.forEach(m => m.position.set(-gcx, 0, -gcz)); DEG.position.set(gcx, SEA_Y, gcz);
const onDE = o => {o.position.x -= gcx; o.position.z -= gcz; DEG.add(o);};
export const nearDE = (x, z, d) => segNear(x, z, DE.main)[0] < d;

// ---------- Städte als kleine weiße Häuser, Reichstag, EU-Flagge, Schiffe (wie s3.js) ----------
export const wallM = mat(0xfbf9f4), roofM = [mat(0xd9dde6), mat(0xc8ccd6), mat(0xeceef3)];
const roofGeo = (() => {const s = new THREE.Shape(); s.moveTo(-0.5, 0); s.lineTo(0.5, 0); s.lineTo(0, 0.5); s.closePath(); const g = new THREE.ExtrudeGeometry(s, {depth: 1, bevelEnabled: false}); g.translate(0, 0, -0.5); return g;})();
export function house(x, z, y, s, ry, tall, par = scene) {const H = new THREE.Group(); H.position.set(x, y, z); H.rotation.y = ry; H.scale.setScalar(s);
  const hh = tall ? 1.6 + R() * 1.4 : 0.7 + R() * 0.3; add(H, rbox(0.8, hh, 0.8, 0.06), wallM, 0, hh / 2, 0);
  if (!tall) {const r = add(H, roofGeo, roofM[Math.floor(R() * 3)], 0, hh, 0); r.scale.set(0.9, 0.9, 0.82);} par.add(H); return H;}
// Häuser um die Hauptstädte, ohne Überschneidung: Abstand zueinander, zum Reichstag (Berlin), zur Fahnenstange (Brüssel) und zu den Münzstapeln
export const STK_LL = {de: [8.2, 50.65], eu: [4.1, 50.45]};   // Münzstapel: seit Fassung 2 östlich des Rheins im freien Feld zwischen A3, A4 und A5
const STK = [P(7.75, 50.55), P(4.1, 50.45), P(...STK_LL.de)];
export const HOUSES = [];   // {x, z, r, H, ci}: Häuser der Hauptstädte (detail.js räumt Flüsse und Straßen frei und ergänzt Städte)
for (const [n, [lo, la]] of Object.entries(CAPITALS)) {const [x, z] = P(lo, la), ci = countryAt(C, x, z); if (ci < 0) continue; const y = topY(C[ci]), placed = [];
  for (let i = 0; i < 60 && placed.length < 6; i++) {const a = R() * PI * 2, d = n === 'Berlin' ? 0.072 + R() * 0.03 : n === 'Brüssel' ? 0.03 + R() * 0.03 : 0.006 + R() * 0.042,
      px = x + Math.cos(a) * d, pz = z + Math.sin(a) * d, sc = 0.03 + R() * 0.008, r = 0.6 * sc;
    if (countryAt(C, px, pz) !== ci || (ci !== GI && nearDE(px, pz, 0.022 + r + 0.006))) continue;
    if (STK.some(([sx, sz]) => Math.hypot(px - sx, pz - sz) < r + 0.045)) continue;
    if (placed.some(([qx, qz, qr]) => Math.hypot(px - qx, pz - qz) < r + qr + 0.003)) continue;
    placed.push([px, pz, r]); const H = house(px, pz, y, sc, R() * PI, placed.length <= 2 && n !== 'Berlin'); if (ci === GI) {scene.remove(H); onDE(H);} HOUSES.push({x: px, z: pz, r, H, ci, n});}}
// Berlin: kleines Reichstagsgebäude mit Glaskuppel
export const REICH = new THREE.Group();
{const [x, z] = P(13.4, 52.52); REICH.position.set(x, topY(DE), z); REICH.rotation.y = 0.2;
  add(REICH, rbox(0.09, 0.03, 0.058, 0.006), wallM, 0, 0.015, 0); for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(REICH, rbox(0.018, 0.042, 0.018, 0.004), wallM, sx * 0.041, 0.021, sz * 0.024);
  add(REICH, new THREE.SphereGeometry(0.017, 20, 12, 0, PI * 2, 0, PI / 2), new THREE.MeshStandardMaterial({color: 0xcfe4f2, roughness: 0.15, metalness: 0.2}), 0, 0.03, 0); onDE(REICH);}
// EU-Flagge in Brüssel
export const BRU = (() => {const [x, z] = P(4.35, 50.85); return V3(x, topY(C[countryAt(C, x, z)]), z);})();
{const F = grp(scene, BRU.x, BRU.y, BRU.z, -0.4);
  add(F, new THREE.CylinderGeometry(0.003, 0.0036, 0.2, 12), mat(0xf4f4f6, {metalness: 0.4, roughness: 0.4}), 0, 0.1, 0); add(F, new THREE.SphereGeometry(0.006, 12, 8), mat(0xf2c64e), 0, 0.203, 0);
  const ft = tex(600, 400, (g, w, h) => {g.fillStyle = '#2f4fae'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd84a';
    for (let i = 0; i < 12; i++) {const a = i / 12 * PI * 2, cx = w / 2 + Math.cos(a) * h * 0.32, cy = h / 2 + Math.sin(a) * h * 0.32; g.beginPath();
      for (let k = 0; k < 10; k++) {const r = k % 2 ? 9 : 21, b = -PI / 2 + k * PI / 5; g.lineTo(cx + Math.cos(b) * r, cy + Math.sin(b) * r);} g.closePath(); g.fill();}});
  const fg = new THREE.PlaneGeometry(0.1, 0.066, 20, 2); const fp = fg.attributes.position; for (let i = 0; i < fp.count; i++) {const u = (fp.getX(i) + 0.05) / 0.1; fp.setZ(i, Math.sin(u * 6) * 0.005 * u);} fg.computeVertexNormals();
  add(F, fg, new THREE.MeshStandardMaterial({map: ft, roughness: 0.8, side: THREE.DoubleSide}), 0.051, 0.165, 0);}
export const FLAGTOP = BRU.clone().add(V3(0, 0.21, 0));
for (const [lo, la, ry] of [[3.5, 54.4, 0.5], [6.8, 55.2, -0.3], [16.5, 55.0, 1.0], [19.6, 56.3, 0.2], [0.5, 50.6, 0.2], [-4.5, 47.0, 1.1], [12.6, 44.2, 2.3], [5.0, 42.6, -0.5], [9.5, 40.6, 1.4], [17.6, 41.6, 0.8], [-7.5, 44.6, 0.3]]) {
  const [x, z] = P(lo, la); if (countryAt(C, x, z) >= 0) continue;
  const S = grp(scene, x, SEA_Y, z, ry); add(S, rbox(0.06, 0.012, 0.018, 0.005), mat(0x3f4c66), 0, 0.006, 0); add(S, rbox(0.03, 0.012, 0.014, 0.004), mat(0xfbf9f4), -0.008, 0.017, 0);
  const wake = add(S, new THREE.PlaneGeometry(0.1, 0.01).rotateX(-PI / 2), new THREE.MeshBasicMaterial({color: 0xffffff, transparent: true, opacity: 0.45, depthWrite: false}), -0.075, 0.0008, 0); wake.castShadow = false;}

// ---------- Deutschland: Austritt (u 0..1), danach wieder an seinen Platz (d 0..1), bleibt gold ----------
export const LIFTED = {pos: V3(gcx + 0.03, SEA_Y + LIFT, gcz - NORTH), rot: [0.1, 0.06, -0.07]};
export function setGermany(u, d = 0, cw = [0.1, 0.45], upE = eio) {const up = upE(seg(u, 0, 0.75)), side = eio(seg(u, 0.45, 1));
  let x = gcx + 0.03 * side, y = SEA_Y + LIFT * up, z = gcz - NORTH * side, rx = 0.1 * side, ry = 0.06 * side, rz = -0.07 * side;
  if (d > 0) {const a = eio(seg(d, 0, 0.55)), b = eio(seg(d, 0.45, 1));   // erst zurück über die Lücke und gerade richten, dann senkrecht hinunter
    x = lerp(x, gcx, a); z = lerp(z, gcz, a); rx = lerp(rx, 0, a); ry = lerp(ry, 0, a); rz = lerp(rz, 0, a); y = b > 0 ? lerp(SEA_Y + 0.28, SEA_Y, b) : lerp(y, SEA_Y + 0.28, a);}
  DEG.position.set(x, y, z); DEG.rotation.set(rx, ry, rz);
  const c = eio(seg(u, cw[0], cw[1]));   // Blau → helles Creme → Gold, damit der Wechsel nicht über ein Grau-Rosa läuft
  if (c < 0.5) deMat.color.copy(EUC).lerp(CREAM, c * 2); else deMat.color.copy(CREAM).lerp(GOLD, c * 2 - 1);
  setRim(seg(u, 0.3, 0.85));}

// ---------- Grenzübergang Kehl–Straßburg (nur in der Nahaufnahme sichtbar) ----------
export const BORDER = grp(scene); BORDER.visible = false;
const roadM = mat(0x6b7080, {roughness: 0.9, bumpScale: 0.1}), lineM = new THREE.MeshStandardMaterial({color: 0xf4f4f0, roughness: 0.7}), postM = mat(0xf4f4f6, {metalness: 0.2, roughness: 0.5});
export const XING = (() => {const zK = P(7.8, 48.574)[1]; let best = null;   // Schnittpunkt der Grenze mit der Straße auf der Breite von Kehl
  const r = DE.main; for (let i = 0; i < r.length; i++) {const [ax, az] = r[i], [bx, bz] = r[(i + 1) % r.length]; if ((az - zK) * (bz - zK) > 0 || az === bz) continue; const x = ax + (zK - az) / (bz - az) * (bx - ax);
    if (!best || Math.abs(x - P(7.8, 48.574)[0]) < Math.abs(best - P(7.8, 48.574)[0])) best = x;}
  const o = RIMT.ring; let xr = null; for (let i = 0; i < o.length; i++) {const [ax, az] = o[i], [bx, bz] = o[(i + 1) % o.length]; if ((az - zK) * (bz - zK) > 0 || az === bz) continue; const x = ax + (zK - az) / (bz - az) * (bx - ax);
    if (Math.abs(x - best) < 0.03 && (xr === null || Math.abs(x - best) < Math.abs(xr - best))) xr = x;}
  return {x: best, xr, z: zK, y: HE};})();
export const VEH = [];   // {m, lane, x(v)}
export const BARS = [];  // Schranken, drehen sich um die waagerechte Achse an der Stütze
{const {x: xb, xr, z: zK, y: Y} = XING, RW = 0.034, x0 = xb - 0.62, x1 = xb + 0.5, L = x1 - x0;
  const road = add(BORDER, new THREE.BoxGeometry(L, 0.0016, RW), roadM, (x0 + x1) / 2, Y + 0.0008, zK); road.castShadow = false;
  for (const s of [-1, 1]) {const e = add(BORDER, new THREE.BoxGeometry(L, 0.0018, 0.0014), lineM, (x0 + x1) / 2, Y + 0.0009, zK + s * (RW / 2 - 0.0022)); e.castShadow = false;}
  for (let x = x0 + 0.01; x < x1 - 0.01; x += 0.022) {if (Math.abs(x - xb) < 0.03) continue; const d = add(BORDER, new THREE.BoxGeometry(0.011, 0.0018, 0.0013), lineM, x, Y + 0.0009, zK); d.castShadow = false;}
  // Zollstation auf deutscher Seite: flaches Dach auf vier Stützen über beiden Spuren, Zollhäuschen daneben
  const cx = xb + 0.06, cw = 0.07, cd = RW + 0.03, ch = 0.04;
  add(BORDER, rbox(cw, 0.006, cd, 0.002), mat(0xfbfbf8), cx, Y + ch + 0.003, zK);
  add(BORDER, new THREE.BoxGeometry(cw + 0.002, 0.004, 0.002), mat(0x2f3c66), cx, Y + ch + 0.003, zK + cd / 2 + 0.0005);
  for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(BORDER, new THREE.CylinderGeometry(0.0016, 0.0016, ch, 10), postM, cx + sx * (cw / 2 - 0.005), Y + ch / 2, zK + sz * (cd / 2 - 0.004));
  const booth = (bx, bz) => {add(BORDER, rbox(0.022, 0.022, 0.016, 0.002), wallM, bx, Y + 0.011, bz); add(BORDER, rbox(0.026, 0.003, 0.02, 0.0012), mat(0x2f3c66), bx, Y + 0.0235, bz);
    const w = add(BORDER, new THREE.BoxGeometry(0.016, 0.008, 0.0006), new THREE.MeshStandardMaterial({color: 0x9fc4e0, roughness: 0.15, metalness: 0.3}), bx, Y + 0.014, bz + 0.0082); w.castShadow = false;};
  booth(cx + 0.012, zK - RW / 2 - 0.016); booth(xr - 0.05, zK + RW / 2 + 0.016);
  {const st = tex(512, 160, (g, w, h) => {g.fillStyle = '#2f3c66'; g.beginPath(); g.roundRect(0, 0, w, h, 22); g.fill(); g.fillStyle = '#fff'; g.font = '800 112px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('ZOLL', w / 2, h / 2 + 6);});
   add(BORDER, rbox(0.042, 0.013, 0.003, 0.001), mat(0x2f3c66), cx, Y + ch + 0.013, zK); const f = add(BORDER, new THREE.PlaneGeometry(0.04, 0.0125), new THREE.MeshStandardMaterial({map: st, roughness: 0.6}), cx, Y + ch + 0.013, zK + 0.0016); f.castShadow = false;
   for (const sx of [-1, 1]) add(BORDER, new THREE.BoxGeometry(0.0015, 0.007, 0.0015), postM, cx + sx * 0.014, Y + ch + 0.006, zK);}
  // Schranken: Fuß am Straßenrand, Arm quer über die eigene Spur; gestreift in Weiß und Dunkelblau (Rot bleibt dem roten Faden vorbehalten)
  const armT = tex(256, 16, (g, w, h) => {for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#2f3c66' : '#fbfbf8'; g.fillRect(i * w / 8, 0, w / 8, h);}});
  const bar = (bx, side) => {const B = grp(BORDER, bx, Y, zK + side * (RW / 2 + 0.003)); add(B, rbox(0.006, 0.014, 0.006, 0.0015), postM, 0, 0.007, 0);
    const piv = grp(B, 0, 0.0115, 0), arm = add(piv, new THREE.BoxGeometry(0.0024, 0.0024, RW / 2 + 0.002), new THREE.MeshStandardMaterial({map: armT, roughness: 0.6}), 0, 0, -side * (RW / 4 + 0.001));
    arm.geometry.translate(0, 0, 0); BARS.push({piv, side}); return B;};
  bar(xr - 0.014, 1);     // Richtung Deutschland (Spur Süd, z +): vor dem Umriss auf französischer Seite
  bar(cx + 0.03, -1);     // Richtung Frankreich (Spur Nord, z −): unter dem Zolldach
  // Fahrzeuge: Lkw mit Waren aus Frankreich auf der Südspur (fahren nach Osten), Autos aus Deutschland auf der Nordspur (fahren nach Westen)
  const COLS = [0xf4f4f0, 0xb9c3d6, 0xd9d2c3, 0x8fa0bf, 0xe8e4da, 0x6f7a92];
  const truck = (c) => {const T = new THREE.Group(); add(T, rbox(0.026, 0.012, 0.0105, 0.0015), mat(0xf6f5f1), -0.004, 0.0085, 0); add(T, rbox(0.008, 0.009, 0.0098, 0.0018), mat(c), 0.0135, 0.0068, 0);
    add(T, new THREE.BoxGeometry(0.0006, 0.004, 0.008), new THREE.MeshStandardMaterial({color: 0x23293a, roughness: 0.2}), 0.0177, 0.0082, 0);
    for (const wx of [-0.012, 0.002, 0.0125]) for (const s of [-1, 1]) add(T, new THREE.CylinderGeometry(0.0022, 0.0022, 0.0015, 12).rotateX(PI / 2), mat(0x2a2d36), wx, 0.0022, s * 0.0048); return T;};
  const car = (c) => {const T = new THREE.Group(); add(T, rbox(0.016, 0.0048, 0.0085, 0.0016), mat(c), 0, 0.0036, 0); add(T, rbox(0.009, 0.004, 0.0075, 0.0015), mat(c), -0.0012, 0.0072, 0);
    add(T, new THREE.BoxGeometry(0.0085, 0.0028, 0.0078), new THREE.MeshStandardMaterial({color: 0x2c3448, roughness: 0.2, metalness: 0.3}), -0.0012, 0.0072, 0);
    for (const wx of [-0.005, 0.005]) for (const s of [-1, 1]) add(T, new THREE.CylinderGeometry(0.0018, 0.0018, 0.0012, 12).rotateX(PI / 2), mat(0x2a2d36), wx, 0.0018, s * 0.0038); return T;};
  // Bewegung: fahren mit gleicher Geschwindigkeit heran und bremsen bis zum Stand (Abstände werden in video.js geprüft)
  const mkLane = (n, stop0, dir, zl, mk, len, gap, tStop) => {for (let k = 0; k < n; k++) {const m = mk(COLS[(k * 3 + (dir > 0 ? 0 : 2)) % COLS.length]); BORDER.add(m); m.rotation.y = dir > 0 ? 0 : PI;
    const sx = stop0 - dir * k * (len + gap), ts = tStop + k * 0.18, dist = 0.16 + k * 0.004;
    const tb = ts - 1.9, v0 = 2 * dist / 1.9;
    VEH.push({m, dir, len, x: vv => {const v = vv - TZ; return v < tb ? sx - dir * (dist + v0 * (tb - v)) : sx - dir * dist * Math.pow(1 - clamp((v - tb) / 1.9), 2);}, z: zl, y: Y + 0.0016});}};
  mkLane(7, xr - 0.014 - 0.006 - 0.014, 1, zK + RW / 4, truck, 0.0305, 0.006, 0.85);
  mkLane(5, cx + 0.03 + 0.006 + 0.0085, -1, zK - RW / 4, car, 0.017, 0.006, 1.05);
  // ein paar Häuser und Bäume: Kehl (Osten, Deutschland) und Straßburg (Westen, Frankreich)
  const treeM = [mat(0x7fae84), mat(0x93bd8b), mat(0x6a9c78)], trunkM = mat(0x8a7560);
  const tree = (x, z, s) => {const T = grp(BORDER, x, Y, z); add(T, new THREE.CylinderGeometry(0.0012 * s, 0.0016 * s, 0.008 * s, 8), trunkM, 0, 0.004 * s, 0);
    const b = add(T, new THREE.IcosahedronGeometry(0.0062 * s, 2), treeM[Math.floor(R() * 3)], 0, 0.0115 * s, 0); b.scale.y = 1.15;};
  const placed = [[cx, zK, 0.07], [xr - 0.05, zK + RW / 2 + 0.016, 0.02], [cx + 0.012, zK - RW / 2 - 0.016, 0.02]];
  const ok = (x, z, r) => {const ci = countryAt(C, x, z); if (ci < 0 || (ci !== GI && C[ci].name !== 'Frankreich')) return false; if (nearDE(x, z, 0.014 + r) || Math.abs(z - zK) < RW / 2 + r + 0.004) return false;
    return placed.every(([px, pz, pr]) => Math.hypot(x - px, z - pz) > r + pr + 0.002);};
  // Allee: Bäume in gleichmäßigem Abstand an beiden Straßenrändern
  for (let x = x0 + 0.02; x < x1 - 0.02; x += 0.024) for (const sd of [-1, 1]) {const z = zK + sd * (RW / 2 + 0.009); if (ok(x, z, 0.005)) {placed.push([x, z, 0.005]); tree(x, z, 0.85);}}
  // zwei Ortschaften: Kehl (Osten) und Straßburg (Westen), Häuser in Reihen wie an kleinen Straßen
  for (const [ox, oz, nx, nz] of [[xb + 0.13, zK - 0.075, 7, 4], [xb + 0.11, zK + 0.06, 5, 3], [xb - 0.15, zK - 0.08, 8, 4], [xb - 0.17, zK + 0.065, 6, 3]])
    for (let ix = 0; ix < nx; ix++) for (let iz = 0; iz < nz; iz++) {if (R() < 0.18) continue; const x = ox + (ix - nx / 2) * 0.021 + (R() - 0.5) * 0.004, z = oz + (iz - nz / 2) * 0.024 + (R() - 0.5) * 0.004, r = 0.0105;
      if (!ok(x, z, r)) continue; placed.push([x, z, r]); house(x, z, Y, 0.016 + R() * 0.004, (R() < 0.5 ? 0 : PI / 2) + (R() - 0.5) * 0.08, false, BORDER);}
  // Waldstücke
  for (const [ox, oz, n] of [[xb + 0.03, zK - 0.13, 40], [xb + 0.25, zK + 0.0, 30], [xb - 0.05, zK + 0.1, 26], [xb - 0.3, zK - 0.02, 30], [xb + 0.22, zK - 0.17, 30], [xb - 0.18, zK - 0.19, 30], [xb + 0.06, zK + 0.13, 20], [xb - 0.02, zK - 0.24, 30]])
    for (let i = 0, k = 0; i < 200 && k < n; i++) {const a = R() * PI * 2, d = Math.sqrt(R()) * 0.05, x = ox + Math.cos(a) * d, z = oz + Math.sin(a) * d * 0.8, s = 0.75 + R() * 0.45, r = 0.0062 * s; if (!ok(x, z, r)) continue; placed.push([x, z, r]); k++; tree(x, z, s);}}
let TZ = 30.05; export const setBorderTime = t => {TZ = t;};   // Stimm-Zeit, zu der sich die Schranken senken (die Fahrzeuge halten 0,85 s und 1,05 s später an)
export function setBorder(v) {const lo = sm(seg(v - TZ, 0, 0.7));   // Schranken senken sich bei „Zollkontrollen“
  for (const b of BARS) b.piv.rotation.x = b.side * (1 - lo) * PI / 2 * 0.98;
  for (const c of VEH) {c.m.position.set(c.x(v), c.y, c.z);}}

// ---------- Exportbögen (von Deutschland in andere EU-Länder) ----------
export const ARCS = [];
{const from = V3(gcx + 0.02, HE, gcz + 0.02);
  for (const [lo, la, h] of [[2.35, 48.86, 0.42], [4.9, 52.2, 0.3], [21.01, 52.23, 0.45], [12.5, 41.9, 0.5], [16.37, 48.21, 0.36], [-3.7, 40.42, 0.62], [14.42, 50.08, 0.26], [4.4, 50.7, 0.3], [9.0, 45.5, 0.38], [19.04, 47.5, 0.42], [12.57, 55.68, 0.32]]) {
    const [x, z] = P(lo, la), ci = countryAt(C, x, z), to = V3(x, ci >= 0 ? topY(C[ci]) : SEA_Y, z), mid = from.clone().lerp(to, 0.5); mid.y += h;
    const curve = new THREE.QuadraticBezierCurve3(from.clone(), mid, to), geo = new THREE.TubeGeometry(curve, 120, 0.011, 10, false);
    const m = add(scene, geo, new THREE.MeshStandardMaterial({color: 0xfff6dc, emissive: 0xf2c64e, emissiveIntensity: 0.35, roughness: 0.5})); m.visible = false; m.castShadow = false;
    const dot = add(scene, new THREE.SphereGeometry(0.024, 18, 12), new THREE.MeshStandardMaterial({color: 0xfff6dc, emissive: 0xf2c64e, emissiveIntensity: 0.35, roughness: 0.5}), to.x, to.y + 0.004, to.z); dot.visible = false; dot.scale.y = 0.5;
    ARCS.push({m, geo, N: geo.index.count, dot, to});}}
export const ARC_FROM = V3(gcx + 0.02, HE, gcz + 0.02);
export function setArcs(v, a0, show) {ARCS.forEach((A, k) => {const u = eio(seg(v, a0 + k * 0.12, a0 + k * 0.12 + 0.75)); A.m.visible = show && u > 0; A.geo.setDrawRange(0, Math.floor(A.N * u / 6) * 6);
  const d = back(seg(v, a0 + k * 0.12 + 0.7, a0 + k * 0.12 + 0.95)); A.dot.visible = show && d > 0; A.dot.scale.set(d, d * 0.5, d);});}
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};

// ---------- Verhandlungsbogen Berlin–Brüssel (Deutschland schwebt dabei) ----------
export const NEGO = (() => {setGermany(1); DEG.updateMatrixWorld(true); const a = REICH.localToWorld(V3(0, 0.052, 0)), b = FLAGTOP.clone().add(V3(0, 0.012, 0));
  // kubischer Bogen: erst steil nach oben, über Deutschland hinweg, dann nach Brüssel hinunter; so hoch, dass er Deutschland (samt Dokumenten) nirgends berührt
  const clear = c => {for (let i = 6; i <= 200; i++) {const q = DEG.worldToLocal(c.getPoint(i / 200)), x = q.x + gcx, z = q.z + gcz;
    const inside = inRing(x, z, DE.main) || segNear(x, z, DE.main)[0] < 0.06; if (inside && q.y < HE + 0.07 && q.y > -0.08) return false;} return true;};
  let curve, h = 0.25; for (; h < 1.5; h += 0.03) {curve = new THREE.CubicBezierCurve3(a, a.clone().add(V3(-0.05, h, 0.02)), b.clone().add(V3(0.1, h * 0.9, -0.05)), b); if (clear(curve)) break;}
  if (h >= 1.5) console.error('Verhandlungsbogen schneidet Deutschland');
  const geo = new THREE.TubeGeometry(curve, 200, 0.0085, 10, false);
  const m = add(scene, geo, new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.5, emissive: 0xffffff, emissiveIntensity: 0.15})); m.visible = false; m.castShadow = false;
  const docM = new THREE.MeshStandardMaterial({color: 0xffffff, roughness: 0.6}), docs = [0, 1].map(() => {const d = add(scene, rbox(0.07, 0.005, 0.092, 0.002), docM); d.visible = false; return d;});
  setGermany(0); return {curve, geo, m, N: geo.index.count, docs, h};})();

// ---------- Münzen: Nettobeitrag Deutschland → Brüssel ----------
const coinTop = tex(256, 256, (g, w, h) => {g.fillStyle = '#e9bd4f'; g.fillRect(0, 0, w, h); g.strokeStyle = '#c99a2e'; g.lineWidth = 10; g.beginPath(); g.arc(w / 2, h / 2, w * 0.4, 0, PI * 2); g.stroke();
  g.fillStyle = '#c99a2e'; g.font = '800 150px "Inter Tight"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('€', w / 2 + 4, h / 2 + 8);});
const coinSide = new THREE.MeshStandardMaterial({color: 0xe2b046, metalness: 0.55, roughness: 0.38}), coinFace = new THREE.MeshStandardMaterial({map: coinTop, metalness: 0.45, roughness: 0.4});
export const CR = 0.03, CH = 0.0105;
const coinGeo = new THREE.CylinderGeometry(CR, CR, CH, 40);
const mkCoin = () => {const m = add(scene, coinGeo, [coinSide, coinFace, coinFace]); m.rotation.order = 'YXZ'; m.visible = false; return m;};
export const STACK = (() => {const pick = (lo, la) => {const [x, z] = P(lo, la), ci = countryAt(C, x, z); return V3(x, topY(C[ci]), z);};
  return {de: pick(...STK_LL.de), eu: pick(...STK_LL.eu)};})();
export const COINS = {n0: 16, out: 12, back: 3, list: []};
for (let i = 0; i < COINS.n0; i++) COINS.list.push(mkCoin());
