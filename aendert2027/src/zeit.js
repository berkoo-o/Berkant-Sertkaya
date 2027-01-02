// Alle Zeiten des Films (Sekunden). Quelle: voice/words_take2.json (Toms Wortzeiten, Take 2). Bewegungen, Text und Ton hängen nur an dieser Tabelle.
export const L = 56.72, N = 2836; // 26 Takte bei 110 BPM, 2836 Bilder bei 50 Bildern je Sekunde
export const T = {
  fahrt: [[3.28, 4.20], [14.00, 14.92], [21.84, 22.76], [27.76, 28.68], [30.98, 31.86], [34.16, 35.02], [41.98, 42.86], [52.36, 53.24], [55.72, 56.60]], // Fahrt von Station zu Station
  griff: [.30, 1.40, 2.44], gabe: [29.98, 30.72],                                     // 1 und 5: die Tasche
  alt: 5.76, neu: 7.24, rot: 8.86, statt: 10.44, kh: 11.06, khAlt: 11.45, khNeu: 12.12, khStatt: 13.56, // 2 Apotheke und Krankenhaus
  ticket: 15.1, preis: 17.60, monat: [19.45, 21.45],                                   // 3 Deutschlandticket
  brief: 23.0, marke: 25.36, markeAlt: 26.72,                                          // 4 Brief
  uhr: [32.05, 33.55], lohn: 33.12, woche: 33.72,                                      // 6 Mindestlohn
  faellt: [35.50, 36.60], zaehler: [37.20, 38.55], siebzig: 39.20, wenn: 40.55, an: 41.42, // 7 Strom
  rabatt: 44.95, deckel: 47.35, zone: 49.30, wandert: 50.95,                           // 8 Tankstelle
  wahl: 53.20};                                                                        // 9 Abstimmung
