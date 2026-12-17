// Galerie-Thumbnails für alle Videos: node thumbs/render_galerie_alle.mjs [name…]  → thumbs/final/Thumbnail_<name>.png (1080 × 1920)   (Server Port 8780)
import {chromium} from 'playwright';
import fs from 'node:fs';
const ALL = ['gesetze', 'vermoegen', 'bankrun1', 'bankrun2', 'geldautomat', 'strom', 'rundfunk', 'merz', 'jahr2027', 'paket', 'tuev', 'umwelt', 'autobahn', 'benzin', 'kennzeichen', 'wasserscheide', 'genz', 'blackfriday', 'brutto', 'weihnachtsgeld', 'gluehwein', 'gutschein'];
const names = process.argv.slice(2).length ? process.argv.slice(2) : ALL;
// DIR=motive_modell: Motiv aus thumbs/<DIR>/ statt motive_knete; OUTDIR: Zielordner (Standard thumbs/final)
// FW=800: Thema und Titel in Inter Tight ExtraBold (galerie.html?w=800)
const DIR = process.env.DIR || '', OUTDIR = process.env.OUTDIR || 'thumbs/final', FW = process.env.FW || '';
fs.mkdirSync(OUTDIR, {recursive: true});
const b = await chromium.launch(); const p = await b.newPage({viewport: {width: 1080, height: 1920}}); p.on('pageerror', e => console.log('ERR', e.message));
for (const n of names) {await p.goto(`http://localhost:8780/thumbs/galerie.html?v=${n}${DIR ? '&dir=' + DIR : ''}${FW ? '&w=' + FW : ''}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000});
  await p.screenshot({path: `${OUTDIR}/Thumbnail_${n}.png`}); console.log('ok', n);}
await b.close();
