// Zeiten des 3D-Films in Sekunden, Stimme und Sprechzeiten wie in kuba/ (Take 1)
export const L = 21 * 240 / 110; // 45,82 s = 21 Takte bei 110 BPM
export const T = {
  treffer: [-.16, .2, .58, 1.46, 1.8, 2.2], linie: [2.36, 3.5],             // 1 Karte: Einschläge in Havanna, 140 km bis Florida
  jets: 6.7, erste: [8.9, 9.35, 9.8], serie: [11.2, 12.7],                  // 2 Hafen: zwei F-35, 32 Bomben
  usa: 13.4, drohne: 14.5, rakete: 15.1,                                    // 3 Vorwurf der USA
  kuba: 18.25, falsch: 19.55, person: 21.15, haus: 22.3, weg: 23.3,         // 4 Antwort aus Kuba
  frankreich: 24.95, deutschland: 27.55,                                    // 5 Reaktionen
  schalter: 30.0, aus: 31.05, schalterweg: 33.2, gegen: [33.8, 34.9], schlag: 35.85, pfeileweg: 37.5, // 6 geplant ist nichts, die Drohung bleibt
  armee: [38.0, 39.7], frage: 40.8, zurueck: 43.9};                         // 7 Kampfbereitschaft, Frage, Rückweg
export const GRENZEN = [15, 30], UEBERGABE = 0, DOPPELT = [];
