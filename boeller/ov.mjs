// Textebene des ganzen Videos als durchsichtige PNG-Bilder: node boeller/ov.mjs <stil> <ordner> <bilder> [fps] [erstes]
import { textebene } from '../kit/textebene.mjs'; const [stil, dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene(`boeller/ov.html?s=${stil}`, ['tx', 'sub', 'src', 'cta', 'shade'], dir, n, fps, f0);
