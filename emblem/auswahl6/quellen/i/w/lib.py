import subprocess, numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
D='/tmp/claude-0/s/292135342584/scratchpad/emblem/r/i/w/'
def hx(h): return [(int(h[i:i+2],16)/255)**2.2 for i in (0,2,4)]
def ez(x): x=min(1,max(0,x)); return x*x*x*(x*(x*6-15)+10)
def eo(x): x=min(1,max(0,x)); return 1-(1-x)**4
def cl(t,a,b): return min(1,max(0,(t-a)/(b-a)))
def ramp(t):
    c=[np.array(hx(h)) for h in ('3B0615','860A20','E01E2B','FA5A48','FFA594','FFF0EA')]; x=min(1,max(0,t))*5; i=min(int(x),4); f=x-i; f=f*f*(3-2*f); return list(c[i]*(1-f)+c[i+1]*f)
def render(lines,size,spp,out=None,th=8,expo=1.0,vig=.14):
    s=f'img {size} {spp} {th}\n'+'\n'.join(lines); r=subprocess.run([D+'pt'],input=s.encode(),capture_output=True); assert r.returncode==0,(r.returncode,r.stderr)
    a=np.frombuffer(r.stdout,np.float32).reshape(size,size,3).copy()
    y,x=np.mgrid[0:size,0:size]/size*2-1; k=np.hypot(x,y); a*=(1-vig*np.clip((k-.55)/.8,0,1)**2)[...,None]*expo
    a=a*(1+a*.09)/(1+a*.30)*1.08; a=np.clip(a,0,1)**(1/2.2); a+=(np.random.default_rng(3).random((size,size,1))-.5)*.010
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); 
    if out: im.save(out)
    return im
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cr(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def himmel(m1,m2,wing=1.0):
    """Himmel oder Hoelle, exakt starr gefaltet. m1/m2: Steigung der Mittelfalten; liefert (Dreieck, Art, freie Kanten)"""
    c1,s1,c2,s2=math.cos(m1),math.sin(m1),math.cos(m2),math.sin(m2)
    A=(s1/c1)**2+(s2/c2)**2+1;B=-2*(s1/c1**2+s2/c2**2);C=1/c1**2+1/c2**2-2;Dq=math.sqrt(max(0,B*B-4*A*C));z=(-B+Dq)/2/A;a=[(1-z*s1)/c1,(1-z*s2)/c2,z]
    M1=[c1,0,s1];M2=[0,c2,s2];O=[0,0,0];n=cr(sub(M1,a),sub(M2,a));l=math.sqrt(sum(v*v for v in n));O2=O
    if l>1e-7:
        n=[v/l for v in n];d=sum(a[i]*n[i] for i in range(3));O2=[2*d*v for v in n]
    T=[]
    for q,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        f=lambda v:[v[0]*sx,v[1]*sy,v[2]]; w=sx*sy>0
        for p,qv,r,k,e in [(O,M1,a,'i1',(0,0,0)),(O,a,M2,'i2',(0,0,0)),(O2,a,M1,'o1',(0,1,0)),(O2,M2,a,'o2',(0,0,1))]:
            T.append(((f(p),f(qv),f(r)) if w else (f(p),f(r),f(qv)),k,e if w else (e[0],e[2],e[1]),q))
    return T,a,O2
def maske(draw,size=900,R=1.6,ss=3):
    """draw(poly) zeichnet Papier (weiss) in Weltkoordinaten; ergibt Abstandsfeld (innen negativ)"""
    im=Image.new('L',(size*ss,size*ss),0); d=ImageDraw.Draw(im); k=size*ss/2/R
    P=lambda pts,c=255: d.polygon([((x+R)*k,(R-y)*k) for x,y in pts],fill=c)
    draw(P); a=np.asarray(im)>127; f=(nd.distance_transform_edt(~a)-nd.distance_transform_edt(a))*2*R/size/ss
    return f[::-1].reshape(size,ss,size,ss).mean((1,3)).astype(np.float32)
def ring(R0,n=240): return [(R0*math.cos(i*2*math.pi/n),R0*math.sin(i*2*math.pi/n)) for i in range(n)]
ALL=[(-2,-2),(2,-2),(2,2),(-2,2)]
def dreh(p,a,tx=0,ty=0): c,s=math.cos(a),math.sin(a); return [(x*c-y*s+tx,x*s+y*c+ty) for x,y in p]
def grid(name,G,R=1.6): np.stack(G).astype(np.float32).tofile(D+name); return f'grid {D}{name} {len(G)} {G[0].shape[0]} {R}'
SONNE='sun -.62 .66 1.05 .15 1.10 1.04 .985'; HIMMEL='sky .30 .20 .21 .54 .46 .47'
def mats(cols,tr=0): return ['mat %f %f %f %f'%(*(hx(c) if isinstance(c,str) else c),tr) for c in cols]

def faltblatt(ax,ay):
    """Himmel oder Hoelle ueber die Lage der Klappenspitze (ax, ay) gefuehrt; 1,1 = flach, 0,0 = ganz geschlossen"""
    z=math.sqrt(max(1e-9,2-ax*ax-ay*ay)); a=[ax,ay,z]
    f=lambda u:math.atan2(z,u)-math.acos(min(1,1/math.hypot(u,z))); m1,m2=f(ax),f(ay)
    M1=[math.cos(m1),0,math.sin(m1)];M2=[0,math.cos(m2),math.sin(m2)];O=[0,0,0]
    n=cr(sub(M1,a),sub(M2,a));l=math.sqrt(sum(v*v for v in n));n=[v/l for v in n];d=sum(a[i]*n[i] for i in range(3));O2=[2*d*v for v in n]
    T=[]
    for q,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        g=lambda v:[v[0]*sx,v[1]*sy,v[2]]; w=sx*sy>0
        for p,qv,r,k,e in [(O,M1,a,'i1',(0,0,0)),(O,a,M2,'i2',(0,0,0)),(O2,a,M1,'o1',(0,1,0)),(O2,M2,a,'o2',(0,0,1))]:
            T.append(((g(p),g(qv),g(r)) if w else (g(p),g(r),g(qv)),k,e if w else (e[0],e[2],e[1]),q))
    return T,a,O2,min(M1[0],M2[1],ax,ay,O2[0],O2[1])
