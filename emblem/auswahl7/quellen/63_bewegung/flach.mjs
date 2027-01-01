// node flach.mjs test | node flach.mjs <aus.mp4> [grund] [farbe]
import {createRequire} from 'node:module'; import fs from 'node:fs'; import {spawn} from 'node:child_process';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright');
const G=process.argv[3]||'#E01E2B', F=process.argv[4]||'#F6EFE2', D=fs.readFileSync('teile.json','utf8');
const html=`<body style="margin:0;background:${G}"><svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080"><defs><clipPath id="k"><path id="kp"/></clipPath></defs>
<g transform="translate(540 540) scale(.92) translate(-500 -513)" fill="${F}"><path id="lid"/><g clip-path="url(#k)"><g id="k2"/><path id="fan"/></g></g></svg><script>
const RAUM=${process.argv[5]==='raum'}, D=${D}, [cx,cy]=D.c, B=419.3, Y=449.9, X0=498.2;
const c=x=>Math.min(1,Math.max(0,x)), s=x=>{x=c(x);return x*x*(3-2*x)}, aus=x=>1-(1-c(x))**3, ein=x=>c(x)**3, mix=(a,b,p)=>a+(b-a)*p;
const feder=(x,o=1.1)=>{x=c(x)-1;return 1+(o+1)*x*x*x+o*x*x};
const fein=P=>{const Q=[];P.forEach((a,i)=>{const b=P[(i+1)%P.length],n=Math.max(1,Math.ceil(Math.hypot(b[0]-a[0],b[1]-a[1])/6));for(let k=0;k<n;k++)Q.push([mix(a[0],b[0],k/n),mix(a[1],b[1],k/n)])});return Q};
const L=fein(D.lid), PU=fein(D.pup), ST=D.S.map(o=>({...o,q:fein(o.p).map(([x,y])=>[Math.atan2(y-cy,-(x-cx))*180/Math.PI,Math.hypot(x-cx,y-cy)])}));
const pf=P=>'M'+P.map(p=>p[0].toFixed(2)+' '+p[1].toFixed(2)).join('L')+'Z';
const kasten=o=>[o.w0,o.w1,o.r0,o.r1];
const NS='http://www.w3.org/2000/svg', gr=document.getElementById('k2'), EL=[];
for(let i=ST.length-1;i>=0;i--){ const e=document.createElementNS(NS,'path'); e.setAttribute('stroke','${G}'); e.setAttribute('stroke-width',34); e.setAttribute('stroke-linejoin','round'); e.setAttribute('paint-order','stroke'); gr.appendChild(e); EL[i]=e; }
window.setT=t=>{
  const V=RAUM?.3:0, zu=4.55+V, b=t-V, auf=feder((t-.12)/.6,1.25)*(1-s((t-zu-.62)/.32)), hy=mix(.05,1,auf);
  // Blick: ein kurzer Ruck nach links, Halt, nach rechts, Halt, zurueck zur Mitte; dann erst der Lidschlag
  const bl=-(s((b-2.3)/.13)-s((b-2.74)/.17))+(s((b-2.74)/.17)-s((b-3.2)/.14)), px=46*bl, dx=23*bl;
  const S=24*(s((b-2.26)/.2)-s((b-3.4)/.12))+225*(s((b-3.4)/.12)-(b>3.55?feder((b-3.55)/.34,1.5):0));
  const bogen=x=>1-((x-X0)/452)**2;
  document.getElementById('lid').setAttribute('d',pf(L.map(([x,y])=>{let v=B-(B-y)*hy; if(y>B-1.2) v+=S*Math.max(0,bogen(x)); return [X0+(x-X0)*(RAUM?1-s((t-zu-.76)/.2):1),v]})));
  if(RAUM&&t>zu+.955) document.getElementById('lid').setAttribute('d','M0 0');
  let k='M-400 '+Y+'L46 '+Y; for(let x=50;x<=950;x+=10) k+='L'+x+' '+(Y+S*Math.max(0,bogen(x))).toFixed(2); k+='L1400 '+Y+'L1400 1500L-400 1500Z'; document.getElementById('kp').setAttribute('d',k);
  const hoch=-128*(1-feder((t-.42)/.42,1.4)*(1-ein((t-zu-.5)/.22)));
  document.getElementById('fan').setAttribute('d',(t>.42&&t<zu+.72)?pf(PU.map(([x,y])=>[x+px,y+hoch])):'M0 0');
  // Stufen: jede gleitet unter der vorherigen hervor, eine Fuge in Grundfarbe haelt sie immer getrennt
  let vor=[-16,-4,ST[0].r0,ST[0].r1*.9]; const n=ST.length;
  ST.forEach((o,i)=>{ const a=.68+i*.105, e=zu+(n-1-i)*.052, p=(t<e?feder((t-a)/.44,.9):1-s((t-e)/.2)), z=kasten(o), K=z.map((v,j)=>mix(vor[j],v,p)); vor=K; if(t<a||t>e+.2){ EL[i].setAttribute('d','M0 0'); return; }
    EL[i].setAttribute('d',pf(o.q.map(([w,r])=>{const W=mix(K[0],K[1],(w-o.w0)/(o.w1-o.w0))*Math.PI/180,R=mix(K[2],K[3],(r-o.r0)/(o.r1-o.r0));return [cx-Math.cos(W)*R+dx,cy+Math.sin(W)*R]}))); });
};
</script>`;
const b=await chromium.launch(), p=await b.newPage({viewport:{width:1080,height:1080}}); await p.setContent(html); const DAUER=process.argv[5]==='raum'?5.98:5.5, AB=process.argv[5]==='raum'?105:0;   // raum: ab 2,1 s, schliesst an raum.py an, der Strich zieht sich am Ende ganz zusammen
if(process.argv[2]==='test'){ let i=0; for(const t of [0,.3,.65,.8,.9,1.0,1.15,1.3,1.5,1.7,1.85,2.1,2.6,3.05,3.35,3.47,3.53,3.65,4.4,4.65,4.75,4.85,4.95,5.1]){ await p.evaluate(t=>setT(t),t); await p.screenshot({path:`t/${String(i++).padStart(2,'0')}.png`}); } }
else { const N=Math.round(DAUER*50), ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','png','-r','50','-i','-',...(process.argv[2].endsWith('.mkv')?['-c:v','libx264rgb','-preset','veryfast','-qp','0']:['-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-movflags','+faststart']),process.argv[2]]); for(let f=AB;f<N;f++){ await p.evaluate(t=>setT(t),f/50); if(!ff.stdin.write(await p.screenshot())) await new Promise(r=>ff.stdin.once('drain',r)); } ff.stdin.end(); await new Promise(r=>ff.on('close',r)); }
await b.close();
