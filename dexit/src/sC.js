// Dexit-Stiltest C „Schwarzer Look“ (15.12.2026, wie Wirecard): schwarze Bühne, ein Ring aus 27 gefrästen Metall-Segmenten mit Länderkürzeln, in der Mitte die zwölf Sterne und die Zahl 27.
// Deutschlands Segment wird gold, rastet aus und fährt aus dem Ring, die Lücke leuchtet rot, die Zahl klappt auf 26. Aufruf: stiltest.html?s=C (&t=<Sekunde>)
import {THREE, PI, RED, V3, canvasTex, T, setup, fitCam, overlay, glowSprite} from './common.js';
import {EU, starGeo, dashPath, sm, seg, lerp, back, run} from './eu.js';
const {renderer, scene, cam} = setup({env: 0.36, hemi: 0.26, key: 2.4, keyCol: 0xffffff, sky: 0xaab6ff, ground: 0x0a0a0c});
const rim = new THREE.DirectionalLight(0x8fb2ff, 2.0); rim.position.set(3.5, 2.5, -4); scene.add(rim);
const warm = new THREE.DirectionalLight(0xffd9b0, 0.55); warm.position.set(4, -1.5, 3); scene.add(warm);
await overlay('dark', '5,5,7', {title: 'Deutschland<br><span style="color:#E01E2B">raus</span> aus<br>der EU?', sub: '', src: 'Stiltest C „Schwarzer Look“ · Modell vereinfacht'});
document.getElementById('logo').style.display = 'none';
document.body.style.background = 'radial-gradient(ellipse 85% 46% at 50% 51%,#20232c 0%,#101116 45%,#060608 80%,#040405 100%)';
Object.assign(document.getElementById('title').style, {left: '62px', top: '204px', fontSize: '116px', lineHeight: '.92', letterSpacing: '-3.5px', textTransform: 'uppercase'});
document.getElementById('shade').style.background = 'linear-gradient(to top,rgba(4,4,5,.9) 0,rgba(4,4,5,.6) 300px,rgba(4,4,5,0) 520px)';
const subEl = document.getElementById('sub');
const add = (geo, mat, x = 0, y = 0, z = 0, par = scene) => {const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; par.add(m); return m;};

// ---------- Ring aus 27 Segmenten
const N = 27, R1 = 0.9, R2 = 1.24, RM = (R1 + R2) / 2, D = 0.24, GAP = 0.026, STEP = 2 * PI / N, iDE = EU.indexOf('DE'), PH_DE = -38 * PI / 180, A0 = -STEP / 2 + GAP / 2, A1 = STEP / 2 - GAP / 2;
const metal = new THREE.MeshStandardMaterial({color: 0x9396a0, metalness: 0.92, roughness: 0.36});
const sh = new THREE.Shape(); sh.absarc(0, 0, R2, A0, A1, false); sh.absarc(0, 0, R1, A1, A0, true); sh.closePath();
const segGeo = new THREE.ExtrudeGeometry(sh, {depth: D - 0.024, curveSegments: 10, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelOffset: -0.012, bevelSegments: 3}); segGeo.translate(-RM, 0, -(D - 0.024) / 2);
const labTex = code => canvasTex(256, 128, (g, w, h) => {T(g, code, w / 2, h / 2 + 4, '800 86px "Inter Tight"', '#fff');});
const segs = EU.map((code, i) => {const ph = PH_DE - (i - iDE) * STEP, g = new THREE.Group(), mat = code === 'DE' ? metal.clone() : metal;
  add(segGeo, mat, 0, 0, 0, g); const lm = new THREE.MeshBasicMaterial({map: labTex(code), transparent: true, depthWrite: false, color: 0xe9ecf2, opacity: 0.9});
  const l = new THREE.Mesh(new THREE.PlaneGeometry(0.2, 0.1), lm); l.position.z = D / 2 + 0.0015; l.rotation.z = -ph; g.add(l);
  g.position.set(Math.cos(ph) * RM, Math.sin(ph) * RM, 0); g.rotation.z = ph; scene.add(g); return {g, ph, mat, lm, l, code};});
const de = segs[iDE], M0 = metal.color.clone(), GOLD = new THREE.Color(0xf2bd2e), L0 = new THREE.Color(0xe9ecf2), L1 = new THREE.Color(0x1c1404);

// ---------- Mitte: zwölf Sterne und die Zahl
const starM = new THREE.MeshStandardMaterial({color: 0xc5c8d0, metalness: 0.9, roughness: 0.3});
for (let i = 0; i < 12; i++) {const a = i * PI / 6; add(starGeo(0.058, 0.04, 0.004), starM, Math.sin(a) * 0.69, Math.cos(a) * 0.69, -0.02);}
const numTex = n => canvasTex(640, 480, (g, w, h) => {T(g, n, w / 2, 205, '800 300px "Inter Tight"', '#fff'); g.letterSpacing = '9px'; T(g, 'EU-STAATEN', w / 2 + 4, 405, '600 46px "Inter Tight"', '#a3a7b1');});
const t27 = numTex('27'), t26 = numTex('26'), num = new THREE.Mesh(new THREE.PlaneGeometry(0.84, 0.63), new THREE.MeshBasicMaterial({map: t27, transparent: true, depthWrite: false})); num.position.set(0, -0.01, 0.02); scene.add(num);

// ---------- rote Lücke
const red = new THREE.MeshBasicMaterial({color: RED, toneMapped: false}), opts = [];
for (let i = 0; i <= 8; i++) {const a = PH_DE + lerp(A0, A1, i / 8); opts.push(V3(Math.cos(a) * R2, Math.sin(a) * R2, D / 2));}
for (let i = 0; i <= 8; i++) {const a = PH_DE + lerp(A1, A0, i / 8); opts.push(V3(Math.cos(a) * R1, Math.sin(a) * R1, D / 2));}
const outline = dashPath(opts, 0.05, 0.03, 0.013, red); scene.add(outline);
const glow = glowSprite('255,40,50', 0.95, 0.8); glow.position.set(Math.cos(PH_DE) * RM, Math.sin(PH_DE) * RM, 0); scene.add(glow);
const gl = new THREE.PointLight(0xff2433, 0, 1.5, 2); gl.position.set(Math.cos(PH_DE) * RM, Math.sin(PH_DE) * RM, 0.05); scene.add(gl);

// ---------- Ablauf (5 s)
const PTS = [V3(-1.26, 1.26, 0), V3(1.26, 1.26, 0), V3(-1.26, -1.26, 0), V3(1.58, -1.3, 0.5)];
run(5, t => {
  const cu = sm(seg(t, 0.5, 1.0)), u1 = back(seg(t, 0.8, 1.25), 1.2), u2 = sm(seg(t, 1.25, 2.5)), r = RM + 0.62 * u2;
  de.g.position.set(Math.cos(PH_DE) * r, Math.sin(PH_DE) * r, 0.2 * u1 + 0.3 * u2); de.g.rotation.set(0.06 * u2, -0.14 * u2, PH_DE + 0.16 * u2); de.l.rotation.z = -de.g.rotation.z;
  de.mat.color.copy(M0).lerp(GOLD, cu); de.mat.roughness = lerp(0.36, 0.28, cu); de.lm.color.copy(L0).lerp(L1, cu);
  const ru = seg(t, 1.5, 2.6); outline.show(ru); glow.material.opacity = sm(seg(t, 1.4, 2.4)) * 0.9; gl.intensity = sm(seg(t, 1.4, 2.4)) * 1.6;
  const fl = seg(t, 2.7, 3.15); num.material.map = fl < 0.5 ? t27 : t26; num.scale.y = Math.max(0.02, Math.abs(Math.cos(PI * fl)));
  const az = lerp(-13, 11, t / 5), el = lerp(6, 3, sm(t / 5)); fitCam(cam, PTS, az, el, {x0: 50, x1: 1030, y0: 598, y1: 1412});
  subEl.textContent = t < 2.8 ? 'Die EU hat 27 Mitgliedstaaten' : 'Dann wären es nur noch 26';
  subEl.style.opacity = t < 2.8 ? seg(t, 0.2, 0.5) * (1 - seg(t, 2.6, 2.8)) : seg(t, 2.8, 3.0);
  renderer.render(scene, cam);});
