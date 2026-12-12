// Higgsfield-Bild mit unseren Texten darüber (Autobahn, 12.12.2026): stiltest.html?s=hf&img=<datei im Ordner autobahn>
// Das Bild wird wie object-fit: cover auf 1080 × 1920 gezeichnet, darüber Titel, Untertitel und Quelle wie bei s10.js (helle Fassung, Verlauf Himmelblau → Sand).
import {overlay, fontsReady} from './common.js';
await fontsReady();
const Q = new URLSearchParams(location.search);
const img = new Image(); img.src = Q.get('img'); await img.decode();
const c = document.getElementById('gl'), g = c.getContext('2d'), s = Math.max(1080 / img.width, 1920 / img.height);
g.imageSmoothingQuality = 'high'; g.drawImage(img, (1080 - img.width * s) / 2, (1920 - img.height * s) / 2, img.width * s, img.height * s);
await overlay('light', '230,230,226');
const top = Q.get('top') || '188,211,230', bot = Q.get('bot') || '236,216,194';
document.getElementById('shade').style.background = `linear-gradient(to bottom,rgba(${top},.94) 0,rgba(${top},.78) 330px,rgba(${top},.28) 470px,transparent 590px),linear-gradient(to top,rgba(${bot},.96) 0,rgba(${bot},.82) 330px,rgba(${bot},.38) 470px,transparent 590px)`;
window.ready = true;
