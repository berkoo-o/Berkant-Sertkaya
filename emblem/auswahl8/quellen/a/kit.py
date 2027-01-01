import math, numpy as np
from shapely.geometry import *
from shapely.ops import unary_union as U
from shapely import affinity as A
RES=48
def disc(x,y,r): return Point(x,y).buffer(r,quad_segs=RES)
def ell(x,y,a,b): return A.scale(disc(x,y,1),a,b,origin=(x,y))
def rr(x0,y0,x1,y1,r): 
    r=min(r,(x1-x0)/2-.01,(y1-y0)/2-.01); return box(x0+r,y0+r,x1-r,y1-r).buffer(r,quad_segs=RES)
def rnd(g,r): return g.buffer(-r,quad_segs=RES).buffer(2*r,quad_segs=RES).buffer(-r,quad_segs=RES)
def ro(g,r): return g.buffer(-r,quad_segs=RES).buffer(r,quad_segs=RES)
def ri(g,r): return g.buffer(r,quad_segs=RES).buffer(-r,quad_segs=RES)
def line(p,w,cap='round'): return LineString(p).buffer(w/2,quad_segs=RES,cap_style=cap,join_style='round')
def spline(P,closed=False,n=60):
    # zentripetaler Catmull-Rom
    P=[np.array(p,float) for p in P]
    Q=[P[-1]]+P+[P[0],P[1]] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]
    o=[]
    for i in range(len(Q)-3):
        p0,p1,p2,p3=Q[i:i+4]; t0=0; t1=t0+np.linalg.norm(p1-p0)**.5; t2=t1+np.linalg.norm(p2-p1)**.5; t3=t2+np.linalg.norm(p3-p2)**.5
        for t in np.linspace(t1,t2,n,endpoint=False):
            a1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1;a2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2;a3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
            b1=(t2-t)/(t2-t0)*a1+(t-t0)/(t2-t0)*a2;b2=(t3-t)/(t3-t1)*a2+(t-t1)/(t3-t1)*a3
            o.append((t2-t)/(t2-t1)*b1+(t-t1)/(t2-t1)*b2)
    if not closed:o.append(P[-1])
    return o
def bez(*c,n=60):
    o=[]
    for (a,b,c1,d) in c:
        a,b,c1,d=map(lambda q:np.array(q,float),(a,b,c1,d))
        for t in np.linspace(0,1,n): o.append((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c1+t**3*d)
    return o
def almond(cx,cy,w,h):
    # Schnitt zweier Kreise, Breite w Hoehe h
    r=(w*w/4+h*h/4)/h; return Point(cx,cy+r-h/2).buffer(r,quad_segs=200).intersection(Point(cx,cy-r+h/2).buffer(r,quad_segs=200))
def fit(g,size=900):
    a,b,c,d=g.bounds; s=size/max(c-a,d-b); g=A.translate(g,-(a+c)/2,-(b+d)/2); g=A.scale(g,s,s,origin=(0,0)); return A.translate(g,500,500),s
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in getattr(g,'geoms',[]) if p.geom_type=='Polygon']
def path(g):
    s=''
    for p in polys(g):
        for r in [p.exterior,*p.interiors]:
            c=list(r.simplify(.006).coords)[:-1]; s+='M'+'L'.join(f'{x:.3f} {y:.3f}' for x,y in c)+'Z'
    return s
def svg(g): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000"><path fill="#000" fill-rule="evenodd" d="{path(g)}"/></svg>'
def turtle(x,y,h,*seg):
    # seg: ('l',laenge) | ('a',radius,winkel) winkel>0 = im Uhrzeigersinn auf dem Bild
    P=[(x,y)]; h=math.radians(h)
    for s in seg:
        if s[0]=='l': x+=s[1]*math.cos(h);y+=s[1]*math.sin(h);P.append((x,y))
        else:
            r,a=s[1],math.radians(s[2]); sg=1 if a>0 else -1; cx=x-sg*r*math.sin(h); cy=y+sg*r*math.cos(h); n=max(8,int(abs(a)*60))
            for i in range(1,n+1):
                hh=h+a*i/n; P.append((cx+sg*r*math.sin(hh),cy-sg*r*math.cos(hh)))
            x,y=P[-1]; h+=a
    return P
