// node bilder.mjs <seite.html> <ordner> [groesse=480] [fps=25] [sekunden=3] : ruft window.setT(t) je Bild auf und speichert 000.png …
// node bilder.mjs <seite.html> <bild.png> <groesse> : ein Standbild des Schlusszustands (setT(99))
import {createRequire} from 'node:module'; import fs from 'node:fs'; import path from 'node:path';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright');
const [html,out,g='480',fps='25',sek='3']=process.argv.slice(2), b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:540,height:540},deviceScaleFactor:(+g)/540}); p.on('pageerror',e=>console.log('FEHLER',e.message)); p.on('console',m=>m.type()=='error'&&console.log('KONSOLE',m.text()));
await p.goto('file://'+path.resolve(html.split('?')[0])+(html.includes('?')?'?'+html.split('?')[1]:'')); await p.waitForFunction(()=>typeof window.setT=='function',null,{timeout:20000}); await p.waitForTimeout(300);
if(out.endsWith('.png')){ await p.evaluate(async()=>{await window.setT(99)}); await p.screenshot({path:out}); console.log('ok',out); }
else { fs.mkdirSync(out,{recursive:true}); const n=Math.round(fps*sek); for(let i=0;i<n;i++){ await p.evaluate(async t=>{await window.setT(t)},i/fps); await p.screenshot({path:`${out}/${String(i).padStart(3,'0')}.png`}); } console.log('ok',n,'Bilder'); }
await b.close();
