import {createRequire} from 'node:module'; import fs from 'node:fs';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright'); const b=await chromium.launch();
const p=await b.newPage({viewport:{width:2250,height:800}});
const s=fs.readFileSync('b/muster.svg').toString('base64');
await p.setContent(`<body style="margin:0;background:transparent;overflow:hidden"><img style="position:absolute;left:0;top:0;width:6000px;height:800px" src="data:image/svg+xml;base64,${s}">`); await p.waitForTimeout(200);
await p.screenshot({path:'kette_maske.png',omitBackground:true}); await b.close();
