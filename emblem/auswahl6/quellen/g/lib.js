window.SDF=`
uniform float R;out vec4 o;
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float ell(vec3 p,vec3 r){float k0=length(p/r),k1=length(p/(r*r));return k0*(k0-1.)/k1;}
float cap(vec3 p,vec3 a,vec3 b,float ra,float rb){vec3 pa=p-a,ba=b-a;float h=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);return length(pa-ba*h)-mix(ra,rb,h);}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1,0,0,0,c,s,0,-s,c);}
mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0,-s,0,1,0,s,0,c);}
mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0,-s,c,0,0,0,1);}
`;
// Orthokamera entlang -z, Bild -1..1, Schatten und Umgebungsverdeckung
window.MARCH=`
vec3 nrm(vec3 p){vec2 e=vec2(.0015,-.0015);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
void main(){vec2 q=gl_FragCoord.xy/R*2.-1.;vec3 p=vec3(q,1.6);float t=0.;vec2 h;bool hit=false;
 for(int i=0;i<110;i++){h=map(p);if(h.x<.0008){hit=true;break;}p.z-=h.x*.85;if(p.z<-1.4)break;}
 if(!hit){o=vec4(0,0,0,0);return;}
 vec3 n=nrm(p);float s=1.;vec3 L=normalize(LICHT);t=.03;for(int i=0;i<28;i++){float d=map(p+n*.01+L*t).x;s=min(s,10.*d/t);t+=clamp(d,.02,.12);if(s<.0||t>1.8)break;}
 float ao=0.;for(int i=1;i<5;i++){float d=float(i)*.05;ao+=(d-map(p+n*d).x)/pow(1.6,float(i));}
 float l=max(dot(n,L),0.)*clamp(s,0.,1.)*.9+.12*(.5+.5*n.y);l*=clamp(1.-1.6*ao,0.,1.);
 float rim=pow(1.-n.z,3.)*step(0.,dot(n,normalize(vec3(-LICHT.x,.2,-.2))));l+=RIM*rim;
 o=vec4(LINIE(p,h.y),l,h.y,p.z);}
`;

window.DRUCK=`uniform float R,GR,N,pal,grund;uniform sampler2D G;out vec4 o;
vec3 A,B,C;uniform float glc;
void main(){
 if(pal<.5){A=vec3(214,18,34);B=vec3(255,246,232);C=vec3(168,8,24);}else if(pal<1.5){A=vec3(38,2,12);B=vec3(255,44,52);C=vec3(38,2,12);}else {A=vec3(246,239,228);B=vec3(222,20,36);C=vec3(246,239,228);}
 vec2 q=gl_FragCoord.xy;vec3 a=vec3(0);for(int i=0;i<4;i++)for(int j=0;j<4;j++){vec2 s=(q-.5+(vec2(i,j)+.5)/4.);vec4 g=texelFetch(G,ivec2(s/R*GR),0);
 float y=s.y/R*2.-1.;bool ob=g.z>.5;float u=ob?g.x:y*N;float f=1.-abs(fract(u)-.5)*2.;
 float l=ob?g.y:grund;if(pal>1.5&&ob)l=1.-l;vec3 D=pal<.5?mix(C,B,glc):B;vec3 c=mix(ob?C:A,ob?B:D,smoothstep(-.012,.012,l-f));if(l<=0.)c=ob?C:A;if(l>=1.1)c=B;a+=pow(c/255.,vec3(2.2));}
 o=vec4(pow(a/16.,vec3(1./2.2)),1);}`;
