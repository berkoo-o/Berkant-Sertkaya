// Stil 1 neu (Wunsch vom 11.12.2026: „Architekturmodell mit anderen Farben, detailreicher“): stiltest.html?s=1n&p=1|2|3&c=1|2
// p = Farbwelt: 1 Sand & Navy, 2 Weiß & Salbei (klassisches weißes Architekturmodell), 3 Jerusalem-Stein & Olive (Terrakotta-Sockel).
// c = Kamera: 1 Gesamtbild wie im Hook, 2 näher am Plenarsaal (zeigt die Details).
// Gleicher Grundriss wie s1.js (Saal, 120 Sitze, rote 61-Linie), aber: Fassade mit Glas und Sprossen, Pfeiler mit Sockel und Kapitell,
// Kiesdach mit Lüftungsgeräten und Oberlichtern, Saal mit Pulten, Gängen, Präsidium, Besuchertribünen, Büros und Lobby,
// draußen Vorplatz mit Wasserbecken, Rosengarten, Oliven, Zypressen und Pinien, Straße mit Autos und Bus, Parkplatz, Laternen, Bänke.
// Seit 11.12.2026 steckt das Modell in knesset.js; diese Datei stellt nur noch Kamera und Texte für die Stiltests ein.
import {THREE, fitCam, overlay, boxPts} from './common.js';
import {buildKnesset} from './knesset.js';
const Q = new URLSearchParams(location.search), PN = Q.get('p') || '1', CAM = Q.get('c') || '1', K = Q.get('k') || '0', SKY = Q.get('sky') || '0';
const {renderer, scene, cam, PAL, SKYDEF, skyCv, drawSky, moveCars, BX, BZ0, BZ1} = await buildKnesset({p: PN, k: K, sky: SKY});

// ---------- Kamera und Bild ----------
const ease = x => x < 0 ? 0 : x > 1 ? 1 : x * x * (3 - 2 * x);
function camAt(t) {if (CAM === '2') return fitCam(cam, [...boxPts(-1.2, 1.2, 0, 0.3, -1.2, 0.45)], -16, 50, {x0: 40, x1: 1040, y0: 560, y1: 1380});
  if (SKY !== '0') {const e = ease(t / 5); return fitCam(cam, [...boxPts(-BX, BX, 0, 0.74, BZ0, BZ1 + 0.1)], -22 + 8 * e, 53, {x0: 90 - 90 * e, x1: 990 + 90 * e, y0: 660 - 100 * e, y1: 1390 + 50 * e});}
  if (K !== '0') return fitCam(cam, [...boxPts(-BX, BX, 0, 0.74, BZ0, BZ1 + 0.1)], -14, 53, {x0: 0, x1: 1080, y0: 560, y1: 1440});
  fitCam(cam, [...boxPts(-BX - 0.1, BX + 0.1, 0, 0.72, BZ0 - 0.1, BZ1 + 0.3)], -12, 56, {x0: 30, x1: 1050, y0: 560, y1: 1360});}
window.TOTAL = SKY !== '0' ? 150 : 1;
window.renderFrame = f => {const t = f / 30; if (skyCv) drawSky(t); camAt(t); if (SKY !== '0') moveCars(t); renderer.render(scene, cam);};
if (K === '0') await overlay('light', PAL.ov);
else {if (SKY === '0') document.getElementById('vig').style.display = 'block';
  // Schrift wie früher (Wunsch vom 11.12.2026: „Schriftgrößen und Platzierungen von früher“); die kräftige Fassung mit Etikett nur noch mit typo=bold
  const BOLD = Q.get('typo') === 'bold';
  await overlay((K === '1' ? 'light' : 'dark') + (BOLD ? ' bold' : ''), PAL.ov, {kick: BOLD ? 'ISRAEL · KNESSET' : '', small: 'Sitze hat die Koalition von Gadi Eisenkot', sub: 'Israel hat einen neuen Ministerpräsidenten, und er hat nicht einmal eine eigene Mehrheit'});}
// Mit Himmel: oben nur ein leichter Verlauf in der Himmelsfarbe, unten dunkel für den Untertitel
if (SKYDEF) document.getElementById('shade').style.background = `linear-gradient(to bottom,rgba(${SKYDEF.top},.5) 0,rgba(${SKYDEF.top},0) 560px),linear-gradient(to top,rgba(8,12,24,.92) 0,rgba(8,12,24,.74) 330px,rgba(8,12,24,.32) 470px,rgba(8,12,24,0) 620px)`;
// ov=0: ohne Texte und Verläufe (sauberes Bild als Vorlage für Higgsfield)
if (Q.get('ov') === '0') for (const id of ['ov', 'shade', 'vig']) document.getElementById(id).style.display = 'none';
window.renderFrame(Q.has('t') ? +Q.get('t') * 30 : 150); window.ready = true;
