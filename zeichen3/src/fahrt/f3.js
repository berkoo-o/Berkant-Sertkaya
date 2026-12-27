// Kamerafahrt Station 3: Das A am fahrenden Laster. Gerechnet und erklärt in ../../UMBAU.md, zusammengesetzt in ../strecke.js. y zählt hier ab der hinteren Stoßstange des Lasters (Bezug 'L1' bzw. 'L2').
// F3: [t, x, y, z der KAMERA, Blick rechts (Grad), Blick hoch (Grad), Bildwinkel quer (Grad), Schärfe (m), Neigung (Grad, + = nach rechts)]
export const F3 = [
  [19.86, -1, -2.7, 0.62, 13, 2.8, 56, 5, 8, 'L1'],
  [20.30, 0.45, -3.4, 0.75, 9, 5, 53, 4.2, 4, 'L1'],
  [20.80, 1.18, -2.8, 1.45, 3, 3.5, 43, 3, 0, 'L1'],
  [21.20, 1.32, -1.78, 1.94, 0, 0.6, 32, 1.75, 0, 'L1'],
  [23.10, 1.24, -1.55, 1.98, 1, 0, 32.5, 1.53, 0, 'L1'],
  [23.55, 0.45, -1.5, 1.55, 6, 1, 45, 2.4, -5, 'L1'],
  [24.00, -0.3, -0.6, 0.85, 15, 3.5, 55, 2.6, -4, 'L1'],
  [24.55, -0.44, 1.1, 0.55, 17, 5, 58, 2.2, 0, 'L1'],
  [25.10, -0.44, 4.1, 0.55, 15, 7, 58, 3, 0, 'L1'],
  [25.60, -0.44, 8.3, 0.75, 13, 7.5, 57, 4, 2, 'L1'],
  [26.10, -0.2, 12.6, 0.72, 9, 4, 57, 8, 7, 'L1'],
];
// LICHT3: [t, Blende (Linsenradius), Lichtweite (m, wohin unser Scheinwerfer zielt), E Stärke, Kegel, dx, dy, dz (verschiebt das Lichtziel), blau, abend, regen]
export const LICHT3 = [
  [20.30, .003, 6.0, 3.1, .38, 0, 0, 0, 1, 1, 1],
  [21.20, .005, 2.2, 2.7, .40, 0, 0, 0, 1, 1, 1],
  [23.10, .005, 2.0, 2.7, .40, 0, 0, 0, 1, 1, .80],
  [24.00, .003, 4.8, 3.1, .48, 0, 0, 0, 1, 1, .45],
  [25.10, .003, 4.4, 3.4, .50, 0, 0, -.1, 1, 1, .35],
  [26.10, .003, 8.0, 3.4, .44, 0, 0, 0, 1, 1, .70],
];
