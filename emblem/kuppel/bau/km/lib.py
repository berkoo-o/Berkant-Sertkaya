import math,os,sys
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/emblem/p/ka')
from pfad import ring as bez
from shapely.geometry import Polygon,LineString,box,Point
from shapely.ops import unary_union as U
from shapely import affinity
R,RB,H,B,S,HF='#E01E2B','#F0303C','#F6EFE0','#12304A','#EBDDC0','#E9CB94'
Q=64; W=Path=None
D_=os.path.dirname(os.path.abspath(__file__))
def parts(g): return [p for p in getattr(g,'geoms',[g]) if p.geom_type=='Polygon' and p.area>1]
def pf(g): return ''.join(bez(p.exterior.coords)+''.join(bez(i.coords) for i in p.interiors) for p in parts(g))
def save(d,n,bg,L):
    os.makedirs(f'{D_}/{d}',exist_ok=True)
    open(f'{D_}/{d}/{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="{bg}"/>'+''.join(f'<path fill-rule="evenodd" fill="{c}" d="{pf(g)}"/>' for g,c in L)+'</svg>')
    print(n,[(c,[(round(p.area),round(dick(p))) for p in parts(g)]) for g,c in L])
def dick(p):
    lo,hi=0,200
    for _ in range(18):
        m=(lo+hi)/2
        if p.buffer(-m).is_empty: hi=m
        else: lo=m
    return 2*lo
def ausr(g,r): return U([p.buffer(-r,quad_segs=Q).buffer(r,quad_segs=Q) for p in parts(g)])
class Dome:
    """Profil aus einem Kreisbogen: unten senkrecht, oben bei halber Breite c flach geschnitten"""
    def __init__(s,cx,base,a,h,c):
        s.cx,s.base,s.a,s.h,s.c=cx,base,a,h,c; s.d=(c*c+h*h-a*a)/(2*(a-c)); s.R=a+s.d; s.top=base-h
    def r(s,y): v=s.base-y; return s.a if v<=0 else -s.d+math.sqrt(max(s.R**2-v*v,0))
    def poly(s,o=0,ext=0,up=0):
        ys=[s.base+ext-(s.h+ext+up)*i/400 for i in range(401)]
        return Polygon([(s.cx+s.r(y)-o,y) for y in ys]+[(s.cx-s.r(y)+o,y) for y in ys[::-1]])
    def rib(s,k,w,y0=None,y1=None,o=0):
        y0=s.base if y0 is None else y0; y1=s.top-20 if y1 is None else y1
        return LineString([(s.cx+k*(s.r(y)-o),y) for y in [y0+(y1-y0)*i/200 for i in range(201)]]).buffer(w/2,cap_style=2,quad_segs=Q)
def band(xl,xt,drop,yb,w,xe=700):
    l=xt-xl; Rr=(l*l+drop*drop)/(2*drop); al=math.asin(l/Rr)*1.25; n=300
    P=[(xt-Rr*math.sin(al*(1-i/n)),yb-Rr*(1-math.cos(al*(1-i/n)))) for i in range(n+1)]
    return LineString(P+[(xe,yb)]).buffer(w/2,cap_style=2,quad_segs=Q)
def weg(P,r,w):
    """Linienzug mit einheitlich gerundeten Kehren r"""
    out=[P[0]]
    for a,b,c in zip(P,P[1:],P[2:]):
        ux,uy=a[0]-b[0],a[1]-b[1]; vx,vy=c[0]-b[0],c[1]-b[1]; lu,lv=math.hypot(ux,uy),math.hypot(vx,vy); ux/=lu;uy/=lu;vx/=lv;vy/=lv
        th=math.acos(ux*vx+uy*vy)/2; t=r/math.tan(th); bx,by=ux+vx,uy+vy; lb=math.hypot(bx,by); m=(b[0]+bx/lb*r/math.sin(th),b[1]+by/lb*r/math.sin(th))
        p=(b[0]+ux*t,b[1]+uy*t); q=(b[0]+vx*t,b[1]+vy*t); a0=math.atan2(p[1]-m[1],p[0]-m[0]); a1=math.atan2(q[1]-m[1],q[0]-m[0]); da=(a1-a0+math.pi)%(2*math.pi)-math.pi
        out+=[(m[0]+r*math.cos(a0+da*i/60),m[1]+r*math.sin(a0+da*i/60)) for i in range(61)]
    return LineString(out+[P[-1]]).buffer(w/2,cap_style=2,quad_segs=Q)
def haus(cx=256,top=330,th=24,ti=(34,92),gb=330,ga=302,gw=150,slots=4,cw=34,ar=26,y=None):
    """Reichstag: Dachkante, zwei Ecktuerme, Giebel, Saeulenzwischenraeume"""
    i,o=ti; g=[box(i,top,2*cx-i,700),box(i,top-th,o,700),box(2*cx-o,top-th,2*cx-i,700)]
    if gw: g.append(Polygon([(cx-gw,gb+1),(cx,ga),(cx+gw,gb+1)]))
    g=U(g)
    if slots:
        inn=2*(cx-o); f=(inn-(slots-1)*cw)/slots
        g=g.difference(U([box(o+k*(f+cw),top+ar,o+k*(f+cw)+f,700) for k in range(slots)]))
    return g
