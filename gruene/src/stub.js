// Platzhalter für gruene/src/land.js und gruene/src/desk.js, solange eines der beiden fehlt oder beim Laden scheitert.
// Gleiche Schnittstelle wie die echten Szenenmodule: create({renderer, W, H, variant}) → {render(t)}, t = Sekunden Sprechzeit.
// Zusätzlich nimmt der Platzhalter `name` ('land' hell, 'desk' dunkel-warm) entgegen. Er zeigt groß Segmentname und Zeit,
// damit man die Schnitte des Rahmens prüfen kann; der ganze Zustand hängt nur von t ab.
import * as THREE from 'three';

export async function create({renderer, W = 1080, H = 1920, variant = 'a', name = 'land'}) {
  await Promise.all(['800 60px "Inter Tight"', '500 40px Poppins'].map(f => document.fonts.load(f)));
  const light = name !== 'desk';
  const C = light ? {bg: '#ECE8DF', floor: '#F4F1EA', box: ['#8fb48a', '#d9d3c6', '#5d82ad'], ink: '#1b1b22', sub: '#6a6a70'}
    : {bg: '#231811', floor: '#5a3d28', box: ['#c58a4a', '#8a5a36', '#e2b77a'], ink: '#fff4e2', sub: '#d1b596'};
  const scene = new THREE.Scene(); scene.background = new THREE.Color(C.bg);
  const cam = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
  scene.add(new THREE.HemisphereLight('#ffffff', light ? '#cfc5b6' : '#3a2415', light ? 1.6 : 0.9));
  const sun = new THREE.DirectionalLight(light ? '#fff3e2' : '#ffc98a', light ? 2.6 : 3.2); sun.position.set(-3, 6, 4); scene.add(sun);
  const floor = new THREE.Mesh(new THREE.CircleGeometry(3.2, 64), new THREE.MeshStandardMaterial({color: C.floor, roughness: 0.8})); floor.rotation.x = -Math.PI / 2; scene.add(floor);
  const boxes = C.box.map((c, i) => {const h = 0.5 + i * 0.35, m = new THREE.Mesh(new THREE.BoxGeometry(0.6, h, 0.6), new THREE.MeshStandardMaterial({color: c, roughness: 0.6}));
    m.position.set((i - 1) * 0.95, h / 2, 0); scene.add(m); return m;});
  // Tafel mit Segmentname und Zeit (immer zur Kamera gedreht, liegt in der Bildmitte zwischen Titel und Untertitel)
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 640; const g = cv.getContext('2d', {willReadFrequently: true});   // auf der CPU gezeichnet, damit die Schrift bei jeder Reihenfolge der Bilder gleich aussieht
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const board = new THREE.Mesh(new THREE.PlaneGeometry(2.5, 2.5 * 640 / 1024), new THREE.MeshBasicMaterial({map: tex, transparent: true, toneMapped: false, depthTest: false}));
  board.renderOrder = 10; scene.add(board);
  let last = '';
  function draw(t) {const txt = t.toFixed(2); if (txt === last) return; last = txt;
    g.clearRect(0, 0, cv.width, cv.height); g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    g.fillStyle = C.ink; g.font = '800 230px "Inter Tight"'; g.fillText(name, 512, 250);
    g.font = '800 170px "Inter Tight"'; g.fillText('t = ' + txt.replace('.', ','), 512, 450);
    g.fillStyle = C.sub; g.font = '500 54px Poppins'; g.fillText('Platzhalter · Variante ' + variant, 512, 560);
    tex.needsUpdate = true;}
  return {stub: true, name, scene, cam,
    render(t) {
      const a = 0.35 + 0.012 * t;   // langsame Fahrt um die Mitte, damit Bewegung über einen Schnitt hinweg erkennbar ist
      cam.position.set(Math.sin(a) * 9.5, 3.4, Math.cos(a) * 9.5); cam.lookAt(0, 1.25, 0); cam.updateMatrixWorld();
      boxes.forEach((b, i) => {b.rotation.y = 0.4 * t + i;});
      board.position.set(0, 1.75, 0); board.quaternion.copy(cam.quaternion); draw(t);
      renderer.setRenderTarget(null); renderer.render(scene, cam);
    }};
}
