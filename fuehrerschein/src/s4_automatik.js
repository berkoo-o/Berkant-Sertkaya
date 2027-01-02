// Szene 4 „Automatik“ (35,83 bis 38,67): Karte B (Rückseite) gleitet über den Zettel, die 78 hebt sich groß nach links ab, rechts fällt die Schaltkulisse schwer auf die Karte. Auf „nur Automatik“ fahren ihre Gassen zur geraden Gasse P R N D zusammen, der Knauf rastet auf D ein.
// Alles bleibt innerhalb der Kartenfläche liegen, bis Szene 5 es mit Karte A zudeckt.
import * as B from './buehne.js'; import * as K from './karten.js'; import * as R from './requisiten.js'; import {cl, mix, lmix, ss, gleit, rein, raus, puls, ruck, haltung} from './bewegung.js'; import {SZENE, MITTE, W} from './zeit.js';
const PI = Math.PI, [VON, BIS] = SZENE[4], T = {rein: [VON, 36.29], hebt: [36.18, 36.68], fall: [36.42, 36.79], k: [W('nur', 37) + .01, 37.74], rast: [37.62, 37.92]};
const SS = .78, PLATTE = {x: 765, y: 985}, ZAHL = {x: 281, y: 985, h: 290, r: -.02, luft: 24}, FPS = 50;
let PLATZ, KNAUF;
const umbau = t => gleit(...T.k, t, .16, .30), takt = t => Math.round(t * FPS) / FPS;   // die Kulisse wird je Bild einmal gemalt
function karteB(t) {const u = gleit(...T.rein, t, .14, .58), s = t - T.fall[1], o = haltung({x: 1760, y: 1010, s: .67, r: .15, luft: 120}, MITTE, u); o.kipp = PI; o.y += 10 * ruck(s, 4.6, 10); o.r += .007 * ruck(s, 4, 9); o.s *= 1 - .010 * ruck(s, 4.6, 10); return o;}
function zahl(t) {const [p, e] = T.hebt; if (t < p) return null; const u = gleit(p, e, t, .28, .42), sitz = {...K.stelle('B.78', karteB(t)), luft: .4}, o = haltung(sitz, ZAHL, u), s = t - T.fall[1], d = puls(t, W('nur', 37) - .04, .1, .4); o.y -= 46 * Math.sin(PI * u); o.h *= (1 + .10 * Math.sin(PI * u)) * (1 + .035 * d); o.luft += 26 * Math.sin(PI * u); o.blitz = .9 * puls(t, p - .02, .12, .8) + .35 * d;
  o.y -= 16 * puls(t, T.fall[1], .07, .16); o.r += .018 * ruck(s, 3.6, 8); const q = t - 37.98; o.scan = q > 0 && q < .6 ? mix(-2, 2, q / .6) : -999; return o;}
function platte(t) {const [p, e] = T.fall; if (t < p) return null; const w = cl((t - p) / (e - p)) ** 1.75, s = t - e, r = t - T.rast[1], k = s > 0 ? ruck(s, 4.6, 9) : 0; return {x: PLATTE.x, y: mix(-360, PLATTE.y, w) - 9 * (s > 0 ? Math.abs(ruck(s, 3.4, 10)) : 0) + 4 * ruck(r, 7, 12), g: SS * mix(1.16, 1, w) * (1 - .022 * k + .006 * ruck(r, 6, 12)), r: .07 * (1 - w) + .010 * (s > 0 ? ruck(s, 3.4, 9) : 0), luft: mix(130, 11, w)};}

export const szene = {
  nach: .5, async laden() {await R.laden(); KNAUF = B.motiv(R.knauf()); R.schaltung({skala: 1.6}); PLATZ = B.zeichnung(640, 720, (g, k, an) => g.drawImage(R.schaltung({skala: 1.6, k, aktiv: 'D', licht: an}).bild, 0, 0, 640, 720), 1.6);},
  ansicht(t) {const l = t - T.fall[1], r = t - T.rast[1], nah = gleit(36.85, 37.95, t) * (1 - gleit(38.02, 38.64, t)); return {x: 540 + 14 * nah, y: 985, z: 1 + .045 * nah + .010 * ruck(l, 3.4, 9), sx: 4 * ruck(l, 7, 11), sy: 13 * ruck(l + .008, 6, 10) * (l > 0) + 5 * ruck(r, 8, 13), r: .004 * ruck(l, 5, 9)};},
  zeichne(t) {
    K.karte('B', {...karteB(t), marken: [K.marke('B.78')]}); const z = zahl(t), p = platte(t); if (z) K.kachel('B.78', z); if (!p) return;
    const q = takt(t), k = umbau(q), an = ss(T.rast[1] - .04, T.rast[1] + .06, q), fertig = q > T.rast[1] + .12; B.bild(PLATZ.neu(fertig ? 'fertig' : q < T.k[0] ? 'hand' : q.toFixed(2), q < T.k[0] ? 0 : k, fertig ? 1 : an), {x: p.x, y: p.y, b: 640 * p.g, r: p.r, luft: p.luft, schatten: 1.1});
    const dl = .9 * puls(t, T.rast[1] - .03, .09, .8) + .28 * ss(T.rast[1], T.rast[1] + .2, t); {const c = Math.cos(p.r), s = Math.sin(p.r), u = 81 * p.g, v = 180 * p.g; B.schein({x: p.x + u * c - v * s, y: p.y + u * s + v * c, b: 46 * p.g, h: 54 * p.g, weite: 40 * p.g, farbe: [1, .62, .08], deckend: .2, darueber: .5, kraft: .7 * dl, zuschnitt: {x: p.x + 81 * p.g, y: p.y, b: 118 * p.g, h: 474 * p.g, ecke: 28 * p.g, r: p.r}});}   // das D leuchtet im dunklen Feld
    // Knauf: steht im Leerlauf, wandert mit der Gasse und rastet unten auf D ein
    const kk = umbau(t), lx = mix(260, 212, ss(.30, .72, kk)), w = gleit(...T.rast, t, .42, .10), s = t - T.rast[1], ly = mix(360, 540, w) - 11 * Math.abs(ruck(s, 5, 12)), dx = (lx - 320) * p.g, dy = (ly - 360) * p.g, kl = 1 + .05 * Math.sin(PI * w) - .03 * ruck(s, 6, 12);
    B.bild(KNAUF, {x: p.x + dx * Math.cos(p.r) - dy * Math.sin(p.r), y: p.y + dx * Math.sin(p.r) + dy * Math.cos(p.r), b: 196 * p.g * .98 * kl, r: p.r, luft: 13 + 10 * Math.sin(PI * w), schatten: 1.2});},
};
// ---------- Ereignisse für den Ton ----------
export const EREIGNISSE = [{t: T.rein[0], was: 'karte_schiebt', dauer: .45, x: .5}, {t: T.rein[1] - .04, was: 'karte_landet', dauer: .2, x: 0}, {t: T.hebt[0], was: 'abheben', dauer: .4, x: -.1}, {t: T.fall[1], was: 'platte_schlaegt_auf', dauer: .4, x: .42}, {t: T.k[0], was: 'gassen', dauer: T.k[1] - T.k[0], x: .42}, {t: T.rast[0], was: 'hebel', dauer: T.rast[1] - T.rast[0], x: .26}, {t: T.rast[1], was: 'einrasten', dauer: .2, x: .26}];
