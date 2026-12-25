// Abschnitt 1 (Beginn und Schluss): Sichtbetonwand mit genau 25 Haken (5 × 5). Gleich zu Beginn gleiten fünf Stücke ab, am Ende kehren sie an ihre Haken zurück (nahtloser Loop).
import {B as K, BW, LE, M, form, kasten, helm, muetze, ranzen, wo} from './schnitt.js'; import {sorte, lade} from './kleider.js'; import {WY} from './schnitt.js'; import {wort, B, E, L} from './zeit.js';
export const DX = 10.6, DZ = 9.3;
// [Schild, Schnitt, Bau, Länge (Faktor)]; in jeder Reihe und Spalte fehlt später genau eines (Reihe, Spalte): (0,4) (1,1) (2,0) (3,3) (4,2)
const PLAN = [
  [['Feuerwehr', 'jacke2', k => K.feuer(k)], ['Backstube', 'schurze', k => K.schurze(k, '#b5a68b', BW, '#5d3d25'), .92], ['OP-Saal', 'kasack2', k => K.kasack(k, '#566f63')], ['Kanzlei', 'sakko', k => K.sakko(k, '#4a4640', '#26405a')], ['Labor', 'kittel2', k => K.kittel(k, false, '#c3c8c9'), .86]],
  [['Baustelle', 'weste', k => {K.weste(k); helm('#e9e7e0');}], ['Handwerk', 'jacke2', k => K.werk(k)], ['Busfahrt', 'jacke', k => K.bus(k)], ['Werkstatt', 'schurze2', k => K.schurze(k, '#4b3020', [.52, 0, 3, 1], '#241812'), .94], ['Reinigung', 'reinig', k => K.reinig(k, '#5f7f93'), .94]],
  [['Küche', 'jacke', k => K.koch(k)], ['Bank', 'sakko', k => K.sakko(k)], ['Pflege', 'kasack', k => K.kasack(k, '#3f5e60')], ['Arztpraxis', 'kittel', k => K.kittel(k), .87], ['Gericht', 'robe', k => K.robe(k), .84]],
  [['Gartenbau', 'jacke2', k => K.werk(k, '#4d5740', '#23271f')], ['Lager', 'weste', k => K.weste(k, '#c4ab35', '#7d6d20')], ['Schule', null, () => ranzen()], ['Post', 'jacke', k => K.werk(k, '#8f7440', '#26282c')], ['Spedition', 'blouson', k => K.fahrer(k, '#5d6168')]],
  [['Café', 'schurze', k => K.schurze(k, '#2f3f39', BW, '#5d3d25'), .92], ['Büro', 'mantel', k => K.mantel(k, '#6b5c4a'), .72], ['Pflege', 'kasack2', k => K.kasack(k, '#5b3540')], ['Feuerwehr', 'jacke2', k => {K.feuer(k, '#2a2620'); helm('#d9d6c6', '#a8483c');}], ['Arztpraxis', 'kittel2', k => K.kittel(k, false), .86]]];
const WEG = [[0, 4, 17], [1, 1, -27], [2, 0, -17], [3, 3, 27], [4, 2, 36]];
export async function bauen(D) {
  await Promise.all([...new Set(PLAN.flat().map(p => p[1]).filter(Boolean))].map(lade));
  D.wand(-31, 31, {art: 'beton', m: [DX, 2 * DZ, 7.35, 0]}); D.bodenflaeche(-31, 31, {f1: '#3a342d', f2: '#28241f'});
  D.fest(() => kasten(0, WY - .12, D.boden + .8, 62, .3, 1.6, .06, '#26221d', [.5, 0, 0, 0]));      // Sockelleiste
  const s = PLAN.map((r, j) => r.map(([name, schnitt, fn, lang = 1], i) => D.haenge(sorte(`w1_${j}${i}`, fn, {stoff: schnitt, fein: j === 2 && i === 3 ? 2 : 1, holz: ['#4a3020', '#6b4a2e', '#2d2320'][(i * 2 + j) % 3], spiegel: !!schnitt && /jacke|kasack|weste|schurze/.test(schnitt) && (i + j) % 2 === 1}), (i - 2) * DX, (2 - j) * DZ, {schild: name, skala: lang, ruhe: .008})));
  // Hauptbewegung am Anfang: fünf Stücke gleiten fast gleichzeitig ab; am Ende kommen sie auf demselben Weg zurück
  WEG.forEach(([j, i, dx], q) => {const a = s[j][i], ta = .1 + q * .035; a.abgleiten(ta, {dauer: 1.0, nach: [dx, -3.9, 0]}); a.zurueck(wort('stell') - .06 + q * .03, {dauer: L - .17 - (wort('stell') - .06) - .12, nach: [dx, -3.9, 0], stoss: .045});
    for (const [n, v] of [[-1, .35], [1, .55]]) {const b = s[j][i + Math.sign(dx) * (n > 0 ? 1 : 0) + (n < 0 ? -Math.sign(dx) : 0)]; if (b && !WEG.some(w => s[w[0]][w[1]] === b)) b.stoss(ta + v, Math.sign(dx) * .022, {f: .9, d: 1.3});}});
  const arzt = s[2][3]; arzt.stoss(3.55, .03, {f: .7, d: .8, pendel: .16}); arzt.stoss(wort('Krankenhaus'), .012, {f: .8, d: .9, pendel: .12});
  const x = DX;
  return {kamera: [
    [wort('durch') - .1, -3.2, -4.6, -4, 2, 60, 96, .30, {lr: 1.06}], [0, -.5, -4.6, -1.4, 1, 56.2, 92, .30, {lr: 1.06}], [1.9, .6, -4.5, .8, .5, 55.2, 90, .30, {lr: 1.04}], [B('klinik') - .15, 2.4, -4.2, 1.5, .5, 51, 85, .32],
    [4.15, x - .1, -3.3, -7, 1.5, 14.2, 52, .40, {lr: 1.2, hell: .84}], [E('klinik') - .08, x + .35, -3.5, -9, 2, 12.7, 50, .40, {lr: 1.2, hell: .82}], [E('klinik') + .37, x + 15, -8.6, -22, 3, 27, 58, .30, {lr: 1.25}]],
    ereignisse: [{t: .1, bis: 1.2, art: 'gleiten', x: 0, staerke: 1}, {t: 3.4, bis: 4.2, art: 'fahrt', x: .3, staerke: .5}, {t: wort('stell'), bis: L - .15, art: 'gleiten_zurueck', x: 0, staerke: .9}, {t: L - .17, bis: L, art: 'haken', x: 0, staerke: .8}]};
}
