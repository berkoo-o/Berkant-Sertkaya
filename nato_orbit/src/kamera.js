// Kamera und Kurven: glatte, umlaufende Kurven (monoton, ohne Überschwingen) durch die Stützpunkte aus zeit.js; die Fahrt hat damit auch an der Naht keine Ecke
import * as THREE from 'three'; import {R, RAD, ort, V, H, W} from './mathe.js'; import {L, FAHRT, SONNENWEG} from './zeit.js';
export function kurve(P) { // P = [[t, v], …] umlaufend mit Dauer L
  const n = P.length, t = i => P[(i % n + n) % n][0] + Math.floor(i / n) * L, v = i => P[(i % n + n) % n][1], d = i => (v(i + 1) - v(i)) / (t(i + 1) - t(i));
  const m = P.map((_, i) => {const a = d(i - 1), b = d(i), h0 = t(i) - t(i - 1), h1 = t(i + 1) - t(i); return a * b <= 0 ? 0 : (h0 + h1) * 3 / ((2 * h1 + h0) / a + (h1 + 2 * h0) / b);}), M = i => m[(i % n + n) % n];
  return x => {let i = n - 1; while (i >= 0 && P[i][0] > x) i--; const a = t(i), h = t(i + 1) - a, q = (x - a) / h, q2 = q * q, q3 = q2 * q; return v(i) * (2 * q3 - 3 * q2 + 1) + h * M(i) * (q3 - 2 * q2 + q) + v(i + 1) * (3 * q2 - 2 * q3) + h * M(i + 1) * (q3 - q2);};}
const K = [1, 2, 3, 4, 5, 6, 7, 8].map(j => kurve(FAHRT.map(f => [f[0], j === 4 ? Math.log(f[4]) : f[j] ?? 0]))), SO = [1, 2].map(j => kurve(SONNENWEG.map(f => [f[0], f[j]])));
export const sonneBei = t => ort(SO[0](t), SO[1](t));
export const cam = new THREE.PerspectiveCamera(60, W / H, .05, 80);
export function stelle(t, c = cam) {
  const q = K.map(f => f(t)); let i = FAHRT.length - 1; while (i > 0 && FAHRT[i][0] > t) i--; const a = FAHRT[i], b = FAHRT[(i + 1) % FAHRT.length], ha = a[4], hb = b[4]; // Große Höhenwechsel: das Ziel wandert im Bild gleichmäßig von seiner alten an seine neue Stelle, während sich die Höhe ändert (ruhiger Zug statt Wischer am tiefen Ende)
  if (Math.max(ha, hb) / Math.min(ha, hb) > 3) {const [t_, h_] = ha < hb ? [a, b] : [b, a], p = Math.min(1, Math.max(0, (q[3] - Math.log(t_[4])) / Math.log(h_[4] / t_[4]))), w = p * Math.exp(q[3]) / h_[4]; q[0] = t_[1] + (h_[1] - t_[1]) * w; q[1] = t_[2] + (h_[2] - t_[2]) * w;} return setze(c, ...q);}
export function setze(c, la, lo, y, lh, kurs, fov, hy, zh = 0) {
  const h = Math.exp(lh), de = R + h, tf = Math.tan(fov * RAD / 2), oben = Math.atan((960 - hy) / 960 * tf), unten = Math.atan((y - 960) / 960 * tf), rand = Math.asin(R / de), ab = rand - oben, eta = ab - unten, ga = Math.asin(Math.min(1, de / (R + zh) * Math.sin(eta))) - eta;
  const z = ort(la, lo), ost = V(-Math.sin(lo * RAD), Math.cos(lo * RAD), 0), nord = V().crossVectors(z, ost), f = nord.multiplyScalar(Math.cos(kurs * RAD)).addScaledVector(ost, Math.sin(kurs * RAD)), p = z.clone().multiplyScalar(Math.cos(ga)).addScaledVector(f, -Math.sin(ga)), fp = f.clone().multiplyScalar(Math.cos(ga)).addScaledVector(z, Math.sin(ga));
  c.position.copy(p).multiplyScalar(de); c.fov = fov; c.near = Math.max(.02, h * .1); c.far = 60; c.updateProjectionMatrix(); c.up.copy(p).multiplyScalar(Math.sin(ab)).addScaledVector(fp, Math.cos(ab)); c.lookAt(c.position.clone().addScaledVector(p, -Math.cos(ab)).addScaledVector(fp, Math.sin(ab))); c.updateMatrixWorld(); c.hoehe = h; c.fokus = c.position.distanceTo(ort(la, lo, R + .06)); c.blende = .0024 * Math.min(1, Math.max(0, 1.6 - h * .5)) * Math.min(1, .25 + h * .75); return c;}
const pc = new THREE.PerspectiveCamera(60, W / H, .05, 80);
export const vomBild = (t, x, y, tief) => {stelle(t, pc); const d = V(x / 540 - 1, 1 - y / 960, .5).unproject(pc).sub(pc.position), v = V(0, 0, -1).applyQuaternion(pc.quaternion); return pc.position.clone().addScaledVector(d, tief / d.dot(v));}; // Punkt, der zur Zeit t bei (x, y) im Bild liegt, Abstand „tief“ längs der Blickachse
export const zumBild = (p, t) => {stelle(t, pc); const q = p.clone().project(pc); return [(q.x + 1) * 540, (1 - q.y) * 960];};
