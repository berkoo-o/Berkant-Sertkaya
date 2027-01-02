// Titel, Zahlen, Untertitel, Quellen, Folgen-Blase (gemeinsame Textebene schrift/)
import {textebene} from '../../../schrift/schrift.js';
const TITEL = [
  ['t', -1, 3.44, '2027 greift dir<br>3× in die Tasche<small>Fr., 1. Januar 2027 · 0:00 Uhr</small>'],
  ['t', 3.96, 8.56, '1. In der<br>Apotheke'], ['n', 8.70, 10.96, '7,50 €<small>mindestens je Medikament, vorher 5 €</small>'],
  ['n', 12.10, 14.06, '15 €<small>am Tag im Krankenhaus, vorher 10 €</small>'],
  ['t', 14.70, 17.40, '2. Beim<br>Fahren'], ['n', 17.54, 19.40, '66,80 €<small>im Monat, vorher 63 €</small>'], ['n', 19.66, 21.96, '45,60 €<small>mehr im Jahr</small>'],
  ['t', 22.50, 25.20, '3. Am<br>Briefkasten'], ['n', 25.58, 27.70, '1,15 €<small>für einen normalen Brief, vorher 95 Cent</small>'],
  ['t', 28.40, 31.04, '2027 gibt dir<br>etwas zurück'],
  ['t', 31.44, 32.66, 'Der Mindestlohn<br>steigt'], ['n', 32.74, 34.40, '14,60 €<small>Mindestlohn je Stunde, vorher 13,90 €</small>'],
  ['t', 34.80, 38.98, 'Stromsteuer<br>fast weg'], ['n', 39.12, 42.06, '≈ 70 €<small>weniger im Jahr bei 3.000 Kilowattstunden</small>'],
  ['t', 42.46, 46.60, 'Und an der<br>Tankstelle?'], ['t', 47.56, 52.46, 'Deckel ab<br>6. Januar<small>ein Höchstpreis, kein fester Preis</small>'],
  ['t', 52.96, 55.90, 'Was trifft dich<br>am meisten?'], ['t', 56.12, 999, '2027 greift dir<br>3× in die Tasche<small>Fr., 1. Januar 2027 · 0:00 Uhr</small>']];
const SUB = [
  [-1, 3.45, '2027 greift dir dreimal | in die Tasche.'],
  [3.76, 5.30, 'Erstens in der Apotheke:'], [5.44, 7.55, 'Für ein Medikament auf Rezept | zahlst du jetzt'], [7.55, 11.00, 'in der Regel mindestens | 7,50 Euro dazu statt 5,'], [11.08, 14.20, 'und im Krankenhaus | 15 Euro am Tag statt 10.'],
  [14.39, 15.85, 'Zweitens beim Fahren:'], [16.00, 19.28, 'Das Deutschlandticket kostet | jetzt 66,80 Euro,'], [19.36, 22.10, 'das sind 45,60 Euro | mehr im Jahr.'],
  [22.23, 23.80, 'Drittens am Briefkasten:'], [23.96, 28.00, 'Ein normaler Brief kostet | 1,15 Euro statt 95 Cent.'],
  [28.21, 31.25, 'Aber 2027 gibt dir | auch etwas zurück.'], [31.40, 34.50, 'Der Mindestlohn steigt | auf 14,60 Euro die Stunde.'],
  [34.64, 37.00, 'Und die Stromsteuer | fällt fast komplett weg.'], [37.12, 40.45, 'Bei 3.000 Kilowattstunden | sind das rund 70 Euro im Jahr,'], [40.53, 42.15, 'wenn dein Anbieter | es weitergibt.'],
  [42.43, 43.55, 'Und an der Tankstelle?'], [43.68, 45.85, 'Da ist gerade | der Tankrabatt weggefallen,'], [45.96, 48.15, 'und ab dem 6. Januar | gilt ein Deckel.'], [48.28, 50.80, 'Er legt fest, wie teuer | Sprit höchstens sein darf,'], [50.88, 52.75, 'ein fester Preis | ist er aber nicht.'],
  [52.96, 54.65, 'Was davon trifft dich | am meisten?'], [54.76, 56.44, 'Schreib es in | die Kommentare, denn'], [56.44, 999, '2027 greift dir dreimal | in die Tasche.']];
const Q0 = 'Bundesregierung, Verbraucherzentrale · Stand: 02.01.2027', Q1 = 'Symbolbild · ' + Q0;
const QUELLEN = [[-1, Q1], [4.0, 'Verbraucherzentrale NRW · gesetzlich Versicherte ab 18'], [14.4, 'Bundesregierung · eigene Rechnung: 12 × 3,80 €'], [22.3, 'Deutsche Post · Preis vorläufig genehmigt'], [28.3, 'Bundesregierung · Stand: 02.01.2027'], [31.5, 'Bundesregierung · Lohn vor Steuern und Abgaben'], [34.7, 'Bundesregierung · gilt für 2027, rund 70 € mit Mehrwertsteuer'], [42.5, 'Bundesregierung · Füllstand ist nur ein Beispiel'], [52.8, Q0], [56.0, Q1]];
export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN: [28.95, 30.95]});
