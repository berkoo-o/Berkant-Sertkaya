// Station 7: Lichtring im Boden vor der ersten Reihe, geteilt wie ein echter Kalender (Monate, Fünftage- und Tagesstriche). Ein Läufer mit Lichtschweif fährt durch 2027 und 2028 bis zum 26. Januar 2029,
// die Jahreszahl in der Mitte klappt wie ein Fallblatt um, dann leuchtet das Wahlfenster 26. Januar bis 25. März 2029 auf.
import * as THREE from 'three'; import {wort} from '../../neuwahl/src/zeit.js';
export const MITTE = {x: 0, y: .35}, R1 = 2.28, R2 = 3.02;
export const VON = 47.6, BIS = 52.4;
const MON = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365], F0 = 25 / 365, F1 = 84 / 365;   // Tage je Monatsbeginn, 26. Januar 0 Uhr und 25. März 24 Uhr
export function bauen(D) {
  const {P} = D, {s5, sm, cl, metall, fase, rund, zyl, dreh, netz, gravur, schrift, leuchte, wortKoerper, verschmelze, PI} = P, g = new THREE.Group(); g.position.set(MITTE.x, MITTE.y, 0);

  // ---------- Ring: zwei gedrehte Reifen, dazwischen die Lichtbahn, Schrauben auf dem äußeren Reifen ----------
  const F = new THREE.Group(), reif = (a, b, h, f) => netz(dreh([[a, -.03], [b, -.03], [b, h - .010], [b - .012, h], [a + .012, h], [a, h - .010]], 180), metall(f, {strich: 'kreis', rau: .25, env: 1.5})); g.add(F); F.add(reif(R1 - .075, R1, .040, '#8b95a0'), reif(R2, R2 + .125, .034, '#79838e'));
  F.add(netz(new THREE.RingGeometry(R1 - .010, R1 + .004, 180, 1), leuchte([.65, .76, .95], .8), [0, 0, .041], [0, 0, 0], false));
  const pol = (w, r) => [Math.sin(w * 2 * PI) * r, Math.cos(w * 2 * PI) * r]; {const K = [], S = []; for (let i = 0; i < 24; i++) {const [x, y] = pol((i + .5) / 24, R2 + .064); K.push([zyl(.025, .014, 18, .021), x, y, .040]); S.push([fase(.034, .007, .004, .001), x, y, .0475, 0, 0, i * 2.4]);} F.add(netz(verschmelze(K), metall('#c3cbd3', {rau: .22, env: 1.5}), [0, 0, 0], [0, 0, 0], false), netz(verschmelze(S), new THREE.MeshBasicMaterial({color: '#06070a'}), [0, 0, 0], [0, 0, 0], false));}
  const U = {u: {value: 0}, an: {value: 0}, fe: {value: 0}, auf: {value: 0}}, bahn = netz(new THREE.RingGeometry(R1, R2, 240, 1), new THREE.ShaderMaterial({uniforms: U, transparent: true, depthWrite: false, vertexShader: 'varying vec2 p; void main(){ p = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `varying vec2 p; uniform float u, an, fe, auf; const float MO[12] = float[12](${MON.slice(0, 12).map(m => (m / 365).toFixed(6)).join(', ')});
      // Strich der halben Breite b (m) im Abstand d (m); feiner als ein Bildpunkt wird er blasser statt zu flimmern
      float lin(float d, float b, float fw){ return (1. - smoothstep(b - fw * .5, b + fw * .7, d)) * min(1., 2.4 * b / fw); }
      float teil(float w, float n, float b, float r, float fw){ return lin(abs(fract(w * n + .5) - .5) / n * 6.2831853 * r, b, fw); }
      void main(){ float r = length(p), fw = max(fwidth(p.x), fwidth(p.y)) + 1e-5, w = fract(atan(p.x, p.y) / 6.2831853 + 1.), v = (r - ${R1}) / ${(R2 - R1).toFixed(3)}, um = 6.2831853 * r, mo = 0.;
        for (int i = 0; i < 12; i++) { float d = abs(w - MO[i]); d = min(d, 1. - d) * um; mo = max(mo, lin(d, .0085, fw)); }
        float tag = teil(w, 365., .0032, r, fw) * step(.945, v), fuenf = teil(w, 73., .0045, r, fw) * step(.905, v), innen = teil(w, 365., .0030, r, fw) * (1. - step(.040, v));
        vec3 c = vec3(.62, .72, .88) * (.95 * mo + .50 * tag + .62 * fuenf + .40 * innen) + vec3(.010, .012, .016) * smoothstep(.0, .3, v);
        float spalt = teil(w, 73., .0050, r, fw), zone = smoothstep(.055, .075, v) * (1. - smoothstep(.505, .525, v)) * (1. - .55 * spalt), im = step(${F0.toFixed(6)}, w) * step(w, ${F1.toFixed(6)});
        if (u > 0.) { float d = fract(u - w + 1.), spur = d < min(u, 1.) ? 1. : 0., zu = 1. - .72 * fe; c += vec3(.72, .84, 1.) * spur * zone * ((.26 + .62 * exp(-d * 3.2)) * zu + 1.5 * exp(-d * 40.) * (1. - fe)); }
        float f1 = mix(${F0.toFixed(6)}, ${F1.toFixed(6)}, auf), fen = step(${F0.toFixed(6)}, w) * step(w, f1); vec3 warm = vec3(1., .83, .50);
        c = mix(c, vec3(0.), fen * zone * .8) + warm * fen * (zone * 1.12 + .085); float ra = min(min(abs(w - ${F0.toFixed(6)}), abs(w - f1)) * um, min(v, 1. - v) * ${(R2 - R1).toFixed(3)}); c += warm * step(.001, auf) * step(${(F0 - .0012).toFixed(6)}, w) * step(w, f1 + .0012) * lin(ra, .011, fw) * 1.35;
        gl_FragColor = vec4(c * an + vec3(.0045, .005, .006) * an, an); }`}), [0, 0, .010], [0, 0, 0], false); bahn.renderOrder = 2; g.add(bahn);
  const MO = ['JAN', 'FEB', 'MÄR', 'APR', 'MAI', 'JUN', 'JUL', 'AUG', 'SEP', 'OKT', 'NOV', 'DEZ'].map((n, i) => {const w = (MON[i] + MON[i + 1]) / 730, t = gravur(.66, .24, (c, b, h) => schrift(c, n, b / 2, h * .80, h * .88, {w: 700, sp: .03}), {px: 420}); t.neu(1); t.rotation.order = 'ZXY'; t.rotation.set(-PI / 2, 0, -w * 2 * PI + (i > 3 && i < 8 ? PI : 0)); t.position.set(...pol(w, R1 + .535), .016); t.renderOrder = 3; g.add(t); return t;});
  // Läufer: gefräster Schlitten auf der Innenschiene, seine Vorderkante ist die leuchtende Marke
  const LG = new THREE.Group(), LS = new THREE.Group(), LK = netz(fase(.022, .47, .034, .005), leuchte([.86, .94, 1], 2.4), [.004, 0, .046], [0, 0, 0], false); F.add(LG); LG.add(LS); LS.position.y = R1 + .185; LS.add(netz(rund(.15, .50, .060, .014), metall('#c6cfd8', {rau: .22, env: 1.6}), [-.085, 0, .045]), netz(fase(.10, .20, .016, .005), metall('#3a424b', {rau: .3}), [-.085, .06, .080]), LK);

  // ---------- Jahreszahl: Fallblatt in einem versenkten Rahmen, vorn das alte, hinten das neue Jahr ----------
  const YK = .36, BK = 3.56, HK = 1.30, FK = new THREE.Group(), KL = new THREE.Group(), GR = 1.27, TI = .10, DP = .046; FK.position.y = YK; g.add(FK);
  const grube = netz(new THREE.PlaneGeometry(BK + .06, HK + .06), new THREE.MeshBasicMaterial({color: '#010102', transparent: true}), [0, YK, .005], [0, 0, 0], false); grube.renderOrder = 2; g.add(grube);
  const ra = metall('#7d8792', {rau: .26, env: 1.4}); FK.add(netz(verschmelze([[fase(BK + .15, .045, .05, .010), 0, HK / 2 + .052, .016], [fase(BK + .15, .045, .05, .010), 0, -HK / 2 - .052, .016], [fase(.045, HK + .08, .05, .010), BK / 2 + .052, 0, .016], [fase(.045, HK + .08, .05, .010), -BK / 2 - .052, 0, .016]]), ra)); for (const s of [-1, 1]) FK.add(netz(rund(.10, .20, .10, .02), ra, [s * (BK / 2 + .075), 0, .045]), netz(zyl(.032, .13, 24), metall('#c9d1d9', {rau: .2}), [s * (BK / 2 + .075), 0, .055], [0, PI / 2, 0]));
  g.add(KL); KL.position.set(0, YK, .040); KL.add(netz(rund(BK, HK, DP, .012), metall('#1a1f25', {rau: .38, env: .9, stark: .7}))); const me = metall('#ffffff', {rau: .30, env: 1.7, strich: 'x', stark: .5}); me.emissive.set('#a9b6c6'); me.emissiveIntensity = .11; const J = ['2027', '2028', '2029'].map((j, i) => {const k = wortKoerper(j, GR, TI, .016, {sperr: .004, bogen: 16}), q = new THREE.Group(); k.g.rotateX(-PI / 2); k.g.translate(0, -GR * .365, TI / 2 + DP / 2); q.add(netz(k.g, me)); KL.add(q); q.rotation.x = -PI * (i + 1); return q;});
  const zeile = (t, y) => {const o = gravur(3.0, .50, (c, b, h) => schrift(c, t, b / 2, h * .80, h * .88, {w: 700}), {px: 460}); o.neu(1); o.rotation.x = -PI / 2; o.position.set(0, y, .014); o.renderOrder = 3; g.add(o); return o;}, FE = [zeile('26. Januar', -.86), zeile('bis 25. März', -1.36)];

  // ---------- Ablauf: gleichmäßige Fahrt (Anlauf .45 s, Auslauf .22 s), zwei volle Jahre und 25 Tage ----------
  const a0 = 49.30, a1 = wort('zwei') - .05, an_ = .45, ab_ = .22, WEG = 2 + F0, vm = WEG / (a1 - a0 - (an_ + ab_) / 2), lauf = t => {const x = cl(t - a0, 0, a1 - a0), y = a1 - a0 - ab_; return x < an_ ? vm * x * x / an_ / 2 : x < y ? vm * (x - an_ / 2) : WEG - vm * (a1 - a0 - x) ** 2 / ab_ / 2;}, bei = k => {let a = a0, b = a1; for (let i = 0; i < 40; i++) {const m = (a + b) / 2; if (lauf(m) < k) a = m; else b = m;} return a;}, wechsel = [48.86, bei(1), bei(2), 52.02];   // aus dem leeren Blatt auf 2027, 2028, 2029 und zurück auf das leere Blatt
  // Klappe: fällt beschleunigt herum (Mitte genau auf dem Jahreswechsel), schlägt an und federt zweimal kurz nach
  const DU = .32, klappe = (w, t) => {const u = (t - w) / DU + .52; if (u <= 0) return 0; if (u < .74) return (u / .74) ** 2; const x = (u - .74) / .26; return x > 1.6 ? 1 : 1 - .045 * Math.abs(Math.sin(PI * x * 1.25)) * Math.exp(-x * 1.9) * (1 - cl((x - 1.2) / .4));};
  // Metallteile blenden beim Kommen und Gehen, statt flach durch den Boden zu rutschen
  const BLASS = new Set(); for (const o of [F, FK, KL.children[0]]) o.traverse(m => {if (m.material) {m.material.transparent = true; BLASS.add(m.material);}});
  const lam = D.lampe({p: [-4.5, -7, 9], z: [0, MITTE.y, .1], c: '#f3f6ff', I: 4.2, w: .36, pen: .7, dunst: .12, streu: .3});
  return {g, ereignisse: [{t: a0, bis: a1, art: 'ring_laeuft', x: 0, staerke: 1}, {t: wechsel[1] + .07, art: 'jahr_klack', x: 0, staerke: .7}, {t: wechsel[2] + .07, art: 'jahr_klack', x: 0, staerke: .8}],
    stelle(t) {
      g.visible = t > VON && t < BIS; lam.an = g.visible ? sm(48.4, 49.2, t) * (1 - sm(51.95, 52.3, t)) : 0; if (!g.visible) return; const an = sm(48.2, 49.1, t) * (1 - sm(51.98, 52.30, t)), da = sm(47.7, 48.5, t) * (1 - sm(52.0, 52.30, t)); BLASS.forEach(m => m.opacity = da);
      U.an.value = an; bahn.visible = an > .002; U.u.value = lauf(t); U.fe.value = sm(a1 - .10, a1 + .15, t); U.auf.value = s5(a1 - .04, a1 + .28, t); LG.rotation.z = -lauf(t) * 2 * PI; {const v = (lauf(t + .02) - lauf(t - .02)) / .04 / vm; LK.scale.x = 1 + 1.1 * v; LK.material.userData.set(2.4 - .9 * v);}   // in Fahrt breiter, damit die Zeitstufen ineinander übergehen
      MO.forEach((m, i) => m.glut(an * (.95 + (i < 3 ? .75 : -.45) * U.fe.value))); FE.forEach((o, i) => o.glut(1.25 * sm(a1 + .02 + i * .05, a1 + .22 + i * .05, t) * (1 - sm(51.98, 52.22, t))));
      const k = wechsel.map(w => klappe(w, t)); grube.material.opacity = sm(48.0, 48.5, t) * (1 - sm(52.1, 52.32, t)); KL.rotation.x = PI * (k[0] + k[1] + k[2] + k[3]); J.forEach((q, i) => {q.visible = k[i] > .02 && k[i + 1] < .93;});}};
}
