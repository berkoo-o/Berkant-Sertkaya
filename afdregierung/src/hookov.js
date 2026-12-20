// Gemeinsame Einblendungen für die drei Einstiegs-Tests (hookA/B/C): Untertitel, Titel, Quellenzeile.
// Zeiten aus afdregierung/voice/words_neu_take1.json (Take 1 der neuen Stimme vom 20.12.2026):
// „Die AfD.“ 0,08–1,44 s · „Was wäre, wenn sie regiert?“ 1,84–3,52 s · „Was könnte sie sofort ändern, und was wäre blockiert?“ 3,89–7,12 s · „Erst einmal …“ ab 7,26 s
export const WT = {die: 0.08, afd: 0.40, afdEnd: 1.44, q1: 1.84, regiert: 2.80, q1End: 3.52, q2: 3.89, sofort: 4.48, blockiert: 6.36, q2End: 7.12, next: 7.26};
export const TOTAL_S = 7.5;                        // Länge der Test-Clips in Sekunden (window.TOTAL = TOTAL_S * 30)
export const AFD = 0x1a8fdc, AFDS = '#1a8fdc';     // AfD-Blau wie in hunderttage/afdverbot (Fraktionsfarbe der Wahlgrafiken, kein Logo)
export const RED = '#E01E2B';
const SUBS = [[0.0, 1.62, 'Die AfD.'], [1.72, 3.72, 'Was wäre, wenn sie regiert?'], [3.80, 7.5, 'Was könnte sie sofort ändern, und was wäre blockiert?']];
const $ = id => document.getElementById(id);
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const eo = x => 1 - Math.pow(1 - x, 3);
let last = '';
// o.big: großes „Die AfD.“ oben links (Stil #num, 136 px) von 0 bis o.bigOut; danach Titel „Was wäre, wenn die AfD regiert?“ ab o.titleIn.
// o.light: helle Fassung (dunkle Schrift). o.src: Quellenzeile.
export function overlay(t, o = {}) {
  document.body.classList.toggle('light', !!o.light);
  const s = SUBS.find(([a, b]) => t >= a && t < b), st = s ? s[2] : '';
  if (st !== last) {$('sub').textContent = st; last = st;}
  const bigOut = o.bigOut ?? 1.72, titleIn = o.titleIn ?? 1.80;
  const num = $('num');
  if (o.big) {num.innerHTML = 'Die AfD.'; const a = t < bigOut ? 1 : 1 - clamp((t - bigOut) / 0.18); num.style.opacity = a; num.style.transform = `translateY(${(-(1 - a) * 10).toFixed(1)}px)`;}
  else num.style.opacity = 0;
  const ti = $('title'), a = eo(clamp((t - titleIn) / 0.3));
  ti.innerHTML = 'Was wäre, wenn die<br>AfD regiert?'; ti.style.opacity = a; ti.style.transform = `translateY(${((1 - a) * 14).toFixed(1)}px)`;
  $('src').textContent = o.src ?? 'Modell vereinfacht';
}
