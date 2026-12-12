// „Ordnungsruf im Bundestag“: Reichstag als Architekturmodell (Variante 2 „Sand und Navy“, Hintergrund wie Stiltest 1), erzählt zu Toms Stimme (Take 2).
// Rechts neben dem Reichstag steht ein zweiter Sockel mit der Statistik: Säulen aus Protokollblättern (2017–21, 2021–25, Rekord 1949–53) und der Wehner-Stapel.
// Rot nur für die Nadel am Platz des Abgeordneten mit dem Ordnungsgeld (roter Faden) und den roten Punkt im Outro. Kein Logo unten links.
// v = alte Stimm-Zeit (vor dem neuen Einstieg), von außen kommt die neue Zeit (voice/words.json) und wird mit R umgerechnet. ?t=… zeigt ein Standbild, window.renderFrame(f) und window.TOTAL für den Render (f in 30-fps-Bildern).
import {THREE, setup, canvasTex, T, V3, PI, rbox, boxPts, fitCam} from './common.js';
import {buildReichstag, PARTIES} from './rt_model.js';

const Q = new URLSearchParams(location.search), FPSQ = +(Q.get('fps') || 30), VO = 0.15, W = 1080, H = 1920;
await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), seg = (t, a, b) => clamp((t - a) / (b - a)), lerp = (a, b, u) => a + (b - a) * u;
const sm = u => u * u * (3 - 2 * u), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, eo = u => 1 - Math.pow(1 - u, 3);
// Neuer Einstieg (11.12.2026): „Ordnungsruf im Bundestag.“ vorneweg (ruhig neu gesprochen, Take 2 „calm“), danach ab „Wer im Bundestag …“ die alte Aufnahme 1,72 s später.
// Alle Zeiten unten stehen in der alten Stimm-Zeit; R rechnet neue Zeit in alte um (im Einstieg 2,32 s Versatz, danach weich auf 1,72 s).
const HOOK_D0 = 2.32, HOOK_D1 = 1.72, R = vn => vn - lerp(HOOK_D0, HOOK_D1, sm(seg(vn, 7.55, 9.3)));
// Ganze Stimme neu in einem Stück (Take 1, 11.12.2026): voice/remap.json bildet die Zeit der neuen Stimme t auf die der vorigen ab (C, weich geglättet
// über alle Wortanfänge), R2 = R(C(t)) ergibt daraus die alte Stimm-Zeit. Werte, die oben mit R(…) in der vorigen Zeit stehen, bleiben gültig.
const RM = await (await fetch('./voice/remap.json')).json(), RMD = RM.d, RMS = RM.step;
const C = t => {const x = Math.min(Math.max(t / RMS, 0), RMD.length - 1), i = Math.min(Math.floor(x), RMD.length - 2), u = x - i; return t + RMD[i] + (RMD[i + 1] - RMD[i]) * u;};
const CINV = c => {let lo = c - 5, hi = c + 5; for (let k = 0; k < 60; k++) {const m = (lo + hi) / 2; if (C(m) < c) lo = m; else hi = m;} return (lo + hi) / 2;};
const R2 = t => R(C(t));
const WORDS = (await (await fetch('./voice/words.json')).json()).words.map(w => ({...w, start: R2(w.start), end: R2(w.end)}));
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.7, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const bounce = u => {if (u >= 1) return 1; const n = 7.5625, d = 2.75; if (u < 1 / d) return n * u * u; if (u < 2 / d) return n * (u -= 1.5 / d) * u + 0.75; return n * (u -= 2.625 / d) * u + 0.9375;};
const OUT0 = 92.55, END_V = 95.55;

// ------------------------------------------------------------------ Szene und Licht (wie modell.html, Hintergrund wie Stiltest 1)
const {renderer, scene, cam, key} = setup({exposure: 0.92, env: 0.45, key: 3.6, hemi: 0.42, sky: 0xe4ecff, ground: 0x51607e, keyCol: 0xfff0dc, shadowR: 3});
// ?ss=2: intern doppelt so fein rendern, der Browser verkleinert beim Abfotografieren (weniger Flimmern an winzigen Figuren und Kanten)
if (Q.get('ss')) {renderer.setPixelRatio(+Q.get('ss')); renderer.setSize(W, H, true);}
key.target.position.set(1.55, 0, 0.45); key.position.copy(key.target.position).add(V3(-5.5, 8.5, 6.5));
Object.assign(key.shadow.camera, {left: -5.8, right: 5.8, top: 5.8, bottom: -5.8, far: 32}); key.shadow.camera.updateProjectionMatrix();
cam.far = 60; cam.updateProjectionMatrix();
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createRadialGradient(w / 2, h * 0.52, 60, w / 2, h * 0.52, h * 0.72);
  gr.addColorStop(0, '#f3f0ea'); gr.addColorStop(0.5, '#ddd7cc'); gr.addColorStop(1, '#a89f92'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.background.colorSpace = THREE.SRGBColorSpace;
{const sh = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.ShadowMaterial({opacity: 0.2})); sh.rotation.x = -PI / 2; sh.position.y = -0.16; sh.receiveShadow = true; scene.add(sh);}
const M = buildReichstag(scene), B = M.bounds, HF = M.HF, EZ0 = M.EZ0, CZ = M.CZ;
const mat = (c, r = 0.75, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (p, g, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
const pop = (o, k) => {o.scale.setScalar(Math.max(k, 0.0001)); o.visible = k > 0.001;};
const billboard = o => o.quaternion.copy(cam.quaternion);

// ------------------------------------------------------------------ Hook: Zwischenruf-Blasen neben dem markierten Platz
const bubbleTex = s => canvasTex(320, 240, (g, w, h) => {g.fillStyle = '#ffffff'; g.strokeStyle = 'rgba(30,30,40,0.18)'; g.lineWidth = 6;
  g.beginPath(); g.roundRect(14, 14, w - 28, h - 70, 48); g.moveTo(80, h - 58); g.lineTo(70, h - 14); g.lineTo(128, h - 58); g.fill(); g.stroke();
  g.fillStyle = '#ffffff'; g.fillRect(84, h - 64, 40, 12); T(g, s, w / 2, (h - 56) / 2 + 8, '800 104px "Inter Tight"', '#1b1b22');});
const seatAt = (name, f) => {const L = M.seats.filter(q => q.name === name), q = L[Math.floor(L.length * f)]; return V3(Math.sin(q.a) * q.rad, q.y, CZ + Math.cos(q.a) * q.rad * 0.74);};
// Zwischenrufe aus mehreren Fraktionen bei „Wer im Bundestag beleidigt oder die Sitzung stört“
const BUBS = [['!', -0.13, 0.3, 0.02, R(6.72), 7.5, M.hotSeat], ['!?', 0.12, 0.25, 0.1, R(7.02), 7.5, M.hotSeat],
  ['!', 0, 0.3, 0, 8.35, 10.3, seatAt('AfD', 0.55)], ['!', 0, 0.3, 0, 8.85, 10.3, seatAt('CDU/CSU', 0.3)], ['!?', 0, 0.3, 0, 9.35, 10.3, seatAt('Grüne', 0.6)]];
const BUB = BUBS.map(([s, dx, dy, dz, t, t1, p0]) => {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.15), new THREE.MeshBasicMaterial({map: bubbleTex(s), transparent: true, depthWrite: false, toneMapped: false}));
  m.position.copy(p0).add(V3(dx, dy, dz)); m.renderOrder = 5; scene.add(m); return {m, t, t1};});

// ------------------------------------------------------------------ Präsidium: Zähler über dem Rednerpult, Mikrofon, Protokollblatt
const discTex = s => canvasTex(160, 160, (g, w, h) => {g.fillStyle = '#2d3240'; g.beginPath(); g.arc(w / 2, h / 2, w * 0.46, 0, PI * 2); g.fill(); T(g, s, w / 2, h / 2 + 4, '800 92px "Inter Tight"', '#ffffff');});
const CNT = [1, 2, 3].map((n, i) => {const m = new THREE.Mesh(new THREE.CircleGeometry(0.042, 40), new THREE.MeshBasicMaterial({map: discTex(String(n)), transparent: true, toneMapped: false}));
  m.position.set(M.lectern.x - 0.11 + i * 0.11, HF + 0.36, M.lectern.z); scene.add(m); return m;});
const RINGS = [12.0, 17.95, 18.5, 19.05], CNT_T = [17.95, 18.5, 19.05];
const MIC = new THREE.Group(); MIC.position.set(M.lectern.x, HF + 0.12, M.lectern.z + 0.035); scene.add(MIC);
add(MIC, new THREE.CylinderGeometry(0.0018, 0.0018, 0.05, 6), mat(0x2b2f38, 0.4, {metalness: 0.5}), 0, 0.025, 0).rotation.x = 0.25;
const MICL = add(MIC, new THREE.SphereGeometry(0.0075, 14, 10), mat(0x2b2f38, 0.4, {emissive: 0x36d07a, emissiveIntensity: 1.2}), 0, 0.05, 0.006);
const protoTex = canvasTex(900, 600, (g, w, h) => {g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
  T(g, 'Plenarprotokoll', 56, 74, '700 52px "Inter Tight"', '#2a2d38', 'left'); g.fillStyle = '#c9c4b8'; g.fillRect(56, 116, w - 112, 4);
  g.fillStyle = '#d9d5cb'; g.fillRect(56, 160, (w - 112) * 0.86, 18); g.fillRect(56, 200, (w - 112) * 0.64, 18);
  T(g, '(Zuruf)', 56, 266, 'italic 500 46px Poppins', '#555a66', 'left');
  g.fillStyle = 'rgba(255,208,90,0.6)'; g.fillRect(44, 318, w - 88, 150);
  T(g, 'Ich erteile Ihnen', 60, 366, '600 50px Poppins', '#1b1b22', 'left'); T(g, 'einen Ordnungsruf.', 60, 430, '600 50px Poppins', '#1b1b22', 'left');
  g.fillStyle = '#d9d5cb'; g.fillRect(56, 520, (w - 112) * 0.78, 18);});
const CARD = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.333, 0.004), [mat(0xf2efe6), mat(0xf2efe6), mat(0xf2efe6), mat(0xf2efe6), mat(0xffffff, 0.8, {map: protoTex}), mat(0xf2efe6)]);
CARD.castShadow = true; scene.add(CARD); const CARD_P = V3(0, HF + 0.33, EZ0 + 0.72), CARD_T0 = 13.45, CARD_T1 = 16.7;

// ------------------------------------------------------------------ Geld: Scheinbündel in der Mitte des Saals (8 × 500 €)
const billTex = canvasTex(256, 128, (g, w, h) => {g.fillStyle = '#86bf92'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(40,96,62,0.22)'; for (let x = 0; x < w; x += 10) g.fillRect(x, 0, 3, h);
  T(g, '100', 52, h / 2 + 4, '800 46px "Inter Tight"', 'rgba(30,80,50,0.75)'); T(g, '€', w - 46, h / 2 + 4, '800 50px "Inter Tight"', 'rgba(30,80,50,0.75)');
  g.fillStyle = '#f5f2ea'; g.fillRect(w * 0.44, 0, w * 0.12, h);});
const BILLS = [], BILL_P = V3(0, HF, CZ + 0.25), BILL_T = [28.45, 28.56, 28.67, 28.78, 30.62, 30.73, 30.84, 30.95];
for (let k = 0; k < 8; k++) {const b = add(scene, rbox(0.2, 0.03, 0.1, 0.006), [mat(0xffffff, 0.8, {map: billTex}), mat(0xffffff, 0.8, {map: billTex}), mat(0xa9d3b2), mat(0xa9d3b2), mat(0xffffff, 0.8, {map: billTex}), mat(0xffffff, 0.8, {map: billTex})]);
  b.userData.rest = V3(BILL_P.x + ((k % 2) * 0.22 - 0.11), HF + 0.015 + Math.floor(k / 2) * 0.031, BILL_P.z); b.rotation.y = (k * 0.37 % 0.1) - 0.05; BILLS.push(b);}

// drei Ordnungsrufe in drei Sitzungswochen: Zähler 1–2–3 über der Stelle, an der gleich das Geld landet
const CNT2 = [1, 2, 3].map((n, i) => {const m = new THREE.Mesh(new THREE.CircleGeometry(0.05, 40), new THREE.MeshBasicMaterial({map: discTex(String(n)), transparent: true, toneMapped: false}));
  m.position.set(BILL_P.x - 0.13 + i * 0.13, HF + 0.3, BILL_P.z); scene.add(m); return m;});
const CNT2_T = [26.12, 26.45, 26.78];

// ------------------------------------------------------------------ Statistik-Sockel rechts neben dem Reichstag
const SX0 = 3.45, SX1 = 6.15, SZ0 = -0.75, SZ1 = 1.75, navy = mat(0x1b2a4b, 0.45, {envMapIntensity: 1.1});
add(scene, rbox(SX1 - SX0, 0.16, SZ1 - SZ0, 0.025), navy, (SX0 + SX1) / 2, -0.08, (SZ0 + SZ1) / 2);
add(scene, new THREE.BoxGeometry(SX1 - SX0 - 0.06, 0.012, SZ1 - SZ0 - 0.06), mat(0xe3d7c6, 0.6), (SX0 + SX1) / 2, 0.006, (SZ0 + SZ1) / 2);
for (const [x, z] of [[3.66, -0.42], [4.25, -0.5], [4.9, -0.42], [5.54, -0.5]]) {const i = Math.round(x * 3) % 3; add(scene, new THREE.CylinderGeometry(0.012, 0.016, 0.18, 8), mat(0x7a5a3f), x, 0.1, z);
  const c = add(scene, new THREE.IcosahedronGeometry(0.1, 2), mat(new THREE.Color().setHSL(0.27 + i * 0.02, 0.5, 0.52), 0.9), x, 0.27, z); c.scale.y = 1.15;}
const sideTex = (paper, line) => {const t = canvasTex(64, 64, (g, w, h) => {g.fillStyle = paper; g.fillRect(0, 0, w, h); g.fillStyle = line; g.fillRect(0, h - 7, w, 4); g.fillRect(0, h / 2 - 3, w, 2); g.fillRect(0, h / 4 - 2, w, 1); g.fillRect(0, 3 * h / 4 - 2, w, 1);}); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;};
const topTex = (paper, ink) => canvasTex(320, 240, (g, w, h) => {g.fillStyle = paper; g.fillRect(0, 0, w, h); g.fillStyle = ink;
  for (let i = 0; i < 8; i++) g.fillRect(26, 34 + i * 24, (w - 52) * (0.55 + ((i * 29) % 40) / 100), 8);
  g.strokeStyle = 'rgba(40,44,58,0.55)'; g.lineWidth = 5; g.beginPath(); g.ellipse(w - 86, h - 58, 58, 30, -0.15, 0, PI * 2); g.stroke(); T(g, 'Ordnungsruf', w - 86, h - 56, '700 20px Poppins', 'rgba(40,44,58,0.7)');});
const plaqueTex = (a, b) => canvasTex(880, 240, (g, w, h) => {g.fillStyle = '#f7f4ee'; g.fillRect(0, 0, w, h); T(g, a, w / 2, 88, '700 76px "Inter Tight"', '#1b1b22'); if (b) T(g, b, w / 2, 178, '500 50px Poppins', '#4a4d58');});
// Wehner-Stapel in SPD-Farbe; die 135er-Säule zeigt unten in AfD-Blau den Anteil zur Halbzeit (39 von 63)
const COLS = [[3.95, 48, '2017–2021', '19. Wahlperiode', '#f6f3ec', false, 0], [4.55, 135, '2021–2025', '20. Wahlperiode', '#f6f3ec', false, 39 / 63],
  [5.25, 156, '1949–1953', 'erster Bundestag', '#efe2c2', true, 0], [5.82, 58, 'Herbert Wehner', 'SPD', '#ee6f5a', false, 0]].map(([x, n, a, b, paper, old, fr]) => {
  const spd = paper === '#ee6f5a', st = sideTex(paper, old ? 'rgba(150,120,70,0.5)' : spd ? 'rgba(255,255,255,0.4)' : 'rgba(110,112,126,0.42)'), g = new THREE.BoxGeometry(0.32, 1 - fr, 0.24); g.translate(0, (1 + fr) / 2, 0);
  const sideM = mat(0xffffff, 0.85, {map: st}), col = new THREE.Mesh(g, [sideM, sideM, mat(0xffffff, 0.8, {map: topTex(paper, old ? 'rgba(150,120,80,0.45)' : spd ? 'rgba(255,255,255,0.5)' : 'rgba(120,124,136,0.4)')}), sideM, sideM, sideM]);
  col.position.set(x, 0.012, 0.3); col.castShadow = col.receiveShadow = true; scene.add(col);
  let bt = null; if (fr) {bt = sideTex('#3d8fe0', 'rgba(255,255,255,0.34)'); const bg = new THREE.BoxGeometry(0.32, fr, 0.24); bg.translate(0, fr / 2, 0);
    const bm = new THREE.Mesh(bg, mat(0xffffff, 0.85, {map: bt})); bm.castShadow = bm.receiveShadow = true; col.add(bm);}
  const pl = new THREE.Group(); pl.position.set(x, 0.012, 0.78); scene.add(pl);
  add(pl, new THREE.BoxGeometry(0.03, 0.07, 0.03), mat(0x2b3140, 0.4, {metalness: 0.5}), 0, 0.035, -0.02);
  const face = add(pl, new THREE.BoxGeometry(0.5, 0.136, 0.012), [mat(0xe8e3d8), mat(0xe8e3d8), mat(0xe8e3d8), mat(0xe8e3d8), mat(0xffffff, 0.7, {map: plaqueTex(a, b)}), mat(0xe8e3d8)], 0, 0.1, 0.004); face.rotation.x = -0.45;
  const lab = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.15), new THREE.MeshBasicMaterial({map: canvasTex(340, 150, (g, w, h) => {T(g, n === 48 ? '~50' : String(n), w / 2, h / 2 + 6, '800 118px "Inter Tight"', old ? '#8a6a32' : '#1d2433');}), transparent: true, toneMapped: false, depthWrite: false}));
  lab.position.set(x, 0, 0.3); scene.add(lab);
  return {col, st, bt, fr, n, h: n * 0.0085, pl, lab};});
const COL_T = [[39.0, 41.7], [45.55, 46.95], [52.95, 54.35], [70.75, 71.95]], PL_T = [38.75, 44.0, 52.7, 70.5], LAB_T = [42.16, 45.64, 53.12, 72.8];

// ------------------------------------------------------------------ Kamera
function fit(pts, az, el, band) {fitCam(cam, pts, az, el, band); const t = V3(0, 0, 0); cam.getWorldDirection(t); const d = 1; // Ziel und Abstand aus der Lage zurückrechnen
  const dir = V3(Math.cos(el * PI / 180) * Math.sin(az * PI / 180), Math.sin(el * PI / 180), Math.cos(el * PI / 180) * Math.cos(az * PI / 180));
  const box = new THREE.Box3().setFromPoints(pts), c = box.getCenter(V3(0, 0, 0)); const toC = c.clone().sub(cam.position), dist = toC.dot(dir.clone().negate());
  const tgt = cam.position.clone().addScaledVector(dir, -dist); return {t: tgt, az, el, d: dist};}
const DT = M.dome.y + M.dome.h, ENDP = [...boxPts(B.x0, B.x1, -0.16, 0.95, B.z0, B.z1), V3(0, DT, M.dome.z), ...boxPts(SX0, SX1, -0.16, 0.25, SZ0, SZ1), V3(5.25, 1.45, 0.3)], PIN = M.pinTop, HALLP = boxPts(-1.3, 1.3, HF, HF + 0.2, EZ0 - 0.05, CZ + 0.92);
const FS = {
  H0: [boxPts(B.x0, B.x1, -0.16, DT, B.z0, B.z1), -14, 44, {x0: 25, x1: 1055, y0: 560, y1: 1420}],
  HK: [[...HALLP, PIN], -8, 48, {y0: 600, y1: 1390}],
  PRES: [[...boxPts(-0.42, 0.42, HF, HF + 0.42, EZ0 + 0.12, EZ0 + 0.8)], -6, 30, {x0: 130, x1: 950, y0: 640, y1: 1380}],
  MONEY: [[...boxPts(-0.5, 0.5, HF, HF + 0.2, EZ0 + 0.1, CZ + 0.62)], -6, 44, {x0: 140, x1: 940, y0: 660, y1: 1360}],
  HALL: [[...HALLP, PIN], 4, 50, {y0: 790, y1: 1390}],
  STAT1: [boxPts(3.62, 4.9, 0, 0.62, 0.15, 0.9), -12, 16, {x0: 120, x1: 960, y0: 640, y1: 1380}],
  STAT: [boxPts(3.66, 5.5, 0, 1.4, 0.15, 0.9), -10, 15, {y0: 600, y1: 1385}],
  HALL2: [[...HALLP, PIN], -4, 52, {y0: 600, y1: 1340}],
  HALL2b: [[...HALLP, PIN], 3, 49, {y0: 610, y1: 1350}],
  WEH: [boxPts(4.95, 6.08, 0, 1.48, 0.15, 0.9), -16, 14, {x0: 130, x1: 950, y0: 560, y1: 1385}],
  PRES2: [[...boxPts(-0.55, 0.55, HF, HF + 0.55, EZ0 - 0.02, EZ0 + 0.8)], 8, 56, {x0: 120, x1: 960, y0: 520, y1: 1000}],
  PRES2b: [[...boxPts(-0.55, 0.55, HF, HF + 0.55, EZ0 - 0.02, EZ0 + 0.8)], 3, 53, {x0: 135, x1: 945, y0: 530, y1: 1000}],
  END: [ENDP, -30, 36, {x0: 40, x1: 1040, y0: 400, y1: 1000}],
  END2: [ENDP, -34, 42, {x0: 110, x1: 970, y0: 520, y1: 1080}]};
const F = Object.fromEntries(Object.entries(FS).map(([k, q]) => [k, fit(...q)]));
window.camTest = (k, az, el, band) => {if (az != null) FS[k][1] = az; if (el != null) FS[k][2] = el; if (band) FS[k][3] = {...FS[k][3], ...band}; F[k] = fit(...FS[k]);};
const KEYS = [[0, 'H0'], [2.3, 'H0'], [4.9, 'HK'], [9.8, 'HK'], [11.6, 'PRES'], [20.6, 'PRES'], [22.0, 'MONEY'], [31.5, 'MONEY'], [32.6, 'HALL'], [36.5, 'HALL'],
  [38.2, 'STAT1'], [43.4, 'STAT1'], [44.8, 'STAT'], [54.5, 'STAT'], [55.9, 'HALL2'], [68.6, 'HALL2b'], [70.1, 'WEH'], [74.6, 'WEH'], [76.0, 'PRES2'], [85.2, 'PRES2b'],
  [86.9, 'END'], [OUT0, 'END'], [END_V, 'END2']];
function camAt(v) {let i = 0; while (i < KEYS.length - 2 && v > KEYS[i + 1][0]) i++; const [ta, fa] = KEYS[i], [tb, fb] = KEYS[i + 1], u = eio(seg(v, ta, tb)), a = F[fa], b = F[fb];
  const far = sm(seg(Math.hypot(a.t.x - b.t.x, a.t.z - b.t.z), 1.5, 3.5)), hump = Math.sin(PI * u) * far;
  const t = a.t.clone().lerp(b.t, u), az = lerp(a.az, b.az, u) + Math.sin(v * 0.21) * 0.5, el = lerp(a.el, b.el, u) + 22 * hump, d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), u)) * (1 - 0.01 * Math.sin(v * 0.15)) * (1 + 0.9 * hump) * (1 + 0.07 * (1 - sm(seg(v, -2.6, 0.9))));
  const A_ = az * PI / 180, E_ = el * PI / 180; cam.position.copy(t).add(V3(Math.cos(E_) * Math.sin(A_), Math.sin(E_), Math.cos(E_) * Math.cos(A_)).multiplyScalar(d)); cam.lookAt(t); cam.updateMatrixWorld();}

// ------------------------------------------------------------------ Texte im Bild
const $ = id => document.getElementById(id);
const legEl = $('leg'); legEl.innerHTML = PARTIES.map(([n, , c]) => `<span><i style="background:#${new THREE.Color(c).getHexString()}"></i>${n}</span>`).join('');
const titleEl = $('title'), numEl = $('num'), subEl = $('sub'), srcEl = $('src'), barEl = $('bar'), barG = barEl.getContext('2d'), qEl = $('q'), qtEl = $('qt'), askEl = $('ask'), shT = $('shT');
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));
const TITLES = [[R(-0.45), R(4.06), 'Ordnungsruf<br>im Bundestag'], [R(8.09), 7.85, 'Wie kann<br>das sein?'], [7.9, 13.2, 'Ordnungsruf<small>vom Präsidium bei Beleidigungen und Störungen</small>'],
  [13.25, 16.85, 'Steht im<br>Protokoll<small>eine offizielle Rüge</small>'], [16.9, 20.92, 'Dreimal gerufen<small>Wer während der Rede dreimal zur Ordnung gerufen wird, verliert das Wort.</small>'],
  [20.96, 24.38, 'Seit November 2025<br>kostet es Geld'], [36.6, 41.75, 'Immer mehr<br>Ordnungsrufe'], [48.96, 52.98, 'Rekord<small>der allererste Bundestag ab 1949</small>'],
  [54.84, 59.6, 'Die meisten<br>bekommt die AfD'], [62.96, 68.75, 'AfD und Linke<br>vorn<small>im jetzigen Bundestag</small>'], [68.85, 72.75, 'Persönlicher<br>Rekord'],
  [74.76, 82.3, '1984<small>der berühmteste Satz im Bundestag</small>']];
const NUMS = [[R(4.14), R(8.05), '2.000 €', 'Ordnungsgeld für einen Abgeordneten'], [24.42, 30.58, '2.000 €', 'bei drei Ordnungsrufen in drei Sitzungswochen'], [30.62, 31.66, '4.000 €', 'beim nächsten Mal'],
  [31.7, 36.5, 'bis 30', 'Sitzungstage Ausschluss bei groben Verstößen'], [41.8, 43.72, 'knapp 50', 'Ordnungsrufe von 2017 bis 2021'], [43.76, 48.92, '135', 'Ordnungsrufe von 2021 bis 2025,<br><b style="font-weight:600">blau</b>: Anteil der AfD zur Halbzeit'],
  [53.02, 54.8, '156', 'Ordnungsrufe von 1949 bis 1953'], [59.66, 62.92, '<b>39</b> von 63', 'Ordnungsrufen gingen zur Halbzeit 2021–25 an die AfD'], [72.78, 74.72, '58', 'Ordnungsrufe für Herbert Wehner (SPD)']];
const SRCS = [[-1, 36.55, 'Quellen: Deutscher Bundestag, Geschäftsordnung (Drucksache 21/1539), dpa · Modell vereinfacht'],
  [36.55, 54.82, 'Quellen: Datenhandbuch des Bundestags, Bundestagsverwaltung (dpa) · Modell vereinfacht'],
  [54.82, 68.8, 'Quellen: Bundestagsverwaltung (dpa), Bild-Auswertung · Sitzordnung vereinfacht'], [68.8, 85.9, 'Quellen: Deutscher Bundestag, ZDFheute · Modell vereinfacht'],
  [85.9, OUT0, 'Stand: 11.12.2026 · Modell vereinfacht']];
const W_ = WORDS.filter(w => !w.text.startsWith('[') && !w.text.endsWith(']'));
const SUBS = (() => {const groups = ['Ordnungsruf im Bundestag.', 'Gerade erst hat ein Abgeordneter', '2.000 Euro Strafe bekommen,', 'und zwar für Zwischenrufe.', 'Wie kann das sein?',
  'Wer im Bundestag beleidigt oder die Sitzung stört,', 'bekommt vom Präsidium einen Ordnungsruf.', 'Das ist eine offizielle Rüge,', 'die im Protokoll festgehalten wird.',
  'Wer während seiner Rede dreimal zur Ordnung gerufen wird,', 'verliert das Wort.', 'Und seit November 2025 kostet es auch Geld:', 'Wer innerhalb von drei Sitzungswochen',
  'drei Ordnungsrufe sammelt,', 'zahlt in der Regel 2.000 Euro,', 'beim nächsten Mal 4.000.', 'Bei groben Verstößen kann man sogar', 'für bis zu 30 Sitzungstage ausgeschlossen werden.',
  'Und gerufen wird immer öfter.', 'Von 2017 bis 2021 gab es knapp 50 Ordnungsrufe.', 'In der Wahlperiode danach waren es 135,', 'also fast dreimal so viele.',
  'Den Rekord hält der allererste Bundestag', 'ab 1949 mit 156.', 'Die meisten Ordnungsrufe bekommt die AfD.', 'Zur Halbzeit der letzten Wahlperiode', 'gingen 39 von 63', 'an ihre Abgeordneten.',
  'Auch im jetzigen Bundestag liegen AfD und Linke vorn,', 'die anderen Fraktionen bekommen kaum welche.', 'Den persönlichen Rekord hält übrigens', 'Herbert Wehner von der SPD', 'mit 58 Ordnungsrufen.',
  'Und der berühmteste Satz fiel 1984.', 'Joschka Fischer war gerade', 'aus der Sitzung ausgeschlossen worden', 'und sagte im Gehen:', '|„Mit Verlaub, Herr Präsident,', '|Sie sind ein Arschloch.“',
  '|Und was ist eure Meinung?', '|Sind 2.000 Euro Strafe', '|für Zwischenrufe angemessen?', '|Schreibt es in die Kommentare.'];
  let i = 0; const out = groups.map(g => {const hide = g.startsWith('|'), n = g.replace('|', '').split(' ').length, a = W_[i].start, b = W_[i + n - 1].end; i += n; return [a - 0.05, b + 0.25, hide ? '' : g];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], Math.min(s[1], all[k + 1][0]), s[2]] : s);
  if (i !== W_.length) console.error('subtitle word count', i, W_.length); window.SUBCOUNT = [i, W_.length]; return out;})();
// Zitat-Karte: Wörter erscheinen mit der Stimme, das letzte Wort wird mit einem schwarzen Balken verdeckt (dazu der Piepton im Ton)
const QW = [['„Mit', 82.46], ['Verlaub,', 82.56], ['Herr', 82.96], ['Präsident,', 83.32], ['Sie', 84.08], ['sind', 84.24], ['ein', 84.52]], QBAR = 84.72;
qtEl.innerHTML = QW.map(([w], i) => `<span class="w" id="qw${i}">${w}</span>`).join(' ') + ' <s id="qbar">Arschloch</s><span id="qend">.“</span>';
const QWE = QW.map((_, i) => $('qw' + i)), QB = $('qbar'), QE = $('qend');
// Leiste mit 30 Sitzungstagen beim Ausschluss
function drawBar(v, alpha) {const g = barG; g.clearRect(0, 0, 1080, 170); if (alpha <= 0) return; g.save(); g.globalAlpha = alpha;
  g.fillStyle = 'rgba(250,248,244,0.92)'; g.beginPath(); g.roundRect(52, 4, 976, 160, 26); g.fill();
  const n = Math.round(30 * sm(seg(v, 33.9, 35.3))), X = i => 84 + (i % 15) * 61.4, Y = i => 46 + Math.floor(i / 15) * 54;
  for (let i = 0; i < 30; i++) {g.fillStyle = i < n ? '#2d3240' : '#ddd8ce'; g.beginPath(); g.roundRect(X(i), Y(i), 50, 42, 8); g.fill();}
  g.restore();}
// Outro (2D): Bild auf etwa 72 % abdunkeln, „function“ Buchstabe für Buchstabe, dann ploppt der rote Punkt auf
const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {for (let k = 0; k < 8; k++) LETX.push(LX + endG.measureText('function'.slice(0, k)).width);}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}

// ------------------------------------------------------------------ Sitzfarben: Fraktionen hervorheben (AfD, dann AfD und Linke), die anderen werden hellgrau
const DIM = new THREE.Color(0xdedcd8), CB = new THREE.Color(), BASE = M.seats.map(s => new THREE.Color(s.col)), REDC = new THREE.Color(0xE01E2B);
let lastK = '';
function seatColors(v) {const kO = sm(seg(v, 56.2, 56.8)) * (1 - sm(seg(v, 68.4, 69.0))), kL = kO * (1 - sm(seg(v, 65.25, 65.75))), key_ = kO.toFixed(3) + kL.toFixed(3);
  if (key_ === lastK) return; lastK = key_;
  M.seats.forEach((s, i) => {if (i === M.hotIdx) {CB.copy(REDC);} else {const k = s.name === 'AfD' ? 0 : s.name === 'Linke' ? kL : kO; CB.copy(BASE[i]).lerp(DIM, 0.85 * k);}
    M.imS.setColorAt(i, CB); M.imB.setColorAt(i, CB);});
  M.imS.instanceColor.needsUpdate = M.imB.instanceColor.needsUpdate = true;}

// ------------------------------------------------------------------ Zustand zur Stimm-Zeit v
const PIN0 = M.pin.position.clone(), BELL0 = M.bell.position.clone();
const PIN_OUT = 32.05;
let lastTitle = '', lastNum = '', lastSub = '', lastSrc = '';
function setT(v) {
  camAt(v);
  // Nadel fällt in den Platz (Hook)
  {const u = seg(v, 0.75, 1.55), w = eio(seg(v, PIN_OUT, PIN_OUT + 0.45)); M.pin.position.copy(PIN0).add(V3(0, (1 - bounce(u)) * 1.5 + w * 0.32, 0)); M.pin.scale.setScalar(Math.max(1 - w, 0.001)); M.pin.visible = v > 0.75 && w < 1;} // nach dem Geld-Abschnitt hebt sich die Nadel heraus und schrumpft weg
  for (const b of BUB) {const k = back(seg(v, b.t, b.t + 0.3)) * (1 - sm(seg(v, b.t1, b.t1 + 0.35))); pop(b.m, k); billboard(b.m);}
  // Glocke des Präsidiums: anheben, schwingen, absetzen
  {let lift = 0, rot = 0; for (const t of RINGS) {const u = seg(v, t - 0.08, t + 0.45); if (u > 0 && u < 1) {lift = sm(seg(u, 0, 0.18)) * (1 - sm(seg(u, 0.82, 1))); rot = Math.sin(u * PI * 4) * 0.32 * Math.sin(PI * u);}}
   M.bell.position.copy(BELL0).add(V3(0, 0.035 * lift, 0)); M.bell.rotation.z = rot;}
  // Zähler über dem Rednerpult, Mikrofon geht bei „verliert das Wort“ aus
  CNT.forEach((c, i) => {pop(c, back(seg(v, CNT_T[i], CNT_T[i] + 0.3)) * (1 - sm(seg(v, 20.7, 21.0)))); billboard(c);});
  CNT2.forEach((c, i) => {pop(c, back(seg(v, CNT2_T[i], CNT2_T[i] + 0.3)) * (1 - sm(seg(v, 27.95, 28.3)))); billboard(c);});
  MICL.material.emissiveIntensity = 1.2 * (1 - sm(seg(v, 19.85, 20.05)));
  // Protokollblatt steigt über dem Stenografentisch auf
  {const k = back(seg(v, CARD_T0, CARD_T0 + 0.4)) * (1 - sm(seg(v, CARD_T1, CARD_T1 + 0.3))); pop(CARD, k); CARD.position.copy(CARD_P).add(V3(0, 0.03 * Math.sin(v * 1.3), 0)); CARD.rotation.set(-0.6, 0.06, 0);}
  // Scheinbündel fallen auf den Stapel
  BILLS.forEach((b, k) => {const t = BILL_T[k], u = seg(v, t, t + 0.18); b.visible = v > t; b.position.copy(b.userData.rest).add(V3(0, 0.18 * (1 - u * u), 0));});
  // Statistik-Säulen wachsen
  COLS.forEach((c, i) => {const [a, b] = COL_T[i], u = eio(seg(v, a, b)), h = Math.max(c.h * u, 0.0005); c.col.scale.y = h; c.col.visible = h > 0.004; c.st.repeat.set(1, (1 - c.fr) * h / 0.05); if (c.bt) c.bt.repeat.set(1, c.fr * h / 0.05);
    const hide = i < 2 ? sm(seg(v, 68.6, 69.4)) * (1 - sm(seg(v, 86.0, 86.8))) : 0; pop(c.pl, back(seg(v, PL_T[i], PL_T[i] + 0.35)) * (1 - hide));
    c.lab.position.y = 0.012 + h + 0.1; pop(c.lab, back(seg(v, LAB_T[i] - 0.05, LAB_T[i] + 0.35)) * (1 - hide)); billboard(c.lab);});
  seatColors(v);
  // Overlays
  const ti = TITLES.find(q => v >= q[0] && v < q[1]); const th = ti ? ti[2] : ''; if (th !== lastTitle) {titleEl.innerHTML = th; lastTitle = th;}
  titleEl.style.opacity = ti ? fadeIn(v, ti[0], ti[1]) : 0; titleEl.style.transform = ti ? `translateY(${(1 - eo(seg(v, ti[0], ti[0] + 0.4))) * 14}px)` : 'none';
  const n = NUMS.find(q => v >= q[0] && v < q[1]);
  if (n) {const html = n[2] + '<small>' + n[3] + '</small>'; if (html !== lastNum) {numEl.innerHTML = html; lastNum = html;} numEl.style.opacity = fadeIn(v, n[0], n[1], 0.2); numEl.style.transform = `translateY(${(1 - eo(seg(v, n[0], n[0] + 0.35))) * 16}px)`;}
  else numEl.style.opacity = 0;
  const sb = SUBS.find(q => v >= q[0] && v < q[1]); const st_ = sb ? sb[2] : ''; if (st_ !== lastSub) {subEl.textContent = st_; lastSub = st_;}
  subEl.style.opacity = sb ? Math.min(1, (v - sb[0]) / 0.18 + 0.15) * (1 - sm(seg(v, 85.95, 86.25))) : 0; subEl.style.transform = sb ? `translateY(${(1 - eo(seg(v, sb[0], sb[0] + 0.3))) * 8}px)` : 'none';
  const r_ = SRCS.find(q => v >= q[0] && v < q[1]); const rt_ = r_ ? r_[2] : ''; if (rt_ !== lastSrc) {srcEl.textContent = rt_; lastSrc = rt_;} srcEl.style.opacity = r_ ? fadeIn(v, r_[0], r_[1]) : 0;
  drawBar(v, fadeIn(v, 31.75, 36.45, 0.3));
  legEl.style.opacity = fadeIn(v, 55.0, 68.75, 0.3).toFixed(3);
  qEl.style.opacity = fadeIn(v, 82.2, 85.75, 0.3); qEl.style.transform = `translateY(${(1 - eo(seg(v, 82.2, 82.6))) * 24}px)`;
  QWE.forEach((e, i) => {e.style.opacity = sm(seg(v, QW[i][1] - 0.05, QW[i][1] + 0.12));});
  QB.style.opacity = sm(seg(v, QBAR - 0.03, QBAR + 0.05)); QE.style.opacity = sm(seg(v, QBAR + 0.02, QBAR + 0.14)); QB.style.transform = `scaleX(${eo(seg(v, QBAR - 0.03, QBAR + 0.12))})`;
  askEl.style.opacity = fadeIn(v, 85.95, OUT0 + 0.3, 0.3); askEl.style.transform = `translateY(${(1 - eo(seg(v, 85.95, 86.35))) * 24}px)`;
  outro(v);}

// ------------------------------------------------------------------ Render-Schnittstelle und Prüfungen
window.TOTAL = Math.round((CINV(END_V + HOOK_D1) + VO) * FPSQ);
window.setT = vn => setT(R2(vn)); window.R = R2; window.C = C; window.CINV = CINV; window.DBG = {renderer, scene, cam, key, M, THREE};
window.PROJ = (x, y, z) => {const p = new THREE.Vector3(x, y, z).project(cam); return [Math.round((p.x + 1) / 2 * W), Math.round((1 - p.y) / 2 * H), +p.z.toFixed(4)];};
window.renderFrame = f => {setT(R2(f / FPSQ - VO)); renderer.render(scene, cam);};
// Facebook-Fassung (?fb=1, 11.12.2026): ohne „Das ist eine offizielle Rüge … verliert das Wort.“ Ab FB_TC zeigt das Bild den Stand 8 s später.
// Die Kamera fährt dabei in einem Zug vom Präsidium zur Geld-Einstellung (statt Schnitt), Titel blenden aus und ein, die Zähler und das Mikro springen nicht.
if (Q.get('fb')) {const L = 8, TC = +(Q.get('tc') || 14.7), TA = TC - 0.45, TB = TC + 1.15;
  const pose = (k, v) => {const a = F[k]; return {t: a.t, az: a.az + Math.sin(v * 0.21) * 0.5, el: a.el, d: a.d * (1 - 0.01 * Math.sin(v * 0.15))};};
  window.FB = {TC, TA, TB, L};
  window.renderFrame = f => {const T_ = f / FPSQ, vA = R2(T_ - VO), vB = R2(T_ + L - VO), post = T_ >= TC; setT(post ? vB : vA);
    const w = eio(seg(T_, TA, TB));
    if (T_ >= TA && T_ <= TB) {const a = pose('PRES', vA), b = pose('MONEY', vB), far = sm(seg(Math.hypot(a.t.x - b.t.x, a.t.z - b.t.z), 1.5, 3.5)), hump = Math.sin(PI * w) * far;
      const t = a.t.clone().lerp(b.t, w), az = lerp(a.az, b.az, w), el = lerp(a.el, b.el, w) + 22 * hump, d = Math.exp(lerp(Math.log(a.d), Math.log(b.d), w)) * (1 + 0.9 * hump);
      const A_ = az * PI / 180, E_ = el * PI / 180; cam.position.copy(t).add(V3(Math.cos(E_) * Math.sin(A_), Math.sin(E_), Math.cos(E_) * Math.cos(A_)).multiplyScalar(d)); cam.lookAt(t); cam.updateMatrixWorld();}
    if (T_ >= TA - 0.5 && T_ < TB + 0.5) MICL.material.emissiveIntensity = 1.2 * (1 - w);
    if (!post && T_ >= TC - 0.3) titleEl.style.opacity = (+titleEl.style.opacity * (1 - seg(T_, TC - 0.3, TC))).toFixed(3);
    if (post && T_ < TC + 0.5) {const th = 'Seit November 2025<br>kostet es Geld'; if (lastTitle !== th) {titleEl.innerHTML = th; lastTitle = th;}
      titleEl.style.opacity = seg(T_, TC + 0.05, TC + 0.35).toFixed(3); titleEl.style.transform = `translateY(${(1 - eo(seg(T_, TC + 0.05, TC + 0.45))) * 14}px)`;
      CNT.forEach(c => pop(c, 0));}
    renderer.render(scene, cam);};}
// Kollisionsprüfung: bewegte Teile (Nadel im Fall, Glocke, Blatt, Scheine, Zähler, Blasen) gegen alle anderen Teile; Kamera-Abstand zu allen Teilen
window.CHECK = (step = 0.02, t0 = 0, t1 = END_V) => {const out = {hits: [], near: 9, far: 0}, bx = new THREE.Box3(), mb = new THREE.Box3(), meshes = [];
  scene.traverse(o => {if (o.isMesh && !o.isInstancedMesh) {o.geometry.boundingBox ?? o.geometry.computeBoundingBox(); meshes.push(o);}});
  const movers = () => [[M.pin, v_ => v_ > 0.75 && v_ < 1.5], [M.bell, () => true], [CARD, () => true], ...BILLS.map(b => [b, () => true]), ...CNT.map(c => [c, () => true]), ...CNT2.map(c => [c, () => true]), ...BUB.map(b => [b.m, () => true])];
  const owner = (o, root) => {let r = false; o.traverseAncestors(a => {if (a === root) r = true;}); return r || o === root;};
  for (let v = t0; v <= t1; v += step) {setT(v); scene.updateMatrixWorld(true);
    for (const [mv, when] of movers()) {if (!mv.visible || !when(v)) continue; mb.setFromObject(mv); mb.expandByScalar(-0.002);
      for (const o of meshes) {if (owner(o, mv) || !o.visible) continue; let vis = true; o.traverseAncestors(a => {if (!a.visible) vis = false;}); if (!vis) continue;
        if (mv === M.bell && o.geometry.type === 'BoxGeometry' && false) continue;
        bx.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); if (bx.getSize(V3()).length() > 1.6) continue;
        if (bx.intersectsBox(mb)) out.hits.push([v.toFixed(2), mv.geometry ? mv.geometry.type : 'Group', o.geometry.type, o.position.x.toFixed(2), o.position.y.toFixed(2), o.position.z.toFixed(2), [bx.min.x, bx.min.y, bx.min.z, bx.max.x, bx.max.y, bx.max.z].map(q => +q.toFixed(2)).join(','), [mb.min.x, mb.min.y, mb.min.z, mb.max.x, mb.max.y, mb.max.z].map(q => +q.toFixed(2)).join(',')]);}}
    for (const o of meshes) {if (!o.visible) continue; bx.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); if (bx.getSize(V3()).length() > 40) continue; const d = bx.distanceToPoint(cam.position); out.near = Math.min(out.near, d);}}
  const uniq = []; const seen = new Set(); for (const h of out.hits) {const k = h.slice(1, 6).join('|'); if (!seen.has(k)) {seen.add(k); uniq.push(h);}}
  return {hits: uniq.length, first: uniq.slice(0, 14), camNear: out.near.toFixed(3), subs: window.SUBCOUNT};};
setT(R2(Q.has('t') ? +Q.get('t') : 0)); renderer.render(scene, cam); window.ready = true;
