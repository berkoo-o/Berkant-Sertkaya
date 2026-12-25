import numpy as np, math, json, subprocess
from shapely.geometry import *
from shapely.ops import unary_union
from shapely import affinity
pi=math.pi
def cr(P,n=24,closed=False):
    "zentripetale Catmull-Rom"
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(len(P)-1):
        p=Q[i:i+4]; t=[0]
        for k in range(3): t.append(t[-1]+max(np.linalg.norm(p[k+1]-p[k]),1e-6)**.5)
        for x in np.linspace(t[1],t[2],n,endpoint=False):
            A=[(t[k+1]-x)/(t[k+1]-t[k])*p[k]+(x-t[k])/(t[k+1]-t[k])*p[k+1] for k in range(3)]
            B=[(t[k+2]-x)/(t[k+2]-t[k])*A[k]+(x-t[k])/(t[k+2]-t[k])*A[k+1] for k in range(2)]
            out.append((t[2]-x)/(t[2]-t[1])*B[0]+(x-t[1])/(t[2]-t[1])*B[1])
    out.append(P[-1]); return np.array(out)
def bez(*p,n=60):
    t=np.linspace(0,1,n)[:,None]; p=[np.array(q,float) for q in p]
    return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def arc(cx,cy,r,a,b,n=80,ry=None):
    t=np.radians(np.linspace(a,b,n)); return np.c_[cx+r*np.cos(t),cy+(ry or r)*np.sin(t)]
def st(P,w,cap='round'): return LineString(P).buffer(w/2,cap_style=cap,quad_segs=24,join_style='round')
def vst(P,W):
    "Linie mit wechselnder Staerke W (Array), glatt"
    P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]; W=np.asarray(W)[:,None]/2
    A=P+N*W;B=P-N*W; q=[Polygon([A[i],A[i+1],B[i+1],B[i]]).convex_hull for i in range(len(P)-1)]
    q+=[Point(P[i]).buffer(W[i,0],quad_segs=16) for i in range(0,len(P),1)]
    return unary_union(q)
def over(a,b,g,b_w=None):
    "a liegt ueber b: Luecke g"
    return unary_union([a,b.difference(a.buffer(g))])
def dpath(g):
    o=[]
    for p in ([g] if g.geom_type=='Polygon' else g.geoms):
        if p.geom_type!='Polygon': continue
        for r in [p.exterior,*p.interiors]: o.append('M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z')
    return ''.join(o)
def svg(g,f,fill='#000',vb=1000,bg=None):
    open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb} {vb}">'+(f'<rect width="{vb}" height="{vb}" fill="{bg}"/>' if bg else '')+f'<path fill="{fill}" fill-rule="evenodd" d="{dpath(g)}"/></svg>')
def fit(g,s=900,c=500):
    a,b,x,y=g.bounds; k=s/max(x-a,y-b); return affinity.translate(affinity.scale(g,k,k,origin=((a+x)/2,(b+y)/2)),c-(a+x)/2,c-(b+y)/2)
