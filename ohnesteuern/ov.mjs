// Textebene als durchsichtige PNG-Bilder: node ohnesteuern/ov.mjs V <ordner> <bilder> [fps] [erstes]      (geschrieben von ovbau.py)
import { textebene } from '../kit/textebene.mjs'; const [c, dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene(`ohnesteuern/ov.html?c=${c}`, ['tx', 'sub', 'src', 'cta', 'shade'], dir, n, fps, f0);
