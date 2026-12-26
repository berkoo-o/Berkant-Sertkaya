// Titel, Untertitel, Quellen, Folgen-Blase beider NATO-Filme (gemeinsame Textebene schrift/)
import {textebene} from '../../schrift/schrift.js';
const UNTEN = (oben, unten) => `<span style="visibility:hidden">${oben}</span><br>${unten}`, US = 'US-Stützpunkte:'; // zweite Zeile wechselt, die erste bleibt stehen
const TITEL = [
  ['t', -1, 3.40, 'Deutschland<br>ohne NATO?'],
  ['t', 3.72, 6.74, 'Kündigung nach<br>Washington'],
  ['t', 7.24, 9.74, 'Ohne Votum des<br>Bundestags?<small>nach herrschender Meinung, nie entschieden</small>'],
  ['t', 10.30, 14.56, '0 Austritte<br>seit 1949'],
  ['t', 14.92, 17.24, 'Noch 1 Jahr<br>Mitglied'],
  ['t', 17.54, 22.20, 'Artikel 5<br>fiele weg'],
  ['t', 22.52, 27.10, 'EU-Beistand<br>bliebe'],
  ['t', 27.42, 34.64, US], ['t', 27.50, 29.16, UNTEN(US, 'Sofort weg?')], ['t', 29.36, 31.06, UNTEN(US, 'Nicht automatisch')], ['t', 31.26, 34.64, UNTEN(US, '2 Jahre Frist')],
  ['n', 35.24, 39.92, '10 €<small>pro Kopf und Jahr in die NATO-Kassen</small>'],
  ['n', 40.22, 43.06, '1.700 €<small>pro Kopf und Jahr für die Bundeswehr</small>'],
  ['t', 43.38, 45.62, 'Raus:<br>1 Schreiben'],
  ['t', 45.84, 49.68, 'Zurück:<br>31-mal Ja'],
  ['t', 50.00, 53.28, 'Dafür:<br>freier entscheiden'],
  ['t', 53.58, 56.92, 'Dagegen:<br>weniger Schutz'],
  ['t', 57.28, 60.36, 'Was wäre dir<br>lieber?'],
  ['t', 60.62, 999, 'Deutschland<br>ohne NATO?']];
const SUB = [
  [-1, 3.30, 'Was wäre, wenn Deutschland | aus der NATO austritt?'],
  [3.81, 6.74, 'Rechtlich würde ein einziges | Schreiben nach Washington genügen.'],
  [7.32, 9.74, 'Der Bundestag müsste wohl | nicht einmal darüber abstimmen.'],
  [10.35, 12.68, 'Trotzdem ist in über 75 Jahren'], [12.68, 14.50, 'noch nie ein Land ausgetreten.'],
  [15.09, 17.10, 'Ein Jahr lang bliebe Deutschland | noch Mitglied.'],
  [17.67, 19.40, 'Dann fiele Artikel 5 weg:'], [19.49, 22.25, 'Ein Angriff auf einen | gilt als Angriff auf alle.'],
  [22.62, 25.40, 'Bleiben würde das | Beistandsversprechen der EU,'], [25.40, 27.00, 'aber ohne die USA.'],
  [27.56, 29.10, 'Und die US-Stützpunkte?'], [29.39, 31.10, 'Die wären nicht automatisch weg.'], [31.28, 34.72, 'Für sie gilt ein eigener Vertrag | mit 2 Jahren Kündigungsfrist.'],
  [35.30, 37.24, 'In die gemeinsamen Kassen | der NATO zahlt'], [37.24, 40.00, 'Deutschland knapp 10 Euro | pro Kopf und Jahr.'], [40.28, 43.10, 'Die Bundeswehr kostet | rund 1.700.'],
  [43.47, 45.65, 'Hinaus genügt also ein Schreiben.'], [45.90, 49.70, 'Zurück ginge es nur, wenn alle | 31 Mitglieder Ja sagen.'],
  [50.07, 53.30, 'Befürworter sagen: Deutschland | könnte freier entscheiden.'], [53.64, 56.85, 'Kritiker halten dagegen: | Deutschland würde Schutz verlieren.'],
  [57.39, 60.35, 'Drinbleiben oder rausgehen, | was wäre dir lieber?'], [61.12, 99, 'Und bevor du antwortest, | überleg dir:']];
const G = 'Gedankenspiel, Modell vereinfacht';
const QUELLEN = [[-1, 'NATO-Vertrag, Artikel 13 · ' + G], [6.74, ''], [7.2, 'BVerfGE 68, 1 · Wissenschaftliche Dienste, WD 3-120/22'], [9.74, ''], [10.2, 'NATO, 12 Gründer, 20 Beitritte · heutige Grenzen · Stand: 26.12.2026'], [14.8, 'NATO-Vertrag, Artikel 5 und 13 · ' + G], [22.4, 'EU-Vertrag, Artikel 42 Absatz 7 · ' + G], [27.3, 'Aufenthaltsvertrag von 1954 · Wissenschaftliche Dienste, WD 2-077/19'],
  [35.1, 'Haushaltsentwurf 2027, BMVg · eigene Rechnung, gerundet'], [43.2, 'NATO-Vertrag, Artikel 10 und 13 · ' + G], [49.9, 'Argumente aus der Debatte · ' + G], [60.7, 'NATO-Vertrag, Artikel 13 · ' + G]];
export const FOLGEN = [31.70, 34.30];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN});
