// Feste Übergaben zwischen den Teilen: Beide Nachbarn benutzen genau diese Lagen und Orte, dann ist die Naht unsichtbar. Nur ändern, wenn beide Seiten es wissen
import {V, mi, weich, cl} from './kern.js';
// Kamera A → B bei 22,4 s: Beide `kam` liefern von 21,95 bis 22,85 genau AB(t) (davor und danach weich hinein und heraus). Blick vom Ring nach links zum Europaplatz, langsam ziehend
export const AB = t => {const d = t - 22.4; return {pos: [2.0 - 4.5 * d, -14.0 - 1.5 * d, 2.2], ziel: [-8.5 - 2 * d, -6.0 - 1.2 * d, 3.6], br: 1080, D: 13, un: 7, roll: -2, weit: 34, c: [-6, -4, 0]};};
// Kamera B → C bei 43,2 s: von 42,75 bis 43,65 genau BC(t). Blick nach +y auf Münzberg (links), Panzer (rechts), dahinter der Ring
export const BC = t => {const d = t - 43.2; return {pos: [-1.6, -13.0 - 0.9 * d, 2.4], ziel: [-1.9, -4.0, 1.5], br: 1000, D: 8.5, un: 6, roll: 0, weit: 18, c: [-1.5, -5, 0]};};
// Der deutsche Panzer (gemeinsam('panzerDE', …), Einstellungen PZ) steht an der Übergabe B → C still: Bug nach −y, auf der Achse der Zufahrt
export const PZ = {land: 'Deutschland'}, PANZER_BC = {x: 0.6, y: -6.4, gier: 180};
// Schranke an der Zufahrt: weiter draußen als in der ersten Fassung der Regie, damit Panzer samt Rohr davor und dahinter Platz haben. Fahrbahn entlang y, Balken quer
export const SCHRANKE = [0, -16];
// Maß der Münzen (alle, auch die zehn im Makro): 1 = echte Größe
export const MASS = 9;
