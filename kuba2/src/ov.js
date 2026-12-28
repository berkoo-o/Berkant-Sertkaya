// Titel, Untertitel, Quellen, Folgen-Blase (gemeinsame Textebene schrift/)
import {textebene} from '../../schrift/schrift.js';
const A = 'USA bombardieren<br>Kuba', Q = 'Modell vereinfacht · Quelle: ZDFheute · Stand 28.12.2026';
const TITEL = [['t', -1, 5.0, A], ['t', 5.6, 10.9, 'Ziel: der Hafen<br>von Havanna'], ['n', 11.2, 13.15, '32<small>Bomben, nach US-Angaben</small>'],
  ['t', 13.45, 18.0, 'Trump: Gefahr<br>für die USA'], ['t', 18.3, 20.45, 'Kuba: Das<br>ist falsch'], ['n', 20.9, 23.8, '1<small>Verletzter, laut Kubas Präsident</small>'],
  ['t', 24.5, 27.2, 'Frankreich: Bruch<br>des Völkerrechts'], ['t', 27.5, 29.3, 'Bundesregierung<br>hat Zweifel'], ['t', 29.9, 33.2, 'Trump: Derzeit kein<br>weiterer Angriff'],
  ['t', 33.55, 37.45, 'Und wenn Kuba<br>zurückschlägt?'], ['t', 37.75, 40.5, 'Kubas Armee:<br>kampfbereit'], ['t', 40.8, 43.85, 'Bleibt es bei<br>einem Angriff?'], ['t', 44.15, 999, A]];
const SUB = [[-1, 4.85, 'Die USA haben Kuba bombardiert, | nur 140 Kilometer vor Florida.'], [5.5, 10.05, 'In der Nacht auf Montag trafen | F-35-Kampfjets den Hafen von Havanna,'], [10.05, 12.8, 'nach US-Angaben | mit 32 Bomben.'],
  [13.4, 16.05, 'Trump sagt, dort wurden | Drohnen und Raketen gebaut,'], [16.05, 17.9, 'die die USA bedrohen könnten.'], [18.25, 20.4, 'Kubas Präsident | nennt das falsch.'],
  [20.58, 22.05, 'Er meldet einen Verletzten,'], [22.05, 23.9, 'auch Wohnhäuser | sind beschädigt.'], [24.36, 27.15, 'Frankreich spricht von einem | Bruch des Völkerrechts,'], [27.15, 29.3, 'und auch die Bundesregierung | hat Zweifel.'],
  [29.68, 33.2, 'Weitere Angriffe plant Trump | nach eigenen Worten gerade nicht.'], [33.45, 35.05, 'Schlägt Kuba aber zurück,'], [35.05, 37.5, 'droht er mit einem | viel stärkeren Angriff.'],
  [37.66, 40.4, 'Kubas Armee meldet | volle Kampfbereitschaft.'], [40.72, 43.6, 'Was glaubst du: Bleibt es | bei diesem einen Angriff?'], [44.0, 45.76, 'Sicher ist bisher nur eins:']];
const QUELLEN = [[-1, Q], [5.6, 'Modell vereinfacht · Quelle: US-Angaben, AFP'], [13.4, 'Vorwurf der USA, nicht belegt · Quelle: Trump, ZDFheute'], [18.25, 'Quelle: Díaz-Canel, 20 Minuten, Berliner Zeitung'], [24.4, 'Quelle: ZDFheute, Berliner Zeitung'], [29.7, 'Quelle: ZDFheute'], [33.45, 'Drohung, kein laufender Angriff · Quelle: ZDFheute'], [37.7, 'Modell vereinfacht · Quelle: ZDFheute'], [44.1, Q]];
export const setOv = textebene({TITEL, SUB: SUB.map(([a, b, s]) => [a, b, s]), QUELLEN, FOLGEN: [30.7, 32.8]});
