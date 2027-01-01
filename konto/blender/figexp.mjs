// node figexp.mjs <ausgabe.json>: einheitliche, gesichtslose Figuren (abschiebung/src/human.js) als Netze für Blender; Lagen: steht, schaut hoch
import {createRequire} from 'module'; const require=createRequire('/home/user/Berkant-Sertkaya/'); const {chromium}=require('playwright'); import fs from 'fs';
const b=await chromium.launch(); const p=await b.newPage(); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8780/abschiebung/figtest.html'); await p.waitForTimeout(1500);
const r=await p.evaluate(async()=>{const {makeHuman,bake}=await import('/abschiebung/src/human.js');
 const mk=(o,poses)=>{const h=makeHuman({lod:2,...o}); const out={pos:[]}; for(const [n,ph] of poses){h.pose(n,ph); const g=bake(h); if(!out.idx){out.idx=[...g.index.array]; out.col=[...g.attributes.color.array].map(x=>+x.toFixed(4));} out.pos.push([...g.attributes.position.array].map(x=>+x.toFixed(5)));} return out;};
 const P=[['stand',0],['look',0]];
 return {partner:mk({seed:3,hairStyle:'long',garment:'coat',coat:true,top:'#c7a27a',pants:'#2a2f3a',hair:'#4b3020',fem:true},P), sohn:mk({seed:8,hairStyle:'short',garment:'jacket',top:'#8c4a3c',pants:'#2f3238',hair:'#2a1d15'},P), tochter:mk({seed:5,hairStyle:'bun',garment:'blazer',top:'#d8cbb4',pants:'#3b3631',hair:'#7a5232',fem:true},P)};});
for(const k in r) console.log(k,r[k].pos.length,r[k].pos[0].length/3,r[k].idx.length/3); fs.writeFileSync(process.argv[2],JSON.stringify(r)); await b.close();
