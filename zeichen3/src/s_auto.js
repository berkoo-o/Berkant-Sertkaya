// Das rote Auto vor uns (Modell wagen_modell.js, Weg AUTO in strecke.js). Gehört zu Wald und Baustelle, steht im Weltmaß.
import * as THREE from 'three'; import {wagenModell} from './wagen_modell.js'; import {AUTO} from './strecke.js'; import {cl} from './zeit.js';
export async function bauen(D) {const A = await wagenModell(), g = new THREE.Group(), K = new THREE.Group(); K.add(A.g); g.add(K);
  function stelle(t) {if (t < AUTO.von || t > AUTO.bis) return false; const y = AUTO.y(t), w = -y / A.R, a = AUTO.a(t); g.position.set(AUTO.x(t), y, 0); g.rotation.z = -AUTO.gier(t); A.raeder.forEach(r => {r.rotation.x = w;}); A.lenk(cl(-AUTO.gier(t) * 2.2, -.4, .4)); A.licht(.8); A.bremse(AUTO.bremse(t)); A.blinker(AUTO.blinkt(t) ? 1 : 0, -1);
    K.rotation.x = cl(-a * .0032, -.03, .03); return true;}
  return {g, stelle, frei: true, A};}
