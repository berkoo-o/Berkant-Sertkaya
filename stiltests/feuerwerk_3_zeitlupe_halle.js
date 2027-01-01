// Stiltest 3 „Zeitlupenlabor“: Prüfhalle, Prüfstände, Hochgeschwindigkeitskameras und Bodenmarken. Maße in Metern, z oben, wir schauen nach +y, die Rakete steht bei 0/0.
import * as THREE from 'three';
import {gruppe, mit, L, kiste, zyl, kugel, rohr, dreh, glied, add, ziel, matrix, RX, RXm, PI, V} from '../zeichen3/src/bau.js';
const BL = '#33496e', BL2 = '#22314c', DK = '#161d2a', GRAU = '#8c98a8', GELB = '#e8ab12';
const LICHT = [3.0, 3.9, 5.4], LICHT2 = [1.15, 1.75, 2.9];

// Bild auf einer Fläche, die nach −y schaut
export function tafel(w, h, malen, m, px = 2000, o = {}) {
  const c = document.createElement('canvas'); c.width = Math.round(w * px); c.height = Math.round(h * px); malen(c.getContext('2d'), c.width, c.height); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16;
  const g = new THREE.PlaneGeometry(w, h); g.applyMatrix4(new THREE.Matrix4().makeBasis(V(1, 0, 0), V(0, 0, 1), V(0, -1, 0))); g.applyMatrix4(matrix().multiply(m)); const q = new THREE.Mesh(g, new THREE.MeshStandardMaterial({map: t, roughness: .5, transparent: !!o.durch, ...(o.glut ? {emissive: '#fff', emissiveMap: t, emissiveIntensity: o.glut} : {})})); q.receiveShadow = true; ziel().add(q); return q;}

// ---------- Hochgeschwindigkeitskamera: schaut in ihrer eigenen −y-Richtung ----------
export function schnellkamera(p, nach, hb = 1, beine = true) {
  const d = V(...nach).sub(V(...p)), a = Math.atan2(d.x, -d.y), e = Math.atan2(d.z, Math.hypot(d.x, d.y));
  mit(L(p, [0, 0, a], hb), () => {mit(L([0, 0, 0], [-e, 0, 0]), () => {
    kiste('lack', '#20293a', [.092, .150, .096], [0, .03, 0], .008, [0, 0, 0], 3); kiste('metall', '#59667a', [.096, .010, .100], [0, -.044, 0], .004); kiste('metall', '#59667a', [.096, .008, .100], [0, .104, 0], .004);
    for (let i = 0; i < 9; i++) for (const s of [-1, 1]) kiste('matt', '#0d121b', [.004, .0045, .070], [s * .0465, -.020 + i * .0125, 0], .001, [0, 0, 0], 1);
    for (let i = 0; i < 7; i++) kiste('matt', '#0d121b', [.060, .0045, .003], [0, -.018 + i * .015, .0485], .001, [0, 0, 0], 1);
    for (const [x, z] of [[-.04, -.042], [.04, -.042], [-.04, .042], [.04, .042]]) zyl('chrom', '#aab4c2', .0028, .0028, .004, [x, -.050, z], [PI / 2, 0, 0], 12);
    // Objektiv mit Riffelringen
    const o = [[.030, .046, .020, '#aeb8c6', 'metall'], [.034, .064, .022, '#10141c', 'gummi'], [.036, .088, .026, '#161b26', 'lack'], [.0375, .110, .018, '#10141c', 'gummi'], [.0395, .134, .030, '#161b26', 'lack']];
    for (const [r, y, h, c, k] of o) zyl(k, c, r, r, h, [0, -y, 0], [PI / 2, 0, 0], 48); for (let i = 0; i < 44; i++) {const w = i / 44 * 2 * PI; kiste('gummi', '#0b0e14', [.0022, .018, .0022], [Math.cos(w) * .0345, -.064, Math.sin(w) * .0345], .0006, [0, w, 0], 1);}
    dreh('lack', '#e0761a', [[.0390, 0], [.0403, 0], [.0403, .0022], [.0390, .0022]], L([0, -.1385, 0]).multiply(RXm), 48); dreh('lack', '#10141c', [[.0395, 0], [.044, .012], [.046, .026], [.0445, .026], [.037, .002]], L([0, -.147, 0], [0, 0, 0]).multiply(RXm), 48);
    add('glas', new THREE.SphereGeometry(.0375, 40, 14, 0, 2 * PI, 0, 1.0), '#0b1f52', L([0, -.1425, 0], [0, 0, 0], [1, .42, 1]).multiply(RXm));
    kugel('glut', [5, .25, .12], .0032, [.034, -.050, .030], [1, 1, 1], 12); kugel('glut', [.3, 3.2, .8], .0022, [.034, -.050, .018], [1, 1, 1], 10);
    rohr('metall', '#59667a', [[0, -.030, .050], [0, -.030, .078], [0, .085, .078], [0, .085, .050]], .0045, 30, 10); rohr('gummi', '#0c0f15', [[.02, .108, -.01], [.03, .16, -.04], [.05, .20, -.10], [.08, .24, -p[2] / hb + .012], [.30, .50, -p[2] / hb + .007]], .0038, 50, 8);});
    if (beine) {const z = -p[2] / hb; zyl('metall', '#778497', .016, .016, .022, [0, .02, -.062]); zyl('gummi', '#12161f', .021, .024, .018, [0, .02, -.080]); for (let i = 0; i < 3; i++) {const w = i * 2.094 + .5, r = .10 + Math.abs(z) * .32; glied('metall', '#3d4a5e', [Math.cos(w) * .014, .02 + Math.sin(w) * .014, -.085], [Math.cos(w) * r * .6, .02 + Math.sin(w) * r * .6, z * .62 - .03], .0065, .0060); glied('metall', '#8b98aa', [Math.cos(w) * r * .6, .02 + Math.sin(w) * r * .6, z * .62 - .03], [Math.cos(w) * r, .02 + Math.sin(w) * r, z + .008], .0046, .0046); kugel('gummi', '#0b0d12', .0085, [Math.cos(w) * r, .02 + Math.sin(w) * r, z + .0085], [1, 1, .9], 14);}}});}

// ---------- Fluter: Feld aus runden Lampen auf einem Stativ, scheint nach −y ----------
export function fluter(x, y, rot, zc, nx = 4, nz = 3, k = 1) {mit(L([x, y, 0], [0, 0, rot]), () => {const b = nx * .27 + .1, h = nz * .27 + .1;
  mit(L([0, 0, zc], [.16, 0, 0]), () => {kiste('lack', '#1a2231', [b, .10, h], [0, .06, 0], .02); for (const s of [-1, 1]) {kiste('metall', '#5d6b80', [.03, .14, h + .04], [s * (b / 2 + .015), .05, 0], .006); kiste('metall', '#5d6b80', [b + .06, .14, .03], [0, .05, s * (h / 2 + .015)], .006);}
    for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) {const a = (i - (nx - 1) / 2) * .27, c = (j - (nz - 1) / 2) * .27; dreh('chrom', '#cfd8e4', [[.070, .002], [.112, .038], [.122, .046], [.122, .040]], L([a, .012, c]).multiply(RXm), 30); zyl('glut', LICHT.map(v => v * 2.1 * k), .092, .092, .004, [a, .004, c], [PI / 2, 0, 0], 28);}});
  zyl('metall', '#6c7a90', .022, .022, zc - .15, [0, .12, (zc - .15) / 2 + .1]); for (let i = 0; i < 3; i++) {const w = i * 2.094 + .5; glied('metall', '#4a586e', [0, .12, .50], [Math.cos(w) * .48, .12 + Math.sin(w) * .48, .02], .014, .014); kugel('gummi', '#0b0d12', .024, [Math.cos(w) * .48, .12 + Math.sin(w) * .48, .022], [1, 1, .85], 12);}});}

// ---------- Sicherheitsglas im Stahlrahmen; die Scheiben kommen in eine eigene Liste (durchsichtig) ----------
export function schutzwand(x, y, rot, b, h, scheiben) {mit(L([x, y, 0], [0, 0, rot]), () => {
  for (const s of [-1, 1]) {kiste('lack', BL, [.06, .06, h], [s * b / 2, 0, h / 2 + .06], .008); kiste('metall', '#4d5b71', [.10, .62, .05], [s * b / 2, 0, .03], .01); glied('metall', '#4d5b71', [s * b / 2, .28, .06], [s * b / 2, .02, h * .42], .013, .013); kiste('lack', GELB, [.066, .066, .16], [s * b / 2, 0, h * .55], .006);}
  for (const z of [.10, h + .06]) kiste('lack', BL, [b + .06, .06, .06], [0, 0, z], .008); for (const s of [-1, 1]) for (const z of [.35, h * .5, h - .25]) kiste('metall', '#aeb8c6', [.05, .075, .07], [s * (b / 2 - .035), 0, z], .006);
  scheiben.push(matrix().multiply(L([0, 0, h / 2 + .08], [0, 0, 0], [b - .07, .018, h - .10])));});}

// ---------- weitere Prüfstände mit Feuerwerk ----------
export function prueftisch(x, y, art) {mit(L([x, y, 0]), () => {const h = .72; kiste('metall', '#8894a6', [.92, .72, .035], [0, 0, h], .006); kiste('lack', BL, [.86, .66, .06], [0, 0, h - .05], .006); for (const a of [-1, 1]) for (const b of [-1, 1]) {kiste('lack', BL, [.06, .06, h - .06], [a * .39, b * .29, (h - .06) / 2], .006); zyl('gummi', '#0b0d12', .035, .035, .02, [a * .39, b * .29, .010]);} for (const b of [-1, 1]) kiste('lack', BL2, [.74, .04, .04], [0, b * .29, .20], .006);
  for (let i = 0; i < 12; i++) kiste('lack', i % 2 ? GELB : '#11151d', [.0765, .012, .055], [-.421 + i * .0765, -.342, h - .052], .001, [0, 0, 0], 1);
  mit(L([0, 0, h + .018]), () => {
    if (art === 0) {kiste('stoff', '#c3402a', [.34, .34, .20], [0, 0, .10], .006); kiste('stoff', '#f0ede4', [.20, .004, .11], [0, -.171, .10], .001); kiste('stoff', '#141b2c', [.342, .342, .030], [0, 0, .185], .004); for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) zyl('stoff', '#8d7a5c', .026, .026, .012, [(i - 2) * .063, (j - 2) * .063, .204], [0, 0, 0], 18);}
    if (art === 1) {dreh('stoff', '#2c57a8', [[0, 0], [.105, 0], [.100, .02], [.026, .30], [.018, .305], [0, .305]], L().multiply(RX), 40); dreh('stoff', '#f0ede4', [[.0905, .06], [.0675, .145]], L().multiply(RX), 40); zyl('gummi', '#14181f', .12, .12, .012, [0, 0, .006], [0, 0, 0], 40);}
    if (art === 2) {for (const [a, c] of [[-.12, '#d8791c'], [0, '#e9e5da'], [.12, '#d8791c']]) {zyl('stoff', c, .036, .036, .30, [a, 0, .15], [0, 0, 0], 32); zyl('stoff', '#141b2c', .0365, .0365, .05, [a, 0, .24], [0, 0, 0], 32); zyl('matt', '#0d1017', .030, .030, .004, [a, 0, .301], [0, 0, 0], 24);} kiste('metall', '#5d6b80', [.40, .10, .02], [0, 0, .012], .004);}});});}

// ---------- Halle ----------
export function halle() {
  const scheiben = [], Y0 = -14, Y1 = 34, YM = (Y0 + Y1) / 2, YL = Y1 - Y0;
  const g = gruppe(() => {
    for (const s of [-1, 1]) {
      kiste('matt', '#2a3a56', [.10, YL, 10.2], [s * 9, YM, 5.1], .01); for (let y = Y0 + .2; y < Y1; y += .42) kiste('matt', '#31445f', [.06, .20, 8.6], [s * 8.93, y, 5.8], .02, [0, 0, 0], 1);
      kiste('putz', '#55627a', [.30, YL, 1.5], [s * 8.85, YM, .75], .02); kiste('lack', GELB, [.012, YL, .10], [s * 8.695, YM, 1.36], .002);
      for (let y = -9; y <= 33; y += 6) {mit(L([s * 8.35, y, 0]), () => {for (const k of [-1, 1]) kiste('lack', BL, [.03, .34, 9.9], [k * .16, 0, 4.95], .004); kiste('lack', BL, [.30, .018, 9.9], [0, 0, 4.95], .003); kiste('metall', '#5d6b80', [.50, .50, .035], [0, 0, .018], .004); for (const a of [-1, 1]) for (const b of [-1, 1]) zyl('metall', '#aab4c2', .022, .022, .05, [a * .2, b * .2, .05], [0, 0, 0], 6);
        kiste('gummi', '#141a25', [.10, .06, 4.5], [-s * .20, -.05, 3.6], .01); kiste('glut', LICHT2.map(v => v * 1.5), [.045, .02, 4.3], [-s * .20, -.085, 3.6], .006);
        for (let i = 0; i < 6; i++) kiste('lack', i % 2 ? GELB : '#11151d', [.37, .36, .16], [0, 0, .12 + i * .16], .004, [0, 0, 0], 1);});}
      // Pfetten am Rand der Dachöffnung, Kabeltrasse
      kiste('lack', BL, [.18, YL, .34], [s * 5.4, YM, 9.9], .01); kiste('metall', '#4d5b71', [.40, YL, .06], [s * 7.9, YM, 7.2], .01); for (let i = 0; i < 5; i++) zyl('gummi', ['#0d1118', '#1d2738', '#0d1118', '#7a3d12', '#0d1118'][i], .022, .022, YL, [s * (7.76 + i * .06), YM, 7.26], [PI / 2, 0, 0], 8);
      kiste('matt', '#202d45', [3.7, YL, .14], [s * 7.2, YM, 10.2], .01);}
    // Fachwerkbinder quer
    const binder = (y, d = .13) => {for (const z of [8.75, 9.95]) for (const k of [-1, 1]) kiste('lack', BL, [16.6, .05, d], [0, y + k * .06, z], .005); const n = 12, b = 16.4 / n; for (let i = 0; i < n; i++) {const x0 = -8.2 + i * b, up = i % 2; glied('lack', BL, [x0, y, up ? 9.9 : 8.8], [x0 + b, y, up ? 8.8 : 9.9], .040, .040);} for (let i = 0; i <= n; i += 2) kiste('lack', BL2, [.24, .16, .20], [-8.2 + i * b, y, 8.82], .01);};
    for (const y of [-12, -8.6, 5.6, 14.4, 21, 27, 33]) binder(y);
    // Dach hinten und vorn geschlossen, Mitte offen (Schiebedach)
    kiste('matt', '#1d2940', [10.9, 20.6, .14], [0, 24.2, 10.25], .01); for (let y = 14.3; y < 34; y += .8) kiste('matt', '#25334d', [10.6, .20, .07], [0, y, 10.16], .02, [0, 0, 0], 1); kiste('matt', '#1d2940', [10.9, 4, .14], [0, -12.2, 10.25], .01);
    kiste('lack', GELB, [10.8, .10, .20], [0, 13.86, 10.12], .01); for (let i = 0; i < 14; i++) kiste('lack', '#11151d', [.38, .104, .204], [-5.0 + i * .77, 13.86, 10.12], .002, [0, .5, 0], 1);
    // Lichtbänder
    for (const x of [-3.5, 0, 3.5]) for (let y = 15; y < 33; y += 2.1) {kiste('metall', '#4a586e', [.26, 1.72, .10], [x, y + .85, 8.60], .01); kiste('glut', LICHT.map(v => v * .62), [.17, 1.62, .02], [x, y + .85, 8.545], .004); for (const k of [.3, 1.4]) zyl('metall', '#77859b', .008, .008, 1.2, [x, y + k, 9.25], [0, 0, 0], 6);}
    // Rückwand mit Messraster und Rolltor
    kiste('matt', '#263650', [18, .2, 10.2], [0, 34, 5.1], .01); for (let i = 0; i < 12; i++) kiste('lack', '#34496b', [7.6, .10, .46], [0, 33.86, .26 + i * .485], .03); for (const s of [-1, 1]) kiste('lack', '#5b6d8c', [.18, .16, 6.0], [s * 3.95, 33.82, 3.0], .01); kiste('lack', '#5b6d8c', [8.1, .16, .18], [0, 33.82, 6.05], .01); kiste('glut', LICHT2, [7.6, .05, .06], [0, 33.76, 6.30], .01);
    // Leitstand links oben mit warmem Licht, Laufsteg, Treppe
    kiste('putz', '#33435f', [1.7, 11, .22], [-8.0, 17, 3.7], .02); kiste('matt', '#22304a', [1.5, 10.6, 2.9], [-8.2, 17, 5.25], .02); for (let i = 0; i < 6; i++) {const y = 12.6 + i * 1.76; kiste('glut', [1.65, 1.02, .46], [.02, 1.56, 1.35], [-7.44, y, 5.15], .004); kiste('lack', DK, [.07, .08, 1.5], [-7.42, y + .86, 5.15], .006);} for (const z of [4.42, 5.88]) kiste('lack', DK, [.07, 10.6, .08], [-7.42, 17, z], .006); kiste('lack', DK, [.05, 10.6, .035], [-7.42, 17, 5.40], .004);
    for (const z of [4.35, 4.85]) zyl('lack', GELB, .022, .022, 11, [-7.18, 17, z], [PI / 2, 0, 0], 10); for (let y = 11.6; y < 22.7; y += 1.1) zyl('lack', GELB, .02, .02, 1.1, [-7.18, y, 4.32], [0, 0, 0], 10);
    // Schränke und Messrechner rechts
    for (let i = 0; i < 5; i++) {const y = 7.4 + i * 1.02; kiste('lack', '#2b3a55', [.7, .92, 2.05], [8.2, y, 1.05], .02); kiste('glas', '#0c1422', [.02, .78, 1.7], [7.84, y, 1.12], .004); for (let j = 0; j < 9; j++) for (let k = 0; k < 4; k++) if ((i * 7 + j * 3 + k * 5) % 4) kugel('glut', (i + j + k) % 5 ? [.25, 1.6, 2.6] : [2.6, 1.0, .15], .011, [7.825, y - .25 + k * .15, .5 + j * .17], [1, 1, 1], 6);}
    fluter(-2.95, 5.6, .46, 1.75); fluter(2.75, 6.6, -.40, 2.15, 4, 3, .8); fluter(-4.6, 11.5, .36, 2.4, 4, 3, .8); fluter(4.6, 14, -.30, 2.5, 4, 3, .7);
    prueftisch(-1.75, 4.0, 0); prueftisch(1.55, 4.7, 1); prueftisch(-1.6, 8.2, 2); prueftisch(1.9, 10.5, 0);
    schutzwand(-1.75, 2.9, .10, 1.5, 1.95, scheiben); schutzwand(1.62, 3.55, -.10, 1.6, 1.95, scheiben); schutzwand(-1.8, 7.1, .08, 1.6, 1.95, scheiben);
    schnellkamera([-.235, .62, .155], [0, 0, .11], 1); schnellkamera([.62, 1.65, .42], [0, 0, .12], 1.25); schnellkamera([-.95, 1.35, .52], [0, 0, .12], 1.25);
    // Messgeräte und Kisten an der Seite
    for (const [x, y, r] of [[-3.6, 3.4, .1], [3.9, 4.0, -.15], [4.1, 8.5, .1]]) mit(L([x, y, 0], [0, 0, r]), () => {kiste('lack', '#1b2434', [.9, .55, .50], [0, 0, .27], .03); for (const s of [-1, 1]) {kiste('metall', '#8894a6', [.03, .57, .52], [s * .43, 0, .27], .004); kiste('metall', '#aab4c2', [.10, .03, .08], [s * .2, -.28, .34], .01);} kiste('lack', '#1b2434', [.7, .5, .32], [.02, .01, .70], .03);});
  });
  const m = new THREE.MeshPhysicalMaterial({color: '#a9cfe2', transparent: true, opacity: .13, roughness: .05, metalness: 0, envMapIntensity: 1.6, depthWrite: false}), gl = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), m, scheiben.length); scheiben.forEach((q, i) => gl.setMatrixAt(i, q)); gl.renderOrder = 3; gl.frustumCulled = false; g.add(gl); g.glas = gl; return g;}

// ---------- Startplatte am Boden: Flansch, Führungsrohr für den Leitstab, Maßstab ----------
export function startplatte(stab) {return gruppe(() => {
  dreh('metall', '#8d99ab', [[0, 0], [.0440, 0], [.0452, .0012], [.0452, .0064], [.0440, .0076], [.0255, .0076], [.0245, .0086], [.0245, .0108], [.0232, .0120], [0, .0120]], L().multiply(RX), 90);
  for (let i = 0; i < 8; i++) {const w = i / 8 * 2 * PI + .2, x = Math.cos(w) * .0350, y = Math.sin(w) * .0350; zyl('chrom', '#b9c3d0', .0046, .0046, .0008, [x, y, .0080], [0, 0, 0], 20); zyl('chrom', '#9aa6b6', .0033, .0031, .0030, [x, y, .0098], [0, 0, w * 1.7], 6);}
  mit(L([stab, 0, 0]), () => {dreh('metall', '#74819a', [[.0062, .0118], [.0084, .0118], [.0084, .0140], [.0072, .0150], [.0072, .0300], [.0082, .0306], [.0082, .0336], [.0076, .0342], [.0062, .0342], [.0060, .0338], [.0060, .0118]], L().multiply(RX), 40); zyl('chrom', '#b9c3d0', .0021, .0021, .010, [.0110, 0, .0235], [0, PI / 2, 0], 14); zyl('lack', '#d9781c', .0042, .0042, .0060, [.0180, 0, .0235], [0, PI / 2, 0], 20);});
  // Maßstab rechts hinter der Rakete
  mit(L([.094, .060, 0]), () => {kiste('metall', '#7e8a9c', [.042, .042, .006], [0, 0, .003], .001); kiste('metall', '#9aa6b8', [.020, .012, .232], [0, 0, .121], .0012); for (const [x, y] of [[-.015, -.015], [.015, -.015], [-.015, .015], [.015, .015]]) zyl('chrom', '#b9c3d0', .0024, .0024, .003, [x, y, .0072], [0, 0, 0], 6);
    tafel(.0175, .220, (c, w, h) => {const e = w / 175; c.scale(e, e); c.fillStyle = '#e9b41a'; c.fillRect(0, 0, 175, 2200); c.fillStyle = '#12161e'; for (let i = 0; i < 22; i++) {const y = 2200 - i * 100; if (i % 2) c.fillRect(0, y - 100, 62, 100); c.fillRect(0, y - 4, 175, 8); for (let k = 1; k < 10; k++) c.fillRect(175 - (k === 5 ? 40 : 24), y - k * 10 - 1.5, 40, 3); if (i) {c.font = '800 62px "Inter Tight"'; c.textAlign = 'right'; c.fillText(i, 140, y - 14);}}}, L([0, -.0066, .122]), 9000);});
});}

// ---------- Bodenmarken: nah (1,2 m, x ±0,6, y −0,4 … 0,8) und fern (x ±6, y −2 … 34) ----------
export function marken() {
  const tx = c => {const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 16; return t;}, W = 'rgba(214,222,234,.92)', Y = 'rgba(232,170,18,.96)';
  const n = document.createElement('canvas'); n.width = n.height = 4096; const g = n.getContext('2d'), k = 4096 / 1.2; g.setTransform(k, 0, 0, -k, .6 * k, .8 * k); g.lineCap = 'butt';
  const text = (s, x, y, h, c, gew = 800, al = 'center') => {g.save(); g.translate(x, y); g.scale(1, -1); g.fillStyle = c; g.font = `${gew} ${h}px "Inter Tight"`; g.scale(.001, .001); g.font = `${gew} ${h * 1000}px "Inter Tight"`; g.textAlign = al; g.textBaseline = 'middle'; g.fillText(s, 0, 0); g.restore();};
  g.strokeStyle = W; for (const [r, b] of [[.10, .0032], [.20, .0022], [.30, .0022], [.40, .0022], [.50, .0022]]) {g.lineWidth = b; g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke();} for (let i = 0; i < 72; i++) {const w = i * PI / 36, l = i % 6 ? (i % 2 ? .006 : .010) : .018; g.lineWidth = .0015; g.beginPath(); g.moveTo(Math.cos(w) * .10, Math.sin(w) * .10); g.lineTo(Math.cos(w) * (.10 + l), Math.sin(w) * (.10 + l)); g.stroke();}
  g.fillStyle = Y; g.fillRect(-.013, .118, .026, .70); g.fillStyle = 'rgba(16,20,28,.95)'; for (let i = 0; i < 70; i++) {const y = .12 + i * .01, l = i % 10 === 8 ? .026 : i % 5 === 3 ? .014 : .008; g.fillRect(-.013, y - .0007, l, .0014);}
  g.fillStyle = W; for (const s of [-1, 1]) {g.fillRect(s > 0 ? .118 : -.60, -.0012, .482, .0024); for (let i = 12; i < 60; i++) g.fillRect(s * i * .01 - .0006, 0, .0012, i % 10 ? (i % 5 ? .006 : .010) : .016);} for (const r of [20, 30, 40, 50]) for (const s of [-1, 1]) text(String(r), s * r * .01 + s * .014, -.016, .017, W); for (const r of [20, 30, 40]) text(r + ' cm', .036, r * .01 + .011, .017, W, 800, 'left');
  const f = document.createElement('canvas'); f.width = 1440; f.height = 4320; const h = f.getContext('2d'), q = 120; h.setTransform(q, 0, 0, -q, 6 * q, 34 * q); h.fillStyle = Y; h.fillRect(-.013, .8, .026, 1.2); h.fillRect(-.03, 2, .06, 32); const T = (s, x, y, hh, c) => {h.save(); h.translate(x, y); h.scale(.01, -.01); h.fillStyle = c; h.font = `800 ${hh * 100}px "Inter Tight"`; h.textAlign = 'left'; h.textBaseline = 'alphabetic'; h.fillText(s, 0, 0); h.restore();};
  for (let y = 1; y < 34; y++) {h.fillStyle = W; h.fillRect(-1.0, y - .012, 2.0, .024); if (y % 5 === 0) h.fillRect(-2.6, y - .03, 5.2, .06); T(y + ' m', .10, y + .06, y < 6 ? .26 : .42, W); for (let i = 1; i < 10; i++) h.fillRect(-(i === 5 ? .12 : .07), y + i * .1 - .006, i === 5 ? .24 : .14, .012);}
  for (const s of [-1, 1]) for (let y = -2; y < 34; y += .3) {h.fillStyle = Y; h.beginPath(); h.moveTo(s * 2.75, y); h.lineTo(s * 2.95, y + .16); h.lineTo(s * 2.95, y + .31); h.lineTo(s * 2.75, y + .15); h.fill();} h.strokeStyle = W; h.lineWidth = .03; for (const [x, y, b, t] of [[-1.75, 4.0, 1.3, 1.1], [1.55, 4.7, 1.3, 1.1], [-1.6, 8.2, 1.3, 1.1], [1.9, 10.5, 1.3, 1.1]]) h.strokeRect(x - b / 2, y - t / 2, b, t);
  return {nah: tx(n), fern: tx(f)};}
