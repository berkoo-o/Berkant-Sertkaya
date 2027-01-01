from lib import *
import a2,g2
from shapely.ops import unary_union
op=lambda g:g.buffer(8.6,quad_segs=16).buffer(-17.2,quad_segs=16).buffer(8.6,quad_segs=16)
A=op(fit(a2.ink(*a2.build(sx=310,edge=110,w=60,yl=228,rl=102,pn=2.7,lean=1.42),60,22)))
k=dict(g2.V['h7']);k.update(w=43,g=26,run=.95,lh=(.42,.42),tail=((0,0),(-190,500)),cut=138)
H=op(fit(affinity.scale(g2.make(**k),-1,1,origin=(0,0))))
def prof(g,f,fg,bg,R=430,c=(540,520),dx=0,dy=0,s_=None):
    # kleinster umschliessender Kreis -> R
    import shapely
    if s_: q=affinity.translate(affinity.scale(g,s_,s_,origin=(500,500)),40,-20); print('Radius',max(math.hypot(x-540,y-520) for p in getattr(q,'geoms',[q]) for x,y in p.exterior.coords)); svg(q,f,fg,1080,bg); return
    m=shapely.minimum_bounding_circle(g); r=math.sqrt(m.area/pi); s=R/r; q=affinity.scale(g,s,s,origin=(m.centroid.x,m.centroid.y)); q=affinity.translate(q,c[0]-m.centroid.x+dx,c[1]-m.centroid.y+dy)
    svg(q,f,fg,1080,bg)
def check(g,n):
    # duennste Linie / Luecke
    def lw(x):
        a,b=2,80
        for _ in range(12):
            m=(a+b)/2; o=x.buffer(-m/2).buffer(m/2+1.); 
            if max([p.area for p in getattr(x.difference(o),'geoms',[x.difference(o)])]+[0])>12: b=m
            else: a=m
        return a
    box_=box(-50,-50,1050,1050).difference(g)
    print(n,'Linie',round(lw(g),1),'Luecke',round(lw(box_),1),'Teile',len(getattr(g,'geoms',[g])),'bounds',[round(v) for v in g.bounds],'Schwerpunkt',round(g.centroid.x),round(g.centroid.y))
G0=[]
check(A,'A');check(H,'H')
import sys
o=[('1',H),('2',A)] if len(sys.argv)>1 else [('1',A),('2',H)]
for n,g in o:
    svg(g.simplify(.08),f'{n}.svg')
    if g is H: prof(g,f'{n}_profil.svg','#E01E2B','#F6EFE2',s_=.862)
    else: prof(g,f'{n}_profil.svg','#F6EFE2','#E01E2B',R=428)
