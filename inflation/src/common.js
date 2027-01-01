// Gemeinsame Teile der Inflations-Stiltests (02.12.2026): Texte im Bild, Hilfsfunktionen, Lebensmittel als 3D-Modelle.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE};
export const W = 1080, H = 1920, RED = 0xE01E2B, REDS = '#E01E2B', PI = Math.PI;
let seed = 11; export const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const rbox = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
export function canvasTex(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = o.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8;
  if (o.rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep);} return t;
}
export const T = (g, s, x, y, font, col, align = 'center', base = 'middle') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = base; g.fillText(s, x, y);};
export function fit(g, s, maxW, weight, start, fam = '"Inter Tight"') {let fs = start; do {g.font = `${weight} ${fs}px ${fam}`; fs -= 2;} while (g.measureText(s).width > maxW && fs > 6); return g.font;}

// Texte im Bild (für alle Stile gleich, damit man die Looks vergleichen kann)
export async function overlay(theme, bg = '255,255,255') {
  const fonts = ['800 100px "Inter Tight"', '900 100px "Inter Tight"', '600 100px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'];
  await Promise.all(fonts.map(f => document.fonts.load(f)));
  document.body.className = theme;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('num').innerHTML = '82 €<small>sind deine 100 € in zehn Jahren noch wert, wenn die Preise jedes Jahr um 2 % steigen.</small>';
  document.getElementById('sub').textContent = 'Für denselben Einkauf brauchst du dann fast 122 €.';
  document.getElementById('src').textContent = 'Inflationsziel der EZB: 2 % pro Jahr · eigene Rechnung · Modell vereinfacht';
}
export const done = () => {window.ready = true;};

// ---------- Etiketten ----------
function label(kind) {
  const S = {
    milch: [512, 1024, (g, w, h) => {g.fillStyle = '#f7f8fb'; g.fillRect(0, 0, w, h); g.fillStyle = '#2f6fd6'; g.fillRect(0, h * 0.62, w, h * 0.38);
      g.fillStyle = '#9cc4ff'; g.beginPath(); g.moveTo(0, h * 0.62); for (let x = 0; x <= w; x += 8) g.lineTo(x, h * 0.6 + Math.sin(x / 60) * 18); g.lineTo(w, h * 0.66); g.lineTo(0, h * 0.66); g.fill();
      T(g, 'Frische', w / 2, h * 0.2, '600 70px Poppins', '#2f6fd6'); T(g, 'Milch', w / 2, h * 0.33, fit(g, 'Milch', w * 0.86, 900, 190), '#1d3f86');
      T(g, '3,5 % Fett', w / 2, h * 0.47, '500 54px Poppins', '#2f6fd6'); T(g, '1 Liter', w / 2, h * 0.82, '700 80px Poppins', '#fff');}],
    saft: [512, 1024, (g, w, h) => {g.fillStyle = '#f59a23'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffd166'; g.beginPath(); g.arc(w / 2, h * 0.58, w * 0.3, 0, 7); g.fill();
      g.strokeStyle = '#f59a23'; g.lineWidth = 10; for (let i = 0; i < 8; i++) {g.beginPath(); g.moveTo(w / 2, h * 0.58); g.lineTo(w / 2 + Math.cos(i * PI / 4) * w * 0.28, h * 0.58 + Math.sin(i * PI / 4) * w * 0.28); g.stroke();}
      g.fillStyle = '#3f8f3a'; g.beginPath(); g.ellipse(w * 0.66, h * 0.4, 60, 26, -0.5, 0, 7); g.fill();
      T(g, 'Orangen', w / 2, h * 0.14, fit(g, 'Orangen', w * 0.86, 900, 140), '#fff'); T(g, 'saft', w / 2, h * 0.27, '900 140px "Inter Tight"', '#fff'); T(g, '1 Liter', w / 2, h * 0.88, '700 70px Poppins', '#fff');}],
    kaffee: [512, 1024, (g, w, h) => {g.fillStyle = '#3b2519'; g.fillRect(0, 0, w, h); g.fillStyle = '#c99a4a'; g.fillRect(0, h * 0.08, w, 10); g.fillRect(0, h * 0.9, w, 10);
      g.fillStyle = '#6b4329'; for (let i = 0; i < 3; i++) {g.beginPath(); g.ellipse(w / 2 + (i - 1) * 120, h * 0.62, 50, 70, 0.3, 0, 7); g.fill();}
      g.strokeStyle = '#3b2519'; g.lineWidth = 8; for (let i = 0; i < 3; i++) {g.beginPath(); g.moveTo(w / 2 + (i - 1) * 120 - 10, h * 0.62 - 60); g.quadraticCurveTo(w / 2 + (i - 1) * 120 + 18, h * 0.62, w / 2 + (i - 1) * 120 - 4, h * 0.62 + 62); g.stroke();}
      T(g, 'Kaffee', w / 2, h * 0.3, fit(g, 'Kaffee', w * 0.86, 900, 170), '#e8c27a'); T(g, 'gemahlen · 500 g', w / 2, h * 0.42, '500 46px Poppins', '#e8c27a');}],
    nudeln: [512, 1024, (g, w, h) => {g.fillStyle = '#1f4fa8'; g.fillRect(0, 0, w, h); g.fillStyle = '#f6e7b0'; g.fillRect(w * 0.12, h * 0.42, w * 0.76, h * 0.42);
      g.strokeStyle = '#e0b54a'; g.lineWidth = 7; for (let i = 0; i < 14; i++) {g.beginPath(); g.moveTo(w * 0.16 + i * 26, h * 0.45); g.lineTo(w * 0.2 + i * 26, h * 0.81); g.stroke();}
      T(g, 'Spaghetti', w / 2, h * 0.2, fit(g, 'Spaghetti', w * 0.88, 900, 140), '#ffd34d'); T(g, '500 g', w / 2, h * 0.32, '700 60px Poppins', '#fff');}],
    eier: [1024, 384, (g, w, h) => {g.fillStyle = '#d9d2c3'; g.fillRect(0, 0, w, h); g.fillStyle = '#fff8e8'; g.fillRect(w * 0.08, h * 0.16, w * 0.84, h * 0.68);
      g.fillStyle = '#e3c8a0'; for (let i = 0; i < 3; i++) {g.beginPath(); g.ellipse(w * 0.72 + i * 70, h * 0.5, 40, 54, 0, 0, 7); g.fill();}
      T(g, '10 Eier', w * 0.36, h * 0.42, '900 120px "Inter Tight"', '#5a4630'); T(g, 'Freilandhaltung', w * 0.36, h * 0.7, '500 46px Poppins', '#7a6648');}],
    butter: [1024, 512, (g, w, h) => {const gr = g.createLinearGradient(0, 0, w, h); gr.addColorStop(0, '#f5d77e'); gr.addColorStop(0.5, '#e8bf55'); gr.addColorStop(1, '#f2d06d'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = '#2d7a46'; g.fillRect(0, h * 0.7, w, h * 0.12); T(g, 'Butter', w / 2, h * 0.38, '900 190px "Inter Tight"', '#2d7a46'); T(g, '250 g', w / 2, h * 0.76, '700 46px Poppins', '#fff');}],
    kaese: [512, 512, (g, w, h) => {g.fillStyle = '#f2cf55'; g.fillRect(0, 0, w, h); g.fillStyle = '#d9a92a'; for (let i = 0; i < 9; i++) {g.beginPath(); g.arc(R() * w, R() * h, 18 + R() * 30, 0, 7); g.fill();}}],
    oel: [512, 512, (g, w, h) => {g.fillStyle = '#fff6d8'; g.fillRect(0, 0, w, h); g.fillStyle = '#5c8a2e'; g.fillRect(0, h * 0.78, w, h * 0.22);
      T(g, 'Rapsöl', w / 2, h * 0.36, fit(g, 'Rapsöl', w * 0.8, 900, 130), '#3f6a1c'); T(g, '1 Liter', w / 2, h * 0.88, '700 54px Poppins', '#fff');}],
    wein: [512, 512, (g, w, h) => {g.fillStyle = '#f4ecd6'; g.fillRect(0, 0, w, h); g.strokeStyle = '#a8894a'; g.lineWidth = 10; g.strokeRect(22, 22, w - 44, h - 44);
      T(g, 'Weißwein', w / 2, h * 0.4, fit(g, 'Weißwein', w * 0.78, 800, 110), '#3b3a2a'); T(g, 'trocken · 0,75 l', w / 2, h * 0.64, '500 40px Poppins', '#6b5a32');}],
    wasch: [512, 640, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#2bb3c9'); gr.addColorStop(1, '#1d6fb8'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
      g.fillStyle = 'rgba(255,255,255,0.85)'; for (let i = 0; i < 16; i++) {g.beginPath(); g.arc(R() * w, h * 0.55 + R() * h * 0.4, 10 + R() * 34, 0, 7); g.fill();}
      T(g, 'Wasch', w / 2, h * 0.18, '900 120px "Inter Tight"', '#fff'); T(g, 'mittel', w / 2, h * 0.36, '900 120px "Inter Tight"', '#fff'); T(g, '20 WL', w / 2, h * 0.5, '700 46px Poppins', '#ffe36b');}],
    schoko: [256, 512, (g, w, h) => {g.fillStyle = '#1d7f86'; g.fillRect(0, 0, w, h); g.fillStyle = '#5a3a24'; g.fillRect(0, h * 0.62, w, h * 0.38); g.fillStyle = '#7a5236'; for (let i = 0; i < 4; i++) g.fillRect(14 + i * 60, h * 0.66, 50, 66);
      T(g, 'Schoko', w / 2, h * 0.2, fit(g, 'Schoko', w * 0.86, 900, 90), '#fff'); T(g, 'lade', w / 2, h * 0.36, fit(g, 'lade', w * 0.6, 900, 90), '#fff'); T(g, '100 g', w / 2, h * 0.52, '600 34px Poppins', '#cdeff1');}],
    joghurt: [256, 256, (g, w, h) => {g.fillStyle = '#dfe9f6'; g.fillRect(0, 0, w, h); g.fillStyle = '#5b8fd8'; g.beginPath(); g.arc(w / 2, h / 2, w * 0.42, 0, 7); g.fill();
      T(g, 'Joghurt', w / 2, h * 0.45, fit(g, 'Joghurt', w * 0.66, 800, 50), '#fff'); T(g, 'natur', w / 2, h * 0.62, '500 30px Poppins', '#e6f0ff');}],
    fleisch: [512, 256, (g, w, h) => {g.fillStyle = '#ffffff'; g.fillRect(0, 0, w, h); g.fillStyle = '#2d7a46'; g.fillRect(0, 0, w, 50); T(g, 'Hähnchenbrust', w / 2, 27, '700 34px Poppins', '#fff');
      T(g, '600 g', w / 2, h * 0.62, '800 80px "Inter Tight"', '#333');}],
  };
  const [w, h, f] = S[kind]; return canvasTex(w, h, f);
}

// ---------- Lebensmittel ----------
// M(color, {map, rough, metal, transparent, opacity}) liefert das Material des jeweiligen Stils. Jedes Modell steht mit der Unterseite auf y = 0.
export function product(kind, M) {
  const G = new THREE.Group(); G.userData.kind = kind;
  const box = (w, h, d, side, front, top = side) => {const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), [M(side), M(side), M(top), M(side), M(0xffffff, {map: front}), M(side)]); m.position.y = h / 2; G.add(m); return m;};
  const mesh = (geo, mat, x = 0, y = 0, z = 0) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); G.add(m); return m;};
  if (kind === 'milch' || kind === 'saft') {
    const col = kind === 'milch' ? 0xf3f5f9 : 0xf59a23, w = 0.072, h = 0.19; box(w, h, w, col, label(kind));
    const sh = new THREE.Shape(); sh.moveTo(-w / 2, 0); sh.lineTo(w / 2, 0); sh.lineTo(0, 0.028); sh.closePath();
    const roof = mesh(new THREE.ExtrudeGeometry(sh, {depth: w, bevelEnabled: false}), M(kind === 'milch' ? 0x2f6fd6 : 0xffffff), 0, h, -w / 2);
    mesh(new THREE.BoxGeometry(0.004, 0.012, w), M(kind === 'milch' ? 0x2f6fd6 : 0xffffff), 0, h + 0.032, 0);
    mesh(new THREE.CylinderGeometry(0.011, 0.011, 0.012, 20), M(kind === 'milch' ? 0x2f6fd6 : 0x3f8f3a), -0.016, h + 0.016, 0.012).rotation.z = 0.6;
  } else if (kind === 'kaffee') box(0.085, 0.16, 0.055, 0x3b2519, label('kaffee'));
  else if (kind === 'nudeln') box(0.075, 0.2, 0.032, 0x1f4fa8, label('nudeln'));
  else if (kind === 'butter') {const m = new THREE.Mesh(new THREE.BoxGeometry(0.105, 0.034, 0.058), [M(0xe9c45f, {metal: 0.6, rough: 0.35}), M(0xe9c45f, {metal: 0.6, rough: 0.35}), M(0xffffff, {map: label('butter'), metal: 0.45, rough: 0.35}), M(0xe9c45f), M(0xe9c45f, {metal: 0.6, rough: 0.35}), M(0xe9c45f, {metal: 0.6, rough: 0.35})]); m.position.y = 0.017; G.add(m);}
  else if (kind === 'eier') {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.27, 0.062, 0.11), [M(0xcfc7b6), M(0xcfc7b6), M(0xffffff, {map: label('eier')}), M(0xcfc7b6), M(0xcfc7b6), M(0xcfc7b6)]); m.position.y = 0.031; G.add(m);
    for (let i = 0; i < 5; i++) for (const z of [-0.026, 0.026]) mesh(new THREE.SphereGeometry(0.022, 16, 10, 0, PI * 2, 0, PI / 2), M(0xcfc7b6), -0.108 + i * 0.054, 0.004, z).scale.y = 0.55;
  } else if (kind === 'brot') {
    const b = mesh(rbox(0.25, 0.1, 0.12, 0.048, 5), M(0xb8773a, {rough: 0.9}), 0, 0.05, 0); b.scale.y = 1;
    const top = mesh(new THREE.SphereGeometry(0.06, 24, 12, 0, PI * 2, 0, PI / 2), M(0x9a5d28, {rough: 0.9}), 0, 0.075, 0); top.scale.set(1.95, 0.55, 0.95);
    for (let i = 0; i < 4; i++) {const c = mesh(new THREE.BoxGeometry(0.006, 0.004, 0.06), M(0xd9a86a, {rough: 1}), -0.075 + i * 0.05, 0.104, 0); c.rotation.y = 0.6;}
  } else if (kind === 'kaese') {
    const sh = new THREE.Shape(); sh.moveTo(0, 0); sh.lineTo(0.16, -0.05); sh.lineTo(0.16, 0.05); sh.closePath();
    const t = label('kaese'); t.repeat.set(6, 6);
    const m = mesh(new THREE.ExtrudeGeometry(sh, {depth: 0.065, bevelEnabled: true, bevelThickness: 0.003, bevelSize: 0.003, bevelSegments: 2}), M(0xffffff, {map: t, rough: 0.6}), -0.08, 0.0035, 0);
    m.rotation.x = -PI / 2; m.position.y = 0.0035;
  } else if (kind === 'oel') {
    const pts = [[0, 0], [0.034, 0], [0.037, 0.006], [0.037, 0.16], [0.03, 0.2], [0.014, 0.225], [0.013, 0.245], [0, 0.245]].map(p => new THREE.Vector2(p[0], p[1]));
    mesh(new THREE.LatheGeometry(pts, 40), M(0xd8c33a, {transparent: true, opacity: 0.72, rough: 0.08}));
    mesh(new THREE.CylinderGeometry(0.0155, 0.0155, 0.02, 24), M(0x2f6b2a, {rough: 0.5}), 0, 0.252, 0);
    const lab = mesh(new THREE.CylinderGeometry(0.0378, 0.0378, 0.07, 40, 1, true, -PI / 2, PI), M(0xffffff, {map: label('oel')}), 0, 0.09, 0); lab.rotation.y = 0;
  } else if (kind === 'apfel') {
    for (const [x, z] of [[-0.045, 0], [0.045, 0.01], [0, 0.07]]) {mesh(new THREE.SphereGeometry(0.042, 28, 20), M(0x8cc63f, {rough: 0.35}), x, 0.04, z).scale.y = 0.92; mesh(new THREE.CylinderGeometry(0.003, 0.003, 0.02, 6), M(0x6b4a2b), x, 0.084, z);}
  }
  else if (kind === 'wein') {
    const pts = [[0, 0], [0.036, 0], [0.038, 0.006], [0.038, 0.19], [0.03, 0.225], [0.016, 0.245], [0.0145, 0.3], [0, 0.3]].map(p => new THREE.Vector2(p[0], p[1]));
    mesh(new THREE.LatheGeometry(pts, 40), M(0x4f6e34, {transparent: true, opacity: 0.92, rough: 0.12}));
    mesh(new THREE.CylinderGeometry(0.0158, 0.0158, 0.045, 24), M(0xc9a64a, {metal: 0.6, rough: 0.35}), 0, 0.282, 0);
    mesh(new THREE.CylinderGeometry(0.0388, 0.0388, 0.08, 40, 1, true, -PI / 2, PI), M(0xffffff, {map: label('wein')}), 0, 0.1, 0);
  } else if (kind === 'wasch') box(0.2, 0.26, 0.07, 0x1d6fb8, label('wasch'));
  else if (kind === 'schoko') box(0.082, 0.165, 0.016, 0x1d7f86, label('schoko'));
  else if (kind === 'fleisch') {
    mesh(rbox(0.2, 0.03, 0.14, 0.012), M(0x2a2c30, {rough: 0.5}), 0, 0.015, 0);
    for (const [x, z, r] of [[-0.045, -0.01, 0.2], [0.045, 0.012, -0.3]]) {const m = mesh(new THREE.SphereGeometry(0.05, 28, 14), M(0xf0b9a3, {rough: 0.45}), x, 0.03, z); m.scale.set(1.4, 0.32, 0.95); m.rotation.y = r;}
    mesh(new THREE.BoxGeometry(0.194, 0.002, 0.134), M(0xffffff, {transparent: true, opacity: 0.22, rough: 0.05}), 0, 0.047, 0).castShadow = false;
    const st = mesh(new THREE.PlaneGeometry(0.09, 0.045), M(0xffffff, {map: label('fleisch')}), 0.04, 0.0485, 0.035); st.rotation.x = -PI / 2;
  } else if (kind === 'klopapier') {
    for (const [x, z] of [[-0.051, -0.051], [0.051, -0.051], [-0.051, 0.051], [0.051, 0.051]]) {mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.1, 40), M(0xf7f7f4, {rough: 0.95}), x, 0.05, z);
      mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.1015, 24), M(0xa88a62, {rough: 0.9}), x, 0.05, z);}
    mesh(new THREE.BoxGeometry(0.206, 0.104, 0.206), M(0xffffff, {transparent: true, opacity: 0.16, rough: 0.1}), 0, 0.052, 0).castShadow = false;
  } else if (kind === 'joghurt') {
    for (const [x, z] of [[-0.037, -0.037], [0.037, -0.037], [-0.037, 0.037], [0.037, 0.037]]) {mesh(new THREE.CylinderGeometry(0.035, 0.029, 0.07, 32), M(0xf4f6f9, {rough: 0.4}), x, 0.035, z);
      const l = mesh(new THREE.CircleGeometry(0.0345, 32), M(0xffffff, {map: label('joghurt'), metal: 0.3, rough: 0.35}), x, 0.0705, z); l.rotation.x = -PI / 2;}
  } else if (kind === 'bananen') {
    for (let i = 0; i < 4; i++) {const c = new THREE.QuadraticBezierCurve3(new THREE.Vector3(-0.1, 0, 0), new THREE.Vector3(0, 0, 0.07 - i * 0.004), new THREE.Vector3(0.1, 0, 0));
      const m = mesh(new THREE.TubeGeometry(c, 24, 0.018, 12), M(0xf2d03a, {rough: 0.55}), 0, 0.018 + (i % 2) * 0.004, -0.03 + i * 0.022); m.scale.y = 0.85;
      mesh(new THREE.SphereGeometry(0.009, 10, 8), M(0x4a3520, {rough: 0.8}), 0.1, 0.018 + (i % 2) * 0.004, -0.03 + i * 0.022);}
    mesh(new THREE.BoxGeometry(0.03, 0.03, 0.08), M(0x8a9a3a, {rough: 0.7}), -0.11, 0.022, 0.003);
  }
  G.traverse(o => {if (o.isMesh) {o.castShadow = true; o.receiveShadow = true;}});
  return G;
}
// Liegend (Etikett nach oben) für die Draufsicht
export function lay(G) {const kind = G.userData.kind; if (['milch', 'saft', 'kaffee', 'nudeln', 'oel', 'wein', 'wasch', 'schoko'].includes(kind)) {G.rotation.x = -PI / 2;}
  const P = new THREE.Group(); P.add(G); G.updateMatrixWorld(true); const b = new THREE.Box3().setFromObject(G); G.position.y -= b.min.y; G.position.x -= (b.min.x + b.max.x) / 2; G.position.z -= (b.min.z + b.max.z) / 2; P.userData.size = b.getSize(new THREE.Vector3()); return P;}
