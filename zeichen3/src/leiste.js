// Zeichenleiste: sechs Felder, die sich nach jeder Auflösung füllen. Zeichen 3 (A am Laster) bleibt absichtlich offen und behält sein Fragezeichen. Maße: schrift/schrift.css (#leiste)
import {B, E, im, cl, ss} from './zeit.js';
const I = ['<circle cx="30" cy="30" r="27" fill="#F0B41C"/><path d="M12 26h30l5 5-4 6H13l-5-6z M21 25l3-7h12l4 7z M6 19.500h18v3H6z" fill="#14130f"/><path d="M8 41h44M30 41v14" stroke="#14130f" stroke-width="2.600"/>',
  '<path d="M9 12l16-5v46H9z" fill="#14161c"/><rect x="13.500" y="19" width="7" height="24" fill="#fff"/><path d="M51 12L35 7v46h16z" fill="#14161c"/><circle cx="43" cy="23" r="4.500" fill="#fff"/><circle cx="43" cy="39" r="4.500" fill="#fff"/>',
  '<rect x="5" y="9" width="50" height="42" rx="3" fill="#fff" stroke="#9aa3b2" stroke-width="2.500"/><path d="M21 44L30 16l9 28M24.200 34h11.600" fill="none" stroke="#111" stroke-width="3.600"/>',
  '<rect x="13" y="5" width="20" height="50" rx="3" fill="#dfe4ea"/><path d="M13 21l20-6v17l-20 6z" fill="#14161c"/><path d="M36 14a12 13 0 0 1 0 26z" fill="#1f62d8"/>',
  '<clipPath id="bk"><rect x="18" y="3" width="24" height="54" rx="2"/></clipPath><g clip-path="url(#bk)"><rect x="18" y="3" width="24" height="54" fill="#fff"/><path d="M42-9v18L18 33V15zM42 27v18L18 69V51z" fill="#C1121C"/></g><rect x="18" y="3" width="24" height="54" rx="2" fill="none" stroke="#7a1218" stroke-width="1.500"/>',
  '<path d="M30 7L54 25v6H6v-6z" fill="#F07A1A"/><rect x="25.500" y="31" width="9" height="26" fill="#F2C400"/>'];
const T = [B('fuenf') - .2, E('pfosten') + .1, E('komm') + .1, E('studien') + .1, E('bake') + .1, E('dach') + .1], AN = B('fuenf') - .25, AUS = B('naht') + .3;
const h = document.createElement('div'); h.id = 'leiste'; h.style.opacity = 0;
h.innerHTML = I.map((s, i) => `<div><div class="l" style="position:absolute;inset:0">?</div><div class="v" style="position:absolute;inset:0"><svg viewBox="0 0 60 60">${s}</svg>${i === 2 ? '<span style="position:absolute;border-radius:50%;background:#F47A00;color:#fff;text-align:center">?</span>' : ''}</div></div>`).join('');
document.getElementById('ov').append(h); const F = [...h.querySelectorAll('.v')];
export function setLeiste(t) {h.style.opacity = ss(AN, AN + .3, t) * (1 - ss(AUS - .25, AUS, t)); F.forEach((e, i) => {const q = cl((t - Math.max(T[i], AN + .05)) / .42), p = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2; e.style.opacity = cl(q * 5); e.style.transform = `scale(${.3 + .7 * p})`;});}
