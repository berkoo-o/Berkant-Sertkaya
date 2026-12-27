// Alle Zeiten des Films (Sekunden). Quelle: voice/worte.json (Toms Wortzeiten). Bewegungen und Ton hängen nur an dieser Tabelle; nach jeder Änderung: node resturlaub/ereignisse.mjs
export const L = 22 * 240 / 110; // 48,00 s = 22 Takte bei 110 BPM
export const T = {
  zieht: 47.34 - L, rastet: 1.72,                                                    // 1 Die Zeile wird schon vor der Naht gezogen („wieder:“) und rastet auf „klauen“
  hinweis: 3.92, zurueck: [4.82, 5.84], neujahr: [7.30, 7.98],                       // 2 „Warnung“ · „behältst“ · „neuen Jahr“
  mail: [8.32, 9.24], m: [[10.35, 10.86, 11.02, 11.52], [11.80, 12.24, 12.40, 12.70], [13.98, 14.46, 14.62, 15.02]], // 3 je Punkt zwei Markerstriche: „nennt“, „auffordert“, „verfallen“
  klein: [15.72, 16.60], rollt: [16.85, 19.02], hell: 19.88,                         // 4 Mail wird Zeile · „Mails“ … „Januar“ · „Warnung von damals“
  leer: 21.55, treffer: 22.80, aufgabe: [23.00, 23.82], chip: [24.56, 25.16],        // 5 „nichts?“ · „Dein Chef“
  folgen: [25.32, 27.22],
  konto: [26.92, 27.80], faecher: [27.50, 28.26], haken: [28.38, 29.36], woche: 29.84, gesetz: 31.36, extra: [33.10, 34.02], // 6 „genommenen Tage“ · „Fünftagewoche“ · „ersten zwanzig“ · „Weitere“
  stand: [34.98, 35.62], rahmen: [35.70, 36.42], foto: 36.48,                        // 7 „fotografier“
  karte: [40.42, 41.40],                                                             // 8 „Chef“
  zeile: [44.56, 45.36], blatt: [45.24, 47.16]};                                     // 9 „neuen Jahr“ … „wieder“
