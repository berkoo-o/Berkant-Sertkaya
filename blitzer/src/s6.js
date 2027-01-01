// Stil 6 „Cockpit“, helle Fassung (Wunsch vom 09.12.2026: „etwas heller, nicht so dunkel, mit ganz vielen Details“, moderne Häuser).
// Blick vom Fahrersitz zur blauen Stunde: vorne rechts blitzt die Säule rot, das HUD zeigt 63 bei Tempo 50, das Handy warnt per Blitzer-App.
// Bausteine: c_base.js (Himmel, Licht, Straße, Kamera), c_houses.js, c_street.js, c_cockpit.js, c_blitzer.js.  Parameter: &f=0…1 Blitz, &p=off|warn|fine Handy.
import {base} from './c_base.js';
import {overlay} from './ov.js';
import {buildBlitzer} from './c_blitzer.js';
const q = new URLSearchParams(location.search);
await overlay('');
const B = await base();
const [mH, mS, mC] = await Promise.all(['c_houses', 'c_street', 'c_cockpit'].map(m => import('./' + m + '.js').catch(e => (console.warn(m, e.message), null))));
mH?.buildHouses(B.ctx);
const S = mS?.buildStreet(B.ctx);
const C = mC?.buildCockpit(B.ctx);
const BL = buildBlitzer(B.ctx, {flash: +(q.get('f') ?? 1)});
C?.hud.set(63, 50); C?.phone.set(q.get('p') || 'warn');
Object.assign(window, {B, S, C, BL});
B.render();
