// Textebene: nur die Daten; Schrift, Lage, Umbruch und Bewegung kommen aus ../../schrift/. Alle Zeiten hängen an den Wörtern.
import {textebene} from '../../schrift/schrift.js'; import {B, E, im, FOLGEN, WORTE, ss} from './zeit.js';
// Kästchen F3 (rot) und F2 (grün) wie auf den Etiketten der Raketen; das q im Klassennamen sagt schrift.js, dass die Zeile mit einem Bild beginnt
document.head.insertAdjacentHTML('beforeend', '<style>.t i.fq{display:inline-block;font-style:normal;color:#fff;background:#C1121C;border-radius:.15em;padding:0 .13em 0 .12em;line-height:.98em;box-shadow:inset 0 0 0 .025em rgba(255,255,255,.55)}.t i.fq.gr{background:#0c7d3d;font-weight:800;border-radius:.2em;padding:0 .18em;line-height:1.14em;margin-right:.1em}</style>');
const START = 'Kennst du alle<br>6 Zeichen?<small>Eins musst du selbst lösen</small>';
export const TITEL = [
  ['t', -1, im('rakete', 'denn') - .1, START],
  ['t', im('rakete', 'denn') + .1, B('erlaubnis') - .1, 'F2 oder F3?<small>Eine Ziffer macht den Unterschied</small>'],
  ['t', B('erlaubnis') + .05, B('fuenf') - .1, '<i class="fq">F3</i> nur mit<br>Erlaubnis<small><i class="fq gr">F2</i> wie hier: an Silvester ohne</small>'],
  ['t', B('fuenf'), E('fuenf') + .4, 'Noch 5 Zeichen'],
  ['t', B('ziffern') + .05, im('ziffern', 'Null') - .1, 'Zeichen 2:<br>Weißt du es?'],
  ['t', im('ziffern', 'Null'), B('andere') - .15, '0589 = BAM<small>Bundesanstalt für Materialforschung<br>und -prüfung</small>'],
  ['t', B('andere') + .05, B('fehlt') - .1, 'Andere Nummer?<small>Prüfstellen aus der EU gelten auch</small>'],
  ['t', B('fehlt') + .05, E('fehlt') + .4, 'Nummer und CE:<br>Beides muss drauf'],
  ['t', B('nem') + .05, B('komm') - .1, 'Zeichen 3:<br>Was heißt NEM?'],
  ['t', B('komm') + .05, E('komm') + .5, 'Schreib es in<br>die Kommentare'],
  ['t', B('p1') - .05, im('p1', 'nicht') - .05, 'Zeichen 4:<br>Was heißt P1?'],
  ['t', im('p1', 'nicht') + .05, im('p1', 'Pyrotechnik') - .1, 'P1 ist kein<br>Silvesterböller'],
  ['t', im('p1', 'Pyrotechnik') + .05, im('p1', 'Airbags') + .72, 'P1 = Technik<small>zum Beispiel für Airbags</small>'],
  ['t', B('karton') + .05, im('karton', 'Explosionsgefahr') - .1, 'Zeichen 5:<br>Weißt du es?'],
  ['t', im('karton', 'Explosionsgefahr') + .05, E('karton') + .2, '1.4 = geringe<br>Gefahr<small>Das heißt nicht: ungefährlich</small>'],
  ['t', B('abstand') + .05, im('abstand', 'acht') - .1, 'Zeichen 6:<br>Hältst du das ein?'],
  ['t', im('abstand', 'acht'), B('frage') - .15, 'Mindestens 8 m<small>beim Zünden von F2</small>'],
  ['t', B('frage'), B('naht') - .15, 'Was heißt NEM?<small>Antwort in die Kommentare</small>'],
  ['t', im('naht', 'egal') + .2, 99, START]];
// Untertitel: [Satz, erstes Wort des Teils, Text]; das Ende ergibt sich aus dem nächsten Teil oder dem Satzende
const S = [['rakete', 'Diese', 'Diese Rakete|darfst du nicht zünden,'], ['rakete', 'denn', 'denn auf ihr steht|F3 statt F2.'], ['erlaubnis', 'Dafür', 'Dafür brauchst du|in Deutschland eine Erlaubnis.'],
  ['fuenf', 'Fünf', 'Fünf Zeichen kommen noch,'], ['fuenf', 'und', 'und eins musst du|selbst lösen.'],
  ['ziffern', 'Die', 'Die ersten vier Ziffern|hier verraten,'], ['ziffern', 'wer', 'wer das Feuerwerk|geprüft hat:'], ['ziffern', 'Null', '0589 ist die|Bundesanstalt BAM.'], ['andere', 'Andere', 'Andere Prüfnummern|aus der EU gelten aber auch.'],
  ['fehlt', 'Fehlt', 'Fehlt die Registriernummer|oder das CE-Zeichen,'], ['fehlt', 'lass', 'lass die Finger davon.'], ['nem', 'Und', 'Und was bedeutet NEM?'], ['komm', 'Das', 'Das verrate ich dir nicht,'], ['komm', 'schreib', 'schreib es in|die Kommentare.'],
  ['p1', 'Mit', 'Mit P1 darfst du|nicht böllern,'], ['p1', 'denn', 'denn das ist Pyrotechnik|für technische Zwecke,'], ['p1', 'zum', 'zum Beispiel für Airbags.'],
  ['karton', 'Die', 'Die 1.4 am Versandkarton heißt:'], ['karton', 'Explosionsgefahr', 'Die Explosionsgefahr|ist gering,'], ['karton', 'und', 'und geht etwas hoch,'], ['karton', 'bleibt', 'bleibt die Wirkung weitgehend|auf das Paket beschränkt.'],
  ['abstand', 'Und', 'Und beim Zünden gilt für F2:'], ['abstand', 'mindestens', 'mindestens acht Meter Abstand.'], ['frage', 'Also', 'Also, weißt du,|was NEM bedeutet?'], ['naht', 'Und', 'Und egal, wie harmlos|sie aussieht:']];
export const SUB = S.map(([k, w, s], i) => {const n = S[i + 1]; return [i ? im(k, w) + (w === 'Die' && k === 'karton' ? .14 : 0) : -.2, n && n[0] === k ? im(n[0], n[1]) - .05 : i === S.length - 1 ? 99 : E(k) + (k === 'p1' ? .2 : .3), s];});      // vor und nach dem weißen Airbag etwas knapper, damit keine weiße Schrift auf dem hellen Stoff steht
const M = 'Modell vereinfacht';
export const QUELLEN = [[-1, `${M} · Quelle: Zoll, 1. SprengV`], [B('ziffern') - .3, `${M} · Quelle: BAM, SprengG`], [B('nem') - .3, M], [B('p1') - .3, `${M} · Quelle: BAM, SprengG`], [B('karton') - .3, `${M} · Quelle: BMV, BAM`], [B('abstand') - .3, `${M} · Quelle: BAM`], [B('frage') - .3, M], [B('naht') + .6, `${M} · Quelle: Zoll, 1. SprengV`]];
const ebene = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE}), $ = i => document.getElementById(i), stark = ['--oben', '--unten'].map(n => parseFloat(getComputedStyle(document.body).getPropertyValue(n)) || .66);
// Der Airbag füllt das Bild weiß: solange gehen beide Verläufe und die Quellenzeile weg, mit dem fallenden Tuch kommen sie von oben nach unten wieder
const voll = im('p1', 'Airbags') + .92, frei = B('karton'), weg = (t, a, b) => t < a ? 1 - ss(voll - .28, voll, t) : ss(a, b, t);
export const weiss = t => 1 - weg(t, frei - .05, frei + .22);
export const setOv = t => {ebene(t); if (t < voll - .4 || t > frei + 1) {for (const n of ['--oben', '--unten']) $('shade').style.removeProperty(n); return;}
  const o = 1 - weiss(t), u = weg(t, frei - .08, frei + .20); $('shade').style.setProperty('--oben', (stark[0] * o).toFixed(4)); $('shade').style.setProperty('--unten', (stark[1] * u).toFixed(4)); $('src').style.opacity *= u;};
