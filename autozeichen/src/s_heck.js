// Station Heck: Einstieg am Kennzeichen (siegel), Handy und Münze (code), das ganze Auto mit fünf Lichtpunkten (fuenf), Prüfplakette als Uhr (balken). Bauteile: heck.js (Schild) und s_heck_teile.js (alles Kleine).
// Alle Zeiten hängen an den Wörtern. Ab LICHT.um zählt die Zeit negativ weiter (z = t − L), dort ist das Siegel wieder heil und die Kamera schon in der Bewegung von Bild 0.
import * as THREE from 'three'; import {heck, ORT, RS, NEIGUNG} from './heck.js'; import {im, B, E, L} from './zeit.js'; import {LICHT} from './fahrt.js'; import {wagenY} from './rollen.js';
import {cl, ss, s5, mi, folie, LAENGS, muenze, MR, MD, kruemel, handy, HH, lichtlinie, zifferblatt, lichtpunkt} from './s_heck_teile.js';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), G = PI / 180, K0 = .73, EINH = RS / .0625;
// ---------- Zeiten ----------
const Z = {siegel: im('siegel', 'Siegel'), kz: im('siegel', 'Kennzeichen'), steckt: im('siegel', 'steckt'), geheim: im('siegel', 'Geheimcode'), online: im('code', 'Online-Abmeldung'), gedacht: im('code', 'gedacht'), und: im('code', 'und'), man: im('code', 'man'), kratz: im('code', 'freikratzt'), tot: im('code', 'ungestempelt'),
  p: [im('fuenf', 'Fünf'), im('fuenf', 'Zeichen') + .06, im('fuenf', 'kommen'), im('fuenf', 'noch'), im('fuenf', 'noch') + .30], letzte: im('fuenf', 'letzte'), selbst: im('fuenf', 'selbst'), loesen: im('fuenf', 'lösen'),
  schwarz: im('balken', 'schwarze'), balken: im('balken', 'Balken'), plak: im('balken', 'Prüfplakette'), uhr: im('balken', 'Stundenzeiger'), steht: im('balken', 'Steht'), neun: im('balken', 'neun'), sept: im('balken', 'September'), aus: E('balken') + .12};
const HANDY = [Z.online - .30, Z.online + .42, Z.und + .16, Z.kratz - .10], SCAN = [Z.online + .46, Z.gedacht + .34], FERTIG = SCAN[1];
const ZUG = [[Z.kratz, Z.kratz + .30], [Z.kratz + .38, Z.kratz + .66], [Z.kratz + .74, Z.kratz + 1.0]], BAHN = [[-.52, .80], [-.73, .64], [-.93, .34]], RISS = Z.kratz - .10;

// ---------- Kamera: Stütze so, dass der Punkt O im Bild bei (px, py) liegt ----------
const stuetze = (t, O, px, py, az, ho, w, d, bl, o) => {const a = az * G, e = ho * G, u = (px - 540) / 1080 * w, v = (960 - py) / 1080 * w, r = [Math.cos(a), Math.sin(a), 0], h = [-Math.sin(a) * Math.sin(e), Math.cos(a) * Math.sin(e), Math.cos(e)]; return [t, ...O.map((q, i) => q - r[i] * u - h[i] * v), az, ho, w, d, bl, o];};
const S = ORT.siegel, P = ORT.plakette, KZ = ORT.kennzeichen, WAGEN = [0, 0, .74];
export const kamera = [
  stuetze(LICHT.um, KZ, 470, 1085, -31, 10.5, 1.46, 1.62, .005, {E: 3.0, kegel: .44}),
  stuetze(.0, KZ, 480, 1062, -36, 9, 1.05, 1.09, .004, {E: 3.0, kegel: .42}),
  stuetze(.62, S, 455, 1075, -43, 7.6, .62, .62, .0036, {E: 3.1, kegel: .42}),
  stuetze(Z.kz, S, 420, 1125, -47, 6, .262, .250, .0030, {E: 3.2, kegel: .42}),
  stuetze(Z.steckt, S, 430, 1142, -45, 5.6, .214, .212, .0028, {E: 3.2, kegel: .42}),
  stuetze(Z.geheim + .1, S, 450, 1148, -41, 5.6, .194, .200, .0027, {E: 3.2, kegel: .42}),
  stuetze(E('siegel') + .1, S, 455, 1146, -37.5, 5.8, .189, .198, .0026, {E: 3.2, kegel: .42}),
  stuetze(Z.online, S, 415, 1104, -34, 6.2, .199, .216, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.und, S, 405, 1104, -31.5, 6.4, .198, .216, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.kratz + .1, S, 455, 1142, -30, 6.6, .180, .202, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.tot, S, 480, 1150, -28, 6.8, .175, .200, .0024, {E: 3.1, kegel: .42}),
  stuetze(E('code') - .28, S, 485, 1146, -28.4, 7.2, .184, .212, .0024, {E: 3.0, kegel: .42}),
  stuetze(Z.p[0], KZ, 500, 1085, -38, 10, 1.45, 2.0, .006, {E: 3.0, kegel: .40}),
  stuetze(Z.p[2], WAGEN, 540, 1030, -51, 12.6, 4.2, 7.0, .014, {E: 3.0, kegel: .34}),
  stuetze(Z.letzte - .35, WAGEN, 540, 1020, -55.5, 13.4, 5.15, 8.9, .016, {E: 3.0, kegel: .32}),
  stuetze(Z.loesen - .1, WAGEN, 545, 1020, -57.5, 13.8, 5.25, 9.1, .016, {E: 3.0, kegel: .32}),
  stuetze(Z.schwarz - .25, P, 540, 1020, -44, 11, .90, 1.35, .005, {E: 2.6, kegel: .30, blau: .85}),
  stuetze(Z.balken + .05, P, 535, 995, -27, 8.6, .205, .300, .0026, {E: 1.6, kegel: .28, blau: .62}),
  stuetze(Z.plak + .25, P, 540, 995, -17, 7.4, .118, .180, .0020, {E: 1.0, kegel: .28, blau: .50}),
  stuetze(Z.uhr, P, 540, 995, -11, 6.6, .1010, .160, .0018, {E: .75, kegel: .28, blau: .44}),
  stuetze(Z.neun, P, 540, 995, -8, 6.2, .0995, .158, .0018, {E: .72, kegel: .28, blau: .42}),
  stuetze(E('balken') - .36, P, 540, 995, -5, 6.0, .0985, .157, .0018, {E: .72, kegel: .28, blau: .42}),
  // schon auf „fällig“ sanft lösen, damit die Fahrt zum Vorderrad (s_rad.js, ab E('balken') + .68) nicht ruckartig beginnt
  stuetze(E('balken') + .02, P, 560, 985, -10, 6.4, .150, .240, .0024, {E: 1.0, kegel: .30, blau: .46}),
  [E('balken') + .36, -.27, -2.00, .745, -23, 7.6, .43, .68, .0040, {E: 2.1, kegel: .36}]];
// Ort unseres Scheinwerfers in Automaßen, mit eigenen Stützen (weiche Übergänge)
const LO = [[LICHT.um - L, -.80, -4.2, 1.05], [0, -.66, -2.95, 1.08], [Z.kz, -.62, -2.75, 1.10], [E('code') - .28, -.62, -2.75, 1.10], [Z.p[2], -1.3, -6.0, .95], [Z.loesen - .1, -1.4, -6.2, .95], [Z.balken, -.55, -2.85, 1.12], [Z.aus + .1, -.50, -2.80, 1.14]];
export const lichtort = z => {let i = 0; while (i < LO.length - 2 && z > LO[i + 1][0]) i++; const a = LO[i], b = LO[i + 1], k = ss(a[0], b[0], z); return [1, 2, 3].map(j => mi(a[j], b[j], k));};
export const VON = LICHT.um, BIS = Z.aus + .4;       // solange gilt w.lichtort dieser Station; ab E('balken') + .13 übernimmt s_rad.js und blendet von lichtort(t) weiter

export function bauen({w, lampe}) {
  const H = heck(), g = new THREE.Group(); g.add(H.g); const T = H.T, sp = H.siegel.g.position, A = new THREE.Group(), Q = new THREE.Group(); A.position.copy(sp); Q.position.set(sp.x, sp.y, H.plakette.g.position.z); T.add(A, Q);   // A = Mitte des Siegels, Q = Mitte der Plakette, beide in Metern
  // ---------- Träger und Code dürfen „sterben“: Farbe raus, Licht aus ----------
  const UT = {tot: {value: 0}, blass: {value: 0}}, tm = H.siegel.traeger.material; tm.onBeforeCompile = s => {Object.assign(s.uniforms, UT); s.fragmentShader = 'uniform float tot, blass;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n { float l = dot(diffuseColor.rgb, vec3(.3, .59, .11)); vec3 grau = mix(vec3(.250, .258, .270) + vec3(.34, .35, .36) * l, vec3(.80, .81, .82), blass); diffuseColor.rgb = mix(diffuseColor.rgb, grau, tot); }').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * blass * .075;');}; tm.customProgramCacheKey = () => 'traegertot';
  H.siegel.code.scale.y = .1; H.siegel.code.position.y = -.00100;   // Code flach unter die Deckschicht, sonst sticht er durch die heile Folie
  const cz = H.siegel.code.zeichen.material, cp = H.siegel.code.pixel.material, GRAU = new THREE.Color(.070, .073, .080);
  // ---------- Folie, Münze, Krümel ----------
  const F = folie(H, K0); H.siegel.g.add(F.rolle, F.rest); const M = muenze(), MK = new THREE.Group(); MK.add(M); A.add(MK); const bahn = (i, c) => F.punkt(BAHN[i][0], c).multiplyScalar(EINH);
  const weg = (i, k) => {const e = BAHN[i][1], r = i % 2 ? -1 : 1; return mi(-e * r, e * r, k);}, U = V(.56, -.79, .25).normalize(), kante = p => p.clone().addScaledVector(U, MR).add(V(0, -.0008, 0));   // Münze lehnt nach rechts und zu uns, ihre untere Kante berührt das Siegel
  const start = V(.135, -.055, .060), ende = V(.150, -.070, .030), muenzort = t => {const a = Z.kratz - .52, r = i => ZUG[i];
    if (t < r(0)[0]) {const k = s5(a, r(0)[0], t), p = kante(bahn(0, weg(0, 0))); return start.clone().lerp(p, k).add(V(0, -.020 * Math.sin(PI * k) ** 1.2, .006 * Math.sin(PI * k)));}
    for (let i = 0; i < 3; i++) {if (t <= r(i)[1]) return kante(bahn(i, weg(i, ss(r(i)[0], r(i)[1], t)))); if (i < 2 && t < r(i + 1)[0]) {const k = ss(r(i)[1], r(i + 1)[0], t); return kante(bahn(i, weg(i, 1)).lerp(bahn(i + 1, weg(i + 1, 0)), k)).add(V(0, -.0026 * Math.sin(PI * k), 0));}}
    const k = s5(r(2)[1] + .04, r(2)[1] + .72, t); return kante(bahn(2, weg(2, 1))).lerp(ende, k).add(V(0, -.012 * Math.sin(PI * k), 0));};
  const lage = new THREE.Matrix4(), blick = V(-.50, -.86, .05), va = V(), vb = V();
  const fall = V(0, 0, -1).applyAxisAngle(V(1, 0, 0), -NEIGUNG), SPAN = [.42, .32, .26], K = kruemel(190, z => {const q = z(), i = q < SPAN[0] ? 0 : q < SPAN[0] + SPAN[1] ? 1 : 2, k = .06 + .9 * z(), t = mi(...ZUG[i], k), r = i % 2 ? -1 : 1, p = bahn(i, weg(i, ss(...ZUG[i], t))).addScaledVector(V(LAENGS.z, 0, -LAENGS.x), (z() - .5) * .0055); p.y = -.0012; return {t, p, v: LAENGS.clone().multiplyScalar(r * (.10 + .50 * z())).add(V((z() - .5) * .30, -.14 - .34 * z(), (z() - .35) * .30))};}, fall); A.add(K.m);
  // abgerissene Rolle: von der heranfliegenden Münze nach links unten weggeschnippt, fällt mit Luftwiderstand vor dem Schild herunter
  const rolle0 = F.mitte.clone(), achse = V(.40, -.35, .85).normalize(), stelleRolle = t => {const u = t - RISS; F.rolle.visible = u > 0 && u < .75; if (!F.rolle.visible) return; const k = 6.5, d = (1 - Math.exp(-k * u)) / k; F.rolle.position.copy(rolle0).add(V(-.10 * d, -.36 * d, .10 * d).addScaledVector(fall, 9.81 / k * (u - d)).multiplyScalar(1 / EINH)); F.rolle.quaternion.setFromAxisAngle(achse, -7.5 * u * ss(0, .16, u));};
  // ---------- Handy und Lichtlinie ----------
  const hy = handy(), li = lichtlinie(), HP = V(.0580, -.0300, -.0600), hoehe = V(-.36, .20, .91).normalize(), vorn = V(-.34, -.93, .02); A.add(hy.g, li.g); const HQ = (() => {const z = hoehe, y = vorn.clone().addScaledVector(z, -vorn.dot(z)).normalize().negate(), x = V().crossVectors(y, z).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));})();
  const codeM = V(-.0036, -.0014, -.0100), quer = V(.90, 0, .30).normalize(), laengs = V(-.30, 0, .90).normalize();
  // ---------- Zifferblatt, Licht auf der Plakette, Lichtpunkte ----------
  const zb = zifferblatt(RS); Q.add(zb.g); const PF = V(...P), lp = lampe({p: [P[0] - .22, P[1] - .95, P[2] + .34], z: P, c: '#fff1d6', I: 2.1, w: .0292, pen: .30, an: 0}), balken0 = H.plakette.balken.position.y, m27 = H.plakette.mitte.material; m27.transparent = true;
  const ORTE = [V(P[0], P[1] - .02, P[2]), V(-.90, 1.23, .575), V(-.90, 1.36, .075), V(-.80, .16, 1.17), V(-.80, .62, 1.03)], punkte = ORTE.map((o, i) => {const p = lichtpunkt(); p.m.position.copy(o); g.add(p.m); if (i === 4) p.farbe([1, .40, .05]); return p;});

  function stelle(t) {
    const z = t >= LICHT.um ? t - L : t, an = z <= BIS;
    // Scheinwerfer: nur solange die Station gilt
    if (an) {const o = lichtort(z); o[1] += wagenY(t); w.lichtort = o;} else w.lichtort = null;
    // Siegel: Schimmer, Folie, Code
    H.glimmen(.95 * ss(Z.siegel - .12, Z.siegel + .10, z) * (1 - ss(Z.siegel + .28, Z.siegel + .95, z))); const zupf = .055 * ss(Z.kz - .25, Z.kz + .15, z) * (1 - .45 * ss(Z.kz + .15, Z.kz + .45, z)) + .012 * Math.sin((z - Z.kz) * 21) * ss(Z.kz - .1, Z.kz + .1, z) * (1 - ss(Z.kz + .2, Z.kz + .6, z));
    const roll = Math.min(K0, zupf + (K0 - .031) * (.30 * ss(Z.steckt - .12, Z.steckt + .30, z) + .70 * s5(Z.steckt + .12, Z.geheim + .10, z))), ab = z >= RISS; H.rolle(z > Z.geheim + .10 ? K0 : Math.max(0, roll)); H.siegel.deck.visible = !ab; stelleRolle(z);
    F.zug.set(...[0, 1, 2].map(i => {const r = i % 2 ? -1 : 1; return z <= ZUG[i][0] ? -2 * r : z >= ZUG[i][1] ? 2 * r : weg(i, ss(...ZUG[i], z)) + .06 * r;}));
    const tot = ss(Z.tot + .02, Z.tot + .42, z), flack = z > Z.tot && z < Z.tot + .30 ? .55 + .45 * Math.cos((z - Z.tot) * 62) : 1, an1 = ss(Z.geheim - .03, Z.geheim + .10, z) * (1 + .55 * Math.exp(-Math.max(0, z - Z.geheim - .08) * 5)), lauf = cl((z - SCAN[0]) / (SCAN[1] - SCAN[0])), wo = lauf < .5 ? lauf * 2 : 2 - lauf * 2, zeile = mi(.0125, -.0165, s5(0, 1, wo)), liest = ss(SCAN[0] - .02, SCAN[0] + .12, z) * (1 - ss(SCAN[1] - .10, SCAN[1] + .04, z)), nah = q => liest * Math.exp(-(((zeile - q) / .0042) ** 2)), k = an1 * (1.04 + .07 * Math.sin(z * 2.6)) * (1 - tot) * flack;
    H.code(k, 1 + .8 * nah(.0045), 1 + .9 * nah(-.0075)); if (tot > 0) {cz.color.lerp(GRAU, tot); cp.color.lerp(GRAU, tot);} UT.tot.value = tot; UT.blass.value = .85 * ss(Z.p[2], Z.p[4], z); H.siegel.code.visible = z > Z.steckt - .2 && z < Z.p[4]; F.rest.visible = ab && z < Z.p[4];   // in der Totalen ist das Siegel nur wenige Pixel groß: dort wird es ganz leer, damit neben der Plakette nichts ablenkt
    // Handy
    {const r = s5(HANDY[0], HANDY[1], z), h = ss(HANDY[2], HANDY[3], z) ** 1.25; hy.g.visible = z > HANDY[0] && z < HANDY[3]; if (hy.g.visible) {const q = 1 - r, s = z - HANDY[1]; hy.g.position.copy(HP).add(V(.090 * q + .100 * h, -.040 * q - .030 * h, -.150 * q - .165 * h + .0012 * Math.sin(s * 2.2) * (1 - h))); hy.g.quaternion.setFromAxisAngle(V(0, 1, 0), .34 * q + .30 * h).multiply(HQ); hy.stelle(lauf, cl((z - FERTIG) / .42));}
      va.set(0, 0, HH / 2 + .0002).applyQuaternion(hy.g.quaternion).add(hy.g.position); li.stelle(liest, va, codeM.clone().addScaledVector(laengs, zeile + .002), quer.clone().multiplyScalar(.0190), laengs.clone().multiplyScalar(.0052));}
    // Münze und Krümel
    {const a = Z.kratz - .52, b = ZUG[2][1] + .74; MK.visible = z > a && z < b; if (MK.visible) {MK.position.copy(muenzort(z)); const i = z < ZUG[1][0] - .04 ? 0 : z < ZUG[2][0] - .04 ? 1 : 2, kipp = .10 * (ss(ZUG[0][1], ZUG[1][0], z) - ss(ZUG[1][1], ZUG[2][0], z)) + .55 * (1 - s5(a, ZUG[0][0], z)) - .60 * s5(ZUG[2][1] + .04, b, z); va.copy(blick).addScaledVector(U, -blick.dot(U)).normalize().applyAxisAngle(U, kipp); vb.crossVectors(va.clone().negate(), U).negate(); lage.makeBasis(vb.crossVectors(va.clone().negate(), U).normalize(), va.clone().negate(), U); MK.quaternion.setFromRotationMatrix(lage);}}
    K.stelle(z);
    // fünf Lichtpunkte
    const weg5 = 1 - ss(Z.loesen + .12, Z.loesen + .45, z); punkte.forEach((p, i) => {const k = ss(Z.p[i] - .02, Z.p[i] + .16, z) * weg5 * (i ? 1 : 1 - .0 * z); let wl = z > Z.p[i] ? (z - Z.p[i]) / .55 : -1; if (i === 4) for (const s of [Z.letzte, Z.selbst]) if (z >= s) wl = (z - s) / .85; p.stelle(k * (i === 4 ? 1 + .25 * Math.exp(-Math.max(0, wl) * 4) : 1 - .35 * ss(Z.letzte - .1, Z.letzte + .25, z)), cl((z - Z.p[i]) / .3), wl > 1 ? -1 : wl);});
    // Plakette als Uhr
    const fort = 1 - ss(Z.aus - .20, Z.aus + .14, z), heb = ss(Z.balken - .10, Z.balken + .16, z) * (1 - ss(Z.balken + 1.30, Z.balken + 1.85, z)) * (.80 + .20 * Math.cos((z - Z.balken) * 2 * PI / .8)), hell = ss(Z.schwarz, Z.plak, z) * (1 - ss(Z.aus + .1, Z.aus + .6, z)); lp.an = hell; H.plakette.balken.position.y = balken0 - .0032 * heb;
    const um = Math.max(heb, ss(Z.neun - .02, Z.neun + .08, z) * (.50 + .50 * Math.exp(-Math.max(0, z - Z.neun) * 3)) * fort), blatt = cl((z - Z.uhr + .06) / .80), wachs = s5(Z.uhr + .20, Z.uhr + .82, z), hol = s5(Z.uhr + .92, Z.neun - .20, z), los = cl((z - Z.neun + .20) / .20) ** 2, n = z - Z.neun, dreh = -45 * G * hol * (1 - los) + (n > 0 ? 5.2 * G * Math.exp(-n * 8) * Math.sin(n * 26) : 0);
    zb.stelle({an: z > Z.uhr - .08 ? fort : 0, blatt, um, wachs, dreh, neun: ss(Z.neun, Z.neun + .16, z), bogen: s5(Z.sept - .42, Z.sept + .06, z), sek: ss(Z.sept, Z.sept + .16, z), puls: Math.exp(-Math.max(0, n) * 6) * (n > 0 ? 1 : 0) + Math.exp(-Math.max(0, z - Z.sept) * 4) * (z > Z.sept ? 1 : 0)}); m27.opacity = 1 - .86 * ss(Z.uhr + .05, Z.uhr + .45, z) * fort; H.balken(0); H.neun(0); H.mitte(0); H.zahlen(0);}

  const ereignisse = [{t: Z.kz - .20, bis: Z.geheim + .10, art: 'folie', staerke: 1}, {t: Z.geheim, art: 'code_an', staerke: 1}, {t: SCAN[0], bis: SCAN[1], art: 'scan', staerke: 1}, {t: ZUG[0][0], bis: ZUG[2][1], art: 'kratzen', staerke: 1}, {t: Z.tot, art: 'erlischt', staerke: 1}, ...Z.p.map(t => ({t, art: 'lichtpunkt', staerke: 1})), {t: Z.uhr - .06, bis: Z.uhr + .82, art: 'zifferblatt', staerke: 1}, {t: Z.neun, art: 'rasten', staerke: 1}, {t: Z.sept, art: 'neun', staerke: 1}];
  return {g, stelle, kamera, ereignisse, amAuto: true, H};
}
