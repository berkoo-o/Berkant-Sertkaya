// Alle Zeiten des Films (Sekunden). Quelle: voice/worte.json (Toms Wortzeiten, Take 2). Bewegungen hängen nur an dieser Tabelle.
export const L = 28 * 240 / 110; // 61,09 s = 28 Takte bei 110 BPM
export const T = {
  frauen: [.02, 1.12], jung: [1.42, 2.36],                                  // 1 Hook: erst verschwinden die Frauen („nur Männer“), dann die Jüngeren („ab 45“)
  zettel: [3.42, 4.50], kreuz: 5.42, marke: [6.34, 7.14], datum: [7.50, 8.70], einwurf: [9.22, 10.08], klein: [9.02, 10.12], // 2 Stimmzettel
  drei: [10.72, 12.86, 14.94, 15.78], unter: [16.14, 17.36, 16.72], fuenf: [18.60, 19.70],        // 3 Union, AfD, SPD, Grüne · Linke, BSW, FDP unter der Linie
  leer: 20.22, unter45: [21.62, 22.56], afd: 24.18,                                             // 4 Männer unter 45
  zuFrauen: [27.22, 28.12], linke: 28.42,                                                       // 5 Frauen unter 45
  ab45: [32.02, 32.90], union: 32.98,                                                           // 6 Frauen ab 45
  gross: [35.06, 36.16], sieger: [36.06, 36.32, 36.58, 36.84],                                   // 7 vier Gruppen (Frauen jung, Frauen alt, Männer jung, Männer alt)
  nurwir: [38.34, 39.14], detail: [39.26, 40.42], teilen: 40.62, stufe1: [41.42, 42.12], punkte: [42.86, 43.58], dreissig: 45.84, // 8 Männer ab 45 im Detail
  stufe3: [47.22, 48.02], schere: [47.42, 49.30], enden: [49.42, 49.92],                          // 9 die Schere geht auf
  zurueck: [51.84, 52.90], zweidrittel: [52.04, 52.88], welle: 53.28,                                          // 10 zwei von drei
  frage: [55.40, 56.42], alleSieger: 56.30,                                                      // 11 Schlussfrage
  anfang: [58.56, 59.80]};                                                                      // 12 zurück ins erste Bild
