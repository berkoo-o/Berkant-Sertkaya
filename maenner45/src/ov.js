// Titel, Untertitel, Quellen (gemeinsame Textebene schrift/). Nur YouTube: keine Folgen-Blase
import {textebene} from '../../schrift/schrift.js';
const UNTEN = (oben, unten) => `<span style="visibility:hidden">${oben}</span><br>${unten}`; // zweite Zeile wechselt, die erste bleibt stehen
const MJ = 'Männer unter 45:', MA = 'Männer ab 45:', FJ = 'Frauen unter 45:', FA = 'Frauen ab 45:', B59 = 'Bis 59 Jahre:', A70 = 'Ab 70 Jahren:';
const TITEL = [
  ['t', -1, 3.46, 'Bundestagswahl,<br>nur Männer ab 45'],
  ['t', 3.78, 9.96, 'Keine Umfrage,<br>echte Stimmzettel'],
  ['t', 10.24, 15.96, MA], ['t', 10.32, 11.02, UNTEN(MA, 'Wer liegt vorn?')], ['t', 11.22, 15.96, UNTEN(MA, 'Union vorn')],
  ['t', 16.24, 20.04, 'Drei Parteien<br>unter 5 %'],
  ['t', 20.36, 27.10, MJ], ['t', 20.44, 24.36, UNTEN(MJ, 'Wer liegt vorn?')], ['t', 24.56, 27.10, UNTEN(MJ, 'AfD vorn')],
  ['t', 27.42, 31.60, FJ], ['t', 27.50, 28.76, UNTEN(FJ, 'Wer liegt vorn?')], ['t', 28.96, 31.60, UNTEN(FJ, 'Linke knapp vorn')],
  ['t', 31.90, 34.94, FA], ['t', 31.98, 33.24, UNTEN(FA, 'Wer liegt vorn?')], ['t', 33.44, 34.94, UNTEN(FA, 'Union vorn')],
  ['t', 35.24, 38.10, '4 Gruppen,<br>3 Sieger'],
  ['t', 38.42, 41.28, 'Die Überraschung:<br>Männer ab 45'],
  ['t', 41.58, 46.96, B59], ['t', 44.10, 46.96, UNTEN(B59, 'Kopf an Kopf')],
  ['t', 47.28, 51.62, A70], ['t', 47.36, 49.22, UNTEN(A70, 'Und jetzt?')], ['t', 49.42, 51.62, UNTEN(A70, 'Union weit vorn')],
  ['t', 51.92, 55.36, 'Von 100 Wählern<br>sind 66 ab 45'],
  ['t', 55.72, 58.40, 'Welche Gruppe<br>ist deine?'],
  ['t', 58.86, 999, 'Bundestagswahl,<br>nur Männer ab 45']];
const SUB = [
  [-1, 3.30, 'Was wäre, wenn nur Männer | ab 45 gewählt hätten?'],
  [3.91, 5.10, 'Das ist keine Umfrage.'], [5.34, 7.28, 'Die Antwort steckt | in echten Stimmzetteln'], [7.28, 9.60, 'der Bundestagswahl 2025.'],
  [10.08, 12.40, 'Die Union käme | auf 34 Prozent,'], [12.40, 15.90, 'die AfD auf 23 | und die SPD auf 17.'],
  [16.30, 19.80, 'Linke, FDP und BSW | blieben unter 5 Prozent.'],
  [20.40, 23.30, 'Und wer lag bei Männern | unter 45 vorn?'], [23.77, 26.85, 'Dort führte die AfD, | mit 28 Prozent.'],
  [27.30, 28.57, 'Bei Frauen in diesem Alter'], [28.57, 31.15, 'lag die Linke knapp vorn, | mit 19 Prozent.'],
  [31.62, 34.25, 'Und bei Frauen ab 45 | wieder die Union.'],
  [34.81, 37.55, 'Vier Gruppen ergeben also | drei verschiedene Sieger.'],
  [38.15, 41.25, 'Am meisten überraschen aber | die Männer ab 45 selbst.'],
  [41.56, 45.21, 'Bis 59 lagen AfD und Union | fast gleichauf,'], [45.21, 46.90, 'beide bei rund 30 Prozent.'],
  [47.32, 49.25, 'Ab 70 führte die Union dagegen'], [49.25, 51.30, 'mit 41 zu 14.'],
  [51.58, 53.58, 'Und fast zwei von drei Stimmen'], [53.58, 55.45, 'kamen von Menschen ab 45.'],
  [56.05, 57.80, 'Hat deine Gruppe | so gewählt wie du?'],
  [58.51, 99, 'Und beim nächsten Familienessen | kannst du ja mal fragen:']];
const Q = 'Bundeswahlleiterin, Wahlstatistik 2025 · eigene Rechnung';
const QUELLEN = [[-1, Q], [3.7, 'Repräsentative Wahlstatistik 2025, Stichprobe, hochgerechnet'], [10.2, Q], [41.4, 'Bundeswahlleiterin, Wahlstatistik 2025 · nur größere Parteien'], [52.0, 'Bundeswahlleiterin, Wahlstatistik 2025 · 1 Figur = 1 % der Wähler'], [55.6, Q]];
export const setOv = textebene({TITEL, SUB, QUELLEN});
