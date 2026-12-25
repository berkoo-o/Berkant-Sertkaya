// Abschnitt 3 „Die Kliniktüren gehen wohl noch auf, aber dahinter fehlt mindestens jeder vierte Arzt“: Glasschiebetür in heller Wand, dahinter an Fliesen vier Arztkittel; auf „vierte“ gleitet der vierte ab.
import * as THREE from 'three'; import {B as K, kasten, rohr, form, M, WY, MES, STA, GUM} from './schnitt.js'; import {sorte, lade} from './kleider.js'; import {wort, B, E, s5} from './zeit.js';
import {pfeiler, rohre, leiste, ALU, CHROM, STAHL, MATT, LACK} from './teile.js'; import {V, PI} from './wand.js';
const HB = 14.6, OB = 6.6, TIEF = 4.0, X = i => (i - 1.5) * 6.3 + .3;      // halbe Türbreite, Oberkante, Tiefe des Raums dahinter
const PUTZ = {art: 'putz', f1: '#9aa3a1', f2: '#6f7f80', m: [-11.5, 1, 0, 0]}, FL = {art: 'fliesen', f1: '#93aaab', f2: '#74817f', hf: '#ffffff', m: [2.1, 2.1, 0, 0], y: TIEF};
export async function bauen(D) {
  await lade('kittel3'); const bo = D.boden;
  D.wand(-21, -HB, PUTZ); D.wand(HB, 21, PUTZ); D.wand(-HB, HB, {...PUTZ, z0: OB}); D.wand(-HB - 6, HB + 6, {...FL, z0: bo, z1: OB + 1}); D.bodenflaeche(-21, 21, {tief: TIEF, f1: '#5b5f5d', f2: '#474b4a', m: [6, 6, 0, 0]}); pfeiler(D, -21, 4, 2, {art: 'beton', f1: '#7f7d78', m: [30, 40, 20, 0]}, {messing: false});
  D.fest(() => { // Laibung, Türrahmen, Laufschiene mit Sensor, Rammschutz, Sockel
    const a = '#9fa6a9'; for (const s of [-1, 1]) {kasten(s * (HB + .1), WY + TIEF / 2, (OB + bo) / 2, .2, TIEF, OB - bo, .03, '#c4cccb', MATT); kasten(s * (HB + .35), WY - .12, (OB + bo) / 2, .7, .5, OB - bo + .6, .08, a, ALU);} kasten(0, WY + TIEF / 2, OB + .1, 2 * HB, TIEF, .2, .03, '#c4cccb', MATT); kasten(0, WY - .35, OB + .75, 2 * HB + 1.4, .95, 1.5, .14, a, ALU); kasten(0, WY - .92, OB + .35, 2.2, .3, .46, .1, '#22262a', LACK); kasten(0, WY - .02, OB + .02, 2 * HB, .3, .12, .02, '#5b6265', ALU);
    kasten(0, WY - .15, bo + .05, 2 * HB, 1.6, .1, .03, '#6d7376', ALU); kasten(0, -6.5, bo + .07, 24, 9, .12, .04, '#26282a', [.95, 0, 1, .6]); for (const [x0, x1] of [[-19, -HB - .7], [HB + .7, 21]]) {kasten((x0 + x1) / 2, WY - .2, -11.5, x1 - x0, .4, .9, .1, '#5a6c70', MATT); kasten((x0 + x1) / 2, WY - .1, bo + .5, x1 - x0, .22, 1, .04, '#4b5254', MATT);}});
  // Leuchtband an der Decke des Raums und Schild über der Tür
  const band = D.leuchte(new THREE.BoxGeometry(2 * HB - 3, .5, .12), '#f4fbff', M(0, WY + 1.4, OB - .05)); const li = D.licht({x: 0, z: -3, r: 13, c: '#e4f1ff', k: .55});
  D.fest(() => kasten(0, WY - .3, OB + 3.5, 11.4, .6, 2.5, .12, '#d5d9d8', ALU)); D.bild(11, 2.1, (g, w, h) => {g.fillStyle = '#f5f8f7'; g.fillRect(0, 0, w, h); g.fillStyle = '#1e4f5c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `600 ${h * .68}px "Inter Tight"`; g.letterSpacing = h * .06 + 'px'; g.fillText('KLINIK', w / 2, h * .54);}, M(0, WY - .61, OB + 3.5), {glut: .30, rauh: .5});
  // vier gleiche Arztkittel an der Fliesenwand
  const so = sorte('w3_kittel', k => K.kittel(k, false, '#cdd0cd'), {stoff: 'kittel3', fein: 1, holz: '#6b4a2e'}), st = [0, 1, 2, 3].map(i => D.haenge(so, X(i), 1.2, {y: TIEF, schild: undefined, ruhe: .006})), tv = wort('vierte') - .1;
  st[3].abgleiten(tv, {dauer: 1.15, nach: [25, -8.4, 0]}); st[2].stoss(tv + .4, .03, {f: .9});
  // zwei Türflügel mit Glas, Rahmen und Punktband
  const fluegel = [-1, 1].map(s => {const b = HB + .1, h = OB - bo - .1, g = D.teil(() => {const a = '#aab1b4'; for (const [x, w] of [[-b / 2 + .3, .6], [b / 2 - .3, .6]]) kasten(x, 0, 0, w, .42, h, .08, a, ALU); for (const [z, q] of [[h / 2 - .35, .7], [-h / 2 + .6, 1.2]]) kasten(0, 0, z, b - 1.1, .42, q, .08, a, ALU); rohr([[-s * (b / 2 - 1.3), -.3, -3], [-s * (b / 2 - 1.3), -.55, -2.7], [-s * (b / 2 - 1.3), -.55, 2.7], [-s * (b / 2 - 1.3), -.3, 3]], .16, STAHL, STA, {n: 14});});
    D.glas(new THREE.BoxGeometry(b - 1.1, .12, h - 1.8), M(0, 0, .25), {eltern: g, deck: .13, spiegel: 2.2}); D.bild(b - 1.2, 1.5, (c, w, h, k) => {c.clearRect(0, 0, w, h); c.fillStyle = 'rgba(238,246,246,.85)'; for (let j = 0; j < 3; j++) for (let x = k * .3; x < w; x += k * .55) {c.beginPath(); c.arc(x + (j % 2) * k * .27, h * (.2 + j * .3), k * .11, 0, 7); c.fill();}}, M(0, -.08, 1.2), {eltern: g, durchsichtig: true, px: 40}); g.position.set(s * HB / 2, WY + .42, (OB + bo) / 2); return g;});
  const ta = wort('gehen') - .22, te = wort('auf') + .42;
  return {stelle(t) {const u = s5(ta, te, t); fluegel.forEach((g, i) => {g.position.x = (i ? 1 : -1) * (HB / 2 + u * (HB - .5));}); band.an(.75 + .5 * u); li.an = .45 + .55 * u;},
    kamera: [[B('aerzte') + .36, -5, -3.0, -8, 1.5, 34.5, 84, .3, {lr: 1.1}], [wort('auf') + .25, -.8, -2.4, -4, 1.5, 32, 80, .3, {lr: 1.1}], [wort('jeder', 2), 1.0, -1.2, 2, 1.5, 29.2, 76, .3, {lr: 1.15, y: 1.5}], [E('aerzte') + .05, 2.6, -1.1, 3, 1.5, 28.8, 74, .3, {lr: 1.15, y: 1.5}]],
    ereignisse: [{t: ta, bis: te, art: 'schiebetuer', x: 0, staerke: 1}, {t: tv, bis: tv + 1.15, art: 'gleiten', x: .4, staerke: .8}]};
}
