// Teil B, 22,4 bis 43,2 s: Europaplatz, Hubschrauber, Stützpunkt, Landebahn, Münzen, Panzer.
// VORLAGE: Nur die Kamera fährt den Ablauf grob ab, die Szenen baut der Szenenbauer. t läuft hier von 21,2 bis 44,4
import {V, mi, weich, cl, zeige} from './kern.js'; import {fahrt, umkreise, mische, glatt} from './kamera.js'; import {L, S, G} from './zeit.js';
import {mastlicht, EP} from './platz.js'; import {euBand, BLAU, pfuetze} from './boden.js'; import {M0, D, DI} from './muenzen.js';
import {T} from './zeit_b.js'; export {T};

const platz = fahrt([
  [21.2, {pos: [-5.5, -19.5, 1.6], ziel: [-12, -9, 3.2], br: 1150, D: 12, un: 7, weit: 20, c: [-13, -9, 0]}], [23.2, {pos: [-9.2, -18.4, 1.5], ziel: [-12.4, -9, 3.5], br: 1050, D: 10, roll: -3}], [25.0, {pos: [-15.8, -19.2, 2.2], ziel: [-12.4, -9, 3.6], br: 1150, D: 11, roll: 2}], [26.4, {pos: [-12, -21, 6], ziel: [2, 6, 8], br: 1150, D: 24, weit: 40}], [27.4, {pos: [42, 24, 22], ziel: [120, 90, 6], br: 1100, D: 70, un: 3, nebel: 0.0040, weit: 46, c: [90, 70, 0]}],
  [28.6, {pos: [104, 80, 9], ziel: [150, 120, 4], br: 1050, D: 50, roll: 6}], [30.2, {pos: [128, 97, 2.2], ziel: [150, 120, 3], br: 1000, D: 26, roll: 0, c: [145, 115, 0]}], [31.6, {pos: [140, 90, 1.6], ziel: [150, 140, 1], br: 1050, D: 24}], [34.4, {pos: [147, 128, 1.8], ziel: [156, 190, 0.8], br: 1100, D: 26}]], 0.3);
const tisch = V(M0[0], M0[1], 0.02), makro = t => umkreise(tisch, mi(0.34, 0.26, weich(34.6, 39.6, t)), mi(0.13, 0.10, weich(35, 39, t)), mi(-34, 26, cl((t - 34.6) / 5.4)), {br: 1300, D: 0.29, un: 26, weit: 0.6, c: [M0[0], M0[1], 0.02], nebel: 0.007, kappe: 2.4});
const hinaus = fahrt([[39.6, {pos: [M0[0] + 0.15, M0[1] - 0.25, 0.13], ziel: [M0[0], M0[1], 0.02], br: 1300, D: 0.30, un: 22, weit: 0.8, c: [M0[0], M0[1], 0]}], [40.6, {pos: [M0[0] + 0.9, M0[1] - 1.4, 0.5], ziel: [M0[0], M0[1], 0.1], br: 1150, D: 1.7, un: 12, weit: 4}], [42.0, {pos: [M0[0] + 3.0, M0[1] - 6.6, 2.0], ziel: [M0[0] - 0.4, M0[1] + 1, 1.0], br: 1100, D: 8, un: 6, weit: 14}], [44.4, {pos: [M0[0] + 4.0, M0[1] - 9.5, 2.4], ziel: [M0[0] + 1, M0[1], 1.0], br: 1100, D: 10, weit: 16}]], 0.3);
export const kam = t => t < 34.2 ? platz(t) : t < 35.1 ? mische(platz(t), makro(t), weich(34.2, 35.1, t)) : t < 39.7 ? makro(t) : t < 40.3 ? mische(makro(t), hinaus(t), weich(39.7, 40.3, t)) : hinaus(t);

export function ereignisse(t) { // einmal je Bild; alles, was hier nicht gesetzt wird, ist aus
  if (t < 28) {euBand(cl((t - 23.3) / 1.4)); mastlicht(null, () => {const k = 0.8 * weich(23.0, 23.6, t) * (1 - weich(26.5, 27.5, t)); return [0.55 * k, 0.72 * k, 1.45 * k];});} if (t > 33.5) pfuetze(M0[0] + 0.1, M0[1], 0.3, 0.1);}
export function bewegt(tt) {} // für jedes Teilbild: Lage von allem, was sich bewegt
export function weg() {} // läuft in jedem Bild, in dem dieser Teil nicht zu sehen ist; nötig nur für Eigenes, das nicht über zeige() angemeldet ist
