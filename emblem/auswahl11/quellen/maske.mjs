// node maske.mjs <svg> <png> … : schwarzes Zeichen auf durchsichtigem Grund, 1200 px
import {createRequire} from 'node:module'; import fs from 'node:fs';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright'); const a=process.argv.slice(2);
const b=await chromium.launch(), p=await b.newPage({viewport:{width:1200,height:1200}});
for(let i=0;i<a.length;i+=2){ await p.setContent(`<body style="margin:0;background:transparent"><img style="width:1200px;display:block" src="data:image/svg+xml;base64,${fs.readFileSync(a[i]).toString('base64')}">`); await p.waitForTimeout(150); await p.screenshot({path:a[i+1],omitBackground:true}); }
await b.close(); console.log('ok');
