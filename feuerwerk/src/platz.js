// Platz am Turm (Nummer 3): ruft die Stadt auf, dazu Erdgeschoss des Glasturms, alles auf dem Platz und der Verkehr. Boden und Schneewall liegen in buehne.js.
import * as THREE from 'three'; import {stadt} from './altstadt.js'; import {erdgeschoss} from './erdgeschoss.js'; import {moebel} from './moebel.js'; import {verkehr} from './verkehr.js';
export async function bauen(D) {const g = new THREE.Group(); for (const f of [stadt, erdgeschoss, moebel]) g.add(await f(D)); const vk = await verkehr(); g.add(vk.g); return {g, ereignisse: [], stelle(t) {vk.stelle(t);}};}
