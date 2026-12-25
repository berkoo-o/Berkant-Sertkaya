import {createRequire} from 'node:module'; import fs from 'node:fs';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright'); const J=JSON.parse(fs.readFileSync(process.argv[2])); const b=await chromium.launch();
for(const [s,o,w] of J){ const p=await b.newPage({viewport:{width:w,height:w}}); await p.setContent(`<style>*{margin:0}svg{display:block;width:${w}px;height:${w}px}</style>`+fs.readFileSync(s,'utf8')); await p.screenshot({path:o,omitBackground:true}); await p.close(); } await b.close();
