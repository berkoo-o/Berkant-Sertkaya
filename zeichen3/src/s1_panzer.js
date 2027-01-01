// Station 1: die beiden Kampfpanzer. Nummer 1 rollt vom ersten Bild an auf uns zu und dicht vorbei, Nummer 2 folgt im Abstand über die Brücke (dasselbe Modell, gemeinsamer Lack). Alles hängt nur an s (Sekunden um die Naht).
import * as THREE from 'three'; import {PI} from './bau.js'; import {panzer, fahrlage} from './panzer.js'; import {Wolke} from './s1_teilchen.js'; import {Schein, kegel} from './s1_licht.js'; import {fontaene, perlen} from './s1_schwall.js'; import {cl, ss} from './zeit.js';
const zuf = i => {const q = Math.sin(i * 127.1 + 311.7) * 43758.5453; return q - Math.floor(q);};
// Wege aus UMBAU.md: Mitte y = y0 − V · s; nass = Strecke, auf der die rechte Kette Wasser aufwirft
export const V = 7.6, WEG = [{x: .8, y0: 14.4, von: -8.5, bis: 5.2, nass: [2.3, -5.2]}, {x: .2, y0: 54.6, von: -3, bis: 9.6, nass: [6.0, -2.6]}], yP = (i, s) => WEG[i].y0 - V * s, wann = (i, y) => (WEG[i].y0 - y) / V;
// Pfütze rechts vor der Brücke, durch die beide rollen: y von … bis
export const PFUETZE = {x: 2.30, von: 4.6, bis: -5.4, breit: .95};
// Fahrbahnübergänge: die erste Rolle (2,3 m vor der Mitte) und die letzte (2,5 m dahinter) schlagen auf
export const STOESSE = [29, 5].flatMap(y => [0, 1].flatMap(i => [[i, wann(i, y + 2.3), 1], [i, wann(i, y - 2.5), .6]])).sort((a, b) => a[1] - b[1]);
const klapp = (i, s) => {let q = 0; for (const [j, t, k] of STOESSE) if (j === i && s > t && s < t + 1.6) q += (k > .8 ? 1 : -.7) * Math.exp(-(s - t) * 3.4) * Math.sin((s - t) * 10.5) * ss(0, .05, s - t); return q;};
// Beben neben uns: nur wenn ein Panzer dicht vorbeirollt, sonst steht die Kamera still (Lesefenster 4,0–6,3 s: null)
export const beben = s => {const a = Math.exp(-(((yP(0, s) + 4.2) / 4.4) ** 2)) * ss(1.6, 1.95, s) * (1 - ss(2.85, 3.3, s)), b = .75 * Math.exp(-(((s - 7.35) / .42) ** 2)) * ss(6.8, 7.0, s) * (1 - ss(7.5, 7.7, s)); return a + b;};

export function panzerzug(D, g) {const w = D.w, P = [], lp = D.lampe({p: [0, 0, 0], z: [0, 0, 0], c: '#ffe6bd', I: 21, w: .52, pen: 1});
  // gemeinsamer Lack: regennass, unten stärker verschlammt, dazu kühles Kantenlicht von hinten oben, damit die Form auch gegen die eigenen Scheinwerfer lesbar bleibt
  const nass = o => {const m = o.material; if (!m || !m.userData.u || m.userData.nass) return; m.userData.nass = true; m.envMapIntensity = 1.35; const alt = m.onBeforeCompile, k = m.customProgramCacheKey(); m.customProgramCacheKey = () => k + 'nass'; m.onBeforeCompile = (s, r) => {alt.call(m, s, r); s.uniforms.hellB = w.UH.hell; s.fragmentShader = 'uniform float hellB;\n' + s.fragmentShader.replace('- .18, sl =', '- .10, sl =').replace('float roughnessFactor = gRau;', 'float nx = texture(tN, vO * vec3(.55, .55, .12) + .21).b; float roughnessFactor = gRau * mix(1., .36, smoothstep(.34, .62, nx));')
      .replace('#include <opaque_fragment>', `{ vec3 ew = normalize(vViewPosition), nw = inverseTransformDirection(normal, viewMatrix), bl = normalize(vec3(-.42, .72, .52)), vb = inverseTransformDirection(ew, viewMatrix); float st = pow(1. - max(dot(normal, ew), 0.), 3.5), di = max(dot(nw, bl), 0.), sp = pow(max(dot(nw, normalize(bl + vb)), 0.), mix(90., 14., roughnessFactor)); outgoingLight += vec3(.42, .58, 1.) * hellB * gAO * (diffuseColor.rgb * di * .9 + sp * mix(.75, .12, roughnessFactor) + st * smoothstep(-.2, .7, nw.z) * .10)
#ifdef USE_INSTANCING
 * .22
#endif
; }\n#include <opaque_fragment>`);};};
  for (const [i, q] of WEG.entries()) {const pz = panzer({ziel: g, tarn: 'dreifarb', saat: 3, wie: P[0]?.pz}); pz.g.traverse(nass);
    const schein = new Schein(4), strahl = [-1, 1].map(() => {const o = kegel(.08, 1.25, 7.5, [1, .92, .76], .20); g.add(o); return o;}); g.add(schein.o);
    // Schatten unter der Wanne, damit der Panzer satt auf der Straße steht
    const unter = new THREE.Mesh(new THREE.PlaneGeometry(5.0, 9.4), new THREE.ShaderMaterial({transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, vertexShader: 'varying vec2 q; void main(){ q = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 q; void main(){ vec2 d = max(abs(q) - vec2(1.62, 3.0), 0.) / vec2(.85, 1.4); gl_FragColor = vec4(.004, .006, .012, .86 * pow(max(0., 1. - length(d)), 1.6)); }'})); unter.renderOrder = 2; g.add(unter); w.ohneSpiegel.push(unter);
    const n = i ? .7 : 1, gischt = new Wolke(Math.round(150 * n), {farbe: [.46, .53, .66], ro: 4}), abgas = new Wolke(46, {farbe: [.30, .33, .41], ro: 4}); g.add(gischt.o, abgas.o);
    // Tropfen von den Ketten: dauernd auf der nassen Fahrbahn, rechts zu uns hin dichter als links
    const spr = [[1, 1100], [-1, 420]].map(([s, m]) => {const o = perlen(w, {x: q.x + s * 1.78, seite: s, y0: q.y0, v: V, n: Math.round(m * n), kreis: true, hoch: .62, weit: .8, dick: .8, saat: 31 + i * 7 + s}); g.add(o.o); return o;});
    P.push({q, pz, schein, strahl, unter, gischt, abgas, spr, i});}
  // Schwall aus der Pfütze: vordere Rolle am stärksten, die hintere wirft das Wasser noch einmal hoch. Panzer 2 etwas flacher und enger, weil wir dann dicht neben ihm fahren
  const schwall = WEG.map((q, i) => {const k = i ? .82 : 1, u = {x: q.x + 1.80, y0: q.y0, v: V, von: q.nass[0], bis: q.nass[1]}, wand = fontaene(w, {...u, wellen: [[-2.62, 1.12, 1.3, 1], [-2.40, 1.0, 2.0, 2], [-1.6, .95, 1.5, 3], [-.1, .90, 1.8, 4], [1.5, 1.0, 1.5, 5], [2.55, 1.35, 1.3, 6]].map(([c, st, we, sa]) => [c, st * k, we * (i ? .6 : 1), sa + i * 9])}), guss = perlen(w, {...u, n: i ? 2400 : 3400, hoch: i ? .9 : 1.15, weit: i ? .42 : .62, dick: 1.2, saat: 5 + i}); g.add(wand.o, guss.o); return {wand, guss, t0: wann(i, q.nass[0] + 2.62), t1: wann(i, q.nass[1] - 2.6) + 1.4};});

  function einer(p, s) {const {q, pz, schein, strahl, unter, gischt, abgas, spr, i} = p, da = s > q.von && s < q.bis; pz.g.visible = schein.o.visible = gischt.o.visible = abgas.o.visible = da; spr.forEach((o, j) => o.zeit(s, da ? 1 : 0, g.parent?.position.y || 0)); if (!da) {unter.position.z = -60; /* nicht über visible: werk.js schaltet alles aus ohneSpiegel nach dem Spiegelbild wieder ein */ strahl.forEach(o => {o.visible = false;}); return;}
    const y = yP(i, s), f = fahrlage(u => V * u, s, {rauh: 2.2}), kl = klapp(i, s); f.nick += .42 * kl; f.feder += .010 * kl; unter.position.set(q.x, y, .008);
    // Turm: schaut leicht zur Seite, damit das Rohr von vorn als Rohr zu sehen ist, und dreht beim Heranrollen langsam nach vorn
    pz.stelle(q.x, y, 180).lage(f).turm(i ? 2.5 : 1.2).rohr(i ? 1.5 : 2.2 - 1.0 * ss(.2, 2.0, s));
    // Scheinwerfer: Abblendlicht, das die Wanne nicht überstrahlt; dicht vor uns noch schwächer
    const auf = i ? ss(-3, -1.2, s) * (.30 + .70 * ss(1.5, 4.5, s)) : ss(-8.5, -6.5, s), nah = i ? 1 - .65 * ss(6.2, 7.0, s) : 1 - .55 * ss(.6, 1.9, s), k = auf * nah; pz.licht(.17 * k, .22, 0); const vl = y - 3.40, h = f.nick * PI / 180, zl = 1.36 + f.feder - 3.4 * Math.sin(h) * .9;
    strahl.forEach((o, j) => {o.position.set(q.x + (j ? 1 : -1) * 1.38, vl, zl); o.rotation.set(-PI / 2 + .10 + h, 0, 0); o.hell(k);}); for (let j = 0; j < 2; j++) {const x = q.x + (j ? 1 : -1) * 1.38; schein.setze(j, x, vl - .05, zl, .95, .60 * k, .52 * k, .38 * k, .30); schein.setze(j + 2, x, vl - .05, zl, 2.6, .10 * k, .095 * k, .085 * k, 0);} schein.fertig();
    const N = gischt.o.geometry.instanceCount, platsch = (i ? .7 : 1) * ss(q.nass[0] + 2.5, q.nass[0] + 1.7, y) * ss(q.nass[1] - 3.9, q.nass[1] - 2.7, y);
    for (let e = 0; e < N; e++) {const a = (s / 1.0 + zuf(e) + 9) % 1, r = e % 2 ? 1 : -1, yy = yP(i, s - a) + 3.2 - 6.2 * zuf(e + 90); gischt.setze(e, q.x + r * (1.95 + .75 * a * zuf(e + 50)), yy + .5 * a, .12 + .55 * a * zuf(e + 70), .15 + .55 * a, (.13 + (r > 0 ? .12 * platsch : 0)) * (1 - a) * cl(a * 8));} gischt.fertig();
    for (let e = 0; e < 46; e++) {const a = ((s / 1.7 + zuf(e + 33) + 9) % 1) * 1.7, r = e % 2 ? 1 : -1; abgas.setze(e, q.x + r * (.95 + .25 * a) + .3 * (zuf(e + 5) - .5), yP(i, s - a) + 3.8 + .8 * a, 1.55 + .95 * a - .1 * a * a, .16 + .55 * a, .13 * (1 - a / 1.7) * cl(a * 7));} abgas.fertig();}
  function stelle(s) {P.forEach(p => einer(p, s)); const i = s < 3.4 ? 0 : 1, q = WEG[i], y = yP(i, s), an = i ? ss(3.4, 3.6, s) * (1 - ss(8.6, 9.4, s)) : cl((s + 8.5) / 1.5) * (1 - ss(3.2, 3.4, s)); lp.an = an; lp.p = [q.x, y - 3.96, 1.25]; lp.z = [q.x, y - 12, .05]; const oy = g.parent?.position.y || 0; schwall.forEach(({wand, guss, t0, t1}) => {const an = s > t0 && s < t1 ? 1 : 0; wand.zeit(s, an, oy); guss.zeit(s, an, oy);});}
  return {stelle, pz: P.map(p => p.pz)};}
