import {createRequire} from 'module'; const require=createRequire('/home/user/Berkant-Sertkaya/'); const {chromium}=require('playwright'); import fs from 'fs';
const b=await chromium.launch(); const p=await b.newPage(); p.on('console',m=>console.log(m.text().slice(0,200))); p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('http://localhost:8780/abschiebung/figtest.html'); await p.waitForTimeout(1500);
const r=await p.evaluate(async()=>{const {makeHuman,bake}=await import('/abschiebung/src/human.js'); const PI=Math.PI;
 const mk=(o,poses)=>{const h=makeHuman(o); const out={pos:[]}; for(const [n,ph] of poses){h.pose(n,ph); const g=bake(h); if(!out.idx){out.idx=[...g.index.array]; out.col=[...g.attributes.color.array].map(x=>+x.toFixed(4)); h.g.updateMatrixWorld(true);} out.pos.push([...g.attributes.position.array].map(x=>+x.toFixed(5)));} return out;};
 const walk=[...Array(17).keys()].map(i=>['walk',i/16*2*PI]);
 return {a:mk({seed:3,hairStyle:'long',garment:'coat',coat:true,top:'#b9a184',pants:'#2a2f3a',hair:'#4b3020',fem:true},[['stand',0],['look',0]]), b:mk({seed:8,hairStyle:'short',garment:'jacket',top:'#26384f',pants:'#3b3631',hair:'#2a1d15'},[['stand',0],['look',0]]), w:mk({seed:5,hairStyle:'bun',garment:'blazer',top:'#7a4f6a',pants:'#24364f',fem:true},walk)};});
for(const k in r) console.log(k,r[k].pos.length,r[k].pos[0].length/3,r[k].idx.length/3); fs.writeFileSync('/tmp/claude-0/s/292135342584/scratchpad/kz/fig.json',JSON.stringify(r)); await b.close();
