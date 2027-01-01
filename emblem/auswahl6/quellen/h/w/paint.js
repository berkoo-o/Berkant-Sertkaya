// gemeinsame Farb-/Borstenfunktionen (GLSL)
export const NOISE=`
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.03+7.)*.3+vn(p*4.1+19.)*.2;}
// Borstenrelief: x entlang (in Pinselbreiten), y quer 0..1
float bristle(vec2 q){float w=(fb(vec2(q.x*.7,q.y*3.))-.5)*.10; float y=q.y+w*.35;
  float a=vn(vec2(q.x*.55,y*17.)); float b=vn(vec2(q.x*1.1+40.,y*46.)); float c=vn(vec2(q.x*2.+90.,y*120.));
  return a*.55+b*.32+c*.13;}
`;
