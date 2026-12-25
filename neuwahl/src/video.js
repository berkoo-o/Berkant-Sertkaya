// Seite des Films. window.renderFrame(f) zeichnet Bild f (bei ?fps=50 Sekunde f/50) unabhängig von der Reihenfolge.
// Adresse: ?fps=50 · ?n=48 Teilbilder · ?z=8 Zeitstufen · ?t=<s> Standbild · ?ohne (ohne Text) · ?nur=4,6 (nur diese Stationen) · ?cam=x,y,z,az,ho,breite,abstand,blende (feste Kamera)
import {filmBauen} from './film.js'; import {L} from './zeit.js'; import {setOv} from './ov.js';
const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 50), N = +(Q.get('n') || 48), Z = +(Q.get('z') || 8); if (Q.has('ohne')) document.body.classList.add('ohne');
await Promise.all(['800 60px "Inter Tight"', '600 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f, 'Wäre 328→')));
const film = await filmBauen(document.getElementById('gl'), {nur: Q.has('nur') ? Q.get('nur').split(',').map(Number) : null}); if (Q.has('cam')) film.cam = Q.get('cam').split(',').map(Number);
window.setT = t => {film.bild(t, N, Z); setOv(((t % L) + L) % L);}; window.TOTAL = Math.round(L * FPSQ); window.renderFrame = f => {window.setT(f / FPSQ); const g = film.w.r.getContext(), p = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p);};
window.FILM = film; window.INFO = film.w.r.info; window.KAM = film.kam; window.EREIGNISSE = film.ereignisse; window.setT(+(Q.get('t') || 0)); window.ready = true;
