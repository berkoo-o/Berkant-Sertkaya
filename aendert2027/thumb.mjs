// Thumbnail-Motiv: die Jeanstasche mit der roten 2027-Kachel, freigestellt. node aendert2027/thumb.mjs [t] [ausgabe]  →  thumbs/motive_modell/aendert2027.png, danach DIR=motive_modell node thumbs/render_galerie_alle.mjs aendert2027
import {launch} from '../kit/gpu.mjs'; import {spawnSync} from 'node:child_process'; import fs from 'node:fs';
const t = +(process.argv[2] || 2.795), out = process.argv[3] || 'thumbs/motive_modell/aendert2027.png', b = await launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}});
await p.goto('http://localhost:8780/aendert2027/video.html?n=1'); await p.waitForFunction('window.ready===true'); const u = await p.evaluate(t => window.frei(t, 1.36), t); await b.close(); fs.writeFileSync(out + '.roh.png', Buffer.from(u.split(',')[1], 'base64'));
spawnSync('python3', ['-c', `from PIL import Image
import sys
i=Image.open(sys.argv[1]).convert('RGBA'); b=i.getchannel('A').getbbox(); i=i.crop(b); o=Image.new('RGBA',(i.width+60,i.height+4),(0,0,0,0)); o.paste(i,(30,0)); o.save(sys.argv[2])`, out + '.roh.png', out], {stdio: 'inherit'}); fs.rmSync(out + '.roh.png');
