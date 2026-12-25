// Titel, Untertitel, Quellen, Folgen-Blase (gemeinsame Textebene schrift/)
import {textebene} from '../../schrift/schrift.js'; import {T} from './zeit.js';
const TITEL = [
  ['t', -1, 4.34, '2027 klaut dir<br>4 Feiertage'],
  ['t', 4.60, 9.80, 'Alle 4 liegen<br>am Wochenende<small>Mehr sind es bundesweit in keinem Jahr</small>'],
  ['t', 10.10, 16.00, 'Fast 11 Monate<br>ohne Feiertag<small>bundesweit, von Montag bis Freitag</small>'],
  ['t', 16.32, 20.60, 'Dein Plan<br>für 2027'],
  ['t', 20.75, 22.50, '10 Urlaubstage'], ['n', 22.68, 25.35, '22 Tage frei<small>für nur 10 Urlaubstage</small>'],
  ['t', 25.75, 30.70, '30. März<br>bis 2. April'],
  ['t', 31.05, 33.95, '4 Urlaubstage<br>10 Tage frei'],
  ['t', 34.50, 38.20, '7. Mai und<br>10. bis 14. Mai'],
  ['t', 38.55, 41.35, '6 Urlaubstage<br>12 Tage frei'],
  ['t', 41.90, 45.60, 'Diese 10 Tage<br>einreichen'],
  ['t', 46.30, 51.90, 'Großbritannien<br>holt sie nach'],
  ['t', 52.15, 54.95, 'Deutschland<br>holt nicht nach'],
  ['t', 55.35, 59.60, 'Nachholen<br>oder so lassen?'],
  ['t', 60.00, 61.96, 'Schick es<br>deinem Team'],
  ['t', 62.10, 999, '2027 klaut dir<br>4 Feiertage']];
const SUB = [
  [4.44, 6.75, 'Der 1. Mai, der 3. Oktober'], [6.75, 9.10, 'und beide Weihnachtstage | fallen aufs Wochenende.'],
  [10.13, 11.90, 'Und nach Pfingsten kommt | unter der Woche'], [11.90, 15.20, 'fast 11 Monate lang | kein bundesweiter Feiertag mehr.'],
  [16.20, 18.80, 'Aber die Tage klaust du dir | jetzt zurück.'],
  [19.19, 21.00, 'Arbeitest du von Montag | bis Freitag,'], [21.00, 24.70, 'werden aus 10 Urlaubstagen | 22 freie Tage.'],
  [25.59, 27.98, 'Nimm zuerst die 4 Tage | nach Ostermontag,'], [27.98, 30.50, 'vom 30. März | bis zum 2. April.'],
  [31.05, 33.75, 'Damit hast du ab Karfreitag | 10 Tage frei.'],
  [34.66, 36.55, 'Im Mai nimmst du | Freitag, den 7.'], [36.55, 38.10, 'und die ganze Woche danach.'],
  [38.52, 41.20, 'Das sind ab Himmelfahrt | sogar 12 freie Tage.'],
  [42.22, 45.00, 'Reich die Tage schnell ein, | bevor es dein Team tut.'],
  [46.44, 49.45, 'In Großbritannien geht übrigens | kein Feiertag verloren.'], [49.65, 51.50, 'Dort werden sie | einfach nachgeholt.'],
  [52.15, 54.85, 'Bei uns gibt es darauf keinen | gesetzlichen Anspruch.'],
  [55.43, 56.90, 'Sollten wir das auch so machen,'], [56.90, 59.00, 'oder haben wir schon | genug Feiertage?'],
  [59.92, 61.76, 'Und sobald dein Urlaub | genehmigt ist,'], [61.76, 63.15, 'verrätst du jedem im Team:']];
const ADAC = 'ADAC, 21.08.2026 · bundesweite Feiertage';
const QUELLEN = [[-1, ADAC], [4.6, 'ADAC, 21.08.2026 · Höchstwert: eigene Rechnung'], [10.1, 'Eigene Rechnung · regionale Feiertage kommen dazu'], [16.2, 'Eigene Rechnung, Wochenenden und Feiertage mitgezählt'], [25.7, 'Deutsche Handwerks Zeitung, 10.09.2026 · eigene Rechnung'], [34.5, 'Heidelberg24, 16.12.2026 · eigene Rechnung'],
  [41.9, 'Eigene Rechnung für eine Woche von Montag bis Freitag'], [46.3, 'GOV.UK · Verlag Dr. Otto Schmidt, 11.11.2025'], [55.3, 'Stand: 25.12.2026'], [61.9, ADAC]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN: [23.45, 25.45]});
