// Das Auto rollt während der Reifen-Station ein kleines Stück vor, damit M+S, Alpine-Symbol und DOT-Nummer nacheinander oben ins Licht kommen. Vorher steht es um WEG zurück, danach (Eis, Cockpit) genau im Nullpunkt; beim Zurückspringen deckt das Licht alles (LICHT.um).
import {im, B, E, cl} from './zeit.js'; import {LICHT} from './fahrt.js';
export const RAD = .318, GRAD = {ms: -21, berg: 23, dot: 84};       // Rollwinkel: diese Stelle der Flanke steht oben (Winkel aus rad.js, STELLE)
const s7 = x => {x = cl(x); return x ** 4 * (35 - 84 * x + 70 * x * x - 20 * x ** 3);}, zug = (a, b, t) => s7((t - a) / (b - a));
export const rollgrad = t => t >= LICHT.um ? GRAD.ms : GRAD.ms + (GRAD.berg - GRAD.ms) * zug(E('reicht') - .1, im('alpine', 'Berg') - .05, t) + (GRAD.dot - GRAD.berg) * zug(E('alpine') + .05, im('dot', 'steht') + .1, t);
export const wagenY = t => (rollgrad(t) - GRAD.dot) * Math.PI / 180 * RAD;
