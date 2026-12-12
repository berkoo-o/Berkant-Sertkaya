// Stil 2: Fußball-Übertragung am Abend. Der Bundestag als Stadion: Die Tribüne ist ein Halbrund in den Farben der Fraktionen
// (vom Präsidium aus links nach rechts: Linke, Grüne, SPD, CDU/CSU, AfD), vorne zeigt der Schiedsrichter einem Spieler die Rote Karte (roter Faden).
// Figuren ohne Gesicht im Stil von Vinylfiguren, TV-Grafiken statt Titel (Score-Bug oben links, Bauchbinde unten).
import {THREE, setup, fitCam, canvasTex, overlay, fontsReady, T, V3, PI, R, RED, rbox, glowSprite} from './common.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {BokehPass} from 'three/addons/postprocessing/BokehPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
await fontsReady();
const {renderer, scene, cam, key, hemi} = setup({exposure: 1.05, env: 0.35, key: 3.2, hemi: 0.35, sky: 0x9fb7ff, ground: 0x24402a, shadowR: 2, keyCol: 0xf2f5ff});
key.position.set(-6, 9, 7); key.target.position.set(0, 0, 0); Object.assign(key.shadow.camera, {left: -5, right: 5, top: 5, bottom: -5, far: 40});
scene.background = canvasTex(1080, 1920, (g, w, h) => {const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#060a18'); gr.addColorStop(0.45, '#12203f'); gr.addColorStop(0.62, '#1b2c4c'); gr.addColorStop(1, '#0b1322');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);});
scene.fog = new THREE.Fog(0x16233f, 30, 80);
const mat = (c, r = 0.6, o = {}) => new THREE.MeshStandardMaterial({color: c, roughness: r, ...o});
const add = (g, m, x, y, z, p = scene) => {const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o;};

// ---------- Rasen mit Mähstreifen und Linien ----------
const grass = canvasTex(2048, 2048, (g, w, h) => {for (let i = 0; i < 16; i++) {g.fillStyle = i % 2 ? '#3f8a3a' : '#4a9a42'; g.fillRect(0, i * h / 16, w, h / 16);}
  for (let i = 0; i < 90000; i++) {g.fillStyle = `rgba(${20 + R() * 60},${70 + R() * 80},${20 + R() * 40},${0.18})`; g.fillRect(R() * w, R() * h, 2, 3 + R() * 4);}
  g.strokeStyle = 'rgba(245,248,240,0.92)'; g.lineWidth = 9; const m = 60, cx = w / 2;
  g.strokeRect(m, m, w - 2 * m, h - 2 * m); g.beginPath(); g.moveTo(m, h / 2); g.lineTo(w - m, h / 2); g.stroke();
  g.beginPath(); g.arc(cx, h / 2, 260, 0, PI * 2); g.stroke(); g.fillStyle = 'rgba(245,248,240,0.95)'; g.beginPath(); g.arc(cx, h / 2, 14, 0, PI * 2); g.fill();
  g.strokeRect(cx - 520, h - m - 330, 1040, 330); g.strokeRect(cx - 240, h - m - 120, 480, 120); g.strokeRect(cx - 520, m, 1040, 330); g.strokeRect(cx - 240, m, 480, 120);});
const pitch = new THREE.Mesh(new THREE.PlaneGeometry(36, 36), mat(0xffffff, 0.92, {map: grass})); pitch.rotation.x = -PI / 2; pitch.receiveShadow = true; scene.add(pitch);
// Bandenwerbung als neutrale LED-Bande (nur Text „BUNDESTAG“ und Muster)
{const t = canvasTex(4096, 128, (g, w, h) => {g.fillStyle = '#0d1a33'; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) {g.fillStyle = i % 2 ? '#1f3a6e' : '#13284f'; g.fillRect(i * w / 8, 0, w / 8, h);
    T(g, i % 2 ? 'PLENUM' : 'BUNDESTAG', i * w / 8 + w / 16, h / 2 + 3, '800 70px "Inter Tight"', 'rgba(220,232,255,0.92)');}});
 const b = new THREE.Mesh(new THREE.PlaneGeometry(32, 1.0), new THREE.MeshBasicMaterial({map: t, toneMapped: false})); b.position.set(-4, 0.5, -8); scene.add(b);
 add(new THREE.BoxGeometry(32, 1.0, 0.2), mat(0x0a0f1c, 0.6), -4, 0.5, -8.12);}

// ---------- Tribüne als Halbrund in Fraktionsfarben ----------
const PARTIES = [['Linke', 64, 0xc24d97], ['Grüne', 85, 0x5bb143], ['SPD', 121, 0xd2604c], ['CDU/CSU', 208, 0x2c2e36], ['AfD', 152, 0x2f8fd8]];
const TOT = PARTIES.reduce((a, p) => a + p[1], 0), SX0 = -19, SX1 = 11;
const fanGeo = new THREE.CapsuleGeometry(0.11, 0.16, 4, 10), headGeo = new THREE.SphereGeometry(0.075, 10, 8), fans = [];
for (let r = 0; r < 24; r++) {const z = -9.6 - r * 0.62, y = 1.2 + r * 0.44;
  add(new THREE.BoxGeometry(SX1 - SX0 + 2, 0.44, 0.62), mat(0x3a4253, 0.9), (SX0 + SX1) / 2, y - 0.22, z);
  const n = Math.floor((SX1 - SX0) / 0.32);
  for (let i = 0; i < n; i++) {const u = (i + 0.5) / n; let acc = 0, col = PARTIES[0][2]; for (const p of PARTIES) {acc += p[1] / TOT; if (u <= acc) {col = p[2]; break;}}
    if (R() < 0.06) continue; fans.push([SX0 + (SX1 - SX0) * u + (R() - 0.5) * 0.1, y + 0.2 + R() * 0.06, z + (R() - 0.5) * 0.1, col]);}}
{const im = new THREE.InstancedMesh(fanGeo, mat(0xffffff, 0.55), fans.length), ih = new THREE.InstancedMesh(headGeo, mat(0xd9b494, 0.6), fans.length), M = new THREE.Matrix4(), C = new THREE.Color();
  fans.forEach(([x, y, z, c], i) => {M.makeTranslation(x, y, z); im.setMatrixAt(i, M); M.makeTranslation(x, y + 0.24, z); ih.setMatrixAt(i, M); C.set(c).multiplyScalar(0.8 + R() * 0.35); im.setColorAt(i, C);
    C.setHSL(0.07, 0.35, 0.35 + R() * 0.35); ih.setColorAt(i, C);}); scene.add(im, ih);}
// Dach und Flutlichter über der Tribüne
add(new THREE.BoxGeometry(34, 0.5, 16), mat(0x161c2b, 0.7), -4, 12.6, -17);
for (let k = 0; k < 9; k++) {const s = glowSprite('235,242,255', 2.6, 0.95); s.position.set(-17 + k * 3.4, 12.2, -9.6); scene.add(s);}
// Anzeigetafel über der Tribüne (Bundesadler-Ort): Spielstand als Ordnungsrufe
{const t = canvasTex(1024, 384, (g, w, h) => {g.fillStyle = '#05070d'; g.fillRect(0, 0, w, h); g.strokeStyle = '#2b3a5c'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
   T(g, 'ORDNUNGSRUFE', w / 2, 82, '800 64px "Inter Tight"', '#ffd34d'); T(g, '2017–21', w * 0.28, 190, '600 54px "Inter Tight"', '#cfd8ea'); T(g, '2021–25', w * 0.72, 190, '600 54px "Inter Tight"', '#cfd8ea');
   T(g, '47', w * 0.28, 298, '800 118px "Inter Tight"', '#ffffff'); T(g, '135', w * 0.72, 298, '800 118px "Inter Tight"', '#ffffff');});
 const s = new THREE.Mesh(new THREE.PlaneGeometry(6.4, 2.4), new THREE.MeshBasicMaterial({map: t, toneMapped: false})); s.position.set(-9, 10.2, -9.2); scene.add(s);
 add(new THREE.BoxGeometry(6.7, 2.7, 0.3), mat(0x10141f, 0.6), -9, 10.2, -9.4);}

// ---------- Figuren ohne Gesicht (Vinyl-Look) ----------
const SKIN = mat(0xe0b896, 0.5), vinyl = c => mat(c, 0.38, {envMapIntensity: 1.2});
function person({shirt, shorts, socks, num, armL = [0, 0, 0.15], armR = [0, 0, -0.15], lean = 0}) {const f = new THREE.Group(), cap = (r, l, m) => new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 8, 18), m);
  const torso = cap(0.24, 0.42, vinyl(shirt)); torso.position.y = 1.32; torso.scale.z = 0.72; f.add(torso);
  const hips = cap(0.24, 0.12, vinyl(shorts)); hips.position.y = 0.97; hips.scale.z = 0.8; f.add(hips);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.075, 0.085, 0.12, 16), SKIN); neck.position.y = 1.72; f.add(neck);
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.19, 32, 24), SKIN); head.scale.set(0.92, 1.08, 0.98); head.position.y = 1.93; f.add(head); for (const s of [-1, 1]) {const sh = new THREE.Mesh(new THREE.SphereGeometry(0.1, 16, 12), vinyl(shirt)); sh.position.set(s * 0.29, 1.6, 0); f.add(sh);}
  const hair = new THREE.Mesh(new THREE.SphereGeometry(0.196, 32, 16, 0, PI * 2, 0, PI * 0.42), vinyl(0x2b2420)); hair.position.y = 1.95; hair.rotation.x = -0.25; f.add(hair);
  for (const s of [-1, 1]) {const leg = new THREE.Group(); leg.position.set(s * 0.12, 0.92, 0);
    const th = cap(0.1, 0.28, SKIN); th.position.y = -0.24; leg.add(th); const sk = cap(0.088, 0.3, vinyl(socks)); sk.position.y = -0.62; leg.add(sk);
    const shoe = new THREE.Mesh(rbox(0.13, 0.09, 0.28, 0.04), vinyl(0x15161a)); shoe.position.set(0, -0.86, 0.06); leg.add(shoe); leg.rotation.x = s * 0.06; f.add(leg);
    const arm = new THREE.Group(), [ax, ay, az] = s < 0 ? armL : armR; arm.position.set(s * 0.32, 1.6, 0); arm.rotation.set(ax, ay, az);
    const ua = cap(0.078, 0.26, vinyl(shirt)); ua.position.y = -0.2; arm.add(ua); const fa = cap(0.066, 0.26, SKIN); fa.position.y = -0.52; arm.add(fa);
    const hand = new THREE.Mesh(new THREE.SphereGeometry(0.07, 16, 12), SKIN); hand.position.y = -0.72; arm.add(hand); f.add(arm); f.userData['arm' + (s < 0 ? 'L' : 'R')] = arm;}
  if (num) {const t = canvasTex(256, 256, (g, w, h) => T(g, num, w / 2, h / 2 + 6, '800 190px "Inter Tight"', '#ffffff'));
    const n = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.34), new THREE.MeshStandardMaterial({map: t, transparent: true, roughness: 0.5})); n.position.set(0, 1.36, -0.18); n.rotation.y = PI; f.add(n);}
  f.rotation.x = lean; f.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true;}); scene.add(f); return f;}
// Schiedsrichter (schwarz) mit erhobener Roter Karte, Spieler (weiß, Nr. 21) mit fragend gehobenen Händen
const ref = person({shirt: 0x15171d, shorts: 0x15171d, socks: 0x15171d, armR: [0, 0, PI * 0.93], armL: [0.2, 0, 0.12]});
ref.position.set(0.15, 0, 0); ref.rotation.y = -0.75;
const card = add(rbox(0.2, 0.28, 0.012, 0.015), new THREE.MeshStandardMaterial({color: RED, roughness: 0.35, emissive: RED, emissiveIntensity: 0.35}), 0, -0.86, 0.04, ref.userData.armR);
card.rotation.z = 0.1;
// Pfeife an der Kordel
add(new THREE.CylinderGeometry(0.02, 0.02, 0.09, 12), mat(0xd8dbe0, 0.25, {metalness: 0.9}), 0.08, 1.55, 0.17, ref).rotation.z = PI / 2;
const pl = person({shirt: 0xdedfe4, shorts: 0xdedfe4, socks: 0xdedfe4, num: '21', armL: [-0.35, 0, -0.55], armR: [-0.35, 0, 0.55]});
pl.position.set(-1.25, 0, 1.0); pl.rotation.y = 2.19;
// zwei Mitspieler und ein Ball im Hintergrund
const p2 = person({shirt: 0xdedfe4, shorts: 0xdedfe4, socks: 0xdedfe4, num: '7'}); p2.position.set(-9, 0, -5.5); p2.visible = false;
const p3 = person({shirt: 0x2a2d35, shorts: 0x2a2d35, socks: 0x2a2d35, num: '9'}); p3.position.set(4.2, 0, -5.8); p3.rotation.y = -0.4;
{const ball = canvasTex(512, 256, (g, w, h) => {g.fillStyle = '#f7f7f7'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b1b1f'; for (let i = 0; i < 12; i++) {const x = (i % 6) * w / 6 + (i > 5 ? w / 12 : 0), y = i > 5 ? h * 0.7 : h * 0.3;
   g.beginPath(); for (let k = 0; k < 5; k++) {const a = k / 5 * PI * 2 - PI / 2; g.lineTo(x + Math.cos(a) * 26, y + Math.sin(a) * 30);} g.fill();}});
 add(new THREE.SphereGeometry(0.11, 32, 24), mat(0xffffff, 0.45, {map: ball}), 1.4, 0.11, -0.9);}

// Gegenlicht von hinten oben (Flutlicht), damit die Figuren eine helle Kante bekommen
const rim = new THREE.DirectionalLight(0xcfe0ff, 2.6); rim.position.set(2, 8, -12); scene.add(rim);
const rim2 = new THREE.SpotLight(0xffffff, 60, 30, 0.5, 0.6); rim2.position.set(-6, 10, -8); rim2.target.position.set(0, 1.5, 0); scene.add(rim2, rim2.target);

// ---------- Kamera: tief auf Höhe der Hüfte, Teleobjektiv wie bei TV-Nahaufnahmen ----------
cam.fov = 20; cam.updateProjectionMatrix(); fitCam(cam, [V3(-1.6, 0, 1.0), V3(-1.0, 2.15, 1.0), V3(0.45, 0, 0), V3(0.35, 2.9, 0)], 24, 6, {x0: 150, x1: 930, y0: 400, y1: 1228});
await overlay('', '9,12,22', {layout: 'tv'});
// TV-Grafiken: Score-Bug oben links, Bauchbinde mit der großen Zahl unten
document.getElementById('num').style.display = 'none';
const st = document.createElement('style'); st.textContent = `
#bug{position:absolute;left:64px;top:190px;display:flex;align-items:stretch;font-family:'Inter Tight';border-radius:10px;overflow:hidden;box-shadow:0 6px 24px rgba(0,0,0,.45)}
#bug b{background:#fff;color:#11131a;font-weight:800;font-size:34px;padding:12px 18px;letter-spacing:-.5px}
#bug span{background:rgba(12,16,28,.88);color:#fff;font-weight:600;font-size:30px;padding:14px 20px;letter-spacing:1px}
#bug i{background:#ffd34d;width:22px;margin:16px 10px 16px 0;border-radius:3px}
#lt{position:absolute;left:64px;right:64px;bottom:478px;white-space:nowrap;font-family:'Inter Tight';color:#fff}
#lt .k{display:inline-block;background:${'#' + new THREE.Color(RED).getHexString()};font-weight:800;font-size:28px;letter-spacing:3px;padding:8px 18px;border-radius:6px 6px 0 0}
#lt .b{background:rgba(10,14,26,.9);padding:16px 26px 20px;border-radius:0 12px 12px 12px;display:flex;align-items:baseline;gap:26px}
#lt .n{font-weight:800;font-size:104px;letter-spacing:-3px;line-height:1}
#lt .s{font-family:Poppins;font-weight:500;font-size:29px;line-height:1.25;opacity:.92}`;
document.head.appendChild(st);
const ov = document.getElementById('ov');
ov.insertAdjacentHTML('beforeend', `<div id="bug"><b>BT</b><span>21. WAHLPERIODE</span><span style="padding-left:6px">REGIERUNGSBEFRAGUNG</span><i></i><i></i><i></i></div>
<div id="lt"><div class="k">ORDNUNGSGELD</div><div class="b"><div class="n">2.000 €</div><div class="s">nach drei Ordnungsrufen<br>innerhalb von drei Sitzungswochen</div></div></div>`);
document.getElementById('shade').style.background = 'linear-gradient(to bottom,rgba(6,9,18,.55) 0,rgba(6,9,18,0) 360px),linear-gradient(to top,rgba(6,9,18,.92) 0,rgba(6,9,18,.75) 380px,rgba(6,9,18,.35) 560px,rgba(6,9,18,0) 700px)';
document.getElementById('src').textContent = 'Deutscher Bundestag · Modell vereinfacht, Sitzanteile der Fraktionen';
const comp = new EffectComposer(renderer, new THREE.WebGLRenderTarget(1080, 1920, {samples: 4, type: THREE.HalfFloatType}));
comp.addPass(new RenderPass(scene, cam));
const fd = V3(-0.5, 1.4, 0.4).applyMatrix4(cam.matrixWorldInverse).z * -1; comp.addPass(new BokehPass(scene, cam, {focus: fd, aperture: 0.0024, maxblur: 0.01}));
comp.addPass(new UnrealBloomPass(new THREE.Vector2(540, 960), 0.45, 0.5, 0.92)); comp.addPass(new OutputPass()); comp.render(); window.ready = true;
window.PROJ = (x, y, z) => {const q = V3(x, y, z).project(cam); return [(q.x + 1) / 2 * 1080, (1 - q.y) / 2 * 1920];};
