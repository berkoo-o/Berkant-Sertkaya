import math
from shapely.geometry import *
from shapely.ops import unary_union as U
from shapely import affinity as A
def C(x,y,r): return Point(x,y).buffer(r,quad_segs=48)
def El(x,y,a,b,rot=0): return A.rotate(A.scale(C(x,y,1),a,b),rot,origin=(x,y))
def P(*p): return Polygon(p)
def cap(x1,y1,x2,y2,w): return LineString([(x1,y1),(x2,y2)]).buffer(w/2,quad_segs=32)
def bar(x1,y1,x2,y2,w,r=6): return rnd(LineString([(x1,y1),(x2,y2)]).buffer(w/2,cap_style=2),r)
def rnd(g,r,ri=None):
    ri=r if ri is None else ri
    g=g.buffer(-r,quad_segs=24).buffer(r,quad_segs=24)
    return g.buffer(ri,quad_segs=24).buffer(-ri,quad_segs=24)
def bez(p0,p1,p2,p3=None,n=60):
    o=[]
    for i in range(n+1):
        t=i/n;u=1-t
        if p3 is None: o.append((u*u*p0[0]+2*u*t*p1[0]+t*t*p2[0],u*u*p0[1]+2*u*t*p1[1]+t*t*p2[1]))
        else: o.append(tuple(u**3*p0[k]+3*u*u*t*p1[k]+3*u*t*t*p2[k]+t**3*p3[k] for k in(0,1)))
    return o
def mir(g,cx=500): return A.scale(g,-1,1,origin=(cx,0))
def refl(g,p,a): # spiegeln an Gerade durch p mit Winkel a (Grad)
    g=A.rotate(g,-a,origin=p); g=A.scale(g,1,-1,origin=p); return A.rotate(g,a,origin=p)
def polys(g):
    if g.is_empty: return []
    return [x for x in getattr(g,'geoms',[g]) if x.geom_type=='Polygon' and x.area>1]
def path(g):
    d=''
    for p in polys(g):
        for r in [p.exterior,*p.interiors]:
            c=list(r.simplify(.03).coords)[:-1]
            d+='M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in c)+'Z'
    return d
def fit(g,size=900,cx=500,cy=500):
    a,b,c,d=g.bounds; s=size/max(c-a,d-b)
    f=lambda h:A.translate(A.scale(h,s,s,origin=((a+c)/2,(b+d)/2)),cx-(a+c)/2,cy-(b+d)/2)
    return f
def svg(layers,vb=1000,bg=None):
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb} {vb}">'
    if bg: s+=f'<rect width="{vb}" height="{vb}" fill="{bg}"/>'
    for g,c in layers: s+=f'<path fill="{c}" fill-rule="evenodd" d="{path(g)}"/>'
    return s+'</svg>'
