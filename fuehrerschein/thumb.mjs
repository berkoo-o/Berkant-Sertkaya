// Thumbnail-Motiv: der geschwärzte Führerschein mit der großen 5, freigestellt. node fuehrerschein/thumb.mjs [t]  →  thumbs/motive_modell/fuehrerschein.png, danach DIR=motive_modell node thumbs/render_galerie_alle.mjs fuehrerschein
// Freistellen: dasselbe Bild vor schwarzem und vor weißem Grund, der Unterschied ist die Durchsichtigkeit. Der weiche Schatten nach außen fällt dabei weg, den setzt die Galerie selbst.
import {launch} from '../kit/gpu.mjs'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const t = +(process.argv[2] || 1.5), out = 'thumbs/motive_modell/fuehrerschein.png', S = path.join(os.tmpdir(), 'function_gpu_sperre'), warte = ms => new Promise(r => setTimeout(r, ms));
for (;;) {try {fs.mkdirSync(S); break;} catch {try {if (Date.now() - fs.statSync(S).mtimeMs > 420000) fs.rmdirSync(S);} catch {} await warte(1000);}}
const b = await launch(), F = ['0.', '1.'].map((_, i) => path.join(os.tmpdir(), `fs_thumb_${i}.png`)); try {
  for (const [i, w] of ['0.', '1.'].entries()) {
    const p = await b.newPage({viewport: {width: 1080, height: 1920}, deviceScaleFactor: 1});
    await p.route('**/fuehrerschein/src/shader.js*', async r => {const a = await r.fetch(), s = await a.text(), alt = 'c *= 1. + .020 * korn; o = vec4(c, 1.); }`'; if (!s.includes(alt)) throw new Error('Grund im Shader nicht gefunden'); await r.fulfill({response: a, body: s.replace(alt, `c *= 1. + .020 * korn; o = vec4(vec3(${w}), 1.); }\``)});});
    await p.goto(`http://localhost:8780/fuehrerschein/video.html?n=24&ohne&nur=1&t=${t}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000}); await p.evaluate(t => window.setT(t), t); await p.screenshot({path: F[i]}); await p.close();
  }
} finally {await b.close(); try {fs.rmdirSync(S);} catch {}}
const py = `
import sys, numpy as np
from PIL import Image
a, b = [np.asarray(Image.open(f).convert('RGB')).astype(float) / 255 for f in sys.argv[1:3]]
al = 1 - np.clip((b - a).mean(2) / max(.01, (b - a).mean(2).max()), 0, 1); k = np.clip((al - .72) / .24, 0, 1); k = k * k * (3 - 2 * k)
rgb = np.where(k[..., None] > .01, np.clip(a / np.maximum(al, .3)[..., None], 0, 1), 0); im = Image.fromarray((np.dstack([rgb, k]) * 255 + .5).astype('uint8'), 'RGBA'); box = Image.fromarray((k > .5).astype('uint8') * 255).getbbox(); im = im.crop((box[0] - 6, box[1] - 6, box[2] + 6, box[3] + 6)); im.save(sys.argv[3]); print(im.size, box)`;
spawnSync(path.join(process.env.LOCALAPPDATA, 'Programs/Python/Python313/python.exe'), ['-X', 'utf8', '-c', py, ...F, out], {stdio: 'inherit'}); F.forEach(f => fs.rmSync(f, {force: true}));
