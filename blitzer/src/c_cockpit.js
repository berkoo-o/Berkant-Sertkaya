// Innenraum für den Cockpit-Look (Stil 6, Wunsch vom 09.12.2026: „etwas heller, nicht so dunkel, mit ganz vielen Details“).
// Modernes Auto, Blick vom Fahrersitz. Alles hängt als Gruppe an der Kamera (Kameraraum: -z nach vorn, +y oben, Meter).
// Bildaufteilung (1080 × 1920): Dachhimmel und Spiegel oben im Titelbereich, frei bis ≈ 1340 (Straße, Säule, Schild), HUD bei y ≈ 1150–1325,
// Handy rechts daneben (x ≈ 755–930, y ≈ 1090–1450), Armaturenbrett ab ≈ 1340 bis unten (unter den Untertiteln dunkel).
// Kein Rot außer dem Ring im Tempo-Symbol des HUD. Gleiche Materialien werden zusammengefasst, damit es wenige Draw Calls bleiben.
// Fassung 3 (09.12.2026): Das Cockpit sitzt jetzt in einem echten Auto (c_ego.js), deshalb reicht alles links nur bis x = −0,46 (Fahrertür, Fenster offen)
// und rechts bis 1,15; die rechte A-Säule steht nur für den Blick vom Fahrersitz so weit innen und wird draußen ausgeblendet (rightPillar).
// Rückgabe: {group, hud: {set(speed, limit), mesh}, phone: {set(state), mesh, screenPos()}, wheel, rightPillar}
export function buildCockpit(ctx, o = {}) {
  const {THREE, BGU, cam, canvasTex, rbox, T, PI} = ctx;
  const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
  cam.updateMatrixWorld();
  const G = new THREE.Group(); G.name = 'cockpit'; cam.add(G);
  const W = 1080, H = 1920, TY = Math.tan(cam.fov * PI / 360), TX = TY * cam.aspect;
  const at = (u, v, d) => V((u / W * 2 - 1) * TX * d, (1 - v / H * 2) * TY * d, -d);          // Bildpunkt (u, v) in d m Abstand
  const rr = (g, x, y, w, h, r) => {g.beginPath(); g.roundRect(x, y, w, h, r);};
  const tex = (w, h, draw, rep) => {const t = canvasTex(w, h, draw, rep ? {rep} : {}); t.anisotropy = 16; return t;};

  // ---------------------------------------------------------------- Materialien
  const noise = (base, amp, n, rep) => tex(256, 256, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h); let s = 7;
    const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < n; i++) {const v = (r() - 0.5) * amp; g.fillStyle = v > 0 ? `rgba(255,255,255,${v})` : `rgba(0,0,0,${-v})`; g.fillRect(r() * w, r() * h, 1 + r() * 2.5, 1 + r() * 2.5);}}, rep);
  const S = (c, x = {}) => new THREE.MeshStandardMaterial({color: c, roughness: 0.7, ...x});
  const MAT = {
    lea: S(0x3d4048, {map: noise('#9a9a9a', 0.22, 9000, [10, 3]), roughness: 0.62}),       // Leder Anthrazit (Armaturenbrett oben)
    soft: S(0x2a2c32, {roughness: 0.78}),                                                 // weicher Kunststoff Graphit
    sand: S(0xb7ab96, {map: noise('#b0b0b0', 0.16, 7000, [8, 2]), roughness: 0.8}),         // helles Leder in Sand
    alu: S(0xc4c8cf, {metalness: 0.85, roughness: 0.3}),                                   // gebürstetes Aluminium
    gloss: S(0x0b0c0f, {roughness: 0.12, metalness: 0.2}),                                 // Klavierlack
    fab: S(0x8a8c93, {map: noise('#a0a0a0', 0.26, 12000, [4, 8]), roughness: 0.95}),        // Stoff A-Säule
    roof: S(0x9c9ca0, {map: noise('#a8a8a8', 0.2, 12000, [6, 6]), roughness: 0.97}),        // Dachhimmel hellgrau
    rub: S(0x1b1c20, {roughness: 0.5}),                                                   // schwarzer Kunststoff, Wischer
    wlea: S(0x23252a, {map: noise('#a0a0a0', 0.25, 9000, [12, 1]), roughness: 0.5}),        // Lenkradleder
    stitch: S(0xb9bcc2, {roughness: 0.8}),                                                 // Nähte hellgrau
    amb: new THREE.MeshBasicMaterial({color: new THREE.Color(0.42, 0.78, 1.3), toneMapped: false}),   // Ambientelicht kühl-blau
  };
  MAT.fabR = MAT.fab;
  const parts = {};                                                                        // Materialname → Geometrien (am Ende zusammengefasst)
  const M4 = new THREE.Matrix4(), QQ = new THREE.Quaternion(), EE = new THREE.Euler();
  const put = (k, geo, p = [0, 0, 0], r = [0, 0, 0], s = [1, 1, 1]) => {geo = geo.index ? geo.toNonIndexed() : geo; geo.deleteAttribute('uv1');
    geo.applyMatrix4(M4.compose(V(...p), QQ.setFromEuler(EE.set(...r)), V(...s))); (parts[k] ||= []).push(geo); return geo;};
  const putM = (k, geo, m) => {geo = geo.index ? geo.toNonIndexed() : geo; geo.applyMatrix4(m); (parts[k] ||= []).push(geo); return geo;};
  const mesh = (geo, mat, p = [0, 0, 0], r = [0, 0, 0], parent = G) => {const m = new THREE.Mesh(geo, mat); m.position.set(...p); m.rotation.set(...r); parent.add(m); return m;};
  // Ausrichtung: lokales y entlang a, lokales z möglichst Richtung n
  const basis = (a, n, p) => {const Y = a.clone().normalize(), Z = n.clone().addScaledVector(Y, -n.dot(Y)).normalize(), X = V().crossVectors(Y, Z);
    return new THREE.Matrix4().makeBasis(X, Y, Z).setPosition(p);};

  // ---------------------------------------------------------------- Armaturenbrett: Profil (f = Abstand nach vorn, y = Höhe), quer extrudiert
  const A = [1.10, -0.318], B = [0.705, -0.229];                                           // Scheibenfuß, Ende der Oberseite (Lichtfuge)
  const slope = (B[1] - A[1]) / (A[0] - B[0]);
  const topY = f => A[1] + (A[0] - f) * slope;                                             // Höhe der Oberseite bei Abstand f
  const topN = V(0, 1, -slope).normalize();                                                // Normale der Oberseite
  {const s = new THREE.Shape(); s.moveTo(...A); s.lineTo(...B); s.quadraticCurveTo(0.636, -0.222, 0.640, -0.262);
    s.lineTo(0.652, -0.34); s.lineTo(0.68, -0.55); s.lineTo(0.70, -0.80); s.lineTo(1.2, -0.80); s.lineTo(1.2, -0.36); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, {depth: 1.61, steps: 32, bevelEnabled: false, curveSegments: 18}); g.rotateY(PI / 2); g.translate(-0.46, 0, 0);
    // leicht zum Fahrer hin gebogen, damit es nicht wie ein Brett wirkt
    const p = g.attributes.position; for (let i = 0; i < p.count; i++) {const x = p.getX(i) - 0.1; p.setZ(i, p.getZ(i) + 0.05 * x * x); p.setY(i, p.getY(i) - 0.03 * x * x);}
    g.computeVertexNormals(); put('lea', g);}
  const bend = (x, f) => [f - 0.05 * (x - 0.1) ** 2, -0.03 * (x - 0.1) ** 2];               // gleiche Biegung für Teile auf dem Brett
  const onTop = (x, f, lift = 0) => {const [ff, dy] = bend(x, f); return V(x, topY(f) + dy + lift, -ff);};
  // Lichtfuge mit Ambientelicht am Übergang Oberseite → Wulst
  {const pts = []; for (let i = 0; i <= 40; i++) {const x = -0.46 + i * 1.61 / 40; pts.push(onTop(x, B[0] + 0.004, 0.0035));}
    put('amb', new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, 0.0032, 6));}
  // Doppelnaht auf dem Wulst
  {const q = t => {const u = 1 - t; return [u * u * B[0] + 2 * t * u * 0.636 + t * t * 0.640, u * u * B[1] + 2 * t * u * -0.222 + t * t * -0.262];};
    for (const t of [0.5, 0.78]) {const [f, y] = q(t), [f2, y2] = q(t + 0.01), tan = V(0, y2 - y, -(f2 - f)).normalize(), nrm = V(0, tan.z, -tan.y);
      if (nrm.z < 0) nrm.negate();
      for (let x = -0.455; x < 1.145; x += 0.0075) {const [ff, dy] = bend(x, f); put('stitch', new THREE.BoxGeometry(0.0042, 0.0013, 0.0013), [x, y + dy + nrm.y * 0.0012, -ff + nrm.z * 0.0012]);}}}
  // HUD-Projektorfenster vor dem Fahrer, Lautsprechergitter, Lüftungsschlitze an der Scheibe
  {const c = onTop(-0.15, 0.87, 0.0012), r = [-Math.atan(slope), 0, 0];
    put('soft', rbox(0.19, 0.11, 0.004, 0.012), [c.x, c.y - 0.001, c.z], [-PI / 2 + r[0], 0, 0]);
    put('gloss', new THREE.PlaneGeometry(0.175, 0.095), [c.x, c.y + 0.0012, c.z], [-PI / 2 + r[0], 0, 0]);}
  const grilleT = tex(512, 64, (g, w, h) => {g.fillStyle = '#1a1b1f'; g.fillRect(0, 0, w, h); g.fillStyle = '#050506'; for (let x = 6; x < w; x += 12) g.fillRect(x, 10, 6, h - 20);});
  const grilleM = S(0xffffff, {map: grilleT, roughness: 0.8});
  {const c = onTop(0.02, 1.065, 0.001); mesh(new THREE.PlaneGeometry(0.7, 0.03), grilleM, [c.x, c.y, c.z], [-PI / 2 - Math.atan(slope), 0, 0]);}

  // ---------------------------------------------------------------- Frontscheibe: Blendstreifen, Siebdruck-Punkte, Spiegelung des Armaturenbretts, wenige Tropfen
  const GA = V(0, A[1], -A[0]), GH = V(0, 0.235, -0.5), gDir = GH.clone().sub(GA), gLen = gDir.length(); gDir.normalize();
  const gIn = V(0, -gDir.z, gDir.y); if (gIn.z < 0) gIn.negate();                           // Innenseite der Scheibe (zum Fahrer)
  const glassX = [-0.44, 0.75], mirX = 0.235;
  const glassT = tex(1024, 1024, (g, w, h) => {
    let gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, 'rgba(30,60,110,0.42)'); gr.addColorStop(0.16, 'rgba(30,60,110,0.12)'); gr.addColorStop(0.3, 'rgba(30,60,110,0)');
    gr.addColorStop(0.78, 'rgba(200,210,230,0)'); gr.addColorStop(0.97, 'rgba(200,210,230,0.07)'); gr.addColorStop(1, 'rgba(200,210,230,0.09)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(170,215,255,0.05)'; g.fillRect(0, h * 0.955, w, 6);                    // schwache Spiegelung der Lichtfuge
    g.fillStyle = '#060607'; g.fillRect(0, 0, w, 18);                                       // Siebdruckrand oben
    for (let r = 0; r < 4; r++) for (let x = 4 + (r % 2) * 7; x < w; x += 14) {g.beginPath(); g.arc(x, 24 + r * 9, 3.6 - r * 0.8, 0, 7); g.fill();}
    const mx = (mirX - glassX[0]) / (glassX[1] - glassX[0]) * w;                           // Siebdruckfeld hinter dem Spiegelfuß
    rr(g, mx - 64, 0, 128, 70, 14); g.fill();
    let s = 3; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
    for (let i = 0; i < 34; i++) {const x = R() * w, y = 120 + R() * (h - 260), r = 1.5 + R() * 3.2;                 // feine Tropfen
      g.fillStyle = 'rgba(220,235,255,0.16)'; g.beginPath(); g.ellipse(x, y, r, r * 1.1, 0, 0, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,0.32)'; g.fillRect(x - r * 0.4, y - r * 0.5, 1.2, 1.2);}});
  {const gl = new THREE.PlaneGeometry(glassX[1] - glassX[0], gLen); const m = mesh(gl, new THREE.MeshBasicMaterial({map: glassT, transparent: true, depthWrite: false, fog: false}));
    m.matrixAutoUpdate = false; m.matrix.copy(basis(gDir, gIn, GA.clone().addScaledVector(gDir, gLen / 2).add(V((glassX[0] + glassX[1]) / 2, 0, 0)))); m.renderOrder = 2;}

  // ---------------------------------------------------------------- A-Säulen mit Stoffbezug und Hochtöner-Gitter
  const spkT = tex(256, 256, (g, w, h) => {g.fillStyle = '#2b2d33'; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill(); g.fillStyle = '#4a4d55'; g.beginPath(); g.arc(128, 128, 112, 0, 7); g.fill();
    g.fillStyle = '#121316'; for (let y = 24; y < 236; y += 13) for (let x = 24 + ((y / 13) % 2) * 6.5; x < 236; x += 13) if ((x - 128) ** 2 + (y - 128) ** 2 < 100 * 100) {g.beginPath(); g.arc(x, y, 4, 0, 7); g.fill();}});
  const spkM = S(0xffffff, {map: spkT, roughness: 0.5, metalness: 0.3, alphaTest: 0.5, transparent: false});
  const RP = [];
  for (const sd of [-1, 1]) {
    const base = at(sd < 0 ? 100 : 980, 1338, 1.05), top = at(sd < 0 ? -25 : 1105, 345, 0.47), ax = top.clone().sub(base), len = ax.length();
    const mid = base.clone().add(top).multiplyScalar(0.5), m = basis(ax, mid.clone().negate(), V());
    const X = V().setFromMatrixColumn(m, 0), Z = V().setFromMatrixColumn(m, 2), inward = X.x * sd < 0 ? X.clone() : X.clone().negate();
    const w = 0.095, t = 0.05, c = mid.clone().addScaledVector(inward, -w / 2).addScaledVector(Z, -t / 2).addScaledVector(ax.clone().normalize(), -0.02);
    m.setPosition(c); putM(sd < 0 ? 'fab' : 'fabR', rbox(w, len + 0.08, t, 0.022, 3), m);
    const sp = new THREE.Mesh(new THREE.CircleGeometry(0.022, 32), spkM); sp.matrixAutoUpdate = false;
    sp.matrix.copy(basis(ax, Z, base.clone().addScaledVector(ax.clone().normalize(), 0.11).addScaledVector(inward, -w * 0.45).addScaledVector(Z, 0.0015))); G.add(sp); if (sd > 0) RP.push(sp);}

  // ---------------------------------------------------------------- Dachhimmel, Dachkante, Sonnenblende, Innenspiegel mit Sensorfuß, Duftbaum
  put('roof', new THREE.PlaneGeometry(1.4, 0.42), [0.40, 0.268, -0.31], [PI / 2 + 0.1, 0, 0]);
  put('roof', rbox(1.4, 0.045, 0.07, 0.02), [0.40, 0.245, -0.495]);
  put('roof', rbox(0.29, 0.022, 0.16, 0.01, 3), [-0.165, 0.236, -0.375], [0.08, 0, 0]);                // Sonnenblende Fahrer (hochgeklappt)
  put('soft', rbox(0.03, 0.014, 0.02, 0.005), [-0.02, 0.232, -0.44]);                                   // Clip der Sonnenblende
  put('alu', new THREE.CylinderGeometry(0.004, 0.004, 0.06, 8), [-0.29, 0.236, -0.44], [0, 0, PI / 2]);  // Gelenkstange
  const mirC = V(mirX, 0.2, -0.468), mirLook = V(-0.05, 0.02, 0.35);
  {const sens = GA.clone().addScaledVector(gDir, gLen - 0.03).add(V(mirX, 0, 0)).addScaledVector(gIn, 0.016);
    putM('rub', rbox(0.09, 0.055, 0.032, 0.012), basis(gDir, gIn, sens));                                // Sensor- und Kamerafuß an der Scheibe
    const mm = new THREE.Matrix4().lookAt(mirC, mirLook, V(0, 1, 0)).setPosition(mirC);
    const back = V(0, 0, 0.018).applyMatrix4(mm);
    putM('rub', rbox(0.24, 0.07, 0.032, 0.03, 4), mm.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0, 0.0)));
    const stemA = back, stemB = sens.clone().addScaledVector(gIn, 0.02), sd = stemB.clone().sub(stemA);
    putM('rub', new THREE.CylinderGeometry(0.008, 0.01, sd.length(), 10), basis(sd, V(0, 0, 1), stemA.clone().add(stemB).multiplyScalar(0.5)));
    // Spiegelglas: dunkel, zeigt schwach die Heckscheibe
    const mT = tex(512, 160, (g, w, h) => {g.fillStyle = '#16181d'; g.fillRect(0, 0, w, h); const gr = g.createLinearGradient(0, 20, 0, 130); gr.addColorStop(0, '#5d7bb0'); gr.addColorStop(0.7, '#b9a6b8'); gr.addColorStop(1, '#3a3a46');
      g.fillStyle = gr; rr(g, 70, 26, 372, 104, 26); g.fill(); g.fillStyle = '#1b1d22'; rr(g, 120, 96, 90, 64, 20); g.fill(); rr(g, 300, 96, 90, 64, 20); g.fill();
      g.fillStyle = 'rgba(255,255,255,0.08)'; g.beginPath(); g.moveTo(0, 0); g.lineTo(200, 0); g.lineTo(90, h); g.lineTo(0, h); g.fill();});
    const mg = new THREE.Mesh(new THREE.PlaneGeometry(0.226, 0.058), new THREE.MeshStandardMaterial({color: 0x000000, emissive: 0xffffff, emissiveMap: mT, emissiveIntensity: 0.55, roughness: 0.05, metalness: 0.9}));
    mg.matrixAutoUpdate = false; mg.matrix.copy(mm.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0, -0.0165)).multiply(new THREE.Matrix4().makeRotationY(PI))); G.add(mg);
    // Duftbaum an einer Schnur unter dem Spiegel (grün, ohne Marke). Standardmäßig aus (Prüfung 09.12.2026): er hängt genau dort, wo Schild 50 und Säule
    // bei der Fahrt nach rechts aus dem Bild wandern, und würde sie verdecken. Einschalten mit buildCockpit(ctx, {duftbaum: true}).
    if (o.duftbaum) {const hang = V(0.07, -0.035, 0).applyMatrix4(mm), tTop = hang.clone().add(V(0, -0.03, 0));
    put('soft', new THREE.CylinderGeometry(0.0006, 0.0006, 0.032, 4), [hang.x, hang.y - 0.016, hang.z]);
    const treeT = tex(256, 352, (g, w, h) => {g.clearRect(0, 0, w, h); const tier = (y0, y1, hw, c) => {g.fillStyle = c; g.beginPath(); g.moveTo(w / 2, y0); g.lineTo(w / 2 + hw, y1); g.lineTo(w / 2 - hw, y1); g.closePath(); g.fill();};
      g.fillStyle = '#6b4b2a'; g.fillRect(w / 2 - 14, 300, 28, 44);
      tier(20, 150, 70, '#1f6e3a'); tier(80, 230, 98, '#1b6334'); tier(150, 310, 122, '#17582e');
      g.strokeStyle = 'rgba(140,200,150,0.45)'; g.lineWidth = 5; for (const [y, hw] of [[150, 70], [230, 98], [310, 122]]) {g.beginPath(); g.moveTo(w / 2 - hw + 6, y - 4); g.lineTo(w / 2 + hw - 6, y - 4); g.stroke();}
      g.fillStyle = '#f4f2ee'; g.beginPath(); g.arc(w / 2, 34, 7, 0, 7); g.fill();});
    const tr = new THREE.Mesh(new THREE.PlaneGeometry(0.044, 0.0605), new THREE.MeshStandardMaterial({map: treeT, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 1, color: 0x9aa59c}));
    tr.position.set(tTop.x, tTop.y - 0.026, tTop.z); tr.rotation.set(0, -0.35, 0.03); G.add(tr);}}

  // ---------------------------------------------------------------- Scheibenwischer (außen am unteren Scheibenrand)
  for (const [x0, x1, y0] of [[-0.52, 0.06, -0.316], [0.02, 0.62, -0.318]]) {const a = V(x0, y0, -1.16), b = V(x1, y0 + 0.012, -1.15), d = b.clone().sub(a);
    putM('rub', rbox(0.012, d.length(), 0.014, 0.004), basis(d, V(0, 1, 0.3), a.clone().add(b).multiplyScalar(0.5)));
    const p0 = V(x1 + 0.03, y0 - 0.03, -1.2), p1 = a.clone().lerp(b, 0.55).add(V(0, 0.006, 0)), e = p1.clone().sub(p0);
    putM('rub', rbox(0.016, e.length(), 0.008, 0.003), basis(e, V(0, 1, 0.3), p0.clone().add(p1).multiplyScalar(0.5)));}

  // ---------------------------------------------------------------- Armaturenbrett vorne: Zierleiste, Lüftungen, Fahrerdisplay, Touchscreen, Klimaleiste, Warnblinker
  const faceF = y => y > -0.262 ? 0.640 : y > -0.34 ? 0.640 + (-0.262 - y) / 0.078 * 0.012 : 0.652 + (-0.34 - y) / 0.21 * 0.028;   // Abstand der Front bei Höhe y
  const onFace = (x, y, lift = 0) => {const [ff, dy] = bend(x, faceF(y)); return V(x, y + dy, -ff + lift);};
  {// Bänder, die der Front folgen: Zierleiste in Alu unter dem Wulst, darunter helles Sand-Leder
    const band = (k, y0, y1, lift) => {const g = new THREE.PlaneGeometry(1.61, 1, 40, 3), p = g.attributes.position;
      for (let i = 0; i < p.count; i++) {const v = onFace(p.getX(i) + 0.345, y0 + (p.getY(i) + 0.5) * (y1 - y0), lift); p.setXYZ(i, v.x, v.y, v.z);}
      g.computeVertexNormals(); put(k, g);};
    band('alu', -0.276, -0.27, 0.0015); band('sand', -0.42, -0.35, 0.0015);}
  // Lüftungen: Rahmen, schwarze Öffnung, Lamellen, Schieber
  const vent = (x0, x1, yc, h = 0.03) => {const xc = (x0 + x1) / 2, c = onFace(xc, yc, 0.004), w = x1 - x0;
    put('gloss', rbox(w + 0.012, h + 0.012, 0.012, 0.005), [c.x, c.y, c.z]); put('rub', new THREE.BoxGeometry(w, h, 0.004), [c.x, c.y, c.z + 0.005]);
    for (let i = 1; i < 4; i++) put('alu', rbox(w - 0.004, 0.0028, 0.01, 0.0012), [c.x, c.y - h / 2 + i * h / 4, c.z + 0.006], [-0.25, 0, 0]);
    put('alu', rbox(0.008, 0.016, 0.01, 0.003), [c.x - w * 0.2, c.y, c.z + 0.012]); return c;};
  vent(-0.45, -0.29, -0.30); const vC = vent(0.04, 0.33, -0.293, 0.026);
  // Warnblinktaster in der Mitte der Lüftung: schwarz mit hellem Dreieck (nicht rot)
  {const hz = tex(128, 96, (g, w, h) => {g.fillStyle = '#121317'; rr(g, 0, 0, w, h, 18); g.fill(); g.strokeStyle = '#d8dde6'; g.lineWidth = 7; g.lineJoin = 'round';
      g.beginPath(); g.moveTo(64, 18); g.lineTo(98, 76); g.lineTo(30, 76); g.closePath(); g.stroke(); g.lineWidth = 4; g.beginPath(); g.moveTo(64, 40); g.lineTo(80, 66); g.lineTo(48, 66); g.closePath(); g.stroke();});
    const c = onFace(0.185, -0.293, 0.022); put('gloss', rbox(0.036, 0.024, 0.012, 0.005), [c.x, c.y, c.z - 0.004]);
    mesh(new THREE.PlaneGeometry(0.032, 0.022), S(0xffffff, {map: hz, roughness: 0.25, emissive: 0xffffff, emissiveMap: hz, emissiveIntensity: 0.25}), [c.x, c.y, c.z + 0.0025]);}

  // Bildschirme: dunkles Glas mit Leuchttextur (emissive), Rahmen in Klavierlack, Halter hinter dem Glas
  const screen = (w, h, cw, ch, draw, p, rotY = 0, rotX = 0, glow = 1.15) => {const t = tex(cw, ch, draw);
    const g = new THREE.Group(); g.position.copy(p); g.rotation.set(rotX, rotY, 0); G.add(g);
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshStandardMaterial({color: 0x050608, roughness: 0.16, metalness: 0.1, emissive: 0xffffff, emissiveMap: t, emissiveIntensity: glow}));
    m.position.z = 0.0052; g.add(m); return {g, m, t, draw};};
  // Rahmen der Bildschirme separat setzen (Matrix aus Gruppe)
  const frame = (sc, w, h) => {sc.g.updateMatrix(); putM('gloss', rbox(w + 0.012, h + 0.012, 0.01, 0.006), sc.g.matrix.clone());};

  // Fahrerdisplay hinter dem Lenkrad: Tempo, Spurassistent, Navigation
  let cur = {speed: 63, limit: 50};
  const drvDraw = (g, w, h) => {g.fillStyle = '#06080c'; g.fillRect(0, 0, w, h); const {speed, limit} = cur;
    const gr = g.createRadialGradient(w * 0.5, h * 0.55, 10, w * 0.5, h * 0.55, w * 0.5); gr.addColorStop(0, '#16233a'); gr.addColorStop(1, '#06080c'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.lineCap = 'round'; g.strokeStyle = '#26354d'; g.lineWidth = 14; g.beginPath(); g.arc(250, 250, 165, PI * 0.8, PI * 2.2); g.stroke();
    g.strokeStyle = '#6fd2ff'; g.beginPath(); g.arc(250, 250, 165, PI * 0.8, PI * 0.8 + Math.min(1, speed / 200) * PI * 1.4); g.stroke();
    T(g, String(speed), 250, 215, '800 140px "Inter Tight"', '#ffffff'); T(g, 'km/h', 250, 296, '600 38px Poppins', '#9fb4d8');
    // Spurassistent: zwei Linien in Perspektive, eigenes Auto
    g.strokeStyle = '#7f93b5'; g.lineWidth = 8; for (const s of [-1, 1]) {g.beginPath(); g.moveTo(600 + s * 60, 80); g.lineTo(600 + s * 160, 340); g.stroke();}
    g.fillStyle = '#e8eef8'; rr(g, 560, 236, 80, 100, 24); g.fill(); g.fillStyle = '#41506a'; rr(g, 572, 252, 56, 28, 8); g.fill();
    g.fillStyle = 'rgba(111,210,255,0.45)'; for (let i = 0; i < 3; i++) {rr(g, 575 - i * 4, 200 - i * 46, 50 + i * 8, 12, 6); g.fill();}
    // Tempolimit (grau statt rot) und Navigation
    g.lineWidth = 12; g.strokeStyle = '#c9d2df'; g.fillStyle = '#0c1018'; g.beginPath(); g.arc(790, 140, 62, 0, 7); g.fill(); g.stroke(); T(g, String(limit), 790, 144, '800 62px "Inter Tight"', '#ffffff');
    // (Navigation steht nur auf dem Mittel-Touchscreen: rechts im Fahrerdisplay würde das Lenkrad die Schrift anschneiden, Prüfung 09.12.2026)
    g.fillStyle = '#121a28'; g.fillRect(0, h - 46, w, 46); T(g, '17:42', 120, h - 23, '600 30px Poppins', '#c9d2df'); T(g, '4 °C', 600, h - 23, '600 30px Poppins', '#c9d2df'); T(g, '312 km', 830, h - 23, '600 30px Poppins', '#c9d2df');};
  const drv = screen(0.27, 0.09, 1200, 400, drvDraw, V(-0.12, -0.292, -0.615), 0.04, 0.12, 0.9);
  frame(drv, 0.27, 0.09); put('soft', new THREE.BoxGeometry(0.08, 0.05, 0.035), [-0.12, -0.3, -0.638]);

  // Mittel-Touchscreen mit Navigationskarte
  const mapDraw = (g, w, h) => {g.fillStyle = '#1b212c'; g.fillRect(0, 0, w, h); let s = 5; const R = () => (s = (s * 16807) % 2147483647) / 2147483647;
    g.fillStyle = '#232a36'; for (let i = 0; i < 40; i++) {rr(g, R() * w, R() * h, 60 + R() * 120, 40 + R() * 90, 8); g.fill();}
    g.fillStyle = '#1f3a2e'; rr(g, 640, 60, 220, 150, 30); g.fill(); g.fillStyle = '#1c3050'; g.beginPath(); g.moveTo(0, 470); g.bezierCurveTo(300, 420, 500, 560, w, 500); g.lineTo(w, 560); g.bezierCurveTo(500, 620, 300, 480, 0, 530); g.fill();
    g.strokeStyle = '#3b4456'; g.lineCap = 'round'; for (const [x0, y0, x1, y1, lw] of [[0, 150, w, 120, 16], [0, 330, w, 360, 22], [120, 0, 160, h, 14], [760, 0, 700, h, 16], [0, 600, w, 590, 14], [300, 0, 980, h, 12]]) {g.lineWidth = lw; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke();}
    g.strokeStyle = '#4a5468'; g.lineWidth = 30; g.beginPath(); g.moveTo(440, h); g.lineTo(450, 0); g.stroke();
    g.strokeStyle = '#bfe0ff'; g.lineWidth = 26; g.beginPath(); g.moveTo(442, h); g.lineTo(447, 345); g.lineTo(740, 352); g.lineTo(712, 0); g.stroke();
    g.strokeStyle = '#3a8dff'; g.lineWidth = 18; g.stroke();
    g.fillStyle = '#ffa31a'; g.beginPath(); g.arc(446, 430, 22, 0, 7); g.fill(); g.fillStyle = '#1d1d24'; rr(g, 434, 422, 24, 16, 4); g.fill(); g.fillStyle = '#ffa31a'; g.beginPath(); g.arc(446, 430, 5, 0, 7); g.fill();
    g.fillStyle = '#ffffff'; g.beginPath(); g.arc(443, 540, 30, 0, 7); g.fill(); g.fillStyle = '#3a8dff'; g.beginPath(); g.moveTo(443, 515); g.lineTo(463, 560); g.lineTo(443, 550); g.lineTo(423, 560); g.closePath(); g.fill();
    g.fillStyle = 'rgba(14,18,26,0.92)'; rr(g, 24, 24, 330, 130, 22); g.fill(); g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(60, 120); g.lineTo(60, 70); g.lineTo(90, 70); g.lineTo(90, 52); g.lineTo(120, 82); g.lineTo(90, 112); g.lineTo(90, 94); g.lineTo(82, 94); g.lineTo(82, 120); g.closePath(); g.fill();
    T(g, '450 m', 150, 89, '700 48px Poppins', '#ffffff', 'left');   // ohne Straßennamen: der stand genau in Höhe der Quellenzeile
    g.fillStyle = 'rgba(14,18,26,0.92)'; rr(g, 24, h - 96, w - 48, 72, 22); g.fill(); T(g, '17:58', 60, h - 60, '700 36px Poppins', '#ffffff', 'left'); T(g, '16 min · 7,4 km', 190, h - 60, '500 32px Poppins', '#a9b6cc', 'left');};
  const tch = screen(0.25, 0.153, 1024, 626, mapDraw, V(0.15, -0.396, -0.622), -0.1, 0.08, 1.2);
  frame(tch, 0.25, 0.153); put('soft', new THREE.BoxGeometry(0.1, 0.06, 0.03), [0.15, -0.4, -0.645]);
  const climT = tex(1024, 96, (g, w, h) => {g.fillStyle = '#07080b'; g.fillRect(0, 0, w, h); T(g, '21,5°', 90, 50, '600 46px Poppins', '#ffffff'); T(g, '21,5°', w - 90, 50, '600 46px Poppins', '#ffffff');
    T(g, 'AUTO', w / 2, 50, '700 34px Poppins', '#6fd2ff'); g.strokeStyle = '#9fb4d8'; g.lineWidth = 4; for (const x of [260, 360, 664, 764]) {g.beginPath(); g.arc(x, 48, 18, 0, 7); g.stroke();}});
  {const c = V(0.15, -0.5, -0.655); put('gloss', rbox(0.26, 0.032, 0.012, 0.006), [c.x, c.y, c.z], [0.1, -0.1, 0]);
    mesh(new THREE.PlaneGeometry(0.25, 0.023), S(0x050608, {emissive: 0xffffff, emissiveMap: climT, emissiveIntensity: 1, roughness: 0.2}), [c.x - 0.0006, c.y + 0.0006, c.z + 0.0064], [0.1, -0.1, 0]);}

  // ---------------------------------------------------------------- Sonnenbrille und Parkschein auf dem Armaturenbrett
  {const c = onTop(0.0, 0.75, 0.002), sg = new THREE.Group(); sg.position.copy(c); sg.rotation.set(-1.0 - Math.atan(slope), 0.3, 0, 'YXZ'); sg.scale.setScalar(0.82); G.add(sg);
    const lensM = S(0x141a24, {roughness: 0.04, metalness: 0.75});
    for (const s of [-1, 1]) {const l = new THREE.Mesh(new THREE.CircleGeometry(0.026, 32), lensM); l.scale.set(1.18, 0.82, 1); l.position.set(s * 0.034, 0.027, 0); sg.add(l);
      const r = new THREE.Mesh(new THREE.TorusGeometry(0.026, 0.0022, 6, 40), MAT.rub); r.scale.set(1.18, 0.82, 1); r.position.copy(l.position); sg.add(r);
      const tmp = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.003, 0.003), MAT.rub); tmp.position.set(s * 0.012, 0.02 + s * 0.004, -0.008); sg.add(tmp);}   // Bügel eingeklappt
    const br = new THREE.Mesh(new THREE.TorusGeometry(0.008, 0.0018, 6, 16, PI), MAT.rub); br.position.set(0, 0.04, 0.001); sg.add(br);}
  {const pT = tex(256, 160, (g, w, h) => {g.fillStyle = '#f3f1ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#5f86c4'; g.fillRect(0, 0, w, 26); g.fillStyle = 'rgba(70,70,80,0.35)';
      for (let i = 0; i < 6; i++) g.fillRect(18, 44 + i * 16, 120 + (i * 37) % 90, 6); for (let x = 170; x < 240; x += 5) g.fillRect(x, 60, (x * 7) % 3 + 1, 70);});
    const c = onTop(-0.27, 1.05, 0.0); mesh(new THREE.PlaneGeometry(0.085, 0.052), S(0xffffff, {map: pT, roughness: 0.9, side: THREE.DoubleSide}), [c.x, c.y + 0.019, c.z + 0.012], [-0.55, 0.12, 0.04]);}

  // ---------------------------------------------------------------- Lenkrad (unten links angeschnitten), wheel.rotation.z lenkt
  const wheelG = new THREE.Group(); wheelG.position.set(-0.15, -0.365, -0.5); wheelG.rotation.x = -0.33; G.add(wheelG);
  const wheel = new THREE.Group(); wheelG.add(wheel);
  {const rim = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.021, 16, 72), MAT.wlea); wheel.add(rim);
    const spM = S(0x3c3f46, {metalness: 0.6, roughness: 0.35});
    const spk = BGU.mergeGeometries([rbox(0.13, 0.05, 0.022, 0.012).translate(-0.095, -0.01, 0.006), rbox(0.13, 0.05, 0.022, 0.012).translate(0.095, -0.01, 0.006), rbox(0.05, 0.13, 0.02, 0.012).translate(0, -0.11, 0.004)].map(g => g.index ? g.toNonIndexed() : g));
    wheel.add(new THREE.Mesh(spk, spM));
    const hub = new THREE.Mesh(rbox(0.12, 0.1, 0.04, 0.03, 4), MAT.wlea); hub.position.set(0, -0.012, 0.02); wheel.add(hub);
    const emb = new THREE.Mesh(new THREE.CircleGeometry(0.018, 32), MAT.alu); emb.position.set(0, -0.012, 0.0405); emb.scale.set(1.4, 1, 1); wheel.add(emb);   // Emblemfläche ohne Marke
    const btT = tex(256, 128, (g, w, h) => {g.fillStyle = '#0d0e11'; rr(g, 0, 0, w, h, 26); g.fill(); g.strokeStyle = '#c9d2df'; g.fillStyle = '#c9d2df'; g.lineWidth = 6;
      g.beginPath(); g.arc(64, 64, 34, 0, 7); g.stroke(); T(g, '+', 64, 62, '600 44px Poppins', '#c9d2df'); g.beginPath(); g.moveTo(170, 44); g.lineTo(200, 64); g.lineTo(170, 84); g.closePath(); g.fill(); g.fillRect(206, 44, 7, 40);});
    for (const s of [-1, 1]) {const b = new THREE.Mesh(new THREE.PlaneGeometry(0.075, 0.037), S(0xffffff, {map: btT, roughness: 0.2, emissive: 0xffffff, emissiveMap: btT, emissiveIntensity: 0.12})); b.position.set(s * 0.09, -0.01, 0.0175); wheel.add(b);}}

  // ---------------------------------------------------------------- Handy in der Halterung an der Lüftung (rechts vom Lenkrad)
  const PH = {w: 0.0785, h: 0.163, d: 0.0085, sw: 0.0725, sh: 0.1565};
  const phC = at(842, 1270, 0.6), phone = new THREE.Group(); phone.position.copy(phC); phone.rotation.set(0.04, -0.06, 0); G.add(phone);
  const phT = canvasTex(540, 1166, () => {}); phT.anisotropy = 16; const pg = phT.image.getContext('2d');
  {const body = new THREE.Mesh(rbox(PH.w, PH.h, PH.d, 0.011, 4), S(0x3a3d44, {metalness: 0.7, roughness: 0.3})); body.position.z = -PH.d / 2; phone.add(body);
    const holderM = MAT.rub;
    // Halter: Rückplatte, seitliche Klemmbacken, zwei Füße unten, Kugelgelenk
    const hp = (geo, x, y, z) => {const m = new THREE.Mesh(geo, holderM); m.position.set(x, y, z); phone.add(m); return m;};
    hp(rbox(0.058, 0.07, 0.008, 0.006), 0, -0.005, -PH.d - 0.004);
    for (const s of [-1, 1]) hp(rbox(0.012, 0.03, 0.016, 0.004), s * (PH.w / 2 + 0.0045), 0.004, -PH.d / 2 - 0.002);
    for (const s of [-1, 1]) hp(rbox(0.014, 0.008, 0.014, 0.003), s * 0.02, -PH.h / 2 - 0.0035, -PH.d / 2 - 0.001);
    hp(new THREE.SphereGeometry(0.009, 16, 12), 0, -0.012, -PH.d - 0.014);}
  const phM = new THREE.MeshStandardMaterial({color: 0x040506, roughness: 0.1, metalness: 0.15, emissive: 0xffffff, emissiveMap: phT, emissiveIntensity: 1.05});
  const phS = new THREE.Mesh(new THREE.PlaneGeometry(PH.sw, PH.sh), phM); phS.position.z = 0.0003; phone.add(phS);
  // Arm vom Kugelgelenk zur Lüftungslamelle (läuft vor dem Wulst vorbei)
  {phone.updateMatrix(); const ball = V(0, -0.012, -PH.d - 0.014).applyMatrix4(phone.matrix), knee = V(ball.x, vC.y + 0.004, ball.z - 0.004), clip = V(ball.x, vC.y + 0.004, vC.z + 0.004);
    for (const [a, b, r] of [[ball, knee, 0.0055], [knee, clip, 0.0055]]) {const d = b.clone().sub(a); putM('rub', new THREE.CylinderGeometry(r, r, d.length(), 10), basis(d, V(0, 0, 1), a.clone().add(b).multiplyScalar(0.5)));}
    putM('rub', new THREE.SphereGeometry(0.0062, 10, 8), new THREE.Matrix4().makeTranslation(knee.x, knee.y, knee.z));
    put('rub', rbox(0.02, 0.012, 0.022, 0.003), [clip.x, clip.y, clip.z - 0.006]);}
  const phoneDraw = (state, op = {}) => {const g = pg, w = 540, h = 1166; g.clearRect(0, 0, w, h);
    const bar = (col) => {T(g, '17:42', 64, 52, '600 34px Poppins', col, 'left'); g.fillStyle = col; for (let i = 0; i < 4; i++) g.fillRect(392 + i * 12, 62 - i * 7, 8, 8 + i * 7);
      g.strokeStyle = col; g.lineWidth = 3; rr(g, 448, 38, 48, 26, 7); g.stroke(); g.fillRect(452, 42, 32, 18);};
    if (state === 'off') {g.fillStyle = '#000'; g.fillRect(0, 0, w, h); phM.emissiveIntensity = 0; phT.needsUpdate = true; return;}
    phM.emissiveIntensity = state === 'fine' ? 0.6 : 1.0;
    if (state === 'lock') {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#1d2b4a'); gr.addColorStop(1, '#3d3550'); g.fillStyle = gr; g.fillRect(0, 0, w, h); bar('#ffffff');
      T(g, '17:42', w / 2, 300, '800 170px "Inter Tight"', '#ffffff'); T(g, 'Mittwoch, 9. Dezember', w / 2, 420, '500 36px Poppins', '#dfe6f3');}
    else if (state === 'warn') {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#151922'); gr.addColorStop(1, '#0d1016'); g.fillStyle = gr; g.fillRect(0, 0, w, h); bar('#ffffff');
      T(g, 'Warnung', w / 2, 128, '600 38px Poppins', '#ffb52e');
      const cg = g.createLinearGradient(0, 180, 0, 920); cg.addColorStop(0, '#ffbe3b'); cg.addColorStop(1, '#ff8f0f'); g.fillStyle = cg; rr(g, 26, 180, w - 52, 760, 56); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(w / 2, 375, 125, 0, 7); g.fill();
      // Kamera-Symbol
      g.fillStyle = '#1d1d24'; rr(g, w / 2 - 82, 325, 164, 112, 22); g.fill(); rr(g, w / 2 - 34, 300, 68, 34, 10); g.fill();
      g.fillStyle = '#ffffff'; g.beginPath(); g.arc(w / 2, 381, 38, 0, 7); g.fill(); g.fillStyle = '#1d1d24'; g.beginPath(); g.arc(w / 2, 381, 24, 0, 7); g.fill();
      g.fillStyle = '#ffb52e'; g.beginPath(); g.arc(w / 2 + 56, 345, 9, 0, 7); g.fill();
      T(g, 'Blitzer', w / 2, 585, '700 86px Poppins', '#1d1d24'); T(g, 'in ' + (op.dist ?? '300 m'), w / 2, 722, '800 100px "Inter Tight"', '#1d1d24');
      T(g, 'fest installiert', w / 2, 858, '500 38px Poppins', 'rgba(29,29,36,0.78)');
      g.fillStyle = '#2a303c'; rr(g, 60, 990, w - 120, 22, 11); g.fill(); g.fillStyle = '#ffb52e'; rr(g, 60, 990, (w - 120) * 0.68, 22, 11); g.fill();
      T(g, (op.speed ?? 63) + ' km/h', 64, 1080, '800 54px "Inter Tight"', '#ffffff', 'left'); T(g, 'max. 50', w - 64, 1080, '700 44px Poppins', '#ffb52e', 'right');}
    else if (state === 'fine') {g.fillStyle = '#dcd8d0'; g.fillRect(0, 0, w, h); bar('#2a2a33');
      g.fillStyle = '#ffffff'; rr(g, 26, 110, w - 52, 1000, 44); g.fill(); g.fillStyle = '#ff9a1a'; rr(g, 26, 110, w - 52, 26, [44, 44, 0, 0]); g.fill();
      T(g, 'Bußgeld', w / 2, 220, '700 58px Poppins', '#2a2a33');
      T(g, '75 €', w / 2, 420, '800 196px "Inter Tight"', '#1d1d24');
      g.fillStyle = '#ff9a1a'; rr(g, 70, 540, w - 140, 132, 66); g.fill(); T(g, '+ 1 Punkt', w / 2, 608, '800 84px "Inter Tight"', '#ffffff');
      T(g, 'Blitzer-App', w / 2, 760, '600 46px Poppins', '#2a2a33'); T(g, 'während der Fahrt', w / 2, 818, '500 40px Poppins', '#5a5a66');
      g.fillStyle = '#dcd8d0'; for (let i = 0; i < 4; i++) {rr(g, 80, 900 + i * 40, 300 - (i % 2) * 90, 14, 7); g.fill();}}
    phT.needsUpdate = true;};

  // ---------------------------------------------------------------- Head-up-Display (virtuelles Bild, immer obenauf, unverzerrt parallel zur Bildebene)
  const hudT = canvasTex(1560, 520, () => {}); hudT.anisotropy = 16; const hg = hudT.image.getContext('2d');
  const HUDP = {u: 420, v: 1234, w: 560, d: 2.4};
  const hudSize = [HUDP.w / W * 2 * TX * HUDP.d, HUDP.w / 3 / H * 2 * TY * HUDP.d];
  const hudM = new THREE.MeshBasicMaterial({map: hudT, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false, opacity: 0.96});
  const hudMesh = mesh(new THREE.PlaneGeometry(...hudSize), hudM, at(HUDP.u, HUDP.v, HUDP.d).toArray()); hudMesh.renderOrder = 20;
  const hudDraw = (speed, limit, blink = '') => {const g = hg, w = 1560, h = 520; g.clearRect(0, 0, w, h);
    // Blinker über dem Tempo (grüne Pfeile wie im Kombiinstrument), nur im Ein-Takt
    for (const [k, cx, d] of [['L', 600, -1], ['R', 830, 1]]) {const on = blink === k; g.shadowColor = on ? 'rgba(90,240,140,0.9)' : 'rgba(0,0,0,0)'; g.shadowBlur = on ? 20 : 0; g.fillStyle = on ? '#6cf0a0' : 'rgba(200,242,255,0.16)';
      g.beginPath(); g.moveTo(cx + d * 48, 82); g.lineTo(cx + d * 4, 40); g.lineTo(cx + d * 4, 64); g.lineTo(cx - d * 44, 64); g.lineTo(cx - d * 44, 100); g.lineTo(cx + d * 4, 100); g.lineTo(cx + d * 4, 124); g.closePath(); g.fill();}
    g.shadowColor = 'rgba(80,205,255,0.85)'; g.shadowBlur = 22;
    // Navigation links: Pfeil geradeaus und Entfernung (die drei Abstandsbalken darunter sind entfallen: unklares „≡“, das genau auf dem Parkschein saß)
    g.fillStyle = '#c8f2ff'; g.beginPath(); g.moveTo(150, 120); g.lineTo(205, 185); g.lineTo(170, 185); g.lineTo(170, 270); g.lineTo(130, 270); g.lineTo(130, 185); g.lineTo(95, 185); g.closePath(); g.fill();
    T(g, '450 m', 150, 320, '600 46px Poppins', '#c8f2ff');
    // Tempo groß
    g.fillStyle = '#effcff'; g.font = '800 310px "Inter Tight"'; g.textAlign = 'right'; g.textBaseline = 'alphabetic'; g.fillText(String(speed), 860, 370);
    T(g, 'km/h', 885, 340, '600 70px Poppins', '#bdeeff', 'left');
    // Tempolimit als rundes Schild (einziges Rot im Innenraum)
    g.shadowBlur = 16; g.shadowColor = 'rgba(0,0,0,0.35)'; const cx = 1300, cy = 250, r = 140;
    g.fillStyle = 'rgba(255,255,255,0.95)'; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill(); g.shadowBlur = 0;
    g.lineWidth = 30; g.strokeStyle = '#d42a32'; g.beginPath(); g.arc(cx, cy, r - 18, 0, 7); g.stroke();
    T(g, String(limit), cx, cy + 8, '800 128px "Inter Tight"', '#1d1d24'); hudT.needsUpdate = true;};

  // ---------------------------------------------------------------- Licht: kühles Fülllicht von oben aus Richtung Scheibe (eines der höchstens zwei eigenen Lichter)
  const fill = new THREE.PointLight(0xdce8ff, o.fill ?? 1.6, 2.6, 1.5); fill.position.set(0.05, 0.12, -0.35); G.add(fill);

  // ---------------------------------------------------------------- zusammenfassen
  for (const k in parts) {const m = new THREE.Mesh(BGU.mergeGeometries(parts[k]), MAT[k]); m.receiveShadow = true; m.name = 'cockpit_' + k; G.add(m);}
  G.traverse(m => {if (m.isMesh) {m.castShadow = false; m.frustumCulled = false;}});

  const hud = {mesh: hudMesh, set(speed = 63, limit = 50, blink = '') {cur = {speed, limit}; hudDraw(speed, limit, blink); drvDraw(drv.t.image.getContext('2d'), 1200, 400); drv.t.needsUpdate = true;}};
  const ph = {mesh: phS, state: 'warn', set(state = 'warn', op = {}) {const k = state + JSON.stringify(op); if (k === this.key) return; this.key = k; this.state = state; phoneDraw(state, op);},
    screenPos() {cam.updateMatrixWorld(); phS.updateWorldMatrix(true, false); const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => V(a * PH.sw / 2, b * PH.sh / 2, 0).applyMatrix4(phS.matrixWorld).project(cam));
      const xs = c.map(p => (p.x + 1) / 2 * W), ys = c.map(p => (1 - p.y) / 2 * H), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      return {x: (x0 + x1) / 2, y: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0, x0, y0, x1, y1};}};
  hud.set(o.speed ?? 63, o.limit ?? 50); ph.set(o.phone ?? 'warn');
  RP.push(G.getObjectByName('cockpit_fabR'));
  return {group: G, hud, phone: ph, wheel, rightPillar: RP};
}
