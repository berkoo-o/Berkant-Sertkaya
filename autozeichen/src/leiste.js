// Zeichenleiste: sechs Felder, die sich nach jeder Auflösung füllen. Zeichen 6 (Pfeil) bleibt absichtlich offen und behält sein Fragezeichen. Maße: schrift/schrift.css (#leiste)
import {B, E, cl, ss} from './zeit.js';
const I = ['<circle cx="30" cy="30" r="25" fill="#c9ced6" stroke="#5d6673" stroke-width="3"/><path d="M19 17h22v14q0 11-11 16-11-5-11-16z" fill="#E0B400" stroke="#111" stroke-width="3"/>',
  '<circle cx="30" cy="30" r="25" fill="#F5C400" stroke="#111" stroke-width="3"/><path d="M30 30L8.3 17.5A25 25 0 0 0 8.3 42.5z" fill="#111"/><circle cx="30" cy="30" r="10" fill="#F5C400" stroke="#111" stroke-width="3"/>',
  '<path d="M4 50L19 22l6 9L34 10l22 40z" fill="none" stroke="#111" stroke-width="4.5" stroke-linejoin="round"/><path d="M34 27v18M26.2 31.500l15.600 9M41.800 31.500l-15.600 9" stroke="#111" stroke-width="3.6" stroke-linecap="round"/>',
  '<rect x="3" y="16" width="54" height="28" rx="14" fill="none" stroke="#111" stroke-width="4"/><text x="30" y="37.500" font-family="Inter Tight" font-weight="800" font-size="20" text-anchor="middle" fill="#111">1024</text>',
  '<path d="M17 47Q6 26 17 11M43 47Q54 26 43 11M17 47h26" fill="none" stroke="#C98A00" stroke-width="5.500" stroke-linecap="round"/><path d="M30 14v17" stroke="#C98A00" stroke-width="6" stroke-linecap="round"/><circle cx="30" cy="39" r="3.400" fill="#C98A00"/>',
  '<path d="M22 12l22 18-22 18z" fill="#111"/>'];
const T = [B('fuenf') - .2, E('balken') + .1, E('alpine') + .1, E('dot') + .1, E('hufeisen') + .1, E('pfeil') + .1], AN = B('fuenf') - .25, AUS = B('naht') + .3;
const h = document.createElement('div'); h.id = 'leiste'; h.style.opacity = 0;
h.innerHTML = I.map((s, i) => `<div><div class="l" style="position:absolute;inset:0">?</div><div class="v" style="position:absolute;inset:0"><svg viewBox="0 0 60 60">${s}</svg>${i === 5 ? '<span style="position:absolute;border-radius:50%;background:#F47A00;color:#fff;text-align:center">?</span>' : ''}</div></div>`).join('');
document.getElementById('ov').append(h); const F = [...h.querySelectorAll('.v')];
export function setLeiste(t) {h.style.opacity = ss(AN, AN + .3, t) * (1 - ss(AUS - .25, AUS, t)); F.forEach((e, i) => {const q = cl((t - Math.max(T[i], AN + .05)) / .42), p = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2; e.style.opacity = cl(q * 5); e.style.transform = `scale(${.3 + .7 * p})`;});}
