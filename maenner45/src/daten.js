// Zahlen: ../zahlen.md, repräsentative Wahlstatistik zur Bundestagswahl 2025, Zweitstimmen in Prozent
export const P = [ // Name, Farbe hell / dunkel
  {n: 'Union', h: [166, 172, 181], d: [84, 90, 100]}, {n: 'AfD', h: [58, 134, 196], d: [24, 74, 122]}, {n: 'SPD', h: [206, 62, 66], d: [126, 28, 38]}, {n: 'Grüne', h: [88, 160, 92], d: [36, 96, 54]},
  {n: 'Linke', h: [178, 72, 152], d: [104, 34, 92]}, {n: 'BSW', h: [208, 122, 66], d: [128, 66, 30]}, {n: 'FDP', h: [218, 184, 70], d: [136, 108, 26]}];
export const E = { // Union, AfD, SPD, Grüne, Linke, BSW, FDP
  alle: [28.52, 20.80, 16.41, 11.61, 8.77, 4.98, 4.33],
  m2: [34.05, 23.40, 17.49, 9.20, 4.747, 4.044, 4.316], m1: [19.39, 28.30, 10.17, 13.30, 11.92, 4.846, 5.77],
  w1: [17.37, 18.05, 12.12, 15.59, 19.33, 6.51, 3.770], w2: [33.62, 15.97, 20.74, 10.98, 5.62, 5.15, 3.886]};
export const STUFEN = {Union: [29.55, 32.38, 41.25], AfD: [30.38, 24.54, 13.66], SPD: [12.24, 17.92, 23.53], Grüne: [10.95, 9.76, 6.49]}; // Männer 45–59, 60–69, ab 70
export const wort = v => v < 5 ? v.toFixed(1).replace('.', ',') : String(Math.round(v)); // unter der Fünf-Prozent-Hürde mit einer Nachkommastelle
// Stimmen der 100 gezeichneten Wähler, gerundet (7 = Sonstige). Reihenfolge jung nach alt
const U = 0, A = 1, S = 2, G = 3, I = 4, B = 5, F = 6, X = 7;
export const STIMME = {
  w1: [I, A, G, I, U, S, A, I, G, B, U, S, A, G, X, U, F], m1: [A, I, U, G, A, F, A, S, I, U, A, G, B, S, A, U, X],
  w2: [U, S, A, G, U, U, S, A, B, U, G, S, U, A, I, U, S, X, U, A, G, U, S, B, U, S, F, U, A, U, S, G, I, U],
  m2: [U, A, G, U, A, S, U, A, B, A, U, I, U, S, A, U, F, G, S, A, U, X, U, S, U, A, G, U, I, S, U, F]};
