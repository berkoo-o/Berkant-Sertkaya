// Textebene der function.-Videos: schrift.css legt Schrift, Größe und Lage fest, dieses Modul setzt die Zeilen und bewegt sie. Jedes Bild wird nur aus der Zeit berechnet.
//   ov.js:  import {textebene} from '../../schrift/schrift.js';   export const setOv = textebene({TITEL, SUB, QUELLEN, FOLGEN, WORTE});
//   TITEL   [['t' | 'n', von, bis, 'HTML', {neu: s}], …]   von < 0 = steht in Bild 0 fertig da · „328 → 245“ wird von selbst zu altem Wert, Pfeil und neuem Wert, „neu“ = Sekunde, in der die neue Zahl gesprochen wird
//   SUB     [[von, bis, 'Satz'], …]   Umbruch nach Sinn, „|“ erzwingt ihn · QUELLEN [[ab, 'Text'], …] · FOLGEN [von, bis] · WORTE [['Wort', von, bis], …] (nur nötig, wenn ein Satz auf zwei Untertitel verteilt werden muss)
const $ = i => document.getElementById(i), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), ss = (a, b, x) => {x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x);}, aus = x => 1 - (1 - cl(x)) ** 3;
export const BREIT = 912, SUBBREIT = 806; // höchste Breite von Titel und Untertitel
const F = await Promise.all([600, 700, 800].map(g => document.fonts.load(`${g} 48px "Inter Tight"`, 'Aäß„ğ'))); // wartet, bis die Schrift da ist, sonst stimmen die Messungen nicht
if (F.some(l => !l.length)) throw new Error('schrift.css fehlt: <link rel="stylesheet" href="../schrift/schrift.css"> in den Kopf der Seite setzen');

const ctx = (g, px, ls, ws) => {const c = document.createElement('canvas').getContext('2d'); c.font = `${g} ${px}px "Inter Tight"`; c.letterSpacing = `${ls * px}px`; c.wordSpacing = `${ws * px}px`; return s => c.measureText(s).width;};
const wSub = ctx(600, 48, .006, .04), wTitel = ctx(800, 104, -.013, .02), K = document.createElement('canvas').getContext('2d');

// ---- Zeilenumbruch nach Sinn: getrennt wird nach Satzzeichen oder vor Präposition, Artikel, Bindewort; nie nach Artikel, Präposition, Zahl oder Beiwort, und kein Wort bleibt allein ----
const VORN = /^(der|die|das|den|dem|des|ein|eine|einen|einem|einer|und|oder|aber|denn|weil|dass|ob|wenn|als|wie|in|im|an|am|auf|aus|bei|beim|bis|durch|für|gegen|mit|nach|ohne|pro|seit|über|um|unter|von|vom|vor|zu|zum|zur|zwischen|nicht|rund|jeder|jede|jedes|Millionen|Milliarden)$/i, FUER = /^(ich|du|er|sie|es|wir|ihr|man|sich)$/,
  FUERWORT = /^(der|die|das|den|dem)$/, PRAEP = /^(in|im|an|am|auf|aus|bei|beim|durch|für|gegen|mit|nach|ohne|seit|über|um|unter|von|vom|vor|zu|zum|zur|zwischen|nicht)$/; // „schaffen das | im Schnitt“: vor einer Präposition ist „das“ kein Artikel
export function umbruch(s, breit = wSub, max = SUBBREIT) { // → Zeilen, oder null, wenn der Satz nicht in zwei Zeilen passt
  if (s.includes('|')) return s.split('|').map(l => l.trim()); if (breit(s) <= max) return [s];
  const w = s.split(' '); let b = null;
  for (let i = 1; i < w.length; i++) {
    const l = w.slice(0, i).join(' '), r = w.slice(i).join(' '), bl = breit(l), br = breit(r), v = w[i - 1], n = w[i]; if (Math.max(bl, br) > max) continue;
    let k = Math.abs(bl - br) / max * 1.1; if (i === 1 || i === w.length - 1) k += .9;
    if (/[,.:;!?]$/.test(v)) k -= .5; else if (!(FUERWORT.test(v) && PRAEP.test(n)) && (VORN.test(v) || /\d$/.test(v))) k += 1; else if (/^[a-zäöü].*(en|er|es|em|e)$/.test(v) && /^[A-ZÄÖÜ]/.test(n)) k += .7;
    if (/^(und|oder)$/.test(n) && /^[A-ZÄÖÜ]/.test(v) && /^[A-ZÄÖÜ]/.test(w[i + 1] || '')) k += .7; else if (VORN.test(n) && !/^(Millionen|Milliarden|nicht)$/.test(n)) k -= .2;
    if (FUER.test(n)) k += .5; if (!b || k < b[0]) b = [k, [l, r]];
  } return b && b[1];}
export function teile(s, breit = wSub, max = SUBBREIT) { // Satz, der nicht in zwei Zeilen passt, auf mehrere Untertitel nacheinander verteilen
  const u = umbruch(s, breit, max), w = s.split(' '), g = breit(s); let b = null; if (u || w.length < 4) return [u || [s]];
  for (let i = 2; i < w.length - 1; i++) {const v = w[i - 1]; let k = Math.abs(breit(w.slice(0, i).join(' ')) / g - .5) * 2; if (/[,.:;!?]$/.test(v)) k -= .6; else if (VORN.test(v) || /\d$/.test(v)) k += 1; else if (VORN.test(w[i])) k -= .3; if (!b || k < b[0]) b = [k, i];}
  return [...teile(w.slice(0, b[1]).join(' '), breit, max), ...teile(w.slice(b[1]).join(' '), breit, max)];}

// ---- Optische Kante: senkrechte Stämme stehen genau auf x 84, Rundungen und Schrägen ragen 1 % darüber hinaus ----
export function kante(e) {
  const c = (e.textContent.trim() || 'H')[0], s = getComputedStyle(e); if (e.firstElementChild?.className.includes?.('q')) return;
  K.font = `${s.fontWeight} 200px "Inter Tight"`; const vor = -K.measureText(c).actualBoundingBoxLeft / 200, ueber = /[OCGQSÖ02-9etcosadqg]/.test(c) ? .010 : /[WVYATJ1]/.test(c) ? .012 : 0;
  e.style.marginLeft = `${(-(vor + ueber) * parseFloat(s.fontSize)).toFixed(2)}px`;}

export function zaehle(e, wert, laeuft) { // laufende Zahl: 167.000 → 30.000. Nur solange sie läuft, sind alle Ziffern gleich breit, damit nichts wackelt; steht sie, sitzt sie wieder genau auf der linken Kante
  e.textContent = Math.round(wert).toLocaleString('de-DE'); e.classList.toggle('tab', !!laeuft); const z = e.closest('.z'); if (laeuft) z.style.marginLeft = '-.055em'; else kante(z);}

const zeile = l => {const z = document.createElement('span'); z.className = 'z'; z.append(...l); return z;};
export function satz(e) { // vorhandenes HTML eines .t oder .n in Zeilen zerlegen, Pfeil zeichnen, zu breite Zeilen umbrechen oder schrumpfen, linke Kante ausgleichen
  const Z = [[]], klein = [], sammle = k => [...k.childNodes].forEach(n => {if (n.nodeName === 'BR') Z.push([]); else if (n.nodeName === 'SMALL') klein.push(n); else if (n.nodeName === 'B' && n.classList.contains('h')) {Z.push([]); sammle(n); Z.push([]);} else Z.at(-1).push(n);});
  sammle(e); let L = Z.filter(l => l.some(n => n.textContent.trim())); const titel = e.classList.contains('t');
  if (titel && L.length === 1 && L[0].every(n => n.nodeType === 3)) {const s = L[0].map(n => n.textContent).join('').trim(), u = umbruch(s, wTitel, BREIT); if (u) L = u.map(l => [document.createTextNode(l)]);}
  e.replaceChildren(...L.map(zeile), ...klein);
  for (const z of e.querySelectorAll('.z')) for (const n of [...z.childNodes]) if (n.nodeType === 3 && n.data.includes('→')) {
    const [a, b] = n.data.split('→').map(s => s.trim()), x = document.createElement('span'), i = (k, s) => `<i class="${k}">${s}</i>`, wert = !titel && /^[\d.,]+$/.test(a) && b; x.innerHTML = wert ? i('alt', a) + i('pf', '') + i('neu', b) : a + i('pf', '') + b; n.replaceWith(...x.childNodes);}
  const T = [...e.querySelectorAll('.z')], w = Math.max(...T.map(z => z.offsetWidth)), g = parseFloat(getComputedStyle(e).fontSize);
  if (w > BREIT) {const n = Math.floor(g * BREIT / w); e.style.setProperty('--g', `${n}px`); if (n < g * .75) console.warn(`[Schrift] Titel zu lang, nur noch ${n} px: ${e.textContent}`);}
  [...T, ...klein].forEach(kante); if (T.length > 2) console.warn(`[Schrift] Titel mit ${T.length} Zeilen: ${e.textContent}`); return e;}

export function textebene({TITEL = [], SUB = [], QUELLEN = [], FOLGEN = null, WORTE = []}) {
  const EL = TITEL.map(([k, , , h]) => {const e = document.createElement('div'); e.className = k; e.innerHTML = h; $('tx').append(e); return satz(e);});
  // Der Verlauf reicht bis unter den höchsten Kopfblock und bleibt im ganzen Video gleich, sonst pumpt das Bild
  const tief = Math.max(...EL.map(e => e.offsetTop + e.offsetHeight - (e.querySelector('small') ? 10 : parseFloat(getComputedStyle(e).fontSize) * .15)), 0); if (tief > 300) document.body.style.setProperty('--kopf', `${Math.round(tief)}px`);
  const U = SUB.flatMap(([a, b, s]) => {const T = teile(s), n = T.map(l => l.join(' ').length), g = n.reduce((x, y) => x + y, 0); let t = a, i = 0;
    return T.map((z, k) => {i += n[k]; const erstes = T[k + 1]?.[0].split(' ')[0], w = erstes && WORTE.find(q => q[0] === erstes && q[1] > t && q[1] < b), e = k === T.length - 1 ? b : w ? w[1] : a + (b - a) * i / g, r = {a: t - .06, b: e, z}; t = e; return r;});});
  U.forEach((u, i) => {const n = U[i + 1]; u.weich = !i || u.a - U[i - 1].b >= .24; if (n && n.a - u.b < .24) {u.b = n.a; u.hart = true;} u.h = u.z.map(l => `<span class="z">${l.replace(/&/g, '&amp;').replace(/</g, '&lt;')}</span>`).join('');}); // Lücke zum nächsten Satz unter 0,3 s: der alte Satz bleibt stehen, harter Wechsel
  let letzter = -1, quelle = null;

  return function setOv(t) {
    TITEL.forEach(([k, a, b, , o = {}], i) => {
      const e = EL[i], raus = 1 - cl((t - b + .16) / .16), da = (a < 0 || t >= a) && raus > 0; e.style.visibility = da ? 'visible' : 'hidden'; e.style.opacity = da ? raus : 0; if (!da) return; const T = a < 0 ? 99 : t - a;
      [...e.children].forEach((z, j) => {const q = T - (z.nodeName === 'SMALL' ? .16 : j * .06); z.style.opacity = cl(q / .22); z.style.transform = q < .42 ? `translateY(${((1 - aus(q / .42)) * 22).toFixed(2)}px)` : 'none';});
      const alt = e.querySelector('.alt'), pf = e.querySelector('.pf'), neu = e.querySelector('.neu');
      if (alt) {const N = a < 0 ? 99 : t - (o.neu ?? a + .8); pf.style.opacity = cl((N + .25) / .12); pf.style.transform = `translateX(${(-.12 * (1 - aus((N + .25) / .3))).toFixed(4)}em)`; neu.style.opacity = cl(N / .12); alt.style.opacity = 1 - .36 * cl((N + .05) / .3);}});
    const i = U.findIndex(u => t >= u.a && t < u.b), u = U[i]; if (i !== letzter) {$('sub').innerHTML = u ? u.h : ''; $('sub').querySelectorAll('.z').forEach(kante); letzter = i;}
    $('sub').style.opacity = !u ? 0 : Math.min(u.weich && u.a > 0 ? cl((t - u.a) / .10) : 1, u.hart ? 1 : cl((u.b - t) / .12));
    const k = QUELLEN.findLastIndex(q => t >= q[0]), n = QUELLEN[k + 1], s = k < 0 ? '' : QUELLEN[k][1]; if (s !== quelle) {$('src').textContent = s; kante($('src')); quelle = s;}
    $('src').style.opacity = k < 0 ? 0 : (k ? ss(QUELLEN[k][0], QUELLEN[k][0] + .2, t) : 1) * (n ? 1 - ss(n[0] - .2, n[0], t) : 1);
    if (FOLGEN) {const [a, b] = FOLGEN, e = $('cta'), q = cl((t - a) / .5), pop = 1 + 2.7 * (q - 1) ** 3 + 1.7 * (q - 1) ** 2, v = cl(t - a - .6), nick = Math.sin(Math.PI * 2 * v) ** 2 * (1 - v * .35), o = ss(a, a + .2, t) * (1 - ss(b - .3, b, t)), w = e.offsetWidth;
      e.style.visibility = o > .002 ? 'visible' : 'hidden'; e.style.opacity = o; e.style.transformOrigin = `${w - 51}px 81px`; e.style.transform = `translate(${1003 - w}px,${864 + 7 * nick}px) scale(${.6 + .4 * pop})`;}};}
