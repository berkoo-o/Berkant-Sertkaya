// Rettungswagen: Spielzeugauto aus Klötzen und seine Fahrt von der Rettungswache zur Notaufnahme. Läuft in Node und im Browser (kein DOM).
//   const o = B.haus(bauen(), [0, 0, 0], {beweglich: true}); pose(o, t);      Lage zur Videozeit t in Stadtkoordinaten (setzt alle fünf Körper und ruft o.auf())
//   ort(t) → {x, y, z, az, v, s}      Wagenmitte am Boden, az = Fahrtrichtung in Bogenmaß (0 = +x, π/2 = +y), v = Tempo in m/s (rückwärts negativ), s = Weg in m
//   weg(s) → {x, y, az, k}      Wagenmitte nach s Metern Fahrt (k = Krümmung), LAENGE = ganze Strecke, ANKUNFT = Ende der Fahrt, RUECK = [Beginn, Ende] des Rückwärtslaufs
// Eigene Koordinaten des Wagens: x nach vorn, y nach links, Boden z = 0, Mitte = (0, 0). Gelenkt wird um die Hinterachse wie bei einem echten Auto, darum rutscht das Heck in Kurven nicht.
import * as THREE from 'three'; import {Haus} from './haus.js'; import {TUERKIS} from './plan.js'; import {RTW_LOS, B, zur, cl, ss} from './zeit.js';
export const RL = 5.8, RB = 2.3, RAD = 0.46, ACHSE = [1.88, -1.7], SPUR = 0.99;      // Länge, Breite, Radhalbmesser, Achsen vorn und hinten, halbe Spurweite
export function bauen() {
  const h = new Haus('rtw'), W = '#fbf8f1', GE = '#f0bf3c', AN = '#3c444d', GL = '#4e6a7c', BL = '#2f7df6', PI = Math.PI; h.frei = () => Infinity;
  // Karosserie: Koffer, Fahrerhaus, Motorhaube (alles ein Körper)
  const k = h.verbund([['box', [3.75, 2.22, 1.92], [-1.0, 0, 0.55], {rund: 0.1}], ['box', [1.0, 2.1, 1.7], [1.3, 0, 0.55], {rund: 0.08}], ['box', [1.16, 2.1, 0.8], [2.3, 0, 0.55], {rund: 0.12}], ['box', [5.3, 1.9, 0.3], [0, 0, 0.36], {farbe: AN}]], {farbe: W, glut: 0.05});
  const de = (f, s, p, o = {}) => h.deko(k, f, s, p, {farbe: W, glut: 0.05, ...o}), li = [-1, 1];
  // Frontscheibe schräg zwischen zwei weißen Holmen, Seitenfenster, Motorhaube
  de('keil', [2.02, 0.66, 0.9], [2.1, 0, 1.33], {dreh: [0, 0, PI / 2], farbe: W}); const sw = Math.atan2(0.9, 0.66); de('box', [1.02, 1.78, 0.05], [2.13, 0, 1.77], {farbe: GL, mat: 'glas', dreh: [0, sw, 0], rund: 0.02});
  for (const s of li) {de('box', [0.74, 0.06, 0.6], [1.34, s * 1.045, 1.47], {farbe: GL, mat: 'glas', rund: 0.02}); de('box', [0.12, 0.3, 0.32], [1.78, s * 1.2, 1.42], {farbe: AN, rund: 0.05}); de('box', [0.03, 0.03, 0.8], [0.87, s * 1.05, 0.68], {farbe: '#cfc8ba'}); de('box', [0.2, 0.05, 0.05], [1.08, s * 1.06, 1.24], {farbe: AN});}
  // Stoßfänger, Kühlergrill, Scheinwerfer
  de('box', [0.26, 2.16, 0.32], [2.8, 0, 0.38], {farbe: AN, rund: 0.08}); de('box', [0.08, 1.0, 0.26], [2.87, 0, 0.82], {farbe: AN, rund: 0.03}); for (const s of li) {de('box', [0.09, 0.42, 0.26], [2.865, s * 0.8, 0.84], {farbe: '#fff3d2', mat: 'licht', glut: 0.9, rund: 0.04}); de('box', [0.08, 0.2, 0.1], [2.93, s * 0.84, 0.5], {farbe: GE, mat: 'licht', glut: 0.5, rund: 0.03});}
  // Streifen: gelb unten, türkis darüber, einmal um den ganzen Wagen
  for (const s of li) {de('box', [3.62, 0.05, 0.4], [-1.0, s * 1.115, 0.76], {farbe: GE, rund: 0.015}); de('box', [3.62, 0.05, 0.13], [-1.0, s * 1.115, 1.2], {farbe: TUERKIS, rund: 0.015}); de('box', [1.94, 0.05, 0.4], [1.84, s * 1.055, 0.76], {farbe: GE, rund: 0.015}); de('box', [1.94, 0.05, 0.13], [1.84, s * 1.055, 1.2], {farbe: TUERKIS, rund: 0.015});}
  de('box', [0.05, 2.08, 0.4], [-2.88, 0, 0.76], {farbe: GE, rund: 0.015}); de('box', [0.05, 2.08, 0.13], [-2.88, 0, 1.2], {farbe: TUERKIS, rund: 0.015}); de('box', [0.05, 1.9, 0.12], [2.865, 0, 1.16], {farbe: TUERKIS, rund: 0.015});
  // Schrift: beide Seiten, Heck, Motorhaube, Dach
  const TX = {farbe: TUERKIS, gross: 0.86}, g = {glut: 0.1}; for (const s of li) {const d = [0, 0, s > 0 ? PI : 0]; h.schild(k, {text: 'RETTUNGSDIENST', ...TX, sperr: 0.02}, [3.3, 0.5], [-0.98, s * 1.125, 1.86], {...g, dreh: d}); h.schild(k, {text: '112', farbe: '#2f3a44', gross: 0.86}, [0.62, 0.34], [1.32, s * 1.095, 0.96], {...g, dreh: d});}
  h.schild(k, {text: '112', ...TX}, [1.5, 0.72], [-2.89, 0, 1.92], {...g, dreh: [0, 0, -PI / 2]}); h.schild(k, {text: '112', ...TX}, [1.7, 0.95], [-1.55, 0, 2.485], {...g, dreh: [-PI / 2, PI / 2, 0]});
  // Hecktüren: Fuge, Griffe, Leuchten (gelb, weil Rot nur Steuergeld bedeutet)
  de('box', [0.04, 0.04, 1.75], [-2.885, 0, 0.62], {farbe: '#cfc8ba'}); for (const s of li) {de('box', [0.07, 0.06, 0.34], [-2.92, s * 0.16, 1.36], {farbe: AN, rund: 0.02}); de('box', [0.08, 0.2, 0.36], [-2.88, s * 0.94, 1.5], {farbe: GE, mat: 'licht', glut: 0.5, rund: 0.03});} de('box', [0.24, 2.1, 0.24], [-2.82, 0, 0.36], {farbe: AN, rund: 0.06});
  // Radkästen (vorn und hinten) als dunkle Halbbögen
  for (const x of ACHSE) for (const s of li) de('halb', [0.36, 1.2, 0.6], [x, s * (x > 0 ? 0.92 : 0.98), 0.45], {farbe: '#262c33', mat: 'matt', dreh: [0, 0, PI / 2], rund: 0.02, glut: 0});
  // Blaulicht: Balken auf dem Fahrerhaus, zwei Leuchten hinten; Dachluke
  de('box', [0.52, 1.75, 0.1], [0.5, 0, 2.45], {farbe: AN, rund: 0.03}); for (const s of li) {de('box', [0.44, 0.62, 0.25], [0.5, s * 0.52, 2.55], {farbe: BL, mat: 'licht', glut: 1.5, rund: 0.09}); de('zyl', [0.3, 0.3, 0.08], [-2.55, s * 0.82, 2.45], {farbe: AN}); de('zyl', [0.25, 0.25, 0.24], [-2.55, s * 0.82, 2.53], {farbe: BL, mat: 'licht', glut: 1.5, rund: 0.06});} de('box', [0.36, 0.3, 0.18], [0.5, 0, 2.55], {farbe: W, rund: 0.05});
  de('box', [0.62, 0.8, 0.09], [-0.42, 0, 2.45], {farbe: '#dfe5e6', rund: 0.03});
  // Räder: vier eigene Körper, helle Felge mit fünf Löchern, damit man das Rollen sieht. Reihenfolge: vorn rechts, vorn links, hinten rechts, hinten links
  for (const x of ACHSE) for (const s of li) {const d = [PI / 2, 0, 0], y = s * SPUR, r = h.stein('zyl', [2 * RAD, 2 * RAD, 0.34], [x, y, RAD - 0.17], {farbe: '#2b3138', mat: 'matt', dreh: d, rund: 0.07}), an = (D, t, dx, dz, tief, o) => h.deko(r, 'zyl', [D, D, t], [x + dx, y + s * tief, RAD + dz - t / 2], {dreh: d, rund: 0.015, ...o});
    an(0.6, 0.06, 0, 0, 0.155, {farbe: '#f3f0e8', glut: 0.05}); for (let i = 0; i < 5; i++) {const a = i / 5 * 2 * PI; an(0.13, 0.06, Math.cos(a) * 0.185, Math.sin(a) * 0.185, 0.17, {farbe: AN});} an(0.17, 0.08, 0, 0, 0.175, {farbe: GE});}
  return h;}

// ---------- Weg der Hinterachse: gerade Stücke und Kurven mit weich ein- und auslaufender Lenkung ----------
const G = Math.PI / 180, DS = 0.02, HA = -ACHSE[1];      // HA = Abstand Hinterachse – Wagenmitte
// Kurve: Drehwinkel w über die Länge l; Lenkeinschlag steigt und fällt über den Anteil e weich an
const kurve = (w, l, e = 0.36) => {const n = Math.max(2, Math.round(l / DS)), K = []; let sum = 0; for (let i = 0; i < n; i++) {const u = (i + 0.5) / n, f = ss(0, e, u) * (1 - ss(1 - e, 1, u)); K.push(f); sum += f;} return K.map(f => f / sum * w / DS);}, gerade = l => Array(Math.max(0, Math.round(l / DS))).fill(0);
const START = [9.45, 29.65, -90 * G], ZIEL = [6.3, 60.5, 180 * G];      // Wagenmitte und Blickrichtung
const legen = K => {const x0 = START[0] - HA * Math.cos(START[2]), y0 = START[1] - HA * Math.sin(START[2]), P = [[x0, y0, START[2], 0]]; let [x, y, a] = P[0]; for (const k of K) {const m = a + k * DS / 2; x += Math.cos(m) * DS; y += Math.sin(m) * DS; a += k * DS; P.push([x, y, a, k]);} return P;};
// In einem Bogen auf die Straße und in die Querstraße, dort nach rechts auf die eigene Spur, links über die Kreuzung und schräg in die Zufahrt. Zwei gerade Stücke folgen aus dem Ziel.
const F = {a: 2.8, u: 16.3, eu: 0.16, q: 6, lq: 5, gq: 5, w: 39.5, r3: 7.4, r4: 5.8, e: 0.3}, stuecke = (g2, g3) => [...gerade(F.a), ...kurve(180 * G, F.u, F.eu), ...gerade(0.4), ...kurve(-F.q * G, F.lq, 0.5), ...gerade(F.gq), ...kurve(F.q * G, F.lq, 0.5), ...gerade(g2), ...kurve(F.w * G, F.r3, F.e), ...gerade(g3), ...kurve((90 - F.w) * G, F.r4, F.e), ...gerade(0.3)];
const WEG = (() => {const zx = ZIEL[0] - HA * Math.cos(ZIEL[2]), zy = ZIEL[1] - HA * Math.sin(ZIEL[2]), e = legen(stuecke(0, 0)).at(-1), a = (90 + F.w) * G, g3 = (zx - e[0]) / Math.cos(a), g2 = zy - e[1] - g3 * Math.sin(a), P = legen(stuecke(g2, g3)), n = P.length - 1, [ex, ey] = P[n];
  if (g2 < 0 || g3 < 0) throw new Error(`RTW: Weg passt nicht ${g2} ${g3}`); return P.map(([x, y, a, k], i) => [x + (zx - ex) * i / n, y + (zy - ey) * i / n, a, k]);})();      // Rundungsrest (unter 2 cm) gleichmäßig verteilt
export const LAENGE = (WEG.length - 1) * DS;
const hinten = s => {const f = cl(s, 0, LAENGE - 1e-6) / DS, i = Math.floor(f), u = f - i, p = WEG[i], q = WEG[i + 1]; return [0, 1, 2, 3].map(j => p[j] + (q[j] - p[j]) * u);};
export function weg(s) {const [x, y, az, k] = hinten(s); return {x: x + HA * Math.cos(az), y: y + HA * Math.sin(az), az, k};}

// ---------- Tempo: weich anfahren, vor Kurven langsamer, sanft bremsen; die Höchstgeschwindigkeit wird so gewählt, dass die Ankunft auf die Sekunde stimmt ----------
export const ANKUNFT = B('klinik') + 0.2, RUECK = zur(2); const DAUER = ANKUNFT - RTW_LOS, DT = 1 / 200, NT = Math.round(DAUER / DT);
const TAB = (() => {const n = WEG.length, fahre = vmax => {const v = WEG.map(p => Math.min(vmax, Math.sqrt(7.8 / Math.max(1e-3, Math.abs(p[3])))));      // Querbeschleunigung höchstens 7,8 m/s²
    v[0] = v[n - 1] = 0.12; for (let i = 1; i < n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] ** 2 + 2 * 4.0 * DS)); for (let i = n - 2; i >= 0; i--) v[i] = Math.min(v[i], Math.sqrt(v[i + 1] ** 2 + 2 * 3.6 * DS)); let t = 0; const T = [0]; for (let i = 1; i < n; i++) {t += 2 * DS / (v[i] + v[i - 1]); T.push(t);} return T;};
  const R = 0.36, soll = DAUER - 2 * R; let lo = 3, hi = 30; for (let i = 0; i < 40; i++) {const m = (lo + hi) / 2; if (fahre(m).at(-1) > soll) lo = m; else hi = m;} const T = fahre(hi), roh = t => {if (t <= 0) return 0; if (t >= T[n - 1]) return LAENGE; let a = 0, b = n - 1; while (b - a > 1) {const m = (a + b) >> 1; if (T[m] <= t) a = m; else b = m;} return (a + (t - T[a]) / (T[b] - T[a])) * DS;};
  const st = T[n - 1] / soll, g = 40, S = []; let w = 0; for (let j = -g; j <= g; j++) w += 1 + Math.cos(Math.PI * j / (g + 1)); for (let i = 0; i <= NT; i++) {let q = 0; for (let j = -g; j <= g; j++) q += roh((i * DT - R + j / g * R) * st) * (1 + Math.cos(Math.PI * j / (g + 1))); S.push(q / w);} return S;})();      // über ±0,36 s geglättet, damit nichts ruckt
const tab = (T, t) => {const f = cl(t / DT, 0, T.length - 1.0001), i = Math.floor(f); return T[i] + (T[i + 1] - T[i]) * (f - i);}, tempo = t => t <= 0 || t >= DAUER ? 0 : (tab(TAB, t + 0.02) - tab(TAB, t - 0.02)) / 0.04;
// Nicken und Neigen: gedämpfte Feder, angeregt von Beschleunigung und Kurve, einmal vorab gerechnet (jedes Bild bleibt von der Reihenfolge unabhängig)
const [NICK, ROLL] = (() => {const A = [], C = [], w = 2 * Math.PI * 1.5, z = 0.42; let p = 0, vp = 0, r = 0, vr = 0; for (let i = 0; i < NT + 600; i++) {const t = i * DT, v = tempo(t), a = (tempo(t + 0.03) - tempo(t - 0.03)) / 0.06, q = v * v * hinten(tab(TAB, t))[3]; vp += (w * w * (-a * 0.0075 - p) - 2 * z * w * vp) * DT; p += vp * DT; vr += (w * w * (q * 0.0062 - r) - 2 * z * w * vr) * DT; r += vr * DT; A.push(p); C.push(r);} return [A, C];})();
const boden = (x, y) => {const k = (a, b, u) => ss(a - 0.2, a + 0.2, u) * (1 - ss(b - 0.2, b + 0.2, u)), f = Math.max(...[0, 1, 2].map(n => k(32 * n - 12.5, 32 * n - 6, y)), k(14.7, 21.3, x)); return -0.06 * f + 0.03 * (1 - f) * ss(57.8, 58.2, y) * k(3, 13.1, x);};      // Fahrbahn −0,06, Gehweg 0, Zufahrt am Krankenhaus 0,03
const lage = t => {if (t >= RUECK[0]) return {s: LAENGE * (1 - ss(RUECK[0], RUECK[1], t)), v: 0, nick: 0, roll: 0, zurueck: true}; const u = t - RTW_LOS; return u <= 0 ? {s: 0, v: 0, nick: 0, roll: 0} : {s: tab(TAB, u), v: tempo(u), nick: tab(NICK, u), roll: tab(ROLL, u)};};
export function ort(t) {const {s, v} = lage(t), {x, y, az} = weg(s); return {x, y, z: boden(x, y), az, v, s};}
const X = new THREE.Vector3(1, 0, 0), Y = new THREE.Vector3(0, 1, 0), ZA = new THREE.Vector3(0, 0, 1), qa = (v, w) => new THREE.Quaternion().setFromAxisAngle(v, w);
export function pose(o, t) {
  const {s, nick, roll} = lage(t), {x, y, az, k} = weg(s), M = new THREE.Vector3(x, y, 0), D = qa(ZA, az), K = o.h.K, rz = K.slice(1).map(r => {const p = new THREE.Vector3(r.p[0], r.p[1], 0).applyQuaternion(D).add(M); p.z = boden(p.x, p.y); return p;});      // Aufstandspunkte der vier Räder folgen dem Bordstein
  const [vr, vl, hr, hl] = rz.map(p => p.z), hoch = (vr + vl + hr + hl) / 4, n = nick - ((vr + vl) - (hr + hl)) / 2 / (ACHSE[0] - ACHSE[1]), r = roll + ((vl + hl) - (vr + hr)) / 2 / (2 * SPUR), Q = D.clone().multiply(qa(Y, n)).multiply(qa(X, r)), dreh = new THREE.Vector3(0, 0, RAD), p0 = new THREE.Vector3(...K[0].p).sub(dreh).applyQuaternion(Q).add(dreh).add(M); p0.z += hoch; o.setze(0, p0.toArray(), Q);
  rz.forEach((p, i) => {const vorn = i < 2, kr = k, yw = (i % 2 ? 1 : -1) * SPUR, lenk = vorn ? Math.atan2((ACHSE[0] - ACHSE[1]) * kr, 1 - kr * yw) : 0; o.setze(i + 1, [p.x, p.y, p.z + RAD], D.clone().multiply(qa(ZA, lenk)).multiply(qa(Y, s / RAD)).multiply(new THREE.Quaternion(...K[i + 1].q)));});      // Vorderräder lenken (innen stärker), alle rollen
  o.auf();}
