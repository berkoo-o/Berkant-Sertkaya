// Gemeinsame Zeiten beider NATO-Filme (Sekunden, 29 Takte bei 110 BPM). S = Sätze [von, bis] aus ../voice/saetze.json, Wortzeiten in ../voice/worte.json
export const L = 29 * 240 / 110; // 63,27 s, nahtlose Schleife
export const S = {
  frage: [.11, 2.96], schreiben: [3.81, 6.68], bundestag: [7.32, 9.58], nie: [10.35, 14.11], jahr: [15.09, 16.76], artikel: [17.67, 19.25], angriff: [19.49, 21.98], eu: [22.62, 26.68], ohneusa: [25.43, 26.68],
  basen: [27.56, 28.87], weg: [29.39, 30.90], vertrag: [31.28, 34.67], zehn: [35.30, 39.73], bundeswehr: [40.28, 42.82], hinaus: [43.47, 45.38], zurueck: [45.90, 49.31], dafuer: [50.07, 53.02], dagegen: [53.64, 56.49], wahl: [57.39, 60.00], ueberleg: [61.12, 63.05]};
