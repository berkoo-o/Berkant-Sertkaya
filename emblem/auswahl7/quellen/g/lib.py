import numpy as np, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity as A
pi=math.pi
def poly(p): return Polygon([tuple(x) for x in p]).buffer(0)
def disc(x,y,r,ry=None):
    a=np.linspace(0,2*pi,900,endpoint=False); ry=ry or r
    return poly(np.c_[x+r*np.cos(a),y+ry*np.sin(a)])
def path(g,nd=2):
    d=''
    gs=[g] if g.geom_type=='Polygon' else [q for q in getattr(g,'geoms',[]) if q.geom_type=='Polygon']
    for q in gs:
        for r in [q.exterior,*q.interiors]:
            c=list(r.coords)[:-1]; d+='M'+'L'.join(f'{x:.{nd}f} {y:.{nd}f}' for x,y in c)+'Z'
    return d
def fit(g,size=900,c=500):
    a,b,x,y=g.bounds; s=size/max(x-a,y-b)
    g=A.translate(g,-(a+x)/2,-(b+y)/2); return A.translate(A.scale(g,s,s,origin=(0,0)),c,c)
def svg(g,name,col='#000',bg=None,vb=1000):
    open(name,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {vb} {vb}">'+(f'<rect width="{vb}" height="{vb}" fill="{bg}"/>' if bg else '')+f'<path fill="{col}" fill-rule="evenodd" d="{path(g)}"/></svg>')
def almond(W,H,n=400,tip=0.0,pw=1.0):
    """geschlossene Mandel als Funktion t in 0..1, start links, oben entlang nach rechts, unten zurueck"""
    R=(W*W+H*H)/(2*H); th=math.asin(W/R)
    def f(t):
        t=t%1
        if t<.5: a=-th+2*th*(t*2); return (R*math.sin(a), -(R*math.cos(a)-(R-H)))
        a=th-2*th*((t-.5)*2); return (R*math.sin(a), (R*math.cos(a)-(R-H)))
    return f
def ell(W,H,ph=.5):
    return lambda t:(W*math.cos(2*pi*(t+ph)),H*math.sin(2*pi*(t+ph)))
def sweep(g,D):
    """Koerper: g nach unten gezogen"""
    ps=[]
    for q in ([g] if g.geom_type=='Polygon' else g.geoms):
        c=list(q.exterior.coords)
        for (a,b),(x,y) in zip(c,c[1:]):
            if abs(a-x)>1e-6: ps.append(Polygon([(a,b),(x,y),(x,y+D),(a,b+D)]).buffer(.05))
        ps.append(q); 
    return U(ps).buffer(.05).buffer(-.1)
def hatch(g,step,w,ang=90,off=0):
    a,b,x,y=g.bounds; c=((a+x)/2,(b+y)/2); L=max(x-a,y-b)*1.5
    ls=[box(c[0]-L,c[1]+k*step+off,c[0]+L,c[1]+k*step+off+w) for k in range(-int(L/step)-1,int(L/step)+2)]
    return g.intersection(A.rotate(U(ls),ang,origin=c))
def clean(g,r=4):
    return g.buffer(-r).buffer(2*r).buffer(-r)
