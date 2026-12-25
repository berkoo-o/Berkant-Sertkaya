// Station 3 „rund zweihundert Sitze … hundertzweiundfünfzig“ und „Grüne und Linke“: Der genannte Block leuchtet kurz auf, auf „hundertzweiundfünfzig“ treten die 49 neuen Plätze zurück. Alle Parteien bekommen dasselbe Licht. Die Sitze selbst bewegt sitze.js.
import {ss} from './zeit.js'; import {wort} from './zeit.js';
const a0 = wort('zweihundert') - .1, a1 = wort('hundertzweiundfünfzig'), a2 = 17.75, g0 = wort('Auch') + .1, g1 = 20.15, GR = wort('Grüne'), LI = wort('Linke');
export function bauen() {return {extra(s, t, z) {
  if (t > a0 && t < a2 + .3) {const f = ss(a0, a0 + .2, t) * (1 - ss(a2, a2 + .3, t)), afd = z.partei === 'afd', neu = s.weg ? 1 - ss(a1 + s.rang * .35, a1 + s.rang * .35 + .3, t) : 1, l = afd ? ss(a0 + s.reihe * .025, a0 + s.reihe * .025 + .25, t) * neu : 0; return [f * l, f * (1 - l) * .8];}
  if (t > g0 && t < g1 + .3) {const f = ss(g0, g0 + .3, t) * (1 - ss(g1, g1 + .3, t)), l = z.partei === 'gruene' ? ss(GR, GR + .25, t) : z.partei === 'linke' ? ss(LI, LI + .25, t) : 0; return [f * l, f * (1 - l) * .8];} return null;},
  ereignisse: [{t: a0, art: 'licht_an', x: .4, staerke: .6}, {t: a1, art: 'licht_wechsel', x: .4, staerke: .4}, {t: GR, art: 'licht_an', x: -.2, staerke: .5}, {t: LI, art: 'licht_an', x: -.6, staerke: .5}]};}
