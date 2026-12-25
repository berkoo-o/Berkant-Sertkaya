// Stiltest 1 zum Video „Deutschland ohne Zugewanderte“: Pop-up-Buch auf blauem Tisch. Die Doppelseite selbst ist das Modul zugewandert/src/s1_vorplatz.js und läuft genauso in zugewandert/video.html?nur=1.
// Adresse: ?n=96 Teilbilder · ?t=0.755 Videosekunde · ?ohne (ohne Text) · ?cam=x,y,z,az,ho,breite,abstand,blende
import * as THREE from 'three';
import {Belichter, Kamera, W, H} from '../zugewandert/src/szene.js';
import {Buch, NS} from '../zugewandert/src/buch.js';
import * as vorplatz from '../zugewandert/src/s1_vorplatz.js';
const Q = new URLSearchParams(location.search), T0 = +(Q.get('t') || .755), $ = i => document.getElementById(i); if (Q.has('ohne')) document.body.classList.add('ohne');
const CAM = (Q.get('cam') || '.1,-2.25,1.9,7,27.5,14.8,58,.17').split(',').map(Number);
await Promise.all(['800 60px "Inter Tight"', '600 60px "Inter Tight"', '500 40px Poppins', '600 40px Poppins'].map(f => document.fonts.load(f)));
const r = new THREE.WebGLRenderer({canvas: $('gl'), antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance'}); r.setPixelRatio(1); r.setSize(W, H, false);
const S = new THREE.Scene(), X = new Belichter(r, S, {n: +(Q.get('n') || 96), zeiten: 1}), K = new Kamera(); S.background = new THREE.Color('#93aec6');
X.sonnenrichtung.set(-.66, -.80, .74).normalize(); X.sonne.color.set('#ffe3bd'); X.sonne.intensity = 3.05; X.himmel.intensity = 1.30; X.himmel.color.set('#dfe9f6'); X.sonne.shadow.bias = -.00006; X.sonne.shadow.normalBias = .012; X.himmel.shadow.bias = -.0001; X.himmel.shadow.normalBias = .02; X.sonne.shadow.mapSize.set(4096, 4096); X.himmel.shadow.mapSize.set(2048, 2048); X.endM.uniforms.hell.value = 1.17; X.hemi.intensity = .72; X.hemi.groundColor.set('#efdcbb');
const buch = new Buch(S); for (let i = 0; i < NS; i++) buch.seite(i, i ? null : vorplatz); buch.fertig();
const stelle = t => {const c = CAM; K.stelle([[c[0], c[1], c[2]], c[3], c[4], c[5], c[6], c[7]]); buch.stelle(t, Math.atan2(K.cam.position.z, -K.cam.position.y));};
window.setT = t => X.bild(t, stelle, K); window.S = S; window.X = X; window.K = K; window.INFO = r.info; window.BUCH = buch;
window.setT(T0); {const g = r.getContext(), p = new Uint8Array(4); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p);}
window.ready = true;
