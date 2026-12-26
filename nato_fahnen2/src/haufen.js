// Zehn Euro als Stapel und der Münzberg daneben (1.690 Stück), alles im selben Maß (MASS, 9-fach) und als reine Funktion der Zeit. Beide Teile (B und C) benutzen genau das hier:
//   if (zeige(haufen, t > … && t < …)) …       in ereignisse(t)   (auch leih() ist schon geschehen)
//   haufenSetzen(tt);                           in bewegt(tt): stellt Stapel und Berg. Ab 44,6 s liegt alles still, spätere Zeiten sind erlaubt. Es zeigt den Haufen NICHT von selbst
//   STAPEL = [x, y] des Zehnerstapels, BERG = Mitte des Bergs, STAPELHOCH = Höhe des Stapels, muenze1(t) = Mitte der ersten Münze im Flug (für die Kamera), {frei: false} setzt nur den Stapel
// Lagen der 1.690 aus ../modelle/muenzfall.bin (100 Bilder je Sekunde von 41,0 bis 44,6 s, gerechnet mit ../muenzphysik.mjs)
import {THREE, scene, V, PI, cl, mi, weich, leih, zufall} from './kern.js'; import {muenzsatz, D, DI} from './muenzen.js'; import {MASS} from './uebergabe.js'; import {T} from './zeit_b.js';
const R = D / 2 * MASS, H = DI * MASS;
export const STAPEL = [-3.35, -7.65], BERG = [-3.75, -4.35], STAPELHOCH = 10 * H;
const roh = await fetch(new URL('../modelle/muenzfall.bin', import.meta.url)).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null), kopf = roh && new Float32Array(roh, 0, 8), [N, NB, BPS, T0, E] = kopf || [0, 0, 100, 41, 1], P = roh && new Int16Array(roh, 32);
if (!roh) console.warn('INFO muenzfall.bin fehlt, erst node nato_fahnen2/muenzphysik.mjs starten');
const gruppe = new THREE.Group(), zehn = muenzsatz(10, {fein: true, mass: MASS}), berg = N ? muenzsatz(N, {mass: MASS}) : null; for (const s of [zehn, berg]) if (s) gruppe.add(s.gruppe);
export const haufen = leih({g: gruppe}); scene.add(gruppe);
if (berg) {const [a, ...r] = berg.gruppe.children; for (const m of r) m.instanceMatrix = a.instanceMatrix;}      // die drei Netze einer Münze teilen sich die Lagen: nur einmal rechnen und hochladen
if (berg) {const [ra, ri, ke] = berg.gruppe.children.map(m => {const k = m.material.clone(); k.onBeforeCompile = m.material.onBeforeCompile; return m.material = k;}); ra.color.set('#ffc861'); ri.color.set('#ffcb68'); ke.color.set('#f1eadb'); for (const m of [ra, ri]) {m.emissive.set('#4a2c06'); m.emissiveIntensity = 0.55; m.roughness = 0.30;}}      // sattes Gold, sonst spiegelt der Haufen nur den grauen Himmel
const BM = berg?.gruppe.children[0].instanceMatrix;

// ---------- zehn Schläge ----------
const z = zufall(23), LAGE = Array.from({length: 10}, (_, i) => ({dx: (z() - 0.5) * 0.017, dy: (z() - 0.5) * 0.017, dreh: i ? (z() - 0.5) * 2.4 : 0.25, kipp: (i === 9 ? 17 : 10 + 7 * z()) * PI / 180, az: z() * 6.28, um: (z() > 0.5 ? 1 : -1) * (7 + 5 * z()), v: 4.3, ruhe: i === 9 ? 1.05 : 0.235}));
const KL = i => T.muenzeSchlag[i], qa = new THREE.Quaternion(), qb = new THREE.Quaternion(), X = V(1, 0, 0), Z = V(0, 0, 1), n = V(), p = V();
const FLUG1 = {g: 6.4, v: 4.35, dreh: 2 * PI * 1.62, vx: 0.0, vy: -0.10};      // die erste Münze fliegt wie beim Münzwurf durch das Bild
const huepf = (i, t) => {let h = 0; T.muenzenHuepfen.forEach((tj, j) => {const st = T.muenzenHuepfenKraft[j]; for (let m = 1; m <= i; m++) {const d = 0.085 + 0.055 * ((m * 7 + j * 3) % 5) / 4, s = t - tj - 0.004 * m; if (s > 0 && s < d) h += st * 0.012 * (0.5 + 0.5 * ((m * 5 + j) % 4) / 3) * 4 * (s / d) * (1 - s / d);}}); return h;};      // bei jedem Stoß hebt jede Münze ein wenig von der unteren ab, Abstände werden nie negativ
function zehnerlage(i, t) { // → Mitte der Unterseite p, Drehung qa; false = noch nicht da
  const L = LAGE[i], s = t - KL(i); if (s < (i ? -0.36 : -1.5)) return false; const boden = i * H + huepf(i, t); let kipp, az = L.az, dreh = L.dreh, hoch = 0, ox = 0, oy = 0;
  if (s < 0) {const a = -s; if (i) {hoch = L.v * a - 4.9 * a * a; kipp = L.kipp + a * 0.7; dreh -= L.um * a; ox = 0.10 * a * Math.cos(L.az); oy = 0.10 * a * Math.sin(L.az);} else {hoch = FLUG1.v * a - FLUG1.g / 2 * a * a; kipp = L.kipp + FLUG1.dreh * a; ox = FLUG1.vx * a; oy = FLUG1.vy * a;}}
  else {const u = cl(1 - s / L.ruhe); kipp = L.kipp * Math.pow(u, 0.8) * (0.45 + 0.55 * Math.exp(-s / 0.11)); az += L.um * (s * 1.6 + 1.1 * L.ruhe * (1 - Math.pow(u, 0.6))) * 1.5; dreh += L.um * 0.10 * (1 - Math.exp(-s / 0.12)) * L.ruhe * 4;}      // taumelt auf der Kante aus: Neigung fällt, Umlauf wird schneller
  qa.setFromAxisAngle(Z, az).multiply(qb.setFromAxisAngle(X, kipp)).multiply(qb.setFromAxisAngle(Z, dreh - az)); n.copy(Z).applyQuaternion(qa); const kante = R * Math.abs(Math.sin(kipp)) + H / 2 * Math.abs(Math.cos(kipp)); // Höhe der Mitte über der tiefsten Kante
  p.set(STAPEL[0] + L.dx + ox, STAPEL[1] + L.dy + oy, boden + kante + hoch); return true;}
export const muenze1 = t => {zehnerlage(0, t); return p.clone();};
export function haufenSetzen(t, {frei = true} = {}) {
  for (let i = 0; i < 10; i++) if (zehnerlage(i, t)) {p.addScaledVector(n, -H / 2); zehn.setze(i, p, qa);} else zehn.weg(i); zehn.fertig(); if (!berg) return;
  const x = (t - T0) * BPS; berg.gruppe.visible = frei && x > 0.5; if (!berg.gruppe.visible) return; const a = Math.min(NB - 2, Math.floor(x)), u = cl(x - a), v = 1 - u, A = BM.array, S = MASS; let o1 = a * N * 6, o2 = o1 + N * 6, k = 0;
  for (let i = 0; i < N; i++, o1 += 6, o2 += 6, k += 16) {let x1 = P[o1 + 3] / 32000, y1 = P[o1 + 4] / 32000, z1 = P[o1 + 5] / 32000, w1 = Math.sqrt(Math.max(0, 1 - x1 * x1 - y1 * y1 - z1 * z1)), x2 = P[o2 + 3] / 32000, y2 = P[o2 + 4] / 32000, z2 = P[o2 + 5] / 32000, w2 = Math.sqrt(Math.max(0, 1 - x2 * x2 - y2 * y2 - z2 * z2)); const q = x1 * x2 + y1 * y2 + z1 * z2 + w1 * w2 < 0 ? -u : u;
    let qx = x1 * v + x2 * q, qy = y1 * v + y2 * q, qz = z1 * v + z2 * q, qw = w1 * v + w2 * q; const l = 1 / Math.hypot(qx, qy, qz, qw); qx *= l; qy *= l; qz *= l; qw *= l; const nx = 2 * (qx * qz + qy * qw), ny = 2 * (qy * qz - qx * qw), nz = 1 - 2 * (qx * qx + qy * qy);
    A[k] = S * (1 - 2 * (qy * qy + qz * qz)); A[k + 1] = S * 2 * (qx * qy + qz * qw); A[k + 2] = S * 2 * (qx * qz - qy * qw); A[k + 3] = 0; A[k + 4] = S * 2 * (qx * qy - qz * qw); A[k + 5] = S * (1 - 2 * (qx * qx + qz * qz)); A[k + 6] = S * 2 * (qy * qz + qx * qw); A[k + 7] = 0; A[k + 8] = S * nx; A[k + 9] = S * ny; A[k + 10] = S * nz; A[k + 11] = 0;
    A[k + 12] = (P[o1] * v + P[o2] * u) / E - nx * H / 2; A[k + 13] = (P[o1 + 1] * v + P[o2 + 1] * u) / E - ny * H / 2; A[k + 14] = (P[o1 + 2] * v + P[o2 + 2] * u) / E - nz * H / 2; A[k + 15] = 1;} BM.needsUpdate = true;}
