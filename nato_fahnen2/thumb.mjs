// Thumbnail-Motiv: Der deutsche Jet bricht aus der Viererformation aus, freigestellt ohne Himmel und Wolken.
// node nato_fahnen2/thumb.mjs [t] [n] [k]  →  thumbs/motive_modell/nato_fahnen2.png, danach DIR=motive_modell node thumbs/render_galerie_alle.mjs nato_fahnen2
import {launch} from '../kit/gpu.mjs'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const [, , t = '2.62', n = '48', K = '1.5'] = process.argv, out = 'thumbs/motive_modell/nato_fahnen2.png', B = 1500, b = await launch();
const p = await b.newPage({viewport: {width: B, height: 1920}, deviceScaleFactor: +K});
p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.type() === 'error' && !/404/.test(m.text())) console.log(m.text().slice(0, 600));});
const tausch = (datei, ...paare) => p.route(`**/nato_fahnen2/src/${datei}*`, async w => {const a = await w.fetch(); let s = await a.text(); for (const [x, y] of paare) {if (!s.includes(x)) console.log('FEHLT in ' + datei + ': ' + x); s = s.replace(x, y);} await w.fulfill({response: a, body: s});});
await tausch('kern.js', ['W = Math.round(1080 * KL)', `W = Math.round(${B} * KL)`]); // breiteres Bild, damit kein Jet am Rand abgeschnitten wird
await tausch('video.js', ['.10 * uk', '.0 * uk'], ['texture2D(b, vUv).rgb * .36', 'texture2D(b, vUv).rgb * .0'], ['.30 * smoothstep(.25, .85', '.0 * smoothstep(.25, .85'], // kein Sonnenschein und kein dunkler Rand über dem leeren Hintergrund
  ['maleWolken(r, cam, tief, i, K.nebel)', 'false'], ['scene.fog.density = Km.nebel', 'scene.fog.density = 0'], ['scene.fog.density = K.nebel', 'scene.fog.density = 0']);
await p.goto(`http://localhost:8780/nato_fahnen2/video.html?k=${K}&n=2&t=${t}&nur=a`); await p.waitForFunction('window.ready===true', null, {timeout: 300000});
await p.evaluate(async () => {for (const e of document.body.children) if (e.tagName !== 'CANVAS') e.style.display = 'none';
  const k = await import('/nato_fahnen2/src/kern.js'), h = await import('/nato_fahnen2/src/hook.js'), jets = new Set(h.JETS.map(j => j.g)); k.cv.style.cssText = `position:fixed;left:0;top:0;width:${innerWidth}px;height:1920px`;
  window.THREE_ = k.THREE; const weg = []; for (const o of [...k.scene.children]) {if (o.isLight || jets.has(o) || o.isObject3D && o.children.some?.(c => c.isLight) || o.type === 'Object3D' && !o.children.length) continue; weg.push(o);} weg.forEach(o => {o.removeFromParent(); }); window.szene_ = k.scene;});
const bilder = []; for (const [i, v] of [0, .55].entries()) {await p.evaluate(([v, t, n]) => {window.szene_.background = new window.THREE_.Color().setRGB(v, v, v); window.setT(+t, +n);}, [v, t, n]); const q = `${out}.${i}.png`; await p.screenshot({path: q}); bilder.push(q);} await b.close();
const py = process.platform === 'win32' ? process.env.LOCALAPPDATA + '/Programs/Python/Python313/python.exe' : 'python3'; spawnSync(py, ['-X', 'utf8', '-c', `
import sys, numpy as np
from PIL import Image
a, b = [np.asarray(Image.open(p).convert('RGB')).astype(float) for p in sys.argv[1:3]]
grund = np.median((b - a).reshape(-1, 3), axis=0); print('Grund', grund); assert grund.min() > 40, 'Hintergrund nicht erkannt'
al = np.clip(1 - ((b - a) / grund).mean(2), 0, 1); al[al < .03] = 0; al[al > .97] = 1
c = np.where(al[..., None] > 0, a / np.maximum(al[..., None], .05), 0)
q = Image.fromarray(np.dstack([np.clip(c, 0, 255), al * 255]).astype('uint8'), 'RGBA'); k = q.getbbox(); print('Ausschnitt', k); q.crop(k).save(sys.argv[3])
`, ...bilder, out], {stdio: 'inherit'}); if (!process.env.LASS) bilder.forEach(q => fs.rmSync(q));
