// Teil A, 0 bis 22,4 s: Jets über den Masten, das Schreiben, Reichstag, Beitritte, Appellplatz, Einholen, Artikel 5.
// VORLAGE: Nur die Kamera fährt den Ablauf grob ab, die Szenen baut der Szenenbauer. t läuft hier von −1,2 bis 23,6 (vor 0 = Ende der Schleife, da spielt noch Teil C)
import {V, mi, weich, cl, zeige, SAZ0} from './kern.js'; import {fahrt, umkreise, mische, glatt} from './kamera.js'; import {L, S, G} from './zeit.js';
import {mastlicht, ort, PO} from './platz.js'; import {windstoss} from './fahnen.js'; import {natoBand, WARM, weg, zeigeJahr, uhrPhase, bodenboe, APPELL} from './boden.js';
import {reichstag, KUPPEL, saalLicht, fensterLicht} from './reichstag.js'; import {brief, stelleBrief} from './brief.js'; import {gischt, sog, schweb, lampen} from './gischt.js';
import {T} from './zeit_a.js'; export {T};

const spritz = gischt({n: 1100, art: 'gischt', breite: [7, 3, 0.1]}), laub = gischt({n: 260, art: 'laub', breite: [7, 4, 0.1]}), jets = t => V(1.5, 34 - 62 * (t - 0.55), 13);      // Beispiel: vier Jets kommen von hinten über den Platz, ihr Sog reißt Wasser und Laub hoch
windstoss(0.55, 1.1, -75, {front: [2, 34, 60]});      // der Sog der Jets läuft von hinten über den Ring
const ringfahrt = fahrt([ // [Sekunde, Lage]
  [-1.2, {pos: [2.4, -9.8, 2.3], ziel: [0.6, 0, 5.6], br: 1350, D: 9.6, un: 9, roll: 0}], [0.6, {pos: [1.9, -8.6, 2.1], ziel: [0.7, 0, 5.9], br: 1300, D: 8.8, roll: -2}], [1.5, {pos: [2.2, -7.9, 2.0], ziel: [1.6, -1.5, 7.5], roll: -6}], [2.6, {pos: [3.0, -9.4, 1.9], ziel: [0.8, 0, 5.6], br: 1300, D: 9.8, roll: 0}],
  [3.8, {pos: [0.5, -3.1, 1.5], ziel: [-0.2, -0.6, 1.0], br: 1150, D: 2.6, un: 10, roll: 3}], [5.2, {pos: [-2.4, -4.0, 1.2], ziel: [-1.8, -1.2, 0.9], br: 1050, D: 2.8, roll: 9}], [6.4, {pos: [-5.8, -4.2, 1.7], ziel: [-4.5, -1.3, 1.0], br: 1150, D: 3.2, roll: 0}], [7.2, {pos: [-9.0, -4.0, 3.0], ziel: [-30, 8, 4], br: 1300, D: 20}]], 0.3);
const reich = t => umkreise(KUPPEL.clone().add(V(0, 0, 3.0)), mi(31, 24, weich(7.0, 9.8, t)), mi(5.0, 7.5, weich(7.0, 9.8, t)), mi(96, 38, glatt(x => cl((x - 6.8) / 3.4), 0.3)(t)), {br: 1250, nebel: 0.0045, weit: 42, un: 3, D: 27, c: [-90, 40, 2]});
const spaeter = fahrt([
  [9.4, {pos: [-1.5, -10, 2.6], ziel: [0, 8, 4.5], br: 1150, un: 4, weit: 40, c: [0, 22, 0], nebel: 0.0045, D: 18}], [11.2, {pos: [1.5, -15, 7.5], ziel: [0, 9, 2.5], br: 1250}], [13.2, {pos: [0.4, -21, 14.5], ziel: [0, 13, 1.8], br: 1350, D: 34}], [14.4, {pos: [0, -17, 19], ziel: [0, 17, 0.5], br: 1300, D: 40}],
  [15.4, {pos: [3.5, 6.5, 24], ziel: [0, 25, 0.8], br: 1250, D: 31, un: 5, c: [0, 24, 0], roll: 0}], [16.8, {pos: [-3.5, 8.0, 21], ziel: [0, 25, 0.8], br: 1250, D: 27, un: 5, c: [0, 24, 0], roll: 0}],
  [17.8, {pos: [3.4, -5.6, 1.7], ziel: [0.9, 0, 3.5], br: 1050, D: 6.6, un: 9, c: [0, 6, 0], weit: 24}], [19.2, {pos: [2.4, -4.4, 1.55], ziel: [0.7, 0, 1.7], br: 1100, D: 4.9, un: 9}],
  [20.3, {pos: [6.5, -7.5, 1.0], ziel: [6, 8, 2.6], br: 1000, D: 12, un: 5, weit: 36, c: [4, 14, 0], roll: -5}], [21.8, {pos: [12.5, 0.5, 1.2], ziel: [2, 24, 4.0], br: 1000, D: 22, roll: 4}], [23.6, {pos: [4, -12, 2.4], ziel: [-8, -4, 3.5], br: 1050, D: 15, roll: 0}]], 0.3);
export const kam = t => t < 6.5 ? ringfahrt(t) : t < 7.4 ? mische(ringfahrt(t), reich(t), weich(6.5, 7.4, t)) : t < 9.6 ? reich(t) : t < 10.4 ? mische(reich(t), spaeter(t), weich(9.6, 10.4, t)) : spaeter(t);

const welle = t => 20 * weich(20.3, 21.9, t);
export function ereignisse(t) { // einmal je Bild; alles, was hier nicht gesetzt wird, ist aus
  if (zeige(reichstag, t > 6.4 && t < 10.6)) {saalLicht(1 - weich(9.16, 9.45, t)); fensterLicht(mi(-120, 60, cl((t - 6.8) / 3)), 40, 1.2, 0.15);}
  if (zeige(brief, t < 7.0)) weg.zeig(1);
  zeigeJahr(t, weich(9.9, 10.3, t) * (1 - weich(14.2, 14.7, t))); uhrPhase(weich(14.5, 15.0, t) * (1 - weich(17.1, 17.6, t)), weich(15.0, 16.7, t));
  if (t > 17.2) natoBand({zu: 1, riss: weich(18.8, 19.4, t), um: weich(19.0, 19.6, t), hell: 0.7 * weich(17.2, 17.7, t), welle: welle(t)}); if (t > 19) mastlicht(p => {const k = p.i === 2 ? 2.6 * weich(20.0, 20.3, t) : p.i && welle(t) > 1 ? 1.6 * cl(welle(t) - Math.abs(p.i)) : 0; return p.i === 2 ? [2.2 * k, 0.25 * k, 0.12 * k] : [WARM[0] * k, WARM[1] * k, WARM[2] * k];});}
export function bewegt(tt) { // für jedes Teilbild: Lage von allem, was sich bewegt
  if (tt < 7.0) {const u = weich(3.8, 6.4, tt); stelleBrief([mi(0, -4.55, u), mi(-0.62, -1.3, u) , mi(1.0, 0.9, u) + 0.35 * Math.sin(u * Math.PI)], [1.25, 0.25 * Math.sin(tt * 2.9), 0.3 * Math.sin(u * 6)], {wehe: u > 0 && u < 1 ? 0.6 : 0.05, t: tt, biege: 0.3 * Math.sin(tt * 3)});}
  if (tt < 4) {spritz.setze(tt, sog(jets)); laub.setze(tt, sog(jets, {kraft: 0.9, mit: 0.2}));}
  if (tt > 0.4 && tt < 3) bodenboe(0, 0, mi(30, -14, (tt - 0.5) / 0.9), 9, 0.9 * (1 - weich(1.4, 3, tt)));}
function aufraeumen() {} export {aufraeumen as weg}; // weg(): läuft in jedem Bild, in dem dieser Teil nicht zu sehen ist; nötig nur für Eigenes, das nicht über zeige() angemeldet ist (hier umbenannt, weil weg schon der Messingweg im Boden ist)
