// Kamera Station 4: Lenkrad mit Gasgenerator, Airbag. Zeilen wie in f1.js
import {richtung, ORTE, V} from '../orte.js';
const [X, Y] = ORTE.lenkrad.p, FL = V(X, Y, 1.05).addScaledVector(richtung(ORTE.lenkrad.az + 106), .100), MI = V(X, Y, 1.05);
// auf(t, Ziel, Abstand, Blick rechts, Blick hoch, Bildwinkel, Neigung, zur Seite, hoch): Kamera schaut aus diesem Abstand auf das Ziel, das um (seit, hoch) Meter aus der Bildmitte rückt; Schärfe auf dem Ziel
const auf = (t, z, d, az, el, hf, ro = 0, seit = 0, hoch = 0) => {const r = richtung(az, el), q = richtung(az + 90, 0), p = z.clone().addScaledVector(r, -d).addScaledVector(q, seit); return [t, p.x, p.y, p.z + hoch, az, el, hf, d, ro];};
export const F4 = [[32.75, 8.74, 26.42, 1.07, -14, -1.5, 40, .58, 0],
  auf(33.10, FL, .385, -14, -2.5, 39.5, 0, .004, .006), auf(33.95, FL, .352, -13.5, -2.8, 39, 0, .003, .006), auf(34.45, FL, .362, -17, -2.8, 40, 0, -.012, .006), auf(35.05, FL, .372, -16, -2.8, 40.5, 0, -.012, .004), auf(35.42, FL, .47, -11, -2.5, 42, 0, 0, -.012), auf(35.66, FL, .52, -7, -2, 43, 0, 0, -.004),
  auf(36.05, MI, .78, 18, -3, 45, 0, 0, .03), auf(36.40, MI, .90, 44, -3.5, 46, 0, .01, .035), auf(36.80, MI, .90, 59, -3.5, 46, 0, .02, .035), auf(37.90, MI, .84, 61, -3.2, 46, 0, .02, .035), auf(38.12, MI, .86, 61, -3.2, 46.5, 0, .02, .03), auf(38.60, MI, 1.02, 60.5, -3, 48, 0, .0, .02), auf(38.85, MI, 1.06, 60, -3.5, 49, 0, -.05, .01),
  [39.05, 7.5, 26.7, 1.05, 60, -5, 50, 1.6, 0]];
export const L4 = [[32.8, .003, 3, 4.5, -.5, -1.0, .7], [33.2, .0040, 2.2, 4.5, -.5, -1.0, .7], [35.1, .0050, 2.2, 4.5, -.5, -1.0, .7], [36.5, .0042, 2.6, 4, -1.0, -.6, .8], [38.4, .0042, 3, 4, -1.0, -.6, .8], [39, .004, 5, 4, -1.0, -.6, .8]];
