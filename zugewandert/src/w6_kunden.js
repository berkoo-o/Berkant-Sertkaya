// Abschnitt 6 „Bricht also alles zusammen?“ und „… es fehlen ja auch Patienten, Kunden und Mieter“: heller Flur mit Fensterlicht, oben eine Kleiderstange mit leeren Holzbügeln. Auf „zusammen“ läuft ein sanftes Beben durch alle Bügel, die Wand steht.
// Danach gleiten Patientenhemd, Einkaufstasche und Haustürschlüssel genau auf ihrem Wort ab.
import {B as K, kasten, rohr, M, WY, HAK, MES, HOL, WO, STA} from './schnitt.js'; import {sorte, lade} from './kleider.js'; import {wort, B, E} from './zeit.js';
import {pfeiler, rohre, zyl, scheibe, dreh, kugel, leererBuegel, tasche, bund, MESSING, MATT, LACK, NUSS} from './teile.js'; import {V} from './wand.js';
const PUTZ = {art: 'putz', f1: '#a3927a', f2: '#5f6b63', hf: '#f3e6cf', m: [-13.2, .7, 0, 0]}, ZS = 8.6;
export async function bauen(D) {
  await lade('patient'); const bo = D.boden;
  D.wand(-22, 22, PUTZ); D.bodenflaeche(-22, 22, {f1: '#5a4530', f2: '#3b2c1e', m: [36, 2.4, 0, 0]}); pfeiler(D, -22, 4, 1.8, {art: 'putz', f1: '#8f8371', f2: '#515c55', m: [-13.2, .7, 0, 0]}, {messing: false});
  D.fest(() => {kasten(0, WY - .18, -13.0, 44, .36, .7, .1, '#4a3322', HOL); kasten(0, WY - .14, bo + .8, 44, .28, 1.6, .08, '#4a3322', HOL);
    // Kleiderstange an drei Wandhaltern
    rohr([[-18.6, -1.7, ZS + HAK - .04], [18.6, -1.7, ZS + HAK - .04]], .13, MESSING, MES, {seg: 2, n: 18}); for (const x of [-18.6, 18.6]) kugel(.24, M(x, -1.7, ZS + HAK - .04), MESSING, MES); for (const x of [-15.0, -.4, 14.8]) {rohr([[x, WY, ZS + 2.4], [x, -.6, ZS + 2.35], [x, -1.7, ZS + 1.9], [x, -1.7, ZS + HAK - .1]], .11, MESSING, MES, {n: 12}); scheibe(.42, .12, M(x, WY - .06, ZS + 2.4), MESSING, MES, 28);}
    // Bank mit Schuhen
    const by = -4.4; kasten(15, by, bo + 4.6, 13, 3.4, .5, .12, '#6b482e', HOL); for (const x of [9.4, 20.6]) for (const y of [by - 1.3, by + 1.3]) zyl(.2, .26, 4.4, M(x, y, bo + 2.2), '#4a3020', HOL, 16);});
  // leere Holzbügel, ungleich verteilt, leicht verdreht
  const T = ['#6b4a2e', '#4a3020', '#8a6440'].map((f, i) => sorte('leerer_buegel' + i, leererBuegel(f), {umriss: false})), BX = [-17.3, -12.6, -7.7, -3.0, 2.2, 7.0, 12.2], bu = BX.map((x, i) => D.haenge(T[i % 3], x, ZS, {y: -1.7, haken: false, abdruck: false, ruhe: .014}));
  // drei Dinge an drei Haken
  const hemd = D.haenge(sorte('w6_hemd', k => K.patient(k, '#a5b8c1'), {stoff: 'patient', holz: '#8a6440'}), -8.6, 0, {schild: 'Patienten', ruhe: .008, sx: 0, sz: HAK + 1.5}), tas = D.haenge(sorte('w6_tasche', () => tasche()), -.7, 0, {schild: 'Kunden', ruhe: .008, sx: 0, sz: HAK + 1.5}), sch = D.haenge(sorte('w6_schluessel', () => bund()), 5.9, 0, {schild: 'Mieter', ruhe: .012, sx: 0, sz: HAK + 1.5});
  const tz = wort('zusammen'); [...bu, hemd, tas, sch].forEach((s, i) => s.stoss(tz + .10 + (s.x + 26) * .006, (i % 2 ? -1 : 1) * (i < bu.length ? .15 : .06), {f: i < bu.length ? 1.75 : 1.3, d: 1.35, bauch: .2}));
  const tp = wort('Patienten') - .1, tk = wort('Kunden') - .06, tm = wort('Mieter') - .06; hemd.abgleiten(tp, {dauer: 1.05, nach: [-19, -5, 0]}); tas.abgleiten(tk, {dauer: 1.1, nach: [-27, -5.4, 0]}); sch.abgleiten(tm, {dauer: 1.0, nach: [-32, -4.6, 0]});
  return {kamera: [[B('chaos') - .05, -17.5, .6, -6, 1.5, 42, 90, .28, {lr: 1.2}], [E('chaos') + .1, -9.5, .4, -3, 1.5, 38.5, 86, .28, {lr: 1.2}], [wort('niemand'), -2.6, -1.4, -3, 1.5, 33, 80, .3, {lr: 1.15}], [wort('Patienten') - .1, 1.2, -2.0, -1, 1.5, 31, 78, .3, {lr: 1.15}], [E('kunden') - .01, 1.7, -2.1, 2, 1.5, 30.6, 76, .3, {lr: 1.15}]],
    ereignisse: [{t: tz + .05, bis: tz + 1.8, art: 'buegel_beben', x: 0, staerke: .9}, {t: tp, bis: tp + 1, art: 'gleiten', x: -.4, staerke: .7}, {t: tk, bis: tk + 1, art: 'gleiten', x: 0, staerke: .7}, {t: tm, bis: tm + 1, art: 'schluessel', x: .4, staerke: .7}]};
}
