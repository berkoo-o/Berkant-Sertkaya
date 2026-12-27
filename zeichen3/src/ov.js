// Textebene: nur die Daten; Schrift, Lage, Umbruch und Bewegung kommen aus ../../schrift/ (Regeln: schrift/ANLEITUNG.md). Alle Zeiten hängen an den Wörtern.
import {textebene} from '../../schrift/schrift.js'; import {B, E, im, FOLGEN, WORTE} from './zeit.js';
const START = 'Kennst du alle<br>6 Zeichen?<small>Eins musst du selbst lösen</small>';
export const TITEL = [
  ['t', -1, B('klasse') - .15, START],
  ['t', B('klasse') + .05, E('klasse') + .55, 'Klasse 50<br>oder 90<small>links bei Gegenverkehr, rechts allein</small>'],
  ['t', B('fuenf'), E('fuenf') + .5, 'Noch 5 Zeichen'],
  ['t', B('pfosten') + .45, im('pfosten', 'Rechteck') - .1, 'Zeichen 2:<br>Weißt du es?'],
  ['t', im('pfosten', 'Rechteck'), im('pfosten', 'zwei') - .1, 'Rechteck =<br>rechter Rand'],
  ['t', im('pfosten', 'zwei') + .05, E('pfosten') + .5, 'Zwei Punkte =<br>linker Rand'],
  ['t', B('laster') + .05, B('komm') - .1, 'Zeichen 3:<br>Was heißt das A?'],
  ['t', B('komm') + .05, E('komm') + .5, 'Schreib es in<br>die Kommentare'],
  ['t', B('blau') + .05, im('blau', 'Wild') - .1, 'Zeichen 4:<br>Weißt du es?'],
  ['t', im('blau', 'Wild'), im('studien', 'fanden') - .1, 'Gegen<br>Wildunfälle'],
  ['t', im('studien', 'keine'), E('studien') + .6, 'Wirkung nicht<br>nachweisbar'],
  ['t', B('bake') + .05, im('bake', 'Fallen') - .1, 'Zeichen 5:<br>Weißt du es?'],
  ['t', im('bake', 'Fallen') + .05, E('bake') + .5, 'Links unten =<br>links vorbei'],
  ['t', B('dach') + .05, im('dach', 'Kontrolle') - .1, 'Zeichen 6:<br>Weißt du es?'],
  ['t', im('dach', 'Kontrolle'), im('dach', 'Hier') - .1, 'Aus der Luft<br>zu sehen'],
  ['t', im('dach', 'Hier') + .05, E('dach') + .6, 'Hier verläuft<br>eine Gasleitung'],
  ['t', B('frage'), B('naht') - .15, 'Was heißt<br>das A?<small>Antwort in die Kommentare</small>'],
  ['t', im('naht', 'gleich'), 99, START]];
// Untertitel: [Satz, erstes Wort des Teils, Text]; das Ende ergibt sich aus dem nächsten Teil oder dem Satzende
const S = [['panzer', 'Dieses', 'Dieses gelbe Schild gilt|nicht für dich,'], ['panzer', 'sondern', 'sondern für Panzer.'],
  ['klasse', 'Es', 'Es zeigt, bis zu welcher|Lastenklasse'], ['klasse', 'sie', 'sie über die Brücke dürfen.'],
  ['fuenf', 'Fünf', 'Fünf Zeichen kommen noch,'], ['fuenf', 'und', 'und eins musst du|selbst lösen.'],
  ['pfosten', 'Im', 'Im Nebel helfen dir|die Leitpfosten:'], ['pfosten', 'Ein', 'Ein Rechteck heißt|rechter Fahrbahnrand,'], ['pfosten', 'zwei', 'zwei Punkte übereinander|heißen linker.'],
  ['laster', 'Und', 'Und was heißt das A|auf diesem Laster?'], ['laster', 'Das', 'Das verrate ich dir nicht.'], ['komm', 'Schreib', 'Schreib es in die Kommentare.'],
  ['blau', 'Diese', 'Diese blauen Reflektoren'], ['blau', 'sollen', 'sollen Wild|von der Straße fernhalten.'], ['studien', 'Mehrere', 'Mehrere große Studien'], ['studien', 'fanden', 'fanden aber keine|nachweisbare Wirkung.'],
  ['bake', 'An', 'An der Baustelle zeigen|die Streifen den Weg:'], ['bake', 'Fallen', 'Fallen sie nach links unten ab,'], ['bake', 'fährst', 'fährst du links vorbei.'],
  ['dach', 'Und', 'Und dieses kleine Dach'], ['dach', 'ist', 'ist für die Kontrolle|aus der Luft gedacht:'], ['dach', 'Hier', 'Hier verläuft|eine Gasleitung.'],
  ['frage', 'Also', 'Also, weißt du,|was das A bedeutet?'], ['naht', 'Und', 'Und falls dir gleich'], ['naht', 'etwas', 'etwas Schweres entgegenkommt:']];
export const SUB = S.map(([k, w, s], i) => {const n = S[i + 1]; return [i ? im(k, w) : -.2, n && n[0] === k ? im(n[0], n[1]) - .05 : i === S.length - 1 ? 99 : E(k) + .3, s];});
const M = 'Modell vereinfacht', Q1 = `${M} · Quelle: MIZ-Richtlinien, BASt`;
export const QUELLEN = [[-1, Q1], [B('pfosten') - .3, `${M} · Quelle: StVO, Anlage 4`], [B('laster') - .3, M], [B('blau') - .3, `${M} · Quelle: UDV, BASt, FVA Baden-Württemberg`], [B('bake') - .3, `${M} · Quelle: VwV-StVO, RSA 21`], [B('dach') - .3, `${M} · Quelle: GasHDrLtgV, ONTRAS`], [B('frage') - .3, M], [B('naht') + .6, Q1]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});
