// Browser für Standbilder, Vorschauen und Prüfungen starten: auf dem Windows-PC mit der Grafikkarte (GTX 1060),
// in der Cloud (Linux) wie bisher mit SwiftShader. Mit SOFT=1 rechnet auch der PC ohne Grafikkarte.
//   import {launch} from './gpu.mjs';  const b = await launch();
//   node kit/gpu.mjs   → zeigt, welche Grafik rendert
import {chromium} from 'playwright';
import {pathToFileURL} from 'node:url';
export const GPU = process.platform === 'win32' && !process.env.SOFT;
export const args = GPU
  ? ['--ignore-gpu-blocklist', '--enable-gpu', '--use-angle=d3d11', '--force_high_performance_gpu', '--enable-unsafe-swiftshader']
  : ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'];
export async function launch(opts = {}) {
  if (GPU) { try { return await chromium.launch({channel: 'chromium', args, ...opts}); } catch {} }
  return chromium.launch({args, ...opts});
}
if (import.meta.url === pathToFileURL(process.argv[1] || '').href) {
  const b = await launch(), p = await b.newPage();
  console.log(await p.evaluate(() => { const gl = document.createElement('canvas').getContext('webgl2'); if (!gl) return 'kein WebGL';
    const e = gl.getExtension('WEBGL_debug_renderer_info'); return e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER); }));
  await b.close();
}
