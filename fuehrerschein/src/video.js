// Ablauf: holt je Zeitpunkt die zuständige Szene, legt Licht, Grund und das langsame Schweben dazu. Jedes Bild hängt nur von t ab, am Rand gilt t modulo L.
//   ?fps=50 · ?n=24 Teilbilder · ?t=Startzeit · ?ohne = ohne Text · ?spiel = läuft ab. Karten und Kacheln entstehen erst beim ersten Gebrauch, ?nur=2 braucht es deshalb nur, damit Szene 2 auch außerhalb ihrer Zeit allein steht.
import * as B from './buehne.js'; import {L, FPS, SZENE, VORLAUF, RUECKEN} from './zeit.js'; import {TAU, gleit, mix} from './bewegung.js';
import * as s1 from './s1_hook.js'; import * as s2 from './s2_datum.js'; import * as s3 from './s3_brille.js'; import * as s4 from './s4_automatik.js'; import * as s5 from './s5_bus.js'; import * as s6 from './s6_offen.js'; import {setOv} from './ov.js';
const M = [s1, s2, s3, s4, s5, s6], Q = new URLSearchParams(location.search), N = +(Q.get('n') || 24), F = +(Q.get('fps') || FPS), NUR = +(Q.get('nur') || 0), OFFEN = .016;   // Belichtungszeit eines Bilds
await Promise.all(M.map((m, i) => (!NUR || NUR === i + 1) && m.szene.laden?.()));
const mod = t => {t = ((t % L) + L) % L; return t >= L - VORLAUF ? t - L : t;};   // -0,40 … L - 0,40
// Schweben: eine sehr langsame Fahrt, die sich mit der Schleife schließt, damit nie etwas ganz stillsteht. Zwei Lichtzüge wandern über alles, was glänzt
const w = (t, k, p = 0) => Math.sin(TAU * (k * t / L + p)), schweben = t => ({sx: 6 * w(t, 7) + 2.5 * w(t, 11, .3), sy: 5 * w(t, 8, .2) + 2 * w(t, 13, .6), r: .0022 * w(t, 6, .1), z: 1 + .0055 * w(t, 9, .4)});
const zug = (t, k, p, weite) => {const u = (((t * k / L + p) % 1) + 1) % 1; return -1500 + (3000 + weite) * u;};
const rueck = (t, i) => RUECKEN.reduce((a, r) => a + r[i] * gleit(r[0], r[1], t, .3, .45), 0);
function film(t) {
  t = mod(t); const nr = NUR || SZENE_BEI(t), m = M[nr - 1].szene, v = m.ansicht ? m.ansicht(t) : {}, s = schweben(t);
  B.ansicht({...v, z: (v.z || 1) * s.z, r: (v.r || 0) + s.r, sx: (v.sx || 0) + s.sx, sy: (v.sy || 0) + s.sy}); B.licht({glanz: v.glanz || [zug(t, 8, .46, 0), zug(t, 5, .1, 400)], licht: .16 * w(t, 4, .3)});
  B.grund({welle: [.42 * w(t, 1), .42 * w(t, 1, .25)], gx: (v.gx || 0) + rueck(t, 2), gy: (v.gy || 0) + rueck(t, 3), warm: v.warm, dunkel: v.dunkel || 0});
  const vor = M[nr - 2]?.szene, nach = M[nr]?.szene; if (!NUR && vor?.nach && t < SZENE[nr - 1][1] + vor.nach) vor.zeichne(t); m.zeichne(t); if (!NUR && nach?.vor && t > SZENE[nr + 1][0] - nach.vor) nach.zeichne(t); B.saum(v.saum || 0);}   // Reste der alten Szene liegen unter der neuen, Vorboten der nächsten darüber
const SZENE_BEI = t => {for (let i = 1; i <= 6; i++) if (t < SZENE[i][1]) return i; return 6;};
window.EREIGNISSE = M.flatMap(m => m.EREIGNISSE || []).sort((a, b) => a.t - b.t); window.SZENE = SZENE; window.LAENGE = L; window.TOTAL = Math.round(L * F);
window.setT = (t, n = N) => {t = ((t % L) + L) % L; B.ausgabe(t, n, OFFEN, film, Math.round(t * 50) / 50); setOv(t);}; window.renderFrame = f => window.setT(f * L / window.TOTAL);
if (Q.has('ohne')) document.body.classList.add('ohne'); window.setT(+(Q.get('t') || 0)); window.ready = true;
if (Q.has('spiel')) {const a = performance.now(), f = () => {window.setT((performance.now() - a) / 1000 * (+Q.get('spiel') || 1) + +(Q.get('t') || 0), 2); requestAnimationFrame(f);}; f();}
