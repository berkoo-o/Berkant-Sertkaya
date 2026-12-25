// Große Anzeige: gebogene dunkle Tafel an Stahlseilen unter der Kuppel. Zahlen kommen aus ablauf.anzeige() (laufen genau mit den Sitzen).
// Eigene Inhalte einer Station: bauen(D) gibt tafel: [{von, bis, key(t), malen(g, W, H, t)}] zurück. Neu gemalt wird nur, wenn sich key ändert.
import * as THREE from 'three'; import {V, pol, ss, L, kiste, rohr, ring, wand, mat, stoff, setz, leinwand} from './bau.js'; import {SITZ} from './sitze.js'; import {anzeige, T as ZT, LICHT} from './ablauf.js'; import {wort} from './zeit.js';
export const TAFEL = {r: 13, a: .515, z0: 8.95, h: 3.75};
// Farben der Blöcke auf Leuchtflächen (heller als die Polster, untereinander ähnlich hell)
export const LEUCHT = {linke: '#b4588f', spd: '#d4494b', gruene: '#5da266', union: '#76828e', afd: '#3c9acb', ssw: '#5674b8'};
export const TON = {hell: '#ffffff', warm: '#e9d9bd', leise: '#8b949d'};
export function text(g, s, x, y, gr, {farbe = TON.hell, dicke = 800, art = '"Inter Tight"', mitte = 'center', eng = -.02} = {}) {g.font = `${dicke} ${gr}px ${art}`; g.letterSpacing = `${gr * eng}px`; g.textAlign = mitte; g.textBaseline = 'alphabetic'; g.fillStyle = farbe; g.fillText(s, x + (mitte === 'center' ? gr * eng / 2 : 0), y);}
export function anzeigeBauen(D) {
  const {w} = D, S = w.S, {r, a, z0, h} = TAFEL, b = 2 * a * r, px = 130, tex = leinwand(b, h, px), m = new THREE.MeshBasicMaterial({map: tex}), out = {tafeln: []}; setz(S, wand(r, -a, a, z0, z0 + h, 60), m, {wirft: false, faengt: false, uv: true});   // wirft keinen Schatten, damit alle Blöcke gleich hell sind
  {const R = [], q = a + .008; R.push(wand(r + .14, q, -q, z0 - .06, z0 + h + .06, 60)); for (const z of [z0 - .06, z0 + h + .02]) R.push(wand(r - .03, -q, q, z, z + .05, 60), ring(r - .03, r + .14, -q, q, z + .05, z + .05, 60), ring(r - .03, r + .14, -q, q, z, z, 60)); for (const s of [-1, 1]) R.push(kiste([.06, .17, h + .12], [0, 0, 0], .01).applyMatrix4(L(pol(r + .055, s * q, z0 + h / 2).toArray(), [0, 0, -s * q])));
    setz(S, R, mat({color: '#8d9399', roughness: .3, metalness: .85}), {wirft: false, seite: THREE.DoubleSide}); setz(S, [-.5, -.17, .17, .5].map(t => {const p = pol(r + .06, t * a / .6, z0 + h); return rohr([p.toArray(), pol(r + .55, t * a / .6, 14.6).toArray()], .022, 2, 6);}), stoff('chrom'), {wirft: false});}
  // Abschnitte der Zahlen aus ablauf.js; an den Grenzen blendet die Tafel kurz ab
  // solange die Tafel hinter dem Titel steht, bleibt sie dunkel (Kamera zieht vorbei)
  const DUNKEL = [[-9, 4.15], [13.2, 15.95], [16.75, 21.2], [34.5, 44.3], [58.9, 99]];
  const NAHT = [5.4, 10.2, 17.8, 20.3, 27.2, 47, ZT.auf - .2];
  const standard = (g, W, H, [label, wert, alt]) => {if (!label) return; if (Array.isArray(wert)) {['Grüne', 'Linke'].forEach((n, i) => {const x = W * (.27 + .46 * i); text(g, n, x, H * .245, H * .165, {farbe: TON.warm, dicke: 600, eng: .012}); text(g, String(wert[i]), x, H * .735, H * .50); text(g, `2025: ${alt[i]}`, x, H * .905, H * .115, {farbe: TON.leise, dicke: 600, eng: .01});}); return;}
    if (wert === null) {text(g, label, W / 2, H * .565, H * .20, {farbe: TON.warm, dicke: 600, eng: .008}); return;} text(g, label, W / 2, H * .245, H * .165, {farbe: TON.warm, dicke: 600, eng: .012}); text(g, String(wert), W / 2, H * .735, H * .50); if (alt) text(g, `2025: ${alt}`, W / 2, H * .905, H * .115, {farbe: TON.leise, dicke: 600, eng: .01});};
  let alt = null; out.grund = (g, W, H) => {const G = g.createLinearGradient(0, 0, 0, H); G.addColorStop(0, '#080b0f'); G.addColorStop(1, '#040608'); g.fillStyle = G; g.fillRect(0, 0, W, H);};
  out.stelle = t => {const e = out.tafeln.find(q => t >= q.von && t < q.bis); let key, malen, hell = 1; if (e) {key = 'e' + out.tafeln.indexOf(e) + e.key(t); malen = (g, W, H) => e.malen(g, W, H, t); hell = ss(e.von, e.von + .18, t) * (1 - ss(e.bis - .14, e.bis, t));}
    else {const z = anzeige(SITZ, t); key = JSON.stringify(z); malen = (g, W, H) => standard(g, W, H, z); for (const n of NAHT) hell *= Math.abs(t - n) < .2 ? ss(0, .18, Math.abs(t - n)) : 1;}
    if (key !== alt) {alt = key; tex.neu((g, W, H) => {out.grund(g, W, H); malen(g, W, H);});} for (const [a, b] of DUNKEL) hell *= 1 - ss(a, a + .3, t) * (1 - ss(b - .3, b, t)); m.color.setScalar(.10 + 1.06 * hell);}; return out;}
