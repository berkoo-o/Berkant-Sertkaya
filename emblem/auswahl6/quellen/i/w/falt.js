// Pfadverfolger fuer gefaltetes Papier (Dreiecke, beidseitig gefaerbt) auf einer Buehne aus Papierlagen
window.falt=function({maxTri=16,stage,mats,LD=[-.55,.62,1.0],LR=.16,SPP=192,BATCH=16,fov=1,extra=''}){
 const c=document.createElement('canvas'), px=Math.round(540*devicePixelRatio); c.width=c.height=px; c.style.cssText='width:540px;height:540px;display:block'; document.body.style.margin=0; document.body.appendChild(c);
 const g=c.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true}); g.getExtension('EXT_color_buffer_float'); g.getExtension('EXT_float_blend');
 const vs=`#version 300 es
 in vec2 a; void main(){gl_Position=vec4(a,0.,1.);}`;
 const fs=`#version 300 es
 precision highp float; precision highp int; out vec4 o; uniform float px; uniform int fr; uniform int nt; uniform vec4 bs;
 uniform vec3 V[${maxTri*3}]; uniform vec4 Q[${maxTri}]; uniform vec3 ce,cx,cy,cz;
 uvec3 sd; uvec3 pcg(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}
 vec3 r3(){sd=pcg(sd);return vec3(sd)/4294967296.;}
 float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
 float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*vn(p);p=mat2(.76,.64,-.64,.76)*p*2.03+7.1;a*=.5;}return s;}
 vec3 hx(int h){vec3 c=vec3(float((h>>16)&255),float((h>>8)&255),float(h&255))/255.;return pow(c,vec3(2.2));}
 const float PI=3.14159265;
 // Rueckgabe: Material, Papierkoordinaten
 vec3 mat(int m, vec2 uv);
 struct H{float t; vec3 n; int m; vec2 uv; bool thin;};
 bool sph(vec3 ro,vec3 rd,float tm){vec3 q=ro-bs.xyz;float b=dot(q,rd),c=dot(q,q)-bs.w*bs.w;float h=b*b-c;return h>0.&&(-b+sqrt(h))>0.;}
 ${stage}
 ${extra}
 bool tri(int i,vec3 ro,vec3 rd,float tm,out float t,out vec2 w){ vec3 a=V[i*3],e1=V[i*3+1]-a,e2=V[i*3+2]-a,p=cross(rd,e2);float d=dot(e1,p);if(abs(d)<1e-9)return false;float f=1./d;vec3 s=ro-a;float u=f*dot(s,p);if(u<0.||u>1.)return false;vec3 q=cross(s,e1);float v=f*dot(rd,q);if(v<0.||u+v>1.)return false;t=f*dot(e2,q);w=vec2(u,v);return t>1e-4&&t<tm; }
 bool occ(vec3 ro,vec3 rd){ if(sph(ro,rd,1e9)){float t;vec2 w;for(int i=0;i<nt;i++)if(tri(i,ro,rd,1e9,t,w))return true;} H h;h.t=1e9; stageHit(ro,rd,h); return h.t<1e8; }
 H hit(vec3 ro,vec3 rd){ H h;h.t=1e9;h.m=-1;h.thin=false; stageHit(ro,rd,h); if(sph(ro,rd,h.t))for(int i=0;i<nt;i++){float t;vec2 w;if(tri(i,ro,rd,h.t,t,w)){h.t=t;vec3 n=normalize(cross(V[i*3+1]-V[i*3],V[i*3+2]-V[i*3]));bool fr_=dot(n,rd)<0.;h.n=fr_?n:-n;h.m=int(fr_?Q[i].x:Q[i].y);h.uv=w;h.thin=true;}} return h; }
 vec3 cosd(vec3 n){vec3 r=r3();float a=r.x*6.2831853,z=r.y*2.-1.,s=sqrt(max(0.,1.-z*z));return normalize(n*1.0001+vec3(cos(a)*s,sin(a)*s,z));}
 vec3 sky(vec3 d){ return mix(vec3(.50,.40,.42),vec3(.95,.90,.92),d.z*.5+.5)*.62; }
 const vec3 SUN=vec3(2.55,2.42,2.28);
 void main(){
  sd=uvec3(uvec2(gl_FragCoord.xy),uint(fr)*7919u+17u); vec3 L0=normalize(vec3(${LD.map(v=>v.toFixed(4)).join()})); vec3 Lx=normalize(cross(L0,vec3(0,1,.2))),Ly=cross(L0,Lx); vec3 sum=vec3(0.);
  for(int s=0;s<${BATCH};s++){ vec3 r=r3(); vec2 j=(r.xy+r3().xy-1.)*.62; vec2 p=((gl_FragCoord.xy+j)/px)*2.-1.; vec3 ro=ce, rd=normalize(cx*p.x*${fov.toFixed(4)}+cy*p.y*${fov.toFixed(4)}+cz); vec3 th=vec3(1.),col=vec3(0.);
   for(int b=0;b<4;b++){ H h=hit(ro,rd); if(h.m<0){col+=th*sky(rd);break;} vec3 P=ro+rd*h.t; vec2 pu=h.thin?h.uv*1.4+float(h.m)*3.1:P.xy+float(h.m)*2.3; vec3 al=mat(h.m,pu);
     vec3 n=h.n; if(b==0){ float e=.004; float a0=fb(pu*46.); vec2 gd=vec2(fb((pu+vec2(e,0))*46.)-a0,fb((pu+vec2(0,e))*46.)-a0); n=normalize(n+vec3(gd,0.)*.55); al*=.97+.10*(fb(pu*4.)-.5)+.05*(vn(pu*vec2(260.,40.))-.5); }
     th*=al; vec3 q=r3(); float rr=sqrt(q.x)*${LR.toFixed(3)}; vec3 l=normalize(L0+Lx*cos(q.y*6.283)*rr+Ly*sin(q.y*6.283)*rr); float nl=dot(n,l);
     float tr=h.thin?.13:0.; if(nl>0.){ if(!occ(P+h.n*1e-3,l))col+=th*SUN*nl*(1.-tr)/1.; } else if(tr>0.){ if(!occ(P-h.n*1e-3,l))col+=th*SUN*(-nl)*tr*1.6; }
     if(b>=1&&max(th.x,max(th.y,th.z))<.08)break;
     if(r3().x<tr){ro=P-h.n*1e-3;rd=cosd(-h.n);}else{ro=P+h.n*1e-3;rd=cosd(n);if(dot(rd,h.n)<0.)rd=reflect(rd,h.n);}
   } sum+=min(col,vec3(6.)); }
  o=vec4(sum/${BATCH}.,1.); }
 vec3 mat(int m,vec2 uv){ ${mats.map((h,i)=>`if(m==${i})return hx(0x${h});`).join('')} return vec3(.8); }`;
 const fs2=`#version 300 es
 precision highp float; uniform sampler2D A; uniform float px; out vec4 o; float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 vec3 tm(vec3 c){ return c*(1.+c*.09)/(1.+c*.30); }
 void main(){ vec4 a=texelFetch(A,ivec2(gl_FragCoord.xy),0); vec3 c=a.rgb/a.a; vec2 p=gl_FragCoord.xy/px*2.-1.; c*=1.-.16*smoothstep(.55,1.35,length(p)); c=pow(tm(c*1.02),vec3(1./2.2)); c+=(h2(gl_FragCoord.xy+.37)-.5)*.010; o=vec4(c,1.); }`;
 const mk=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(x));return x;};
 const prog=f=>{const P=g.createProgram();g.attachShader(P,mk(g.VERTEX_SHADER,vs));g.attachShader(P,mk(g.FRAGMENT_SHADER,f));g.bindAttribLocation(P,0,'a');g.linkProgram(P);if(!g.getProgramParameter(P,g.LINK_STATUS))console.error(g.getProgramInfoLog(P));return P;};
 const P=prog(fs),P2=prog(fs2); g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
 const T=g.createTexture();g.bindTexture(g.TEXTURE_2D,T);g.texImage2D(g.TEXTURE_2D,0,g.RGBA32F,px,px,0,g.RGBA,g.FLOAT,null);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MIN_FILTER,g.NEAREST);g.texParameteri(g.TEXTURE_2D,g.TEXTURE_MAG_FILTER,g.NEAREST); const F=g.createFramebuffer();g.bindFramebuffer(g.FRAMEBUFFER,F);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,T,0);
 const U=(p,n)=>g.getUniformLocation(p,n), sub=(a,b)=>a.map((v,i)=>v-b[i]), nrm=a=>{const l=Math.hypot(...a);return a.map(v=>v/l);}, cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 const spp=+(new URLSearchParams(location.search).get('spp')||window.SPP||SPP);
 return async({tris,cols,eye,at,up=[0,1,0]})=>{ // tris: [[a,b,c]…], cols: [[vorn,hinten]…]
  let lo=[9,9,9],hi=[-9,-9,-9];tris.flat().forEach(v=>v.forEach((x,i)=>{lo[i]=Math.min(lo[i],x);hi[i]=Math.max(hi[i],x);})); const mid=lo.map((v,i)=>(v+hi[i])/2), rad=Math.max(...tris.flat().map(v=>Math.hypot(...sub(v,mid))))+.01;
  const z=nrm(sub(at,eye)),x=nrm(cr(z,up)),y=cr(x,z);
  g.useProgram(P);g.bindFramebuffer(g.FRAMEBUFFER,F);g.viewport(0,0,px,px);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);
  g.uniform1f(U(P,'px'),px);g.uniform1i(U(P,'nt'),tris.length);g.uniform4f(U(P,'bs'),...mid,rad);g.uniform3fv(U(P,'V'),tris.flat(2));g.uniform4fv(U(P,'Q'),cols.flatMap(c=>[c[0],c[1],0,0]));g.uniform3f(U(P,'ce'),...eye);g.uniform3f(U(P,'cx'),...x);g.uniform3f(U(P,'cy'),...y);g.uniform3f(U(P,'cz'),...z);
  for(let i=0;i<Math.ceil(spp/BATCH);i++){g.uniform1i(U(P,'fr'),i);g.drawArrays(g.TRIANGLES,0,3);g.finish();}
  g.disable(g.BLEND);g.bindFramebuffer(g.FRAMEBUFFER,null);g.useProgram(P2);g.uniform1f(U(P2,'px'),px);g.drawArrays(g.TRIANGLES,0,3);g.finish(); };
};
window.E={io5:x=>{x=Math.min(1,Math.max(0,x));return x*x*x*(x*(x*6-15)+10);},c:(t,a,b)=>Math.min(1,Math.max(0,(t-a)/(b-a))),o:x=>{x=Math.min(1,Math.max(0,x));return 1-(1-x)**4;}};
// Himmel oder Hoelle: exakte Faltgeometrie. m1,m2 = Steigung der beiden Mittelfalten
window.himmel=function(m1,m2){ const c1=Math.cos(m1),s1=Math.sin(m1),c2=Math.cos(m2),s2=Math.sin(m2);
 // ax=(1-z s1)/c1, ay=(1-z s2)/c2, ax^2+ay^2+z^2=2
 const A=s1*s1/c1/c1+s2*s2/c2/c2+1,B=-2*(s1/c1/c1+s2/c2/c2),C=1/c1/c1+1/c2/c2-2, D=Math.sqrt(Math.max(0,B*B-4*A*C)), z=(-B+D)/2/A, a=[(1-z*s1)/c1,(1-z*s2)/c2,z];
 const M1=[c1,0,s1],M2=[0,c2,s2],O=[0,0,0], sub=(a,b)=>a.map((v,i)=>v-b[i]), cr=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 let n=cr(sub(M1,a),sub(M2,a));const l=Math.hypot(...n);let O2=O; if(l>1e-7){n=n.map(v=>v/l);const d=a[0]*n[0]+a[1]*n[1]+a[2]*n[2];O2=n.map(v=>2*d*v);}
 const T=[];for(const [sx,sy] of [[1,1],[-1,1],[-1,-1],[1,-1]]){const f=v=>[v[0]*sx,v[1]*sy,v[2]],w=sx*sy>0; const t=(p,q,r,k)=>T.push({v:w?[f(p),f(q),f(r)]:[f(p),f(r),f(q)],k}); t(O,M1,a,'i1');t(O,a,M2,'i2');t(O2,a,M1,'o1');t(O2,M2,a,'o2');}
 return {T,a,O2,M1,M2}; };
