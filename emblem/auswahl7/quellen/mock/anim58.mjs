import {createRequire} from 'node:module'; import fs from 'node:fs'; import {spawn} from 'node:child_process';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright');
const d=fs.readFileSync('b/1.svg','utf8').match(/ d="([^"]+)"/)[1];
const T=d.split(/(?=M)/).filter(s=>s.trim()).map(s=>{const n=s.match(/-?[\d.]+/g).map(Number),X=n.filter((_,i)=>i%2==0),Y=n.filter((_,i)=>i%2);return{s,x0:Math.min(...X),x1:Math.max(...X),y0:Math.min(...Y),y1:Math.max(...Y),cy:(Math.min(...Y)+Math.max(...Y))/2}});
T.sort((a,b)=>a.y0-b.y0); console.log(T.map(t=>[t.x0|0,t.x1|0,t.y0|0,t.y1|0].join(' ')).join(' | '));
const iris=T.findIndex(t=>t.x0>250&&t.x1<750); const rest=T.filter((_,i)=>i!=iris), I=T[iris];
const oben=rest.slice().sort((a,b)=>a.y0-b.y0).slice(0,3), unten=rest.filter(t=>!oben.includes(t)).sort((a,b)=>b.y1-a.y1);
const html=`<body style="margin:0;background:#E01E2B"><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080"><defs>${[...oben,...unten].map((t,i)=>`<clipPath id="k${i}"><path id="r${i}"/></clipPath>`).join('')}<clipPath id="ki"><path id="lid"/></clipPath></defs><g transform="translate(540 520) scale(.86) translate(-500 -500)" fill="#F6EFE2">${[...oben,...unten].map((t,i)=>`<g clip-path="url(#k${i})"><path d="${t.s}"/></g>`).join('')}<g clip-path="url(#ki)"><g id="ir"><path d="${I.s}"/></g></g></g></svg>
<script>
const O=${JSON.stringify([...oben,...unten].map((t,i)=>({x0:t.x0,x1:t.x1,l:i<3})))}, I=${JSON.stringify({x0:I.x0,x1:I.x1,y0:I.y0,y1:I.y1})};
const c=x=>Math.min(1,Math.max(0,x)), e=x=>{x=c(x);return x<.5?8*x**4:1-(-2*x+2)**4/2}, ea=x=>1-(1-c(x))**4;
window.setT=t0=>{ const t=t0+.42; O.forEach((o,i)=>{ const p=e((t-.05-(i%3)*.14)/1.2); // Faecher um einen Punkt gegenueber, damit die Schnittkante quer zum Band laeuft
   const cy=o.l?770:230, w0=o.l?205:25, w1=o.l?-8:-188, g=w0+(w1-w0)*p; let q='M500 '+cy; const n=24; for(let k=0;k<=n;k++){ const w=(w0+(g-w0)*k/n)*Math.PI/180; q+='L'+(500+2500*Math.cos(w)*1)+' '+(cy-2500*Math.sin(w)); }
   document.getElementById('r'+i).setAttribute('d',p<=0?'M0 0':p>=1?'M-500 -500H1500V1500H-500Z':q+'Z'); });
 // Auge geht auf: Lid von der Mitte aus, danach ein kurzer Blick nach links und rechts und ein Lidschlag
 let auf=ea((t-1.15)/.55), z=t-3.0; if(z>0&&z<.34){ const q=z<.13?z/.13:1-(z-.13)/.21; auf*=1-c(q)*c(q)*(3-2*c(q)); }
 const my=I.y0+(I.y1-I.y0)*.52, h=(I.y1-I.y0+24)*auf, o=my-(my-I.y0+12)*auf, u=my+(I.y1+12-my)*auf, m=(I.x0+I.x1)/2;
 document.getElementById('lid').setAttribute('d',auf<.002?'M0 0':'M'+(I.x0-60)+' '+my+' C'+(I.x0+20)+' '+(my-(my-o)*1.36)+' '+(I.x1-20)+' '+(my-(my-o)*1.36)+' '+(I.x1+60)+' '+my+' C'+(I.x1-20)+' '+(my+(u-my)*1.5)+' '+(I.x0+20)+' '+(my+(u-my)*1.5)+' '+(I.x0-60)+' '+my+'Z'+(auf>.985?'M0 0H1000V1000H0Z':''));
 const s=a=>{a=c(a);return a*a*(3-2*a)}; const dx=-15*(s((t-1.75)/.22)-s((t-2.1)/.3))+15*(s((t-2.1)/.3)-s((t-2.6)/.25)); document.getElementById('ir').setAttribute('transform','translate('+dx+' 0)');
};
</script>`;
const b=await chromium.launch(), p=await b.newPage({viewport:{width:1080,height:1080}}); await p.setContent(html);
if(process.argv[2]==='test'){ let i=0; for(const t of [0,.35,.5,.6,.7,.8,.95,1.1,1.3,1.95,2.35,3.1]){ await p.evaluate(t=>setT(t),t); await p.screenshot({path:`anim/t${String(i++).padStart(2,'0')}.png`}); } }
else { const N=200, ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','png','-r','50','-i','-','-c:v','libx264','-preset','slow','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart','aus/Logo_58_bewegt.mp4']); for(let f=0;f<N;f++){ await p.evaluate(t=>setT(t),f/50); if(!ff.stdin.write(await p.screenshot())) await new Promise(r=>ff.stdin.once('drain',r)); } ff.stdin.end(); await new Promise(r=>ff.on('close',r)); }
await b.close();
