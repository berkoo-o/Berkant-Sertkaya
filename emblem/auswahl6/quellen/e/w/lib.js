// Gemeinsamer Raymarcher. window.MOTIV liefert GLSL: float map(vec3 p) (setzt gMat), vec3 shade(...)
const cv=document.createElement('canvas');document.body.style.cssText='margin:0;background:#000';cv.style.cssText='display:block;width:540px;height:540px';
const S=Math.round(540*devicePixelRatio);cv.width=cv.height=S;document.body.appendChild(cv);
const gl=cv.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});
const FS=`#version 300 es
precision highp float; out vec4 o; uniform float T,S; uniform int AA;
uniform float A[24];
#define PI 3.14159265
mat2 R(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
vec3 lin(vec3 c){return pow(c,vec3(2.2));}
vec3 hex(int h){return lin(vec3((h>>16)&255,(h>>8)&255,h&255)/255.);}
float smax(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return max(a,b)+h*h*k*.25;}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float hash(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
`+MOTIV+`
void main(){vec3 c=vec3(0);vec2 fc=gl_FragCoord.xy;
 for(int i=0;i<AA;i++)for(int j=0;j<AA;j++){vec2 q=(fc-.5+(vec2(i,j)+.5)/float(AA))/S*2.-1.;c+=clamp(pixel(q),0.,1.);}
 c/=float(AA*AA);c=pow(c,vec3(1./2.2));
 vec2 g=floor(fc/S*1080.);c+=(hash(g)+hash(g+17.3)-1.)*.016;
 o=vec4(c,1);}`;
function sh(t,s){const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);if(!gl.getShaderParameter(x,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(x));return x}
const P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,`#version 300 es
in vec2 p;void main(){gl_Position=vec4(p,0,1);}`));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);gl.useProgram(P);
if(!gl.getProgramParameter(P,gl.LINK_STATUS))console.error(gl.getProgramInfoLog(P));
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.bindAttribLocation(P,0,'p');gl.vertexAttribPointer(gl.getAttribLocation(P,'p'),2,gl.FLOAT,false,0,0);
const U=n=>gl.getUniformLocation(P,n);gl.viewport(0,0,S,S);
const cl=x=>Math.min(1,Math.max(0,x));
const E5=x=>{x=cl(x);return x*x*x*(x*(x*6-15)+10)};           // weich an, weich ab
const prog=(t,a,b)=>E5((t-a)/(b-a));
const aa=+(new URLSearchParams(location.search).get('aa')||window.AAN||3);
window.setT=t=>{gl.uniform1f(U('T'),t);gl.uniform1f(U('S'),S);gl.uniform1i(U('AA'),aa);
 const a=new Float32Array(24);(window.PARAM(Math.min(t,2.3))).forEach((v,i)=>a[i]=v);gl.uniform1fv(U('A'),a);
 gl.enable(gl.SCISSOR_TEST);const n=6,w=Math.ceil(S/n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){gl.scissor(x*w,y*w,w,w);gl.drawArrays(gl.TRIANGLES,0,3);gl.finish();}
 const px=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);};
