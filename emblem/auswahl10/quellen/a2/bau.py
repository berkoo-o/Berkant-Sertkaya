"""Baut 1.svg, 1_profil.svg, 2.svg, 2_profil.svg. Jeder Strich: Mittellinie (geglaettete Catmull-Rom-Kurve) + Breite nach Laenge -> gefuellter Umriss mit schraeg abgesetzten Filzstift-Enden."""
import math, os, numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
from strich import kurve, teile, dicht, DK, RT, CR
HIER=os.path.dirname(os.path.abspath(__file__))
def glatt(A,s):
    n=int(3*s); k=np.exp(-.5*(np.arange(-n,n+1)/s)**2); k/=k.sum()
    A=np.asarray(A,float); B=A if A.ndim==2 else A[:,None]
    v=2*B[0]-B[n:0:-1]; h=2*B[-1]-B[-2:-n-2:-1]; Q=np.vstack([v,B,h]); R=np.c_[tuple(np.convolve(Q[:,j],k,'valid') for j in range(B.shape[1]))]
    return R if A.ndim==2 else R[:,0]
def strich(P,W,a=.27,b=.27,bauch=.09,r=17,weich=44):
    C=kurve(P,400); D=np.linalg.norm(np.diff(C,axis=0),axis=1).sum(); ds=D/399
    C=glatt(C,min(weich/ds,60)); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    t=np.linspace(0,1,400); w=glatt(np.interp(t,np.linspace(0,1,len(W)),W),45); s=t*D; q=min(130,D*.45)
    f0=.5*(1+np.cos(np.pi*np.clip(s/q,0,1))); f1=f0[::-1]      # Schraege der Enden laeuft weich in die Kanten aus
    sch=lambda z:(z*w/2*(-a*f0+b*f1))[:,None]*T
    L=C+N*w[:,None]/2+sch(1); R=C-N*w[:,None]/2+sch(-1); v=np.linspace(-1,1,41)[1:-1]
    k0=[C[0]+N[0]*w[0]/2*x+T[0]*w[0]*(-a*x/2-bauch*(1-x*x)) for x in v]; k1=[C[-1]+N[-1]*w[-1]/2*x+T[-1]*w[-1]*(b*x/2+bauch*(1-x*x)) for x in v]
    g=Polygon(np.vstack([k0,L,k1[::-1],R[::-1]])).buffer(0)
    return g.buffer(-r,quad_segs=24).buffer(2*r,quad_segs=24).buffer(-r,quad_segs=24)
def pfad(g):
    o=''
    for p in teile(g):
        x=p.exterior; m=int(x.length/5); q=np.array([x.interpolate(x.length*i/m).coords[0] for i in range(m)])
        o+='M%.1f %.1f'%tuple(q[0])
        for i in range(m):
            A,B,C,D=q[i-1],q[i],q[(i+1)%m],q[(i+2)%m]; o+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(*(B+(C-A)/6),*(C-(D-B)/6),*C)
        o+='Z'
    return o
def svg(g,f,vg,bg=None):
    open(os.path.join(HIER,f),'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">'+(f'<rect width="1080" height="1080" fill="{bg}"/>' if bg else '')+f'<path fill="{vg}" d="{pfad(g)}"/></svg>')
def setze(S,R,cx=540,cy=540,m=.5):
    """umschliessender Kreis auf Radius R, Mitte zwischen Kreismitte und Schwerpunkt (m), bleibt innerhalb von 400 um die Bildmitte"""
    g=unary_union(S); k=R/shapely.minimum_bounding_radius(g); g=affinity.scale(g,k,k,origin=(0,0))
    c=shapely.minimum_bounding_circle(g).centroid; z=g.centroid; return affinity.translate(g,cx-(c.x*(1-m)+z.x*m),cy-(c.y*(1-m)+z.y*m))
def rot(S,a): return [affinity.rotate(s,a,origin=(540,540)) for s in S]
def nachruecker(w=100):
    """fuenf Striche nebeneinander; der mittlere hoert frueh auf, die beiden rechten schwenken in den frei gewordenen Platz"""
    return [strich([(340,150),(570,136),(800,152)],[w-6,w+14,w-8]),
     strich([(170,350),(400,334),(640,336),(880,354)],[w-2,w+18,w+16,w-6]),
     strich([(70,555),(225,547),(385,558)],[w+12,w+26,w+6]),
     strich([(165,764),(330,768),(490,712),(630,590),(800,530),(1110,536)],[w,w+18,w+20,w+16,w+20,w-2]),
     strich([(430,980),(565,966),(705,880),(835,784),(975,738)],[w-6,w+14,w+16,w+10,w-8])]
def umlenker(aL=0,turn=-64,w=122,p=210,naht=158,r=125,joint=10):
    """zwei Schraffurfelder stossen an einer unsichtbaren Kante zusammen; nur ein Strich geht hindurch und biegt mit"""
    L=[(215,0),(345,335),(500,545),(0,325)]; J=2
    d=lambda x:np.array([math.cos(math.radians(x)),math.sin(math.radians(x))]); d1,d2=d(aL),d(aL+turn); n1,n2=np.array([-d1[1],d1[0]]),np.array([-d2[1],d2[0]])
    t=math.tan(math.radians(turn/2)); O=np.array([540,540.]); o=[]
    for i,(l,q) in enumerate(L):
        k=(i-J)*p
        if i==J: v=w+joint; o.append(strich([O-d1*l,O-d1*(l*.55+r*.5),O-d1*r,O+(d2-d1)*r*.27,O+d2*r,O+d2*(q*.55+r*.5),O+d2*q],[v-4,v+12,v+14,v+12,v+14,v+14,v-6],weich=40)); continue
        if l: b=O+n1*k-d1*(k*t+naht/2); A=b-d1*l; o.append(strich([A,(A+b)/2-n1*6,b],[w-4,w+14,w-2]))
        if q: A=O+n2*k+d2*(k*t+naht/2); b=A+d2*q; o.append(strich([A,(A+b)/2-n2*6,b],[w-2,w+14,w-6]))
    return o
if __name__=='__main__':
    for n,S,R,cy in ((1,rot(nachruecker(),-104),375,525),(2,rot(umlenker(),-7),382,524)):
        g=setze(S,R*1.12); svg(g,f'{n}.svg',DK); h=setze(S,R,540,cy); svg(h,f'{n}_profil.svg',CR,RT)
        P=np.vstack([np.array(x.exterior.coords) for x in teile(h)]); print(n,len(teile(g)),'Teile, Luecke',round(dicht(teile(g))),'/ Profil',round(dicht(teile(h))),'groesster Abstand zur Mitte',round(np.hypot(*(P-540).T).max()),'Rand gross',[round(v) for v in g.bounds])
