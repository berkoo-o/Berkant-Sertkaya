// Browser für Standbilder, Vorschauen und Prüfungen starten: auf dem Windows-PC mit der Grafikkarte (GTX 1060),
// in der Cloud (Linux) wie bisher mit SwiftShader. Mit SOFT=1 rechnet auch der PC ohne Grafikkarte.
// Auf einem gemieteten Linux-Rechner mit NVIDIA-Karte: GPU_LINUX=1 probiert mehrere Startweisen und nimmt die erste, die nachweislich auf der Karte
// zeichnet (Name der Karte und Testbild); klappt keine, bricht launch() ab, statt still auf den Prozessor auszuweichen. GPU_LINUX_ART=vulkan legt sie fest.
// GPU_WIE_MIETE=1 zeichnet auf dem Windows-PC über Vulkan wie der gemietete Rechner: So fällt schon vor dem Mieten auf, was dort anders aussieht.
//   import {launch} from './gpu.mjs';  const b = await launch();
//   node kit/gpu.mjs   → zeigt, welche Grafik rendert
import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
export const GPU = process.platform === 'win32' && !process.env.SOFT;
export const LINUX = process.platform === 'linux' && process.env.GPU_LINUX === '1' && !process.env.SOFT;
export const args = GPU
  ? ['--ignore-gpu-blocklist', '--enable-gpu', ...(process.env.GPU_WIE_MIETE === '1' ? ['--use-angle=vulkan', '--disable-vulkan-surface', '--disable-accelerated-2d-canvas'] : ['--use-angle=d3d11']), '--force_high_performance_gpu', '--enable-unsafe-swiftshader']
  : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];

// ---------- gemieteter Rechner (GPU_LINUX=1) ----------
const IMMER = ['--headless=new', '--no-sandbox', '--disable-gpu-sandbox', '--ignore-gpu-blocklist', '--enable-gpu', '--disable-gpu-watchdog', '--disable-accelerated-2d-canvas'];   // ohne Wächter, sonst beendet Chromium die Grafik bei langen Bildern. 2D-Zeichenflächen im Arbeitsspeicher: auf der Karte standen in einem von sechs Browsern pinke Blöcke hinter der Schrift (nicht gelöschter Speicher, 25.12.2026)
const PW = 'CDPScreenshotNewSurface';   // setzt Playwright selbst; ein zweites --enable-features ersetzt das erste, deshalb hier wieder dabei
export const ARTEN = {   // --use-angle=vulkan ohne X-Server empfiehlt Chromium selbst (docs/gpu/using-gpu-hardware-in-headless-chrome.md)
  vulkan: ['--use-angle=vulkan', `--enable-features=${PW},Vulkan,VulkanFromANGLE,DefaultANGLEVulkan`, '--disable-vulkan-surface'],
  'vulkan-webgl': ['--use-angle=vulkan', '--disable-vulkan-surface'],   // nur WebGL über Vulkan, die Seite selbst über OpenGL
  'gl-egl': ['--use-gl=angle', '--use-angle=gl-egl'],
  egl: ['--use-gl=egl']};
let art = process.env.GPU_LINUX_ART || '';
const mitFrist = (p, ms, was) => {let t; return Promise.race([p, new Promise((_, no) => {t = setTimeout(() => no(new Error(`${was}: keine Antwort nach ${ms / 1000} s`)), ms);})]).finally(() => clearTimeout(t));};
export const name = p => p.evaluate(() => {const gl = document.createElement('canvas').getContext('webgl2'); if (!gl) return 'kein WebGL';
  const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER);});
export async function testbild(b) {   // kommt das, was WebGL zeichnet, auch im Bildschirmfoto an? (sonst wären alle Bilder schwarz)
  const p = await b.newPage({viewport: {width: 64, height: 64}});
  try {
    await p.setContent('<body style="margin:0;background:#000"><canvas id="c" width="64" height="64" style="display:block"></canvas>');
    const float = await p.evaluate(() => {const g = document.getElementById('c').getContext('webgl2'); if (!g) return null; g.clearColor(1, .5, 0, 1); g.clear(g.COLOR_BUFFER_BIT); g.finish(); return !!g.getExtension('EXT_color_buffer_float');});
    const foto = (await p.screenshot({type: 'png'})).toString('base64');
    const [r, g, bl] = await p.evaluate(async f => {const i = new Image(); i.src = 'data:image/png;base64,' + f; await i.decode(); const c = document.createElement('canvas').getContext('2d'); c.drawImage(i, 0, 0); return [...c.getImageData(32, 32, 1, 1).data];}, foto);
    return {ok: float === true && Math.abs(r - 255) < 4 && Math.abs(g - 128) < 4 && bl < 4, was: float === null ? 'kein WebGL2' : !float ? 'keine Gleitkomma-Bilder' : `Testbild ${r},${g},${bl} statt 255,128,0`};
  } finally { await p.close(); }
}
async function linux(opts) {
  if (art && !ARTEN[art]) throw new Error(`GPU_LINUX_ART=${art} gibt es nicht, möglich sind: ${Object.keys(ARTEN).join(', ')}`);
  const start = a => chromium.launch({channel: 'chromium', ...opts, args: [...IMMER, ...ARTEN[a], ...(opts.args || [])]}), log = [];
  for (const a of art ? [art] : Object.keys(ARTEN)) {
    let b;
    try {
      b = await start(a);
      await mitFrist((async () => {
        const p = await b.newPage(), n = await name(p); await p.close();
        if (!/nvidia/i.test(n) || /swiftshader|llvmpipe|software/i.test(n)) throw new Error('zeichnet mit ' + n);
        const t = await testbild(b); if (!t.ok) throw new Error(`${n}, aber ${t.was}`);
        launch.karte = n;
      })(), 90000, 'Test');
      art = a; launch.art = a; return b;   // gilt für alle weiteren Browser, geprüft wird jeder
    } catch (e) { log.push(`  ${a}: ${String(e.message).split('\n')[0].slice(0, 300)}`); await mitFrist(Promise.resolve(b?.close()), 20000, 'Schließen').catch(() => {}); }
  }
  throw new Error('Chromium benutzt die NVIDIA-Karte nicht. Probiert:\n' + log.join('\n'));
}

export async function launch(opts = {}) {
  if (LINUX) return linux(opts);
  if (GPU) { try { return await chromium.launch({channel: 'chromium', args, ...opts}); } catch {} }
  return chromium.launch({args, ...opts});
}
if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  try {
    const b = await launch(), p = await b.newPage();
    console.log(await name(p)); if (LINUX) console.log('Startweise: ' + launch.art);
    await b.close();
  } catch (e) { if (!LINUX) throw e; console.error(e.message); process.exit(1); }
}
