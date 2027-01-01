// Thumbnail-Motiv: drei freigestellte Masten, die deutsche Flagge ist eingeholt, Frankreich und Großbritannien wehen oben. node nato_fahnen/thumb.mjs [t] [n]  →  thumbs/motive_modell/nato_fahnen.png, danach DIR=motive_modell node thumbs/render_galerie_alle.mjs nato_fahnen
import {launch} from '../kit/gpu.mjs'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const [, , t = '2.45', n = '36', K = '1.5'] = process.argv, out = 'thumbs/motive_modell/nato_fahnen.png', B = 1400, b = await launch(), p = await b.newPage({viewport: {width: B, height: 1920}, deviceScaleFactor: +K}); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => {if (m.text().startsWith('INFO') || m.type() === 'error') console.log(m.text().slice(0, 600));});
await p.route('**/nato_fahnen/src/video.js*', async w => {const a = await w.fetch(), s = await a.text(); await w.fulfill({response: a, body: s.replace('* .16 * uk', '* .0 * uk').replace('texture2D(b, vUv).rgb * .34', 'texture2D(b, vUv).rgb * .0').replace('.22 * smoothstep(.25, .85', '.0 * smoothstep(.25, .85')});}); // kein Sonnenschein und kein dunkler Rand über dem leeren Hintergrund
await p.route('**/nato_fahnen/src/kern.js*', async w => {const a = await w.fetch(), s = await a.text(); await w.fulfill({response: a, body: s.replace('W = Math.round(1080 * KL)', `W = Math.round(${B} * KL)`)});}); // breiteres Bild, damit keine Flagge am Rand abgeschnitten wird
await p.goto(`http://localhost:8780/nato_fahnen/video.html?k=${K}&n=4&t=${t}`); await p.waitForFunction('window.ready===true', null, {timeout: 300000});
await p.evaluate(async () => {for (const e of document.body.children) if (e.tagName !== 'CANVAS') e.style.display = 'none';
  const k = await import('/nato_fahnen/src/kern.js'), pl = await import('/nato_fahnen/src/platz.js'), f = await import('/nato_fahnen/src/fahnen.js'), br = await import('/nato_fahnen/src/brief.js'), {scene, THREE} = k, bleibt = new Set(['Deutschland', 'Frankreich', 'Großbritannien']), NP = pl.PO.length, weg = [];
  const null_ = new THREE.Matrix4().makeScale(0, 0, 0); br.brief.removeFromParent(); pl.flach.removeFromParent(); pl.EU.g.removeFromParent();
  scene.traverse(o => {if (o.isLight || o === scene || o.isGroup) return; if (o.isInstancedMesh && o.instanceMatrix.count === NP) {pl.PO.forEach((q, i) => {if (!bleibt.has(q.name)) o.setMatrixAt(i, null_);}); o.instanceMatrix.needsUpdate = true; return;} const fl = f.fahnen.find(q => q.m === o); if (fl && bleibt.has(fl.name ?? pl.PO[f.fahnen.indexOf(fl)].name)) return; if (o.isMesh && !(o.parent && o.parent.isLight)) weg.push(o);}); weg.forEach(o => o.removeFromParent()); k.cv.style.cssText = `position:fixed;left:0;top:0;width:${innerWidth}px;height:1920px`; window.thumbScene = scene; window.THREE_ = THREE; console.log('INFO weg ' + weg.length + ', noch da ' + scene.children.map(o => o.type + (o.count || '')).join(' '));});
const bilder = []; for (const [i, v] of [0, .55].entries()) {await p.evaluate(([v, t, n]) => {window.thumbScene.background = new window.THREE_.Color().setRGB(v, v, v); window.setT(+t, +n);}, [v, t, n]); const q = `${out}.${i}.png`; await p.screenshot({path: q}); bilder.push(q);} await b.close();
const py = process.platform === 'win32' ? process.env.LOCALAPPDATA + '/Programs/Python/Python313/python.exe' : 'python3'; spawnSync(py, ['-X', 'utf8', '-c', `
import sys, numpy as np
from PIL import Image
a, b = [np.asarray(Image.open(p).convert('RGB')).astype(float) for p in sys.argv[1:3]]
grund = np.median((b - a).reshape(-1, 3), axis=0); print('Grund', grund); assert grund.min() > 40, 'Hintergrund nicht erkannt'
al = np.clip(1 - ((b - a) / grund).mean(2), 0, 1); al[al < .03] = 0; al[al > .985] = 1
mit = lambda x: 255 * np.clip(x / 255, 0, 1) ** 1.12
c = np.where(al[..., None] > 0, a / np.maximum(al[..., None], .05), 0)
q = Image.fromarray(np.dstack([mit(np.clip(c, 0, 255)), al * 255]).astype('uint8'), 'RGBA'); k = q.getbbox(); print('Ausschnitt', k); q.crop(k).save(sys.argv[3])
`, ...bilder, out], {stdio: 'inherit'}); if (!process.env.LASS) bilder.forEach(q => fs.rmSync(q));
