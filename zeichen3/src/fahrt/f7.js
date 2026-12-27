// Kamerafahrt Station 7: Haltebucht und Naht. Gerechnet und erklärt in ../../UMBAU.md, zusammengesetzt in ../strecke.js. y zählt hier ab der hinteren Stoßstange des Lasters (Bezug 'L1' bzw. 'L2').
// F7: [t, x, y, z der KAMERA, Blick rechts (Grad), Blick hoch (Grad), Bildwinkel quer (Grad), Schärfe (m), Neigung (Grad, + = nach rechts)]
export const F7 = [
  [49.20, 0.7, -2.3, 4.1, 0, -10, 56, 7, 7, 'L2'],
  [49.65, 2.7, -2.9, 1.7, 9, 2, 52, 4, 3, 'L2'],
  [50.15, 3.78, -2.8, 1.6, 7, 4, 44, 3, 0, 'L2'],
  [50.65, 4.35, -1.74, 1.98, 4, 0.4, 31.5, 1.75, 0, 'L2'],
  [52.27, 4.5, -1.56, 2.02, 5, -0.6, 31.5, 1.56, 0, 'L2'],
  [52.64, 3.55, -1.7, 1.5, 9, 1, 46, 3, -6, 'L2'],
  [53.00, 2.95, 1, 0.72, 13, 4.5, 58, 3, -4, 'L2'],
  [53.45, 2.92, 7.1, 0.55, 9, 5, 59, 5, 2, 'L2'],
  [53.90, 3.2, 11.3, 0.42, 2, 4, 55, 12, 4, 'L2'],
  [54.40, 3.7, 13.05, 0.36, -2, 3, 45, 18, 2, 'L2'],
  [55.10, 4.2, 14.1, 0.42, -4.6, 4.6, 34, 18, 0, 'L2'],
  [55.90, 4.72, 14.95, 1.05, -6.8, 3.4, 25.5, 13, 0, 'L2'],
];
// LICHT7: [t, Blende (Linsenradius), Lichtweite (m, wohin unser Scheinwerfer zielt), E Stärke, Kegel, dx, dy, dz (verschiebt das Lichtziel), blau, abend, regen]
export const LICHT7 = [
  [49.20, .004, 9.0, 2.5, .38, 0, 0, 0, 1, 1, 1],
  [50.65, .005, 2.2, 2.8, .40, 0, 0, 0, 1, 1, 1],
  [52.27, .005, 2.0, 2.8, .40, 0, 0, 0, 1, 1, 1],
  [53.00, .003, 6.0, 2.9, .44, 0, 0, 0, 1, 1, 1],
  [53.90, .003, 11, 3.2, .42, 0, 0, 0, 1, .82, .72],
  [54.60, .006, 14, 3.3, .42, 0, 0, -.1, 1, .64, .48],
  [55.90, .012, 10, 3.5, .43, .1, 0, -.2, 1, .55, .35],
];
