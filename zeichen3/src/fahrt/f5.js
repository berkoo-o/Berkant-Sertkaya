// Kamerafahrt Station 5: Baustelle. Gerechnet und erklärt in ../../UMBAU.md, zusammengesetzt in ../strecke.js. Weltmaß.
// F5: [t, x, y, z der KAMERA, Blick rechts (Grad), Blick hoch (Grad), Bildwinkel quer (Grad), Schärfe (m), Neigung (Grad, + = nach rechts)]
export const F5 = [
  [37.45, 2.3, 169.85, 0.62, 0, 2.5, 52, 6, 3],
  [38.10, 2.88, 170.75, 0.8, -1.2, -0.5, 47, 2.6, 2],
  [38.60, 3.1, 170.98, 0.86, -1, -2.2, 45, 2, 0],
  [40.55, 3.14, 171.25, 0.86, 0, -2.8, 44, 1.75, 0],
  [40.95, 2.3, 172.6, 0.72, 3, 0, 50, 4, -5],
  [41.35, 0.9, 176.8, 0.58, 6, 2, 58, 5, -8],
  [41.80, -0.2, 182.6, 0.6, 14.5, 4, 59, 5, -4],
  [42.30, -0.8, 188.9, 0.62, 18, 4, 59, 6, 1],
  [42.75, -0.78, 194.5, 0.6, 24, 3, 58, 8, 2],
];
// LICHT5: [t, Blende (Linsenradius), Lichtweite (m, wohin unser Scheinwerfer zielt), E Stärke, Kegel, dx, dy, dz (verschiebt das Lichtziel), blau, abend, regen]
export const LICHT5 = [
  [38.10, .004, 4.0, 2.4, .42, 0, 0, 0, 1, 1, 1],
  [38.60, .005, 2.4, 2.2, .42, 0, 0, 0, 1, 1, 1],
  [40.55, .005, 2.3, 2.2, .42, 0, 0, 0, 1, 1, 1],
  [41.35, .003, 7.0, 2.5, .42, 0, 0, 0, 1, 1, 1],
  [42.75, .003, 7.5, 2.7, .40, 0, 0, 0, 1, 1, 1],
];
