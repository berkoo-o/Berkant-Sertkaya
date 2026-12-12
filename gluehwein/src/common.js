// Gemeinsame Teile der Glühwein-Stiltests (03.12.2026): Texte im Bild, Hilfsfunktionen, Bude, Becher, Figuren, Bäume, Schnee.
import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE};
export const W = 1080, H = 1920, RED = 0xE01E2B, REDS = '#E01E2B', PI = Math.PI;
let seed = 7; export const R = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
export const q = new URLSearchParams(location.search);
export const rbox = (w, h, d, r = 0.01, s = 3) => new RoundedBoxGeometry(w, h, d, s, Math.max(0.0005, Math.min(r, w / 2 - 0.0005, h / 2 - 0.0005, d / 2 - 0.0005)));
export function canvasTex(w, h, draw, o = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.colorSpace = o.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 8;
  if (o.rep) {t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...o.rep);} return t;
}
export const T = (g, s, x, y, font, col, align = 'center', base = 'middle') => {g.font = font; g.fillStyle = col; g.textAlign = align; g.textBaseline = base; g.fillText(s, x, y);};
export function fit(g, s, maxW, weight, start, fam = '"Inter Tight"') {let fs = start; do {g.font = `${weight} ${fs}px ${fam}`; fs -= 2;} while (g.measureText(s).width > maxW && fs > 6); return g.font;}
export const done = () => {window.ready = true;};

// Texte im Bild (für alle Stile gleich, damit man die Looks vergleichen kann)
export async function overlay(theme, bg = '255,255,255') {
  const fonts = ['800 100px "Inter Tight"', '900 100px "Inter Tight"', '600 100px "Inter Tight"', '400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins'];
  await Promise.all(fonts.map(f => document.fonts.load(f)));
  document.body.className = theme;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('num').innerHTML = '5 €<small>kostet ein Becher Glühwein auf vielen Weihnachtsmärkten.</small>';
  document.getElementById('sub').textContent = 'Aber wie viel davon ist eigentlich Wein?';
  document.getElementById('src').textContent = 'Stiltest · Zahlen folgen nach dem Faktencheck · Modell vereinfacht';
}

// Schild mit Schrift (Textur)
export const signTex = (txt, bg, fg, w = 1024, h = 160, font = '800') => canvasTex(w, h, (g, cw, ch) => {g.fillStyle = bg; g.fillRect(0, 0, cw, ch); T(g, txt, cw / 2, ch * 0.54, fit(g, txt, cw * 0.86, font, ch * 0.72), fg);});
export const badgeTex = (txt = '5 €', bg = REDS, fg = '#fff') => canvasTex(256, 256, (g, w, h) => {g.fillStyle = bg; g.fillRect(0, 0, w, h); T(g, txt, w / 2, h * 0.53, fit(g, txt, w * 0.7, 900, 130), fg);});
export const woodTex = (base = '#c89a62', dark = 'rgba(90,50,20,', n = 160, rep = [1, 1]) => canvasTex(512, 512, (g, w, h) => {g.fillStyle = base; g.fillRect(0, 0, w, h);
  for (let i = 0; i < n; i++) {const y = R() * h; g.strokeStyle = dark + (0.05 + R() * 0.12) + ')'; g.lineWidth = 1 + R() * 3; g.beginPath(); g.moveTo(0, y); for (let x = 0; x <= w; x += 32) g.lineTo(x, y + Math.sin(x / 70 + i) * 4); g.stroke();}}, {rep});

// Becher (steht mit dem Boden auf y = 0), Größe s = Höhe
export function mug(M, s = 0.06, col = 0xf3efe6, wine = 0x5a1220, glass = null) {
  const G = new THREE.Group(), r = s * 0.42;
  const pts = [[0, 0], [r * 0.85, 0], [r * 0.95, s * 0.06], [r, s * 0.95], [r * 1.04, s], [r * 0.92, s], [r * 0.88, s * 0.12], [0, s * 0.12]].map(p => new THREE.Vector2(p[0], p[1]));
  const body = new THREE.Mesh(new THREE.LatheGeometry(pts, 32), glass || M(col, {rough: 0.35})); G.add(body);
  const h = new THREE.Mesh(new THREE.TorusGeometry(s * 0.26, s * 0.06, 10, 24, PI), glass || M(col, {rough: 0.35})); h.rotation.z = -PI / 2; h.position.set(r * 1.02, s * 0.5, 0); G.add(h);
  const l = new THREE.Mesh(new THREE.CircleGeometry(r * 0.9, 28), M(wine, {rough: 0.15})); l.rotation.x = -PI / 2; l.position.y = s * 0.84; G.add(l);
  G.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true;}); return G;
}

// Figur: Mantel, Kopf, Mütze mit Bommel (steht auf y = 0), Höhe etwa 0.8 * s
export function person(M, s = 1, coat = 0x3c5a7a, hat = 0xe9e1d0, skin = 0xf0c8a8, o = {}) {
  const G = new THREE.Group();
  const add = (geo, mat, x, y, z) => {const m = new THREE.Mesh(geo, mat); m.position.set(x * s, y * s, z * s); m.castShadow = m.receiveShadow = true; G.add(m); return m;};
  add(new THREE.CylinderGeometry(0.075 * s, 0.11 * s, 0.44 * s, 24), o.coatMat || M(coat, {rough: 0.85}), 0, 0.22, 0);
  add(new THREE.SphereGeometry(0.075 * s, 24, 16), o.coatMat || M(coat, {rough: 0.85}), 0, 0.44, 0).scale.y = 0.6;
  add(new THREE.TorusGeometry(0.06 * s, 0.022 * s, 10, 24), M(o.scarf ?? 0xd9cfb8, {rough: 0.9}), 0, 0.47, 0).rotation.x = PI / 2;
  add(new THREE.SphereGeometry(0.07 * s, 24, 16), o.skinMat || M(skin, {rough: 0.6}), 0, 0.555, 0);
  add(new THREE.SphereGeometry(0.073 * s, 24, 12, 0, PI * 2, 0, PI / 2), M(hat, {rough: 0.9}), 0, 0.575, 0);
  add(new THREE.SphereGeometry(0.03 * s, 12, 10), M(hat, {rough: 1}), 0, 0.655, 0);
  if (o.mug) {const m = mug(M, 0.07 * s, 0xf3efe6); m.position.set(0.06 * s, 0.3 * s, 0.1 * s); G.add(m);}
  return G;
}

// Tanne aus Kegeln (steht auf y = 0)
export function tree(M, h = 1, col = 0x2f5a3f, snow = false, o = {}) {
  const G = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.04 * h, 0.05 * h, 0.16 * h, 12), o.trunkMat || M(0x5a3b24, {rough: 0.9})); trunk.position.y = 0.08 * h; G.add(trunk);
  for (let i = 0; i < 4; i++) {const r = (0.36 - i * 0.075) * h, ch = (0.36 - i * 0.04) * h, y = (0.14 + i * 0.19) * h;
    const c = new THREE.Mesh(new THREE.ConeGeometry(r, ch, o.seg || 28), o.mat || M(col, {rough: 0.8})); c.position.y = y + ch / 2; G.add(c);
    if (snow) {const s = new THREE.Mesh(new THREE.ConeGeometry(r * 0.5, ch * 0.42, o.seg || 28), M(0xf4f6fa, {rough: 0.9})); s.position.y = y + ch - ch * 0.21 + 0.004 * h; G.add(s);}}
  G.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true;}); return G;
}

// Glühweinbude: Giebel nach vorn (+z), Breite 1.2, Firsthöhe etwa 1.5, steht auf y = 0
export function stall(M, o = {}) {
  const G = new THREE.Group(); const bulbs = [];
  const add = (geo, mat, x, y, z, par = G) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};
  const wood = o.woodMat || M(o.wood ?? 0x8a5a36, {rough: 0.8}), dark = o.innerMat || M(o.inner ?? 0x3a2416, {rough: 0.9}), top = o.topMat || wood;
  const roofM = o.roofMat || M(o.roof ?? 0x2f4a3a, {rough: 0.7});
  add(new THREE.BoxGeometry(1.24, 0.04, 0.74), dark, 0, 0.02, 0);
  add(new THREE.BoxGeometry(1.2, 0.98, 0.04), dark, 0, 0.53, -0.33);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.04, 0.98, 0.7), wood, s * 0.58, 0.53, 0);
  add(new THREE.BoxGeometry(1.2, 0.44, 0.05), wood, 0, 0.26, 0.32);
  for (let i = -5; i <= 5; i++) add(new THREE.BoxGeometry(0.008, 0.42, 0.004), dark, i * 0.105, 0.26, 0.347);
  add(rbox(1.3, 0.035, 0.2, 0.008), top, 0, 0.495, 0.33);
  for (const s of [-1, 1]) add(new THREE.BoxGeometry(0.06, 1.0, 0.06), wood, s * 0.58, 0.52, 0.33);
  // Rückregal mit Topf und Bechern
  add(new THREE.BoxGeometry(1.1, 0.03, 0.18), wood, 0, 0.6, -0.22);
  const pot = add(new THREE.CylinderGeometry(0.11, 0.1, 0.17, 28), o.potMat || M(0xb8bcc2, {metal: 0.8, rough: 0.35}), -0.25, 0.7, -0.2);
  for (let i = 0; i < 5; i++) {const m = mug(M, 0.06, o.mugCol ?? 0xf3efe6); m.position.set(0.05 + i * 0.085, 0.615, -0.2); G.add(m);}
  // Becher auf der Theke
  for (const x of [-0.38, 0.3, 0.42]) {const m = mug(M, 0.065, o.mugCol ?? 0xf3efe6); m.position.set(x, 0.513, 0.36); m.rotation.y = R() * 2; G.add(m);}
  // Schild unter dem Giebel
  const sm = o.signMat || M(0xffffff, {map: signTex(o.sign || 'Glühwein', o.signBg || '#24402f', o.signFg || '#f3e6c8'), rough: 0.6});
  add(new THREE.BoxGeometry(1.24, 0.17, 0.045), [wood, wood, wood, wood, sm, wood], 0, 1.07, 0.35);
  // Giebeldach (First entlang z)
  const a = o.pitch ?? 0.5, run = 0.7, rise = run * Math.tan(a), L = run / Math.cos(a), y0 = 1.155;
  for (const s of [-1, 1]) {const p = add(new THREE.BoxGeometry(L + 0.02, 0.045, 0.9), roofM, s * run / 2, y0 + rise / 2 + 0.02, 0); p.rotation.z = -s * a;
    if (o.snow) {const sn = add(rbox(L - 0.02, 0.05, 0.86, 0.02), o.snowMat || M(0xf6f8fb, {rough: 0.95}), s * run / 2 - s * Math.sin(a) * 0.04, y0 + rise / 2 + 0.065, 0); sn.rotation.z = -s * a;}}
  const sh = new THREE.Shape(); sh.moveTo(-0.62, 0); sh.lineTo(0.62, 0); sh.lineTo(0, 0.62 * Math.tan(a)); sh.closePath();
  add(new THREE.ExtrudeGeometry(sh, {depth: 0.04, bevelEnabled: false}), o.gableMat || wood, 0, y0, 0.33);
  add(new THREE.ExtrudeGeometry(sh, {depth: 0.04, bevelEnabled: false}), o.gableMat || wood, 0, y0, -0.37);
  // Stern im Giebel
  const st = new THREE.Shape(); for (let i = 0; i < 10; i++) {const rr = i % 2 ? 0.035 : 0.085, an = PI / 2 + i * PI / 5; (i ? st.lineTo : st.moveTo).call(st, Math.cos(an) * rr, Math.sin(an) * rr);} st.closePath();
  const star = add(new THREE.ExtrudeGeometry(st, {depth: 0.015, bevelEnabled: false}), o.starMat || M(0xf2d27a, {emi: o.glow ? 0xffc860 : 0, emiI: o.glow ? 1.2 : 0, rough: 0.4, metal: o.glow ? 0 : 0.5}), 0, y0 + 0.17, 0.375);
  // Verkäufer hinter der Theke
  if (o.vendor !== false) {const v = person(M, 1.0, o.vendorCoat ?? 0x6a2a34, o.vendorHat ?? 0x2f4a3a, 0xf0c8a8, o.vendorOpt || {}); v.position.set(-0.05, 0.04, -0.02); G.add(v);}
  // Preisschild (roter Faden)
  const bt = badgeTex(); bt.center.set(0.5, 0.5); bt.rotation = +(q.get('br') ?? PI / 2); const bm = o.badgeMat || M(0xffffff, {map: bt, rough: 0.5});
  if (o.badge !== false) {const badge = add(new THREE.CylinderGeometry(0.12, 0.12, 0.025, 40), [M(RED, {rough: 0.5}), bm, M(RED, {rough: 0.5})], 0.47, 0.76, 0.37); badge.rotation.x = PI / 2; badge.rotation.y = +(o.badgeRot ?? 0);}
  // Lichterkette an der Dachkante
  if (o.bulbs) {const bm2 = M(0xffd890, {emi: 0xffc060, emiI: o.bulbI ?? 3, rough: 0.3});
    for (const s of [-1, 1]) for (let i = 0; i <= 7; i++) {const t = i / 7; add(new THREE.SphereGeometry(0.016, 10, 8), bm2, s * (0.7 - 0.7 * t), y0 + rise * t - 0.035, 0.46).castShadow = false;}
    for (let i = 0; i <= 12; i++) {const t = i / 12, x = -0.6 + 1.2 * t; add(new THREE.SphereGeometry(0.014, 10, 8), bm2, x, 0.96 - Math.sin(t * PI) * 0.05, 0.38).castShadow = false;}}
  return G;
}

// Schneeflocken als Punkte in einer Kiste oder Kugel
export function snowfall(n, box, o = {}) {
  const tex = canvasTex(64, 64, (g, w, h) => {const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.45, 'rgba(255,255,255,.85)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = gr; g.fillRect(0, 0, w, h);});
  const p = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {let x, y, z;
    if (o.sphere) {do {x = R() * 2 - 1; y = R() * 2 - 1; z = R() * 2 - 1;} while (x * x + y * y + z * z > 1); x *= o.sphere; y *= o.sphere; z *= o.sphere;}
    else {x = box[0] + R() * (box[1] - box[0]); y = box[2] + R() * (box[3] - box[2]); z = box[4] + R() * (box[5] - box[4]);}
    p.set([x, y, z], i * 3);}
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  return new THREE.Points(g, new THREE.PointsMaterial({map: tex, size: o.size || 0.03, transparent: true, depthWrite: false, color: o.color || 0xffffff, opacity: o.opacity ?? 0.9}));
}

// Unscharfer Hintergrund mit warmen Lichtpunkten (Bokeh)
export function bokehBg(top, bottom, n = 40, cols = ['255,190,110', '255,150,80', '255,220,160']) {
  return canvasTex(1080, 1920, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, top); gr.addColorStop(1, bottom); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < n; i++) {const x = R() * w, y = h * (0.15 + R() * 0.55), r = 30 + R() * 90, c = cols[i % cols.length];
      const rg = g.createRadialGradient(x, y, r * 0.2, x, y, r); rg.addColorStop(0, `rgba(${c},${0.18 + R() * 0.25})`); rg.addColorStop(0.75, `rgba(${c},${0.1 + R() * 0.12})`); rg.addColorStop(1, `rgba(${c},0)`); g.fillStyle = rg; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();}});
}

// Standard-Material
export const STD = (c, o = {}) => new THREE.MeshStandardMaterial({color: c, map: o.map || null, roughness: o.rough ?? 0.6, metalness: o.metal ?? 0, transparent: !!o.transparent, opacity: o.opacity ?? 1, emissive: o.emi ?? 0, emissiveIntensity: o.emiI ?? 1, emissiveMap: o.emiMap || null});
