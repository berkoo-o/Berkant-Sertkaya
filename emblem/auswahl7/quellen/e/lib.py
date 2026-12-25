import math, numpy as np
from shapely.geometry import Polygon, Point, LineString, box, MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity as A
Q=64
def rad(a): return a*math.pi/180
def P(r,a,c=(0,0)): return (c[0]+r*math.cos(rad(a)), c[1]-r*math.sin(rad(a)))   # a mathematisch, y nach unten
def disc(r,c=(0,0)): return Point(*c).buffer(r,Q)
def wedge(a0,a1,R=3000,c=(0,0)):
    n=max(2,int(abs(a1-a0)/3)+1); return Polygon([c]+[P(R,a0+(a1-a0)*i/n,c) for i in range(n+1)])
def seg(ri,ro,a0,a1,gap=0,c=(0,0),ci=None,co=None,rr=0):
    # Stufe mit parallelen Fugen: Keil um halbe Fuge nach innen versetzt
    w=wedge(a0,a1,c=c).buffer(-gap/2,join_style=2)
    s=disc(ro,co or c).difference(disc(ri,ci or c)).intersection(w)
    return rund(s,rr) if rr else s
def rund(s,r): return s.buffer(-r,join_style=2).buffer(r,Q//2)
def linse(w,h,ho=None,c=(0,0),pts=False):
    # Mandel aus zwei Kreisboegen, Breite w, Hoehe oben h, unten ho
    ho=h if ho is None else ho
    def cap(h,s):
        R=(w*w/4+h*h)/(2*h); return disc_big(R,(c[0],c[1]+s*(R-h)))
    return cap(h,1).intersection(cap(ho,-1)) if False else U([cap(h,1).intersection(box(c[0]-w,c[1]-h-9,c[0]+w,c[1])),cap(ho,-1).intersection(box(c[0]-w,c[1],c[0]+w,c[1]+ho+9))])
def disc_big(r,c): return Point(*c).buffer(r,256)
def polys(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>20]
def path(g):
    d=''
    for p in polys(g):
        for r in [p.exterior,*p.interiors]:
            d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z'
    return d
def fit(g,size=900,box_=1000,cx=None,cy=None):
    a,b,c,d=g.bounds; s=size/max(c-a,d-b); g=A.scale(g,s,s,origin=(0,0)); a,b,c,d=g.bounds
    return A.translate(g,box_/2-(a+c)/2,box_/2-(b+d)/2)
def svg(g,f,fill='#000',vb=1000,extra=''):
    open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb} {vb}">{extra}<path fill="{fill}" fill-rule="evenodd" d="{path(g)}"/></svg>')
