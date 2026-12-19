// Schreibtisch in der Ausländerbehörde, Szene „Duldung“ (44,6–50,4 s). Wunsch vom 19.12.2026: Tisch detaillierter,
// Stempel komplett neu, Sachbearbeiterin deutlich besser und detaillierter.
// Maßstab wie in der Halle (1 Einheit ≈ 5 m). Möbel und Figur sind maßstäblich, die kleinen Dinge, um die es geht
// (Duldung, Stempel, Stempelkissen, Pass), sind zur Lesbarkeit etwa 1,5-fach vergrößert.
// makeDesk(env) baut Tisch, Bürostuhl, Sachbearbeiterin und Requisiten in env.HALL und gibt {update(v), PASS_P} zurück.
// Ablauf: Der Stempel steht im offenen Stempelkissen, die rechte Hand der Sachbearbeiterin hält ihn (Zwei-Gelenk-IK am Arm
// J.shL/J.elL der Figur, Faust um den Griff). Ab 45,15 s hebt sie ihn an, 45,85 s Aufsetzen auf der Duldung („ausgesetzt“
// 45,79 s), kurzes Andrücken bis 46,08 s, dann flach seitwärts vom Blatt (≈46,5 s frei) und 47,05 s zurück im Kissen. Der blaue Abdruck „AUSGESETZT“ liegt unter dem
// Stempelfuß und ist erst nach dem Abheben zu sehen. Ab TM.pass zeichnet sich neben der Duldung der rote gestrichelte Pass-Umriss,
// die Sachbearbeiterin schaut dorthin und bei TM.herkunft auf ihren Bildschirm.
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

export function makeDesk(env) {
  const {THREE, HALL, V3, add, grp, rbox, std, tex, makeHuman, RED, PI, DESK, DTOP, DOC_P, TM, clamp, seg, eio, eo} = env;
  const sm = u => u * u * (3 - 2 * u), lerp = (a, b, k) => a + (b - a) * k;
  const rng = seed => {let s = seed * 9301 + 49297; return () => (s = (s * 16807) % 2147483647) / 2147483647;};
  const MC = new Map(), M = (c, r = 0.6, o = {}) => {const k = c + r + JSON.stringify(o); if (!MC.has(k)) MC.set(k, std(c, {roughness: r, ...o})); return MC.get(k);};
  const D = grp(HALL, DESK.x, 0, DESK.z);   // alles in Tisch-Koordinaten: x nach rechts, z zum Besucher (Kamera), Sachbearbeiterin bei −z
  const cyl = (r0, r1, h, s = 16) => new THREE.CylinderGeometry(r0, r1, h, s);
  const nb = g => (g.index ? g.toNonIndexed() : g);
  const tube = (pts, r, seg = 40) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => V3(...p))), seg, r, 6, false);

  const FRAME = M('#3a3d45', 0.42, {metalness: 0.4}), ALU = M('#cdd0d5', 0.28, {metalness: 0.85}), CHROME = M('#e6e8ec', 0.14, {metalness: 1});
  const BLACK = M('#1d1e22', 0.5), PLAST = M('#2b2d33', 0.4), WHITE = M('#f3f1ec', 0.45);

  // ---------- Maße ----------
  const DW = 0.38, DD = 0.17, DZ0 = -0.035, DZ1 = DZ0 + DD, DZC = (DZ0 + DZ1) / 2, TT = 0.0055, UNDER = DTOP - TT, LX = DW / 2 - 0.018;
  const DOC = {x: DOC_P.x - DESK.x, z: DOC_P.z - DESK.z, yaw: 0.06, w: 0.06, h: 0.0848, y: DTOP + 0.0004};
  const IMP = {u: 0.385, v: 0.74, ang: -0.07};   // Abdruck auf der Duldung (Bildkoordinaten von oben links) und Drehung gegen das Blatt
  const FOOT = {w: 0.035, d: 0.0128};            // Gummiplatte des Stempels
  const PAD = {x: -0.088, z: 0.002, yaw: 0.0};   // Stempelkissen
  const PASS = {x: 0.07, z: 0.045, yaw: -0.08, w: 0.03, h: 0.0412};
  const CLX = -0.022, CLZ = -0.079;              // Sachbearbeiterin (Becken)
  const docToDesk = (lx, lz) => V3(DOC.x + lx * Math.cos(DOC.yaw) + lz * Math.sin(DOC.yaw), DOC.y, DOC.z - lx * Math.sin(DOC.yaw) + lz * Math.cos(DOC.yaw));

  // ---------- Texturen ----------
  const woodTex = tex(1024, 512, (g, w, h) => {const R = rng(17); g.fillStyle = '#dcc39e'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 30; i++) {const y = R() * h, th = 6 + R() * 34; g.fillStyle = R() < 0.5 ? `rgba(168,126,80,${0.04 + R() * 0.06})` : `rgba(240,222,190,${0.05 + R() * 0.07})`; g.fillRect(0, y, w, th);}
    for (let i = 0; i < 260; i++) {const y0 = R() * h, a = 1 + R() * 5, f = 0.002 + R() * 0.006, ph = R() * 6; g.strokeStyle = `rgba(138,96,56,${0.04 + R() * 0.11})`; g.lineWidth = 0.5 + R() * 1.4; g.beginPath();
      for (let x = 0; x <= w; x += 16) {const y = y0 + a * Math.sin(x * f + ph) + 2 * Math.sin(x * 0.0007 + i); if (x) g.lineTo(x, y); else g.moveTo(x, y);} g.stroke();}
    for (let i = 0; i < 3000; i++) {g.fillStyle = `rgba(120,84,50,${0.05 + R() * 0.1})`; g.fillRect(R() * w, R() * h, 1 + R() * 4, 0.8);}});
  woodTex.wrapS = woodTex.wrapT = THREE.RepeatWrapping; woodTex.repeat.set(1 / DW, 1 / DD); woodTex.offset.set(0.5, 0.5);

  // Stempelabdruck „AUSGESETZT“ (leicht unregelmäßige Farbe), wird in die Duldung gezeichnet
  const INK = '#2a3f9c';
  function stampArt(pxu, imperfect) {const w = Math.round(FOOT.w * 0.955 * pxu), h = Math.round(FOOT.d * 0.9 * pxu), pad = 24, c = document.createElement('canvas');
    c.width = w + 2 * pad; c.height = h + 2 * pad; const g = c.getContext('2d'); g.translate(pad, pad);
    g.strokeStyle = g.fillStyle = INK; g.lineWidth = h * 0.06; g.beginPath(); g.roundRect(g.lineWidth / 2, g.lineWidth / 2, w - g.lineWidth, h - g.lineWidth, h * 0.12); g.stroke();
    const ins = h * 0.12; g.lineWidth = h * 0.018; g.beginPath(); g.roundRect(ins, ins, w - 2 * ins, h - 2 * ins, h * 0.06); g.stroke();
    let fs = h * 0.5; g.font = `800 ${fs}px "Inter Tight"`; const tw = g.measureText('AUSGESETZT').width; if (tw > w * 0.84) {fs *= w * 0.84 / tw; g.font = `800 ${fs}px "Inter Tight"`;}
    g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('AUSGESETZT', w / 2, h * 0.6);
    g.font = `600 ${h * 0.13}px Poppins`; g.fillText('ABSCHIEBUNG  ·  § 60a AUFENTHG', w / 2, h * 0.81);
    if (imperfect) {const R = rng(5); g.globalCompositeOperation = 'destination-out';
      for (let i = 0; i < w * h / 260; i++) {g.globalAlpha = 0.35 + R() * 0.65; g.beginPath(); g.arc(R() * w, R() * h, 0.4 + R() * 1.6 * (pxu / 17000), 0, 7); g.fill();}
      for (let i = 0; i < 14; i++) {g.globalAlpha = 0.08 + R() * 0.14; g.beginPath(); g.ellipse(R() * w, R() * h, w * (0.04 + R() * 0.1), h * (0.08 + R() * 0.2), R() * 3, 0, 7); g.fill();}
      const gr = g.createLinearGradient(0, 0, w, h * 0.3); gr.addColorStop(0, 'rgba(0,0,0,0.38)'); gr.addColorStop(0.35, 'rgba(0,0,0,0.05)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
      g.globalAlpha = 1; g.fillStyle = gr; g.fillRect(-pad, -pad, w + 2 * pad, h + 2 * pad); g.globalCompositeOperation = 'source-over';}
    return c;}

  // Duldung: einmal ohne, einmal mit Abdruck (Wechsel beim Aufsetzen, dann liegt der Stempelfuß genau darüber)
  const DTW = 1024, DTH = 1448, PXU = DTW / DOC.w;
  function drawDoc(g, w, h, stamped) {const R = rng(9);
    g.fillStyle = '#fbfaf6'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 2500; i++) {g.fillStyle = `rgba(150,140,120,${0.02 + R() * 0.04})`; g.fillRect(R() * w, R() * h, 1.5, 1.5);}
    g.fillStyle = '#8b877f'; g.font = '500 25px Poppins'; g.fillText('Ausländerbehörde', 72, 74); g.textAlign = 'right'; g.font = '400 22px Poppins'; g.fillText('Az. 2.14 – 0473/26', w - 72, 74); g.textAlign = 'left';
    g.fillStyle = '#26272c'; g.font = '600 35px Poppins'; g.fillText('Bescheinigung über die Aussetzung', 70, 156); g.fillText('der Abschiebung', 70, 200);
    g.font = '800 150px "Inter Tight"'; g.fillText('DULDUNG', 62, 362);
    g.fillStyle = '#77736b'; g.font = '500 26px Poppins'; g.fillText('nach § 60a Abs. 4 Aufenthaltsgesetz', 72, 414);
    g.fillStyle = '#d9d5cd'; g.fillRect(70, 446, w - 140, 3);
    // Lichtbild ohne Gesicht
    g.fillStyle = '#dedbd4'; g.fillRect(72, 478, 250, 318); g.fillStyle = '#bdb8af'; g.beginPath(); g.ellipse(197, 600, 58, 70, 0, 0, 7); g.fill();
    g.beginPath(); g.ellipse(197, 800, 112, 118, 0, PI, 0); g.fill(); g.fillStyle = '#c9c5bd'; g.fillRect(72, 478, 250, 6);
    g.strokeStyle = '#c8c4bb'; g.lineWidth = 2; g.strokeRect(72, 478, 250, 318);
    // Felder
    ['Familienname', 'Vorname', 'Geburtsdatum', 'Staatsangehörigkeit', 'Gültig bis'].forEach((l, i) => {const y = 494 + i * 63;
      g.fillStyle = '#928e86'; g.font = '500 21px Poppins'; g.fillText(l, 364, y + 18); g.fillStyle = '#c6c2ba'; g.fillRect(364, y + 30, [330, 250, 190, 290, 170][i], 18);});
    // Text
    g.fillStyle = '#cfcbc3'; for (let i = 0; i < 9; i++) g.fillRect(72, 852 + i * 40, [880, 846, 870, 610, 880, 820, 860, 700, 420][i], 15);
    // Ort, Datum und Unterschrift
    g.fillStyle = '#928e86'; g.font = '500 20px Poppins'; g.fillText('Ort, Datum', 72, 1316); g.fillText('Unterschrift', 560, 1316);
    g.fillStyle = '#c6c2ba'; g.fillRect(72, 1262, 260, 16); g.fillRect(72, 1290, 400, 2); g.fillRect(560, 1290, 392, 2);
    g.strokeStyle = 'rgba(28,36,78,0.85)'; g.lineWidth = 3.5; g.lineCap = 'round'; g.beginPath(); g.moveTo(590, 1280);
    for (let k = 0; k <= 60; k++) {const t = k / 60; g.lineTo(590 + t * 300, 1268 - 22 * Math.sin(t * 15) * (1 - t * 0.6) - 10 * t);} g.stroke();
    g.fillStyle = '#b5b1a9'; g.font = '400 17px Poppins'; g.fillText('Diese Bescheinigung ist kein Aufenthaltstitel.', 72, 1392);
    if (stamped) {const art = stampArt(PXU, true); g.save(); g.translate(IMP.u * w, IMP.v * h); g.rotate(-IMP.ang); g.globalAlpha = 0.9; g.globalCompositeOperation = 'multiply'; g.filter = 'blur(0.7px)';
      g.drawImage(art, -art.width / 2, -art.height / 2); g.restore();}}
  const docA = tex(DTW, DTH, (g, w, h) => drawDoc(g, w, h, false)), docB = tex(DTW, DTH, (g, w, h) => drawDoc(g, w, h, true));

  // ---------- Tisch ----------
  {const bev = 0.0007, hw = DW / 2 - bev, hd = DD / 2 - bev, r = 0.012, s = new THREE.Shape();
    s.moveTo(-hw + r, -hd); s.lineTo(hw - r, -hd); s.absarc(hw - r, -hd + r, r, -PI / 2, 0); s.lineTo(hw, hd - r); s.absarc(hw - r, hd - r, r, 0, PI / 2);
    s.lineTo(-hw + r, hd); s.absarc(-hw + r, hd - r, r, PI / 2, PI); s.lineTo(-hw, -hd + r); s.absarc(-hw + r, -hd + r, r, PI, PI * 1.5);
    const g = new THREE.ExtrudeGeometry(s, {depth: TT - 2 * bev, bevelEnabled: true, bevelThickness: bev, bevelSize: bev, bevelSegments: 2, curveSegments: 6});
    g.rotateX(-PI / 2); g.translate(0, DTOP - TT + bev, DZC);
    add(D, g, [M('#ffffff', 0.46, {map: woodTex}), M('#b88f66', 0.5)]);}   // Eiche, Kante in dunklerer Massivholz-Umleimer
  // T-Füße aus Stahl, Längsträger, Querträger
  for (const sx of [-1, 1]) {const x = sx * LX;
    add(D, rbox(0.009, 0.005, DD - 0.022, 0.0016), FRAME, x, 0.0035, DZC);
    for (const dz of [-1, 1]) add(D, cyl(0.0024, 0.0026, 0.001, 14), BLACK, x, 0.0005, DZC + dz * (DD / 2 - 0.016));
    add(D, rbox(0.009, UNDER - 0.006 - 0.004, 0.02, 0.0016), FRAME, x, (0.006 + UNDER - 0.004) / 2, DZC);
    add(D, rbox(0.009, 0.004, DD - 0.018, 0.0012), FRAME, x, UNDER - 0.002, DZC);
    add(D, rbox(0.004, 0.012, 0.044, 0.001), FRAME, x - sx * 0.0058, 0.118, DZ1 - 0.048);}   // Halter der Sichtblende
  add(D, rbox(2 * LX, 0.006, 0.008, 0.0016), FRAME, 0, UNDER - 0.003, DZC + 0.022);
  // Sichtblende aus Filz zum Besucher, unten offen
  {const fh = UNDER - 0.004 - 0.07, felt = tex(512, 128, (g, w, h) => {const R = rng(23); g.fillStyle = '#c3ccd5'; g.fillRect(0, 0, w, h); for (let i = 0; i < 6000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(255,255,255,0.1)' : 'rgba(60,70,90,0.08)'; g.fillRect(R() * w, R() * h, 1, 1);}});
    add(D, rbox(2 * LX - 0.012, fh, 0.003, 0.0012), M('#ffffff', 0.95, {map: felt}), 0, 0.07 + fh / 2, DZ1 - 0.024);}
  // Kabelwanne unter der Platte, Kabeldurchlass in der Platte
  {const TX = 0.05, TL = 0.25, TZ = 0.097; add(D, new THREE.BoxGeometry(TL, 0.001, 0.02), FRAME, TX, UNDER - 0.0155, TZ);
    for (const dz of [-0.0095, 0.0095]) add(D, new THREE.BoxGeometry(TL, 0.015, 0.001), FRAME, TX, UNDER - 0.0075, TZ + dz);
    for (const [dz, c] of [[-0.005, '#25262a'], [0.0, '#3c3e44'], [0.005, '#e9e6df']]) add(D, cyl(0.0011, 0.0011, TL - 0.012, 8), M(c, 0.6), TX, UNDER - 0.0138, TZ + dz).rotation.z = PI / 2;
    add(D, cyl(0.0068, 0.0068, 0.0005, 28), PLAST, 0.172, DTOP + 0.00025, TZ + 0.003, false); add(D, cyl(0.0048, 0.0048, 0.0005, 24), M('#121316', 0.95), 0.172, DTOP + 0.0004, TZ + 0.003, false);}
  // Rollcontainer unter der rechten Tischseite, Schubladen zur Sachbearbeiterin
  {const P = grp(D, 0.112, 0, 0.03), w = 0.078, d = 0.104, h = 0.104, y0 = 0.01;
    add(P, rbox(w, h, d, 0.0022), WHITE, 0, y0 + h / 2, 0);
    add(P, rbox(w + 0.002, 0.003, d + 0.002, 0.0012), M('#c9a77f', 0.5), 0, y0 + h + 0.0015, 0);
    let y = y0 + h - 0.003;
    for (const fh of [0.022, 0.039, 0.039]) {const cy = y - fh / 2 - 0.0004; add(P, rbox(w - 0.004, fh - 0.0016, 0.0024, 0.0009), M('#f7f6f2', 0.4), 0, cy, -d / 2 - 0.0011);
      add(P, rbox(0.028, 0.0018, 0.0016, 0.0007), ALU, 0, cy + fh * 0.22, -d / 2 - 0.0042); for (const sx of [-1, 1]) add(P, rbox(0.0016, 0.0016, 0.0026, 0.0006), ALU, sx * 0.012, cy + fh * 0.22, -d / 2 - 0.0028);
      y -= fh;}
    add(P, cyl(0.0019, 0.0019, 0.0012, 14), ALU, w / 2 - 0.009, y0 + h - 0.01, -d / 2 - 0.0028).rotation.x = PI / 2;
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) {add(P, cyl(0.0042, 0.0042, 0.0028, 16), BLACK, sx * (w / 2 - 0.01), 0.0042, sz * (d / 2 - 0.012)).rotation.z = PI / 2;
      add(P, rbox(0.004, 0.003, 0.006, 0.001), PLAST, sx * (w / 2 - 0.01), 0.0088, sz * (d / 2 - 0.012));}}

  // ---------- Duldung und Pass-Umriss ----------
  const docMat = new THREE.MeshStandardMaterial({map: docA, roughness: 0.82, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2});
  {const g = grp(D, DOC.x, DOC.y, DOC.z); g.rotation.y = DOC.yaw; add(g, new THREE.PlaneGeometry(DOC.w, DOC.h), docMat, 0, 0, 0, false).rotation.x = -PI / 2;}
  const PASS_DASH = (() => {const r = 0.0035, hw = PASS.w / 2, hh = PASS.h / 2, pts = [];
    const arc = (cx, cz, a0) => {for (let k = 0; k <= 6; k++) {const a = a0 + k / 6 * PI / 2; pts.push([cx + r * Math.cos(a), cz + r * Math.sin(a)]);}};
    arc(hw - r, -hh + r, -PI / 2); arc(hw - r, hh - r, 0); arc(-hw + r, hh - r, PI / 2); arc(-hw + r, -hh + r, PI); pts.push(pts[0]);
    const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
    const L = cum[cum.length - 1], n = Math.round(L / 0.0066), at = s => {let i = 1; while (i < pts.length - 1 && cum[i] < s) i++; const u = (s - cum[i - 1]) / (cum[i] - cum[i - 1]); return [lerp(pts[i - 1][0], pts[i][0], u), lerp(pts[i - 1][1], pts[i][1], u)];};
    const mat = new THREE.MeshStandardMaterial({color: RED, roughness: 0.55, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4});
    const m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.00022, 0.00125), mat, n); m.castShadow = false; m.receiveShadow = true; m.frustumCulled = false;
    const G = grp(D, PASS.x, DTOP + 0.00011, PASS.z); G.rotation.y = PASS.yaw; G.add(m);
    const items = []; for (let k = 0; k < n; k++) {const s0 = k * L / n, a = at(s0), b = at(s0 + 0.0001), c = at(s0 + L / n * 0.58); items.push({a, ang: Math.atan2(-(b[1] - a[1]), b[0] - a[0]), len: Math.hypot(c[0] - a[0], c[1] - a[1])});}
    const lt = tex(256, 128, (g, w, h) => {g.clearRect(0, 0, w, h); g.fillStyle = RED; g.font = '700 64px Poppins'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('PASS', w / 2, h / 2 + 3);});
    const lm = new THREE.MeshStandardMaterial({map: lt, transparent: true, opacity: 0, roughness: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4});
    const lbl = new THREE.Mesh(new THREE.PlaneGeometry(0.018, 0.009), lm); lbl.rotation.x = -PI / 2; lbl.position.y = 0.0001; lbl.receiveShadow = true; G.add(lbl);
    const fm = new THREE.MeshStandardMaterial({color: RED, transparent: true, opacity: 0, roughness: 0.7, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2});
    const fill = new THREE.Mesh(new THREE.PlaneGeometry(PASS.w - 0.002, PASS.h - 0.002), fm); fill.rotation.x = -PI / 2; fill.position.y = 0.00005; G.add(fill);
    return {m, items, n, lm, fm, G};})();
  const _mq = new THREE.Matrix4(), _mr = new THREE.Matrix4(), _ms = new THREE.Matrix4(), Z0 = new THREE.Matrix4().makeScale(0, 0, 0);
  function passAt(v) {const k = eio(seg(v, TM.pass - 0.12, TM.pass + 0.5)), P = PASS_DASH;
    P.items.forEach((it, i) => {const f = clamp(k * P.n - i); if (f <= 0) {P.m.setMatrixAt(i, Z0); return;} const l = it.len * f;
      _mq.makeTranslation(it.a[0], 0, it.a[1]).multiply(_mr.makeRotationY(it.ang)).multiply(_ms.makeTranslation(l / 2, 0, 0)).multiply(_ms.clone().makeScale(l, 1, 1)); P.m.setMatrixAt(i, _mq);});
    P.m.instanceMatrix.needsUpdate = true; P.lm.opacity = eo(seg(v, TM.pass + 0.2, TM.pass + 0.55)); P.fm.opacity = 0.07 * eo(seg(v, TM.pass + 0.1, TM.pass + 0.6)); P.G.visible = k > 0;}

  // ---------- Stempelkissen: Blechdose, Deckel nach vorn aufgeklappt ----------
  const PADW = 0.05, PADD = 0.032, PADH = 0.0036, FELTY = DTOP + 0.003;
  {const P = grp(D, PAD.x, DTOP, PAD.z); P.rotation.y = PAD.yaw; const tin = M('#2a2e38', 0.38, {metalness: 0.45}), inner = M('#8d929b', 0.35, {metalness: 0.7});
    add(P, rbox(PADW, 0.0012, PADD, 0.0005), tin, 0, 0.0006, 0);
    for (const sz of [-1, 1]) add(P, rbox(PADW, PADH, 0.0012, 0.0005), tin, 0, PADH / 2, sz * (PADD / 2 - 0.0006));
    for (const sx of [-1, 1]) add(P, rbox(0.0012, PADH, PADD, 0.0005), tin, sx * (PADW / 2 - 0.0006), PADH / 2, 0);
    const feltT = tex(256, 160, (g, w, h) => {const R = rng(41); g.fillStyle = '#28306a'; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) {g.fillStyle = R() < 0.5 ? 'rgba(120,130,210,0.10)' : 'rgba(8,10,30,0.16)'; g.fillRect(R() * w, R() * h, 1 + R(), 1);}
      const gr = g.createRadialGradient(w / 2, h / 2, 10, w / 2, h / 2, w * 0.45); gr.addColorStop(0, 'rgba(10,14,46,0.32)'); gr.addColorStop(1, 'rgba(10,14,46,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
    add(P, new THREE.BoxGeometry(PADW - 0.0026, FELTY - DTOP - 0.0012, PADD - 0.0026), M('#ffffff', 0.98, {map: feltT}), 0, 0.0012 + (FELTY - DTOP - 0.0012) / 2, 0, false);
    // Deckel: Scharnier an der Vorderkante, Innenseite (Blech) zeigt nach oben, Außenkante liegt auf dem Tisch
    const L = grp(P, 0, PADH, PADD / 2); L.rotation.x = Math.asin((PADH - 0.0002) / (PADD + 0.001));
    add(L, rbox(PADW, 0.0008, PADD + 0.001, 0.0004), tin, 0, -0.0004, (PADD + 0.001) / 2);
    add(L, new THREE.BoxGeometry(PADW - 0.003, 0.0002, PADD - 0.002), inner, 0, 0.0001, (PADD + 0.001) / 2, false);
    for (const sx of [-1, 1]) add(L, rbox(0.0009, 0.0018, PADD + 0.001, 0.0004), tin, sx * (PADW / 2 - 0.00045), 0.0009, (PADD + 0.001) / 2);
    add(L, rbox(PADW, 0.0018, 0.0009, 0.0004), tin, 0, 0.0009, PADD + 0.0006);
    add(P, cyl(0.0007, 0.0007, PADW * 0.9, 8), tin, 0, PADH, PADD / 2).rotation.z = PI / 2;}

  // ---------- Stempel: Gummiplatte, Schaum, Holzsockel mit Index, Metallring, gedrechselter Griff mit Knauf ----------
  const STAMP = grp(D), WALNUT = new THREE.MeshPhysicalMaterial({color: '#87573a', roughness: 0.36, clearcoat: 0.5, clearcoatRoughness: 0.35});
  const BLOCK_TOP = 0.0062, GRIP_Y = BLOCK_TOP + 0.0016 + 0.0118;
  {add(STAMP, rbox(FOOT.w, 0.0008, FOOT.d, 0.00025), M('#2f2b2b', 0.85), 0, 0.0004, 0);
    add(STAMP, rbox(FOOT.w + 0.0003, 0.0008, FOOT.d + 0.0003, 0.00025), M('#8f9196', 0.9), 0, 0.0012, 0);
    add(STAMP, rbox(FOOT.w + 0.0015, BLOCK_TOP - 0.0016, FOOT.d + 0.0015, 0.0009), WALNUT, 0, 0.0016 + (BLOCK_TOP - 0.0016) / 2, 0);
    const idx = document.createElement('canvas'); idx.width = 640; idx.height = 240; {const g = idx.getContext('2d'); g.fillStyle = '#f7f4ec'; g.fillRect(0, 0, 640, 240);
      const art = stampArt(640 / (FOOT.w * 0.955) * 0.86, false); g.drawImage(art, (640 - art.width) / 2, (240 - art.height) / 2);}
    const it = new THREE.CanvasTexture(idx); it.colorSpace = THREE.SRGBColorSpace; it.anisotropy = 16;
    add(STAMP, new THREE.PlaneGeometry(FOOT.w - 0.0012, FOOT.d - 0.0016), M('#ffffff', 0.7, {map: it, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2}), 0, BLOCK_TOP + 0.00004, 0, false).rotation.x = -PI / 2;
    add(STAMP, cyl(0.0046, 0.0049, 0.0016, 28), ALU, 0, BLOCK_TOP + 0.0008, 0);
    const prof = [[0.0, 0.0038], [0.0008, 0.0036], [0.0028, 0.0029], [0.0055, 0.0029], [0.009, 0.0033], [0.0135, 0.0036], [0.0175, 0.0034], [0.02, 0.0028], [0.0215, 0.0025],
      [0.0225, 0.0031], [0.0245, 0.0045], [0.0272, 0.0053], [0.03, 0.005], [0.0322, 0.0038], [0.0336, 0.0019], [0.0341, 0.0]];
    add(STAMP, new THREE.LatheGeometry(prof.map(([y, r]) => new THREE.Vector2(r, y)), 32), WALNUT, 0, BLOCK_TOP + 0.0016, 0);}

  // ---------- Bürostuhl und Sachbearbeiterin ----------
  const hum = makeHuman({seed: 611, top: '#5b7895', pants: '#2a2f3a', hairStyle: 'bun', garment: 'blazer', fem: true, pose: 'sit'}), J = hum.J;
  D.add(hum.g); hum.g.position.set(CLX, 0, CLZ); hum.g.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true;}});
  J.head.rotation.order = 'YXZ';
  const box3 = new THREE.Box3(), sc3 = new THREE.Vector3();
  D.updateMatrixWorld(true); hum.g.updateMatrixWorld(true);
  {box3.makeEmpty(); for (const a of [J.ankL, J.ankR]) box3.expandByObject(a); hum.g.position.y += 0.0004 - (box3.min.y - D.position.y);}   // Schuhsohlen auf dem Boden
  hum.g.updateMatrixWorld(true); J.torso.getWorldScale(sc3); const HS = sc3.x;   // Weltmaßstab der Figur (0,2)
  const hipW = J.hipL.getWorldPosition(V3(0, 0, 0)), thigh = J.hipL.children.find(o => o.isMesh);
  const thighR = 0.079 * HS;   // Radius des Oberschenkels (die neue Oberschenkelform ist oben breiter, der Sitz soll trotzdem anliegen)
  const SEATY = hipW.y - thighR + 0.0015;   // Sitzpolster gibt ein wenig nach
  {const C = grp(D, CLX, 0, CLZ - 0.003), fab = M('#3d4451', 0.92);
    // Sitz und Schale
    add(C, rbox(0.098, 0.013, 0.092, 0.0055), fab, 0, SEATY - 0.0065, 0.012);
    add(C, rbox(0.092, 0.004, 0.086, 0.0016), PLAST, 0, SEATY - 0.0145, 0.012);
    add(C, rbox(0.046, 0.008, 0.044, 0.002), BLACK, 0, SEATY - 0.0205, 0.006);
    add(C, rbox(0.004, 0.004, 0.03, 0.0012), BLACK, 0.026, SEATY - 0.022, 0.0).rotation.y = 0.25;   // Hebel
    // Gasfeder und Fußkreuz mit Doppelrollen
    add(C, cyl(0.0029, 0.0029, SEATY - 0.0245 - 0.044, 18), CHROME, 0, (SEATY - 0.0245 + 0.044) / 2, 0);
    add(C, cyl(0.0047, 0.0056, 0.034, 20), PLAST, 0, 0.0305, 0);
    add(C, cyl(0.0085, 0.0095, 0.0075, 24), ALU, 0, 0.0145, 0);
    for (let k = 0; k < 5; k++) {const a = PI + k * 2 * PI / 5, L = grp(C, 0, 0.0145, 0); L.rotation.y = a - PI / 2;
      const leg = add(L, rbox(0.058, 0.0052, 0.0085, 0.0019), ALU, 0.033, -0.0018, 0); leg.rotation.z = -0.07;
      const cs = grp(L, 0.06, 0, 0); cs.rotation.y = 0.6 * Math.sin(k * 2.3);
      add(cs, cyl(0.0012, 0.0012, 0.004, 8), CHROME, 0, -0.0045, 0);
      add(cs, rbox(0.0062, 0.0024, 0.0082, 0.0011), PLAST, 0, -0.0072, -0.0012);
      for (const dx of [-0.0021, 0.0021]) add(cs, cyl(0.0041, 0.0041, 0.0017, 16), BLACK, dx, -0.0145 + 0.0041, -0.0018).rotation.z = PI / 2;}
    // Rücken: Träger und gepolsterte Lehne
    add(C, rbox(0.014, 0.005, 0.048, 0.0016), BLACK, 0, SEATY - 0.02, -0.032);
    const sp = add(C, rbox(0.016, 0.09, 0.005, 0.0018), BLACK, 0, SEATY + 0.02, -0.0565); sp.rotation.x = -0.1;
    const bs = new THREE.Shape(), bw = 0.044, bh = 0.052, br = 0.018; bs.moveTo(-bw + br, -bh); bs.lineTo(bw - br, -bh); bs.quadraticCurveTo(bw, -bh, bw, -bh + br); bs.lineTo(bw, bh - br); bs.quadraticCurveTo(bw, bh, bw - br, bh);
    bs.lineTo(-bw + br, bh); bs.quadraticCurveTo(-bw, bh, -bw, bh - br); bs.lineTo(-bw, -bh + br); bs.quadraticCurveTo(-bw, -bh, -bw + br, -bh);
    const bg = new THREE.ExtrudeGeometry(bs, {depth: 0.006, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelSegments: 3, curveSegments: 8}); bg.translate(0, 0, -0.003);
    const back = add(C, bg, fab, 0, SEATY + 0.083, -0.044); back.rotation.x = -0.1;
    add(C, rbox(0.084, 0.094, 0.004, 0.003), PLAST, 0, SEATY + 0.083, -0.052).rotation.x = -0.1;
    // Armlehnen
    for (const sx of [-1, 1]) {add(C, rbox(0.006, 0.006, 0.03, 0.0016), BLACK, sx * 0.04, SEATY - 0.02, 0.004);
      add(C, rbox(0.006, 0.046, 0.012, 0.002), BLACK, sx * 0.0545, SEATY + 0.006, -0.002);
      add(C, rbox(0.014, 0.006, 0.05, 0.0028), M('#26282d', 0.7), sx * 0.0545, SEATY + 0.031, 0.002);}}

  // Faust um den Stempelgriff (ersetzt an diesem Arm die flache Hand der Figur); Griffachse = lokale x-Achse durch FIST_H
  const FIST_H = V3(0, -0.068, 0.012);
  {const hm = J.handL.children.find(o => o.isMesh), ca = hm && hm.geometry.attributes.color;   // Hautfarbe aus der Figur (Vertex-Farben oder Material)
    const skin = hm && !hm.material.vertexColors ? hm.material : new THREE.MeshStandardMaterial({color: ca ? new THREE.Color().setRGB(ca.getX(0), ca.getY(0), ca.getZ(0)) : new THREE.Color('#b07a58'), roughness: 0.74});
    J.handL.children.forEach(o => {if (o.isMesh) o.visible = false;});
    const S = (sx, sy, sz, x, y, z) => nb(new THREE.SphereGeometry(1, 18, 12).scale(sx, sy, sz).translate(x, y, z));
    const parts = [S(0.038, 0.052, 0.025, 0, -0.028, 0.0), S(0.045, 0.04, 0.036, 0, -0.066, 0.011)];
    for (let i = 0; i < 4; i++) parts.push(S(0.0108, 0.0125, 0.031, -0.0315 + i * 0.021, -0.087, 0.014 - 0.002 * Math.abs(i - 1.5)));   // eingerollte Finger
    const th = nb(new THREE.CapsuleGeometry(0.0118, 0.038, 4, 10)); th.rotateX(PI / 2 - 0.35); th.translate(0.041, -0.058, 0.026); parts.push(th);   // Daumen oben über dem Zeigefinger
    const fist = new THREE.Mesh(mergeGeometries(parts.map(g => {for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k); return g;})), skin);
    fist.castShadow = true; fist.receiveShadow = true; J.handL.add(fist);}

  // ---------- Requisiten ----------
  // Monitor (Rückseite zum Besucher), zur Sachbearbeiterin gedreht
  {const Mo = grp(D, 0.146, DTOP, 0.062); Mo.rotation.y = 0.82; const silver = M('#d9dce0', 0.34, {metalness: 0.6});
    const ui = tex(512, 300, (g, w, h) => {g.fillStyle = '#eef1f5'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f4a72'; g.fillRect(0, 0, w, 30); g.fillStyle = '#dfe5ec'; g.fillRect(0, 30, 110, h - 30);
      g.fillStyle = '#ffffff'; g.fillRect(130, 50, 360, 230); g.fillStyle = '#c9d2dc'; for (let i = 0; i < 6; i++) {g.fillRect(150, 70 + i * 34, 90, 10); g.fillRect(260, 66 + i * 34, 200, 18);}
      g.fillStyle = '#6f9fd8'; g.fillRect(380, 250, 90, 20);});
    add(Mo, rbox(0.094, 0.057, 0.0024, 0.0011), BLACK, 0, 0.053, 0);
    add(Mo, new THREE.PlaneGeometry(0.0905, 0.0535), new THREE.MeshStandardMaterial({map: ui, emissive: '#ffffff', emissiveMap: ui, emissiveIntensity: 0.45, roughness: 0.25}), 0, 0.0535, -0.00125, false).rotation.y = PI;
    add(Mo, rbox(0.066, 0.04, 0.0065, 0.0028), silver, 0, 0.052, 0.0038);
    const st = add(Mo, rbox(0.016, 0.05, 0.0038, 0.0014), silver, 0, 0.027, 0.0105); st.rotation.x = -0.16;
    add(Mo, rbox(0.044, 0.0014, 0.03, 0.0007), silver, 0, 0.0007, 0.009);
    add(Mo, cyl(0.0036, 0.0036, 0.0005, 18), M('#3a3d44', 0.5), 0, 0.04, 0.0107, false).rotation.x = PI / 2 - 0.16;   // Kabelöffnung im Fuß
    const tag = tex(128, 64, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); g.fillStyle = '#1d1e22'; for (let x = 10; x < 118; x += 3 + (x * 7 % 5)) g.fillRect(x, 10, 1 + (x * 3 % 3), 30); g.font = '600 13px Poppins'; g.fillText('INV 26-0418', 12, 56);});
    add(Mo, new THREE.PlaneGeometry(0.011, 0.0055), M('#ffffff', 0.6, {map: tag}), 0.018, 0.062, 0.0071, false);
    Mo.updateMatrix(); const mp = (x, y, z) => V3(x, y, z).applyMatrix4(Mo.matrix).toArray(), cp = mp(0, 0.012, 0.0135);
    add(D, tube([cp, mp(0, 0.006, 0.02), mp(0.001, 0.0012, 0.03), [0.171, DTOP + 0.0009, 0.094], [0.172, DTOP + 0.0004, 0.1], [0.172, DTOP - 0.003, 0.1]], 0.0009), M('#2a2b2f', 0.55));}
  // Tastatur (kompakt, Tasten als Raster), zur Sachbearbeiterin gedreht
  {const K = grp(D, 0.08, DTOP + 0.0013, -0.006); K.rotation.set(-0.035, 0.3, 0, 'YXZ'); const kw = 0.074, kd = 0.0275;
    add(K, rbox(kw, 0.0026, kd, 0.0011), M('#d6d6d3', 0.5), 0, 0.0005, 0);
    const keys = [], P = 0.00485, kg = new THREE.BoxGeometry(P - 0.0008, 0.0012, P - 0.0008);
    for (let r = 0; r < 4; r++) for (let c = 0; c < 14; c++) keys.push([(c - 6.5) * P + (r % 2) * 0.0012 - 0.0006, (r - 1.5) * P + 0.0024, 1]);
    for (const [x, w] of [[-6.5, 1], [-5.5, 1], [-4.5, 1], [-1.0, 6], [2.5, 1], [3.5, 1], [5.0, 2]]) keys.push([x * P, -2.5 * P + 0.0024, w]);
    const im = new THREE.InstancedMesh(kg, M('#fbfbf9', 0.42), keys.length); const mk = new THREE.Matrix4();
    keys.forEach(([x, z, w], i) => {mk.makeScale(w === 1 ? 1 : (w * P - 0.0008) / (P - 0.0008), 1, 1).setPosition(x, 0.0022, z); im.setMatrixAt(i, mk);}); im.castShadow = true; im.receiveShadow = true; K.add(im);}
  // Mauspad und Maus
  {add(D, rbox(0.036, 0.0007, 0.03, 0.0025), M('#3d434c', 0.92), 0.142, DTOP + 0.00035, 0.008, false);
    const ms = grp(D, 0.144, DTOP + 0.0007, 0.007); ms.rotation.y = 0.22;
    add(ms, new THREE.SphereGeometry(1, 24, 12, 0, PI * 2, 0, PI / 2).scale(0.0062, 0.0046, 0.0102), M('#f2f2f0', 0.35), 0, 0, 0);
    add(ms, new THREE.BoxGeometry(0.0003, 0.0012, 0.0055), M('#9a9ca2', 0.5), 0, 0.0039, 0.0042, false);
    add(ms, cyl(0.0011, 0.0011, 0.0007, 12), M('#3a3c42', 0.5), 0, 0.0042, 0.0036, false).rotation.z = PI / 2;}
  // Tischleuchte vorn links (salbeigrün), leuchtet nach hinten auf die Akten
  {const sage = M('#93ad98', 0.45), B = V3(-0.17, DTOP, 0.119), A1 = V3(-0.178, DTOP + 0.079, 0.106), A2 = V3(-0.162, DTOP + 0.072, 0.066);
    add(D, cyl(0.0105, 0.0115, 0.0028, 32), sage, B.x, DTOP + 0.0014, B.z);
    add(D, rbox(0.003, 0.0012, 0.0045, 0.0005), M('#f2efe8', 0.5), B.x + 0.006, DTOP + 0.0031, B.z + 0.003);
    const arm = (a, b, r) => {const m = add(D, cyl(r, r, a.distanceTo(b), 10), sage, (a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); m.quaternion.setFromUnitVectors(V3(0, 1, 0), b.clone().sub(a).normalize()); return m;};
    const B2 = V3(B.x, DTOP + 0.005, B.z); add(D, new THREE.SphereGeometry(0.0022, 12, 8), sage, B2.x, B2.y, B2.z); arm(B2, A1, 0.0011);
    add(D, new THREE.SphereGeometry(0.0021, 12, 8), sage, A1.x, A1.y, A1.z); arm(A1, A2, 0.001);
    const hd = grp(D, A2.x, A2.y, A2.z); hd.quaternion.setFromUnitVectors(V3(0, -1, 0), V3(0.2, -1, -0.32).normalize());
    add(hd, new THREE.SphereGeometry(0.0022, 12, 8), sage, 0, 0, 0);
    add(hd, new THREE.LatheGeometry([[0.0, 0.0], [0.0035, -0.0005], [0.0052, -0.004], [0.0088, -0.0135], [0.0092, -0.0142]].map(([r, y]) => new THREE.Vector2(r, y)), 28), M('#93ad98', 0.45, {side: THREE.DoubleSide}), 0, -0.0012, 0);
    add(hd, new THREE.CircleGeometry(0.0082, 24), new THREE.MeshStandardMaterial({color: '#000000', emissive: '#fff1d2', emissiveIntensity: 1.6}), 0, -0.0125, 0, false).rotation.x = PI / 2;
    add(D, tube([[B.x - 0.008, DTOP + 0.0007, B.z - 0.006], [B.x - 0.013, DTOP + 0.0007, B.z - 0.01], [-DW / 2 + 0.0008, DTOP + 0.0007, B.z - 0.014], [-DW / 2 - 0.0012, DTOP - 0.004, B.z - 0.015]], 0.0007, 20), M('#2a2b2f', 0.55));}
  // Ablagekorb mit Papieren hinten links, offen zur Tischmitte, davor ein Aktenstapel
  {const T = grp(D, -0.151, DTOP, -0.004); T.rotation.y = PI / 2 + 0.06; const tm = M('#4b5059', 0.4), w = 0.05, d = 0.064, h = 0.0115;
    for (let k = 0; k < 2; k++) {const y = k * (h + 0.0045);
      add(T, rbox(w, 0.001, d, 0.0004), tm, 0, y + 0.0005, 0);
      for (const sx of [-1, 1]) add(T, rbox(0.0011, h, d, 0.0004), tm, sx * (w / 2 - 0.00055), y + h / 2, 0);
      add(T, rbox(w, h, 0.0011, 0.0004), tm, 0, y + h / 2, -d / 2 + 0.00055);
      add(T, rbox(w, h * 0.45, 0.0011, 0.0004), tm, 0, y + h * 0.225, d / 2 - 0.00055);
      for (let p = 0; p < (k ? 3 : 6); p++) {const pg = add(T, new THREE.BoxGeometry(w - 0.006, 0.00035, d - 0.008), M(p % 3 === 1 ? '#f3efe4' : '#fbfaf6', 0.85), 0.0012 * Math.sin(p * 2.1 + k), y + 0.0012 + p * 0.00045, 0.0015 * Math.cos(p * 1.7));
        pg.rotation.y = 0.03 * Math.sin(p * 3.3 + k);}
      if (k) for (const sx of [-1, 1]) for (const sz of [-1, 1]) add(T, cyl(0.0008, 0.0008, 0.0045, 8), ALU, sx * (w / 2 - 0.003), y - 0.00225, sz * (d / 2 - 0.004));}
    const F = grp(D, -0.145, DTOP, 0.06); F.rotation.y = -0.12;
    [['#9dbad6', 0.0], ['#e3c98d', 0.05], ['#a9c3a2', -0.04], ['#e0aaa0', 0.03], ['#c8cdd6', -0.02]].forEach(([c, r], i) => {const x = 0.001 * Math.sin(i * 2), z = 0.0012 * Math.cos(i * 1.3), y = 0.0011 + i * 0.0023;
      add(F, rbox(0.046, 0.0022, 0.058, 0.0007), M(c, 0.75), x, y, z).rotation.y = r;
      const pp = add(F, new THREE.BoxGeometry(0.042, 0.0003, 0.054), M('#faf8f2', 0.85), x + 0.0012 * Math.cos(r), y, z + 0.0042, false); pp.rotation.y = r + 0.02;});}
  // Telefon vorn rechts, Becher, Stiftehalter, Pflanze
  {const T = grp(D, 0.112, DTOP, 0.118); T.rotation.y = PI - 0.3; const body = M('#e8e7e3', 0.4), dark = M('#2b2d33', 0.45), SL = 0.0065 / 0.028;   // Telefon, Tasten zur Sachbearbeiterin (lokal +z)
    const wg = new THREE.ExtrudeGeometry(new THREE.Shape([new THREE.Vector2(-0.016, 0), new THREE.Vector2(0.016, 0), new THREE.Vector2(0.016, 0.0055), new THREE.Vector2(-0.012, 0.012), new THREE.Vector2(-0.016, 0.012)]), {depth: 0.032, bevelEnabled: true, bevelThickness: 0.001, bevelSize: 0.001, bevelSegments: 2});
    wg.translate(0, 0, -0.016); wg.rotateY(-PI / 2); add(T, wg, body, 0, 0.001, 0);
    const sy = z => 0.014 - (z + 0.012) * SL;   // Höhe der schrägen Oberseite
    const hs = add(T, rbox(0.0095, 0.0052, 0.031, 0.0025), body, -0.0108, sy(0.002) + 0.0026, 0.002); hs.rotation.x = Math.atan(SL);
    add(T, new THREE.PlaneGeometry(0.012, 0.0055), M('#5d7591', 0.3, {emissive: '#9fb8d4', emissiveIntensity: 0.35}), 0.0055, sy(-0.006) + 0.00012, -0.006, false).rotation.x = -PI / 2 + Math.atan(SL);
    {const im = new THREE.InstancedMesh(new THREE.BoxGeometry(0.0028, 0.0008, 0.0024), dark, 12), mk = new THREE.Matrix4(), rx = new THREE.Matrix4().makeRotationX(Math.atan(SL));
      for (let i = 0; i < 12; i++) {const x = 0.0013 + (i % 3) * 0.0042, z = 0.0015 + Math.floor(i / 3) * 0.0034; mk.copy(rx).setPosition(x, sy(z) + 0.0002, z); im.setMatrixAt(i, mk);}
      im.castShadow = true; im.receiveShadow = true; T.add(im);}
    const coil = []; for (let k = 0; k <= 140; k++) {const t = k / 140, a = t * 80, x = -0.0175 - 0.0012 * Math.sin(PI * t), y = lerp(sy(0.017) - 0.001, 0.004, t) - 0.003 * Math.sin(PI * t), z = lerp(0.016, 0.006, t);
      coil.push(V3(x + 0.0011 * Math.cos(a), Math.max(0.0013, y + 0.0011 * Math.sin(a)), z));}
    add(T, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(coil), 280, 0.00032, 5, false), dark, 0, 0, 0, false);}
  {const C = grp(D, 0.166, DTOP, -0.021), mug = M('#8fb0cf', 0.4);   // Becher hinten rechts
    add(C, new THREE.LatheGeometry([[0.0, 0.0], [0.0058, 0.0], [0.0064, 0.0008], [0.0066, 0.015], [0.0059, 0.015], [0.0057, 0.0016], [0.0, 0.0016]].map(([r, y]) => new THREE.Vector2(r, y)), 32), mug, 0, 0, 0);
    add(C, cyl(0.0057, 0.0057, 0.0003, 28), M('#4a2f22', 0.25), 0, 0.0128, 0, false);
    add(C, new THREE.TorusGeometry(0.0036, 0.0011, 10, 20, PI), mug, 0.0063, 0.0078, 0).rotation.z = -PI / 2;}
  {const C = grp(D, 0.128, DTOP, -0.027), cup = M('#2f3137', 0.5);   // Stiftehalter
    add(C, new THREE.LatheGeometry([[0.0, 0.0], [0.0052, 0.0], [0.0054, 0.016], [0.0047, 0.016], [0.0046, 0.0012], [0.0, 0.0012]].map(([r, y]) => new THREE.Vector2(r, y)), 28), cup, 0, 0, 0);
    [['#1f3a66', -0.002, -0.0015, 0.12, 0.2], ['#c9a227', 0.0018, -0.001, -0.1, 0.25], ['#e8e6e0', 0.0, 0.0022, 0.05, -0.18], ['#2a2b2f', -0.0024, 0.0016, -0.18, -0.08]].forEach(([c, x, z, rx, rz]) => {
      const p = add(C, cyl(0.0006, 0.0006, 0.026, 8), M(c, 0.4), x, 0.013, z); p.rotation.set(rx, 0, rz);
      const tip = add(C, cyl(0.00065, 0.00065, 0.003, 8), M(c === '#e8e6e0' ? '#3a5fa0' : '#2a2b2f', 0.4), 0, 0, 0); tip.position.copy(V3(0, 0.0125, 0).applyEuler(p.rotation).add(p.position)); tip.rotation.copy(p.rotation);});}
  {const P = grp(D, 0.168, DTOP, 0.12), R = rng(61);   // kleine Pflanze im weißen Topf
    add(P, new THREE.LatheGeometry([[0.0, 0.0], [0.0062, 0.0], [0.0078, 0.014], [0.0071, 0.014], [0.0, 0.013]].map(([r, y]) => new THREE.Vector2(r, y)), 28), M('#f4f2ee', 0.5), 0, 0, 0);
    add(P, cyl(0.007, 0.007, 0.0004, 20), M('#5b4636', 0.95), 0, 0.0128, 0, false);
    for (let k = 0; k < 11; k++) {const a = k * 2.4 + R() * 0.4, t = 0.3 + R() * 0.8, l = 0.008 + R() * 0.006, leaf = grp(P, 0, 0.0128, 0); leaf.rotation.y = a;   // t: Neigung gegen die Senkrechte
      const lf = add(leaf, new THREE.SphereGeometry(1, 10, 6).scale(0.0022, 0.0007, l / 2), M(k % 3 ? '#7fa57a' : '#6c9468', 0.7), 0, Math.cos(t) * l / 2, Math.sin(t) * l / 2); lf.rotation.x = t - PI / 2;}}
  // Kugelschreiber schräg vor der Duldung: Schaft, Kappe mit Clip, Metallspitze
  {const P = grp(D, 0.004, DTOP + 0.00098, 0.097); P.rotation.y = 0.55; const R = 0.0009, chrome = M('#c9ccd2', 0.25, {metalness: 0.85}), blue = M('#24427a', 0.32, {metalness: 0.2});
    const lay = (g, m, x) => {const o = add(P, g, m, x, 0, 0); o.rotation.z = PI / 2; return o;};
    lay(cyl(R, R, 0.019, 12), M('#eef0f3', 0.35), -0.0005); lay(cyl(R * 1.08, R * 1.08, 0.0085, 12), blue, 0.0122);   // Schaft weiß, Kappe blau
    lay(cyl(R * 0.9, R * 0.25, 0.0026, 10), chrome, -0.0103); lay(new THREE.SphereGeometry(R * 1.08, 10, 6), blue, 0.0165);
    add(P, rbox(0.0062, 0.0005, 0.0007, 0.0002), chrome, 0.0128, R * 1.08 + 0.0002, 0);}   // Clip oben auf der Kappe

  // ---------- Bewegung ----------
  const IMPP = docToDesk((IMP.u - 0.5) * DOC.w, (IMP.v - 0.5) * DOC.h); IMPP.y = DOC.y;
  const P0 = V3(PAD.x, FELTY, PAD.z), YAW_I = DOC.yaw + IMP.ang, YAW_0 = PAD.yaw;
  const tA = 45.15, tPk = 45.55, tI = 45.85, tP = 46.08, tL = 47.05, HPK = 0.03, HUP = 0.013;
  function stampAt(v) {let p, yaw = YAW_0, tx = 0, tz = 0, press = 0;
    if (v <= tA || v >= tL) p = P0.clone();
    else if (v < tI) {const uh = eio(seg(v, tA + 0.03, tI - 0.14)), y = v < tPk ? lerp(P0.y, IMPP.y + HPK, sm(seg(v, tA, tPk))) : IMPP.y + HPK * (1 - Math.pow(seg(v, tPk, tI), 2.2));
      p = V3(lerp(P0.x, IMPP.x, uh), y, lerp(P0.z, IMPP.z, uh)); yaw = lerp(YAW_0, YAW_I, eio(seg(v, tA + 0.05, tI - 0.2)));
      const ut = seg(v, tA + 0.05, tI - 0.16); tx = 0.12 * Math.sin(PI * ut); tz = -0.06 * Math.sin(PI * ut);}
    else if (v < tP) {p = IMPP.clone(); yaw = YAW_I; press = Math.sin(PI * seg(v, tI, tP));}
    else {const u = seg(v, tP, tL), ux = eio(seg(v, tP + 0.02, tP + 0.45)), uz = eio(seg(v, tP + 0.3, tL - 0.08));   // erst zügig seitwärts vom Blatt (Titel frei), dann nach hinten aufs Kissen
      p = V3(lerp(IMPP.x, P0.x, ux), lerp(IMPP.y, P0.y, sm(u)) + HUP * Math.pow(Math.sin(PI * u), 0.6), lerp(IMPP.z, P0.z, uz));
      yaw = lerp(YAW_I, YAW_0, eio(seg(v, tP + 0.15, tL - 0.15))); const ut = seg(v, tP + 0.1, tL - 0.1); tx = -0.1 * Math.sin(PI * ut); tz = 0.05 * Math.sin(PI * ut);}
    return {p, yaw, tx, tz, press};}

  // Zwei-Gelenk-IK: Schulter so drehen, dass der Ellbogen in Richtung pole zeigt, Unterarm über die x-Achse des Ellbogens beugen
  const _m4 = new THREE.Matrix4(), _q = new THREE.Quaternion(), _q2 = new THREE.Quaternion(), UPV = V3(0, 1, 0);
  const L1 = J.elL.position.length() * HS, L2 = J.handL.position.length() * HS;
  function armIK(sh, el, hand, T, pole, Qh) {const S = sh.parent.localToWorld(sh.position.clone()), dv = T.clone().sub(S), d0 = dv.length(); let d = d0; const dir = dv.divideScalar(d);
    d = clamp(d, Math.abs(L1 - L2) + 1e-5, (L1 + L2) * 0.999);
    const a = (L1 * L1 - L2 * L2 + d * d) / (2 * d), hh = Math.sqrt(Math.max(0, L1 * L1 - a * a)), pd = pole.clone().addScaledVector(dir, -pole.dot(dir)).normalize();
    const E = S.clone().addScaledVector(dir, a).addScaledVector(pd, hh), Tc = S.clone().addScaledVector(dir, d), u = E.clone().sub(S).normalize(), w = Tc.clone().sub(E).normalize();
    const Y = u.clone().negate(); let Z = w.clone().addScaledVector(u, -w.dot(u)); if (Z.lengthSq() < 1e-12) Z = pd.clone().negate().addScaledVector(u, pd.dot(u));
    Z.normalize(); const X = V3(0, 0, 0).crossVectors(Y, Z); _m4.makeBasis(X, Y, Z); const Qs = _q.setFromRotationMatrix(_m4).clone();
    sh.parent.getWorldQuaternion(_q2); sh.quaternion.copy(_q2.invert().multiply(Qs)); el.rotation.set(-Math.acos(clamp(w.dot(u), -1, 1)), 0, 0);
    if (Qh) {const Qe = Qs.clone().multiply(el.quaternion); hand.quaternion.copy(Qe.invert().multiply(Qh));}
    return {S, E, T: Tc, reach: d0 / (L1 + L2)};}
  const basisQ = (X, Y, Z) => new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(X, Y, Z));
  // linke Figurhand (anatomisch rechts) ruht flach neben der Duldung
  const handBox = new THREE.Box3(); J.handR.children.forEach(o => {if (o.isMesh) {o.geometry.computeBoundingBox(); o.updateMatrix(); handBox.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrix));}});
  // Unterarm der ruhenden Hand liegt auf der Platte: Ellbogen und Handgelenk so gewählt, dass beide Knochenlängen genau passen
  const radOf = o => {const m = o.children.find(c => c.isMesh); m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox; return (b.max.x - b.min.x) / 2 * HS;};
  const R_EL = radOf(J.elR), R_WR = (() => {const m = J.elR.children.find(c => c.isMesh); const p = m.geometry.attributes.position; let r = 0, ymin = 1e9;
    for (let i = 0; i < p.count; i++) ymin = Math.min(ymin, p.getY(i)); for (let i = 0; i < p.count; i++) if (p.getY(i) < ymin + 0.06) r = Math.max(r, Math.hypot(p.getX(i), p.getZ(i))); return r * HS;})();
  const REST_E = V3(0.025, DTOP + R_EL + 0.0004, -0.012), REST_DIR = V3(0.15, 0, 1).normalize();
  const LOOK_DOC = docToDesk(0, 0.008), LOOK_PASS = V3(PASS.x, DTOP, PASS.z), LOOK_VIS = V3(0.146, DTOP + 0.05, 0.062);   // Bildschirmmitte
  const _G = V3(0, 0, 0), _U = V3(0, 0, 0), headW = V3(0, 0, 0);
  const DBG = window.DESKDBG = {};

  function update(v) {const st = stampAt(v);
    STAMP.position.copy(st.p); STAMP.rotation.set(st.tx, st.yaw, st.tz, 'YXZ');
    // Haltung: leicht vorgebeugt, beim Aufdrücken etwas tiefer
    const out = seg(v, tA - 0.3, tA + 0.35) * (1 - seg(v, tP + 0.2, tL));
    J.torso.rotation.set(0.17 + 0.05 * out + 0.035 * st.press, -0.09 * (0.6 + 0.4 * out), -0.03 * out);
    hum.g.updateMatrixWorld(true); D.updateMatrixWorld(true); STAMP.updateMatrixWorld(true);
    // Blick: Duldung → Stempel → Duldung → fehlender Pass → Besucher
    const sG = STAMP.localToWorld(_G.set(0, GRIP_Y, 0)).clone();
    const wts = [[1, D.localToWorld(LOOK_DOC.clone())], [seg(v, tA - 0.2, tA + 0.15) * (1 - seg(v, tP + 0.3, tL - 0.1)), sG], [seg(v, TM.pass - 0.1, TM.pass + 0.4), D.localToWorld(LOOK_PASS.clone())],
      [seg(v, TM.herkunft - 0.25, TM.herkunft + 0.3), D.localToWorld(LOOK_VIS.clone())]];
    let lt = wts[0][1]; for (let i = 1; i < wts.length; i++) lt = lt.clone().lerp(wts[i][1], eio(wts[i][0]));
    J.head.getWorldPosition(headW); const tq = J.torso.getWorldQuaternion(new THREE.Quaternion()), ld = lt.clone().sub(headW).applyQuaternion(tq.invert());
    J.head.rotation.set(clamp(Math.atan2(-ld.y, Math.hypot(ld.x, ld.z)) * 0.8, -0.2, 0.75), clamp(Math.atan2(ld.x, ld.z) * 0.75, -0.7, 0.7), 0);
    // rechte Hand: Faust um den Stempelgriff
    _U.set(0, 1, 0).applyQuaternion(STAMP.getWorldQuaternion(new THREE.Quaternion()));
    const Sh = J.shL.parent.localToWorld(J.shL.position.clone());
    let hd = sG.clone().sub(Sh); hd.addScaledVector(_U, -hd.dot(_U)).normalize(); let Qh, r;
    for (let it = 0; it < 2; it++) {const Yh = hd.clone().negate(), Xh = _U.clone(), Zh = V3(0, 0, 0).crossVectors(Xh, Yh); Qh = basisQ(Xh, Yh, Zh);
      const T = sG.clone().sub(FIST_H.clone().applyQuaternion(Qh).multiplyScalar(HS));
      r = armIK(J.shL, J.elL, J.handL, T, V3(-1, -0.55, -0.35), Qh); J.shL.updateMatrixWorld(true);
      const fw = r.T.clone().sub(r.E).normalize(); hd = fw.addScaledVector(_U, -fw.dot(_U)).normalize().lerp(hd, 0.35).normalize();}
    DBG.L = r;
    // linke Hand der Sachbearbeiterin: Ellbogen und Unterarm liegen auf der Platte, Hand flach zwischen Duldung und Pass-Umriss
    {const S = J.shR.parent.localToWorld(J.shR.position.clone()), E = D.localToWorld(REST_E.clone()), hz = Math.sqrt(Math.max(0, L1 * L1 - (S.y - E.y) ** 2));
      const sd = E.clone().sub(S).setY(0).normalize(); E.x = S.x + sd.x * hz; E.z = S.z + sd.z * hz;
      const wy = DTOP + R_WR + 0.0004, wd = Math.sqrt(L2 * L2 - (E.y - wy) ** 2), T = E.clone().addScaledVector(REST_DIR, wd); T.y = wy;
      const fd = T.clone().sub(E).normalize(); let best = 0, bd = 1e9;
      for (let a = 0; a <= 0.6; a += 0.01) {const dn = fd.clone().setY(0).normalize().multiplyScalar(Math.cos(a)).setY(-Math.sin(a)), up = V3(0, 1, 0).addScaledVector(dn, -dn.y).normalize();
        const cy = (handBox.min.y + handBox.max.y) / 2 * HS, hl = (handBox.max.y - handBox.min.y) / 2 * HS, ht = (handBox.max.x - handBox.min.x) / 2 * HS, c = T.clone().addScaledVector(dn, -cy);
        const low = c.y - Math.hypot(hl * Math.sin(a), ht * Math.cos(a)), e = Math.abs(low - (DTOP + 0.0002)); if (e < bd) {bd = e; best = a;}}
      // Handfläche der Figur zeigt nach −x (rechte Figurhand): lokale x-Achse nach oben, dann liegt die Handfläche auf, der Daumen zeigt nach innen
      const dn = fd.clone().setY(0).normalize().multiplyScalar(Math.cos(best)).setY(-Math.sin(best)), Yh = dn.clone().negate(), Xh = V3(0, 1, 0).addScaledVector(Yh, -Yh.y).normalize(), Zh = V3(0, 0, 0).crossVectors(Xh, Yh);
      DBG.R = armIK(J.shR, J.elR, J.handR, T, E.clone().sub(S), basisQ(Xh, Yh, Zh));}
    docMat.map = v >= tI ? docB : docA;
    passAt(v);}
  return {update, PASS_P: V3(DESK.x + PASS.x, DTOP, DESK.z + PASS.z), STAMP, D};}
