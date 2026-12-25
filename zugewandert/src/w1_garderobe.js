// Abschnitt 1 (Beginn und Schluss): Sichtbetonwand mit genau 25 Haken (5 × 5). Der Film beginnt nah vor neun Stücken: Zwei gleiten schon im ersten Bild vom Haken, die Kamera fährt zurück,
// bis die ganze Wand zu sehen ist, und auf „fehlt“, „Deutschland“ und „zugewandert“ gehen drei weitere. Am Ende kehren alle fünf zurück, und die Kamera fährt wieder heran (nahtloser Loop).
import {B as K, BW, LE, M, form, kasten, helm, muetze, ranzen, wo} from './schnitt.js'; import {sorte, lade} from './kleider.js'; import {WY} from './schnitt.js'; import {wort, B, E, L} from './zeit.js';
export const DX = 10.6, DZ = 9.3;
// Kittel für die Nahaufnahme: Revers auf doppelt feinem Gitter und ohne Steppnaht (sie liefe dort in Treppen), etwas grauer, damit die Falten in den Lichtern stehen bleiben
const kittelNah = k => {const f = k.flick.bind(k); k.flick = (fn, ni, nj, h, farbe, s, o = {}) => o.weich ? f(fn, ni * 2, nj * 2, h, farbe, [s[0], s[1], s[2], .3], {...o, weich: o.weich * 4, naht: false}) : f(fn, ni, nj, h, farbe, s, o); K.kittel(k, true, '#aaa8a2');};
// [Schild, Schnitt, Bau, Länge (Faktor)]; in jeder Reihe und Spalte fehlt später genau eines (Reihe, Spalte): (0,3) (1,1) (2,2) (3,4) (4,0)
const PLAN = [
  [['Feuerwehr', 'jacke2', k => K.feuer(k)], ['Backstube', 'schurze', k => K.schurze(k, '#b5a68b', BW, '#5d3d25'), .92], ['OP-Saal', 'kasack2', k => K.kasack(k, '#566f63')], ['Kanzlei', 'sakko', k => K.sakko(k, '#4a4640', '#26405a')], ['Labor', 'kittel2', k => K.kittel(k, false, '#c3c8c9'), .86]],
  [['Baustelle', 'weste', k => {K.weste(k); helm('#e9e7e0');}], ['Handwerk', 'jacke2', k => K.werk(k)], ['Busfahrt', 'jacke', k => K.bus(k)], ['Werkstatt', 'schurze2', k => K.schurze(k, '#4b3020', [.52, 0, 3, 1], '#241812'), .94], ['Reinigung', 'reinig', k => K.reinig(k, '#5f7f93'), .94]],
  [['Küche', 'jacke', k => K.koch(k)], ['Bank', 'sakko', k => K.sakko(k)], ['Pflege', 'kasack', k => K.kasack(k, '#3f5e60')], ['Klinik', 'kittel', kittelNah, .87], ['Gericht', 'robe', k => K.robe(k), .84]],
  [['Gartenbau', 'jacke2', k => K.werk(k, '#4d5740', '#23271f')], ['Lager', 'weste', k => K.weste(k, '#c4ab35', '#7d6d20')], ['Schule', null, () => ranzen()], ['Post', 'jacke', k => K.werk(k, '#8f7440', '#26282c')], ['Spedition', 'blouson', k => K.fahrer(k, '#5d6168')]],
  [['Café', 'schurze', k => K.schurze(k, '#2f3f39', BW, '#5d3d25'), .92], ['Büro', 'mantel', k => K.mantel(k, '#6b5c4a'), .72], ['Pflege', 'kasack2', k => K.kasack(k, '#5b3540')], ['Feuerwehr', 'jacke2', k => {K.feuer(k, '#2a2620'); helm('#d9d6c6', '#a8483c');}], ['Arztpraxis', 'kittel2', k => K.kittel(k, false), .86]]];
// [Reihe, Spalte, Weg nach rechts (< 0: links), Beginn, Rückkehr (Beginn, Ankunft)]; der erste Haken wird schon im Bild vor Sekunde 0 frei
const WEG = [[1, 1, -27, -.20, 59.72, 60.42], [0, 3, 31, -.12, 59.86, 60.52], [2, 2, 38, wort('fehlt') - .06, 60.02, 60.66], [4, 0, -17, wort('Deutschland') - .08, 60.16, 60.78], [3, 4, 19, wort('zugewandert') - .06, 60.28, 60.88]];
export async function bauen(D) {
  await Promise.all([...new Set(PLAN.flat().map(p => p[1]).filter(Boolean))].map(lade));
  D.wand(-31, 31, {art: 'beton', f1: '#877f74', hf: '#e6dac5', m: [DX, 2 * DZ, 7.35, 0]}); D.bodenflaeche(-31, 31, {f1: '#3a342d', f2: '#28241f'});
  D.fest(() => kasten(0, WY - .12, D.boden + .8, 62, .3, 1.6, .06, '#26221d', [.5, 0, 0, 0]));      // Sockelleiste
  D.mass = {b: 2.9, h: .84, f: .66, sx: 2.72};      // große Messingschilder, in der Nahaufnahme lesbar
  const s = PLAN.map((r, j) => r.map(([name, schnitt, fn, lang = 1], i) => {const nah = j === 2 && i === 3, leder = /Werkstatt/.test(name); return D.haenge(sorte(`w1_${j}${i}`, fn, {stoff: schnitt, fein: nah ? 2 : 1, falten: !schnitt || leder ? 0 : nah ? .19 : .12, struktur: nah ? .5 : .8, naht: nah ? 1.8 : 1.5, holz: ['#4a3020', '#6b4a2e', '#2d2320'][(i * 2 + j) % 3], spiegel: !!schnitt && /jacke|kasack|weste|schurze/.test(schnitt) && (i + j) % 2 === 1}), (i - 2) * DX, (2 - j) * DZ, {schild: name, skala: lang, ruhe: .008});}));
  const weg = WEG.map(w => s[w[0]][w[1]]);
  WEG.forEach(([j, i, dx, ta, za, ze]) => {const a = s[j][i], r = Math.sign(dx), dauer = 1.2; a.abgleiten(ta, {dauer, nach: [dx, -3.9, 0]}); a.zurueck(za, {dauer: ze - za, nach: [dx, -3.9, 0], stoss: .04});
    for (const [n, v] of [[-r, .30], [r, .62]]) {const b = s[j][i + n]; if (b && !weg.includes(b)) b.stoss(ta + v, r * .022, {f: .9, d: 1.3});}});      // die Nachbarn schwingen im Luftzug nach
  const arzt = s[2][3]; arzt.stoss(3.55, .03, {f: .7, d: .8, pendel: .16}); arzt.stoss(wort('Krankenhaus'), .012, {f: .8, d: .9, pendel: .12});
  s.flat().forEach(a => {if (!weg.includes(a)) a.stoss(B('frage') - .05 + (a.x + 22) * .012, .016 + .006 * Math.sin(a.ph), {f: .75, d: .75});});      // Schlussfrage: Die Wand kommt nach der schnellen Fahrt sanft schwingend zur Ruhe
  const x = DX, q = L - .22;
  return {kamera: [
    [B('frage') + .28, -4.2, -4.8, -9, 2, 66, 100, .30, {lr: 1.06}], [wort('durch') - .1, -.8, -4.4, -1, 1.5, 56.5, 93, .30, {lr: 1.06}], [q, 0, 6.1, 0, .5, 33, 64, .30, {lr: 1.25}],
    [1.95, 0, -4.5, -1.5, 1, 56.4, 92, .30, {lr: 1.08}], [B('klinik') - .25, .9, -4.1, 2, .5, 54, 88, .30, {lr: 1.08}],
    [4.15, x - .1, -3.3, -7, 1.5, 14.2, 52, .40, {lr: 1.2, hell: .9}], [E('klinik') - .08, x + .35, -3.5, -9, 2, 12.7, 50, .40, {lr: 1.2, hell: .88}], [E('klinik') + .37, x + 15, -8.6, -22, 3, 27, 58, .30, {lr: 1.25}]],
    ereignisse: [...WEG.map(([j, i, , ta], n) => ({t: Math.max(0, ta), bis: ta + 1.2, art: 'gleiten', x: [-.3, .3, 0, -.7, .7][n], staerke: n < 2 ? 1 : .85})), {t: 3.4, bis: 4.2, art: 'fahrt', x: .3, staerke: .5}, {t: WEG[0][4], bis: WEG[4][5], art: 'gleiten_zurueck', x: 0, staerke: .9}, {t: WEG[4][5], bis: L, art: 'haken', x: 0, staerke: .8}]};
}
