// Zahl und Grafik oben für die Abstimmung im Bundesrat (18.12.2026). Drei Varianten nach dem Entwurf des Typografie-Agenten:
// A „Halbrund“ (69 Sitzpunkte wie am Wahlabend, Zahl in der Mitte), B „Ergebnistafel“ (Ja groß, Enthaltung und Nein kleiner, feine Linie),
// C „Zielring“ (Ring mit Zahl, daneben Überschrift und kleine Tabelle). Rot #E01E2B nur für die Mehrheitsmarke bei 35.
// buildOverlay({v, light, LAND, tv, t0}) baut das HTML einmal; update(t) setzt den Stand zur Zeit t (Sekunden).
// tv(L) = Zeitpunkt, zu dem die Stimmen des Landes L gezählt werden; t0 = Beginn der Einblendung.
const NS = 'http://www.w3.org/2000/svg';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a));
const eo = x => 1 - Math.pow(1 - x, 3), eio = x => x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2, eoq = x => 1 - (1 - x) * (1 - x);
const eback = (x, c = 1.6) => 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
const NAME = {BW: 'Baden-Württemberg', BY: 'Bayern', BE: 'Berlin', BB: 'Brandenburg', HB: 'Bremen', HH: 'Hamburg', HE: 'Hessen', MV: 'Mecklenburg-Vorpommern',
  NI: 'Niedersachsen', NW: 'Nordrhein-Westfalen', RP: 'Rheinland-Pfalz', SL: 'Saarland', SN: 'Sachsen', ST: 'Sachsen-Anhalt', SH: 'Schleswig-Holstein', TH: 'Thüringen'};
const CSS = `
#ovx{position:absolute;inset:0;pointer-events:none;color:var(--ink);font-family:Poppins}
body.ovl{--ink:#17181c;--ink2:rgba(23,24,28,.6);--empty:rgba(23,24,28,.08);--emptyRing:rgba(23,24,28,.2);--ja:#2aa886;--nein:#3a3d44;--enth:#a9b0ba;--red:#E01E2B}
body.ovd{--ink:#ffffff;--ink2:rgba(255,255,255,.72);--empty:rgba(255,255,255,.14);--emptyRing:rgba(255,255,255,.34);--ja:#46b98f;--nein:#868b94;--enth:#c9ced6;--red:#E01E2B}
body.ovd #ovx .sh{text-shadow:0 2px 18px rgba(0,0,0,.45)}
body.ovd #ovx i.nein{box-shadow:0 0 0 1.5px rgba(255,255,255,.4)}
#ovx .kick{font-family:'Inter Tight';font-weight:600;font-size:24px;line-height:1;letter-spacing:.14em;text-transform:uppercase;color:var(--ink2)}
#ovx .num{font-family:'Inter Tight';font-weight:800;font-variant-numeric:tabular-nums;line-height:1}
#ovx .dot{display:inline-block;border-radius:50%}
#ovx .ja{background:var(--ja)} #ovx .nein{background:var(--nein)} #ovx .enth{background:var(--enth)}
#ovx svg{position:absolute;left:0;top:0;overflow:visible}
#ovx .mlab{position:absolute;font-family:'Inter Tight';font-weight:600;font-size:21px;letter-spacing:.02em;color:var(--ink2);white-space:nowrap}
#ovx .mlab b{font-weight:700;color:var(--ink)} #ovx .mlab .er{display:inline-block}
/* A */
#ovx.A .big{position:absolute;left:0;right:0;top:414px;text-align:center;font-size:136px;letter-spacing:-4px}
#ovx.A .von{position:absolute;left:0;right:0;top:562px;text-align:center;font-weight:500;font-size:27px;color:var(--ink2)}
#ovx.A .leg{position:absolute;left:0;right:0;top:612px;text-align:center;font-weight:500;font-size:24px;line-height:1;color:var(--ink)}
#ovx.A .leg span{margin:0 13px;white-space:nowrap}
#ovx.A .leg .dot{width:15px;height:15px;margin-right:9px;position:relative;top:-1px}
#ovx.A .leg b{font-family:'Inter Tight';font-weight:800;margin-left:6px;display:inline-block;min-width:1.25em;text-align:left;font-variant-numeric:tabular-nums}
/* B */
#ovx.B .kick{position:absolute;left:80px;top:212px}
#ovx.B .cols{position:absolute;left:80px;top:258px;width:920px;display:flex;align-items:flex-end}
#ovx.B .col{display:flex;flex-direction:column}
#ovx.B .c1{width:400px} #ovx.B .c2{width:290px} #ovx.B .c3{width:230px}
#ovx.B .clab{font-family:'Inter Tight';font-weight:700;font-size:23px;line-height:1;letter-spacing:.1em;text-transform:uppercase;color:var(--ink);display:flex;align-items:center;gap:10px;margin-bottom:10px}
#ovx.B .clab i{display:inline-block;width:14px;height:14px;border-radius:3px}
#ovx.B .c1 .num{font-size:176px;letter-spacing:-5px;margin-left:-8px;margin-top:-12px;margin-bottom:-6px}
#ovx.B .c2 .num,#ovx.B .c3 .num{font-size:84px;letter-spacing:-2px}
#ovx.B .who{font-weight:500;font-size:23px;line-height:1.3;color:var(--ink2);margin-top:14px;height:60px}
#ovx.B .who span{display:block}
#ovx.B .bar{position:absolute;left:80px;top:577px;width:920px;height:12px}
#ovx.B .bar div{position:absolute;top:0;height:12px}
#ovx.B .tick{position:absolute;top:566px;width:4px;height:34px;border-radius:2px;background:var(--red)}
#ovx.B .mlab{top:610px}
/* C */
#ovx.C .kick{position:absolute;left:80px;top:212px}
#ovx.C .big{position:absolute;left:80px;width:300px;text-align:center;font-size:118px;letter-spacing:-4px}
#ovx.C .von{position:absolute;left:80px;width:300px;text-align:center;font-family:'Inter Tight';font-weight:600;font-size:24px;letter-spacing:.02em;color:var(--ink2)}
#ovx.C .head{position:absolute;left:430px;top:262px;width:570px;height:100px;font-family:'Inter Tight';font-weight:700;font-size:44px;line-height:1.1;letter-spacing:-.6px}
#ovx.C .head div{position:absolute;left:0;top:0}
#ovx.C .rows{position:absolute;left:430px;top:388px;width:570px;font-size:23px;line-height:1}
#ovx.C .row{display:flex;align-items:baseline;padding:9px 0;border-top:1.5px solid var(--empty)}
#ovx.C .row .dot{width:14px;height:14px;margin-right:12px;position:relative;top:-1px;flex:none}
#ovx.C .row .k{font-weight:500;color:var(--ink);width:150px}
#ovx.C .row .n{font-family:'Inter Tight';font-weight:800;font-size:30px;width:60px;text-align:right;margin-right:22px;font-variant-numeric:tabular-nums}
#ovx.C .row .w{font-weight:400;color:var(--ink2)}
#ovx.C .row .bar{width:5px;height:20px;border-radius:3px;background:var(--red);margin:0 16.5px 0 4.5px;position:relative;top:2px;flex:none}
#ovx.C .row .er{display:inline-block}
`;
const el = (tag, at, par) => {const e = document.createElementNS(NS, tag); for (const k in at) e.setAttribute(k, at[k]); par.appendChild(e); return e;};
const div = (cls, html, par) => {const d = document.createElement('div'); if (cls) d.className = cls; if (html != null) d.innerHTML = html; par.appendChild(d); return d;};

export function buildOverlay({v = 'A', light = false, LAND, tv, t0 = 0, pulses = []}) {
  if (!document.getElementById('ovxcss')) {const s = document.createElement('style'); s.id = 'ovxcss'; s.textContent = CSS; document.head.appendChild(s);}
  document.body.classList.add(light ? 'ovl' : 'ovd');
  const root = div('', null, document.getElementById('ov')); root.id = 'ovx'; root.classList.add(v);
  const css = getComputedStyle(document.body), col = k => css.getPropertyValue('--' + k).trim();
  const T = L => tv(L), TOT = {J: 0, N: 0, E: 0}; for (const L of LAND) TOT[L.s] += L.v;
  // Stand je Kategorie: weich wachsend (0,22 s) und als rollende Zahl (0,14 s)
  const grow = (s, t) => LAND.reduce((a, L) => a + (L.s === s ? L.v * eo(seg(t, T(L), T(L) + 0.22)) : 0), 0);
  const roll = (s, t) => Math.round(LAND.reduce((a, L) => a + (L.s === s ? L.v * eo(seg(t, T(L), T(L) + 0.14)) : 0), 0));
  let crossT = 99; {let c = 0; for (const L of [...LAND].sort((a, b) => T(a) - T(b))) if (L.s === 'J') {c += L.v; if (c >= 35) {crossT = T(L); break;}}}
  const pul1 = (t, a) => t < a ? 0 : t < a + 0.12 ? eoq(seg(t, a, a + 0.12)) : 1 - eio(seg(t, a + 0.12, a + 0.4));
  const pulse = t => 1 + 0.3 * Math.max(pul1(t, crossT), ...pulses.map(a => pul1(t, a)));
  const mlab = (par, extra = '') => {const m = div('mlab sh', '<b>35</b> für die Mehrheit<span class="er">&nbsp;· erreicht</span>', par); return m;};
  const showEr = (m, t) => {const e = m.querySelector('.er'), k = eo(seg(t, crossT, crossT + 0.25)); e.style.opacity = k; e.style.transform = `translateX(${-6 * (1 - k)}px)`;};
  const upd = [];
  if (v === 'A') {
    const svg = el('svg', {width: 1080, height: 700}, root), cx = 540, cy = 522, R = 262, r = 150, d = 25, ns = [12, 16, 19, 22];
    const rad = [0, 1, 2, 3].map(i => r + (R - r) * i / 3), seats = [];
    rad.forEach((rr, i) => {for (let j = 0; j < ns[i]; j++) {const th = Math.PI - j * Math.PI / (ns[i] - 1); seats.push({x: cx + rr * Math.cos(th), y: cy - rr * Math.sin(th), th, rr});}});
    seats.sort((a, b) => b.th - a.th || a.rr - b.rr);
    // Füllzeit je Sitz: Ja von links in Abstimmungsreihenfolge, Nein von rechts, Enthaltung schließt an Nein an (feste Blöcke aus dem Endstand)
    const order = [...LAND].sort((a, b) => T(a) - T(b)); let ja = 0, ne = 68, en = 68 - TOT.N;
    for (const L of order) for (let j = 0; j < L.v; j++) {const s = L.s === 'J' ? seats[ja++] : L.s === 'N' ? seats[ne--] : seats[en--]; s.ft = T(L) + j * 0.02; s.c = L.s;}
    for (const s of seats) {s.ring = el('circle', {cx: s.x, cy: s.y, r: d / 2 - 1.5, fill: 'none', stroke: col('emptyRing'), 'stroke-width': 2}, svg);
      s.dot = el('circle', {cx: s.x, cy: s.y, r: d / 2, fill: col({J: 'ja', N: 'nein', E: 'enth'}[s.c])}, svg);}
    const needle = el('line', {x1: cx, y1: cy - R - 44, x2: cx, y2: cy - R + 12, stroke: col('red'), 'stroke-width': 4, 'stroke-linecap': 'round'}, svg);
    const m = mlab(root); Object.assign(m.style, {left: '554px', top: '216px'});
    const big = div('big num sh', '0', root), von = div('von sh', 'von 69 Stimmen für die Prüfung eines AfD-Verbots', root);
    const leg = div('leg sh', '<span><i class="dot ja"></i>Ja<b>0</b></span><span><i class="dot enth"></i>Enthaltung<b>0</b></span><span><i class="dot nein"></i>Nein<b>0</b></span>', root), lb = leg.querySelectorAll('b');
    upd.push(t => {seats.forEach((s, i) => {const e = seg(t, t0 + 0.05 + i * 0.004, t0 + 0.3 + i * 0.004); s.ring.setAttribute('opacity', e * (t < s.ft ? 1 : 1 - seg(t, s.ft, s.ft + 0.12)));
        const k = seg(t, s.ft, s.ft + 0.22); s.dot.setAttribute('opacity', seg(t, s.ft, s.ft + 0.12)); s.dot.setAttribute('r', (d / 2) * (0.4 + 0.6 * eback(k)));});
      const p = pulse(t); needle.setAttribute('transform', `translate(${cx} ${cy - R - 16}) scale(1 ${p}) translate(${-cx} ${-(cy - R - 16)})`);
      big.textContent = roll('J', t); lb[0].textContent = roll('J', t); lb[1].textContent = roll('E', t); lb[2].textContent = roll('N', t); showEr(m, t);});
  }
  if (v === 'B') {
    div('kick sh', 'Bundesrat · Prüfung eines AfD-Verbots', root);
    const cols = div('cols', null, root), mk = (cls, lab, c, size) => {const cc = div('col ' + cls, null, cols); div('clab sh', `<i class="${c}"></i>${lab}`, cc); const n = div('num sh', '0', cc); const w = div('who sh', '', cc); return {n, w};};
    const cJ = mk('c1', 'Ja', 'ja'), cE = mk('c2', 'Enthaltung', 'enth'), cN = mk('c3', 'Nein', 'nein');
    const bar = div('bar', null, root), Wd = 920, unit = Wd / 69, gap = 4;
    const segd = (c, rr) => {const d = div('', null, bar); Object.assign(d.style, {background: c, borderRadius: rr}); return d;};
    const rail = segd(col('empty'), '6px'); Object.assign(rail.style, {left: '0px', width: Wd + 'px'});
    const sJ = segd(col('ja'), '6px 0 0 6px'), sE = segd(col('enth'), '0'), sN = segd(col('nein'), '0 6px 6px 0');
    const x35 = 80 + 35 * unit - 2, tick = div('tick', null, root); tick.style.left = x35 + 'px';
    const m = mlab(root); m.style.left = (x35 - 1) + 'px';
    const names = (s, t) => LAND.filter(L => L.s === s && t >= T(L)).map(L => NAME[L.k]); let lastE = '', lastN = '';
    upd.push(t => {const J = grow('J', t), E = grow('E', t), N = grow('N', t);
      Object.assign(sJ.style, {left: '0px', width: Math.max(0, J * unit - (J > 0.01 ? gap / 2 : 0)) + 'px', opacity: J > 0.01 ? 1 : 0});
      Object.assign(sN.style, {left: (Wd - N * unit + gap / 2) + 'px', width: Math.max(0, N * unit - gap / 2) + 'px', opacity: N > 0.01 ? 1 : 0});
      Object.assign(sE.style, {left: (Wd - (TOT.N + E) * unit + gap / 2) + 'px', width: Math.max(0, E * unit - gap) + 'px', opacity: E > 0.01 ? 1 : 0});
      cJ.n.textContent = roll('J', t); cE.n.textContent = roll('E', t); cN.n.textContent = roll('N', t);
      const jl = LAND.filter(L => L.s === 'J' && t >= T(L)).length; cJ.w.textContent = jl === 1 ? '1 Land' : jl + ' Länder';
      const e_ = names('E', t).map(n => `<span>${n}</span>`).join(''), n_ = names('N', t).map(n => `<span>${n}</span>`).join('');
      if (e_ !== lastE) {cE.w.innerHTML = e_; lastE = e_;} if (n_ !== lastN) {cN.w.innerHTML = n_; lastN = n_;}
      for (const [box, s] of [[cE.w, 'E'], [cN.w, 'N']]) {const ls = LAND.filter(L => L.s === s && t >= T(L)); [...box.children].forEach((sp, i) => sp.style.opacity = eo(seg(t, T(ls[i]), T(ls[i]) + 0.2)));}
      tick.style.transform = `scaleY(${pulse(t)})`; showEr(m, t);});
  }
  if (v === 'C') {
    div('kick sh', 'Bundesrat · Abstimmung', root);
    const svg = el('svg', {width: 1080, height: 700}, root), cx = 230, cy = 426, rr = 136, sw = 22, g = 1.6, u = 360 / 69;
    const pt = a => [cx + rr * Math.sin(a * Math.PI / 180), cy - rr * Math.cos(a * Math.PI / 180)];
    const arcD = (a0, a1) => {if (a1 - a0 <= 0.2) return 'M0 0'; const [x0, y0] = pt(a0), [x1, y1] = pt(a1); return `M${x0} ${y0} A${rr} ${rr} 0 ${a1 - a0 > 180 ? 1 : 0} 1 ${x1} ${y1}`;};
    el('circle', {cx, cy, r: rr, fill: 'none', stroke: col('empty'), 'stroke-width': sw}, svg);
    const aJ = el('path', {fill: 'none', stroke: col('ja'), 'stroke-width': sw}, svg), aE = el('path', {fill: 'none', stroke: col('enth'), 'stroke-width': sw}, svg), aN = el('path', {fill: 'none', stroke: col('nein'), 'stroke-width': sw}, svg);
    const a35 = 180, s_ = Math.sin(a35 * Math.PI / 180), c_ = -Math.cos(a35 * Math.PI / 180), mx = cx + rr * s_, my = cy + rr * c_;
    const mark = el('line', {x1: cx + (rr - sw / 2 - 8) * s_, y1: cy + (rr - sw / 2 - 8) * c_, x2: cx + (rr + sw / 2 + 8) * s_, y2: cy + (rr + sw / 2 + 8) * c_, stroke: col('red'), 'stroke-width': 4, 'stroke-linecap': 'round'}, svg);
    const big = div('big num sh', '0', root); big.style.top = (cy - 74) + 'px'; const von = div('von sh', 'von 69', root); von.style.top = (cy + 40) + 'px';
    const head = div('head sh', null, root), h1 = div('', 'Stimmen für die Prüfung<br>eines AfD-Verbots', head), h2 = div('', 'Mehrheit für die Prüfung<br>eines AfD-Verbots', head);
    const rows = div('rows sh', null, root), row = (c, k) => {const r_ = div('row', `<i class="dot ${c}"></i><span class="k">${k}</span><span class="n">0</span><span class="w"></span>`, rows); return {n: r_.querySelector('.n'), w: r_.querySelector('.w')};};
    const rJ = row('ja', 'Ja'), rE = row('enth', 'Enthaltung'), rN = row('nein', 'Nein');
    const m = div('row', '<i class="bar"></i><span class="k">Mehrheit</span><span class="n">35</span><span class="w"><span class="er">erreicht</span></span>', rows);
    upd.push(t => {const J = grow('J', t), E = grow('E', t), N = grow('N', t);
      aJ.setAttribute('d', arcD(0, J * u - (J > 0.3 ? g : 0))); aN.setAttribute('d', arcD(360 - N * u + g / 2, 360)); aE.setAttribute('d', arcD(360 - (TOT.N + E) * u + g / 2, 360 - (TOT.N) * u - g / 2 - (1 - Math.min(1, E)) * 0));
      if (E < 0.05) aE.setAttribute('d', 'M0 0');
      const p = pulse(t); mark.setAttribute('transform', `translate(${mx} ${my}) scale(${p}) translate(${-mx} ${-my})`);
      big.textContent = roll('J', t); rJ.n.textContent = roll('J', t); rE.n.textContent = roll('E', t); rN.n.textContent = roll('N', t);
      const jl = LAND.filter(L => L.s === 'J' && t >= T(L)).length; rJ.w.textContent = jl ? (jl === 1 ? '1 Land' : jl + ' Länder') : '';
      rE.w.textContent = LAND.filter(L => L.s === 'E' && t >= T(L)).map(L => NAME[L.k]).join(', '); rN.w.textContent = LAND.filter(L => L.s === 'N' && t >= T(L)).map(L => NAME[L.k]).join(', ');
      const k1 = eio(seg(t, crossT, crossT + 0.18)), k2 = eo(seg(t, crossT + 0.12, crossT + 0.4)); h1.style.opacity = 1 - k1; h1.style.transform = `translateY(${-18 * k1}px)`; h2.style.opacity = k2; h2.style.transform = `translateY(${18 * (1 - k2)}px)`; showEr(m, t);});
  }
  return {root, update(t) {const k = eo(seg(t, t0 + 0.05, t0 + 0.45)); root.style.opacity = k; root.style.transform = `translateY(${14 * (1 - k)}px)`; for (const f of upd) f(t);}, crossT};
}
