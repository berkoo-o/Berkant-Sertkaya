// Textebene als durchsichtige PNG-Bilder: node superwahljahr/ov.mjs <ordner> <bilder> [fps] [erstes]
import { textebene } from '../kit/textebene.mjs'; const [dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene('superwahljahr/ov.html', ['tx', 'rl', 'sl', 'sub', 'src', 'cta', 'shade'], dir, n, fps, f0);
