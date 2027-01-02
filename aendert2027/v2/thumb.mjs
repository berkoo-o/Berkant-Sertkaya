// Thumbnail-Motiv der Fassung 2: node aendert2027/v2/thumb.mjs → thumbs/motive_modell/aendert2027.png, danach DIR=motive_modell node thumbs/render_galerie_alle.mjs aendert2027 (Server Port 8780)
import {chromium} from 'playwright'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const hier = path.dirname(new URL(import.meta.url).pathname), tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'motiv-')), js = path.join(tmp, 'm.js'), aus = path.join(hier, '../../thumbs/motive_modell/aendert2027.png');
const r = spawnSync(path.join(hier, 'node_modules/.bin/esbuild'), [path.join(hier, 'src/film.js'), '--bundle', '--format=esm', '--target=esnext', `--outfile=${js}`, '--loader:.woff2=dataurl', '--loader:.ttf=dataurl', '--log-level=error'], {stdio: 'inherit'}); if (r.status) process.exit(1);
const b = await chromium.launch({args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']}), p = await b.newPage(); p.on('pageerror', e => console.log('FEHLER', e.message));
await p.goto('http://localhost:8780/schrift/schrift.css'); await p.setContent('<link rel="stylesheet" href="http://localhost:8780/schrift/schrift.css"><canvas id="c" width="1080" height="1920"></canvas><div id="ov"><div id="tx"></div><div id="subw"><span id="sub"></span></div><div id="src"></div><div id="cta"></div></div>');
await p.evaluate(async () => {await Promise.all([600, 700, 800].map(w => document.fonts.load(`${w} 40px "Inter Tight"`)));}); const u = await p.evaluate(async code => (await import(URL.createObjectURL(new Blob([code], {type: 'text/javascript'})))).motiv(2), fs.readFileSync(js, 'utf8')); await b.close();
fs.writeFileSync(path.join(tmp, 'roh.png'), Buffer.from(u.split(',')[1], 'base64'));
spawnSync('python3', ['-c', `from PIL import Image
import sys
i=Image.open(sys.argv[1]).convert('RGBA'); i=i.crop(i.getchannel('A').getbbox()); i=i.resize((904,round(i.height*904/i.width)),Image.LANCZOS); o=Image.new('RGBA',(1024,i.height+4),(0,0,0,0)); o.paste(i,(60,0)); o.save(sys.argv[2]); print(o.size)`, path.join(tmp, 'roh.png'), aus], {stdio: 'inherit'}); fs.rmSync(tmp, {recursive: true});
