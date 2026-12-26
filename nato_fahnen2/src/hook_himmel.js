// Einstieg über den Wolken (T.schnittHimmel bis T.wischJet) und der deutsche Jet als Wischer zurück zum Platz. Gehört zu Teil A, wird nur über hook.js benutzt.
// Vier Jets fliegen in der Raute nach +x, die Kamera dahinter. Auf „austritt“ zieht der deutsche nach oben rechts heraus, zeigt die Oberseite mit Schwarz-Rot-Gold, kommt auf die Kamera zu und füllt das Bild. Hinter ihm steht der deutsche Mast.
import {THREE, V, mi, weich, cl, ss, kurve, zeige} from './kern.js'; import {lage, glatt, achsen} from './kamera.js'; import {fluglage, versetzt, blitztakt} from './jet.js'; import {meer, bank} from './wolken.js';
import {T} from './zeit_a.js';
const S1 = T.schnittHimmel, S2 = T.wischJet, [A0] = T.jetBrichtAus, VH = 118, ZH = 205, GR = Math.PI / 180;
const ref = t => V(VH * (t - S1), -640, ZH), k3 = (P, b = 0.12) => {const K = [1, 2, 3].map(i => glatt(kurve(P.map(p => [p[0], p[i]])), b)); return t => [K[0](t), K[1](t), K[2](t)];}, k1 = (P, b = 0.12) => glatt(kurve(P), b);
const welt = (t, [r, b, h]) => ref(t).add(V(-b, -r, h));      // r rechts, b dahinter, h darüber (vom Führungsjet aus)
// Kamera: aus der Wolke heraus hinter die Raute, schräg von oben, dann zurückfallen, damit der Ausbrechende Platz hat
const KO = k3([[0.9, -13, 58, 9], [1.35, -9, 52, 13], [1.85, 1, 50, 15.5], [2.25, 5, 58, 15.5], [2.75, 5, 84, 15], [3.3, 5, 92, 14.5]]), GI = k1([[0.9, 4], [1.35, 3.5], [1.85, 0.5], [2.25, 0.5], [2.70, 2.6], [3.3, 2.6]]), PI_ = k1([[0.9, -8], [1.35, -14.5], [1.85, -15.5], [2.25, -12], [2.75, -2.8], [3.3, -2]]), BR = k1([[0.9, 1150], [1.5, 1300], [2.1, 1420], [2.75, 1600], [2.90, 1420], [3.10, 1080], [3.4, 1000]], 0.08), RO = k1([[0.9, -10], [1.6, -3], [2.2, 3], [2.8, -3], [3.2, -8]]);
export const himmelKam = t => {const pos = welt(t, KO(t)), D = mi(KO(t)[1] - 8, dePos(t)[2], weich(A0, A0 + 0.45, t)); return {pos, gier: -90 - GI(t), pit: PI_(t), roll: RO(t), br: BR(t), D, un: 2.4, hell: mi(1.22, 1.0, weich(S1, S1 + 0.30, t)), nebel: 0.00085, weit: mi(26, 17, weich(2.2, 2.6, t)), c: welt(t, [0, 10, 0]).lerp(pos.clone().add(achsen(-90 - GI(t), PI_(t)).f.multiplyScalar(D)), weich(2.2, 2.6, t)), az: 126 + 150 * ss(2.96, 3.09, t), el: 19, spiegel: false};};
// der deutsche Jet im Kamerabild: [Bildspalte, Bildzeile, Entfernung] nach dem Ausbrechen
const DS = k3([[2.10, 700, 1040, 47], [2.45, 712, 960, 43], [2.62, 748, 850, 36], [2.78, 730, 806, 27.5], [2.92, 650, 830, 18], [3.02, 575, 880, 9.8], [3.09, 545, 930, 5.0], [3.13, 560, 700, 4.6]], 0.05), dePos = t => DS(t);
const qAus = (f, u) => {f = f.clone().normalize(); u = u.clone().addScaledVector(f, -u.dot(f)).normalize(); const y = f.clone().negate(), x = y.clone().cross(u).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, x.clone().cross(y)));};
const inKam = (K, x, y, z) => K.r.clone().multiplyScalar(x).addScaledVector(K.u, y).addScaledVector(K.f, z);
const Q1 = K => qAus(inKam(K, 0.58, 0.62, 0.55), inKam(K, 0.20, 0.44, -0.86)), Q2 = K => qAus(inKam(K, 0.56, 0.82, 0.10), inKam(K, 0.06, 0.10, -1));      // Oberseite zur Kamera, Nase nach oben rechts
const RAUS = k3([[3.0, 0, 0, 4.6], [3.10, 0, 0.0, 4.6], [3.16, 2.4, 3.4, 5.3], [3.24, 7.6, 10.8, 8], [3.40, 21, 30, 20]], 0.02);
const deRaute = (t, form) => versetzt(fluglage(ref, t), form, t, 0.14, 2);
export function deLage(t, form, hookKam) {
  const L = lage(hookKam(t)), K = achsen(L.gier, L.pit, L.roll), S = achsen(L.gier, L.pit, L.roll);
  const ort = ([px, py, D]) => L.pos.clone().addScaledVector(K.f, D).addScaledVector(K.r, (px - 540) / L.br * D).addScaledVector(K.u, (960 - py) / L.br * D);
  if (t < S2) {const v = deRaute(t, form), u = ss(A0, A0 + 0.46, t), p = v.p.clone().lerp(ort(DS(t)), u), q = v.q.clone().slerp(qAus(V(0.94, -0.10, 0.34), V(-0.2, -0.75, 0.66)), 0.8 * ss(A0 - 0.02, A0 + 0.30, t)).slerp(Q1(K), ss(A0 + 0.10, A0 + 0.56, t)).slerp(Q2(K), ss(2.74, 3.06, t)); return {p, q};}
  const x = t - S2, [a, b, c] = RAUS(t), p0 = ort(DS(S2)); return {p: p0.add(inKam(K, a, b, c - 4.6)), q: Q2(K)};}
export function himmelZeigen(t, JETS) {
  meer(1); for (const j of JETS) zeige(j); if (t < 1.75) bank(0, welt(S1, KO(S1)), [24, 46, 26], 1);}
export function himmelSetzen(tt, JETS, DE_NR, FORM, hookKam) {
  JETS.forEach((j, i) => {const de = i === DE_NR, l = de ? deLage(tt, FORM[i], hookKam) : versetzt(fluglage(ref, tt), FORM[i], tt, 0.14, i), raus = de ? weich(A0 - 0.04, A0 + 0.2, tt) : 0;
    j.stelle(l).licht(1, blitztakt(tt, i), 0).brenner(mi(0.34, 1, raus), tt).ruder(raus * (0.6 - 0.6 * weich(A0 + 0.2, A0 + 0.5, tt)), 0.06 + 0.8 * raus, 0).wirbel(de ? raus * (1 - weich(2.86, 2.96, tt)) : 0.22, null, tt, {laenge: de ? cl(60 * (tt - A0), 3, 16) : 14, wolke: de ? 0.22 : 0});});}
export function wischSetzen(tt, J, form, hookKam) {const l = deLage(tt, form, hookKam); J.stelle(l).licht(1, 0, 0).brenner(0.8, tt).ruder(0, 0.5, 0); J.faden.visible = false; return J;}
