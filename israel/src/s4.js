// Stil 4: Tauziehen auf einem Brettspiel in Pastell. 58 Spielfiguren ziehen für „Ja“, 50 für „Nein“, das rote Band an der Seilmitte (roter Faden)
// ist schon auf die Ja-Seite gerutscht. Hinten sitzen 11 weiße Figuren auf der Bank (Enthaltung), eine Figur liegt in der Schachtel (fehlte).
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, boxPts} from './common.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.0, env: 0.5, key: 2.5, hemi: 0.85, sky: 0xfff6ee, ground: 0xc9b6a6, shadowR: 7, keyCol: 0xfff0e0});
key.position.set(-3, 8, 4); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -4, right: 4, top: 4, bottom: -4, far: 30});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#f7ebe0'); gr.addColorStop(1, '#efd8c8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};
const mat = (c, r = 0.5, m = 0) => new THREE.MeshStandardMaterial({color: c, roughness: r, metalness: m});
// Tisch
const sh = add(new THREE.PlaneGeometry(30, 30), mat(0xf0dccb, 0.9), 0, -0.002, 0); sh.rotation.x = -PI / 2;
// ---------------------------------------------------------------- Spielbrett mit aufgedrucktem Feld
const BW = 3.0, BD = 4.6, BT = 0.1;
add(rbox(BW, BT, BD, 0.04), mat(0xf3eee6, 0.6), 0, BT / 2, 0);
const print = canvasTex(1474, 2260, (g, w, h) => {g.fillStyle = '#a9dccd'; g.fillRect(0, 0, w, h);
  // Feldweg am Rand wie bei einem Brettspiel
  const pal = ['#f4b39c', '#f2d57e', '#a9c0ef', '#c9aeea', '#ffffff'], s = 84, m = 24; let k = 0;
  for (let x = m; x < w - m - s + 1; x += s + 6) for (const y of [m, h - m - s]) {g.fillStyle = pal[k++ % pal.length]; g.beginPath(); g.roundRect(x, y, s, s, 14); g.fill();}
  for (let y = m + s + 6; y < h - m - 2 * s; y += s + 6) for (const x of [m, w - m - s]) {g.fillStyle = pal[k++ % pal.length]; g.beginPath(); g.roundRect(x, y, s, s, 14); g.fill();}
  // Spielfläche: hinten Nein (grau), vorn Ja (mint)
  g.fillStyle = '#eef7f3'; g.beginPath(); g.roundRect(130, 130, w - 260, h - 260, 40); g.fill();
  g.fillStyle = 'rgba(132,140,166,.30)'; g.beginPath(); g.roundRect(130, 130, w - 260, (h - 260) / 2, [40, 40, 0, 0]); g.fill();
  g.fillStyle = 'rgba(80,184,156,.30)'; g.beginPath(); g.roundRect(130, h / 2, w - 260, (h - 260) / 2, [0, 0, 40, 40]); g.fill();
  T(g, 'NEIN', w / 2, 235, '800 150px "Inter Tight"', 'rgba(70,76,100,.6)'); T(g, 'JA', w / 2, h - 225, '800 170px "Inter Tight"', 'rgba(30,110,92,.6)');
  g.strokeStyle = 'rgba(255,255,255,.95)'; g.lineWidth = 12; g.setLineDash([40, 28]); g.beginPath(); g.moveTo(170, h / 2); g.lineTo(w - 170, h / 2); g.stroke(); g.setLineDash([]);
  g.lineWidth = 8; g.strokeStyle = 'rgba(255,255,255,.85)'; g.beginPath(); g.arc(w / 2, h / 2, 110, 0, PI * 2); g.stroke();
  T(g, 'MITTE', w - 200, h / 2 - 40, '700 50px Poppins', 'rgba(60,80,80,.6)', 'right');});
const top = add(new THREE.PlaneGeometry(BW - 0.06, BD - 0.06), new THREE.MeshStandardMaterial({map: print, roughness: 0.55}), 0, BT + 0.001, 0); top.rotation.x = -PI / 2; top.castShadow = false;
// ---------------------------------------------------------------- Spielfiguren (klassischer Kegel mit Kugelkopf)
const prof = [[0, 0], [0.05, 0], [0.052, 0.008], [0.05, 0.016], [0.04, 0.022], [0.026, 0.05], [0.019, 0.085], [0.017, 0.1], [0.029, 0.104], [0.03, 0.11], [0.014, 0.116], [0, 0.118]].map(([x, y]) => new THREE.Vector2(x, y));
const body = new THREE.LatheGeometry(prof, 32), head = new THREE.SphereGeometry(0.03, 24, 16), mats = {};
const pm = c => mats[c] ??= new THREE.MeshPhysicalMaterial({color: c, roughness: 0.28, clearcoat: 0.6, clearcoatRoughness: 0.3});
const pawn = (x, z, c, lean = 0, p = scene, y = BT) => {const G = new THREE.Group(); G.position.set(x, y, z); G.rotation.z = lean; p.add(G);
  add(body, pm(c), 0, 0, 0, G); add(head, pm(c), 0, 0.142, 0, G); return G;};
const RY = BT + 0.068, SP = 0.112, ROWZ = [-0.31, -0.19, -0.075, 0.075, 0.19, 0.31];
const team = (n, c, dir, z0) => {let i = 0; for (let col = 0; i < n; col++) for (const x of ROWZ) {if (i++ >= n) break; const P = pawn(x + (R() - 0.5) * 0.012, z0 + dir * col * SP, c, 0); P.rotation.x = dir * (0.2 + R() * 0.05);}};
const RIB = 0.2; // das rote Band ist schon auf die Ja-Seite (vorn) gerutscht
team(58, 0x4fbf9f, 1, RIB + 0.32); team(50, 0x8f98b4, -1, RIB - 0.32);
// Seil mit roter Schleife
{const pts = []; for (let i = 0; i <= 40; i++) {const z = 1.64 - i / 40 * 2.8; pts.push(V3(0, RY + Math.sin(i * 0.7) * 0.002, z));}
  const rope = canvasTex(512, 64, (g, w, h) => {g.fillStyle = '#e2cfa6'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(140,104,60,.55)'; g.lineWidth = 8; for (let x = -h; x < w + h; x += 22) {g.beginPath(); g.moveTo(x, 0); g.lineTo(x + h, h); g.stroke();}}, {rep: [40, 1]});
  add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 200, 0.017, 12), new THREE.MeshStandardMaterial({map: rope, roughness: 0.85}), 0, 0, 0);
  const red = mat(RED, 0.45); add(new THREE.SphereGeometry(0.03, 16, 12), red, 0, RY, RIB);
  for (const s of [1, -1]) {const lp = add(new THREE.TorusGeometry(0.04, 0.012, 8, 20), red, s * 0.05, RY + 0.018, RIB); lp.rotation.z = s * 0.45;
    const t = add(new THREE.BoxGeometry(0.024, 0.006, 0.1), red, s * 0.03, RY - 0.03, RIB + 0.03); t.rotation.set(0.9, s * 0.35, 0);}}
// Punktekarten an beiden Enden
const card = (txt, sub, c, x, z, ry) => {const t = canvasTex(512, 320, (g, w, h) => {g.fillStyle = c; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill(); T(g, txt, w / 2, 135, '800 150px "Inter Tight"', '#ffffff'); T(g, sub, w / 2, 255, '600 56px Poppins', 'rgba(255,255,255,.95)');});
  const G = new THREE.Group(); G.position.set(x, BT, z); G.rotation.y = ry; scene.add(G);
  const f = add(new THREE.BoxGeometry(0.48, 0.3, 0.012), [0, 0, 0, 0, new THREE.MeshStandardMaterial({map: t, roughness: 0.5}), 0].map(m => m || mat(new THREE.Color(c).getHex(), 0.5)), 0, 0.16, 0, G); f.rotation.x = -0.35;
  add(new THREE.BoxGeometry(0.48, 0.012, 0.14), mat(new THREE.Color(c).getHex(), 0.5), 0, 0.006, -0.05, G);};
card('58', 'Ja', '#2f9f80', 0.82, 1.35, -0.12); card('50', 'Nein', '#6c7590', 0.82, -0.7, -0.12);
// Bank mit 11 weißen Figuren (Enthaltung)
{const BX = -0.88, BZ = -0.62; add(rbox(0.24, 0.05, 1.45, 0.02), mat(0xd9a77f, 0.6), BX, BT + 0.12, BZ); for (const s of [-1, 1]) add(rbox(0.2, 0.12, 0.05, 0.01), mat(0xc4906a, 0.6), BX, BT + 0.06, BZ + s * 0.64);
  for (let i = 0; i < 11; i++) pawn(BX, BZ - 0.6 + i * 0.12, 0xfbf9f4, 0, scene, BT + 0.145);
  const lab = canvasTex(640, 130, (g, w, h) => {g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(0, 0, w, h, 26); g.fill(); T(g, 'Enthaltung 11', w / 2, h / 2 + 4, '700 66px Poppins', '#4b4f5c');});
  const l = add(new THREE.PlaneGeometry(0.64, 0.13), new THREE.MeshStandardMaterial({map: lab, roughness: 0.6}), BX, BT + 0.004, BZ + 0.86); l.rotation.x = -PI / 2; l.castShadow = false;}
// Schachtel mit einer liegenden Figur (fehlte)
{const G = new THREE.Group(); G.position.set(0.85, BT, -1.62); G.rotation.y = -0.15; scene.add(G); const bx = mat(0xf6c9b8, 0.6);
  add(new THREE.BoxGeometry(0.5, 0.02, 0.36), bx, 0, 0.01, 0, G); for (const [w, d, x, z] of [[0.5, 0.02, 0, 0.17], [0.5, 0.02, 0, -0.17], [0.02, 0.36, 0.24, 0], [0.02, 0.36, -0.24, 0]]) add(new THREE.BoxGeometry(w, 0.07, d), bx, x, 0.045, z, G);
  const p = pawn(-0.02, 0.0, 0xd8d2c6, 0, G, 0.05); p.rotation.set(0, 0.4, PI / 2); p.position.set(0.07, 0.05, 0);
  const lab = canvasTex(400, 120, (g, w, h) => {T(g, '1 fehlte', w / 2, h / 2, '700 64px Poppins', '#6a5a55');});
  const l = add(new THREE.PlaneGeometry(0.4, 0.12), new THREE.MeshBasicMaterial({map: lab, transparent: true}), 0, 0.002, 0.27, G); l.rotation.x = -PI / 2; l.castShadow = false;}
// Würfel als Deko: 6 und 1
const pip = n => canvasTex(256, 256, (g, w, h) => {g.fillStyle = '#fffdf8'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b2b33'; const P = {1: [[.5, .5]], 6: [[.27, .25], [.27, .5], [.27, .75], [.73, .25], [.73, .5], [.73, .75]], 2: [[.27, .27], [.73, .73]], 3: [[.27, .27], [.5, .5], [.73, .73]], 4: [[.27, .27], [.73, .27], [.27, .73], [.73, .73]], 5: [[.27, .27], [.73, .27], [.5, .5], [.27, .73], [.73, .73]]}[n];
  for (const [x, y] of P) {g.beginPath(); g.arc(x * w, y * h, w * 0.085, 0, PI * 2); g.fill();}});
const dice = (top, x, z, ry) => {const m = [3, 4, top, 7 - top, 2, 5].map(n => new THREE.MeshPhysicalMaterial({map: pip(n), roughness: 0.3, clearcoat: 0.5})); const d = add(new THREE.BoxGeometry(0.16, 0.16, 0.16), m, x, BT + 0.08, z); d.rotation.y = ry;};
dice(6, -0.98, 1.55, 0.3); dice(1, -0.74, 1.72, -0.2);

fitCam(cam, boxPts(-BW / 2, BW / 2, 0, 0.3, -BD / 2, BD / 2), 0, 44, {x0: 60, x1: 1020, y0: 540, y1: 1420});
await overlay('light', '247,235,224', {layout: 'lay-paper', kick: 'ISRAEL · VERTRAUENSABSTIMMUNG'});
renderer.render(scene, cam); window.ready = true;
