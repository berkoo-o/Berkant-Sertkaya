// Higgsfield-Bild mit unseren Texten darüber (Wunsch vom 11.12.2026): stiltest.html?s=hf&img=<datei im Ordner israel>&t=dark|light
// Das Bild wird wie object-fit: cover auf 1080 × 1920 gezeichnet, darüber dieselbe kräftige Typografie wie bei s1n.js mit k=1|2.
import {overlay, fontsReady} from './common.js';
await fontsReady();
const Q = new URLSearchParams(location.search), dark = (Q.get('t') || 'dark') === 'dark';
const img = new Image(); img.src = Q.get('img'); await img.decode();
const c = document.getElementById('gl'), g = c.getContext('2d'), s = Math.max(1080 / img.width, 1920 / img.height);
g.drawImage(img, (1080 - img.width * s) / 2, (1920 - img.height * s) / 2, img.width * s, img.height * s);
const BOLD = Q.get('typo') === 'bold'; // Schrift wie früher, kräftige Fassung nur mit typo=bold
await overlay((dark ? 'dark' : 'light') + (BOLD ? ' bold' : ''), dark ? '9,12,22' : '241,237,230', {kick: BOLD ? 'ISRAEL · KNESSET' : '', small: 'Sitze hat die Koalition von Gadi Eisenkot',
  sub: 'Israel hat einen neuen Ministerpräsidenten, und er hat nicht einmal eine eigene Mehrheit'});
window.ready = true;
