// Station Heck: Einstieg am Kennzeichen (siegel), Handy und Münze (code), das ganze Auto mit fünf Lichtpunkten (fuenf), Prüfplakette als Uhr (balken). Bauteile: heck.js (Schild) und s_heck_teile.js (alles Kleine).
// Alle Zeiten hängen an den Wörtern. Das Siegel ist in Bild 0 an der Ecke schon leicht angehoben und Licht dringt hervor (HUB, siegellicht). Ab LICHT.um zählt die Zeit negativ weiter (z = t − L), dort ist das Siegel wieder heil und die Kamera schon in der Bewegung von Bild 0.
import * as THREE from 'three'; import {heck, ORT, RS, NEIGUNG} from './heck.js'; import {im, B, E, L} from './zeit.js'; import {LICHT} from './fahrt.js'; import {wagenY} from './rollen.js';
import {cl, ss, s5, mi, folie, LAENGS, HIN, siegellicht, schattenscheibe, kontaktschatten, muenze, MR, kruemel, handy, HH, lichtlinie, zifferblatt, lichtpunkt} from './s_heck_teile.js';
const PI = Math.PI, V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), G = PI / 180, K0 = .73, EINH = RS / .0625;
// ---------- Zeiten ----------
const Z = {siegel: im('siegel', 'Siegel'), kz: im('siegel', 'Kennzeichen'), steckt: im('siegel', 'steckt'), geheim: im('siegel', 'Geheimcode'), online: im('code', 'Online-Abmeldung'), gedacht: im('code', 'gedacht'), und: im('code', 'und'), man: im('code', 'man'), kratz: im('code', 'freikratzt'), tot: im('code', 'ungestempelt'),
  p: [im('fuenf', 'Fünf'), im('fuenf', 'Zeichen') + .06, im('fuenf', 'kommen'), im('fuenf', 'noch'), im('fuenf', 'noch') + .30], letzte: im('fuenf', 'letzte'), selbst: im('fuenf', 'selbst'), loesen: im('fuenf', 'lösen'),
  schwarz: im('balken', 'schwarze'), balken: im('balken', 'Balken'), plak: im('balken', 'Prüfplakette'), uhr: im('balken', 'Stundenzeiger'), steht: im('balken', 'Steht'), neun: im('balken', 'neun'), sept: im('balken', 'September'), aus: E('balken') + .12};
const HANDY = [Z.online - .30, Z.online + .42, Z.und + .16, Z.kratz - .10], SCAN = [Z.online + .46, Z.gedacht + .34], FERTIG = SCAN[1];
const ZUG = [[Z.kratz, Z.kratz + .30], [Z.kratz + .38, Z.kratz + .66], [Z.kratz + .74, Z.kratz + 1.0]], BAHN = [[-.50, -.90], [0, -1.03], [.50, -.90]], TIEF = .12, RISS = ZUG[0][0] + .085;   // Bahn: [Lage quer, Anfang oben rechts], alle bis TIEF über die Mitte; RISS = die Münzkante erreicht die Rolle
const HUB = .10, AUF = [Z.kz + .28, Z.kz + .92];   // Ecke des Siegels ist schon in Bild 0 leicht angehoben (HUB), aufgerollt wird während „Kennzeichen“, damit der Code vor „Geheimcode“ frei liegt

// ---------- Kamera: Stütze so, dass der Punkt O im Bild bei (px, py) liegt ----------
const stuetze = (t, O, px, py, az, ho, w, d, bl, o) => {const a = az * G, e = ho * G, u = (px - 540) / 1080 * w, v = (960 - py) / 1080 * w, r = [Math.cos(a), Math.sin(a), 0], h = [-Math.sin(a) * Math.sin(e), Math.cos(a) * Math.sin(e), Math.cos(e)]; return [t, ...O.map((q, i) => q - r[i] * u - h[i] * v), az, ho, w, d, bl, o];};
const S = ORT.siegel, P = ORT.plakette, KZ = ORT.kennzeichen, WAGEN = [0, 0, .74];
export const kamera = [
  stuetze(LICHT.um, KZ, 545, 1085, -31, 10.5, 1.10, 1.22, .0045, {E: 3.0, kegel: .44}),
  stuetze(.0, KZ, 580, 1062, -36, 9, .85, .88, .004, {E: 3.0, kegel: .42}),
  stuetze(.62, S, 490, 1085, -43, 7.6, .53, .53, .0035, {E: 3.1, kegel: .42}),
  stuetze(Z.kz, S, 435, 1140, -47, 6, .250, .240, .0030, {E: 3.2, kegel: .42}),
  stuetze(Z.steckt, S, 465, 1165, -45, 5.6, .198, .200, .0028, {E: 3.2, kegel: .42}),
  stuetze(Z.geheim + .1, S, 490, 1175, -41, 5.6, .176, .186, .0027, {E: 3.2, kegel: .42}),
  stuetze(E('siegel') + .1, S, 497, 1175, -37.5, 5.8, .171, .182, .0026, {E: 3.2, kegel: .42}),
  stuetze(Z.online, S, 425, 1130, -34, 6.2, .190, .206, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.und, S, 415, 1130, -31.5, 6.4, .189, .206, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.kratz + .1, S, 480, 1168, -30, 6.6, .171, .192, .0024, {E: 3.2, kegel: .42}),
  stuetze(Z.tot, S, 495, 1172, -28, 6.8, .168, .192, .0024, {E: 3.1, kegel: .42}),
  stuetze(E('code') - .28, S, 495, 1165, -28.4, 7.2, .177, .204, .0024, {E: 3.0, kegel: .42}),
  stuetze(Z.p[0], KZ, 500, 1085, -38, 10, 1.45, 2.0, .006, {E: 3.0, kegel: .40}),
  stuetze(Z.p[2], WAGEN, 540, 1030, -51, 12.6, 4.2, 7.0, .014, {E: 3.0, kegel: .34}),
  stuetze(Z.letzte - .35, WAGEN, 540, 1020, -55.5, 13.4, 5.15, 8.9, .016, {E: 3.0, kegel: .32}),
  stuetze(Z.loesen - .1, WAGEN, 545, 1020, -57.5, 13.8, 5.25, 9.1, .016, {E: 3.0, kegel: .32}),
  stuetze(Z.schwarz - .25, P, 540, 1020, -44, 11, .90, 1.35, .005, {E: 2.6, kegel: .30, blau: .85}),
  stuetze(Z.balken + .05, P, 535, 975, -27, 8.6, .205, .300, .0026, {E: 1.7, kegel: .28, blau: .62}),
  stuetze(Z.plak + .25, P, 540, 962, -17, 7.4, .122, .188, .0020, {E: 1.1, kegel: .28, blau: .50}),
  stuetze(Z.uhr, P, 540, 960, -11, 6.6, .1085, .172, .0018, {E: .97, kegel: .28, blau: .44}),
  stuetze(Z.neun, P, 540, 960, -8, 6.2, .1070, .170, .0018, {E: .95, kegel: .28, blau: .42}),
  stuetze(E('balken') - .36, P, 540, 960, -5, 6.0, .1060, .169, .0018, {E: .95, kegel: .28, blau: .42}),
  // schon auf „fällig“ sanft lösen: Aufziehen und Seitwärtsfahrt beginnen gemeinsam, passend zu den ersten Stützen von s_rad.js (nur zusammen ändern)
  [E('balken') - .02, -.10, -2.07, .785, -12, 6.6, .22, .35, .0028, {E: 1.3, kegel: .30, blau: .50}],
  [E('balken') + .36, -.30, -1.96, .75, -28, 8, .95, 1.5, .005, {E: 2.4, kegel: .37}]];
// Ort unseres Scheinwerfers in Automaßen, mit eigenen Stützen (weiche Übergänge)
const LO = [[LICHT.um - L, -.80, -4.2, 1.05], [0, -.66, -2.95, 1.08], [Z.kz, -.62, -2.75, 1.10], [E('code') - .28, -.62, -2.75, 1.10], [Z.p[2], -1.3, -6.0, .95], [Z.loesen - .1, -1.4, -6.2, .95], [Z.balken, -.55, -2.85, 1.12], [Z.aus + .1, -.50, -2.80, 1.14]];
export const lichtort = z => {let i = 0; while (i < LO.length - 2 && z > LO[i + 1][0]) i++; const a = LO[i], b = LO[i + 1], k = ss(a[0], b[0], z); return [1, 2, 3].map(j => mi(a[j], b[j], k));};
export const VON = LICHT.um, BIS = Z.aus + .4;       // solange gilt w.lichtort dieser Station; ab E('balken') + .13 übernimmt s_rad.js und blendet von lichtort(t) weiter

export function bauen({w, lampe}) {
  const H = heck(), g = new THREE.Group(); g.add(H.g); const T = H.T, sp = H.siegel.g.position, A = new THREE.Group(), Q = new THREE.Group(); A.position.copy(sp); Q.position.set(sp.x, sp.y, H.plakette.g.position.z); T.add(A, Q);   // A = Mitte des Siegels, Q = Mitte der Plakette, beide in Metern
  // ---------- Träger und Code dürfen „sterben“: Farbe raus, Licht aus ----------
  const UT = {tot: {value: 0}, blass: {value: 0}, glut: {value: 0}}, tm = H.siegel.traeger.material; tm.onBeforeCompile = s => {Object.assign(s.uniforms, UT); s.fragmentShader = 'uniform float tot, blass, glut;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n { float l = dot(diffuseColor.rgb, vec3(.3, .59, .11)); vec3 grau = mix(vec3(.250, .258, .270) + vec3(.34, .35, .36) * l, vec3(.80, .81, .82), blass); diffuseColor.rgb = mix(diffuseColor.rgb, grau, tot); }').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance += diffuseColor.rgb * blass * .075 + vec3(.03, .74, .98) * (1.5 * glut * smoothstep(.45, .98, dot((vMapUv - .5) * 2., vec2(-.46, -.888))));');}; tm.customProgramCacheKey = () => 'traegertot';
  H.siegel.code.scale.y = .1; H.siegel.code.position.y = -.00100;   // Code flach unter die Deckschicht, sonst sticht er durch die heile Folie
  const cz = H.siegel.code.zeichen.material, cp = H.siegel.code.pixel.material, GRAU = new THREE.Color(.070, .073, .080);
  // ---------- Folie, Münze, Krümel ----------
  const F = folie(H, K0); H.siegel.g.add(F.rolle, F.rest); const M = muenze(), MK = new THREE.Group(); M.rotation.y = -1.3; MK.add(M); A.add(MK); const KS = kontaktschatten(), bahn = (i, a) => F.punkt(a, BAHN[i][0]).multiplyScalar(EINH); A.add(KS.g);
  const weg = (i, k) => i % 2 ? mi(TIEF, BAHN[i][1], k) : mi(BAHN[i][1], TIEF, k),   // hin, zurück, hin
     U = V(.56, -.79, .25).normalize(), kante = p => p.clone().addScaledVector(U, MR).add(V(0, -.0008, 0));   // Münze lehnt nach rechts oben und zu uns, ihre untere Kante schiebt die Folie vor sich her
  const start = V(.135, -.055, .060), ende = V(.150, -.070, .030), muenzort = t => {const a = Z.kratz - .52, r = i => ZUG[i];
    if (t < r(0)[0]) {const k = s5(a, r(0)[0], t), p = kante(bahn(0, weg(0, 0))); return start.clone().lerp(p, k).add(V(0, -.020 * Math.sin(PI * k) ** 1.2, .006 * Math.sin(PI * k)));}
    for (let i = 0; i < 3; i++) {if (t <= r(i)[1]) return kante(bahn(i, weg(i, ss(r(i)[0], r(i)[1], t)))); if (i < 2 && t < r(i + 1)[0]) {const k = ss(r(i)[1], r(i + 1)[0], t); return kante(bahn(i, weg(i, 1)).lerp(bahn(i + 1, weg(i + 1, 0)), k)).add(V(0, -.0026 * Math.sin(PI * k), 0));}}
    const k = s5(r(2)[1] - .06, r(2)[1] + .50, t); return kante(bahn(2, weg(2, 1))).lerp(ende, k).add(V(0, -.016 * Math.sin(PI * k) - .004 * ss(r(2)[1], r(2)[1] + .10, t), 0));};
  const lage = new THREE.Matrix4(), blick = V(-.50, -.86, .05), va = V(), vb = V();
  const fall = V(0, 0, -1).applyAxisAngle(V(1, 0, 0), -NEIGUNG), SPAN = [.32, .36, .32], K = kruemel(190, z => {const q = z(), i = q < SPAN[0] ? 0 : q < SPAN[0] + SPAN[1] ? 1 : 2, r = i % 2 ? -1 : 1, a = mi(BAHN[i][1] + .06, 1 - 2 * K0, z()), f = (a - weg(i, 0)) / (weg(i, 1) - weg(i, 0)), t = mi(...ZUG[i], .5 - Math.sin(Math.asin(1 - 2 * f) / 3)), p = bahn(i, a).addScaledVector(LAENGS, (z() - .5) * .55 * RS); p.y = -.0012; return {t, p, v: HIN.clone().multiplyScalar(r * (.10 + .50 * z())).add(V((z() - .5) * .30, -.14 - .34 * z(), (z() - .35) * .30))};}, fall); A.add(K.m);
  // abgerissene Rolle: die Münzkante schiebt sie nach links unten vom Siegel, sie rollt ab, dreht sich dabei weg und fällt mit Luftwiderstand vor dem Schild herunter
  const rolle0 = F.mitte.clone(), QA = new THREE.Quaternion(), stelleRolle = t => {const u = Math.max(0, t - RISS); F.rolle.visible = t >= ZUG[0][0] && t < RISS + .75; if (!F.rolle.visible) return; const k = 6.5, d = (1 - Math.exp(-k * u)) / k; F.rolle.position.copy(rolle0).add(V(0, -.26 * d, 0).addScaledVector(HIN, .30 * d).addScaledVector(fall, 9.81 / k * (u - d)).multiplyScalar(1 / EINH)); F.rolle.quaternion.setFromAxisAngle(V(0, -1, 0), 3.2 * u * ss(0, .14, u)).multiply(QA.setFromAxisAngle(LAENGS, 9 * u * ss(0, .10, u)));};
  // ---------- Handy und Lichtlinie ----------
  const hy = handy(), li = lichtlinie(), HP = V(.0580, -.0300, -.0600), hoehe = V(-.36, .20, .91).normalize(), vorn = V(-.34, -.93, .02); A.add(hy.g, li.g); const HQ = (() => {const z = hoehe, y = vorn.clone().addScaledVector(z, -vorn.dot(z)).normalize().negate(), x = V().crossVectors(y, z).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));})();
  const codeM = V(-.0036, -.0014, -.0100), quer = V(.90, 0, .30).normalize(), laengs = V(-.30, 0, .90).normalize();
  // ---------- Zifferblatt, Licht auf der Plakette, Lichtpunkte ----------
  const zb = zifferblatt(RS), sl = siegellicht(RS, sp.z, .078), ruheP = schattenscheibe(RS * 1.012, -.00088, [.085, .046, .020]), ruheS = schattenscheibe(RS * 1.03, -.00135, [.150, .157, .195]); Q.add(zb.g, ruheP.m); A.add(sl.m, ruheS.m); const rueck = H.siegel.deck.children[1].material, RUECK = rueck.emissive.clone(), rand = H.siegel.rand.material; const PF = V(...P), lp = lampe({p: [P[0] - .22, P[1] - .95, P[2] + .34], z: P, c: '#fff1d6', I: 2.1, w: .0292, pen: .30, an: 0}), balken0 = H.plakette.balken.position.y, m27 = H.plakette.mitte.material; m27.transparent = true;
  const ORTE = [V(P[0], P[1] - .02, P[2]), V(-.90, 1.23, .575), V(-.90, 1.36, .075), V(-.80, .16, 1.17), V(-.80, .62, 1.03)], punkte = ORTE.map((o, i) => {const p = lichtpunkt(); p.m.position.copy(o); g.add(p.m); if (i === 4) p.farbe([1, .40, .05]); return p;});

  function stelle(t) {
    const z = t >= LICHT.um ? t - L : t, an = z <= BIS;
    // Scheinwerfer: nur solange die Station gilt
    if (an) {const o = lichtort(z); o[1] += wagenY(t); w.lichtort = o;} else w.lichtort = null;
    // Siegel: Schimmer, Folie, Code
    const sieg = ss(Z.siegel - .08, Z.siegel + .10, z) * (1 - ss(Z.kz - .10, Z.kz + .30, z)); H.glimmen(.15 * sieg);
    // Ecke steht schon in Bild 0 leicht ab, darunter dringt Licht hervor und schlägt einmal bis „Siegel“; der Ring zieht sich auf „Siegel“ einmal herum
    const lugt = 1 + .5 * ss(.05, .34, z) * (1 - ss(.36, .95, z)), spalt = lugt * (1 - ss(AUF[0] + .20, AUF[1], z)); UT.glut.value = z < AUF[1] ? spalt : 0; sl.stelle(cl((z - Z.siegel + .05) / .34), ss(Z.siegel - .06, Z.siegel + .02, z) * (1 - ss(Z.kz - .08, Z.kz + .30, z)), .46 * sieg, z < AUF[1] ? spalt : 0); rueck.emissive.setRGB(RUECK.r + .01 * spalt, RUECK.g + .20 * spalt, RUECK.b + .26 * spalt);
    const zupf = HUB + .045 * ss(Z.kz - .25, Z.kz + .15, z) + .010 * Math.sin((z - Z.kz) * 21) * ss(Z.kz - .1, Z.kz + .1, z) * (1 - ss(Z.kz + .15, Z.kz + .40, z)), ab = z >= ZUG[0][0]; H.rolle(z >= AUF[1] ? K0 : Math.min(K0, zupf + (K0 - HUB - .045) * s5(AUF[0], AUF[1], z))); H.siegel.deck.visible = !ab; stelleRolle(z);
    F.zug.set(...[0, 1, 2].map(i => {const r = i % 2 ? -1 : 1; return z <= ZUG[i][0] ? -2 * r : z >= ZUG[i][1] ? 2 * r : weg(i, ss(...ZUG[i], z)) + .06 * r;}));
    const tot = ss(Z.tot + .02, Z.tot + .42, z), flack = z > Z.tot && z < Z.tot + .30 ? .55 + .45 * Math.cos((z - Z.tot) * 62) : 1, an1 = mi(.20 * ss(AUF[0] + .25, AUF[1], z), 1, ss(Z.geheim - .03, Z.geheim + .10, z)) * (1 + .55 * ss(Z.geheim - .03, Z.geheim + .10, z) * Math.exp(-Math.max(0, z - Z.geheim - .08) * 5)),   // frei liegend glimmt er nur, auf „Geheimcode“ leuchtet er voll auf
       lauf = cl((z - SCAN[0]) / (SCAN[1] - SCAN[0])), wo = lauf < .5 ? lauf * 2 : 2 - lauf * 2, zeile = mi(.0125, -.0165, s5(0, 1, wo)), liest = ss(SCAN[0] - .02, SCAN[0] + .12, z) * (1 - ss(SCAN[1] - .10, SCAN[1] + .04, z)), nah = q => liest * Math.exp(-(((zeile - q) / .0042) ** 2)), k = an1 * (1.04 + .07 * Math.sin(z * 2.6)) * (1 - tot) * flack;
    H.code(k, 1 + .8 * nah(.0045), 1 + .9 * nah(-.0075)); if (tot > 0) {cz.color.lerp(GRAU, tot); cp.color.lerp(GRAU, tot);} UT.tot.value = tot; UT.blass.value = .25 * ss(Z.p[2], Z.p[4], z); H.siegel.code.visible = z > Z.kz - .3; F.rest.visible = ab;   // das entwertete Siegel bleibt mit grauem Code und Folienrest stehen
    rand.metalness = .55 * (1 - tot); rand.color.setScalar(1 + .45 * tot);
    // Immer nur eines von beiden im Licht: Plakette zurückgenommen, solange es um das Siegel geht; bei der Plakette tritt das Siegel zurück (dort steht der Untertitel)
    ruheP.stelle(.52 * ss(Z.siegel - .08, Z.kz + .10, z) * (1 - ss(E('code') - .30, Z.p[0], z))); ruheS.stelle(.46 * ss(Z.schwarz, Z.plak + .1, z) * (1 - ss(Z.aus - .20, Z.aus + .15, z)));
    // Handy
    {const r = s5(HANDY[0], HANDY[1], z), h = ss(HANDY[2], HANDY[3], z) ** 1.25; hy.g.visible = z > HANDY[0] && z < HANDY[3]; if (hy.g.visible) {const q = 1 - r, s = z - HANDY[1]; hy.g.position.copy(HP).add(V(.090 * q + .100 * h, -.040 * q - .030 * h, -.150 * q - .165 * h + .0012 * Math.sin(s * 2.2) * (1 - h))); hy.g.quaternion.setFromAxisAngle(V(0, 1, 0), .34 * q + .30 * h).multiply(HQ); hy.stelle(lauf, cl((z - FERTIG) / .42));}
      va.set(0, 0, HH / 2 + .0002).applyQuaternion(hy.g.quaternion).add(hy.g.position); li.stelle(liest, va, codeM.clone().addScaledVector(laengs, zeile + .002), quer.clone().multiplyScalar(.0190), laengs.clone().multiplyScalar(.0052));}
    // Münze und Krümel
    {const a = Z.kratz - .52, b = ZUG[2][1] + .52; MK.visible = z > a && z < b; KS.stelle(va.set(0, 0, 0), 0); if (MK.visible) {MK.position.copy(muenzort(z)); va.copy(MK.position).addScaledVector(U, -MR); KS.stelle(va, .80 * Math.exp(-Math.max(0, -.0008 - va.y) * 420)); const i = z < ZUG[1][0] - .04 ? 0 : z < ZUG[2][0] - .04 ? 1 : 2, kipp = .10 * (ss(ZUG[0][1], ZUG[1][0], z) - ss(ZUG[1][1], ZUG[2][0], z)) + .55 * (1 - s5(a, ZUG[0][0], z)) - .60 * s5(ZUG[2][1] - .06, b, z); va.copy(blick).addScaledVector(U, -blick.dot(U)).normalize().applyAxisAngle(U, kipp); vb.crossVectors(va.clone().negate(), U).negate(); lage.makeBasis(vb.crossVectors(va.clone().negate(), U).normalize(), va.clone().negate(), U); MK.quaternion.setFromRotationMatrix(lage);}}
    K.stelle(z);
    // fünf Lichtpunkte
    const weg5 = 1 - ss(Z.loesen + .12, Z.loesen + .45, z); punkte.forEach((p, i) => {const k = ss(Z.p[i] - .02, Z.p[i] + .16, z) * weg5; let wl = z > Z.p[i] ? (z - Z.p[i]) / .55 : -1; if (i === 4) for (const s of [Z.letzte, Z.selbst]) if (z >= s) wl = (z - s) / .85; if (!i) {const gross = ss(Z.p[0] + .35, Z.p[0] + 1.0, z); p.mass(mi(1.15, .74, gross), .32 * gross, gross);} p.stelle(k * (i || z > Z.p[0] + 1.0 ? 1 : mi(.34, 1, ss(Z.p[0] + .35, Z.p[0] + 1.0, z))) * (i === 4 ? 1 + .25 * Math.exp(-Math.max(0, wl) * 4) : 1 - .35 * ss(Z.letzte - .1, Z.letzte + .25, z)), cl((z - Z.p[i]) / .3), wl > 1 ? -1 : wl);});
    // Plakette als Uhr
    const fort = 1 - ss(Z.aus - .20, Z.aus + .14, z), heb = ss(Z.balken - .10, Z.balken + .16, z) * (1 - ss(Z.balken + 1.30, Z.balken + 1.85, z)) * (.80 + .20 * Math.cos((z - Z.balken) * 2 * PI / .8)), hell = ss(Z.schwarz, Z.plak, z) * (1 - ss(Z.aus + .1, Z.aus + .6, z)); lp.an = hell; H.plakette.balken.position.y = balken0 - .0032 * heb;
    const um = Math.max(heb, ss(Z.neun - .02, Z.neun + .08, z) * (.50 + .50 * Math.exp(-Math.max(0, z - Z.neun) * 3)) * fort), blatt = cl((z - Z.uhr + .06) / .80), wachs = s5(Z.uhr + .20, Z.uhr + .82, z), n = z - Z.neun, blitz = ss(-.03, .08, n) * Math.exp(-Math.max(0, n - .08) * 2.6) * fort;   // der Balken ist der Zeiger: beide bleiben auf der 9 stehen und leuchten auf „neun“ gemeinsam mit ihr auf
    zb.stelle({an: z > Z.uhr - .08 ? fort : 0, blatt, um, wachs, dreh: 0, blitz, neun: ss(Z.neun, Z.neun + .16, z), bogen: s5(Z.sept - .42, Z.sept + .06, z), sek: ss(Z.sept, Z.sept + .16, z), puls: Math.exp(-Math.max(0, n) * 6) * (n > 0 ? 1 : 0) + Math.exp(-Math.max(0, z - Z.sept) * 4) * (z > Z.sept ? 1 : 0)}); m27.opacity = 1 - ss(Z.uhr + .05, Z.uhr + .45, z) * fort; H.balken(0); H.neun(0); H.mitte(0); H.zahlen(0);}

  const ereignisse = [{t: Z.siegel, art: 'lichtakzent', staerke: .6}, {t: Z.kz - .10, bis: AUF[1], art: 'folie', staerke: 1}, {t: Z.geheim, art: 'code_an', staerke: 1}, {t: SCAN[0], bis: SCAN[1], art: 'scan', staerke: 1}, {t: ZUG[0][0], bis: ZUG[2][1], art: 'kratzen', staerke: 1}, {t: Z.tot, art: 'erlischt', staerke: 1}, ...Z.p.map(t => ({t, art: 'lichtpunkt', staerke: 1})), {t: Z.uhr - .06, bis: Z.uhr + .82, art: 'zifferblatt', staerke: 1}, {t: Z.neun, art: 'rasten', staerke: 1}, {t: Z.sept, art: 'neun', staerke: 1}];
  return {g, stelle, kamera, ereignisse, amAuto: true, H};
}
