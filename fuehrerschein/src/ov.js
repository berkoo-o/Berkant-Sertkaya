// Textebene des ganzen Films: Titel, Untertitel, Quellen, Folgen-Blase, Quizleiste. Schrift, Lage, Umbruch und Bewegung kommen aus ../../schrift/ (Regeln: schrift/ANLEITUNG.md). Alle Zeiten nach Toms Wörtern.
import {textebene} from '../../schrift/schrift.js'; import {L, W, WE, WORTE, SZENE, SCHLUSS, FOLGEN} from './zeit.js'; import {cl, ss, puls} from './bewegung.js'; import {KLAPP} from './s1_hook.js';
const HOOK = 'Dein Führerschein<br>verpetzt dich', MUSTER = 'Muster, Angaben erfunden', HQ = `Quelle: Fahrerlaubnis-Verordnung, Anlage 8 · ${MUSTER}`;
// Im Einstieg trägt der Titel Toms ersten Satz, deshalb steht dort kein Untertitel mit denselben Wörtern
export const TITEL = [
  ['t', -1, 2.34, HOOK],
  ['t', 2.60, 6.95, 'Was verrät<br>diese Ziffer?'],
  ['t', 7.20, 10.95, 'Deine fünfte<br>Karte'],
  ['t', 11.20, 12.78, 'Neue Karte,<br>neue Ziffer'],
  ['t', 13.00, 15.42, 'Schaffst du<br>alle sechs?'],
  ['t', 16.52, 22.30, 'Was heißt<br>dieses Datum?'],
  ['t', 22.78, 26.62, 'Umtauschen bis<br>19. Januar 2027<small>Vor 1953 geboren: Zeit bis 2033</small>'],
  ['t', 27.05, 30.60, 'Und was steht<br>auf der Rückseite?'],
  ['t', W('Brille'), 33.02, 'Sehhilfe<br>ist Pflicht'],
  ['t', 33.24, 35.58, 'Brille zu Hause<br>vergessen?'],
  ['t', 35.95, 36.92, 'Und was<br>heißt die 78?'],
  ['t', W('nur', 37), 38.56, 'Schalten<br>verboten'],
  ['t', 38.85, 40.90, 'Was erlaubt<br>dir die 171?'],
  ['t', W('Bus'), 43.78, 'Busführerschein<br>nicht nötig<small>Busse bis 7,5 Tonnen, nur in Deutschland</small>'],
  ['t', 44.42, 47.92, 'Letzte Zahl:<br>Weißt du es?'],
  ['t', W('Schreib'), 50.24, 'Wetten, du<br>weißt es nicht?'],
  ['t', 50.50, 99, HOOK]];
// [von, bis, Text, [[ab dem wievielten Wort, erst ab Sekunde], …]]: Der Untertitel steht ruhig, spätere Teile erscheinen erst, wenn Tom sie sagt
const SUBS = [
  [W('Die', 2), 5.72, 'Die letzte Ziffer verrät,|wie viele du schon hattest.', [[4, W('wie', 4)]]],
  [W('Steht', 5), 8.76, 'Steht da eine Fünf,|ist das schon deine fünfte Karte.', [[4, W('ist', 7)]]],
  [W('Verloren'), 11.12, 'Verloren, geklaut|oder umgetauscht:', [[1, W('geklaut')], [2, W('oder', 10)]]],
  [W('Jede'), 12.52, 'Jede neue zählt mit.'],
  [W('Und', 12), 15.26, 'Und kennst du auch|die anderen fünf Zahlen?', [[4, W('die', 13.9)]]],
  [W('Nummer'), 18.50, 'Nummer zwei:|das Datum in Feld 4a.', [[2, W('das', 16)]]],
  [W('Steht', 18), 21.57, 'Steht da 2002,|2003 oder 2004,', [[2, W('zweitausendzwei')], [3, W('drei')], [4, W('oder', 20)], [5, W('vier', 20)]]],
  [W('muss'), 24.56, 'muss die Karte bis zum|19. Januar umgetauscht sein.', [[5, W('neunzehnten')]]],
  [W('Danach'), 26.42, 'Danach ist sie ungültig.', [[3, W('ungültig')]]],
  [W('Jetzt'), 28.02, 'Jetzt dreh ihn um.'],
  [W('Null', 28), 30.30, '01.06:'],
  [W('Du', 30), 33.02, 'Du darfst nur mit Brille|oder Kontaktlinsen fahren.', [[5, W('oder', 31)]]],
  [W('Ohne', 33), 35.42, 'Ohne kostet es|25 Euro.', [[3, W('fünfundzwanzig')]]],
  [W('Achtundsiebzig'), 38.28, '78: nur Automatik.', [[1, W('nur', 37)]]],
  [W('Hunderteinundsiebzig'), 42.06, '171: Damit darfst du|sogar einen Bus fahren.', [[1, W('Damit')], [4, W('sogar')]]],
  [W('Aber', 42), 43.92, 'Aber nur ohne Fahrgäste.'],
  [W('Und', 44), 46.06, 'Und die 174?'],
  [W('Die', 46), 47.86, 'Die verrate ich dir nicht.'],
  [W('Schreib'), 50.18, 'Schreib es in die Kommentare,|wenn du es weißt.', [[5, W('wenn', 49)]]],
  [W('Und', 50), L, 'Und dann schau|auf deinen eigenen, denn', [[3, W('auf', 51)]]]];
export const SUB = SUBS.map(s => s.slice(0, 3));
export const QUELLEN = [[-1, HQ], [15.75, `Quelle: FeV Anlage 8e, ADAC · Stand 02.01.2027 · ${MUSTER}`], [26.95, `Quelle: FeV Anlage 9, Bußgeldkatalog Nr. 169 · ${MUSTER}`], [35.90, `Quelle: FeV Anlage 9 · ${MUSTER}`], [50.50, HQ]];
const ebene = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE}), FELD = [...document.querySelectorAll('#leiste>i')], sub = document.getElementById('sub');

// Quizleiste: 1 bis 6, aktives Feld weiß, gelöste gelb. Während der Frage nach den anderen fünf Zahlen blinken 2 bis 6 mit den Fragezeichen auf
function leiste(t) {
  const s = t >= L - .4 ? t - L : t; FELD.forEach((e, i) => {
    const [a, b] = SZENE[i + 1], ende = i === 5 ? SCHLUSS : b; let v = ss(a - .02, a + .22, s) * (1 - ss(ende - .05, ende + .2, s)), g = i < 5 ? ss(b + .02, b + .3, s) * (1 - ss(SCHLUSS, SCHLUSS + .4, s)) : 0, k = 1 + .16 * puls(s, a - .02, .14, .3);
    if (i === 0) {v = s < 1 ? 1 : Math.max(v, ss(SCHLUSS + .1, SCHLUSS + .5, s)); k = 1;} else {const p = puls(s, KLAPP[i - 1] - .04, .10, .55); v = Math.max(v, .95 * p); k = Math.max(k, 1 + .20 * p); const q = puls(s, W('Zahlen') - .02, .12, .5); v = Math.max(v, .6 * q);}
    e.style.setProperty('--v', v.toFixed(3)); e.style.setProperty('--g', (g * (1 - v)).toFixed(3)); e.style.setProperty('--k', k.toFixed(3));});}
export function setOv(t) {
  ebene(t); const s = SUBS.find(q => t >= q[0] - .06 && t < q[1] + .01), teile = s?.[3]; let n = 0;
  if (teile) for (const z of sub.querySelectorAll('.z')) {if (!z.firstElementChild) z.innerHTML = z.textContent.split(' ').map(w => `<span>${w}</span>`).join(' '); for (const w of z.children) {const ab = teile.reduce((m, [i, a]) => n >= i ? a : m, -9); w.style.opacity = ab < 0 ? 1 : cl((t - ab + .06) / .1); n++;}}
  leiste(t);}
