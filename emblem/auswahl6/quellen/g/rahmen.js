// Zwei Durchgaenge: 1) Szene -> G-Puffer (Hoehe, Helligkeit, Kennung), 2) Linien daraus
window.rahmen=function({szene,linien,param,SS=2}){
 const c=document.createElement('canvas'),D=Math.round(540*devicePixelRatio);c.width=c.height=D;c.style.cssText='width:540px;height:540px;display:block';
 document.body.style.margin=0;document.body.appendChild(c);
 const gl=c.getContext('webgl2',{preserveDrawingBuffer:true,antialias:false});gl.getExtension('EXT_color_buffer_float');
 const V=`#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0,1);}`;
 const prog=f=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,V],[gl.FRAGMENT_SHADER,`#version 300 es\nprecision highp float;precision highp int;\n`+f]]){const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))console.error(gl.getShaderInfoLog(o));gl.attachShader(p,o)}gl.bindAttribLocation(p,0,'a');gl.linkProgram(p);return p};
 const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
 const G=D*SS,tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA32F,G,G,0,gl.RGBA,gl.FLOAT,null);
 for(const k of[gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.NEAREST);
 for(const k of[gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,tex,0);
 const A=szene&&prog(szene),B=prog(linien);
 const set=(p,o)=>{for(const k in o){const l=gl.getUniformLocation(p,k);if(l){const v=o[k];Array.isArray(v)?gl['uniform'+v.length+'f'](l,...v):gl.uniform1f(l,v)}}};
 window.setT=async t=>{const o=param(Math.min(t,99));
  if(A){gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,G,G);gl.useProgram(A);set(A,{...o,R:G});gl.drawArrays(gl.TRIANGLES,0,3);}
  gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.viewport(0,0,D,D);gl.useProgram(B);set(B,{...o,R:D,GR:G});gl.drawArrays(gl.TRIANGLES,0,3);
  const px=new Uint8Array(4);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));};
};
window.ease=(t,a,b)=>{let x=Math.min(1,Math.max(0,(t-a)/(b-a)));return x*x*x*(x*(x*6-15)+10)};
