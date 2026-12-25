import numpy as np
from shapely.geometry import *
from shapely.ops import unary_union as U
from shapely import affinity as AF
pi=np.pi
def ell(cx,cy,a,b=None,n=180):
    b=b or a; t=np.linspace(0,2*pi,2*n,endpoint=False); return Polygon(np.c_[cx+a*np.cos(t),cy+b*np.sin(t)])
def band(x,y,w,cap='butt'):
    """Strich um Kurve; w Zahl oder Feld (Gesamtbreite)"""
    x=np.asarray(x,float);y=np.asarray(y,float);w=np.broadcast_to(w,x.shape)
    dx=np.gradient(x);dy=np.gradient(y);l=np.hypot(dx,dy);nx,ny=-dy/l,dx/l
    a=np.c_[x+nx*w/2,y+ny*w/2];b=np.c_[x-nx*w/2,y-ny*w/2]
    return Polygon(np.r_[a,b[::-1]]).buffer(0)
def under(x,ylo,yhi): return Polygon(np.r_[np.c_[x,ylo],np.c_[x,yhi][::-1]]).buffer(0)
def rund(g,r): return g.buffer(-r).buffer(2*r).buffer(-r)
def path(g):
    s=''
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        if p.geom_type!='Polygon' or p.area<1: continue
        for r in [p.exterior,*p.interiors]:
            s+='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in r.simplify(.04).coords[:-1])+'Z'
    return s
def svg(g,fn,vb='0 0 1000 1000',col='#000',bg=None,wh=(1000,1000)):
    b=f'<rect width="{wh[0]}" height="{wh[1]}" fill="{bg}"/>' if bg else ''
    open(fn,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}">{b}<path fill="{col}" fill-rule="evenodd" d="{path(g)}"/></svg>')
def fit(g,s=900,c=(500,500)):
    a,b,cc,d=g.bounds;k=s/max(cc-a,d-b);g=AF.scale(g,k,k,origin=(0,0));a,b,cc,d=g.bounds
    return AF.translate(g,c[0]-(a+cc)/2,c[1]-(b+d)/2)
