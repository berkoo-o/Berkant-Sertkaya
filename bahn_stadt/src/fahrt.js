// Zeiten beziehen sich auf die Aufnahme. Alle Positionen werden direkt aus t
// berechnet. Auch beim Export einzelner Bilder gibt es daher keinen Vorlauf.
export const Z=1.28;
const clamp=t=>Math.max(0,Math.min(1,t));
const ease=t=>t*t*(3-2*t);
const pan=(t,a,b)=>ease(clamp((t-a)/(b-a)));
export function branch(x){
 return Z-3.98*(1-ease(clamp((x+5)/8.10)));
}
export function rear(front){
 let x=front-2.79;
 for(let k=0;k<15;k++) x=front-Math.sqrt(2.79**2-(branch(front)-branch(x))**2);
 return x;
}
function cars(front){
 const result=[];
 for(let i=0;i<3;i++){
  const back=rear(front),a=Math.atan2(branch(front)-branch(back),front-back);
  result.push({x:(front+back)/2,z:(branch(front)+branch(back))/2,a,back,front});
  front=back-.34*Math.cos(a);
 }
 return result;
}
export function motion(t){
 const start=-31.3;
 const stop=clamp((t+.70)/3.18);
 // Der ICE hält am Bahnsteig. Die Kamera fährt zum Stellwerk und zur Weiche.
 const ice=start-4.9*(1-stop)**2+1.6+29.7*pan(t,29.3,44.82);
 const front=-10.55+29.65*pan(t,35.8,54.44);
 const train=cars(front);
 const goods=-20.7+14.67*pan(t,37.1,46.6);
 const clear=train[2].back>5.85;
 const go=pan(t,51.25,56.15);
 const aim=start+1.25*pan(t,-.6,17.92)+12.55*pan(t,17.92,21.8)
   +1.4*pan(t,27.28,30.05)+5.04*pan(t,35.46,37.82)+2.68*pan(t,39.46,42.84)+8.90*pan(t,42.61,45.52)
   +1.16*pan(t,49.94,58.4);
 const tilt=pan(t,16.9,22.58)-pan(t,37.2,42.82);
 // Kurz längs der Gleise schauen, damit die Güterlok beim Wort „Güterzüge“
 // mit dem Regionalzug und dem ICE im Bild bleibt.
 const overview=pan(t,39.35,42.11)-pan(t,42.94,45.5);
 return {ice:ice-1.29+6.85*go,train,goods,clear,aim,tilt,front,overview};
}
export function cameraPose(m){
 const eye=[-12.42-4.9*m.overview,24.7-m.tilt*11.3-7.9*m.overview,4.38+m.tilt*2.35-1.6*m.overview];
 const aim=[m.aim,.3+.44*m.tilt+.52*m.overview,-.03-.23*m.tilt-.60*m.overview];
 return {eye,aim};
}
// Mindestabstand der projizierten Wagenumrisse per Separating Axis Theorem.
function gap(A,B){
 const axes=a=>[[Math.cos(a),Math.sin(a)],[-Math.sin(a),Math.cos(a)]];
 const half=(c,u)=>axes(c.a).reduce((sum,[x,z],i)=>sum+Math.abs(x*u[0]+z*u[1])*(i?c.w:c.l),0);
 return Math.max(...[...axes(A.a),...axes(B.a)].map(u=>
   Math.abs((B.x-A.x)*u[0]+(B.z-A.z)*u[1])-half(A,u)-half(B,u)));
}
export function collisions(step=1/60){
 const min={iceRe:Infinity,reGz:Infinity,reRe:Infinity,rot:Infinity};
 let samples=0;
 for(let t=-.15;t<=58.5;t+=step){
  const m=motion(t),re=m.train.map(c=>({...c,l:1.40,w:.55}));
  const ice={x:m.ice-6.2225,z:Z,a:0,l:6.2225,w:.65};
  const gz={x:m.goods-3.7,z:-2.70,a:0,l:3.7,w:.55};
  for(let i=0;i<3;i++){
   min.iceRe=Math.min(min.iceRe,gap(ice,re[i]));
   min.reGz=Math.min(min.reGz,gap(gz,re[i]));
   if(i)min.reRe=Math.min(min.reRe,gap(re[i-1],re[i]));
  }
  if(!m.clear)min.rot=Math.min(min.rot,-.68-m.ice);
  samples++;
 }
 return {samples,min,ok:Object.values(min).every(x=>x>0)};
}
