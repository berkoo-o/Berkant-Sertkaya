import * as T from 'three';
import {setCover} from './titelbild.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {TM, end, frameTime, ui, sm, seg} from './ablauf.js';
import {motion, cameraPose, branch, Z, collisions} from './fahrt.js';
const query=new URLSearchParams(location.search);

const W=1080,H=1920,PI=Math.PI,red=0xe01e2b,dark=0x172636,cream=0xfaf8f1,iron=0x405668,gold=0xffbc36;
await Promise.all(['400 43px Poppins','500 34px Poppins','600 21px Poppins','700 82px Poppins','800 76px "Inter Tight"'].map(f=>document.fonts.load(f)));
const ren=new T.WebGLRenderer({alpha:query.has('cover'),canvas:document.querySelector('#gl'),antialias:true,preserveDrawingBuffer:true});
const scale=query.has('check') ? 1/3 : 1;
ren.setSize(W*scale,H*scale,false);ren.domElement.style.width=W+'px';ren.domElement.style.height=H+'px';ren.toneMapping=T.ACESFilmicToneMapping;ren.toneMappingExposure=1.07;
ren.shadowMap.enabled=true;ren.shadowMap.type=T.PCFSoftShadowMap;
const sc=new T.Scene(),v=(...x)=>new T.Vector3(...x);let cam;
const pmrem=new T.PMREMGenerator(ren);sc.environment=pmrem.fromScene(new RoomEnvironment(),.03).texture;pmrem.dispose();sc.environmentIntensity=.52;
const group=(par,x=0,y=0,z=0)=>{let o=new T.Group();par.add(o);o.position.set(x,y,z);return o};
const mats=new Map(),geos=new Map(),std=(color,opt={})=>new T.MeshStandardMaterial({color,roughness:.65,...opt}),lit=(c,a=1)=>new T.MeshBasicMaterial({color:new T.Color(c).multiplyScalar(a),toneMapped:false}),metal=std(0xa6b1b8,{metalness:.65,roughness:.28});
let seed=714;const rnd=()=>((seed=seed*16807%2147483647)/2147483647),pick=a=>a[Math.floor(rnd()*a.length)];
function add(par,geo,c,x=0,y=0,z=0,shadow=true){
 if(!c?.isMaterial){if(!mats.has(c))mats.set(c,std(c));c=mats.get(c)}
 let o=new T.Mesh(geo,c);o.position.set(x,y,z);par.add(o);o.castShadow=shadow&&!c.isMeshBasicMaterial;o.receiveShadow=true;return o}
function box(p,x,y,z,w,h,d,c,r=0){let k=[w,h,d,r].join('/');
 if(!geos.has(k))geos.set(k,r?new RoundedBoxGeometry(w,h,d,2,Math.min(w/2,h/2,d/2,r)):new T.BoxGeometry(w,h,d));
 return add(p,geos.get(k),c,x,y,z)}
function cyl(p,x,y,z,r,h,c,k=18){return add(p,new T.CylinderGeometry(r,r,h,k),c,x,y,z)}
function rod(p,a,b,r,c,q=8){const A=v(...a),B=v(...b),M=A.clone().lerp(B,.5),o=cyl(p,M.x,M.y,M.z,r,A.distanceTo(B),c,q);o.quaternion.setFromUnitVectors(v(0,1,0),B.sub(A).normalize());return o}
function ell(p,x,y,z,w,h,d,c,flat=false){let o=add(p,flat?new T.IcosahedronGeometry(1,1):new T.SphereGeometry(1,24,16),c,x,y,z);o.scale.set(w,h,d);return o}
function tex(w,h,fun){let a=document.createElement('canvas');a.width=w;a.height=h;fun(a.getContext('2d'),w,h);let t=new T.CanvasTexture(a);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
function label(p,txt,x,y,z,w,h,fg,bg=null,rot=0,font='700 100px Poppins',luminous=false){
 let t=tex(Math.round(164*w/h),164,(g,W,H)=>{if(bg){g.fillStyle=bg;g.fillRect(0,0,W,H)}g.font=font;g.textAlign='center';g.textBaseline='middle';g.fillStyle=fg;g.fillText(txt,W/2,H*.54,W*.95)});
 let opt={map:t,transparent:true,depthWrite:false,side:T.DoubleSide};let m=luminous?new T.MeshBasicMaterial(opt):std(0xffffff,opt);let o=add(p,new T.PlaneGeometry(w,h),m,x,y,z,false);o.rotation.y=rot;return o}
const aoTex=tex(256,256,(g,w,h)=>{let f=g.createRadialGradient(128,128,0,128,128,128);f.addColorStop(0,'#000');f.addColorStop(.52,'#0009');f.addColorStop(1,'#0000');g.fillStyle=f;g.fillRect(0,0,w,h)});
function ao(p,x,y,z,w,d,a=.6){let o=add(p,new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:aoTex,transparent:true,opacity:a,depthWrite:false}),x,y,z,false);o.rotation.x=-PI/2;return o}
function halo(p,x,y,z,c,size,a){let m=new T.SpriteMaterial({map:haloTex,transparent:true,opacity:a,color:c,depthWrite:false,blending:T.AdditiveBlending});let o=new T.Sprite(m);o.position.set(x,y,z);o.scale.setScalar(size);p.add(o)}
const haloTex=tex(128,128,(g,w,h)=>{let f=g.createRadialGradient(64,64,0,64,64,64);f.addColorStop(0,'#fff');f.addColorStop(.08,'#fffa');f.addColorStop(.26,'#fff5');f.addColorStop(1,'#fff0');g.fillStyle=f;g.fillRect(0,0,w,h)});
function point(p,x,y,z,col,a,r){let l=new T.PointLight(col,a,r,2);l.position.set(x,y,z);p.add(l)}
function sun(x,y,z,col,power,sh=0){let l=new T.DirectionalLight(col,power);l.position.set(x,y,z);if(sh){l.castShadow=true;l.shadow.mapSize.set(2048,2048);Object.assign(l.shadow.camera,{left:-sh,right:sh,bottom:-sh,top:sh,near:1,far:70});l.shadow.normalBias=.009;l.shadow.bias=-.00015;l.shadow.radius=3}sc.add(l);return l}
function photo(width,pos,target,fov=28){cam=width?new T.OrthographicCamera(-width/2,width/2,width*8/9,-width*8/9,.1,220):new T.PerspectiveCamera(fov,W/H,.08,200);cam.position.set(...pos);cam.lookAt(...target)}
const varnish=std(0xf6f7f5,{metalness:.16,roughness:.27}),tint=std(0x102033,{roughness:.15,metalness:.55}),rimCol=std(0x324359,{metalness:.4,roughness:.3});
function height(x){const t=Math.min(1,Math.max(0,1+x/2.09));return 1.53-.87*(t*t*(1.9-.9*t))}
function width(x){const t=Math.min(1,Math.max(0,1+x/1.82));return .63*Math.sqrt(Math.max(.0000001,1-t**3))}
function surf(p,fn,c,nu=44,nv=24){let u=[],idx=[];for(let i=0;i<=nu;i++)for(let j=0;j<=nv;j++){let k=i*(nv+1)+j;u.push(...fn(i/nu,j/nv));if(i*j)idx.push(k-nv-2,k-1,k,k-nv-2,k,k-nv-1)}
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(u,3));g.setIndex(idx);g.computeVertexNormals();let mat=(c.isMaterial?c:std(c)).clone();mat.side=T.DoubleSide;return add(p,g,mat)}
function ice(p,x,z,len=5.1){
 const g=group(p,x,0,z);const pow=(q,t)=>Math.sign(q)*Math.pow(Math.abs(q),t);
 function skin(xx,b,offs=0){const h=height(xx), bot=.245+.21*(Math.max(0,1+xx/.99)**2),r=(h-bot)/2;return [xx,bot+r+pow(Math.cos(b),.58)*(r+offs),pow(Math.sin(b),.63)*(width(xx)+offs)]}
 surf(g,(a,b)=>skin(-len+(len-.0000001)*(1-(1-a)**2),2*b*PI),varnish,104,64);
 // Die Rückwand schließt den Wagen auch beim freigestellten Titelmotiv.
 surf(g,(a,b)=>{
  const [,y,z]=skin(-len,2*b*PI);
  return [-len,.8875+(y-.8875)*a,z*a];
 },varnish,1,64);
 box(g,-len-.017,.876,0,.056,1.005,.589,iron,.025);
 box(g,-len-.052,.876,0,.021,.87,.446,tint,.009);
 box(g,-(len+1)/2,.29,0,len-1,.25,1.14,0x354553,.065);
 for(let side of [-1,1]){
  let stripe=surf(g,(a,b)=>{let xx=-len+(len-.0000001)*(1-(1-a)**1.8);let h=height(xx), bot=.245+.21*(Math.max(0,1+xx/.99)**2);let y=.583+.078*b-.036*Math.max(0,1+xx/1.9);let cos=(2*y-bot-h)/(h-bot);return skin(xx,side*Math.acos(pow(cos,1/.58)),.003*Math.min(1,-xx*10))},red,180,7);
  Object.assign(stripe.material,{polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-6,depthWrite:false,depthTest:true});
  surf(g,(a,b)=>skin(-len+(len-2.27)*a,side*(.98+.53*b),.004),tint,3,7);
  for(let i=0;i<(Math.floor((len-2.25)/.595));i++){let px=-2.65-i*.595;if(px> -2.45)break;
   box(g,px,1.015,side*.627,.475,.243,.014,0x30475a,.007);
   }
  let xx=-1.995;box(g,xx,.948,side*.627,.397,.823,.019,0x9ca7ac,.009);box(g,xx,.951,side*.640,.366,.79,.011,cream);
  box(g,xx,.625,side*.647,.37,.075,.011,red);
  box(g,xx,1.115,side*.649,.22,.20,.01,tint);
  surf(g,(a,b)=>{let zz=-1.73+.445*a+b*.22;return skin(zz,side*(.97+.54*b),.009)},tint,8,7);
  box(g,-1.62,.75,side*.636,.104,.022,.021,metal);
  label(g,'ICE',-3.3,.739,side*.646,.88,.205,'#657586',null,side<0?PI:0,'italic 800 125px "Inter Tight"')
 }
 surf(g,(a,b)=>{const u=(b-.5)*2;return skin(-1.51+.804*a+.105*u*u, u*(.9-.16*a),.015)},tint,24,44);
 surf(g,(a,b)=>{const u=(b-.5)*2;return skin(-1.46+.47*a+.1*u*u,u*(.78-.11*a),.02)},std(0x25394a,{metalness:.3,roughness:.16}),14,24)
 for(const s of [-1,1]){
  let f=group(g,-.262,.812,.35*s);f.rotation.y=-s*.74;f.rotation.z=.51;
  ell(f,0,0,0,.028,.081,.156,dark);ell(f,.019,0,0,.022,.041,.117,lit(0xfff8da,1.5));
  halo(f,.08,.013,0,0xffdeb1,.44,.28);
 }
 ell(g,-1.61,height(-1.61),0,.136,.045,.095,0x5d6b7b);ell(g,-1.52,height(-1.61)+.004,0,.06,.035,.071,lit(0xfff4db,2));
 for(let k of [-1.46,-len+.64])wheels(g,k);
 box(g,-len+.135,1.489,0,.014,.04,.84,0x6d7f90);
 for(let i=0;i<11;i++)box(g,-len+.42+i*.067,1.531,0,.028,.018,.46,0x6f7e85);
 ao(g,-len/2,.132,0,len*1.35,1.76,.83)
 return g}
function wheels(g,x){box(g,x,.224,0,.915,.219,1.05,0x1e2732,.042);for(let k of [x-.297,x+.297])for(let s of [-1,1]){
 let o=cyl(g,k,.195,s*.411,.154,.106,0x212835);o.rotation.x=PI/2;
 let r=cyl(g,k,.195,s*.498,.091,.073,iron);r.rotation.x=PI/2}}
function tube(p,pts,r,c,steps=110){let path=new T.CatmullRomCurve3(pts.map(q=>v(...q)));return add(p,new T.TubeGeometry(path,steps,r,7,false),c)}
function track(a,b,F,style=0){
 let p=group(city), half=.337;const sp=.182;
 const bed=0x2d4960;
 const points=(d,y)=>Array.from({length:121},(_,i)=>{let x=a+(b-a)*i/120,t=Math.atan2(F(x+.005)-F(x-.005),.01);return [x-d*Math.sin(t),y,F(x)+d*Math.cos(t)]});
 if(!style)surf(p,(u,v)=>{let x=a+u*(b-a);return [x,.024,F(x)+(v-.5)*1.48]},bed,96,1);
 else surf(p,(u,v)=>{let x=a+u*(b-a);return [x,.021,F(x)+(v-.5)*1.66]},bed,96,1);
 for(let x=a+.08;x<b;x+=sp){
  let t=Math.atan2(F(x+.005)-F(x-.005),.01);if(style&&F(x)>Z-1.08)continue;
  box(p,x,.048,F(x),.096,.056,1.235,0x567890).rotation.y=-t}
 for(let d of [-half,half]){
  tube(p,points(d,.091),.04,0x71a1b6);
  tube(p,points(d,.124),.024,lit(style?0xffc460:0x91e1ff,1.15))}
 if(style)tube(p,points(0,.122),.036,lit(0xffc343,1.7))
}

function commuter(){
 const cars=[];
 for(let i=0;i<3;i++){
  const g=group(sc),c=0xffaa26;cars.push(g);
  box(g,0,.89,0,2.77,1.168,1.02,c,.16);box(g,0,.491,0,2.756,.203,1.036,gold,.045);
  box(g,0,1.034,0,2.8,.51,1.027,0x132730,.082);
  for(let s of [-1,1]){
   for(let j=0;j<4;j++)box(g,-.83+.459*j,1.051,s*.515,.388,.312,.035,0x395b65,.014);
   box(g,.93,.91,s*.523,.36,1.018,.024,0xf8e8b6,.01);
   box(g,.93,1.073,s*.54,.226,.312,.023,dark,.01);
   box(g,.93,.781,s*.545,.01,.675,.02,dark);
   if(i===0){ell(g,1.38,.677,.346*s,.032,.056,.084,lit(0xffedc4,1.9));box(g,1.394,1.08,0,.037,.39,.84,tint,.018)}
  }
  box(g,0,1.464,0,2.27,.086,.74,0x566776,.038);
  box(g,-.34,1.54,0,1.128,.104,.615,0xadb9bd,.048);
  for(let j=0;j<7;j++)box(g,-.73+.118*j,1.598,0,.056,.009,.465,iron)
  for(let j of [-.86,.86])wheels(g,j);
  ao(g,0,.142,0,3.8,1.5,.9)
 } return cars;
}

const city=group(sc);
function atlas(){
 sc.background=new T.Color(0x142337);
 photo(9.33,[-11.8,25,4.35],[.62,.3,-.03]);
 sc.add(new T.HemisphereLight(0xcbe4ff,0x426586,.75));
 const key=sun(6,16,-7,0xb7d9ff,2.27,14);sun(-8,3,7,0xc0eaff,1.22);sc.add(key.target);
 const land=0x214465,cl=0x365877,blue=0x4a7494;
 box(city,-14,-.373,0,94,.638,42,0x172b44);
 function block(x,z,dx,dz,park=false){
  box(city,x,.047,z,dx,.158,dz,land,.076);
  if(park){
   for(let j=0;j<21;j++){
    let xx=x+(rnd()-.5)*(dx-.26),zz=z+(rnd()-.5)*(dz-.26);let h=.097+.154*rnd();
    ell(city,xx,.175,zz,h*.67,h,h*.73,pick([cl,0x20506a,0x234f65]),true)}
  }else{
   let h=.209+rnd()*.571,w=dx-.28,d=dz-.255;
   box(city,x,.117+h/2,z,w,h,d,pick([cl,0x305274,0x315271,0x294867]),.044);
   box(city,x,.115+h,z,w-.184,.046,d-.144,0x274663,.022);
   for(let j=0;j<2;j++)box(city,x+w*(.164*j-.24),.186+h,z+d*.158,.113,.132,.276,0x325671,.016);
   for(let j=.24;j<h+.037;j+=.204)box(city,x,j,z,w+.008,.017,d+.007,blue)
  }
 }
 for(let s of [-1,1])for(let i=-20;i<8;i++){
   let x=i*2.35+.73;
   if(s===1){block(x,3.54,1.886,1.84,(i===1||i===-2));block(x,5.984,1.9,1.86)}
   else{
    block(x,-5.37,1.886,2.169,i%4===0);
    if(i>0)block(x,-2.83,1.85,1.85,i===2);
    if(i>=2)block(x,-.961,1.81,1.359,i===4)}
 }
 for(let i=-47;i<17;i++) for(let z of [2.335,-3.947,4.723]){
  box(city,i+.23,.001,z,.426,.013,.028,0x6a8c9c);
  if(rnd()<.55&&Math.abs((i+.519+.446)/2.35-Math.round((i+.519+.446)/2.35))>.185){let q=group(city,i+.519,.018,z+.119);box(q,0,.048,0,.336,.11,.149,0x36688b,.038);box(q,0,.124,0,.181,.076,.143,blue,.024)}}
 for(let i=-18;i<6;i++){
  const x=i*2.35-.446;
  for(let j=-3;j<4;j++)box(city,x+.055,.014,j*.07+2.311,.331,.017,.041,0x88afba);
  for(let j=-3;j<4;j++)box(city,x+.055,.014,j*.07-3.953,.331,.017,.041,0x88afba)}
 for(let i=-9;i<-3;i++){
  let h=(i+11)*.006+.026;
  box(city,i-.05,.024,-.52,.977,.14,1.846,0x203d54);
  for(let j=0;j<4;j++)box(city,i-.426+j*.25,.117,-.52,.202,.078,1.615,0x315576)
  for(let a of [-1,1])box(city,i-.05,.137,-.52+a*.828,.988,.038,.023,lit(0x6fb8ca,.92))}
 track(-48,24,()=>Z);track(-28.5,3.1,branch,1);

 const express=ice(sc,-1.29,Z,6.968),cars=commuter();
 const stop=group(sc,-.68,.281,Z);
 for(let i of [-1,1]){
  cyl(stop,0,.027,i*.672,.125,.061,0x5e1226);
  cyl(stop,0,.078,i*.672,.086,.057,lit(red,2.7));
  halo(stop,0,.124,i*.672,red,1.011,.86)}
 box(stop,0,.087,0,.071,.037,1.362,lit(red,2.82));
 point(stop,-.452,.378,0,red,1.31,1.86);

 const amber=lit(0xffc45b,1.65);
 for(let j=0;j<4;j++){
  let x=-5.112-j*.5;
  for(let k of [-1,1])rod(sc,[x,.16,-2.7],[x-.155,.16,-2.7+k*.164],.02,amber)}
 const tracklight=lit(0x75dafa,1.48);
 for(let k of [-1,1]){
  rod(sc,[-12,.189,Z+k*.584],[-.83,.189,Z+k*.584],.014,tracklight);
  let pts=Array.from({length:87},(_,i)=>[-10+i*.18,.186,branch(-10+i*.18)+k*.581]);
  pts.push([7,.186,Z+k*.581],[11,.186,Z+k*.581]);tube(sc,pts,.024,amber)}

 // Die goldene Strecke behält ihren Lichtsaum, ohne viele Punktlichter pro Pixel.
 point(sc,1.7,.53,.78,0xffbd47,.41,2.6);
 return {key,express,cars,stop};
}

// Am Bahnsteig. Die Fahrplananzeige ist ein beleuchteter Körper im Modell.
// Eine Uhr bewegt die Minutenhand um fünf Striche. Kein zusätzlicher HUD-Rahmen.
function station(){
 const g=group(city,-32,0,-1.45);
 box(g,-1.55,.131,0,9.5,.41,3.8,0x557691,.14);
 box(g,-1.55,.351,0,9.28,.05,3.64,0x7697ae,.02);
 box(g,-1.55,.38,1.67,9.21,.016,.034,lit(0xccefff));
 for(let q=0;q<33;q++)box(g,-6+.28*q,.383,1.518,.19,.014,.036,0xecc379);
 for(let q=0;q<8;q++)box(g,-5.7+1.24*q,.385,.026,.014,.012,2.77,0x597c94);
 for(let q=0;q<3;q++){
  const x=-5.61+1.19*q;
  for(let z of [-1.17,.92]){
   cyl(g,x,.981,z,.042,1.2,0xa0bac3);
   box(g,x,1.528,z,.138,.093,1.1,iron);
  }
  for(let z=-1;z<=1;z+=.5)box(g,x,1.622,z,1.157,.101,.48,0x3c617f,.024);
  box(g,x,1.577,1.24,1.162,.057,.086,lit(0x9bdfff));
 }
 const buffer=group(city,-28.43,.07,-2.70);
 box(buffer,0,.20,0,.07,.45,1.08,iron);
 box(buffer,.05,.41,0,.113,.113,1.29,cream);
 for(const side of [-1,1])box(buffer,.112,.41,.42*side,.043,.115,.33,red);
 const face=group(sc,-30.35,1.32,-1.84);
 face.quaternion.copy(cam.quaternion);
 box(face,0,0,0,4.14,2.36,.137,0x6a8499,.06);
 box(face,0,0,.067,4.071,2.29,.116,0x112131,.053);
 for(let i of [-1,1])cyl(sc,-30.35+i*.55,.72,-1.84+i*1.54,.07,.8,iron);
 const texture=tex(1200,660,()=>{});const ctx=texture.image.getContext('2d');
 add(face,new T.PlaneGeometry(3.964,2.18),new T.MeshBasicMaterial({map:texture,toneMapped:false}),0,0,.133,false);
 const text=(s,x,y,font,c='#fff',align='left')=>{
  ctx.font=font;ctx.textAlign=align;ctx.fillStyle=c;ctx.fillText(s,x,y)
 };
 const gold='#ffd367',muted='#aacee8',aqua='#8fe7ef';
 const tick=(h,r,len,w,c)=>{
  ctx.save();ctx.translate(259,351);ctx.rotate(h*PI/30);
  ctx.strokeStyle=c;ctx.lineWidth=w;ctx.lineCap='round';ctx.beginPath();ctx.moveTo(0,-r);ctx.lineTo(0,-r-len);ctx.stroke();ctx.restore()
 };
 let cache;
 return t=>{
  if(t>21)return;
  const phase=t<TM.ausfall?0:t<12.79?1:2;
  const min=42+5*sm(seg(t,-.12,TM.fuenf+.14));
  const status=t>=TM.punkt1;
  const fill=Math.floor(55*sm(seg(t,13.43,TM.f55)));
  // Die Beschriftung der Tafel erlischt, bevor die Kamera sie aus dem Bild führt.
  const dim=sm(seg(t,TM.woran-.17,TM.woran+.35));
  const state=[phase,min,status,fill,dim,t>=TM.fuenf,t>=TM.f55].join('/');
  if(state===cache)return;
  cache=state;
  ctx.fillStyle='#10273e';ctx.fillRect(0,0,1200,660);
  ctx.fillStyle='#2e506a';ctx.fillRect(0,0,1200,109);
  if(phase===0){
   text('ICE',50,80,'700 72px "Inter Tight"');text('Ankunft',1142,78,'500 54px Poppins',muted,'right');
   ctx.fillStyle='#e7efef';ctx.beginPath();ctx.arc(259,351,192,0,2*PI);ctx.fill();
   for(let j=0;j<60;j++)tick(j,178,j%5===0?-33:-13,j%5===0?10:4,'#193247');
   tick((5+min/60)*5,-15,110,20,'#14283b');tick(min,-16,151,12,'#14283b');tick(5,0,160,6,'#e01e2b');
   ctx.fillStyle='#e01e2b';ctx.beginPath();ctx.arc(259,351,14,0,2*PI);ctx.fill();
   text('Plan',500,252,'500 56px Poppins',muted);
   text('17:42',1130,262,'700 132px "Inter Tight"','#fff','right');
   text('Ist',500,422,'500 56px Poppins',muted);
   text(t>=TM.fuenf?'17:47':'– – : – –',1130,432,'700 132px "Inter Tight"',gold,'right');
   if(t>=TM.fuenf)text(status?'Pünktlich':'+5 Min.',1130,585,'700 97px "Inter Tight"',status?aqua:gold,'right');
  }else if(phase===1){
   text('Ankünfte',54,79,'600 62px Poppins');
   ['ICE','IC','ICE'].forEach((z,i)=>{
    const y=243+i*164;
    text(z,57,y,'700 89px "Inter Tight"');
    text(['17:47','fällt aus','18:08'][i],1130,y,'600 92px "Inter Tight"',i===1?gold:'#fff','right');
    ctx.fillStyle='#355672';ctx.fillRect(48,y+35,1100,3)
   });
  }else{
   text('November 2026',46,78,'600 58px Poppins');
   for(let i=0;i<100;i++){
    ctx.fillStyle=i<fill?aqua:'#476681';
    ctx.beginPath();ctx.roundRect(45+(i%10)*61,143+Math.floor(i/10)*49,49,37,8);ctx.fill();
   }
   text(t>=TM.f55?'55':'…',908,366,'800 192px "Inter Tight"',aqua,'center');
   text('von 100',908,459,'500 67px Poppins',muted,'center');
   text('pünktlich',908,553,'600 69px Poppins','#fff','center');
  }
  if(dim>0){
   ctx.fillStyle='rgba(16,39,62,'+dim+')';
   ctx.fillRect(0,0,1200,660);
  }
  texture.needsUpdate=true;
 };
}

// Offenes Stellwerk mit Hebelbank, Drahtzug und mechanischem Formsignal.
function boxAndSignal(){
 const g=group(city,-17.2,0,-.741);
 box(g,0,.11,0,4.85,.29,2.04,0x7394a9,.09);
 box(g,-.1,.295,0,3.88,.21,1.869,0xb3c3c6,.064);
 for(const s of [-1,1]){
  box(g,-.1,.82,.872*s,3.89,.84,.105,0x425e71);
  for(let j=0;j<8;j++){
   box(g,-1.789+.486*j,1.312,.872*s,.079,.82,.126,0x668496);
   box(g,-1.571+.486*j,1.312,.872*s,.395,.61,.039,0x89b4c5);
  }
  box(g,-.1,1.739,.872*s,3.89,.1,.152,cream,.027);
  box(g,-.1+s*1.886,.822,0,.113,.84,1.73,0x496c7f)
 }
 box(g,-.2,.761,-.05,3.25,.693,.863,dark,.082);
 const levers=[];
 for(let i=0;i<6;i++){
  const x=-1.52+.53*i;
  box(g,x,1.122,-.05,.36,.069,.76,0x7994a6,.033);
  box(g,x,1.164,-.05,.106,.019,.592,iron);
  const pivot=group(sc,-17.2+x,1.167,-.80);levers.push(pivot);
  cyl(pivot,0,.49,0,.047,.98,metal);
  cyl(pivot,0,.92,0,.1,.296,i===3?gold:0x376f94);
  ell(pivot,0,1.091,0,.138,.114,.138,i===3?gold:0x89b7ce);
 }
 const sig=group(sc,-14.5,0,.184);
 cyl(sig,0,1.22,0,.06,2.47,cream);
 for(let j=0;j<4;j++)box(sig,-.061,.47+j*.456,0,.033,.212,.088,red);
 box(sig,0,.16,0,.268,.4,.296,iron,.041);
 const wing=group(sig,0,2.34,0);
 box(wing,0,0,-.575,.126,.24,1.30,red,.051);
 box(wing,-.066,0,-.585,.023,.108,1.093,cream);
 cyl(wing,-.05,0,-1.214,.159,.155,red).rotation.z=PI/2;
 cyl(wing,-.146,0,-1.214,.087,.021,cream).rotation.z=PI/2;
 const dot=ell(sig,-.12,2.249,0,.105,.116,.116,lit(red,2));
 for(let j=0;j<2;j++)rod(g,[1.78,.42,.38-.075*j],[2.698,.286,.896-.075*j],.014,metal);
 const fault=group(sc,-18.96,.21,2.16);
 box(fault,0,.1,0,.73,.302,.25,iron,.043);
 const f=box(fault,0,.257,0,.54,.037,.164,lit(red,2));
 halo(fault,0,.294,0,red,1.38,.96);
 return t=>{
  const u=sm(seg(t,TM.hebeln+.19,TM.hebeln+.67));
  levers.forEach((l,i)=>l.rotation.x=(i%2?.54:-.54)-(i===3?1.08*u:0));
  wing.rotation.x=u*.78;
  dot.material.color.setHex(u>.93?0x9cf7c2:red).multiplyScalar(2);
  fault.visible=t>21.73&&t<27.13;
  f.material.color.setHex(red).multiplyScalar(1.7+.66*Math.cos(4*t));
 };
}

// Raupenbagger neben der Strecke mit schwenkbarer Kabine und zweiteiligem Ausleger.
function works(){
 const x=-11.66,z=-.65;
 const pad=group(city,x,0,z);
 box(pad,.04,.05,0,4.81,.171,2.14,0x697b86,.069);
 for(let i=0;i<5;i++){
  const p=group(pad,1.92-i*.948,.162,.91);
  box(p,0,.051,0,.878,.098,.147,iron,.035);
  box(p,0,.247,0,.84,.253,.089,0xffaf2d,.029);
  for(let n=-1;n<=1;n++)box(p,n*.273,.248,0,.102,.259,.095,cream).rotation.z=-.42;
  cyl(p,.299,.449,0,.052,.117,lit(0xffc553,1.31));
 }
 for(let q=0;q<32;q++)ell(pad,1.758+.879*(rnd()-.5),.169,-.16+1.12*(rnd()-.5),.107,.11+rnd()*.116,.113,pick([0x94a4ac,0x6a808b,0x85969f]),true);
 for(let s of [-1,1]){
  box(pad,-.63,.379,s*.49,1.907,.47,.29,0x1d2c37,.12);
  for(let j=0;j<13;j++)box(pad,-1.441+j*.136,.611,s*.49,.092,.032,.285,iron,.01);
 }
 cyl(pad,-.63,.619,0,.48,.263,iron);
 const body=group(sc,x-.63,.761,z);
 box(body,-.185,.247,0,1.702,.536,1.283,0xf7a824,.118);
 box(body,-.035,.822,-.303,.914,.912,.571,0x15344a,.091);
 box(body,-.035,1.294,-.303,.935,.096,.61,0xffc037,.039);
 box(body,.433,.897,-.303,.052,.51,.445,0x47809b,.025);
 for(let j=0;j<6;j++)box(body,-.877+j*.081,.523,.169,.034,.018,.57,iron);
 const arm=group(body,.263,.408,.242);
 const beam=(p,l)=>{
  box(p,l/2,0,0,l,.241,.205,0xffba39,.071);
  rod(p,[.11,-.149,.028],[l-.11,-.153,.028],.041,metal);
  cyl(p,.026,0,0,.116,.274,iron).rotation.x=PI/2
 };
 beam(arm,1.483);
 const elbow=group(arm,1.483,0,0);beam(elbow,1.32);
 const bucket=group(elbow,1.32,0,0);
 box(bucket,.075,0,0,.367,.346,.632,0x33404a,.094);
 for(let i=-1;i<=1;i++)box(bucket,.287,-.109,i*.24,.215,.082,.107,metal);
 return t=>{
  const u=sm(seg(t,36.03,38.16)),w=sm(seg(t,38.2,39.76));
  body.rotation.y=.097-.178*w;
  arm.rotation.z=1.003-.41*u+.40*w;
  elbow.rotation.z=-1.958+.276*u-.17*w;
  bucket.rotation.z=-.37+.97*w;
 };
}
function freight(){
 const rail=group(sc,0,0,-2.70);
 box(rail,-1.124,.691,0,2.196,.907,1.046,0x5ba5b3,.14);
 box(rail,-1.124,1.049,0,2.204,.38,1.049,tint,.114);
 box(rail,-1.124,1.322,0,2.117,.215,1.015,0x75b9c9,.071);
 for(let j=0;j<12;j++)box(rail,-1.814+.121*j,1.424,0,.054,.022,.682,iron);
 for(let d of [-1,1])ell(rail,-.026,.627,d*.333,.057,.086,.099,lit(cream,1.6));
 for(let d=0;d<2;d++){
  const x=-3.562-2.555*d;
  box(rail,x,.293,0,2.552,.181,1.068,iron,.05);
  box(rail,x,.913,0,2.304,1.089,1.013,d?0x4a8298:0xe69d4b,.067);
  for(let j=-7;j<=7;j++)box(rail,x+.142*j,1.462,0,.049,.043,.93,d?0x76a5bd:0xf4c66b,.019);
 }
 for(let x of [-.435,-1.765,-2.832,-4.32,-5.34,-6.877])wheels(rail,x);
 ao(rail,-3.59,.131,0,8.52,1.76,.78);
 return rail;
}
// Statische Körper abschnittsweise bündeln. Einzelne bewegte Teile bleiben beweglich.
function batch(root){
 root.updateMatrixWorld(true);
 const chunks=new Map();
 root.traverse(o=>{
  if(!o.isMesh||o.material.transparent||Array.isArray(o.material))return;
  const id=o.material.uuid+'/'+Math.floor(o.matrixWorld.elements[12]/7)+'/'+!!o.geometry.index;
  if(!chunks.has(id))chunks.set(id,[]);
  chunks.get(id).push(o);
 });
 for(const a of chunks.values()){
  if(a.length<2)continue;
  const parts=a.map(o=>o.geometry.clone().applyMatrix4(o.matrixWorld));
  const merged=mergeGeometries(parts,false);
  for(const geo of parts)geo.dispose();
  if(!merged)continue;
  add(root,merged,a[0].material);
  for(const part of a)part.removeFromParent();
 }
}
function coach(engine){
 const body=group(engine,-9.82,0,0);
 box(body,2.669,.87,0,.408,1.037,1.107,dark,.082);
 box(body,0,.894,0,5.25,1.265,1.253,varnish,.207);
 for(let d of [-1,1]){
  box(body,0,.604,.626*d,4.994,.083,.012,red);
  box(body,0,1.044,.627*d,4.807,.327,.013,tint);
  for(let i=0;i<8;i++)box(body,-2.03+i*.58,1.045,.636*d,.44,.285,.015,0x40556a,.004);
  wheels(body,d*1.918);
 }
 for(let i=0;i<2;i++){
  const a=-1.613+3.226*i;
  box(body,a,1.525,0,.971,.072,.69,0xb9c7cd,.034);
  for(let j=0;j<7;j++)box(body,a-.344+.112*j,1.566,0,.065,.016,.537,iron);
 }
 ao(body,0,.138,0,6.53,1.81,.73);
}
function makeAdapters(){
const adapters=[group(sc),group(sc)];
for(const a of adapters){
 box(a,0,.928,0,1,.846,.562,dark,.061);
 for(let j=-2;j<3;j++)box(a,j*.166,.928,0,.061,.871,.579,0x354250);
}
return adapters;
}
function positionTrain(m,cars,adapters){
 m.train.forEach(({x,z,a},i)=>{
  cars[i].position.set(x,0,z);cars[i].rotation.y=-a;
  if(i===0)return;
  const prev=m.train[i-1];
  const p=v(prev.x-1.312*Math.cos(prev.a),0,prev.z-1.312*Math.sin(prev.a));
  const q=v(x+1.312*Math.cos(a),0,z+1.312*Math.sin(a));
  const joint=adapters[i-1];joint.position.copy(p).lerp(q,.5);
  joint.rotation.y=-Math.atan2(p.z-q.z,p.x-q.x);joint.scale.x=p.distanceTo(q);
 });
}
function cover(){
 const img=ren.domElement;
 ren.setClearColor(0,0);ren.setSize(1800,1800,false);
 cam=new T.OrthographicCamera(-6.9,6.9,6.9,-6.9,.1,100);
 cam.position.set(-11,20,11);cam.lookAt(-.67,.61,-.28);
 sc.add(new T.HemisphereLight(0xfffaff,0x93a4ba,1.08));
 sun(6,15,-9,0xc0e1ff,2.4,11);sun(-8,3,7,0xc3ebff,1.46);
 box(city,-.67,-.31,-.47,11.48,.627,6.82,0x234562,.27);
 track(-6.14,4.76,()=>Z);track(-6.14,3.10,branch,1);
 ice(sc,-1.29,Z,4.68);
 const m=motion(45.04);
 const cars=commuter();
 positionTrain(m,cars,makeAdapters());
 for(let k=0;k<4;k++){
  const h=.68+.28*(k%2);
  box(city,3.6-k*1.14,h/2,-2.61,.94,h,1.15,0x4c7092,.078);
  box(city,3.6-k*1.14,h,-2.61,.75,.115,.96,0x7598a8,.06);
  for(let w=.21;w<h;w+=.24)box(city,3.6-k*1.14,w,-2.61,.955,.027,1.16,0x2d516c);
  box(city,3.53-k*1.14,h+.092,-2.46,.344,.082,.206,0x365877,.021);
 }
 for(const [x,z] of [[-2.84,-3.04],[-2.1,-3.19],[-1.42,-2.92],[-.83,-2.84],[2.25,-1.46],[2.94,-1.37],[3.67,-1.12],[4.13,-1.29]]){
  cyl(city,x,.22,z,.047,.455,iron);
  ell(city,x,.55,z,.227,.332,.223,0x428490,true);
 }
 box(sc,-.68,.288,Z,.086,.061,1.32,lit(red,1.65));
 for(const side of [-1,1])cyl(sc,-.68,.306,Z+side*.66,.105,.092,lit(red,1.4));
 ren.render(sc,cam);
 const canvas=document.querySelector('#end');
 setCover(img,canvas);
 for(const id of ['gl','ov','shade'])document.getElementById(id).style.display='none';
}
if(query.has('cover')){
 await document.fonts.ready;cover();
}else{
const world=atlas(),updateStation=station(),updateSignal=boxAndSignal(),updateWorks=works(),goods=freight();
coach(world.express);
const focus=new T.PointLight(0xffedcd,4.0,6.82,2);sc.add(focus);
const adapters=makeAdapters();
batch(city);
const rt=new T.WebGLRenderTarget(W*scale,H*scale,{type:T.HalfFloatType,samples:scale===1?4:0});
const comp=new EffectComposer(ren,rt);
comp.addPass(new RenderPass(sc,cam));
comp.addPass(new UnrealBloomPass(new T.Vector2(W*scale,H*scale),.236,.31,.89));
comp.addPass(new OutputPass());
const fps=Number(query.get('fps')||60);
window.TOTAL=Math.round(end*fps);
window.CHECK=collisions;
window.renderFrame=f=>{
 const t=frameTime(f,fps),m=motion(t),{express,stop,key,cars}=world;
 const pose=cameraPose(m);
 const eye=v(...pose.eye),aim=v(...pose.aim);
 cam.position.copy(eye).add(aim);cam.lookAt(aim);
 focus.position.set(m.aim,4.36,-.68);
 focus.intensity=2.9+2.6*m.tilt;
 key.position.set(m.aim+6,16,-7);key.target.position.set(m.aim,0,0);
 express.position.x=m.ice;goods.position.x=m.goods;
 positionTrain(m,cars,adapters);
 stop.visible=t<50.72;
 const stopAlpha=1-sm(seg(t,50.34,50.72));
 stop.scale.setScalar(Math.max(.001,stopAlpha));
 stop.children.at(-1).intensity=1.31*stopAlpha;
 updateStation(t);updateSignal(t);updateWorks(t);ui(t);
 comp.render(0);
};
await document.fonts.ready;
window.renderFrame(Math.round(fps*Number(query.get('start')||0)));
}
window.ready=true;
