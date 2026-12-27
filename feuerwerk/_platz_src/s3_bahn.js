// Bahn des Bodenkreisels (Station 3), reine Funktion der Zeit und ohne three-Bühne, damit man sie auch in node prüfen kann. Eigene Achsen der Schachtel: a nach rechts, b von der Kamera weg.
import {ORTE, V, GR, PI, kurve, cl, sm} from './orte.js'; import {B, im} from './zeit.js';
const [CX, CY] = ORTE.nem.p, AZ = ORTE.nem.az * GR, RX = Math.cos(AZ), RY = -Math.sin(AZ), FX = Math.sin(AZ), FY = Math.cos(AZ);
export const welt = (a, b) => [CX + a * RX + b * FX, CY + a * RY + b * FY], lokal = (x, y) => [(x - CX) * RX + (y - CY) * RY, (x - CX) * FX + (y - CY) * FY];
const A = B('nem'), N = im('nem', 'N-E-M'), K = B('komm'); export const T_AN = A - .66, T_LOS = A - .56, T_SPRUNG = im('komm', 'schreib'), FLUG = .84, T_LAND = T_SPRUNG + FLUG, T_AUS = T_LAND + .72;
// gegen den Uhrzeigersinn: 90° = hinter der Schachtel, 180° = links, 270° = vorn (auf uns zu), 360° = rechts
const W = kurve([[T_LOS, 18], [A - .36, 48], [A - .19, 100], [A - .03, 185], [A + .12, 272], [A + .27, 358], [A + .46, 450], [N, 810], [N + .62, 1170], [N + 1.24, 1530], [K + .06, 1628], [K + .30, 1716], [K + .55, 1806], [K + .80, 1890], [K + 1.06, 1970], [T_SPRUNG, 2029], [T_SPRUNG + .2, 2062]]);
const E = kurve([[T_LOS, .42, .33, 0, .02], [A + .12, .42, .33, 0, .02], [A + .46, .37, .22, 0, .42], [N, .34, .17, 0, .50], [N + 1.24, .34, .17, 0, .50], [K + .06, .50, .40, -.02, .16], [K + .30, .60, .66, -.06, -.12], [K + .80, .68, .74, -.05, -.10], [K + 1.06, .68, .80, .02, -.30], [T_SPRUNG, .70, .84, .06, -.56], [T_SPRUNG + .2, .70, .84, .06, -.56]]);
const kreis = t => {const w = W(t)[0] * GR, [ra, rb, ca, cb] = E(t); return [ca + ra * Math.cos(w), cb + rb * Math.sin(w)];};
// ab dem Sprung: Schwung klingt ab, nach der Landung dreht der Kreisel in einer enger werdenden Spirale aus (vorab gerechnet)
const DT = .002, BAHN = []; {const p = kreis(T_SPRUNG), q = kreis(T_SPRUNG - .01); let [x, y] = welt(...p); const [x0, y0] = welt(...q); let v = Math.hypot(x - x0, y - y0) / .01, w = Math.atan2(y - y0, x - x0); for (let i = 0; i < 1600; i++) {BAHN.push([x, y]); const t = i * DT; if (t < .14) v += (4.5 - v) * DT / .035; v *= Math.exp(-(t < FLUG ? .85 : 2.4) * DT); w += (t < .07 ? -6.0 : t < FLUG ? 1.25 : 4.2) * DT; x += Math.cos(w) * v * DT; y += Math.sin(w) * v * DT;}}
// kleine Hüpfer [ab, Dauer, Höhe]; der große Sprung hat etwas mehr Schwerkraft als in echt, sonst wäre die Landung zu spät
const HUEPF = [[A + .20, .15, .022], [N + .22, .20, .05], [N + .80, .17, .035], [K + .40, .22, .09], [K + .86, .19, .06], [T_SPRUNG, FLUG, 1.22], [T_LAND, .24, .11], [T_LAND + .24, .13, .03]];
export const hoehe = t => {for (const [a, d, h] of HUEPF) {const u = (t - a) / d; if (u > 0 && u < 1) return 4 * h * u * (1 - u);} return 0;};
export function ort(t) {let x, y; if (t <= T_LOS) [x, y] = welt(...kreis(T_LOS)); else if (t < T_SPRUNG) [x, y] = welt(...kreis(t)); else {const q = Math.min((t - T_SPRUNG) / DT, 1598), i = Math.floor(q), u = q - i; x = BAHN[i][0] + (BAHN[i + 1][0] - BAHN[i][0]) * u; y = BAHN[i][1] + (BAHN[i + 1][1] - BAHN[i][1]) * u;} return V(x, y, hoehe(t));}
export const tempo = t => ort(t + .004).sub(ort(t - .004)).multiplyScalar(1 / .008);
// Drehung (Bogenmaß) und Brennstärke
const DR = [0]; for (let i = 1; i < 4000; i++) {const t = T_AN + i * DT, r = 8.2 * sm(T_AN, T_AN + .34, t) * (1 - sm(T_AUS - .1, T_AUS + .55, t)); DR.push(DR[i - 1] + r * DT * 2 * PI);}
export const drehung = t => {const q = cl((t - T_AN) / DT, 0, 3998), i = Math.floor(q); return DR[i] + (DR[i + 1] - DR[i]) * (q - i);};
export const brand = t => sm(T_AN, T_AN + .16, t) * (1 - sm(T_AUS - .30, T_AUS, t));
export {A, N, K};
