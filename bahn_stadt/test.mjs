// Reine Daten- und Geometrieprüfung, ohne Browser und Bildausgabe.
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {fileURLToPath} from 'node:url';
const file=name=>new URL(name,import.meta.url);
const json=name=>JSON.parse(readFileSync(file(name),'utf8'));
// Das Hauptprojekt ist CommonJS. Dieses kleine Bewegungsmodul ist reines ESM.
const motionCode=readFileSync(file('src/fahrt.js')).toString('base64');
const {motion,collisions}=await import('data:text/javascript;base64,'+motionCode);
const cfg=json('render.json'),job=cfg.jobs[0];
assert.deepEqual([cfg.width,cfg.height,cfg.fps],[1080,1920,60]);
const words=json('../bahn/voice/words.json').words.filter(w=>!/^\[|\]$/.test(w.text));
assert.equal(words[0].text,'Dieser');
assert.equal(words.at(-1).text,'Kommentare.');
assert.equal(Math.round((words.at(-1).end+.15+.45+3)*cfg.fps),job.frames);
for(const a of job.audio)assert(existsSync(file(a.file)),fileURLToPath(file(a.file)));
const audit=collisions(1/(2*cfg.fps));
assert(audit.ok,JSON.stringify(audit.min));
for(let f=0;f<job.frames;f++){
 const t=f/cfg.fps-.15, m=motion(t);
 assert(m.ice<-.68||t>50.72,'ICE passiert die Haltlinie bei Rot');
 assert(m.goods-7.4 > -28.318,'Güterzug berührt Prellbock');
 if(t>=50.34)assert(m.clear,'Haltlinie verschwindet zu früh');
 for(const car of m.train)assert(Number.isFinite(car.x+car.z+car.a));
}
console.log('Wortzeiten und Audiodateien geprüft. Abstandsprüfung bestanden.',audit);
