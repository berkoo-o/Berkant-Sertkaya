import {createRequire} from 'node:module'; import fs from 'node:fs'; import {spawn} from 'node:child_process';
const {chromium}=createRequire('/home/user/Berkant-Sertkaya/')('playwright'); const D=JSON.parse(fs.readFileSync(new URL('./anim.json',import.meta.url))), out=process.argv[2]; const pl=a=>'M'+a.map(p=>p.join(' ')).join('L');
const m=(id,a,b)=>`<mask id="m${id}" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080"><path id="p${id}" pathLength="1" d="${pl(a)}" fill="none" stroke="#fff" stroke-width="${b}" stroke-dasharray="1 2"/></mask>`;
const html=`<body style="margin:0;background:#12304A"><svg width="1080" height="1080" viewBox="0 0 1080 1080"><defs>${m('a',D.ma,D.wa)}${m('i',D.mi,D.wi)}</defs><path d="${D.aussen}" fill="#F6EFE2" mask="url(#ma)"/><path d="${D.innen}" fill="#E01E2B" mask="url(#mi)"/></svg>`;
const b=await chromium.launch(), p=await b.newPage({viewport:{width:1080,height:1080}}); await p.setContent(html); const fps=50,N=150;
const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-framerate',fps,'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',out]); ff.stderr.pipe(process.stderr);
for(let f=0;f<N;f++){ await p.evaluate(t=>{ const c=x=>Math.min(1,Math.max(0,x)), e=x=>x<.5?4*x**3:1-(-2*x+2)**3/2; const s=(id,v)=>document.getElementById(id).setAttribute('stroke-dashoffset',1-v+(v?0:.02)); s('pa',e(c((t-.15)/1.55))); s('pi',e(c((t-.3)/1.55))); },f/fps);
 const im=await p.screenshot({type:'jpeg',quality:97}); if(!ff.stdin.write(im)) await new Promise(r=>ff.stdin.once('drain',r)); }
ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await b.close(); console.log('fertig');
