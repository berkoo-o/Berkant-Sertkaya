// Teil C, 43,2 bis 63,27 s: Schranke, 31-mal Ja, freier Flug, Begleiter drehen ab, die Wahl, Rücklauf.
// VORLAGE: Nur die Kamera fährt den Ablauf grob ab, die Szenen baut der Szenenbauer. t läuft hier von 42 bis 64,47 (nach 63,27 = Anfang der Schleife, da spielt schon Teil A)
import {V, mi, weich, cl, zeige, SAZ0} from './kern.js'; import {fahrt, umkreise, mische, glatt} from './kamera.js'; import {L, S, G} from './zeit.js';
import {meer, bank, drift} from './wolken.js';
import {T} from './zeit_c.js'; export {T};
import {kam as kamA} from './teil_a.js';

const tor = fahrt([[42, {pos: [2.6, -15.8, 1.2], ziel: [0, -11, 1.4], br: 1050, D: 5.5, un: 8, weit: 18, c: [0, -10, 0]}], [44.6, {pos: [3.0, -17.6, 1.0], ziel: [0, -11, 1.5], br: 1000, D: 7.4, roll: 4}], [46.0, {pos: [0.6, -19.5, 1.5], ziel: [0, -8, 1.8], br: 1100, D: 9, roll: 0, weit: 24, c: [0, -6, 0]}], [48.8, {pos: [-0.4, -18.2, 2.1], ziel: [0, -6, 1.9], br: 1150, D: 9}], [50.4, {pos: [0, -14, 22], ziel: [0, 40, 60], br: 1150, D: 30, weit: 40}]], 0.3);
export const JET = t => V(6 * Math.sin((t - 50) * 0.55), 74 * (t - 50) - 420, 236 + 5 * Math.sin((t - 50) * 0.8));      // vorläufige Flugbahn, der Szenenbauer ersetzt sie
const himmel = t => {const j = JET(t), a = mi(38, -8, weich(50, 58, t)), p = umkreise(j, mi(17, 25, weich(56.5, 58, t)), 3.4, a, {br: 1150, D: 18, un: 4, nebel: 0.00085, weit: 14, roll: 5 * Math.sin((t - 50) * 0.9), hell: 1}); return p;};
const heim = t => mische(himmel(60.4), kamA(t - L), weich(60.4, 62.75, t));
export const kam = t => t < 49.5 ? tor(t) : t < 50.5 ? mische(tor(t), himmel(t), weich(49.5, 50.5, t)) : t < 60.4 ? himmel(t) : heim(t);

export function ereignisse(t) { // einmal je Bild; alles, was hier nicht gesetzt wird, ist aus
  if (t > 49 && t < 62) {const j = JET(t); drift(0, 0); bank(0, [-70, 60, 226], [70, 46, 15], 0.9); bank(1, [95, 270, 232], [80, 60, 18], 0.9);}}
export function bewegt(tt) {} // für jedes Teilbild: Lage von allem, was sich bewegt
export function weg() {} // läuft in jedem Bild, in dem dieser Teil nicht zu sehen ist; nötig nur für Eigenes, das nicht über zeige() angemeldet ist
