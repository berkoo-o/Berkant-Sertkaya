// Das rote Auto von außen (ohne linkes Vorderrad, das baut s_rad.js). Rollt über rollen.js.
import * as THREE from 'three'; import {auto} from './auto.js'; import {rollgrad} from './rollen.js';
export function bauen() {const A = auto({ohneRad: [0]}), g = new THREE.Group(); g.add(A.g); A.licht(.55); return {g, A, amAuto: true, stelle(t) {const w = rollgrad(t) * Math.PI / 180; A.raeder.forEach(r => {r.rotation.x = -w;});}};}
