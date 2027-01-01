import {createRequire} from 'node:module'; import path from 'node:path'; import fs from 'node:fs';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright');
const [html,out,g,list]=process.argv.slice(2), b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:540,height:540},deviceScaleFactor:(+g)/540}); p.on('pageerror',e=>console.log('FEHLER',e.message)); p.on('console',m=>m.type()=='error'&&console.log('KONSOLE',m.text()));
await p.goto('file://'+path.resolve(html),{timeout:90000}); await p.waitForFunction(()=>typeof window.setT=='function',null,{timeout:60000}); fs.mkdirSync(out,{recursive:true});
for(const n of list.split(',')){await p.evaluate(t=>window.setT(t),n=='e'?99:(+n)/25);await p.screenshot({path:`${out}/${n}.png`,timeout:90000});} await b.close(); console.log('ok');
