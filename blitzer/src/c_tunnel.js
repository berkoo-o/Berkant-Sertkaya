// Durchfahrt unter dem Rathaus (Blitzer v2, Wunsch vom 09.12.2026: „mehr Action“, im Cockpit bleiben).
// Ein modernes Rathaus überspannt die Straße: helle Natursteinfassade mit Fensterbändern, Uhr auf einem geschlossenen Mittelpfeiler, darunter auf einem
// geschlossenen Band der Schriftzug „RATHAUS“ (kein Schild über Fenstern). Innen: Fliesenwände, dunkle Decke mit zwei Reihen Lichtbändern, Notausgang-Schild.
// buildTunnel(ctx, {za, zb, gaps}): za = Einfahrt (näher an der Kamera), zb = Ausfahrt, gaps = Lücken der weggelassenen Häuser je Seite (aus buildHouses).
export function buildTunnel(ctx, o) {
  const {THREE, scene, canvasTex, std, add, rbox, PI, glowSprite} = ctx;
  const {za, zb} = o, L = za - zb, H = 17.4, HC = 5.2, G = new THREE.Group(); G.name = 'tunnel'; scene.add(G);
  const stone = std(0xd8d2c6, {roughness: 0.82}), stoneD = std(0xbdb6a8, {roughness: 0.85}), roof = std(0x8d8a86), ceil = std(0x3a3d44, {roughness: 0.9});
  // Fassade zur Straße: Fensterbänder links und rechts, geschlossener Mittelpfeiler (Uhr), unten das Schriftband
  const facT = (w, h, pier) => canvasTex(Math.round(w * 64), Math.round(h * 64), (g, cw, ch) => {const s = 64; g.fillStyle = '#d8d2c6'; g.fillRect(0, 0, cw, ch);
    for (let i = 0; i < 2600; i++) {const v = Math.random() < 0.5 ? 0 : 255; g.fillStyle = `rgba(${v},${v},${v},0.05)`; g.fillRect(Math.random() * cw, Math.random() * ch, 2, 2);}
    const bandTop = pier ? 1.5 : 0.4, floors = Math.floor((h - bandTop - 0.6) / 3.2);
    for (let f = 0; f < floors; f++) {const y1 = ch - (bandTop + 0.7 + f * 3.2) * s, y0 = y1 - 2.0 * s;
      for (let x = 0.6; x + 1.3 < w - 0.4; x += 1.9) {if (pier && Math.abs(x + 0.65 - w / 2) < 2.1) continue;
        const gr = g.createLinearGradient(0, y0, 0, y1); const lit = Math.random() < 0.42; gr.addColorStop(0, lit ? '#f6d9a8' : '#4c5a72'); gr.addColorStop(1, lit ? '#e8b878' : '#252d3d');
        g.fillStyle = '#6d6a66'; g.fillRect(x * s - 4, y0 - 4, 1.3 * s + 8, (y1 - y0) + 8); g.fillStyle = gr; g.fillRect(x * s, y0, 1.3 * s, y1 - y0);
        g.fillStyle = 'rgba(40,40,44,0.8)'; g.fillRect(x * s + 0.63 * s, y0, 3, y1 - y0);}
      g.fillStyle = 'rgba(120,112,100,0.55)'; g.fillRect(0, y1 + 0.35 * s, cw, 4);}
    if (pier) {g.fillStyle = '#cfc8ba'; g.fillRect(0, ch - 1.5 * s, cw, 1.5 * s); g.fillStyle = 'rgba(90,84,76,0.5)'; g.fillRect(0, ch - 1.5 * s, cw, 3);
      g.font = '800 ' + Math.round(0.95 * s) + 'px "Inter Tight"'; g.letterSpacing = Math.round(0.25 * s) + 'px'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#4a4238'; g.fillText('RATHAUS', cw / 2, ch - 0.74 * s);}});
  // Brücke über der Fahrbahn (Unterseite = Tunneldecke)
  const front = new THREE.MeshStandardMaterial({map: facT(15, H - HC, true), roughness: 0.75});
  add(G, new THREE.BoxGeometry(15, H - HC, L), [stone, stone, roof, ceil, front, stone], 0, HC + (H - HC) / 2, (za + zb) / 2);
  // Seitenblöcke in den Lücken der Häuserreihen
  for (const s of [1, -1]) {const gp = o.gaps?.[s] ?? [za, zb], gl = gp[0] - gp[1], side = new THREE.MeshStandardMaterial({map: facT(gl, H, false), roughness: 0.75});
    const mats = s > 0 ? [stone, side, roof, stone, stone, stone] : [side, stone, roof, stone, stone, stone];
    add(G, new THREE.BoxGeometry(12.5, H, gl), mats, s * (7.5 + 6.25), H / 2, (gp[0] + gp[1]) / 2);
    add(G, new THREE.BoxGeometry(12.9, 0.5, gl + 0.2), stoneD, s * (7.5 + 6.25), H + 0.25, (gp[0] + gp[1]) / 2);}
  add(G, new THREE.BoxGeometry(15.4, 0.5, L + 0.2), stoneD, 0, H + 0.25, (za + zb) / 2);
  // Portalrahmen an der Einfahrt
  add(G, rbox(15.2, 0.42, 0.5, 0.05), stoneD, 0, HC - 0.05, za + 0.12); for (const s of [1, -1]) add(G, rbox(0.5, HC, 0.5, 0.05), stoneD, s * 7.35, HC / 2, za + 0.12);
  add(G, rbox(15.2, 0.42, 0.5, 0.05), stoneD, 0, HC - 0.05, zb - 0.12); for (const s of [1, -1]) add(G, rbox(0.5, HC, 0.5, 0.05), stoneD, s * 7.35, HC / 2, zb - 0.12);
  // Uhr auf dem Mittelpfeiler
  {const cT = canvasTex(512, 512, (g, w, h) => {g.fillStyle = '#f5f2ea'; g.beginPath(); g.arc(w / 2, h / 2, w / 2 - 4, 0, 7); g.fill(); g.strokeStyle = '#3a3630'; g.lineWidth = 18; g.stroke();
      for (let i = 0; i < 12; i++) {const a = i * PI / 6; g.lineWidth = i % 3 ? 8 : 16; g.beginPath(); g.moveTo(w / 2 + Math.cos(a) * 190, h / 2 + Math.sin(a) * 190); g.lineTo(w / 2 + Math.cos(a) * 225, h / 2 + Math.sin(a) * 225); g.stroke();}
      const hand = (a, l, wd) => {g.lineWidth = wd; g.lineCap = 'round'; g.beginPath(); g.moveTo(w / 2, h / 2); g.lineTo(w / 2 + Math.sin(a) * l, h / 2 - Math.cos(a) * l); g.stroke();};
      hand((5 + 42 / 60) * PI / 6, 120, 20); hand(42 * PI / 30, 180, 12);});
    add(G, new THREE.CylinderGeometry(1.25, 1.25, 0.16, 48).rotateX(PI / 2), stoneD, 0, 12.2, za + 0.08);
    add(G, new THREE.CircleGeometry(1.08, 48), new THREE.MeshStandardMaterial({map: cT, roughness: 0.5, emissive: 0xfff3df, emissiveIntensity: 0.25, emissiveMap: cT}), 0, 12.2, za + 0.17, false);}
  // Innen: Fliesen, Lichtbänder, Notausgang
  const tileT = canvasTex(512, 256, (g, w, h) => {g.fillStyle = '#aab3bd'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(255,255,255,0.18)';
    for (let y = 0; y < h; y += 32) for (let x = 0; x < w; x += 64) g.fillRect(x + 2, y + 2, 60, 28);
    g.fillStyle = '#5d7fa3'; g.fillRect(0, h * 0.62, w, 10); g.fillStyle = 'rgba(40,44,50,0.45)'; g.fillRect(0, h * 0.8, w, h * 0.2);}, {rep: [L / 4, 1]});
  const tileM = new THREE.MeshStandardMaterial({map: tileT, roughness: 0.4});
  for (const s of [1, -1]) {const p = add(G, new THREE.PlaneGeometry(L, HC), tileM, s * 7.44, HC / 2, (za + zb) / 2, false); p.rotation.y = -s * PI / 2;}
  const ledM = new THREE.MeshStandardMaterial({color: 0xffffff, emissive: 0xfff0d8, emissiveIntensity: 2.4});
  for (let z = za - 1.6; z > zb + 1.0; z -= 3.0) for (const x of [-2.1, 2.1]) {add(G, new THREE.BoxGeometry(0.34, 0.06, 1.9), ledM, x, HC - 0.04, z, false);
    const gs = glowSprite('255,236,205', 1.3, 0.5); gs.position.set(x, HC - 0.2, z); G.add(gs);}
  {const nT = canvasTex(256, 128, (g, w, h) => {g.fillStyle = '#1f8a4c'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff'; g.font = '700 30px Poppins'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('Notausgang', w / 2 + 28, h / 2);
      g.fillRect(28, 40, 12, 12); g.fillRect(30, 54, 8, 26); g.fillRect(40, 58, 18, 5); g.fillRect(26, 78, 6, 20); g.fillRect(36, 78, 6, 20);});
    const ns = add(G, new THREE.PlaneGeometry(0.9, 0.45), new THREE.MeshStandardMaterial({map: nT, emissive: 0xffffff, emissiveMap: nT, emissiveIntensity: 0.7}), -7.4, 2.7, (za + zb) / 2, false); ns.rotation.y = PI / 2;}
  const lamp = new THREE.PointLight(0xffe6c4, 7, 14, 1.6); lamp.position.set(0.6, HC - 0.6, (za + zb) / 2); G.add(lamp);
  return {group: G, za, zb, inside: z => z < za && z > zb};
}
