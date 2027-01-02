// node tafel.mjs <aus.png> <spalten> <name=ordner/N> … : Zeichen einfarbig, Profilkreis, 96/48/24 px
import {createRequire} from 'node:module'; import fs from 'node:fs';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright');
const [out,sp,...F]=process.argv.slice(2); const u=f=>'data:image/svg+xml;base64,'+fs.readFileSync(f).toString('base64');
const b=await chromium.launch(), p=await b.newPage({viewport:{width:sp*470+20,height:100},deviceScaleFactor:1});
await p.setContent(`<body style="margin:0;padding:10px;background:#fff;font:600 20px Arial;display:grid;grid-template-columns:repeat(${sp},470px)">`+F.map(x=>{const [n,f]=x.split('='); const k=(w)=>`<img src="${u(f+'_profil.svg')}" style="width:${w}px;height:${w}px;border-radius:50%">`;
return `<div style="padding:10px 8px 22px"><div>${n}</div><div style="display:flex;gap:10px;align-items:flex-end"><img src="${u(f+'.svg')}" style="width:220px;height:220px;background:#F1EFEA">${k(130)}<div style="display:flex;flex-direction:column;gap:8px;align-items:center">${k(48)}${k(24)}</div></div></div>`}).join(''));
await p.waitForTimeout(300); await p.screenshot({path:out,fullPage:true}); await b.close(); console.log('ok');
