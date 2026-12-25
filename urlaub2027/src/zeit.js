// Alle Zeiten des Films (Sekunden). Quelle: voice/worte.json (Toms Wortzeiten, Take 4). Bewegungen hängen nur an dieser Tabelle.
export const L = 29 * 240 / 110; // 63,27 s = 29 Takte bei 110 BPM
export const T = {
  tipp: [.28, .66, 1.02, 1.30], klaut: 1.72, an: [2.36, 2.46, 2.56, 2.66], undo: 3.40, zu: 4.28, // 1 Der Klau: antippen, herausreißen, Meldung
  wochen: 4.28, lock: [5.20, 5.94, 7.12, 7.48], we: 8.38,                                       // 2 aufs Wochenende: Landung der vier Tage
  elf: 9.86, lauf: [11.05, 13.95], mehr: 14.05,                                                  // 3 fast elf Monate
  meldung: 16.05, zurueck: 18.02, mofr: 19.40, zehn: 20.75, zwanzig: 22.62,                      // 4 zurückklauen
  ostern: 25.42, vier: 26.40, o: [28.22, 28.72, 29.22, 29.72], oRahmen: 31.55, zehnfrei: 32.54, // 5 Ostern
  mai: 34.02, m: [36.02, 36.90, 37.10, 37.30, 37.50, 37.70], mRahmen: 38.80, zwoelf: 39.88,      // 6 Mai
  plan: 41.40, ein: 43.20,                                                                       // 7 einreichen
  insel: 45.62, nachholen: 49.70, uns: 52.15, anspruch: 52.65,                                   // 8 Großbritannien und Deutschland
  frage: 54.92, ja: 56.17, nein: 57.61,                                                          // 9 Abstimmung
  genehmigt: 59.62, haken: 60.85, weg: 61.62, jahr: 60.05};                                      // 10 Loop
