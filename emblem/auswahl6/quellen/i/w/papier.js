// Papier-Schichten-Renderer: jede Schicht ist eine Ebene mit Abstandsfeld, Schatten werden zum Licht hin verfolgt
window.papier=function({body,N,uniforms={},tex=null,texN=0,shadowN=16}){
 const c=document.createElement('canvas'); const px=Math.round(540*devicePixelRatio); c.width=c.height=px; c.style.cssText='width:540px;height:540px;display:block'; document.body.style.margin=0; document.body.style.background='#000'; document.body.appendChild(c);
 const g=c.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true}); g.getExtension('OES_texture_float_linear');
 const vs=`#version 300 es
 in vec2 a; void main(){gl_Position=vec4(a,0.,1.);}`;
 const fs=`#version 300 es
 precision highp float; precision highp int; precision highp sampler2DArray; out vec4 o; uniform float px; uniform float T;
 ${tex?'uniform sampler2DArray S;':''}
 ${Object.entries(uniforms).map(([k,v])=>`uniform ${v.length?`float ${k}[${v.length}]`:`float ${k}`};`).join('\n')}
 const float PI=3.14159265; const int N=${N};
 float D=2.4; vec2 LI=normalize(vec2(-.62,.78))*.62; float PEN=.16; float TH=.012; float KEY=.80; float AMB=.36; float AOW=.9;
 mat2 rot(float a){float s=sin(a),c=cos(a);return mat2(c,s,-s,c);}
 float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
 float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=rot(.7)*p*2.03+7.1;a*=.5;}return s;}
 vec3 hx(int h){vec3 c=vec3(float((h>>16)&255),float((h>>8)&255),float(h&255))/255.;return pow(c,vec3(2.2));}
 vec3 ramp(float t){ // Weinrot -> Kanalrot -> Koralle -> fast weisses Rosa
  vec3 c[6]=vec3[6](hx(0x3B0615),hx(0x860A20),hx(0xE01E2B),hx(0xFA5A48),hx(0xFFA594),hx(0xFFF0EA)); float x=clamp(t,0.,1.)*5.; int i=min(int(x),4); return mix(c[i],c[i+1],smoothstep(0.,1.,x-float(i))); }
 float lz(int i); vec3 lc(int i, vec2 q); float sd(int i, vec2 q); vec3 post(vec3 c, vec2 p);
 ${body}
 vec3 shade(int i, vec2 q, float z){
  float sh=1., ao=1.;
  for(int j=i-1;j>=max(0,i-${shadowN});j--){ float dz=z-lz(j); if(dz<.0005) continue;
    float d=sd(j,q+LI*dz); float w=PEN*dz+.0035; sh=min(sh,smoothstep(-w,w,d)); 
    float d2=sd(j,q+LI*dz*.15); float w2=AOW*dz+.004; ao*=mix(1.,smoothstep(-w2,w2*1.1,d2),.42); if(sh<.004&&ao<.02)break; }
  // Papierfaser: leichte Unebenheit, vom Licht gestreift
  vec2 o1=vec2(float(i)*3.17,float(i)*1.73); vec2 u=rot(float(i)*1.1)*q+o1; float e=.0035;
  float n0=fb(u*70.), n1=fb((u+rot(float(i)*1.1)*normalize(LI)*e)*70.); float gr=(n1-n0)*1.1;
  float big=fb(u*3.)-.5; float fib=vn(u*vec2(240.,38.))*.5+vn(u*vec2(40.,260.)+9.)*.5-.5;
  float tex=1.+gr*.42+big*.07+fib*.05;
  vec3 c=lc(i,q); float li=AMB*ao+KEY*sh*(.35+.65*ao);
  vec3 warm=mix(vec3(.93,.80,.90),vec3(1.05,1.0,.965),sh);
  vec3 r=c*li*tex*warm; 
  r+=c*c*vec3(.10,.03,.03)*(1.-sh)*ao; // rotes Streulicht zwischen den Lagen
  return r; }
 void main(){
  vec2 p=(gl_FragCoord.xy/px)*2.-1.; float ap=1.25/px; vec3 col=vec3(0.); float a=0.;
  for(int i=0;i<N;i++){ float z=lz(i); float s=1.+z/D; vec2 q=p*s; float d=sd(i,q); float cv=1.-smoothstep(-ap*s,ap*s,d);
    if(cv>.002){ vec3 c=shade(i,q,z);
      // feine helle Schnittkante auf der Lichtseite
      float ed=smoothstep(-.0065,-.001,d); if(ed>.01&&i<N-1){ float e=.004; vec2 nn=vec2(sd(i,q+vec2(e,0))-d,sd(i,q+vec2(0,e))-d); nn/=max(length(nn),1e-5); float k=dot(nn,normalize(LI)); c+=lc(i,q)*ed*(k>0.?k*.55:k*.18); c+=vec3(.05,.025,.02)*ed*max(k,0.); }
      col+=(1.-a)*cv*c; a+=(1.-a)*cv; }
    if(a>.996)break;
    // Papierdicke: Schnittflaeche sichtbar durch Perspektive
    float s2=1.+(z+TH)/D; vec2 q2=p*s2; float dd=sd(i,q2); float cw=1.-smoothstep(-ap*s,ap*s,dd);
    if(cw>.002&&i<N-1){ float e=.004; vec2 nn=vec2(sd(i,q2+vec2(e,0))-dd,sd(i,q2+vec2(0,e))-dd); nn/=max(length(nn),1e-5); float k=dot(nn,normalize(LI)); vec3 b=lc(i,q2); vec3 c=mix(b,vec3(1.,.72,.66),.16)*(.42+.55*max(k,0.)+.12*k); col+=(1.-a)*cw*c; a+=(1.-a)*cw; }
  }
  col=post(col,p); col=max(col,0.); col=col*(1.+col*.12)/(1.+col*.18); col=pow(col,vec3(1./2.2)); col+=(h2(gl_FragCoord.xy+.37)-.5)*.012; o=vec4(col,1.); }`;
 const mk=(t,s)=>{const x=g.createShader(t);g.shaderSource(x,s);g.compileShader(x);if(!g.getShaderParameter(x,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(x));return x;};
 const P=g.createProgram();g.attachShader(P,mk(g.VERTEX_SHADER,vs));g.attachShader(P,mk(g.FRAGMENT_SHADER,fs));g.linkProgram(P);if(!g.getProgramParameter(P,g.LINK_STATUS))console.error(g.getProgramInfoLog(P));g.useProgram(P);
 g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
 if(tex){ const s=tex.size; g.bindTexture(g.TEXTURE_2D_ARRAY,g.createTexture()); g.texImage3D(g.TEXTURE_2D_ARRAY,0,g.R32F,s,s,tex.data.length,0,g.RED,g.FLOAT,null); tex.data.forEach((d,i)=>g.texSubImage3D(g.TEXTURE_2D_ARRAY,0,0,0,i,s,s,1,g.RED,g.FLOAT,d)); for(const [k,v] of [[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D_ARRAY,k,v); }
 g.viewport(0,0,px,px);
 return u=>{ g.uniform1f(g.getUniformLocation(P,'px'),px); for(const k in u){const l=g.getUniformLocation(P,k); Array.isArray(u[k])?g.uniform1fv(l,u[k]):g.uniform1f(l,u[k]);} g.drawArrays(g.TRIANGLES,0,3); g.finish(); };
};
// Abstandsfeld aus einer Zeichnung (innen negativ), Einheit: halbe Bildbreite * R
window.sdf=function(draw,size=768,R=1.6){ const c=document.createElement('canvas');c.width=c.height=size;const x=c.getContext('2d',{willReadFrequently:true});x.translate(size/2,size/2);x.scale(size/2/R,-size/2/R);x.fillStyle='#fff';x.strokeStyle='#fff';draw(x);
 const im=x.getImageData(0,0,size,size).data,n=size*size,A=new Float64Array(n),B=new Float64Array(n);
 for(let i=0;i<n;i++){const a=im[i*4+3]/255;A[i]=a>=1?0:a<=0?1e20:Math.max(0,.5-a)**2;B[i]=a>=1?1e20:a<=0?0:Math.max(0,a-.5)**2;}
 const f=new Float64Array(size),d=new Float64Array(size),v=new Int32Array(size),z=new Float64Array(size+1);
 const e1=(G,o,st)=>{for(let q=0;q<size;q++)f[q]=G[o+q*st];let k=0;v[0]=0;z[0]=-1e20;z[1]=1e20;for(let q=1;q<size;q++){let s;do{const r=v[k];s=(f[q]-f[r]+q*q-r*r)/(q-r)/2;}while(s<=z[k]&&--k>-1);k++;v[k]=q;z[k]=s;z[k+1]=1e20;}k=0;for(let q=0;q<size;q++){while(z[k+1]<q)k++;const r=v[k];G[o+q*st]=f[r]+(q-r)*(q-r);}};
 for(const G of [A,B]){for(let i=0;i<size;i++)e1(G,i,size);for(let i=0;i<size;i++)e1(G,i*size,1);}
 const out=new Float32Array(n),u=2*R/size;for(let y=0;y<size;y++)for(let i=0;i<size;i++){const s=(size-1-y)*size+i;out[y*size+i]=(Math.sqrt(A[s])-Math.sqrt(B[s]))*u;}return out; };
window.E={io:x=>{x=Math.min(1,Math.max(0,x));return x<.5?4*x*x*x:1-(-2*x+2)**3/2;},io5:x=>{x=Math.min(1,Math.max(0,x));return x*x*x*(x*(x*6-15)+10);},o:x=>{x=Math.min(1,Math.max(0,x));return 1-(1-x)**4;},c:(t,a,b)=>Math.min(1,Math.max(0,(t-a)/(b-a)))};
