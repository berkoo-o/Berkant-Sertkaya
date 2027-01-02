// Erfundene Musterpersonen für „Dein Führerschein verpetzt dich“. Karte A (Erika) steht als DATEN in karte.js, hier stehen die Karten B und C.
//   import {KARTE_B, KARTE_C} from '../karte/personen.js';   karte({seite: 'hinten', daten: KARTE_B})   karte({seite: 'vorn', daten: KARTE_C})
// Jeder Datensatz ist vollständig (überschreibt alle Felder von Erika). foto: 2 = zweites gesichtsloses Lichtbild mit kurzen Haaren (portrait.js).
// Nummer: 4 Stellen Behörde (erfunden), 5 laufende, Prüfziffer (Gewichte 9 bis 1, Summe modulo 11), Ausfertigung. Alle Ausstellungs- und Prüfungstage sind Werktage.

// Zahl 2 (Datum in Feld 4a): Klasse 3 mit 18 Jahren am 19.06.89, am 14.05.03 in die erste Karte umgetauscht. Karten von 2003 haben kein Ablaufdatum, und statt AM steht dort noch die alte Klasse M.
// Jahrgang 1971, also gilt die Frist 19.01.2027 (nicht die spätere für vor 1953 Geborene).
export const KARTE_C = {foto: 2, name: 'Beispiel', vorname: 'Thomas', geb: '23.04.71', ort: 'Kassel', a4: '14.05.03', b4: '', c4: ['Stadt', 'Beispielstadt'], nr: 'M047K3T8V81', klassen: 'B/BE/C1/C1E/M/L',
  f10: {B: '19.06.89', BE: '19.06.89', C1: '19.06.89', C1E: '19.06.89', L: '19.06.89'}, f11: {}, f12: {C1: '171', L: '174,175'}, unten: '', druck: '', ohneBild: ['L', 'T']};   // druck leer: die Karte ist von 2003, „© 2013“ stand da noch nicht darauf

// Zahl 4 (Automatik): mit 18 Jahren auf einem Automatikauto geprüft, deshalb „78“ in der Zeile B. Klasse B schließt AM und L ein, eine 171, 174 oder 175 gibt es hier nicht. Karte 15 Jahre gültig.
export const KARTE_B = {foto: 2, name: 'Muster', vorname: 'Jonas', geb: '17.03.06', ort: 'Ulm', a4: '22.05.24', b4: '21.05.39', c4: ['Landratsamt', 'Beispielkreis'], nr: 'M118R8T2K01', klassen: 'AM/B/L',
  f10: {AM: '22.05.24', B: '22.05.24', L: '22.05.24'}, f11: {}, f12: {B: '78'}, unten: '', ohneBild: ['L', 'T']};
