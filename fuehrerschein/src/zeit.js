// Alle Zeiten des Films (Sekunden) und die Kartenhaltungen an den Szenengrenzen. Diese Datei ist die Absprache zwischen den Szenen: Wer eine Szene baut, ändert hier nichts, ohne dass die Nachbarn es wissen.
export const L = 52.36, FPS = 50;   // Länge der Schleife, 2618 Bilder

// ---------- Toms Wortzeiten (aus voice/worte.json) ----------
export const WORTE = `Dein:0.025:0.305 Führerschein:0.345:0.945 verpetzt:1.025:1.132 dich.:1.665:1.855 Die:2.698:2.778 letzte:2.858:3.178 Ziffer:3.338:3.578 verrät,:3.658:4.138 wie:4.218:4.298 viele:4.378:4.538 du:4.618:4.698 schon:4.778:4.938
hattest.:5.018:5.546 Steht:5.961:6.121 da:6.161:6.201 eine:6.281:6.521 Fünf,:6.561:7.001 ist:7.081:7.161 das:7.241:7.321 schon:7.361:7.481 deine:7.521:7.721 fünfte:7.801:8.121 Karte.:8.161:8.515 Verloren,:8.983:9.503
geklaut:9.543:10.023 oder:10.103:10.263 umgetauscht::10.343:11.015 Jede:11.183:11.383 neue:11.463:11.703 zählt:11.783:12.023 mit.:12.143:12.33 Und:12.886:13.206 kennst:13.446:13.606 du:13.686:13.766 auch:13.793:13.846
die:13.926:14.086 anderen:14.206:14.406 fünf:14.486:14.726 Zahlen?:14.766:15.061 Nummer:15.63:15.79 zwei::15.95:16.334 das:16.67:16.75 Datum:16.83:17.15 in:17.23:17.31 Feld:17.39:17.63 vier:17.71:17.87 a.:18.03:18.322
Steht:18.792:18.952 da:19.032:19.112 zweitausendzwei,:19.192:20.205 drei:20.352:20.552 oder:20.712:20.952 vier,:21.032:21.592 muss:21.645:21.752 die:21.832:21.912 Karte:21.992:22.152 bis:22.232:22.392 zum:22.445:22.552
neunzehnten:22.632:23.112 Januar:23.192:23.512 umgetauscht:23.592:24.072 sein.:24.152:24.358 Danach:24.886:25.153 ist:25.313:25.473 sie:25.553:25.633 ungültig.:25.713:26.217 Jetzt:26.858:27.098 dreh:27.258:27.418 ihn:27.498:27.578
um.:27.698:27.82 Null:28.642:28.722 eins:28.882:29.042 Punkt:29.122:29.362 null:29.442:29.522 sechs::29.682:30.097 Du:30.442:30.482 darfst:30.562:30.802 nur:30.882:31.102 mit:31.122:31.19 Brille:31.282:31.522 oder:31.602:31.762
Kontaktlinsen:31.842:32.482 fahren.:32.562:32.837 Ohne:33.243:33.483 kostet:33.643:33.883 es:33.963:34.123 fünfundzwanzig:34.163:34.763 Euro.:34.843:35.22 Achtundsiebzig::35.828:36.591 nur:37.028:37.268 Automatik.:37.348:38.086
Hunderteinundsiebzig::38.666:39.804 Damit:40.233:40.433 darfst:40.473:40.673 du:40.713:40.753 sogar:40.833:40.993 einen:41.073:41.233 Bus:41.353:41.473 fahren.:41.553:41.862 Aber:42.234:42.474 nur:42.554:42.794 ohne:42.874:43.034
Fahrgäste.:43.114:43.727 Und:44.279:44.519 die:44.639:44.759 Hundertvierundsiebzig?:44.839:45.86 Die:46.528:46.544 verrate:46.664:47.024 ich:47.064:47.104 dir:47.184:47.264 nicht.:47.344:47.659 Schreib:48.126:48.286
es:48.366:48.446 in:48.486:48.526 die:48.566:48.606 Kommentare,:48.686:49.206 wenn:49.246:49.326 du:49.366:49.406 es:49.486:49.566 weißt.:49.646:49.976 Und:50.349:50.509 dann:50.589:50.749 schau:50.829:50.989 auf:51.069:51.149
deinen:51.189:51.389 eigenen,:51.469:51.834 denn:52.229:52.349`.split(/\s+/).map(z => {const p = z.split(':'), b = +p.pop(), a = +p.pop(); return [p.join(':'), a, b];});
const kern = s => s.toLowerCase().replace(/[^a-zäöüß]/g, ''), such = (w, ab) => WORTE.find(q => q[1] >= ab - .001 && kern(q[0]) === kern(w)) || (() => {throw new Error(`Wort „${w}“ ab ${ab} s nicht gefunden`);})();
export const W = (wort, ab = 0) => such(wort, ab)[1], WE = (wort, ab = 0) => such(wort, ab)[2];   // Anfang und Ende eines Worts, gesucht ab der Sekunde „ab“: W('Brille') = 31.282, W('Steht', 18) = 18.792

// ---------- Szenen ----------
// Szene 1 beginnt schon 0,40 s vor der Naht (dort gilt t - L), damit der erste Schlag über die Naht läuft.
export const VORLAUF = .40;
export const SZENE = {1: [-VORLAUF, 15.63], 2: [15.63, 26.86], 3: [26.86, 35.83], 4: [35.83, 38.67], 5: [38.67, 44.28], 6: [44.28, L - VORLAUF]};   // Szene 6 enthält den Schluss (ab 50,35)
export const SCHLUSS = 50.35, FOLGEN = [24.3, 27.0];

// ---------- Kartenhaltungen an den Grenzen ----------
// x, y = Mitte der Karte in Bildpunkten, s = Bildpunkte je Karteneinheit (Karte 1600 x 1009), r = Drehung in der Ebene, kipp = Drehung um die senkrechte Achse (0 = vorn, PI = Rückseite).
// Regel: Genau an der Grenze ist nur diese eine Karte zu sehen, sie liegt still, die Ansicht ist RUHE (das langsame Schweben macht video.js für alle). Was die alte Szene noch liegen hat, muss ganz unter der Kartenfläche der Grenze liegen
// und wird dort mit „nach“ noch kurz weitergezeichnet, bis die neue Karte es zugedeckt hat.
const M = {x: 540, y: 985, s: .6, r: 0, kipp: 0, luft: 12};   // Grundhaltung: 960 x 605 Bildpunkte, mitten im freien Feld
export const RUHE = {x: 540, y: 985, z: 1, r: 0};   // Ansicht ohne Fahrt: Mitte (540, 985) liegt auf (540, 985)
export const MITTE = M, START = {...M, r: -.035, luft: 16};   // START = Bild 0: fast dieselbe Haltung, leicht schräg
// Bei jedem Kartenwechsel rückt der Grund ein Stück mit: [von, bis, nach rechts, nach unten]. Die Summe ist null, sonst springt der Grund an der Schleife. Wer seine Karte aus einer anderen Richtung holt, ändert hier die Zeile seiner Szene und gleicht in der letzten aus
export const RUECKEN = [[14.93, 15.59, -80, 0], [26.86, 27.36, 150, -20], [35.83, 36.34, -70, -40], [38.67, 39.20, -80, 0], [50.45, 51.80, 80, 60]];
export const GRENZE = {
  1: {t: -VORLAUF, karte: 'A', haltung: START},   // Anfang und Ende: Karte A von vorn, ohne Kachel, ohne Balken. Ab hier zeichnet Szene 1 (die 5 hebt sich, der Balken fällt über die Augen)
  2: {t: 15.63, karte: 'C', haltung: M},   // Karte C ist gerade gelandet (Szene 1 bringt sie herein und deckt alles zu)
  3: {t: 26.86, karte: 'C', haltung: M, dazu: 'Stempel, Farbe entzogen'},   // C liegt ungültig da. Szene 3 schiebt Karte A (vorn) darüber
  4: {t: 35.83, karte: 'A', haltung: {...M, kipp: Math.PI}},   // Rückseite von A. Szene 4 schiebt Karte B (Rückseite) darüber
  5: {t: 38.67, karte: 'B', haltung: {...M, kipp: Math.PI}, dazu: 'Schaltung auf D'},   // Rückseite von B. Szene 5 schiebt Karte A (Rückseite) darüber
  6: {t: 44.28, karte: 'A', haltung: {...M, kipp: Math.PI}}};   // Rückseite von A, der Bus ist weg
