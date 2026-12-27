// Station 1: Kamerafahrt. st(t, [x, y, z] Kamera, a Blick nach rechts in Grad, p Blick nach oben in Grad, weite Bildwinkel quer in Grad, abstand der Schärfe, blende, {Zusatz}) → Stütze für strecke.js
import {L} from './zeit.js';
const G = Math.PI / 180;
export const st = (t, [x, y, z], a, p, weite, d, blende, o = {}) => [t < 0 ? t + L : t, x + d * Math.sin(a * G) * Math.cos(p * G), y + d * Math.cos(a * G) * Math.cos(p * G), z + d * Math.sin(p * G), -a, -p, 2 * d * Math.tan(weite * G / 2), d, blende, o];
const RUHE = {abend: .55, regen: .35}, FLUG = {abend: .7, regen: .4, blau: 1.25, E: 3.2, kegel: .55};
export const kamera = [
  // vor der Naht: aus der Haltebucht an die Brücke heran
  st(-1.45, [4.15, -8.1, 1.85], -3.2, 1.6, 33, 9, .012, {...RUHE, E: 3.4, kegel: .46, dx: -.6, dy: 2, dz: -.2}),
  st(0, [4.32, -5.25, 1.6], -2.3, 4.2, 32.2, 6.5, .010, {...RUHE, E: 3.7, kegel: .46, dx: .2, dy: 0, dz: -.2}),
  st(1.5, [4.0, -4.75, 1.56], -1.2, 4.0, 36.4, 6.2, .010, {...RUHE, E: 3.7, kegel: .48, dx: .2, dy: 0, dz: -.2}),
  st(2.85, [3.6, -4.6, 1.62], -1.6, 4.0, 44.5, 5.6, .010, {...RUHE, E: 3.6, kegel: .50, dx: .2, dy: 0, dz: -.2}),
  // Nahaufnahme des Schilds
  st(4.4, [4.25, -3.55, 2.28], 4.2, .9, 34, 3.35, .007, {...RUHE, E: 2.2, kegel: .40}),
  st(6.80, [4.45, -3.25, 2.36], 1.6, .9, 31.5, 3.05, .007, {...RUHE, E: 2.2, kegel: .40}),
  // rechts am Schild hoch, über das Tragwerk, hinab in den Nebel
  st(7.92, [5.6, -1.2, 5.4], -10, -5, 40, 11, .012, {...FLUG}),
  st(8.68, [6.3, 5.2, 8.9], -14, -12, 45, 15, .012, {...FLUG}),
  st(9.7, [4.4, 14.5, 9.3], -9, -11, 45, 16, .012, {...FLUG}),
  st(11.0, [1.4, 25.5, 6.6], -1, -9, 40, 15, .016, {regen: .6, abend: .75, E: 3})];
