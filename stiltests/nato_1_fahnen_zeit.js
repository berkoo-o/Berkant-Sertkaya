// Gemeinsame Zeitwerte für Seite und Stoffrechnung. Maße in Metern, z ist oben.
export const L = 3.0, HF = 2.0, NX = 44, NY = 30, FPS = 30, OBEN = 6.72, UNTEN = 2.78;      // Flagge 3 × 2 m, Oberkante am Mast oben und unten
const T0 = 0.05, T1 = 2.45, A = 0.30, B = 0.55, V = 1 / (T1 - T0 - A / 2 - B / 2);
export function sink(t) {t -= T0; const D = T1 - T0; if (t <= 0) return 0; if (t >= D) return 1; if (t < A) return V * t * t / (2 * A); if (t < D - B) return V * (t - A / 2); const r = D - t; return 1 - V * r * r / (2 * B);}
export const hoch = t => OBEN + (UNTEN - OBEN) * sink(t);      // z der oberen Flaggenecke am Mast
