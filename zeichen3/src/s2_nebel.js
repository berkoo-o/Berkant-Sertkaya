// Station 2: Nebelbank mit Leitpfosten. Ein Wagen kommt mit gelblichem Schein entgegen und zieht links vorbei, dann rechts das Rechteck, quer über die Straße links die zwei Punkte; am Ende rote Rückleuchten im Nebel (Laster gehört Station 3).
import * as THREE from 'three'; import {PI, V, saat, rnd, zw, gruppe, kiste, zyl, rohr} from './bau.js'; import {im, ss, s5, L} from './zeit.js'; import {LASTER} from './strecke.js'; import {pfostenReihe, UHR} from './s2_pfosten.js'; import {Nebelfeld} from './s2_nebelfeld.js'; import {gras} from './s2_gras.js'; import {wagenModell} from './wagen_modell.js'; import {Schein} from './s1_licht.js';
const G = PI / 180, YP = [-9, 3, 15, 27, 39, 51], XP = 4.45, HELD = 1, T1 = im('pfosten', 'Rechteck'), T2 = im('pfosten', 'zwei');
// ---------- Kamera: eigene weiche Bahn durch wenige Punkte, daraus dichte Stützen ----------
// [t, Ort x, y, z, Blick nach rechts, nach oben (Grad), Bildbreite je Meter Abstand, Schärfeabstand, Blende, E, kegel, regen]
const BAHN = [
  [12.10, .797, -20.41, 3.11, 3, -6, .630, 13.5, .020, 3.3, .34, 1],
  [13.00, 1.45, -12.5, 1.85, -3.0, -4.2, .66, 11, .018, 3.2, .38, .4],
  [13.66, 2.35, -5.7, 1.30, 0, -2.8, .62, 7.5, .012, 3.0, .40, .10],
  [14.25, 3.35, -1.15, 1.03, 4.4, -2.3, .53, 3.6, .008, 2.4, .42, 0],
  [14.86, 3.95, 1.02, .92, 7.6, -1.8, .475, 1.80, .0050, 2.0, .42, .04],
  [15.42, 4.13, 1.58, .89, 9.2, -1.8, .458, 1.36, .0042, 2.0, .42, .04],
  [15.86, 4.18, 1.72, .88, 9.7, -2.0, .455, 1.24, .0042, 2.0, .42, .04],
  [16.30, 2.95, .55, 1.06, 11.2, -3.2, .52, 2.9, .008, 2.7, .44, .06],
  [16.74, .10, -.20, 1.20, 0, -3.6, .57, 9, .010, 3.0, .44, .06],
  [17.12, -2.60, .70, 1.05, -11.2, -3.2, .52, 2.9, .008, 2.7, .44, .06],
  [17.42, -3.84, 1.32, .92, -9.4, -2.4, .495, 1.64, .0048, 2.0, .42, .04],
  [17.74, -4.12, 1.60, .89, -9.2, -2.4, .500, 1.34, .0042, 2.0, .42, .04],
  [18.54, -4.18, 1.75, .88, -9.8, -2.45, .505, 1.21, .0042, 2.0, .42, .04],
  [18.97, -3.35, 1.95, 1.12, -8.6, -2.8, .49, 3.0, .009, 2.6, .42, .1],
  [19.42, -1.55, 4.05, 2.00, 1.0, -4.6, .565, 10, .015, 3.2, .36, .5],
  [19.95, .693, 7.10, 3.16, 4, -6, .6154, 13, .020, 3.3, .34, 1]];
const bahn = (() => {const K = BAHN.map(k => {k = [...k]; k[7] = Math.log(k[7]); k[8] = Math.log(k[8]); return k;}), n = K.length, C = K[0].length, S = K.map((_, i) => K[0].map((_, c) => {if (!c) return 0; if (i === 0 || i === n - 1) {const j = i ? n - 1 : 1; return (K[j][c] - K[j - 1][c]) / (K[j][0] - K[j - 1][0]);} const h = K[i][0] - K[i - 1][0], g = K[i + 1][0] - K[i][0], u = (K[i][c] - K[i - 1][c]) / h, v = (K[i + 1][c] - K[i][c]) / g; if (u * v <= 0) return 0; const a = 2 * g + h, b = g + 2 * h; return (a + b) / (a / u + b / v);}));
  return t => {let i = 0; while (i < n - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], u = (t - a[0]) / h; return a.map((_, c) => c ? (2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * S[i][c] + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * S[i + 1][c] : t);};})();
const stuetze = t => {const [, x, y, z, a, p, w, d, bl, E0, ke, regen] = bahn(t), D = Math.exp(d), f = 1 - ss(12.2, 13.3, t) * (1 - ss(19.2, 19.95, t)); return [t, x + D * Math.sin(a * G) * Math.cos(p * G), y + D * Math.cos(a * G) * Math.cos(p * G), z + D * Math.sin(p * G), -a, -p, w * D, D, Math.exp(bl), {E: E0, kegel: ke, regen, abend: .13 + .87 * f, blau: 1}];};
export const kamera = []; for (let t = 12.45; t < 19.64; t += .14) kamera.push(stuetze(+t.toFixed(3)));

// Ort der Kamera und Schärfeabstand zu jeder Zeit (auch außerhalb der eigenen Strecke, dort nur ungefähr), damit jedes Bild für sich gerechnet werden kann
const auge = t => {if (t < 12.1) return [.8, -20.41 - 7.2 * (12.1 - t), 3.1, 13.5]; if (t > 19.95) return [.7, 7.1 + 6 * (t - 19.95), 3.1, 13]; const b = bahn(t); return [b[1], b[2], b[3], Math.exp(b[7])];};
// Schein der Reflektoren im Nebel: Lichthof mit natürlichem Abfall, immer zur Kamera gedreht
function lichthof(n) {const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]); const a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), k = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); a.setUsage(THREE.DynamicDrawUsage); k.setUsage(THREE.DynamicDrawUsage); q.setAttribute('ort', a); q.setAttribute('kraft', k); q.instanceCount = n;
  const o = new THREE.Mesh(q, new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'attribute vec4 ort; attribute float kraft; varying vec2 q; varying float k; void main(){ q = position.xy; k = kraft; vec4 p = modelViewMatrix * vec4(ort.xyz, 1.); p.xy += position.xy * ort.w; p.z += .12; gl_Position = kraft > .0005 ? projectionMatrix * p : vec4(2., 2., 2., 1.); }', fragmentShader: 'varying vec2 q; varying float k; void main(){ float r = dot(q, q); if (r > 1.) discard; float f = (1. / (1. + r * 34.) - 1. / 35.) * (1. - r); gl_FragColor = vec4(vec3(.84, .92, 1.08) * f * k, 1.); }'})); o.frustumCulled = false; o.renderOrder = 7;
  return {o, setze(i, x, y, z, r, h) {a.setXYZW(i, x, y, z, r); k.setX(i, h);}, fertig() {a.needsUpdate = k.needsUpdate = true;}};}

export async function bauen(D) {saat(57); const g = new THREE.Group();
  // Wo Station 3 Schutzplanken hat (rechts Weltmaß 86 bis 126, links 70 bis 102), stehen die Pfosten dahinter auf dem Erdwall
  const ort = s => YP.map(y => {const w = y + D.y0; return (s > 0 ? w > 84 : w > 70 && w < 104) ? [s * 4.92, y, .15] : [s * XP, y];}), re = pfostenReihe(ort(1), 1), li = pfostenReihe(ort(-1), -1); g.add(re.g, li.g);
  const wiese = gras({helden: [[XP, YP[HELD]], [-XP, YP[HELD]]], reihe: [...ort(1), ...ort(-1)], von: -16, bis: 30}); g.add(wiese.g);
  // Weidezaun beiderseits: Eichenpfähle, drei Drähte
  g.add(gruppe(() => {for (const s of [-1, 1]) {const X = y => s * (8.1 + .25 * Math.sin(y * .31 + s)); let vor = null; for (let y = -15; y <= 33; y += 3.6) {const x = X(y), h = zw(1.12, 1.24), nx = zw(-.05, .05), ny = zw(-.05, .05); zyl('putz', ['#6a5a4a', '#5c4f44', '#72655a'][Math.floor(rnd() * 3)], .058, .050, h + .2, [x, y, h / 2 - .1], [nx, ny, 0], 11); if (vor) for (const [k, z] of [.42, .74, 1.05].entries()) rohr('metall', '#79828c', [[vor[0], vor[1], z], [(vor[0] + x) / 2, y - 1.8, z - .035 - .012 * k], [x, y, z]], .0032, 6, 4); vor = [x, y];}}}));
  // Gegenverkehr: dunkelblauer Wagen, Fahrspur links, rund 30 km/h
  const A = await wagenModell(), wg = new THREE.Group(); wg.add(A.g); wg.rotation.z = PI; g.add(wg); A.stoff.lack.color.set('#24364f'); A.g.traverse(o => {if (/^(sitz|heizdraht|lens_rot|led_brems|led_rueck|chrom)/.test(o.name)) o.visible = false; if (o.name === 'innen') o.castShadow = false; const m = o.material && o.material.map; if (m && m.image && m.image.width > 300) {const c = m.image.getContext('2d'); c.fillStyle = '#eef0ec'; c.fillRect(52, 10, 300, 54); c.fillStyle = '#15171b'; c.font = '800 58px "Inter Tight"'; c.textAlign = 'center'; c.fillText('XX NB 41', 199, 60); m.needsUpdate = true;}});
  A.raeder.forEach((q, i) => q.traverse(o => {if (!o.isMesh) return; if ((o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) > 60000) {o.castShadow = false; if (i % 2) o.visible = false;}}));      // Felgen der abgewandten Seite sieht man nie
  const VW = 8.2, wy = t => -2.2 - VW * (t - 14.45), wx = -1.88, lp = [-1, 1].map(() => D.lampe({p: [0, 0, 0], z: [0, 0, 0], c: '#ffd9a0', I: 46, w: .52, pen: .95}));
  const hof = new Schein(4, 9); g.add(hof.o);
  const F = new Nebelfeld(D, {huelle: 'smoothstep(-17., -6., p.y) * (1. - smoothstep(hu.x, hu.y, p.y))'}); g.add(F.o);
  const schein = lichthof(YP.length * 2); g.add(schein.o); D.w.ohneSpiegel.push(schein.o);
  // Der Nebel verschluckt die Lichter im fernen Tal (kleine Punkte zerfallen sonst in der Unschärfe zu Mustern). Hängt nur an der Uhr der Bühne, nicht am vorigen Bild
  D.w.fern.traverse(o => {if (!o.isPoints) return; const c = o.material.color.clone(); o.onBeforeRender = () => {const t = D.w.UR.zeit.value * L, k = 1 - ss(13.2, 14.4, t) * (1 - ss(19.1, 20.2, t)); o.material.color.copy(c).multiplyScalar(k); o.material.opacity = k * (o.material.userData.nah ?? 1); o.material.uniformsNeedUpdate = true;}; o.material.transparent = true; o.material.needsUpdate = true;});
  const auf = (t, a, s = .16) => s5(a, a + s, t) * (1 + .35 * Math.exp(-Math.max(0, t - a - s) * 5));      // Aufleuchten mit kurzem Überschwinger
  function stelle(t) {if (t > 40) t -= L; wiese.zeit.value = UHR.value = t;
    // Reflektoren: unser Licht erreicht sie nacheinander, auf dem Wort strahlt der Pfosten ganz auf
    const S = [[0, 12.2], [1, 12.6], [2, 13.0], [3, 13.35], [4, 13.7], [5, 14.0]]; let n = 0; const [ax, ay, az, ad] = auge(t);
    for (const [R, x, T, s] of [[re, XP, T1, 1], [li, -XP, T2, -1]]) {S.forEach(([i, a]) => {const rang = i - HELD, wo = rang >= 0 ? auf(t, T - .06 + rang * .24) : 0, k = .62 * auf(t, a, .3) * (1 - .82 * ss(13.9, 14.7, t) * (rang === 0 ? 1 : 0) - .3 * ss(14.2, 15, t) * (rang > 0 ? 1 : 0)) + (rang === 0 ? 1.75 : .40) * wo, [px, py, pz] = R.mitte[i], d = Math.hypot(px - ax, py - ay, pz - az), nah = ss(1.4, 7, d), im = .1 + .9 * Math.min(1.3, (ad * 1.13 / d) ** 2);
      R.licht(i, k * (.46 + 1.9 * nah) / im); schein.setze(n++, px, py - .05, pz, .42 + .030 * d, k * (.09 + .72 * nah) * Math.exp(-d * .026));}); R.fertig();}
    schein.fertig();
    // Wagen
    const y = wy(t), da = t > 7 && t < 16.4 ? ss(7.4, 9.6, t) : 0; wg.visible = da > 0; const vor = y - 2.10; if (da) {wg.position.set(wx, y, 0); const dreh = -y / A.R; A.raeder.forEach(r => {r.rotation.x = -dreh;}); A.licht(da);}
    const lamp = [-1, 1].map(k => [wx + k * .66, vor, .69, k * .02, -1, -.030, da * .9, 0]); lp.forEach((l, i) => {l.p = [lamp[i][0], vor - .05, .69]; l.z = [lamp[i][0], vor - 11, .0]; l.an = da * .42; hof.setze(i, lamp[i][0], vor - .06, .69, .62, 3.0 * da, 2.5 * da, 1.75 * da, 1); hof.setze(i + 2, lamp[i][0], vor - .06, .69, 2.0, .42 * da, .36 * da, .26 * da, 0);}); hof.fertig(); hof.o.visible = da > 0;
    // Rückleuchten des Lasters färben den Nebel
    const e = LASTER.eins, r = t > e.von && t < e.bis ? ss(e.von + .2, e.von + 1.4, t) : 0, ly = e.y(t) - D.y0 - .06, rot = [-1, 1].map(k => [e.x(t) + k * 1.05, ly, .92, r * 2.4]);
    // eigene Scheinwerfer als sichtbare Kegel im Nebel: auf der Anfahrt kräftig, in den Nahaufnahmen zurückgenommen
    const wir = ss(11.2, 12.4, t) * (1 - ss(13.0, 13.9, t)) + .5 * ss(16.0, 16.5, t) * (1 - ss(16.9, 17.3, t)) + .7 * ss(18.7, 19.4, t) * (1 - ss(20.0, 21.0, t)), W = [-1, 1].map(k => [ax + .25 + k * .62, ay + 1.6 + ad * .10, .66, k * .05, 1, -.045, wir * .55, 1]);
    // zum Schluss steht der Nebel noch einmal dicht vor uns, dann fahren wir hinaus (Rückleuchten tauchen auf)
    const raus = ss(19.75, 21.3, t), dick = ss(18.4, 19.2, t) * (1 - raus);
    F.stelle(t, {hu: [7 + 6 * dick - 3 * raus, 24 + 6 * dick - 6 * raus, 0, 0], dicht: .235 - .075 * ss(14.2, 15, t) + .02 * ss(16.0, 16.6, t) * (1 - ss(16.9, 17.4, t)) + .19 * dick - .06 * raus, lampen: [...(da ? lamp : [null, null]), ...(wir > .001 ? W : [])], rot: r ? rot : []});}
  const ereignisse = [{t: 11.8, bis: 15.0, art: 'Wagen kommt entgegen, zieht links vorbei (dicht bei 14,35)', x: -.7, staerke: .6}, {t: T1, bis: T1 + .3, art: 'Reflektor leuchtet auf', x: .3, staerke: .35}, {t: 15.95, bis: 17.45, art: 'Schwenk quer über die Straße', x: 0, staerke: .3}, {t: T2, bis: T2 + .3, art: 'Reflektor leuchtet auf', x: -.3, staerke: .35}, {t: 19.1, bis: 19.95, art: 'Laster voraus', x: .3, staerke: .4}];
  return {g, stelle, kamera, ereignisse, von: -18, bis: 54, baumfrei: [[-10.5, 10.5, -18, 34]], F,
    strasse(c) {c.fillStyle = '#00f'; for (const s of [-1, 1]) for (let y = -18; y < 34; y += .16) {const b = .16 + .15 * Math.abs(Math.sin(y * 2.1 + s) + .6 * Math.sin(y * 5.3)) ; c.fillRect(s > 0 ? 3.85 : -3.85 - b, y, b, .17);}}};}
