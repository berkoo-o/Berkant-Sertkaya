// Zeichenleiste: sechs Felder, die sich nach jeder Auflösung füllen. Zeichen 3 (NEM) bleibt absichtlich offen und behält sein Fragezeichen.
import {B, E, cl, ss} from './zeit.js';
const T = (s, g, c = '#14161c', y = 40) => `<text x="30" y="${y}" text-anchor="middle" font-family="Inter Tight" font-weight="800" font-size="${g}" letter-spacing="-.5" fill="${c}">${s}</text>`;
const I = [T('F3', 34, '#C1121C', 42), T('0589', 24, '#14161c', 38), T('NEM', 24, '#14161c', 38), T('P1', 34, '#14161c', 42), `<path d="M30 3L57 30 30 57 3 30z" fill="#F79428" stroke="#14130f" stroke-width="2.4"/>${T('1.4', 20, '#14130f', 37)}`, T('8 m', 28, '#14161c', 40)];
const Z = [B('fuenf') - .2, E('fehlt') + .1, E('komm') + .1, E('p1') + .1, E('karton') + .1, E('abstand') + .1], AN = B('fuenf') - .25, AUS = B('naht') + .3;
const h = document.createElement('div'); h.id = 'leiste'; h.style.opacity = 0;
h.innerHTML = I.map((s, i) => `<div><div class="l" style="position:absolute;inset:0">?</div><div class="v" style="position:absolute;inset:0"><svg viewBox="0 0 60 60">${s}</svg>${i === 2 ? '<span style="position:absolute;border-radius:50%;background:#F47A00;color:#fff;text-align:center">?</span>' : ''}</div></div>`).join('');
document.getElementById('ov').append(h); const F = [...h.querySelectorAll('.v')];
export function setLeiste(t) {h.style.opacity = ss(AN, AN + .3, t) * (1 - ss(AUS - .25, AUS, t)); F.forEach((e, i) => {const q = cl((t - Math.max(Z[i], AN + .05)) / .42), p = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2; e.style.opacity = cl(q * 5); e.style.transform = `scale(${.3 + .7 * p})`;});}
