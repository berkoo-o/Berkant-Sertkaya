// Schlüsselbilder Deutschlandkarte (Autobahn, 12.12.2026): dieselbe Modellwelt wie s10.js, aber ganz Deutschland über den ganzen Bildschirm.
// Deutschland ist eine farbige Platte (Felder, Wälder, Flüsse, Städte) auf neutralem Grund, die Autobahnen liegen als Bänder darauf, Schilder schweben als Sprites darüber.
// stiltest.html?s=12&kf=3 ganzes Netz, 4 ungerade (Nord–Süd), 5 gerade (West–Ost), 6 einstellig, 7 zweistellig mit 9 (Bayern), 8 A7 Flensburg–Füssen; clean=1 ohne Texte.
import {THREE, setup, canvasTex, overlay, setTexts, fontsReady, T, V3, PI, R, RED, fitCam, shieldDraw, loadGermany, ll, smoothLine, ribbon, inPoly, ROUTES, RIVERS, CITIES} from './common.js';
import {ROUTES2, RIVERS2, LAKES, heightLL} from './map.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {HorizontalTiltShiftShader} from 'three/addons/shaders/HorizontalTiltShiftShader.js';
import {VerticalTiltShiftShader} from 'three/addons/shaders/VerticalTiltShiftShader.js';
await fontsReady();
const Q = new URLSearchParams(location.search), KF = +(Q.get('kf') || 3), CLEAN = Q.get('clean') === '1';
const {renderer, scene, cam, key} = setup({exposure: 1.0, sky: 0xeef4ff, ground: 0x9c8f7c, hemi: 0.6, key: 3.2, keyCol: 0xfff0d8, shadowR: 3, env: 0.3});
key.position.set(-4.5, 7.5, 3.5); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, near: 0.5, far: 30});
scene.background = new THREE.Color(0xe7e1d6);
const mat = (c, r = 0.85, m = 0, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m, ...o});
const geo = await loadGermany(), OUT = geo.outline;   // schon in Kartenkoordinaten x, z
let X0 = 1e9, X1 = -1e9, Z0 = 1e9, Z1 = -1e9; for (const [x, z] of OUT) {X0 = Math.min(X0, x); X1 = Math.max(X1, x); Z0 = Math.min(Z0, z); Z1 = Math.max(Z1, z);}

// ---------- Grund: neutrales Land rundherum (die Nachbarländer, nur angedeutet) ----------
const GW = 12, GD = 14;
const groundT = canvasTex(2048, 2048, (g, w, h) => {g.fillStyle = '#e4ded3'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 1600; i++) {const x = R() * w, y = R() * h, s = 30 + R() * 70; g.fillStyle = ['rgba(210,202,188,.35)', 'rgba(236,231,222,.4)', 'rgba(200,205,190,.25)'][i % 3]; g.save(); g.translate(x, y); g.rotate(R() * PI); g.fillRect(-s / 2, -s / 3, s, s * 0.66); g.restore();}
  for (let i = 0; i < 9000; i++) {g.fillStyle = `rgba(0,0,0,${R() * 0.035})`; g.fillRect(R() * w, R() * h, 2, 2);}}, {rep: [3, 3.5]});
const ground = new THREE.Mesh(new THREE.PlaneGeometry(GW, GD).rotateX(-PI / 2), new THREE.MeshStandardMaterial({map: groundT, roughness: 0.95})); ground.receiveShadow = true; scene.add(ground);

// ---------- Deutschland als farbige Platte ----------
const TH = 0.035, PXU = 560, M = 0.05, CWp = Math.round((X1 - X0 + 2 * M) * PXU), CHp = Math.round((Z1 - Z0 + 2 * M) * PXU);
const px = x => (x - X0 + M) * PXU, pz = z => (z - Z0 + M) * PXU;
const topT = canvasTex(CWp, CHp, (g, w, h) => {
  g.save(); g.beginPath(); OUT.forEach(([x, z], i) => i ? g.lineTo(px(x), pz(z)) : g.moveTo(px(x), pz(z))); g.closePath(); g.clip();
  g.fillStyle = '#a9d07f'; g.fillRect(0, 0, w, h);
  // Felder als feiner Flickenteppich
  const F = ['#a4cf7f', '#93c46f', '#e9cf5a', '#e6c88a', '#edd5a0', '#c2a07a', '#b4d873', '#86b866', '#dcbf6a', '#bcd98c'], S = 34;
  for (let y = -S; y < h + S; y += S) for (let x = -S; x < w + S; x += S) {const jx = (R() - 0.5) * 10, jy = (R() - 0.5) * 10; g.fillStyle = F[Math.floor(R() * F.length)];
    g.beginPath(); g.moveTo(x + jx, y + jy); g.lineTo(x + S + (R() - 0.5) * 10, y + (R() - 0.5) * 10); g.lineTo(x + S + (R() - 0.5) * 10, y + S + (R() - 0.5) * 10); g.lineTo(x + (R() - 0.5) * 10, y + S + (R() - 0.5) * 10); g.closePath(); g.fill();}
  g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2; for (let y = 0; y < h; y += S) {g.beginPath(); g.moveTo(0, y + (R() - 0.5) * 6); g.lineTo(w, y + (R() - 0.5) * 6); g.stroke();}
  // Wälder: dichter in den Mittelgebirgen und Alpen (Höhenrelief aus map.js)
  for (let i = 0; i < 26000; i++) {const x = X0 + R() * (X1 - X0), z = Z0 + R() * (Z1 - Z0), lo = x / 0.4014 + 10.45, la = -z / 0.64 + 51.15, hh = heightLL(lo, la);
    if (R() > 0.12 + hh * 1.3) continue; g.fillStyle = ['#5f9a45', '#4f8a3c', '#6aa64e', '#3f7a38'][i % 4]; g.beginPath(); g.arc(px(x), pz(z), 3 + R() * 5, 0, PI * 2); g.fill();}
  // Alpen: helle Felsen und Schnee am Südrand
  for (let i = 0; i < 2500; i++) {const lo = 9.8 + R() * 3.3, la = 47.27 + R() * 0.28, [x, z] = ll(lo, la); g.fillStyle = R() < 0.4 ? 'rgba(255,255,255,.85)' : 'rgba(170,165,160,.6)'; g.beginPath(); g.arc(px(x), pz(z), 2 + R() * 4, 0, PI * 2); g.fill();}
  // Flüsse und Seen
  g.strokeStyle = '#6fb0d8'; g.lineCap = 'round'; g.lineJoin = 'round';
  for (const [n, r] of Object.entries({...RIVERS, ...RIVERS2})) {g.lineWidth = n === 'rhein' || n === 'elbe' || n === 'donau' ? 9 : 6; g.beginPath(); smoothLine(r, 1, 120).forEach(([x, z], i) => i ? g.lineTo(px(x), pz(z)) : g.moveTo(px(x), pz(z))); g.stroke();}
  g.fillStyle = '#6fb0d8'; for (const [lo, la, a, b, rot] of LAKES) {const [x, z] = ll(lo, la); g.beginPath(); g.ellipse(px(x), pz(z), a * 0.4014 * PXU, b * 0.64 * PXU, rot, 0, PI * 2); g.fill();}
  // Städte als helle Flächen mit kleinen Dächern
  for (const [c, [lo, la]] of Object.entries(CITIES)) {const [x, z] = ll(lo, la), r = ['Berlin', 'Hamburg', 'München', 'Köln'].includes(c) ? 30 : 18; g.fillStyle = '#e7e3dc'; g.beginPath(); g.arc(px(x), pz(z), r, 0, PI * 2); g.fill();
    for (let i = 0; i < r * 1.4; i++) {const a = R() * PI * 2, d = Math.sqrt(R()) * r * 0.9; g.fillStyle = R() < 0.5 ? '#9aa1aa' : '#c9ccd1'; g.fillRect(px(x) + Math.cos(a) * d - 2, pz(z) + Math.sin(a) * d - 2, 5, 4);}}
  g.restore();
  // Rand wie geschnittener Karton
  g.strokeStyle = 'rgba(255,255,255,.9)'; g.lineWidth = 5; g.beginPath(); OUT.forEach(([x, z], i) => i ? g.lineTo(px(x), pz(z)) : g.moveTo(px(x), pz(z))); g.closePath(); g.stroke();});
{const s = new THREE.Shape(OUT.map(([x, z]) => new THREE.Vector2(x, -z))); const gg = new THREE.ExtrudeGeometry(s, {depth: TH, bevelEnabled: true, bevelThickness: 0.006, bevelSize: 0.006, bevelSegments: 2, curveSegments: 1}); gg.rotateX(-PI / 2);
  const p = gg.attributes.position, uv = gg.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, (p.getX(i) - X0 + M) / (X1 - X0 + 2 * M), 1 - (p.getZ(i) - Z0 + M) / (Z1 - Z0 + 2 * M));
  const m = new THREE.Mesh(gg, [new THREE.MeshStandardMaterial({map: topT, roughness: 0.92}), mat(0xf4f1ea, 0.9)]); m.castShadow = m.receiveShadow = true; scene.add(m);}

// ---------- Autobahnen: je nach Schlüsselbild hervorgehoben ----------
const ALL = {...ROUTES2, ...ROUTES}, BLUE = 0x1f5bb4;
const single = n => +n < 10, odd = n => +n % 2 === 1;
const focus = {3: n => true, 4: n => single(n) && odd(n), 5: n => single(n) && !odd(n), 6: single, 7: n => +n >= 90 && +n < 100, 8: n => +n === 7}[KF] || (() => true);
const dim = KF !== 3;
const greyM = mat(0x6f747b, 0.7), dimM = mat(0xb9bcc0, 0.8), blueM = mat(BLUE, 0.5), redM = mat(RED, 0.5, 0, {emissive: RED, emissiveIntensity: 0.04}), edgeM = mat(0xffffff, 0.7);
const Y = TH + 0.011;
for (const [n, r] of Object.entries(ALL)) {const pts = smoothLine(r, 1, 260), is7 = +n === 7, f = focus(n);
  const w = is7 ? 0.05 : f && dim ? 0.042 : single(n) ? 0.03 : 0.022, m = is7 ? redM : !dim ? greyM : f ? blueM : dimM;
  if (KF === 8 && !is7) {const o = new THREE.Mesh(ribbon(pts, 0.018, Y), dimM); o.receiveShadow = true; scene.add(o); continue;}
  const e = new THREE.Mesh(ribbon(pts, w + 0.012, Y - 0.001), edgeM); e.receiveShadow = true; scene.add(e);
  const o = new THREE.Mesh(ribbon(pts, w, Y + (is7 ? 0.003 : f ? 0.002 : 0)), m); o.castShadow = false; o.receiveShadow = true; scene.add(o);}

// ---------- Schilder (Sprites, immer lesbar) und Ortsmarken ----------
const sprite = (draw, w, h, sw) => {const t = canvasTex(w, h, draw); const s = new THREE.Sprite(new THREE.SpriteMaterial({map: t, depthTest: false})); s.scale.set(sw, sw * h / w, 1); s.renderOrder = 10; scene.add(s); return s;};
const shield = (n, x, z, sw = 0.2, red = false) => {const s = sprite((g, w, h) => {g.shadowColor = 'rgba(0,0,0,.25)'; g.shadowBlur = 10; g.shadowOffsetY = 4; shieldDraw(n, '#1f5bb4', red)(g, w - 12, h - 14);}, 172, 114, sw); s.position.set(x, Y + 0.09, z); return s;};
const SH = {1: [8.3, 52.6], 2: [8.9, 52.15], 3: [8.0, 50.45], 4: [10.6, 50.95], 5: [8.55, 49.6], 6: [9.6, 49.2], 7: [9.85, 52.9], 8: [9.6, 48.6], 9: [11.75, 50.6]};
const SH2 = {92: [12.3, 48.6], 93: [12.15, 49.6], 94: [12.6, 48.22], 95: [11.25, 47.68], 96: [10.6, 48.05], 99: [11.72, 48.31]};
if (KF === 3) for (const n of [1, 2, 3, 4, 5, 6, 7, 8, 9]) {const [x, z] = ll(...SH[n]); shield(n, x, z, 0.17, n === 7);}
if (KF === 4 || KF === 5 || KF === 6) for (const n of [1, 2, 3, 4, 5, 6, 7, 8, 9]) if (focus(String(n)) || n === 7) {const [x, z] = ll(...SH[n]); shield(n, x, z, 0.24, n === 7);}
if (KF === 7) {for (const [n, p] of Object.entries(SH2)) {const [x, z] = ll(...p); shield(n, x, z, 0.12);} const [x, z] = ll(10.05, 49.2); shield(7, x, z, 0.1, true);
  for (const [c, lo, la] of [['München', 11.58, 48.14], ['Nürnberg', 11.08, 49.45], ['Regensburg', 12.1, 49.01]]) {const [cx, cz] = ll(lo, la), l = sprite((g, w, h) => {g.fillStyle = 'rgba(255,255,255,.92)'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 16); g.fill(); T(g, c, w / 2, h / 2 + 2, '700 46px "Inter Tight"', '#17171c');}, 360, 84, 0.36); l.position.set(cx, Y + 0.06, cz + 0.1);}}
if (KF === 8) {const [x, z] = ll(...SH[7]); shield(7, x, z, 0.26, true);
  for (const [name, lo, la, right] of [['Flensburg', 9.43, 54.78, true], ['Füssen', 10.7, 47.57, true]]) {const [x, z] = ll(lo, la);
    const pin = new THREE.Group(); pin.position.set(x, Y, z); scene.add(pin); const pm = mat(RED, 0.4);
    const stick = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.3, 8), mat(0xd9dde2, 0.3, 0.6)); stick.position.y = 0.15; stick.castShadow = true; pin.add(stick);
    const head = new THREE.Mesh(new THREE.SphereGeometry(0.075, 24, 16), pm); head.position.y = 0.3; head.castShadow = true; pin.add(head);
    const lab = sprite((g, w, h) => {g.fillStyle = 'rgba(255,255,255,.94)'; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 18); g.fill(); T(g, name, w / 2, h / 2 + 2, '700 54px "Inter Tight"', '#17171c');}, 360, 96, 1.05);
    lab.position.set(x + 0.66, Y + 0.3, z);}}

// ---------- Kamera: Deutschland füllt das Bild (oben und unten bleibt Grund sichtbar, kein Hintergrund) ----------
cam.fov = 26; cam.updateProjectionMatrix();
// Bayern-Ausschnitt für die zweistelligen Nummern (Detailansicht), sonst ganz Deutschland zwischen Überschrift und Untertitel
if (KF === 7) fitCam(cam, [[9.3, 50.55], [13.85, 50.55], [9.3, 47.35], [13.85, 47.35]].map(([lo, la]) => {const [x, z] = ll(lo, la); return V3(x, 0, z);}), 4, 64, {x0: -10, x1: 1090, y0: 440, y1: 1440});
else fitCam(cam, [V3(X0, 0, Z0), V3(X1, 0, Z0), V3(X0, 0, Z1), V3(X1, 0, Z1)], 4, 70, KF === 8 ? {x0: 40, x1: 1040, y0: 470, y1: 1430} : {x0: 0, x1: 1080, y0: 390, y1: 1560});
await overlay('light', '231,225,214');
document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(231,225,214,.8) 0,rgba(231,225,214,.6) 250px,rgba(231,225,214,.18) 420px,transparent 520px),linear-gradient(to top,rgba(231,225,214,.85) 0,rgba(231,225,214,.62) 250px,rgba(231,225,214,.2) 410px,transparent 510px)';
const TX = {3: {num: '13.000 km', small: 'Autobahn hat Deutschland, und jede Strecke hat eine Nummer', sub: 'Das ganze Netz, vereinfacht auf einer Karte'},
  4: {title: 'Ungerade Nummern:<br>von Nord nach Süd', sub: 'A1, A3, A5, A7 und A9 verlaufen von Nord nach Süd'},
  5: {title: 'Gerade Nummern:<br>von West nach Ost', sub: 'A2, A4, A6 und A8 verlaufen von West nach Ost'},
  6: {num: '1 bis 9', small: 'Einstellige Nummern sind die großen Fernstrecken quer durchs Land', sub: 'Sie verbinden die wichtigsten Städte'},
  7: {num: 'A92 bis A99', small: 'Bei zweistelligen Nummern verrät die erste Ziffer die Region, die 9 steht für Bayern', sub: 'A92, A93, A94, A95, A96 und A99 liegen alle in Bayern'},
  8: {num: '962 km', small: 'Die A7 ist die längste Autobahn Deutschlands', sub: 'Von Flensburg an der dänischen Grenze bis Füssen im Allgäu'}}[KF];
if (CLEAN) {document.getElementById('ov').style.display = 'none'; document.getElementById('shade').style.display = 'none';} else if (TX) setTexts(TX);
const comp = new EffectComposer(renderer); comp.setPixelRatio(1); comp.setSize(1080, 1920); comp.addPass(new RenderPass(scene, cam));
const hp = new ShaderPass(HorizontalTiltShiftShader), vp = new ShaderPass(VerticalTiltShiftShader); hp.uniforms.h.value = 0.8 / 1080; vp.uniforms.v.value = 0.8 / 1920; hp.uniforms.r.value = vp.uniforms.r.value = 0.5;
comp.addPass(hp); comp.addPass(vp); comp.addPass(new OutputPass());
window.TOTAL = 30; window.renderFrame = () => comp.render(); comp.render(); window.ready = true;
