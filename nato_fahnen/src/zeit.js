// Zeitplan des Films (Sekunden). T = sichtbare Bewegungen, damit der Ton sie lesen kann. L = Länge der Schleife, S = Sätze (gemeinsam mit nato_orbit)
export {L, S} from '../../nato/src/zeit.js';
export const T = {
  flaggeHinab: [0.05, 2.45], flaggeHinauf: [60.40, 63.27],                 // deutsche Flagge, durchgehend, hält nie auf halber Höhe
  brief: [3.72, 6.34], briefLandet: 6.48,                                  // Schreiben hebt ab, fliegt von Berlin über Brüssel nach Washington
  sonneReichstag: [6.40, 9.60], sonneUmlauf: [9.60, 12.90],                // Licht wandert über das Reichstagsgebäude, danach ein ganzer Umlauf im Zeitraffer
  jahre: [[1949, 10.40], [1952, 10.82], [1955, 11.04], [1982, 11.34], [1999, 11.56], [2004, 11.76], [2009, 11.94], [2017, 12.09], [2020, 12.21], [2023, 12.33], [2024, 12.45], [2026, 12.80]], jahrRuht: 0.55, hissen: 0.66, hissenVor: 0.46, // Beitritte: Der Zähler springt zum Jahr und ruht 55 % der Zeit bis zum nächsten; die Flaggen starten hissenVor früher und sind auf ihrem Jahr oben
  sonnenuhr: [14.85, 16.80],                                               // Schatten läuft über zwölf Marken, die 12 sitzt auf „Mitglied“
  natoBand: [17.55, 18.55], natoWeg: [18.80, 19.45], umgehung: [19.00, 19.60], aufEinen: 20.05, aufAlle: [21.20, 22.02], natoAus: [22.35, 23.05],
  euMast: [22.75, 23.65], euFlagge: [23.50, 24.35], euBand: [23.05, 24.55],
  schildHoch: [30.75, 31.45, 34.10, 34.55], vertragsschild: 31.75, fristNato: [31.45, 32.60], fristUS: [31.45, 33.75], // zwei Lichtbögen, gleich schnell, der zweite doppelt so lang
  muenzen: Array.from({length: 10}, (_, i) => +(35.72 + i * 0.2644).toFixed(2)), muenzenFrei: [39.75, 41.35], // Aufsetzen der zehn Münzen (die zehnte auf „zehn Euro“), dann Fahrt zu den 1.700
  lampen: [...Array.from({length: 30}, (_, i) => +(46.40 + i * 0.0575).toFixed(3)), 48.77], lampenAus: [49.55, 50.35], // 30 Lampen als Welle, die 31. auf „Ja“
  tafelDafuer: [50.30, 50.95, 52.95, 53.40], tafelDagegen: [54.20, 54.85, 56.75, 57.20], dafuer: 50.90, dagegen: 54.80, freier: [52.15, 52.85], schutz: [55.80, 56.50], tafelnWahl: [57.00, 57.60, 59.50, 59.95], drinbleiben: 57.45, rausgehen: 58.22,      // Tafeln steigen aus dem Boden [auf, oben, ab, weg] und leuchten auf ihr Wort auf; freier = drei Lichtlinien laufen in offene Richtungen, schutz = das Band der 31 schließt sich am deutschen Mast vorbei
  kamera: [[2.90, 4.40], [6.62, 7.72], [9.30, 10.45], [13.95, 15.05], [17.10, 18.05], [22.15, 23.25], [24.95, 26.05], [27.05, 28.15], [30.45, 31.45], [34.20, 35.95], [39.75, 41.35], [42.95, 43.95], [45.35, 46.45], [49.45, 50.55], [52.95, 54.45], [56.75, 57.65], [59.90, 60.90], [60.90, 63.2727]]}; // Fahrten zwischen den Stationen
