// Drei Stiltests für „Dein Gutschein läuft ab“ (Wunsch des Nutzers 04.12.2026: „Andere Animationsstyle“), jeweils derselbe Moment: der Gutschein und das Fristende 31.12.2029.
// stiltest.html?s=1  Pop-up-Buch aus Papier   ?s=2  flache 2D-Grafik   ?s=3  Schreibtisch bei Nacht
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
await Promise.all(['800 90px "Inter Tight"', '600 40px Poppins', '500 40px Poppins'].map(f => document.fonts.load(f)));
const s = +(new URLSearchParams(location.search).get('s') || 1);
const W = 1080, H = 1920, PI = Math.PI, RED = 0xE01E2B;
const tex = (w, h, draw) => {const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;};
const T2 = (g, str, x, y, font, col, align = 'center') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = 'middle'; g.fillText(str, x, y);};
const add = (par, geo, m, x = 0, y = 0, z = 0) => {const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; par.add(o); return o;};
const rbox = (w, h, d, r) => new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 1e-3, h / 2 - 1e-3, d / 2 - 1e-3));
const voucherTex = (paper = '#fbf8f1', ink = '#2b2b38', acc = '#5b4a9a') => tex(840, 540, (g, w, h) => {g.fillStyle = paper; g.beginPath(); g.roundRect(0, 0, w, h, 30); g.fill();
  g.strokeStyle = acc; g.lineWidth = 10; g.setLineDash([24, 16]); g.beginPath(); g.roundRect(28, 28, w - 56, h - 56, 20); g.stroke(); g.setLineDash([]);
  T2(g, 'GUTSCHEIN', w / 2, 135, '800 92px "Inter Tight"', acc); T2(g, '50 €', w / 2, 285, '800 170px "Inter Tight"', ink); T2(g, 'Weihnachten 2026', w / 2, 430, '600 46px Poppins', '#8d867c');});

function three(bg) {const r = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true}); r.setSize(W, H, false); r.setPixelRatio(1);
  r.toneMapping = THREE.ACESFilmicToneMapping; r.outputColorSpace = THREE.SRGBColorSpace; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
  const sc = new THREE.Scene(); sc.background = bg; sc.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), 0.04).texture; sc.environmentIntensity = 0.35;
  const cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 80); return {r, sc, cam};}
const sun = (sc, c, i, p, ext = 4) => {const l = new THREE.DirectionalLight(c, i); l.position.set(...p); l.castShadow = true; l.shadow.mapSize.set(4096, 4096); l.shadow.radius = 4; l.shadow.bias = -0.0004;
  Object.assign(l.shadow.camera, {left: -ext, right: ext, top: ext, bottom: -ext, near: 0.5, far: 30}); sc.add(l); return l;};

if (s === 1) {
  // ---------------------------------------------------------------- 1: Pop-up-Buch: alles aus farbigem Karton, Schichten mit weichen Schatten, warmes Licht
  const bg = tex(64, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2d3a4a'); gr.addColorStop(0.55, '#e9d9c2'); gr.addColorStop(1, '#d8c3a5'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const {r, sc, cam} = three(bg); sc.add(new THREE.HemisphereLight(0xfff4e6, 0x8a7a6a, 1.0)); sun(sc, 0xfff0dc, 2.4, [-3, 6, 5]);
  const grain = tex(512, 512, (g, w, h) => {g.fillStyle = '#808080'; g.fillRect(0, 0, w, h); for (let i = 0; i < 30000; i++) {const v = 110 + Math.random() * 40; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(Math.random() * w, Math.random() * h, 2, 2);}});
  grain.wrapS = grain.wrapT = THREE.RepeatWrapping; grain.colorSpace = THREE.NoColorSpace;
  const paper = (c, map) => new THREE.MeshStandardMaterial({color: c, roughness: 1, bumpMap: grain, bumpScale: 0.6, map: map || null});
  const card = (par, w, h, c, x, y, z, map) => add(par, new THREE.BoxGeometry(w, h, 0.012), [paper(c), paper(c), paper(c), paper(c), paper(map ? 0xffffff : c, map), paper(c)], x, y, z);
  const S = new THREE.Group(); sc.add(S);
  // the open book: two pages in a flat V, the spine in the middle
  for (const sx of [-1, 1]) {const p = add(S, new THREE.BoxGeometry(2.0, 0.03, 1.5), paper(0xf6efe2), sx * 1.0, 0, 0); p.rotation.z = -sx * 0.06;
    add(S, new THREE.BoxGeometry(2.04, 0.06, 1.54), paper(0x2f5d62), sx * 1.0, -0.05, 0).rotation.z = -sx * 0.06;}
  // a paper hill landscape at the back, layered
  [[0x9cc1b4, -0.55, 0.55], [0x6f9f93, -0.42, 0.4], [0x4f7f78, -0.3, 0.28]].forEach(([c, z, h], i) => {const sh = new THREE.Shape(); sh.moveTo(-2, 0); for (let k = 0; k <= 20; k++) sh.lineTo(-2 + k * 0.2, h + Math.sin(k * 0.9 + i) * 0.08); sh.lineTo(2, 0); sh.closePath();
    add(S, new THREE.ExtrudeGeometry(sh, {depth: 0.012, bevelEnabled: false}), paper(c), 0, 0.02, z);});
  // four calendar sheets standing up like pop-up flaps
  const YC = [0xf2a07b, 0x7fb0d6, 0xb59ad6, 0xe9c25a];
  [2026, 2027, 2028, 2029].forEach((y, i) => {const x = -0.78 + i * 0.52; card(S, 0.46, 0.54, 0xfbf8f1, x, 0.3, -0.15, tex(300, 350, (g, w, h) => {g.fillStyle = '#fbf8f1'; g.fillRect(0, 0, w, h); g.fillStyle = '#' + new THREE.Color(YC[i]).getHexString(); g.fillRect(0, 0, w, 90);
      T2(g, String(y), w / 2, 48, '800 64px "Inter Tight"', '#2b2b38'); for (let m = 0; m < 12; m++) {g.fillStyle = '#ece3d3'; g.fillRect(24 + (m % 4) * 66, 115 + Math.floor(m / 4) * 75, 54, 60);}
      if (i === 3) {g.strokeStyle = '#E01E2B'; g.lineWidth = 8; g.beginPath(); g.arc(24 + 3 * 66 + 27, 115 + 2 * 75 + 30, 40, 0, 7); g.stroke();}}));
    add(S, new THREE.BoxGeometry(0.04, 0.16, 0.16), paper(0xd9cbb3), x, 0.08, -0.07).rotation.x = 0.6;});
  // the red paper ribbon: from the end of 2026 to the end of 2029, folded like a strip
  {const pts = []; for (let k = 0; k <= 40; k++) {const u = k / 40; pts.push(new THREE.Vector3(-0.52 + u * 1.56, 0.06 + Math.abs(Math.sin(u * PI * 3)) * 0.05, 0.35));}
    const cv = new THREE.CatmullRomCurve3(pts); const rib = add(S, new THREE.TubeGeometry(cv, 120, 0.03, 4), paper(RED)); rib.scale.z = 0.4; rib.position.z = 0.2;}
  // the voucher, standing in front on a little paper stand
  const V = new THREE.Group(); S.add(V); V.position.set(-0.35, 0.0, 0.62); V.rotation.set(-0.25, 0.15, 0);
  card(V, 0.64, 0.41, 0xfbf8f1, 0, 0.24, 0, voucherTex('#fbf8f1', '#2b2b38', '#2f5d62'));
  add(S, new THREE.BoxGeometry(0.3, 0.02, 0.2), paper(0x2f5d62), -0.35, 0.03, 0.66);
  // little paper snowflakes and a star
  for (let i = 0; i < 18; i++) add(S, new THREE.CircleGeometry(0.02 + Math.random() * 0.02, 6), paper(0xffffff), -1.8 + Math.random() * 3.6, 0.9 + Math.random() * 0.8, -0.6 + Math.random() * 0.4).castShadow = false;
  cam.position.set(0.15, 3.4, 7.4); cam.lookAt(0.1, 0.32, 0.1); cam.fov = 30; cam.updateProjectionMatrix();
  r.render(sc, cam);
} else if (s === 2) {
  // ---------------------------------------------------------------- 2: flache 2D-Grafik: klare Formen, kräftige Flächen, lange Schatten, keine 3D-Kamera
  const cv = document.getElementById('gl'), g = cv.getContext('2d');
  {const gr = g.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#16213e'); gr.addColorStop(1, '#0f3460'); g.fillStyle = gr; g.fillRect(0, 0, W, H);}
  g.globalAlpha = 0.08; g.fillStyle = '#ffffff'; for (let i = 0; i < 9; i++) {g.beginPath(); g.arc(Math.random() * W, 560 + Math.random() * 800, 60 + Math.random() * 160, 0, 7); g.fill();} g.globalAlpha = 1;
  const shadow = (x, y, w, h, r) => {g.fillStyle = 'rgba(0,0,0,0.25)'; g.beginPath(); g.roundRect(x + 14, y + 18, w, h, r); g.fill();};
  // timeline: four year blocks, red bar on top from end of 2026 to end of 2029
  const YC = ['#ff9a76', '#5eb8ff', '#b28dff', '#ffd166'], BX0 = 110, BW = 200, BY = 1140;
  [2026, 2027, 2028, 2029].forEach((y, i) => {const x = BX0 + i * (BW + 13); shadow(x, BY, BW, 170, 26); g.fillStyle = YC[i]; g.beginPath(); g.roundRect(x, BY, BW, 170, 26); g.fill();
    T2(g, String(y), x + BW / 2, BY + 62, '800 58px "Inter Tight"', '#16213e'); g.fillStyle = 'rgba(22,33,62,0.2)'; for (let m = 0; m < 12; m++) g.fillRect(x + 22 + m * 13.5, BY + 112, 9, 34);});
  const RX0 = BX0 + BW + 6, RX1 = BX0 + 4 * BW + 39; shadow(RX0, BY - 70, RX1 - RX0, 34, 17); g.fillStyle = '#E01E2B'; g.beginPath(); g.roundRect(RX0, BY - 70, RX1 - RX0, 34, 17); g.fill();
  g.fillStyle = '#ffffff'; g.beginPath(); g.arc(RX0, BY - 53, 24, 0, 7); g.fill(); g.fillStyle = '#E01E2B'; g.beginPath(); g.arc(RX0, BY - 53, 12, 0, 7); g.fill();
  // the calendar sheet „31“ at the end of the bar
  {const x = RX1 - 70, y = BY - 330; shadow(x, y, 170, 200, 22); g.fillStyle = '#ffffff'; g.beginPath(); g.roundRect(x, y, 170, 200, 22); g.fill(); g.fillStyle = '#E01E2B'; g.beginPath(); g.roundRect(x, y, 170, 56, [22, 22, 0, 0]); g.fill();
    T2(g, 'Dez. 2029', x + 85, y + 30, '800 32px "Inter Tight"', '#ffffff'); T2(g, '31', x + 85, y + 128, '800 110px "Inter Tight"', '#16213e'); g.fillStyle = '#ffffff'; g.fillRect(x + 83, y + 200, 5, 140 - 70);}
  // the voucher card, tilted, with a small gift bow
  g.save(); g.translate(330, 820); g.rotate(-0.08); shadow(-230, -140, 460, 290, 30);
  const vt = voucherTex('#ffffff', '#16213e', '#0f3460').image; g.drawImage(vt, -230, -140, 460, 296);
  g.fillStyle = '#ffd166'; g.beginPath(); g.ellipse(170, -150, 46, 28, -0.5, 0, 7); g.ellipse(230, -150, 46, 28, 0.5, 0, 7); g.fill(); g.beginPath(); g.arc(200, -146, 20, 0, 7); g.fill(); g.restore();
  // a tiny gift icon under the start of the bar
  g.fillStyle = '#5eb8ff'; g.beginPath(); g.roundRect(RX0 - 60, BY + 200, 60, 50, 8); g.fill(); g.fillStyle = '#ffd166'; g.fillRect(RX0 - 34, BY + 200, 8, 50); g.fillRect(RX0 - 60, BY + 218, 60, 8);
  T2(g, '24.12.', RX0 - 30, BY + 285, '600 30px Poppins', '#cfe0ff');
} else {
  // ---------------------------------------------------------------- 3: Schreibtisch bei Nacht: dunkles Holz, Lichtkegel der Lampe, echter Papiergutschein, Tischkalender, roter Filzstift
  const {r, sc, cam} = three(new THREE.Color(0x0b0a0d)); r.toneMappingExposure = 1.05; sc.environmentIntensity = 0.12;
  sc.add(new THREE.HemisphereLight(0x8090b0, 0x201810, 0.25));
  const lamp = new THREE.SpotLight(0xffd9a8, 60, 12, 0.55, 0.6, 1.6); lamp.position.set(-0.6, 3.2, 0.4); lamp.target.position.set(0.1, 0, 0.2); lamp.castShadow = true; lamp.shadow.mapSize.set(4096, 4096); lamp.shadow.radius = 5; lamp.shadow.bias = -0.0003; sc.add(lamp, lamp.target);
  const rim = new THREE.DirectionalLight(0x6f8cff, 0.35); rim.position.set(4, 2, -3); sc.add(rim);
  const wood = tex(2048, 2048, (g, w, h) => {g.fillStyle = '#3a2516'; g.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) {const y = Math.random() * h, a = 0.04 + Math.random() * 0.08; g.strokeStyle = Math.random() < 0.5 ? `rgba(20,10,4,${a})` : `rgba(120,80,45,${a})`; g.lineWidth = 1 + Math.random() * 4;
    g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 64) g.lineTo(x, y + Math.sin(x * 0.004 + i) * 12); g.stroke();}});
  wood.wrapS = wood.wrapT = THREE.RepeatWrapping;
  add(sc, new THREE.PlaneGeometry(10, 10), new THREE.MeshStandardMaterial({map: wood, roughness: 0.55}), 0, 0, 0).rotation.x = -PI / 2;
  // the voucher on the desk, slightly curled paper
  const vg = new THREE.PlaneGeometry(0.84, 0.54, 30, 4); {const p = vg.attributes.position; for (let i = 0; i < p.count; i++) p.setZ(i, Math.pow(p.getX(i) / 0.42, 2) * 0.012); vg.computeVertexNormals();}
  const V = add(sc, vg, new THREE.MeshStandardMaterial({map: voucherTex('#f7f2e6', '#2b2b38', '#7a4a2a'), roughness: 0.85}), -0.25, 0.006, 0.45); V.rotation.set(-PI / 2, 0, 0.18);
  // the desk calendar (flip calendar on a stand) showing 31 December 2029, circled in red
  const CAL = new THREE.Group(); sc.add(CAL); CAL.position.set(0.55, 0, -0.2); CAL.rotation.y = -0.35;
  {const ct = tex(600, 640, (g, w, h) => {g.fillStyle = '#f4efe4'; g.fillRect(0, 0, w, h); g.fillStyle = '#2b2b38'; g.fillRect(0, 0, w, 120); T2(g, 'Dezember 2029', w / 2, 62, '600 52px Poppins', '#f4efe4');
      T2(g, '31', w / 2, 340, '800 300px "Inter Tight"', '#2b2b38'); T2(g, 'Montag', w / 2, 560, '600 46px Poppins', '#8d867c');
      g.strokeStyle = '#E01E2B'; g.lineWidth = 12; g.beginPath(); g.ellipse(w / 2, 345, 210, 165, -0.08, 0.2, PI * 2.05); g.stroke();});
    const tri = add(CAL, new THREE.BoxGeometry(0.62, 0.66, 0.02), [0, 0, 0, 0, 0, 0].map((_, k) => new THREE.MeshStandardMaterial(k === 4 ? {map: ct, roughness: 0.9} : {color: 0x2b2b38, roughness: 0.7})), 0, 0.34, 0); tri.rotation.x = -0.28;
    const back = add(CAL, new THREE.BoxGeometry(0.62, 0.66, 0.02), new THREE.MeshStandardMaterial({color: 0x2b2b38, roughness: 0.7}), 0, 0.34, -0.2); back.rotation.x = 0.28;
    for (let k = 0; k < 9; k++) add(CAL, new THREE.TorusGeometry(0.02, 0.004, 6, 16), new THREE.MeshStandardMaterial({color: 0xc0c4cc, metalness: 0.9, roughness: 0.3}), -0.26 + k * 0.065, 0.66, -0.1).rotation.y = PI / 2;}
  // the red felt-tip pen lying across, cap off
  {const P = new THREE.Group(); sc.add(P); P.position.set(0.35, 0.025, 0.55); P.rotation.y = 0.9; const red = new THREE.MeshStandardMaterial({color: RED, roughness: 0.35});
    add(P, new THREE.CylinderGeometry(0.024, 0.024, 0.42, 24).rotateZ(PI / 2), red, 0, 0, 0); add(P, new THREE.ConeGeometry(0.024, 0.05, 24).rotateZ(-PI / 2), new THREE.MeshStandardMaterial({color: 0xe8e4dc, roughness: 0.6}), 0.235, 0, 0);
    add(P, new THREE.CylinderGeometry(0.008, 0.01, 0.03, 12).rotateZ(PI / 2), red, 0.272, 0, 0); add(sc, new THREE.CylinderGeometry(0.028, 0.028, 0.1, 24).rotateZ(PI / 2), red, 0.75, 0.028, 0.85).rotation.y = 0.3;}
  // coffee cup at the edge of the light
  add(sc, new THREE.CylinderGeometry(0.13, 0.11, 0.24, 40), new THREE.MeshStandardMaterial({color: 0xe9e4da, roughness: 0.4}), -0.85, 0.12, -0.35);
  add(sc, new THREE.CylinderGeometry(0.115, 0.115, 0.01, 40), new THREE.MeshStandardMaterial({color: 0x2a160c, roughness: 0.2}), -0.85, 0.23, -0.35);
  cam.position.set(0.0, 4.8, 4.6); cam.lookAt(0.0, 0.2, 0.1); cam.fov = 30; cam.updateProjectionMatrix();
  r.render(sc, cam);
}
window.ready = true;
