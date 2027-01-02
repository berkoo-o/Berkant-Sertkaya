import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
DK,RT,CR='#14110F','#E01E2B','#F6EFE2'
def kurve(P,n=160):
    """Catmull-Rom (zentripetal) durch P, gleichmaessig nach Laenge abgetastet"""
    P=np.array(P,float)
    if len(P)==2: Q=P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    else:
        P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); Q=[]
        for i in range(1,len(P)-2):
            p0,p1,p2,p3=P[i-1:i+3]; t=np.cumsum([0]+[np.linalg.norm(b-a)**.5 for a,b in((p0,p1),(p1,p2),(p2,p3))])
            u=np.linspace(t[1],t[2],80)[:,None]
            A1=(t[1]-u)/(t[1]-t[0])*p0+(u-t[0])/(t[1]-t[0])*p1; A2=(t[2]-u)/(t[2]-t[1])*p1+(u-t[1])/(t[2]-t[1])*p2; A3=(t[3]-u)/(t[3]-t[2])*p2+(u-t[2])/(t[3]-t[2])*p3
            B1=(t[2]-u)/(t[2]-t[0])*A1+(u-t[0])/(t[2]-t[0])*A2; B2=(t[3]-u)/(t[3]-t[1])*A2+(u-t[1])/(t[3]-t[1])*A3
            Q.append((t[2]-u)/(t[2]-t[1])*B1+(u-t[1])/(t[2]-t[1])*B2)
        Q=np.vstack(Q)
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; k=np.r_[True,np.diff(d)>1e-6]; Q,d=Q[k],d[k]
    s=np.linspace(0,d[-1],n); return np.c_[np.interp(s,d,Q[:,0]),np.interp(s,d,Q[:,1])]
def strich(P,W,a=.25,b=.25,ba=.10,bb=.10,r=13):
    """P Mittellinie, W Breiten entlang der Laenge, a/b Schraege der Enden (Filzstiftkante), ba/bb Bauch der Enden, r Eckenrundung"""
    C=kurve(P); n=len(C); T=np.gradient(C,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    t=np.linspace(0,1,n); W=np.atleast_1d(W); x=np.linspace(0,1,len(W))
    w=np.interp(t,x,W) if len(W)<3 else kurve(np.c_[x*1000,W],400)[:,1][np.clip((t*399).astype(int),0,399)]
    if len(W)>=3: w=np.convolve(np.pad(w,8,'edge'),np.ones(17)/17,'valid')
    L=C+N*w[:,None]/2; R=C-N*w[:,None]/2; v=np.linspace(-1,1,25)
    def kappe(i,s,z,bu): # von R nach L
        return [C[i]+N[i]*w[i]/2*q+s*T[i]*(z*w[i]/2*q+bu*w[i]*(1-q*q)) for q in v]
    k0=kappe(0,-1,a,ba); k1=kappe(-1,1,b,bb)
    def rand(S,i0,i1,q): # Seitenrand, der sauber an die schraegen Enden anschliesst
        lo=np.dot(k0[24 if q>0 else 0]-C[0],T[0]); hi=np.dot(k1[24 if q>0 else 0]-C[-1],T[-1])
        return [p for p in S if np.dot(p-C[0],T[0])>lo+1 or np.linalg.norm(p-C[0])>w[0]*1.2 if np.dot(p-C[-1],T[-1])<hi-1 or np.linalg.norm(p-C[-1])>w[-1]*1.2]
    g=Polygon(np.vstack([k0,rand(L,0,0,1),k1[::-1],rand(R,0,0,-1)[::-1]])).buffer(0)
    return g.buffer(-r).buffer(2*r).buffer(-r)
def teile(g): return [x for x in (g.geoms if hasattr(g,'geoms') else [g]) if not x.is_empty]
def pfad(g):
    s=''
    for p in teile(g):
        for ring in [p.exterior,*p.interiors]:
            L=ring.length; m=max(24,int(L/9)); q=np.array([ring.interpolate(L*i/m).coords[0] for i in range(m)])
            s+='M%.1f %.1f'%tuple(q[0])
            for i in range(m):
                a,b,c,d=q[i-1],q[i],q[(i+1)%m],q[(i+2)%m]; s+='C%.1f %.1f %.1f %.1f %.1f %.1f'%(*(b+(c-a)/6),*(c-(d-b)/6),*c)
            s+='Z'
    return s
def svg(g,f,vg=DK,bg=None,sz=1080):
    open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="{sz}" height="{sz}">'+(f'<rect width="1080" height="1080" fill="{bg}"/>' if bg else '')+f'<path fill="{vg}" d="{pfad(g)}"/></svg>')
def mitte(g,R,cx=540,cy=540,schwer=.5):
    """in Kreis mit Radius R setzen (kleinster umschliessender Kreis), zum Schwerpunkt hin gemischt"""
    import shapely
    c=shapely.minimum_bounding_circle(g).centroid; rr=shapely.minimum_bounding_radius(g); s=R/rr
    g=affinity.translate(g,cx-c.x,cy-c.y); return affinity.scale(g,s,s,origin=(cx,cy))
def dicht(S):
    """kleinster Abstand zwischen getrennten Strichen"""
    return min((a.distance(b) for i,a in enumerate(S) for b in S[:i]),default=0)
