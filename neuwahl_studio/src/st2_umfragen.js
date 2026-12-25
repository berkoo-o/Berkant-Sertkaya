// Station 2: acht Umfragen als hochkant stehende Glasplatten. Sie fahren nacheinander von hinten (03.12.) nach vorn (22.12.) hoch, jede mit eigenem Balkendiagramm; die nächste verdeckt es bis auf die Kopfzeile (wie Karteikarten).
// Auf „mit aktuellen Umfragen“ schieben sie sich zu einem Glasblock „Durchschnitt“ zusammen: Er hebt sich, die Balken der vorderen Platte rechnen den Schnitt mit. Vor dem nächsten Untertitel (10,48 s) ist alles im Boden.
import * as THREE from 'three'; import {wort} from '../../neuwahl/src/zeit.js';
export const FO = {x: -.2, y: -11.4}, REI = ['linke', 'spd', 'gruene', 'union', 'afd', 'fdp', 'bsw'], NAM = ['Linke', 'SPD', 'Grüne', 'Union', 'AfD', 'FDP', 'BSW'];
// Werte aus drehbuch.json (hinweise): Linke, SPD, Grüne, Union, AfD, FDP, BSW (null = nicht ausgewiesen)
export const UMF = [['Forsa', '22.12.', [10, 15, 16, 20, 28, 3, null]], ['INSA', '21.12.', [9.5, 15, 13.5, 19.5, 29, 4, 3.5]], ['Allensbach', '20.12.', [9.5, 14, 16, 22, 27, 3.5, null]], ['Verian', '18.12.', [11, 13, 16, 20, 29, 3, 3]], ['YouGov', '15.12.', [9, 14, 15, 20, 28, 5, 4]], ['Forschungsgruppe Wahlen', '10.12.', [10, 13, 16, 20, 28, 3, null]], ['GMS', '07.12.', [10, 13, 16, 21, 28, 3, 2]], ['Infratest dimap', '03.12.', [11, 13, 16, 20, 27, 3, null]]];
export function bauen(D) {
  const {P, w: WK} = D, {s5, sm, cl, mix, metall, lack, fase, zyl, netz, gravur, schrift, leuchte, glas, platte, verschmelze, HEXF, LICHTF, PI} = P, g = new THREE.Group(); g.position.set(FO.x, FO.y, 0);
  // Maße: BR Breite, HO sichtbare Höhe der vorderen Platte im Stapel, STU Höhe einer Kopfzeile, AB Abstand im Stapel, ENG Abstand im Block, X Reserve im Boden (so weit hebt sich der Block), DI Glasdicke, NL Grundlinie, B0/B1 Balkenhöhe für 29 % im Stapel und im Block
  const BR = 3.9, HO = 2.45, STU = .44, AB = .36, ENG = .052, X = .70, DI = .034, NL = .39, B0 = 1.36, B1 = 1.96, VX = -DI / 2, FB = BR - .16, SP = (BR - .36) / 7, n = UMF.length, xk = k => (k - 3) * SP, ko = v => v.toFixed(1).replace('.', ',');
  // Zeiten: hoch ab AUF alle TAK (hinten zuerst), zusammen ab ZU, versenken ab WEG
  const AUF = 4.98, TAK = .33, ZU = wort('mit') - .03, WEG = 10.03, auf = i => AUF + (n - 1 - i) * TAK, zu = i => ZU + (i - 1) * .035, KL = zu(n - 1) + .36, PL = [];
  // Im Spiegelbild des Bodens dunkler, damit hinter dem Untertitel nichts Helles steht
  const spiegel = (o, k = .4) => {const m = o.material; m.userData.k = 1; o.onBeforeRender = (r, s, c) => m.userData.set(m.userData.k * (c === WK.vcam ? k : 1)); return o;}, ohne = o => (WK.ohneSpiegel.push(o), o);

  // Glas mit regelbarer Spiegelung: im Bild gedämpft, im Bodenspiegel aus, sonst liegen unter der Platte eine graue Fläche und runde Lichtflecken
  const scheibe = () => {const m = glas('#131922', {deck: .86, rau: .07, kante: .6, kf: [.66, .80, 1.0]}), alt = m.userData.nach; m.userData.U.uSpie = {value: .5}; m.userData.nach = s => {alt(s); s.fragmentShader = 'uniform float uSpie;\n' + s.fragmentShader.replace('vec3 sp_ = totalSpecular', 'vec3 sp_ = totalSpecular * uSpie');}; m.customProgramCacheKey = () => 'glas_umfragen'; m.depthWrite = true; return m;};
  // Lichtstab: unten gedämpft, oben hell (für alle Parteien gleich); f = Farbe oder Weiß
  const stab = (b, t, h, f = [1, 1, 1]) => {const a = fase(b, t, h, .004), q = a.attributes.position, c = new Float32Array(q.count * 3); for (let j = 0; j < q.count; j++) {const k = mix(.66, 1.06, q.getZ(j) / h + .5) * (q.getY(j) > -t / 2 + .001 ? .8 : 1); c.set(f.map(x => x * k), j * 3);} a.setAttribute('color', new THREE.BufferAttribute(c, 3)); return a;};

  const SX = 1.36, stahl = metall('#8b95a1', {rau: .30}), schwarz = lack('#0b0d10', {rau: .5});   // SX = Lage der Halter
  // ---------- Bauteile: Klemmhalter mit zwei Backen und Innensechskant, Schraubpunkte oben, Kopfprofil ----------
  const kopfS = (x, y, z, r, t = .014) => [zyl(r, t, 28), x, y, z, PI / 2], sechs = (x, y, z, r) => [zyl(r, .004, 6), x, y, z, PI / 2];
  const halterG = verschmelze([-1, 1].flatMap(s => [[fase(.46, .17, .045, .008), s * SX, 0, .046], [fase(.36, .042, .110, .010), s * SX, -DI / 2 - .023, .110], [fase(.36, .042, .110, .010), s * SX, DI / 2 + .023, .110], ...[-.11, .11].map(d => kopfS(s * SX + d, -DI / 2 - .050, .115, .030))])), halterS = verschmelze([-1, 1].flatMap(s => [-.11, .11].map(d => sechs(s * SX + d, -DI / 2 - .0585, .115, .015))));
  const profilG = h => verschmelze([[fase(BR + .03, .046, .050, .010), 0, 0, h + .018], ...[-1, 1].map(s => [fase(.055, .050, .15, .008), s * (BR / 2 - .005), 0, h - .035])]), schraubG = h => verschmelze([-1, 1].map(s => kopfS(s * (BR / 2 - .105), VX - .004, h - STU / 2, .042, .012))), schraubS = h => verschmelze([-1, 1].map(s => sechs(s * (BR / 2 - .105), VX - .011, h - STU / 2, .019)));

  // ---------- Zeichnungen: Kopfzeile, feine Gravur (Rahmen, Teilung), Diagramm mit Werten ----------
  const kopfzeile = (c, b, h, name, tag, w) => {schrift(c, name, b * .052, h * .665, h * .62, {w: 700, a: 'left', max: b * (w ? .515 : .60)});
    if (w) {schrift(c, tag, b * .742, h * .655, h * .46, {w: 600, a: 'right', f: '#d3dbe4'}); w.forEach((v, k) => {const x = b * (.770 + k * .0252), y = h * .84; c.fillStyle = 'rgba(220,232,248,.34)'; c.fillRect(x, y, b * .0205, h * .026); if (v) {c.fillStyle = HEXF[REI[k]]; c.fillRect(x, y - v / 29 * h * .70, b * .0205, v / 29 * h * .70);}});} else schrift(c, tag, b * .948, h * .665, h * .56, {w: 600, a: 'right', f: '#d3dbe4'});};
  const rahmen = (c, b, h, px) => {const d = Math.max(2, .010 * px), r = .055 * px; c.strokeStyle = 'rgba(190,208,232,.42)'; c.lineWidth = d; c.beginPath(); c.moveTo(r, h); c.lineTo(r, r * 1.6); c.lineTo(r * 1.6, r); c.lineTo(b - r * 1.6, r); c.lineTo(b - r, r * 1.6); c.lineTo(b - r, h); c.stroke();
    c.fillStyle = 'rgba(190,208,232,.50)'; for (let z = STU * px, i = 0; z < h; z += .055 * px, i++) for (const s of [0, 1]) {const l = (i % 5 ? .035 : .070) * px; c.fillRect(s ? b - r - l : r, z, l, d * .8);} c.fillStyle = 'rgba(190,208,232,.30)'; c.fillRect(r, STU * px, b - 2 * r, d * .8);};

  // ---------- Platten ----------
  UMF.forEach(([name, tag, w], i) => {
    const q = new THREE.Group(), s = new THREE.Group(), fuss = new THREE.Group(), h = X + HO + STU * i, m = scheibe(), p = netz(platte(BR, h, DI, .008), m); g.add(q); q.add(s, fuss); p.onBeforeRender = (r, z, c) => m.userData.U.uSpie.value = c === WK.vcam ? 0 : .36; p.renderOrder = (n - i) * 5; s.add(p);
    s.add(netz(profilG(h), stahl), netz(schraubG(h), stahl, [0, 0, 0], [0, 0, 0], false), netz(schraubS(h), schwarz, [0, 0, 0], [0, 0, 0], false)); fuss.add(netz(halterG, stahl), netz(halterS, schwarz, [0, 0, 0], [0, 0, 0], false));
    const t = gravur(FB, STU, (c, b, hh) => kopfzeile(c, b, hh, name, tag, i ? w : null), {px: 330, art: 'normal'}); t.neu(1); t.position.set(0, VX - .005, h - STU / 2); t.renderOrder = p.renderOrder + 2; s.add(t);
    const HR = Math.min(h, HO + (i ? 0 : X)), ra = gravur(BR, HR, (c, b, hh) => rahmen(c, b, hh, b / BR), {px: 230, art: 'normal'}); ra.neu(1); ra.position.set(0, VX - .003, h - HR / 2); ra.renderOrder = p.renderOrder + 1; s.add(ohne(ra)); const o = {q, s, fuss, h, m, t, ra};
    if (i) {   // eigenes Diagramm gleich unter der Kopfzeile, sichtbar bis die nächste Platte davorsteht
      const ge = [], co = []; w.forEach((v, k) => {if (!v) return; const a = stab(SP * .68, .020, v / 29 * B0, LICHTF[REI[k]]); a.translate(xk(k), VX - .012, X + STU * i + NL + v / 29 * B0 / 2); co.push(...a.attributes.color.array); ge.push([a]);}); const bg = verschmelze(ge); bg.setAttribute('color', new THREE.Float32BufferAttribute(co, 3)); const bm = leuchte('#ffffff', 1, {vertexColors: true}); o.bal = spiegel(netz(bg, bm, [0, 0, 0], [0, 0, 0], false)); s.add(o.bal);
      const HT = NL + B0 + .22; o.txt = ohne(gravur(FB, HT, (c, b, hh) => {const e = b / FB; w.forEach((v, k) => {const x = b / 2 + xk(k) * e; schrift(c, v ? ko(v) : '–', x, hh - (NL + (v || 0) / 29 * B0 + .055) * e, .205 * e, {w: 700, f: v ? '#fff' : '#aeb9c6'}); schrift(c, NAM[k], x, hh - .185 * e, .165 * e, {w: 600, f: '#e6ecf3'});}); c.fillStyle = 'rgba(200,216,238,.75)'; c.fillRect(0, hh - (NL - .004) * e, b, .012 * e);}, {px: 300, art: 'normal'})); o.txt.neu(1); o.txt.position.set(0, VX - .006, X + STU * i + HT / 2); o.txt.renderOrder = p.renderOrder + 2; s.add(o.txt);}
    PL.push(o);});

  // ---------- Vordere Platte: große Balken und Werte; die Kopfzeile wechselt zu „Durchschnitt“ ----------
  const S0 = PL[0].s, vo = n * 5 + 3, basis = new THREE.Group(); S0.add(basis); basis.add(spiegel(netz(fase(FB - .06, .012, .012, .003), leuchte([.78, .88, 1.05], .75), [0, VX - .008, 0], [0, 0, 0], false)));
  const teil = [10, 20].map(v => {const l = netz(fase(FB - .18, .003, .010, .001), leuchte([.60, .72, .92], .16), [0, VX - .003, 0], [0, 0, 0], false); basis.add(l); return {v, l};});
  const bal = REI.map((k, i) => {const x = xk(i), m = leuchte(LICHTF[k], 1, {vertexColors: true}), o = spiegel(netz(stab(SP * .68, .026, 1), m, [x, VX - .015, 0], [0, 0, 0], false)), z = ohne(gravur(SP, .24, (c, b, h, s) => schrift(c, s, b / 2, h * .80, h * .90, {w: 700, max: b * .96}), {px: 420, art: 'normal'})), nm = ohne(gravur(SP, .17, (c, b, h) => schrift(c, NAM[i], b / 2, h * .76, h * .97, {w: 600, f: '#eef2f7', max: b * .94}), {px: 420, art: 'normal'})); nm.neu(1); nm.position.set(x, VX - .008, -.125); basis.add(o, z, nm); z.renderOrder = nm.renderOrder = vo; return {o, z, x, m};});
  const kopf = gravur(FB, STU, (c, b, h) => {schrift(c, 'Durchschnitt', b * .052, h * .675, h * .645, {w: 700, a: 'left'}); schrift(c, 'aus 8 Umfragen', b * .948, h * .672, h * .42, {w: 600, a: 'right', f: '#d3dbe4'});}, {px: 420, art: 'normal'}); kopf.neu(1); kopf.position.copy(PL[0].t.position); kopf.renderOrder = vo; S0.add(kopf);
  const lam = D.lampe({p: [-3.5, FO.y - 6, 7.5], z: [0, FO.y + .6, 2.4], c: '#f3f6ff', I: 3.2, w: .36, pen: .7, dunst: .08, streu: .3});

  return {g, ereignisse: [...[0, 4].map(k => ({t: AUF + .05 + k * TAK, bis: AUF + .05 + k * TAK + 1.24, art: 'glas_auf', x: 0, staerke: .5})), {t: zu(1), bis: KL, art: 'glas_zusammen', x: 0, staerke: 1}, {t: WEG, bis: WEG + .42, art: 'glas_ab', x: 0, staerke: .4}],
    stelle(t) {
      g.visible = t > AUF - .1 && t < WEG + .5; lam.an = g.visible ? sm(AUF, AUF + .7, t) * (1 - sm(WEG, WEG + .4, t)) : 0; if (!g.visible) return;
      const dock = PL.map((_, i) => i ? s5(zu(i), zu(i) + .40, t) : 1), hub = s5(ZU + .16, ZU + .60, t), gl = sm(ZU + .20, ZU + .46, t), weg = s5(WEG, WEG + .41, t), blitz = Math.exp(-(((t - KL) / .13) ** 2));
      PL.forEach(({q, s, fuss, h, m, t: kz, ra, bal: b, txt}, i) => {
        const a = auf(i), u = s5(a, a + .60, t), d = dock[i], vorn = i ? sm(auf(i - 1) + .29, auf(i - 1) + .50, t) : 0; q.visible = u > .0005; q.position.y = i * mix(AB, ENG, d);
        s.position.z = -X - (1 - u) * (h - X + .08) - STU * i * d + X * hub - weg * (HO + X + .12); fuss.position.z = -.22 * (1 - sm(a - .10, a + .16, t)) - .22 * Math.max(i ? sm(0, .5, d) : 0, sm(WEG + .14, WEG + .40, t)); fuss.visible = fuss.position.z > -.215;
        m.userData.U.uKante.value = .55 + 1.1 * Math.exp(-(((t - a - .50) / .16) ** 2)) + 1.3 * blitz; kz.glut((i ? 1 - sm(.30, .85, d) : 1 - gl)); ra.glut(i ? 1 - sm(.3, .85, d) : 1); if (i) {const k = 1 - vorn; b.visible = k > .01; b.material.userData.k = .95 * k; b.material.userData.set(.95 * k); txt.glut(k);}});
      // Schnitt aus allen schon angedockten Platten
      kopf.glut(gl); basis.position.z = X * (1 - hub) + NL; const BM = mix(B0, B1, hub), a0 = auf(0); teil.forEach(({v, l}) => l.position.z = v / 29 * BM);
      REI.forEach((k, j) => {let s = 0, z = 0; UMF.forEach(([, , w], i) => {if (w[j] !== null) {const e = i ? sm(.55, 1, dock[i]) : 1; s += w[j] * e; z += e;}}); const v = z > .02 ? s / z : 0, da = sm(0, .8, z), hh = Math.max(.012, v / 29 * BM * da * s5(a0 + .22 + j * .035, a0 + .80 + j * .035, t)), b = bal[j]; b.o.visible = v > 0; b.o.scale.z = hh; b.o.position.z = hh / 2; b.m.userData.k = .95 + .25 * blitz; b.m.userData.set(b.m.userData.k);
        b.z.neu(v > 0 ? ko(v) : '–'); b.z.position.set(b.x, VX - .030, (v > 0 ? hh : 0) + .135); b.z.glut(v > 0 ? cl((hh - .03) * 20) : sm(a0 + .4, a0 + .7, t));});}};
}
