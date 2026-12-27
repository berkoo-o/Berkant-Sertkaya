// Alle Zeiten des Films (Sekunden). Quelle: voice/worte.json (Toms Wortzeiten). Bewegungen und Ton hängen nur an dieser Tabelle; nach jeder Änderung: node resturlaub/ereignisse.mjs
export const L = 21 * 240 / 105; // 48,00 s = 21 Takte bei 105 BPM
export const T = {
  zieht: 47.34 - L, rastet: 1.72, spannt: [2.36, 2.80],                              // 1 Die Zeile wird schon vor der Naht gezogen („wieder:“) und rastet auf „klauen“; in Toms Pause zieht sie noch einmal kurz an und federt zurück
  hinweis: 3.92, zurueck: [4.82, 5.84], neujahr: [7.30, 7.98],                       // 2 „Warnung“ · „behältst“ · „neuen Jahr“
  mail: [8.32, 9.24], m: [[10.35, 10.86, 11.02, 11.52], [11.80, 12.24, 12.40, 12.70], [13.98, 14.46, 14.62, 15.02]], // 3 je Punkt zwei Markerstriche: „nennt“, „auffordert“, „verfallen“
  klein: [15.72, 16.60], rollt: [16.85, 19.10], hell: 19.88,                         // 4 Mail wird Zeile · „Mails“ … „Januar“ · „Warnung von damals“
  leer: 22.34, treffer: 22.80, aufgabe: [23.00, 23.82], chip: [24.56, 25.16],        // 5 „findest nichts?“ · „Dein Chef“
  folgen: [25.32, 27.22],
  konto: [26.92, 27.80], faecher: [27.50, 28.26], haken: [28.38, 29.36], woche: 29.84, gesetz: 31.36, extra: [33.10, 34.02], // 6 „genommenen Tage“ · „Fünftagewoche“ · „ersten zwanzig“ · „Weitere“
  stand: [34.98, 35.62], rahmen: [35.70, 36.42], foto: 36.48, offen: 37.99,           // 7 „fotografier“ · „offenen Tage“
  karte: [40.38, 41.46], ablage: [40.04, 41.00],                                                          // 8 „Chef“; das Foto macht vorher Platz
  zeile: [44.56, 45.36], blatt: [45.46, 47.30]};                                     // 9 „neuen Jahr“ … „wieder“
