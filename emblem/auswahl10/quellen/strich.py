import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString
from shapely.ops import unary_union
from shapely import affinity
def kurve(P,n=60):
    """Catmull-Rom (zentripetal) durch P; lange Punktlisten (aus bez) werden nur neu abgetastet"""
    if len(P)>40:
        C=np.array(P,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; g=np.linspace(0,s[-1],max(int(s[-1]/4),20))
        return np.c_[np.interp(g,s,C[:,0]),np.interp(g,s,C[:,1])]
    P=np.array(P,float); 
    if len(P)==2: P=np.array([P[0],(P[0]+P[1])/2,P[1]])
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        p=Q[i-1:i+3]; t=[0]
        for a,b in zip(p,p[1:]): t.append(t[-1]+max(np.linalg.norm(b-a),1e-6)**.5)
        u=np.linspace(t[1],t[2],n,endpoint=False)[:,None]
        L=lambda a,b,ta,tb:(tb-u)/(tb-ta)*a+(u-ta)/(tb-ta)*b
        A1,A2,A3=L(p[0],p[1],t[0],t[1]),L(p[1],p[2],t[1],t[2]),L(p[2],p[3],t[2],t[3])
        B1,B2=L(A1,A2,t[0],t[2]),L(A2,A3,t[1],t[3]); out.append(L(B1,B2,t[1],t[2]))
    out.append(P[-1:]); C=np.vstack(out)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(C,axis=0).T))]; m=max(int(s[-1]/4),20); g=np.linspace(0,s[-1],m)
    return np.c_[np.interp(g,s,C[:,0]),np.interp(g,s,C[:,1])]
def strich(P,W,schnitt=(18,-14),r=10):
    """P Stuetzpunkte, W [(t,Breite)..], schnitt = Schraege der Enden in Grad, r = Eckenrundung"""
    C=kurve(P); d=np.gradient(C,axis=0); d/=np.hypot(*d.T)[:,None]; N=np.c_[-d[:,1],d[:,0]]
    W=sorted(W); t=np.linspace(0,1,len(C)); x=[a for a,_ in W]; y=[b for _,b in W]
    k=np.interp(t,x,y); # weich
    kk=max(3,len(C)//3)|1; pad=np.pad(k,kk//2,mode='edge'); k=np.convolve(pad,np.hanning(kk+2)[1:-1]/np.hanning(kk+2)[1:-1].sum(),'valid')
    h=k/2; segs=[]
    L,R=C+N*h[:,None],C-N*h[:,None]
    for i in range(len(C)-1):
        q=Polygon([L[i],L[i+1],R[i+1],R[i]]); segs.append(q if q.is_valid else q.convex_hull)
        segs.append(LineString([C[i],C[i+1]]).buffer(min(h[i],h[i+1])*.0+.5))
    # Gelenke gegen Luecken in engen Kurven
    from shapely.geometry import Point
    e=int(max(h)/4)+2
    segs+= [Point(*C[i]).buffer(h[i]*.995,quad_segs=24) for i in range(e,len(C)-e,3) if i*4>h[i] and (len(C)-i)*4>h[i]+4]
    # schraege Enden
    for s,i,sg in((schnitt[0],0,-1),(schnitt[1],-1,1)):
        a=np.tan(np.radians(s))*h[i]; v=d[i]*sg
        segs.append(Polygon([L[i],L[i]+v*(abs(a)+a),R[i]+v*(abs(a)-a),R[i]]).buffer(.3))
    g=unary_union(segs).buffer(.6).buffer(-.6)
    return g.buffer(-r).buffer(2*r).buffer(-r)
def unter(a,b,l=46): return a.difference(b.buffer(l,join_style=2))
def pfad(g):
    g=[g] if g.geom_type=='Polygon' else [q for q in g.geoms if q.geom_type=='Polygon' and q.area>300]
    s=''
    for q in g:
        q=q.simplify(.12)
        for ring in [q.exterior,*q.interiors]:
            c=list(ring.coords)[:-1]; s+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in c)+'Z'
    return s
def mitte(g,R=None,c=(540,540)):
    """setzt g in die Mitte des kleinsten Umkreises bzw. skaliert auf Radius R"""
    from shapely import minimum_bounding_circle
    k=minimum_bounding_circle(g); r=np.sqrt(k.area/np.pi); m=k.centroid
    g=affinity.translate(g,c[0]-m.x,c[1]-m.y)
    if R: g=affinity.scale(g,R/r,R/r,origin=c)
    return g
def setze(g,R,mix=.35,c=(540,540)):
    """Mitte = Mischung aus Umkreismitte und Schwerpunkt, aeusserster Punkt genau auf Radius R"""
    from shapely import minimum_bounding_circle
    k=minimum_bounding_circle(g).centroid; s=g.centroid; mx,my=k.x*(1-mix)+s.x*mix,k.y*(1-mix)+s.y*mix
    P=np.vstack([np.array(q.exterior.coords) for q in getattr(g,'geoms',[g])]); r=np.hypot(P[:,0]-mx,P[:,1]-my).max()
    g=affinity.translate(g,c[0]-mx,c[1]-my); return affinity.scale(g,R/r,R/r,origin=c)
def svg(f,g,farbe='#14110F',grund=None):
    open(f,'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">'+(f'<rect width="1080" height="1080" fill="{grund}"/>' if grund else '')+f'<path fill="{farbe}" fill-rule="evenodd" d="{pfad(g)}"/></svg>')

def bez(*P):
    """Folge kubischer Beziers: p0,c1,c2,p3,c4,c5,p6 ..."""
    P=np.array(P,float); out=[]; t=np.linspace(0,1,160)[:,None]
    for i in range(0,len(P)-1,3):
        a,b,c,d=P[i:i+4]; out.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d)
    return np.vstack([out[0]]+[o[1:] for o in out[1:]])
