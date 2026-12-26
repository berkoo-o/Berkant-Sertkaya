// Gemeinsame Zeitwerte für Seite und Stoffrechnung. Maße in Metern, z ist oben. t < 0 = Ende der Schleife (die Flagge steigt), t > 0 = Anfang (sie gleitet hinunter)
import {T, L as LANG} from './zeit.js';
export const L = 3.0, HF = 2.0, NX = 44, NY = 30, FPS = 30, OBEN = 6.72, UNTEN = 2.78, VOR = 90;      // Flagge 3 × 2 m, Oberkante am Mast oben und unten; VOR = Stoffbilder vor t = 0
const fahrt = (t, T0, T1, A, B) => {t -= T0; const D = T1 - T0, V = 1 / (D - A / 2 - B / 2); if (t <= 0) return 0; if (t >= D) return 1; if (t < A) return V * t * t / (2 * A); if (t < D - B) return V * (t - A / 2); const r = D - t; return 1 - V * r * r / (2 * B);};
export const hoch = t => t < 0 ? UNTEN + (OBEN - UNTEN) * fahrt(t, T.flaggeHinauf[0] - LANG, 0, 0.35, 0.55) : OBEN + (UNTEN - OBEN) * fahrt(t, ...T.flaggeHinab, 0.30, 0.55);      // z der oberen Flaggenecke am Mast
