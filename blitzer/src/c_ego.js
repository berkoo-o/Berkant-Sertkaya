// Unser Auto von außen (Fassung 3 vom 09.12.2026, Wunsch des Nutzers: „geh mal auch aus dem Auto raus“, die Kamera schwebt durchs offene Fahrerfenster).
// Moderner Kompaktwagen in Pastell-Stahlblau, passend zum Cockpit (c_cockpit.js). Lokale Koordinaten: Ursprung am Boden unter dem Fahrerauge
// (Auge bei y = 1,22), −z nach vorn, x nach rechts; das Auto reicht von x = −0,55 bis 1,31 und von z = −2,24 bis 2,08.
// Die Karosserie ist eine Schale: unten durchgehend, vorn die Haube (so flach, dass man sie vom Fahrersitz aus nicht sieht), hinten der Kofferraum,
// dazwischen nur die Türen, damit Cockpit, Sitze und Fahrer frei bleiben. Das Fahrerfenster ist ganz versenkt (offen). Frontscheibe und Seitenscheiben
// sind einseitig und zeigen nach außen, von innen also unsichtbar. Kein Rot: Rückleuchten dunkel getönt, Scheinwerfer als weiße LED-Streifen.
// Rückgabe: {G, driver, setDriver(on), box}
export function buildEgo(ctx, S, o = {}) {
  const {THREE, rbox, std, glowSprite, PI, scene, canvasTex} = ctx;
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
  const G = new THREE.Group(); G.name = 'ego'; scene.add(G);
  const XL = -0.55, XR = 1.31, XC = (XL + XR) / 2, WID = XR - XL, BELT = 0.985, ROOF = 1.52;
  const paint = new THREE.MeshStandardMaterial({color: o.color ?? 0x8fb3c4, roughness: 0.44, metalness: 0.4});
  const dark = std(0x1c1e23, {roughness: 0.55}), trim = std(0x2a2d33, {roughness: 0.75}), alu = std(0xc8ccd2, {metalness: 0.85, roughness: 0.28}),
    tire = std(0x17181b, {roughness: 0.92}), seatM = std(0x2f323a, {roughness: 0.88}), smoke = std(0x24262c, {roughness: 0.15, metalness: 0.4}), plate = std(0xf0f0ec, {roughness: 0.6});
  // Scheiben: dunkel getönt, spiegeln den Abendhimmel (oben hell, unten dunkel, ein schräger Lichtstreifen), damit sie als Glas lesbar sind
  const glT = canvasTex(256, 256, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#7f9cc4'); gr.addColorStop(0.45, '#3a4f6e'); gr.addColorStop(1, '#151c29');
    g.fillStyle = gr; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(220,235,255,0.22)'; g.beginPath(); g.moveTo(w * 0.18, 0); g.lineTo(w * 0.34, 0); g.lineTo(w * 0.08, h); g.lineTo(-w * 0.08, h); g.fill();
    g.fillStyle = 'rgba(220,235,255,0.1)'; g.beginPath(); g.moveTo(w * 0.42, 0); g.lineTo(w * 0.47, 0); g.lineTo(w * 0.21, h); g.lineTo(w * 0.16, h); g.fill();});
  const glass = new THREE.MeshStandardMaterial({color: 0x9db0c8, map: glT, emissive: 0xffffff, emissiveMap: glT, emissiveIntensity: 0.32, roughness: 0.08, metalness: 0.1, transparent: true, opacity: 0.88, depthWrite: false});
  const led = new THREE.MeshStandardMaterial({color: 0xffffff, emissive: 0xf4f7ff, emissiveIntensity: 2.2});
  const mk = (geo, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => {const ob = new THREE.Mesh(geo, m); ob.position.set(x, y, z); ob.rotation.set(rx, ry, rz);
    ob.castShadow = m !== glass; ob.receiveShadow = true; G.add(ob); return ob;};
  const seg = (a, b, w, d, m, r = 0.02) => {const dd = b.clone().sub(a), ob = new THREE.Mesh(rbox(w, dd.length(), d, r), m); ob.position.copy(a).addScaledVector(dd, 0.5);
    ob.quaternion.setFromUnitVectors(V(0, 1, 0), dd.normalize()); ob.castShadow = true; G.add(ob); return ob;};
  // Fläche aus Punkten (3D), Wicklung so, dass die Normale zu „out“ zeigt
  // uv: Ecken eines Vierecks in der Reihenfolge unten links, unten rechts, oben rechts, oben links (für die Spiegelung auf den Scheiben)
  const face = (pts, m, out, uv = [[0, 0], [1, 0], [1, 1], [0, 1]]) => {const pos = [], uvs = []; for (let i = 1; i < pts.length - 1; i++) {let tri = [0, i, i + 1];
      const n = pts[tri[1]].clone().sub(pts[tri[0]]).cross(pts[tri[2]].clone().sub(pts[tri[0]])); if (n.dot(out) < 0) tri = [tri[0], tri[2], tri[1]];
      for (const k of tri) {pos.push(pts[k].x, pts[k].y, pts[k].z); uvs.push(...(uv[k] || [0, 0]));}}
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2)); g.computeVertexNormals(); return mk(g, m);};

  // ---------------------------------------------------------------- Unterbau: Seitenprofil (f = Abstand nach vorn, y), quer über die ganze Breite, mit Radläufen
  {const s = new THREE.Shape(); s.moveTo(-2.02, 0.30); s.lineTo(-1.73, 0.30); s.absarc(-1.30, 0.30, 0.43, PI, 0, true); s.lineTo(1.02, 0.30); s.absarc(1.45, 0.30, 0.43, PI, 0, true);
    s.lineTo(2.14, 0.30); s.quadraticCurveTo(2.24, 0.32, 2.24, 0.42); s.lineTo(2.22, 0.49); s.quadraticCurveTo(2.19, 0.545, 2.10, 0.56);
    s.quadraticCurveTo(1.60, 0.67, 1.10, 0.872);                                                     // Haube, flach genug für den Blick über das Armaturenbrett
    s.lineTo(1.08, 0.80); s.lineTo(-1.02, 0.80); s.lineTo(-1.04, BELT); s.lineTo(-1.86, BELT); s.quadraticCurveTo(-2.02, BELT, -2.05, 0.90); s.lineTo(-2.07, 0.55); s.quadraticCurveTo(-2.07, 0.32, -2.02, 0.30);
    const bt = 0.035, g = new THREE.ExtrudeGeometry(s, {depth: WID - 2 * bt, steps: 1, bevelEnabled: true, bevelThickness: bt, bevelSize: 0.03, bevelSegments: 3, curveSegments: 20});
    g.rotateY(PI / 2); g.translate(XL + bt, 0, 0); mk(g, paint);}
  // Radhausschalen (dunkel), Räder mit fünf Speichen
  for (const zc of [-1.45, 1.30]) {mk(new THREE.CylinderGeometry(0.43, 0.43, WID - 0.36, 28, 1, true, -PI / 2, PI).rotateZ(PI / 2), dark, XC, 0.30, zc);
    for (const sx of [XL + 0.15, XR - 0.15]) {const sd = Math.sign(sx - XC);
      mk(new THREE.CylinderGeometry(0.34, 0.34, 0.22, 32).rotateZ(PI / 2), tire, sx, 0.34, zc);
      mk(new THREE.CylinderGeometry(0.225, 0.225, 0.02, 32).rotateZ(PI / 2), alu, sx + sd * 0.105, 0.34, zc);
      mk(new THREE.CylinderGeometry(0.2, 0.2, 0.012, 32).rotateZ(PI / 2), dark, sx + sd * 0.112, 0.34, zc);
      for (let k = 0; k < 5; k++) {const a = k * 2 * PI / 5; mk(new THREE.BoxGeometry(0.02, 0.19, 0.05), alu, sx + sd * 0.117, 0.34 + Math.cos(a) * 0.1, zc + Math.sin(a) * 0.1, a, 0, 0);}
      mk(new THREE.CylinderGeometry(0.045, 0.045, 0.02, 16).rotateZ(PI / 2), alu, sx + sd * 0.12, 0.34, zc);}}

  // ---------------------------------------------------------------- Türen (nur bis zur Gürtellinie), Innenverkleidung, Dichtung, Fugen, Griffe
  for (const s of [-1, 1]) {const xo = s < 0 ? XL : XR, xi = xo - s * 0.075;
    mk(rbox(0.075, BELT - 0.77, 2.12, 0.02), paint, (xo + xi) / 2, (BELT + 0.77) / 2, -0.02);
    mk(rbox(0.03, BELT - 0.80, 2.0, 0.01), trim, xi - s * 0.012, (BELT + 0.8) / 2 - 0.005, -0.02);
    mk(rbox(0.09, 0.014, 2.02, 0.005), dark, (xo + xi) / 2, BELT + 0.004, -0.02);                        // Fensterdichtung oben auf der Tür
    for (const z of [-1.03, 0.46, 1.06]) mk(new THREE.BoxGeometry(0.006, BELT - 0.36, 0.008), dark, xo + s * 0.034, (BELT + 0.36) / 2, z);   // Türfugen
    for (const z of [-0.12, 0.86]) mk(rbox(0.012, 0.03, 0.2, 0.01), alu, xo + s * 0.037, 0.92, z);      // bündige Griffe
    mk(rbox(0.012, 0.05, 2.9, 0.01), dark, xo + s * 0.032, 0.36, -0.08);}                               // Schweller

  // ---------------------------------------------------------------- Aufbau: A-, B-, C-Säulen, Dach, Scheiben (Tumblehome: Seiten oben eingezogen)
  const sideX = (y, s) => {const x = -0.49 + 0.13 * (y - BELT) / (ROOF - BELT); return s < 0 ? x : 2 * XC - x;};
  const P = (s, z, y, dx = 0) => V(sideX(y, s) + s * dx, y, z);
  for (const s of [-1, 1]) {
    const ab = V(s < 0 ? -0.46 : 2 * XC + 0.46, 0.875, -1.10), at = V(s < 0 ? -0.33 : 2 * XC + 0.33, 1.535, -0.56);
    seg(ab, at, 0.075, 0.06, paint, 0.025);                                                            // A-Säule
    seg(P(s, 0.45, BELT, -0.005), P(s, 0.45, ROOF, -0.005), 0.06, 0.09, dark, 0.02);                    // B-Säule schwarz glänzend
    face([P(s, 1.02, BELT), P(s, 1.88, BELT), P(s, 1.30, ROOF), P(s, 1.02, ROOF)], paint, V(s, 0, 0));    // C-Säule
    face([P(s, 1.02, BELT, -0.004), P(s, 1.88, BELT, -0.004), P(s, 1.30, ROOF, -0.004), P(s, 1.02, ROOF, -0.004)], trim, V(-s, 0, 0));   // innen dunkel
    face([P(s, 0.50, BELT + 0.01, 0.004), P(s, 1.0, BELT + 0.01, 0.004), P(s, 1.0, ROOF - 0.02, 0.004), P(s, 0.50, ROOF - 0.02, 0.004)], glass, V(s, 0, 0));   // hintere Seitenscheibe
    if (s > 0) {const zA = y => -1.10 + (y - 0.875) / 0.66 * 0.54;                                      // rechte vordere Scheibe; die linke ist offen
      face([P(s, zA(BELT + 0.01) + 0.05, BELT + 0.01, 0.004), P(s, 0.40, BELT + 0.01, 0.004), P(s, 0.40, ROOF - 0.02, 0.004), P(s, zA(ROOF - 0.02) + 0.06, ROOF - 0.02, 0.004)], glass, V(1, 0, 0));}
    // Außenspiegel an der Türkante
    const mx = s < 0 ? XL - 0.13 : XR + 0.13; mk(rbox(0.2, 0.12, 0.11, 0.035), paint, mx, 1.03, -0.93);
    mk(new THREE.PlaneGeometry(0.17, 0.09), smoke, mx, 1.03, -0.874); mk(rbox(0.12, 0.035, 0.05, 0.012), dark, mx - s * 0.08, 0.985, -0.95);}
  mk(rbox(1.5, 0.045, 1.88, 0.022), paint, XC, ROOF + 0.0225, 0.37);              // Dach von z −0,56 bis 1,30
  mk(rbox(1.36, 0.006, 1.2, 0.003), dark, XC, ROOF + 0.046, 0.45);                                       // Rahmen des Glasdachs
  {const rg = new THREE.MeshStandardMaterial({color: 0x2a3a52, map: glT, emissive: 0xffffff, emissiveMap: glT, emissiveIntensity: 0.2, roughness: 0.12, metalness: 0.3});
   const q = mk(new THREE.PlaneGeometry(1.28, 1.12), rg, XC, ROOF + 0.0495, 0.45); q.rotation.x = -PI / 2;}   // Glasdach mit Spiegelungen (sonst wirkt es von oben wie ein schwarzes Loch)
  face([V(-0.42, 0.885, -1.12), V(2 * XC + 0.42, 0.885, -1.12), V(2 * XC + 0.29, 1.535, -0.56), V(-0.29, 1.535, -0.56)], glass, V(0, 0.6, -1));   // Frontscheibe
  face([V(-0.32, ROOF + 0.005, 1.30), V(2 * XC + 0.32, ROOF + 0.005, 1.30), V(2 * XC + 0.43, BELT + 0.01, 1.88), V(-0.43, BELT + 0.01, 1.88)], glass, V(0, 0.6, 1), [[0, 1], [1, 1], [1, 0], [0, 0]]);    // Heckscheibe
  for (const [a, b] of [[V(-0.33, ROOF, 1.30), V(-0.44, BELT + 0.01, 1.88)], [V(2 * XC + 0.33, ROOF, 1.30), V(2 * XC + 0.44, BELT + 0.01, 1.88)]]) seg(a, b, 0.05, 0.03, dark, 0.012);   // Rahmen der Heckscheibe
  mk(rbox(1.2, 0.05, 0.06, 0.02), dark, XC, BELT + 0.03, 1.9);                                           // Heckscheibenrahmen unten
  for (const s of [-1, 1]) {mk(rbox(0.035, 0.03, 1.86, 0.012), dark, sideX(ROOF, s) - s * 0.0, ROOF - 0.005, 0.37);   // schwarze Dachleiste über den Seitenfenstern
    mk(rbox(0.014, 0.014, 2.0, 0.006), alu, (s < 0 ? XL : XR) + s * 0.002, BELT - 0.012, -0.03);}                  // Zierleiste an der Gürtellinie

  // ---------------------------------------------------------------- Licht vorn (LED-Streifen), hinten getönt, Kennzeichen ohne Schrift
  for (const s of [-1, 1]) {const x = XC + s * 0.62; mk(rbox(0.34, 0.04, 0.03, 0.015), led, x, 0.515, -2.215, 0, 0, s * 0.06);
    const gl = glowSprite('235,242,255', 0.16, 0.3); gl.position.set(x, 0.515, -2.27); G.add(gl);}
  mk(rbox(1.5, 0.05, 0.03, 0.015), smoke, XC, 0.9, 2.06); mk(rbox(0.52, 0.11, 0.015, 0.01), plate, XC, 0.38, -2.255); mk(rbox(0.52, 0.11, 0.015, 0.01), plate, XC, 0.6, 2.085);
  mk(rbox(1.0, 0.05, 0.02, 0.015), dark, XC, 0.42, -2.25);                                                // Lufteinlass

  // ---------------------------------------------------------------- Innen: Sitze, Rückbank, Kopfstützen; Fahrer sitzt auf dem Platz der Kamera
  for (const x of [0, 2 * XC]) {mk(rbox(0.5, 0.13, 0.5, 0.05), seatM, x, 0.86, 0.12); mk(rbox(0.5, 0.6, 0.11, 0.05), seatM, x, 1.12, 0.43, -0.2); mk(rbox(0.26, 0.17, 0.09, 0.04), seatM, x, 1.39, 0.5, -0.12);}
  mk(rbox(1.3, 0.12, 0.5, 0.05), seatM, XC, 0.86, 0.75); mk(rbox(1.3, 0.48, 0.12, 0.05), seatM, XC, 1.08, 0.98, -0.14);
  const driver = S.mensch({name: 'Fahrer', h: 1.78, jacke: 0x3c4656, hose: 0x2b3442, pose: 'sit', y: -0.05, arms: [[-1.05, 0.16], [-1.05, -0.16]], dyn: true, noclaim: true}, 0, 0.12, PI, false);
  G.add(driver.obj); driver.obj.position.set(0, -0.05, 0.12); driver.obj.rotation.set(0, PI, 0);
  G.traverse(m => {if (m.isMesh) m.frustumCulled = true;});
  return {G, driver, glass, setDriver(on) {driver.obj.visible = on;}, box: {x0: XL, x1: XR, z0: -2.24, z1: 2.08, y1: ROOF + 0.05}};
}
