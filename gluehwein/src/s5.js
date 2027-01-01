// Stil 5 „Papier-Scherenschnitt“: ausgeschnittene Papierebenen hintereinander wie in einem Schattenkasten, warmes Licht zwischen den Ebenen. Roter Faden: das rote Papierschild.
import {THREE, W, H, RED, REDS, PI, R, q, canvasTex, T, fit, overlay, done, STD as M} from './common.js';
await overlay('dark');
const renderer = new THREE.WebGLRenderer({canvas: document.getElementById('gl'), antialias: true, preserveDrawingBuffer: true});
renderer.setSize(W, H, false); renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = +(q.get('ex') || 1.0);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0c1226);
scene.add(new THREE.AmbientLight(0x8090c0, 0.35));
const key = new THREE.DirectionalLight(0xfff0dc, 1.5); key.position.set(-2.6, 2.8, 3.2); key.castShadow = true; key.shadow.mapSize.set(4096, 4096); key.shadow.radius = 6; key.shadow.blurSamples = 16; key.shadow.bias = -0.0005;
Object.assign(key.shadow.camera, {left: -3, right: 3, top: 4, bottom: -4, near: 0.5, far: 12}); scene.add(key);

// Papierkorn
const grain = (g, w, h, a = 0.06) => {for (let i = 0; i < w * h / 60; i++) {g.fillStyle = R() < 0.5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`; g.fillRect(R() * w, R() * h, 1.5, 1.5);}};
// eine Papierebene: draw(g, w, h) zeichnet die Form, alles Leere bleibt durchsichtig
const PW = 2.4, PH = 4.27;
function layer(z, draw, o = {}) {
  const t = canvasTex(1080, 1920, (g, w, h) => {draw(g, w, h); g.globalCompositeOperation = 'source-atop'; grain(g, w, h); g.globalCompositeOperation = 'source-over';});
  const mat = new THREE.MeshStandardMaterial({map: t, alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95, emissive: o.emi || 0, emissiveMap: o.emi ? t : null, emissiveIntensity: o.emiI || 0});
  const s = o.s || 1; const m = new THREE.Mesh(new THREE.PlaneGeometry(PW * s, PH * s), mat); m.position.z = z; m.castShadow = m.receiveShadow = true; scene.add(m); return m;
}
const poly = (g, pts, col) => {g.fillStyle = col; g.beginPath(); pts.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y)); g.closePath(); g.fill();};
const cut = (g, f) => {g.globalCompositeOperation = 'destination-out'; f(); g.globalCompositeOperation = 'source-over';};
const fir = (g, x, y, s, col) => {for (let i = 0; i < 4; i++) poly(g, [[x, y - s * (1 - i * 0.22) - s * 0.35], [x - s * (0.18 + i * 0.07), y - s * (0.55 - i * 0.2)], [x + s * (0.18 + i * 0.07), y - s * (0.55 - i * 0.2)]], col); g.fillStyle = col; g.fillRect(x - s * 0.04, y - s * 0.2, s * 0.08, s * 0.2);};

// 1 Himmel mit Mond und Sternen
layer(-1.6, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#141d3c'); gr.addColorStop(1, '#2a3a6a'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
  g.fillStyle = '#efe6cf'; g.beginPath(); g.arc(w * 0.76, h * 0.34, 70, 0, 7); g.fill(); g.fillStyle = '#1a2446'; g.beginPath(); g.arc(w * 0.73, h * 0.325, 64, 0, 7); g.fill();
  for (let i = 0; i < 90; i++) {g.fillStyle = `rgba(239,230,207,${0.4 + R() * 0.5})`; g.beginPath(); g.arc(R() * w, R() * h * 0.6, 1.5 + R() * 3, 0, 7); g.fill();}}, {s: 1.5});
// 2 Altstadt in der Ferne
layer(-1.1, (g, w, h) => {const c = '#33467a'; let x = -20; const base = h * 0.66;
  while (x < w) {const bw = 70 + R() * 90, bh = 120 + R() * 160; g.fillStyle = c; g.fillRect(x, base - bh, bw, h - base + bh); poly(g, [[x - 6, base - bh], [x + bw / 2, base - bh - 50 - R() * 40], [x + bw + 6, base - bh]], c);
    g.fillStyle = 'rgba(255,210,130,.55)'; for (let k = 0; k < 4; k++) if (R() < 0.5) g.fillRect(x + 12 + R() * (bw - 34), base - bh + 30 + R() * (bh - 50), 12, 16); x += bw + 4;}
  g.fillStyle = c; g.fillRect(w * 0.22, base - 470, 80, 470); poly(g, [[w * 0.22 - 8, base - 470], [w * 0.22 + 40, base - 640], [w * 0.22 + 88, base - 470]], c);
  g.fillRect(0, base, w, h - base);}, {s: 1.3});
// 3 Budenreihe und Baum
layer(-0.6, (g, w, h) => {const c = '#4d6299', base = h * 0.7;
  fir(g, w * 0.5, base - 40, 620, '#3d5a5a');
  for (const x of [80, 300, 780, 1000]) {g.fillStyle = c; g.fillRect(x - 90, base - 170, 180, 400); poly(g, [[x - 110, base - 170], [x, base - 260], [x + 110, base - 170]], c);
    g.fillStyle = 'rgba(255,200,120,.7)'; g.fillRect(x - 70, base - 130, 140, 60);}
  g.fillStyle = c; g.fillRect(0, base, w, h - base);
  g.fillStyle = 'rgba(255,215,140,.9)'; for (let i = 0; i < 40; i++) {const t = i / 40, x = t * w, y = base - 300 + Math.sin(t * PI * 4) * 40; g.beginPath(); g.arc(x, y, 5, 0, 7); g.fill();}}, {s: 1.15});
// 4 Warmes Licht hinter der Hauptbude (Transparentpapier)
layer(-0.24, (g, w, h) => {g.fillStyle = '#ffc870'; g.fillRect(w * 0.24, h * 0.5, w * 0.52, h * 0.15); g.fillRect(w * 0.3, h * 0.44, w * 0.4, h * 0.04);}, {emi: 1, emiI: 0.55}).receiveShadow = false;
const glow = new THREE.PointLight(0xffb060, 1.0, 3, 1.5); glow.position.set(0, -0.1, -0.15); scene.add(glow);
// 5 Hauptbude mit ausgeschnittenem Schriftzug und Fenster
layer(0, (g, w, h) => {const c = '#e9dfca', x0 = w * 0.2, x1 = w * 0.8, yb = h * 0.68, yr = h * 0.43;
  g.fillStyle = c; g.fillRect(x0, yr, x1 - x0, yb - yr); poly(g, [[x0 - 60, yr + 10], [w / 2, yr - 200], [x1 + 60, yr + 10]], c);
  g.fillStyle = '#d6c8ab'; poly(g, [[x0 - 60, yr + 10], [w / 2, yr - 200], [x1 + 60, yr + 10], [x1 + 60, yr + 40], [w / 2, yr - 168], [x0 - 60, yr + 40]], '#f6f1e6');
  cut(g, () => {g.fillRect(x0 + 40, yr + 120, x1 - x0 - 80, 230); T(g, 'Glühwein', w / 2, yr + 62, fit(g, 'Glühwein', x1 - x0 - 90, 800, 96), '#000');
    for (let i = 0; i < 10; i++) {const an = -PI / 2 + i * PI / 5, r = i % 2 ? 18 : 42; if (!i) g.beginPath(); g.lineTo(w / 2 + Math.cos(an) * r, yr - 95 + Math.sin(an) * r);} g.closePath(); g.fill();});
  g.fillStyle = c; g.fillRect(x0 + 20, yr + 340, x1 - x0 - 40, 26);
  g.fillStyle = '#e9dfca'; for (let i = 0; i < 9; i++) {g.fillRect(x0 + 60 + i * 64, yr + 380, 6, yb - yr - 400);}
  // Becher auf der Theke als Silhouetten
  for (const x of [x0 + 90, x0 + 150, x1 - 120]) {g.fillStyle = c; g.fillRect(x, yr + 300, 34, 40); g.beginPath(); g.arc(x + 40, yr + 320, 12, -PI / 2, PI / 2); g.lineWidth = 6; g.strokeStyle = c; g.stroke();}}, {s: 1});
// 6 Vordergrund: Schneewehen, Tannen, zwei Leute
layer(0.35, (g, w, h) => {const c = '#f4efe4';
  g.fillStyle = c; g.beginPath(); g.moveTo(0, h); g.lineTo(0, h * 0.7); for (let x = 0; x <= w; x += 20) g.lineTo(x, h * 0.72 + Math.sin(x / 90) * 18 + Math.sin(x / 37) * 6); g.lineTo(w, h); g.fill();
  fir(g, 70, h * 0.74, 520, '#2f5a4a'); fir(g, w - 60, h * 0.75, 460, '#2f5a4a'); fir(g, w - 190, h * 0.76, 260, '#3d6b58');
  const pp = (x, s) => {g.fillStyle = '#26324f'; g.beginPath(); g.moveTo(x - 34 * s, h * 0.73); g.lineTo(x - 22 * s, h * 0.73 - 120 * s); g.lineTo(x + 22 * s, h * 0.73 - 120 * s); g.lineTo(x + 34 * s, h * 0.73); g.fill();
    g.beginPath(); g.arc(x, h * 0.73 - 146 * s, 24 * s, 0, 7); g.fill(); g.beginPath(); g.arc(x, h * 0.73 - 176 * s, 9 * s, 0, 7); g.fill(); g.beginPath(); g.ellipse(x, h * 0.73 - 156 * s, 26 * s, 14 * s, 0, PI, 0); g.fill();};
}, {s: 0.93});
// Preisschild aus rotem Papier
const tag = canvasTex(256, 256, (g, w, h) => {g.fillStyle = REDS; g.beginPath(); g.arc(128, 128, 122, 0, 7); g.fill(); T(g, '5 €', 128, 136, fit(g, '5 €', 170, 900, 110), '#fff'); grain(g, w, h, 0.05);});
const tm = new THREE.Mesh(new THREE.PlaneGeometry(0.3, 0.3), new THREE.MeshStandardMaterial({map: tag, alphaTest: 0.5, roughness: 0.9})); tm.position.set(0.74, -0.02, 0.12); tm.castShadow = tm.receiveShadow = true; scene.add(tm);
const str = new THREE.Mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.16, 6), M(0xe9dfca)); str.position.set(0.74, 0.2, 0.06); scene.add(str);

const cam = new THREE.PerspectiveCamera(+(q.get('fov') || 30), W / H, 0.1, 40);
cam.position.set(+(q.get('cx') || 0.35), +(q.get('cy') || 0.15), +(q.get('cz') || 7.4)); cam.lookAt(0, +(q.get('ly') || 0.05), 0);
renderer.render(scene, cam); done();
