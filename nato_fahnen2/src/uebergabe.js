// Feste Übergaben zwischen den Teilen: Beide Nachbarn benutzen genau diese Lagen und Orte, dann ist die Naht unsichtbar. Nur ändern, wenn beide Seiten es wissen
import {V, mi, weich, cl} from './kern.js';
// Kamera A → B bei 22,4 s: Beide `kam` liefern von 21,95 bis 22,85 genau AB(t) (davor und danach weich hinein und heraus). Nah am Soldaten, der die deutsche Flagge im Arm zum Europaplatz trägt; die Sonne steht links außerhalb des Bildes
export const AB = t => {const d = t - 22.4; return {pos: [-8.75 - 0.25 * d, -10.15 - 1.5 * d, 1.42], ziel: [-9.22 - 1.75 * d, -7.75 - 1.7 * d, 1.22], br: 1230, D: 2.5, un: 9, roll: -1, weit: 9, c: [-9.5, -8, 0.5], glut: 0.55};};
// Kamera B → C bei 43,2 s: von 42,75 bis 43,65 genau BC(t). Bis 43,4 ruhiges Haltebild: Zehnerstapel vorn links, Münzberg in der Mitte, Panzer dahinter rechts. Danach zieht sie über den alten Standort (−1,6 | −13) zurück, damit Teil C über den Balken hinausfliegen kann
export const BC = t => {const d = t - 43.2, x = cl((t - 43.40) / 0.72), u = x * x * x * (x * (x * 6 - 15) + 10), m = (a, b) => a.map((v, i) => mi(v, b[i], u)); return {pos: m([-3.52 + 0.04 * d, -9.86 + 0.16 * d, 1.08], [-1.6, -13.0 - 0.9 * d, 2.4]), ziel: m([-2.82, -5.94, 0.80], [-1.9, -4.0, 1.5]), br: 1000, D: Math.exp(mi(Math.log(3.3), Math.log(8.5), u)), un: mi(4, 6, u), roll: 0, weit: mi(9, 18, u), c: m([-2.6, -6, 0.3], [-1.5, -5, 0]), kappe: mi(4, 9, u)};};
// Der deutsche Panzer (gemeinsam('panzerDE', …), Einstellungen PZ) steht an der Übergabe B → C still: Bug nach −y, auf der Achse der Zufahrt
export const PZ = {land: 'Deutschland'}, PANZER_BC = {x: 0.6, y: -6.4, gier: 180};
// Schranke an der Zufahrt: weiter draußen als in der ersten Fassung der Regie, damit Panzer samt Rohr davor und dahinter Platz haben. Fahrbahn entlang y, Balken quer
export const SCHRANKE = [0, -16];
// Maß der Münzen (alle, auch die zehn im Makro): 1 = echte Größe
export const MASS = 9;
