// Das Auto rollt während der Reifen-Station ein kleines Stück vor, damit M+S, Alpine-Symbol und DOT-Nummer nacheinander oben ins Licht kommen. Vorher steht es um 0,60 m zurück, danach (Eis, Cockpit) genau im Nullpunkt; beim Zurückspringen deckt das Licht alles (LICHT.um).
//   rollgrad(t) = welche Stelle der Flanke oben steht (Grad, Winkel aus rad.js, STELLE) · wagenY(t) = Lage des Autos in y; ein Grad = 5,55 mm Weg, das Rad rutscht also nicht
//   Drehsinn: vorwärts ist rotation.x = −rollgrad, links wie rechts (die linke Seite sieht das Rad gegen den Uhrzeigersinn laufen, neue Stellen kommen von rechts nach oben)
import {im, B, E, cl} from './zeit.js'; import {LICHT} from './fahrt.js';
export const RAD = .318, GRAD = {ms: -21, berg: 23, nummer: 71, dot: 87};
const s7 = x => {x = cl(x); return x ** 4 * (35 - 84 * x + 70 * x * x - 20 * x ** 3);}, s5 = x => {x = cl(x); return x * x * x * (x * (6 * x - 15) + 10);}, zug = (f, a, b, t) => f((t - a) / (b - a));
// Bis „Berg“ das Alpine-Symbol; danach bis zur DOT-Nummer (die ganze Nummer samt ovalem Feld steht auf „D-O-T-Nummer“ mittig im Bild, unter der Folgen-Blase) und auf „Alter“ das letzte Stück zum ovalen Feld
export const ZUG = {berg: [E('reicht') - .1, im('alpine', 'Berg') - .05], nummer: [E('alpine') + .05, im('dot', 'D-O-T-Nummer') + .30], dot: [im('dot', 'steht') - .10, im('dot', 'Alter') + .52]};
export const rollgrad = t => t >= LICHT.um ? GRAD.ms : GRAD.ms + (GRAD.berg - GRAD.ms) * zug(s7, ...ZUG.berg, t) + (GRAD.nummer - GRAD.berg) * zug(s5, ...ZUG.nummer, t) + (GRAD.dot - GRAD.nummer) * zug(s5, ...ZUG.dot, t);
export const wagenY = t => (rollgrad(t) - GRAD.dot) * Math.PI / 180 * RAD;
