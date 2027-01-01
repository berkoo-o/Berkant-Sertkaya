// Rendert alle Fassungen der Marke nach emblem/marke/final/.   node emblem/marke/bau.mjs [schrift] [name …]   (Server auf Port 8780 muss laufen; gezeichnet wird ohne Grafikkarte)
import {chromium} from 'playwright'; import fs from 'node:fs';
const [sch = 'outfit', ...nur] = process.argv.slice(2), O = 'emblem/marke/final'; fs.mkdirSync(O, {recursive: true});
const L = {
  Profilbild: [1080, 1080, 'art=profil'], Profilbild_TikTok: [1080, 1080, 'art=profil_tiktok'],
  Logo_hell: [1800, 640, 'art=quer&grund=hell'], Logo_dunkel: [1800, 640, 'art=quer&grund=dunkel&farbe=dunkel'], Logo_rot: [1800, 640, 'art=quer&grund=rot&farbe=weiss'],
  Logo_transparent: [1800, 640, 'art=quer'], Logo_weiss_transparent: [1800, 640, 'art=quer&farbe=weiss'], Logo_hochkant_hell: [1200, 1200, 'art=hoch&grund=hell'],
  Banner: [2700, 900, 'art=banner'], Banner_YouTube: [2560, 1440, 'art=youtube'], Thumbnail_Muster: [1080, 1920, 'art=thumb'],
};
const br = await chromium.launch({args: ['--disable-gpu']});
for (const [n, [b, h, a]] of Object.entries(L)) {if (nur.length && !nur.includes(n)) continue; const p = await br.newPage({viewport: {width: b, height: h}}); p.on('pageerror', e => console.log('Fehler', n, e.message));
  await p.goto(`http://localhost:8780/emblem/marke/marke.html?${a}&b=${b}&h=${h}&schrift=${sch}`); await p.waitForFunction('window.ready===true', null, {timeout: 60000}); await p.screenshot({path: `${O}/${n}.png`, omitBackground: a.indexOf('grund') < 0 && /quer/.test(a)}); await p.close(); console.log(n);}
await br.close();
