// Modell-Motive (statt Knete) für die Galerie-Thumbnails: node thumbs/modell_render.mjs <name> [cam.json]
// Öffnet die Videoseite als Standbild, blendet Hintergrund, Bodenschatten, Texte und die anderen Stationen aus und rendert das Modell freigestellt
// nach thumbs/motive_modell/<name>.png (transparent, 1800 × 1800 in doppelter Auflösung). Danach: node thumbs/render_galerie_alle.mjs <name> mit DIR=motive_modell.
import {launch} from '../kit/gpu.mjs';
import fs from 'node:fs';
const CFG = {
  // 100-Tage-Plan: Landtag mit Punkteplan und Kalender, nach beiden Haken (v = 50); nur die erste Station auf einem kurzen Birkensockel
  hunderttage: {url: 'hunderttage/plan.html?t=50', hideX: 2.95, board: {w: 16.5, x0: -3.1, x1: 3.2}, cam: {dir: [-0.42, 0.62, 0.92], fov: 26}},
  // Ordnungsruf: Reichstag mit roter Nadel und dem Geldstapel im Saal (alte Zeit ≈ 31,4 s); Statistik-Sockel rechts ausgeblendet
  ordnungsruf: {url: 'ordnungsruf/video.html?t=33.1', hideX: 3.3, cam: {dir: [-0.5, 1.05, 0.85], fov: 26}},
  // Israel: Knesset auf dem Birkensockel mit farbigen Koalitionssitzen und roter 61-Fahne (Schlussbild), Licht wie im Video (Blaue Stunde)
  // Wirecard: der offene Tresor mit rotem Innenlicht (Hook, v = 6,6), ohne Boden und Nebel
  wirecard: {url: 'wirecard/video.html?thumb&clean&t=6.6', hideX: 99, cam: {dir: [0.12, 0.3, 1.0], fov: 26}},
  // Dexit: nur das angehobene goldene Deutschland (mit Reichstag und Häusern), alles Flache am Boden ausgeblendet
  dexit: {url: 'dexit/video.html?clean&t=6', hideX: 99, minY: 0.3, cam: {dir: [-0.25, 1.0, 0.75], fov: 26}},
  // Superwahljahr: die fünf angehobenen Papierländer mit Wappen, Etiketten, Wahrzeichen und rotem Faden (Schlussbild), alles Flache ausgeblendet
  wahljahr: {url: 'wahljahr/video.html?thumb&t=59.3', hideX: 99, minY: 0.12, deep: true, cam: {dir: [0, 1.0, 0.72], fov: 26}},
  // AfD-Verbot (Bundesrat): Podest mit angehobener Deutschlandkarte in Ja/Nein/Enthaltung, schwarz-rot-goldenem Ring und Abgeordneten (v = 22,4), Stil 2 hell, Stil 3 Miniatur
  afd_s2: {url: 'afdverbot/video.html?s=2&thumb=1.5&t=22.4', hideX: 99, minY: 0.01, cam: {dir: [-0.12, 1.25, 1.0], fov: 26}},
  afd_s3: {url: 'afdverbot/video.html?s=3&thumb=1.5&t=22.4', hideX: 99, minY: 0.01, cam: {dir: [-0.12, 1.25, 1.0], fov: 26}},
  // Abschiebungen: Fallblatt-Tafel mit roten „GESCHEITERT“-Zeilen über dem Check-in, Reisende, auf einem Terrazzo-Sockel (v = 3,2)
  abschiebung: {url: 'abschiebung/video.html?thumb&t=3.2', hideX: 99, cam: {dir: [-0.3, 0.42, 1.0], fov: 26}},
  // Grüne allein: nur die Landschaftsplatte (Autobahn mit „130“, Windräder, Kraftwerk mit „2030“, Lohnzettel „15 €“, Fahrkarte „49 €“, Haken), Szene aus globalThis.LAND
  gruene: {url: 'gruene/video.html?t=53', glob: 'LAND', matte: true, xRange: [-8.2, 8.2], cam: {dir: [-0.5, 0.9, 0.85], fov: 26}},
  israel: {url: 'israel/video.html?sky=' + (process.env.SKY || '2') + '&t=80', hideX: 99, cam: {dir: [-0.45, 1.0, 0.9], fov: 26}},
};
const name = process.argv[2], cfg = {...CFG[name]}; if (!cfg.url) throw new Error('unbekannt: ' + name);
if (process.argv[3]) cfg.cam = JSON.parse(process.argv[3]);
const S = 1800, PR = 2, out = process.env.OUT || `thumbs/motive_modell/${name}.png`;
const b = await launch();
const p = await b.newPage({viewport: {width: S, height: S}, deviceScaleFactor: 1}); p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://localhost:8780/' + cfg.url); await p.waitForFunction('window.ready===true', null, {timeout: 300000});
const info = await p.evaluate(async ({cfg, S, PR}) => {
  const {renderer} = window.DBG, {scene, cam} = cfg.glob ? window[cfg.glob] : window.DBG, THREE = window.DBG.THREE || (await import('three'));   // glob: Szenen, die ihre Szene unter einem eigenen Namen ablegen (z. B. gruene → LAND)
  document.head.insertAdjacentHTML('beforeend', '<style>html,body{background:transparent!important;overflow:hidden}body>*:not(#gl){display:none!important}#gl{left:0;top:0}</style>');
  scene.background = null; scene.fog = null; let hidden = 0;
  const box = new THREE.Box3(), c = new THREE.Vector3();
  // deep: Szenen, die alles in einer Gruppe sammeln (z. B. wahljahr), eine Ebene tiefer durchgehen
  for (const o of cfg.deep ? scene.children.flatMap(o => o.isGroup ? [...o.children] : [o]) : [...scene.children]) {
    if (o.isLight || o.isCamera) continue;
    // xRange: bei Instanzen (Bäume, Autos über mehrere Platten) einzelne Instanzen außerhalb des Bereichs auf Größe null setzen
    if (cfg.xRange && o.isInstancedMesh) {const m4 = new THREE.Matrix4(), pp = new THREE.Vector3(), z0 = new THREE.Matrix4().makeScale(0, 0, 0); o.updateMatrixWorld(true);
      for (let i = 0; i < o.count; i++) {o.getMatrixAt(i, m4); pp.setFromMatrixPosition(m4).applyMatrix4(o.matrixWorld); if (pp.x < cfg.xRange[0] || pp.x > cfg.xRange[1]) o.setMatrixAt(i, z0);}
      o.instanceMatrix.needsUpdate = true; o.boundingBox = null; o.boundingSphere = null; continue;}
    if (o.isMesh && o.material && o.material.isShadowMaterial) {o.visible = false; continue;}
    if (cfg.board && o.isMesh && o.geometry.type === 'BoxGeometry' && Math.abs(o.geometry.parameters.width - cfg.board.w) < 0.01) {
      const P = o.geometry.parameters, w = cfg.board.x1 - cfg.board.x0, k = w / P.width;
      o.geometry = new THREE.BoxGeometry(w, P.height, P.depth); o.position.x = (cfg.board.x0 + cfg.board.x1) / 2;
      o.material = o.material.map(m => {const n = m.clone(); if (m.map) {n.map = m.map.clone(); n.map.repeat.set(m.map.repeat.x * k, m.map.repeat.y); n.map.needsUpdate = true;} return n;});
      continue;}
    box.setFromObject(o); if (box.isEmpty()) continue; box.getCenter(c);
    if (cfg.minY !== undefined && box.max.y < cfg.minY) {o.visible = false; hidden++; continue;}
    if (c.x > (cfg.hideX ?? 99) || (cfg.xRange && (c.x < cfg.xRange[0] || c.x > cfg.xRange[1]))) {o.visible = false; hidden++; continue;}   // xRange: nur Teile mit Mitte in diesem Bereich bleiben stehen
    // flache Bodenschilder (Beschriftungen auf dem Weg) weglassen
    if (o.isMesh && o.geometry.type === 'PlaneGeometry' && Math.abs(o.rotation.x + Math.PI / 2) < 1e-3 && o.position.y < 0.03 && o.position.y > 0) {o.visible = false; hidden++;}
  }
  renderer.setPixelRatio(PR); renderer.setSize(S, S, true);
  cam.aspect = 1; cam.fov = cfg.cam.fov; cam.updateProjectionMatrix(); scene.updateMatrixWorld(true);
  // Kamera so weit zurücksetzen, dass alle sichtbaren Teile mit Rand ins Bild passen, und das Modell mittig rücken
  const pts = [], bb = new THREE.Box3(), all = new THREE.Box3();
  scene.traverse(o => {if (!o.isMesh || o.isInstancedMesh) return; let vis = true; o.traverseAncestors(a => {if (!a.visible) vis = false;}); if (!vis || !o.visible) return;
    o.geometry.boundingBox ?? o.geometry.computeBoundingBox(); bb.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); if (bb.isEmpty() || bb.getSize(c).length() > 30) return; all.union(bb);
    for (let i = 0; i < 8; i++) pts.push(new THREE.Vector3(i & 1 ? bb.max.x : bb.min.x, i & 2 ? bb.max.y : bb.min.y, i & 4 ? bb.max.z : bb.min.z));});
  const dir = new THREE.Vector3(...cfg.cam.dir).normalize(), tgt = all.getCenter(new THREE.Vector3()), q = new THREE.Vector3(), M_ = 1 - (cfg.cam.margin ?? 0.04);
  const place = d => {cam.position.copy(tgt).addScaledVector(dir, d); cam.lookAt(tgt); cam.updateMatrixWorld(); let x0 = 9, x1 = -9, y0 = 9, y1 = -9;
    for (const p of pts) {q.copy(p).project(cam); x0 = Math.min(x0, q.x); x1 = Math.max(x1, q.x); y0 = Math.min(y0, q.y); y1 = Math.max(y1, q.y);} return {x0, x1, y0, y1};};
  const fitD = () => {let lo = 0.5, hi = 80; for (let i = 0; i < 40; i++) {const m = (lo + hi) / 2, e = place(m); if (Math.max(-e.x0, e.x1, -e.y0, e.y1) > M_) lo = m; else hi = m;} return hi;};
  let d = fitD();
  for (let k = 0; k < 4; k++) {const e = place(d), hh = d * Math.tan(cam.fov * Math.PI / 360), right = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 0), up = new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, 1);
    tgt.addScaledVector(right, (e.x0 + e.x1) / 2 * hh).addScaledVector(up, (e.y0 + e.y1) / 2 * hh); d = fitD();}
  const e = place(d);
  // Seiten ohne Alpha-Kanal (z. B. gruene): einmal vor Schwarz und einmal vor Weiß rendern, Deckkraft aus dem Unterschied (Differenz-Freistellung)
  if (cfg.matte || !renderer.getContextAttributes().alpha) {const grab = col => {renderer.setRenderTarget(null); renderer.setClearColor(col, 1); renderer.render(scene, cam);
      const c = document.createElement('canvas'); c.width = renderer.domElement.width; c.height = renderer.domElement.height; const x = c.getContext('2d'); x.drawImage(renderer.domElement, 0, 0); return x.getImageData(0, 0, c.width, c.height);};
    const B = grab(0x000000), Wt = grab(0xffffff), o = new ImageData(B.width, B.height), b = B.data, w = Wt.data, q = o.data;
    for (let i = 0; i < b.length; i += 4) {const a = 1 - ((w[i] - b[i]) + (w[i + 1] - b[i + 1]) + (w[i + 2] - b[i + 2])) / 765;
      if (a <= 0.002) {q[i + 3] = 0; continue;} for (let k = 0; k < 3; k++) q[i + k] = Math.min(255, b[i + k] / a); q[i + 3] = Math.round(255 * Math.min(1, a));}
    const c = document.createElement('canvas'); c.width = o.width; c.height = o.height; c.getContext('2d').putImageData(o, 0, 0);
    const s2 = document.createElement('canvas'); s2.width = S; s2.height = S; const x2 = s2.getContext('2d'); x2.imageSmoothingQuality = 'high'; x2.drawImage(c, 0, 0, S, S);
    window.__matte = s2.toDataURL('image/png');}
  else renderer.render(scene, cam);
  return {hidden, d: +d.toFixed(2), tgt: tgt.toArray().map(v => +v.toFixed(2)), ext: [e.x0, e.x1, e.y0, e.y1].map(v => +v.toFixed(3))};
}, {cfg, S, PR});
const matte = await p.evaluate(() => window.__matte || null);
if (matte) fs.writeFileSync(out, Buffer.from(matte.split(',')[1], 'base64'));
else await p.screenshot({path: out, omitBackground: true, clip: {x: 0, y: 0, width: S, height: S}});
console.log('ok', name, out, JSON.stringify(info)); await b.close();
