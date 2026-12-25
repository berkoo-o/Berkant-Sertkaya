// Station 3 „rund zweihundert Sitze … hundertzweiundfünfzig“ und „Grüne und Linke“: Der genannte Block leuchtet, auf „hundertzweiundfünfzig“ treten die 49 neuen Plätze zurück, dann kommen Grüne und Linke. Alle Parteien bekommen dasselbe Licht. Die Sitze selbst bewegt sitze.js (auch das Anheben der 83 Plätze im Einstieg, dessen Tonereignis hier mitgemeldet wird).
// Eine einzige ruhige Hülle F von „zweihundert“ bis hinter „zulegen“: Darunter wechselt nur der helle Block, der Saal selbst geht nicht dazwischen auf und zu. Plätze, die gleich leuchten, werden vorher nicht dunkler.
import {ss, wort} from './zeit.js';
const a0 = wort('zweihundert') - .1, a1 = wort('hundertzweiundfünfzig'), a2 = 17.70, g1 = 20.10, GR = wort('Grüne'), LI = wort('Linke');
export function bauen() {return {extra(s, t, z) {
  if (t < a0 || t > g1 + .45) return null; const F = ss(a0, a0 + .3, t) * (1 - ss(g1, g1 + .45, t)), k = z.partei; let l = 0, m = 1;
  if (k === 'afd') {l = ss(a0 + s.reihe * .022, a0 + s.reihe * .022 + .25, t) * (s.weg ? 1 - ss(a1 + s.rang * .35, a1 + s.rang * .35 + .3, t) : 1) * (1 - ss(a2, a2 + .45, t)); m = t < a1 ? 0 : 1;}
  if (k === 'gruene') l = ss(GR - .04, GR + .24, t); if (k === 'linke') l = ss(LI - .04, LI + .24, t); return [F * l, F * m * (1 - l) * .8];},
  ereignisse: [{station: 'st1_einstieg', t: .14, bis: 1.70, art: 'sitze_auf', x: .15, staerke: .6, zahl: 83}, {t: a0, art: 'licht_an', x: .4, staerke: .6}, {t: a1, art: 'licht_wechsel', x: .4, staerke: .4}, {t: GR, art: 'licht_an', x: -.2, staerke: .5}, {t: LI, art: 'licht_an', x: -.6, staerke: .5}]};}
