// Station 1, Bahnen: Rakete f2 (nimmt die Kamera mit), Rakete f2a (startet in Bild 0), fünf Funken zu den Stationen. Reine Geometrie, ohne Zeichnung.
import * as THREE from 'three'; import {ORTE, V, GR, cl, sm, mix, kurve, richtung, T_START, T_PLATZ} from './orte.js'; import {L} from './zeit.js'; import {kamerafahrt} from './strecke.js';
import {ziel, an, AB, OBEN, um, ruheF2, ruheF2a, inWelt, feldmitte, fluglage, FELDMITTE, ACHSE} from './fahrt/f1.js';
export const KAM = kamerafahrt();
// ---------- f2: Mitte des Kategoriefelds. Anfangs hebt sie sich gegenüber der Kamera, dann hängt sie fest davor, zuletzt fliegt sie voraus ----------
const g = Array.from({length: 53}, (_, i) => (i - 26) * .01), gw = g.map(x => Math.exp(-.5 * (x / .085) ** 2)), gs = gw.reduce((a, b) => a + b), glatt = f => t => {const s = V(); g.forEach((x, i) => s.addScaledVector(f(t + x), gw[i] / gs)); return s;};
const weich = glatt(ziel), ruhe = feldmitte(ruheF2), fest = t => {const [d, a, h] = an(t); return KAM(t).p.addScaledVector(richtung(a, h), d);}, fest0 = fest(T_START);
const mitteRoh = t => {const u = t - T_START; if (u <= 0) return ruhe.clone(); const p = fest(Math.min(t, 5.8)); p.addScaledVector(ruhe.clone().sub(fest0), 1 - sm(0, .5, u)); {const w = sm(.10, .34, u); p.x = mix(ruhe.x, p.x, w); p.y = mix(ruhe.y, p.y, w);} p.z += .052 * sm(0, .17, u) * (1 - sm(.20, .62, u)); return t > 5.4 ? p.lerp(weich(t), sm(5.4, 5.7, t)) : p;};
// Tabelle alle 5 ms, damit Teilchen und Teilbilder schnell nachschlagen
const DT = .005, N = Math.ceil((T_PLATZ - T_START) / DT) + 2, TM = Array.from({length: N}, (_, i) => mitteRoh(T_START + i * DT)); const mitte = t => {const q = cl((t - T_START) / DT, 0, N - 2), i = Math.floor(q); return TM[i].clone().lerp(TM[i + 1], q - i);};
const richt = t => {const u = t - T_START, d = mitte(Math.min(t + .03, T_PLATZ)).sub(mitte(t - .03)); return OBEN.clone().lerp(d.lengthSq() < 1e-8 ? OBEN : d.normalize(), sm(.10, .45, u)).normalize();};
export const lageF2 = t => t <= T_START || t > 20 ? {...ruheF2, d: OBEN.clone()} : fluglage(mitte(t), richt(t), t);
export const tempoF2 = t => t <= T_START ? V() : mitte(Math.min(t + .01, T_PLATZ)).sub(mitte(Math.min(t, T_PLATZ - .01) - .01)).multiplyScalar(50);
export const PLATZT = mitte(T_PLATZ);
// ---------- f2a: u = Zeit seit dem Zünden (Bild 0), davor negativ. Steigt aus der Flasche, dreht nach Norden ab und zerlegt sich nach dem Funken auf der Schutzkappe oben rechts im Bild ----------
export const UA = t => t > L / 2 ? t - L : t, TA = 1.66; const KA = kurve([[0, 0], [.05, .004], [.12, .036], [.20, .13], [.28, .33], [.38, .74], [.52, 1.75], [.75, 4.6], [1.05, 12], [TA, 22.5]]), FA = V(-9.6, 52);
export const lageA = u => {if (u <= 0) return {...ruheF2a, d: OBEN.clone()}; const o = x => {const z = KA(x)[0], w = (cl(x, 0, TA) / TA) ** 2.9; return V(ruheF2a.p.x + FA.x * w, ruheF2a.p.y + FA.y * w, ruheF2a.p.z + z);}, d = OBEN.clone().lerp(o(u + .02).sub(o(u - .02)).normalize(), sm(.08, .4, u)).normalize(), q = new THREE.Quaternion().setFromUnitVectors(OBEN, d).multiply(ruheF2a.q); return {p: o(u), q, d};};
export const PLATZA = inWelt(lageA(TA), 0, ACHSE, .5);
// ---------- fünf Funken: [Name, Ziel, Landung]. Der erste führt die Kamera zur Batterie und landet zuletzt ----------
const Z = (p, dz = .03) => V(p[0], p[1], p[2] + dz), vor = (t, dx, dy, d) => {const k = KAM(t); return [t, ...k.p.addScaledVector(richtung(k.az + dx, k.el + dy), d).toArray()];};      // vor(): Punkt vor der Kamera, dx/dy Grad neben der Blickmitte
export const LANDUNG = {lenkrad: 9.55, karton: 9.86, nem: 10.16, vulkan: 10.46, bat: 11.30};
export const FUNKEN5 = [{n: 'bat', z: V(ORTE.bat[0][0] - .02, ORTE.bat[0][1] - .20, .06), weg: [vor(8.2, -5, 6, 27), vor(8.6, -6, 2, 21), vor(9.0, -7, 0, 17), vor(9.4, -7, 1, 14.5), vor(9.8, -6, 2, 13), vor(10.2, -5, 3, 12.5), vor(10.6, -3, 3, 12), vor(10.9, -4, 0, 10), vor(11.1, -5, -5, 8.4)]},
  {n: 'lenkrad', z: Z(ORTE.lenkrad.p, -1.0), weg: [vor(8.2, 11, 3, 30), vor(8.6, 13, -2, 29), vor(9.0, 11, -2, 36)]}, {n: 'karton', z: Z(ORTE.karton.p), weg: [vor(8.2, 18, 9, 33), vor(8.65, 20, 4, 30), vor(9.15, 14, 2, 36)]}, {n: 'nem', z: Z(ORTE.nem.p), weg: [vor(8.25, 4, 12, 31), vor(8.75, 6, 7, 29), vor(9.3, 4, 6, 34)]}, {n: 'vulkan', z: V(...ORTE.vulkan).add(V(0, 0, .03)), weg: [vor(8.2, -13, -2, 26), vor(8.6, -12, -9, 23), vor(9.1, -4, -14, 25), vor(9.7, 3, -17, 30)]}];
for (const f of FUNKEN5) {f.t = LANDUNG[f.n]; const w = kurve([[T_PLATZ, ...PLATZT.toArray()], ...f.weg, [f.t, ...f.z.toArray()]]), s = f.n.length * 1.7; f.ort = t => {const p = V(...w(t)), k = sm(8.0, 8.6, t) * (1 - sm(f.t - .7, f.t, t)); p.x += Math.sin(t * 5.1 + s) * .42 * k; p.y += Math.cos(t * 4.3 + s * 2) * .30 * k; return p;};}
