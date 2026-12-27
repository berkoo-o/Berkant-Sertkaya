// Titel, Untertitel, Quellen, Folgen-Blase (gemeinsame Textebene schrift/). Texte und Quellenzeilen wörtlich aus dem Drehbuch. Titel wechseln nur in Pausen der Hauptbewegung.
import {textebene} from '../../schrift/schrift.js'; import {T} from './zeit.js';
const HOOK = 'Resturlaub weg?<br>Nicht so schnell', HSUB = 'Silvester will dir | deinen Resturlaub klauen.', HQ = 'Beispiel: 20 Tage Anspruch, 15 genommen · Stand 27.12.2026';
const TITEL = [
  ['t', -1, 4.95, HOOK],
  ['t', 5.20, 8.55, '5 Tage kommen<br>2027 obendrauf'],
  ['t', 9.05, 12.80, 'So klingt eine<br>klare Warnung'],
  ['t', 13.00, 15.95, 'Merkblatt reicht<br>meist nicht'],
  ['t', 16.25, 22.35, 'Suchwort: Urlaub<br>Auch Post prüfen'],
  ['t', 23.60, 27.55, 'Beweislast: Chef,<br>nicht du'],
  ['t', 27.90, 31.95, '5 Tage pro Woche:<br>20 gesetzlich'],
  ['t', 32.15, 35.20, 'Teilzeit: Tage<br>pro Woche mal 4'],
  ['t', 35.45, 40.15, 'Reststand mit<br>Datum sichern'],
  ['t', 42.20, 44.65, 'Und wie viele<br>Tage sind offen?'],
  ['t', 44.90, 47.02, 'Neue Frist dann:<br>31.12.2027'],
  ['t', 47.22, 999, HOOK]];
const SUB = [
  [0, 3.10, HSUB],
  [3.20, 4.87, 'Doch ohne klare Warnung | vom Chef'], [4.87, 6.55, 'behältst du deinen | gesetzlichen Urlaub'], [6.55, 8.25, 'in der Regel auch | im neuen Jahr.'],
  [8.94, 10.00, 'Klar ist die Warnung,'], [10.00, 11.80, 'wenn er deine | Urlaubstage nennt,'], [11.80, 13.60, 'dich auffordert, | sie zu nehmen,'], [13.60, 15.45, 'und sagt, | dass sie sonst verfallen.'],
  [16.20, 17.78, 'Durchsuch also heute noch | deine Mails'], [17.78, 19.25, 'bis zurück zum Januar,'], [19.29, 21.75, 'denn auch eine Warnung | von damals kann reichen.'],
  [22.40, 23.35, 'Du findest nichts?'], [23.56, 25.53, 'Dann muss im Streitfall | dein Chef beweisen,'], [25.53, 26.90, 'dass er dich gewarnt hat.'],
  [27.53, 29.40, 'Zähl danach | deine genommenen Tage:'], [29.54, 32.68, 'Bei einer Fünftagewoche sind | die ersten 20 gesetzlich,'], [32.68, 35.00, 'über alles Weitere | entscheidet dein Vertrag.'],
  [35.62, 37.50, 'Und fotografier | deinen Urlaubsstand,'], [37.50, 39.75, 'damit du die offenen Tage | belegen kannst.'],
  [40.28, 44.10, 'Hat dein Chef dich dieses Jahr | gewarnt, ja oder nein?'],
  [44.23, 45.74, 'Und holt er die Warnung | im neuen Jahr'], [45.74, 46.74, 'rechtzeitig nach,'], [46.74, 47.50, 'heißt es wieder:'], [47.82, 99, HSUB]];
const QUELLEN = [[-1, HQ], [4.0, 'BAG 9 AZR 423/16 · Eigene Regeln: lange Krankheit, Beamte'], [8.9, 'Muster, keine feste Form · BAG 9 AZR 423/16, Rn. 39 bis 42'], [16.2, 'BAG 9 AZR 423/16, Rn. 41 und 42'], [22.4, 'BAG 9 AZR 423/16, Rn. 40'],
  [27.8, '§ 3 BUrlG · BAG 9 AZR 353/21 · wenn nichts anderes festgelegt ist'], [35.5, 'Praktischer Rat · Allgemeine Information, keine Rechtsberatung'], [40.6, 'Allgemeine Information, keine Rechtsberatung · Stand 27.12.2026'], [44.8, 'Im Regelfall, wenn du sie nicht nimmst · BAG 9 AZR 423/16, Rn. 44'], [47.25, HQ]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN: T.folgen});
