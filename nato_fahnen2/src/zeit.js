// Zeitplan des Films (Sekunden), ohne three und ohne Browser lesbar:  node -e "import('./nato_fahnen2/src/zeit.js').then(m => console.log(m.T))"
// L = Länge der Schleife, S = Sätze (gemeinsam mit den anderen NATO-Filmen), G = Bewegungen, die das Gerüst selbst ausführt (Flaggen), T = alles: T.g, T.a, T.b, T.c und dieselben Namen flach (bei doppelten Namen gewinnt der spätere Teil, DOPPELT nennt sie)
export {L, S} from '../../nato/src/zeit.js';
import {T as a} from './zeit_a.js'; import {T as b} from './zeit_b.js'; import {T as c} from './zeit_c.js';
export const GRENZEN = [22.4, 43.2], UEBERGABE = 0.9;      // Teil A | B | C, dazwischen (und an der Naht) mischt kamera.js in diesem Fenster
export const G = {
  flaggeEin: [17.55, 19.30], zuege: 6, flaggeWeg: 19.75,     // deutsche Flagge im Ring: Hand über Hand eingeholt, danach liegt der Stoff im Arm, ab flaggeWeg fehlt er
  euroHoch: [23.10, 24.60], euroDa: 21.9, euroWeg: 29.2,     // Europaplatz: zwei Bündel im Arm ab euroDa, gehisst, ab euroWeg wieder leer (außer Sicht)
  flaggeHoch: [60.60, 62.70],                                // Rücklauf derselben Bewegung am alten Mast
  rueck: [60.40, 62.60],                                     // in diesem Fenster wehen alle Flaggen rückwärts
  umschalten: 8.60,                                          // während der Reichstagsszene: Flaggen auf den Stand vor den Beitritten
  jahre: [[1949, 10.40], [1952, 10.82], [1955, 11.04], [1982, 11.34], [1999, 11.56], [2004, 11.76], [2009, 11.94], [2017, 12.09], [2020, 12.21], [2023, 12.33], [2024, 12.45], [2026, 12.80]], jahrRuht: 0.55, hissen: 0.66, hissenVor: 0.46};      // Beitritte: Der Zähler springt zum Jahr und ruht 55 % der Zeit bis zum nächsten; die Flaggen starten hissenVor früher und sind auf ihrem Jahr oben
export const DOPPELT = [...new Set([...Object.keys(a), ...Object.keys(b), ...Object.keys(c)].filter((k, i, A) => A.indexOf(k) !== i || k in G))];
export const T = {...G, ...a, ...b, ...c, g: G, a, b, c};
