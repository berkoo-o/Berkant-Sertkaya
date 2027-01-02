// Textebene als durchsichtige PNG-Bilder: node rueckblick2026/ov.mjs <ordner> <bilder> [fps] [erstes]
import { textebene } from '../kit/textebene.mjs'; const [dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene('rueckblick2026/ov.html', ['tx', 'sub', 'src', 'cta', 'shade'], dir, n, fps, f0);
