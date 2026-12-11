// Gemeinsamer Aufbau für alle Stiltests: Landtag im Halbkreis (83 Sitze, 39 AfD rechts), Präsidium, Rednerpult,
// Checkliste „100-Tage-Programm“ und Kalender „100 Tage“ dahinter, roter Stift als roter Faden. Jeder Stil liefert nur Materialien.
import {THREE, PI, V3, canvasTex, T, rbox, boxPts} from './common.js';
export const ROWS = [10, 13, 17, 20, 23], R0 = 0.95, DR = 0.27;
export const stepY = ri => 0.035 + ri * 0.05;
export function seatList() {
  const out = [];
  ROWS.forEach((n, ri) => {const r = R0 + ri * DR; for (let i = 0; i < n; i++) {const a = PI * (0.06 + 0.88 * (i + 0.5) / n); out.push({r, a, ri, x: r * Math.cos(a), z: -r * Math.sin(a)});}});
  out.slice().sort((p, q) => p.a - q.a).forEach((p, k) => p.afd = k < 39);
  return out;}
// Ringsegment (Treppenstufe, Pultreihe): Innenradius, Außenradius, Winkel, Höhe; liegt auf y = 0
export function arcSlab(r0, r1, a0, a1, h, bevel = 0.006) {
  const s = new THREE.Shape(); s.absarc(0, 0, r1, a0, a1, false); s.absarc(0, 0, r0, a1, a0, true); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, {depth: h, bevelEnabled: bevel > 0, bevelThickness: bevel, bevelSize: bevel, bevelSegments: bevel > 0.01 ? 6 : 2, curveSegments: 96});
  g.rotateX(-PI / 2); g.translate(0, bevel, 0); return g;}
export const ITEMS = ['Rundfunkverträge kündigen', 'Mehr Abschiebehaft', 'Arbeitspflicht für Asylbewerber', 'Eigene Klassen für Asylbewerber-Kinder', 'Weniger Geld für Demokratieprojekte',
  'Führerschein-Zuschuss', 'Ein Ministerium weniger', 'Corona-Ausschuss', 'Sicherheitsdienst an Schulen', '#deutschdenken'];
export const listDraw = (C) => (g, w, h) => {
  g.fillStyle = C.bg; g.fillRect(0, 0, w, h);
  if (C.head) {g.fillStyle = C.head; g.fillRect(0, 0, w, 170);}
  T(g, '100-Tage-Programm', 60, 92, '800 66px "Inter Tight"', C.headInk ?? C.ink, 'left');
  const y0 = 250, dy = (h - y0 - 60) / 10;
  ITEMS.forEach((s, i) => {const y = y0 + i * dy + dy / 2;
    g.strokeStyle = C.box ?? C.ink; g.lineWidth = 6; g.beginPath(); g.roundRect(60, y - 26, 52, 52, 8); g.stroke();
    T(g, s, 140, y + 2, '500 44px Poppins', C.ink, 'left');
    if (C.line) {g.fillStyle = C.line; g.fillRect(60, y + dy / 2 - 2, w - 120, 3);}});};
export const calDraw = (C) => (g, w, h) => {
  g.fillStyle = C.bg; g.fillRect(0, 0, w, h); g.fillStyle = C.top; g.fillRect(0, 0, w, h * 0.22);
  T(g, 'TAGE', w / 2, h * 0.115, '700 64px Poppins', C.topInk, 'center');
  T(g, '100', w / 2, h * 0.6, `800 ${Math.round(w * 0.42)}px "Inter Tight"`, C.ink, 'center');
  g.fillStyle = C.ring ?? C.ink; for (const x of [0.3, 0.7]) {g.beginPath(); g.arc(w * x, h * 0.03, 14, 0, PI * 2); g.fill();}};
export const labelDraw = (s, col) => (g, w, h) => T(g, s, w / 2, h / 2, '700 64px Poppins', col, 'center');
// Baut den Saal. P: {base, step, desk, seatA, seatB, presid, board, cal, pen, label, plinth:true|false}
export function buildHall(scene, P) {
  const root = new THREE.Group(); scene.add(root);
  const add = (geo, mat, x = 0, y = 0, z = 0, cast = true) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = cast; m.receiveShadow = true; root.add(m); return m;};
  if (P.plinth !== false) add(rbox(5.6, 0.16, 4.9, 0.05), P.base, 0, -0.08, -1.15);
  // Stufen und Pultreihen
  ROWS.forEach((n, ri) => {const r = R0 + ri * DR, y = stepY(ri);
    add(arcSlab(r - 0.15, r + 0.12, PI * 0.035, PI * 0.965, y, P.bevel ?? 0.004), P.step);
    add(arcSlab(r - 0.15, r - 0.115, PI * 0.045, PI * 0.955, 0.075, 0.003), P.desk, 0, y, 0);});
  const seats = seatList(), chair = P.chair ?? {seat: rbox(0.085, 0.028, 0.075, 0.01), back: rbox(0.085, 0.085, 0.02, 0.008)};
  for (const s of seats) {const grp = new THREE.Group(); grp.position.set(s.x * (s.r + 0.01) / s.r, stepY(s.ri), s.z * (s.r + 0.01) / s.r); grp.rotation.y = Math.atan2(-s.x, -s.z);
    const m = s.afd ? P.seatA : P.seatB; const a = new THREE.Mesh(chair.seat, m); a.position.y = 0.035; const b = new THREE.Mesh(chair.back, m); b.position.set(0, 0.075, -0.045);
    for (const q of [a, b]) {q.castShadow = q.receiveShadow = true; grp.add(q);} root.add(grp); s.mesh = grp;}
  // Präsidium und Rednerpult
  add(rbox(1.1, 0.2, 0.3, 0.025), P.presid, 0, 0.1, 0.62);
  add(rbox(1.16, 0.035, 0.34, 0.012), P.desk, 0, 0.215, 0.62);
  for (const x of [-0.3, 0, 0.3]) {const c = add(rbox(0.09, 0.12, 0.02, 0.008), P.seatB, x, 0.29, 0.76);}
  add(rbox(0.2, 0.17, 0.14, 0.02), P.presid, 0, 0.085, 0.28); add(rbox(0.22, 0.025, 0.16, 0.008), P.desk, 0, 0.18, 0.28);
  // Checkliste und Kalender hinter dem Saal
  const board = new THREE.Group(); board.position.set(1.05, 0, -3.15); board.rotation.set(P.boardTilt ?? -0.3, -0.12, 0); root.add(board);
  const bt = canvasTex(1024, 1300, listDraw(P.boardC));
  const bm = new THREE.Mesh(rbox(1.42, 1.8, 0.05, 0.02), P.boardFrame); bm.position.y = 0.92; bm.castShadow = bm.receiveShadow = true; board.add(bm);
  const bf = new THREE.Mesh(new THREE.PlaneGeometry(1.36, 1.73), P.boardMat(bt)); bf.position.set(0, 0.92, 0.027); bf.receiveShadow = P.faceShadow !== false; board.add(bf);
  const ledge = new THREE.Mesh(rbox(1.42, 0.04, 0.12, 0.012), P.boardFrame); ledge.position.set(0, 0.08, 0.07); ledge.castShadow = true; board.add(ledge);
  const pen = new THREE.Group(); pen.position.set(0.25, 0.125, 0.09); pen.rotation.z = 0.06; board.add(pen);
  {const b1 = new THREE.Mesh(new THREE.CylinderGeometry(0.024, 0.024, 0.42, 24), P.pen); b1.rotation.z = PI / 2; b1.castShadow = true; pen.add(b1);
   const tip = new THREE.Mesh(new THREE.ConeGeometry(0.024, 0.06, 24), P.penTip ?? P.pen); tip.rotation.z = -PI / 2; tip.position.x = 0.24; pen.add(tip);
   const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.026, 0.1, 24), P.penCap ?? P.pen); cap.rotation.z = PI / 2; cap.position.x = -0.17; pen.add(cap);}
  const cal = new THREE.Group(); cal.position.set(-1.35, 0, -2.85); cal.rotation.set(P.calTilt ?? -0.25, 0.14, 0); root.add(cal);
  const ct = canvasTex(700, 820, calDraw(P.calC));
  const cb = new THREE.Mesh(rbox(0.78, 0.92, 0.22, 0.03), P.calBody); cb.position.y = 0.46; cb.castShadow = cb.receiveShadow = true; cal.add(cb);
  const cf = new THREE.Mesh(new THREE.PlaneGeometry(0.74, 0.87), P.calMat(ct)); cf.position.set(0, 0.46, 0.111); cal.add(cf);
  // Beschriftung am Boden vor den Blöcken
  for (const [s, x] of [['AfD · 39', 1.35], ['Andere Fraktionen · 44', -1.35]]) {
    const t = canvasTex(1024, 128, labelDraw(s, P.labelCol)); const m = new THREE.Mesh(new THREE.PlaneGeometry(1.5, 0.19), P.labelMat(t));
    m.rotation.x = -PI / 2; m.position.set(x, 0.004, 0.62); m.userData.noEdge = true; root.add(m);}
  const pts = boxPts(-2.35, 2.35, 0, 1.95, -3.25, 0.85);
  return {root, seats, board, cal, pen, pts};}
