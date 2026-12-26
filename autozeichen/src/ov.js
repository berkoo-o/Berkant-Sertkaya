// Textebene: nur die Daten; Schrift, Lage, Umbruch und Bewegung kommen aus ../../schrift/ (Regeln: schrift/ANLEITUNG.md). Alle Zeiten hängen an den Wörtern.
import {textebene} from '../../schrift/schrift.js'; import {B, E, im, FOLGEN, WORTE} from './zeit.js';
const START = '6 Geheimzeichen<br>an deinem Auto<small>Kennst du alle?</small>';
export const TITEL = [
  ['t', -1, B('code') - .12, START],
  ['t', B('code') + .05, im('code', 'sobald') + .1, 'Unter Plaketten<br>seit 2015'],
  ['t', im('code', 'freikratzt'), E('code') + .4, 'Nicht aus Neugier<br>freikratzen'],
  ['t', B('fuenf'), E('fuenf') + .45, 'Noch 5 Zeichen'],
  ['t', B('balken') + .05, im('balken', 'Steht') - .1, 'Zeichen 2:<br>Weißt du es?'],
  ['t', im('balken', 'neun'), E('balken') + .5, '9 Uhr =<br>September'],
  ['t', B('ms') + .05, im('ms', 'sechzig') - .25, 'Zeichen 3:<br>Reicht M+S noch?'],
  ['n', im('ms', 'sechzig'), B('reicht') - .1, '60<i class="r">€</i><small>und 1 Punkt</small>'],
  ['t', B('reicht') + .1, B('alpine') - .15, 'M+S reicht<br>nicht mehr<small>seit Oktober 2024, bei Schnee und Eis</small>'],
  ['t', B('alpine') + .1, E('alpine') + .4, 'Alpine-Symbol<br>muss drauf'],
  ['t', B('dot') + .05, im('dot', 'Zehn') - .2, 'Zeichen 4:<br>Weißt du es?'],
  ['t', im('dot', 'Zehn'), E('dot') + .4, 'Woche 10,<br>Jahr 2024'],
  ['t', B('hufeisen') + .05, im('hufeisen', 'Prüf') - .2, 'Zeichen 5:<br>Weißt du es?'],
  ['t', im('hufeisen', 'Prüf'), B('umfrage') - .1, 'Luft fehlt oder<br>System gestört'],
  ['n', im('umfrage', 'kannte'), E('umfrage') + .5, '32<i class="r">%</i><small>kannten es sicher, Umfrage 2018</small>'],
  ['t', B('pfeil') + .05, im('pfeil', 'Was') - .15, 'Das letzte<br>Zeichen'],
  ['t', im('pfeil', 'Was') + .05, B('naht') - .15, 'Was heißt<br>der Pfeil?<small>Antwort in die Kommentare</small>'],
  ['t', im('naht', 'denk') - .1, 99, START]];
// Untertitel: [Satz, erstes Wort des Teils, Text]; das Ende ergibt sich aus dem nächsten Teil oder dem Satzende
const S = [['siegel', 'Unter', 'Unter dem Siegel|auf deinem Kennzeichen'], ['siegel', 'steckt', 'steckt ein Geheimcode.'],
  ['code', 'Er', 'Er ist für die Online-Abmeldung gedacht,'], ['code', 'und', 'und sobald man ihn freikratzt,'], ['code', 'gilt', 'gilt das Kennzeichen|als ungestempelt.'],
  ['fuenf', 'Fünf', 'Fünf Zeichen kommen noch,'], ['fuenf', 'und', 'und das letzte musst du|selbst lösen.'],
  ['balken', 'Der', 'Der schwarze Balken|auf der Prüfplakette'], ['balken', 'funktioniert', 'funktioniert wie ein Stundenzeiger:'], ['balken', 'Steht', 'Steht er auf neun Uhr,'], ['balken', 'ist', 'ist dein Auto im September fällig.'],
  ['ms', 'Steht', 'Steht auf deinem Reifen|nur M+S,'], ['ms', 'kostet', 'kostet dich eine Fahrt auf Schnee'], ['ms', 'sechzig', '60 Euro und einen Punkt.'],
  ['reicht', 'Denn', 'Denn das reicht|seit Oktober 2024 nicht mehr.'], ['alpine', 'Dein', 'Dein Winterreifen braucht|diesen Berg mit der Schneeflocke.'],
  ['dot', 'Am', 'Am Ende der DOT-Nummer|steht sein Alter:'], ['dot', 'Zehn', '1024 heißt,|zehnte Woche 2024.'],
  ['hufeisen', 'Und', 'Und dieses gelbe Hufeisen heißt:'], ['hufeisen', 'Prüf', 'Prüf sofort den Reifendruck.'],
  ['umfrage', 'In', 'In einer Umfrage kannte das|nicht mal jeder dritte'], ['umfrage', 'Autohalter', 'Autohalter sicher.'],
  ['pfeil', 'Bleibt', 'Bleibt noch der kleine Pfeil|neben der Zapfsäule.'], ['pfeil', 'Was', 'Was er bedeutet,|verrate ich dir nicht.'],
  ['frage', 'Weißt', 'Weißt du es?'], ['frage', 'Schreib', 'Schreib es in die Kommentare.'], ['naht', 'Und', 'Und wenn du gleich|am Auto nachschaust,'], ['naht', 'denk', 'denk dran:']];
export const SUB = S.map(([k, w, s], i) => {const n = S[i + 1]; return [i ? im(k, w) : -.2, n && n[0] === k ? im(n[0], n[1]) - .05 : i === S.length - 1 ? 99 : E(k) + .3, s];});
const M = 'Modell vereinfacht', Q1 = `${M}, Code erfunden · Quelle: FZV, BMV`;
export const QUELLEN = [[-1, Q1], [B('balken') - .3, `${M} · Quelle: Anlage IX StVZO, ADAC`], [B('ms') - .3, `${M} · Quelle: StVZO, Bußgeldkatalog, ADAC`], [B('dot') - .3, `${M} · Quelle: ADAC`], [B('umfrage') - .3, 'Umfrage unter 1.001 Autohaltern: AutoScout24, Innofact, 2018'], [B('pfeil') - .3, M], [B('naht') + .9, Q1]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});
