// Textebene als durchsichtige PNG-Bilder: node krieg/ov.mjs <ordner> <bilder> [fps] [erstes]
import { textebene } from '../kit/textebene.mjs'; const [dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene('krieg/ov.html', ['tx', 'sub', 'src', 'cta', 'shade', 'lift'], dir, n, fps, f0);
