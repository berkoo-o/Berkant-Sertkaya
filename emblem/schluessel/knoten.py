import math,sys
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,substring
from shapely import affinity
ROT='#E01E2B';HELL='#F6EFE0';BLAU='#12304A';HANF='#E9CB94'
def belt(items,n=0.6):
    """items: ('p',x,y) Punkt oder (x,y,r,s) Kreis, s=+1 im Uhrzeigersinn auf dem Bildschirm (y nach unten), -1 dagegen. Exakte Tangenten."""
    I=[(i[1],i[2],0,1) if i[0]=='p' else i for i in items]
    T=[]
    for a,b in zip(I,I[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1];d=math.hypot(dx,dy)
        # Bahn faehrt in Richtung u; Kreis im Uhrzeigersinn (Bildschirm): Mittelpunkt rechts = (-uy,ux)
        k=(b[2]*b[3]-a[2]*a[3])/d
        if abs(k)>1: raise ValueError(f'keine Tangente {a}{b}')
        phi=math.atan2(dy,dx)-math.asin(k)
        u=(math.cos(phi),math.sin(phi)); nr=(-u[1],u[0])
        T.append(((a[0]-nr[0]*a[2]*a[3],a[1]-nr[1]*a[2]*a[3]),(b[0]-nr[0]*b[2]*b[3],b[1]-nr[1]*b[2]*b[3])))
    P=[T[0][0]]
    for j,(p,q) in enumerate(T):
        P.append(q)
        if j+1<len(T):
            c=I[j+1]
            if c[2]>0:
                a0=math.atan2(q[1]-c[1],q[0]-c[0]);e=T[j+1][0];a1=math.atan2(e[1]-c[1],e[0]-c[0])
                da=((a1-a0)*c[3])%(2*math.pi)
                if da>2*math.pi-1e-6: da=0
                m=max(2,int(da*c[2]/n))
                P+=[(c[0]+c[2]*math.cos(a0+c[3]*da*i/m),c[1]+c[2]*math.sin(a0+c[3]*da*i/m)) for i in range(1,m+1)]
    out=[P[0]]
    for p in P[1:]:
        if math.dist(p,out[-1])>1e-4: out.append(p)
    return out
def crossings(P):
    S=[0]
    for a,b in zip(P,P[1:]): S.append(S[-1]+math.dist(a,b))
    C=[]
    for i in range(len(P)-1):
        ax,ay=P[i];bx,by=P[i+1]
        for j in range(i+2,len(P)-1):
            cx,cy=P[j];dx,dy=P[j+1]
            if max(ax,bx)<min(cx,dx) or max(cx,dx)<min(ax,bx) or max(ay,by)<min(cy,dy) or max(cy,dy)<min(ay,by): continue
            D=(bx-ax)*(dy-cy)-(by-ay)*(dx-cx)
            if abs(D)<1e-9: continue
            t=((cx-ax)*(dy-cy)-(cy-ay)*(dx-cx))/D;u=((cx-ax)*(by-ay)-(cy-ay)*(bx-ax))/D
            if 0<=t<1 and 0<=u<1:C.append((S[i]+t*(S[i+1]-S[i]),S[j]+u*(S[j+1]-S[j]),ax+t*(bx-ax),ay+t*(by-ay),D))
    return C
def weave(P,w,g,first=0):
    """gibt Liste von Stuecken; prueft strenge Abwechslung"""
    L=LineString(P);C=crossings(P)
    ev=sorted([(c[0],i) for i,c in enumerate(C)]+[(c[1],i) for i,c in enumerate(C)])
    over={};ok=True
    for k,(s,i) in enumerate(ev):
        o=(k+first)%2==0
        over.setdefault(i,[]).append((s,o))
    for i,v in over.items():
        if v[0][1]==v[1][1]: ok=False
    print('  Kreuzungen',len(C),[(round(c[2]),round(c[3])) for c in C],'streng abwechselnd' if ok else '!!! NICHT abwechselnd')
    # Linie an den Mitten zwischen Kreuzungen teilen
    ss=[e[0] for e in ev];cut=[0]+[(a+b)/2 for a,b in zip(ss,ss[1:])]+[L.length]
    seg=[substring(L,a,b) for a,b in zip(cut,cut[1:])]
    e=0.3
    seg2=[substring(L,max(0,a-e),min(L.length,b+e)) for a,b in zip(cut,cut[1:])]
    whole=[s.buffer(w/2,cap_style='flat',quad_segs=64) for s in seg2]
    ev_o=[(k+first)%2==0 for k in range(len(ev))]
    part=[];
    for k,(s,i) in enumerate(ev):
        A=whole[k]
        if not ev_o[k]:
            j=[m for m,(t,q) in enumerate(ev) if q==i and m!=k][0]
            A=A.difference(seg[j].buffer(w/2+g,cap_style='flat',quad_segs=64))
        part.append(A)
    return part,L,ev,C
def fuse(parts,t=0.05):
    U=unary_union([p.buffer(t,join_style='mitre') for p in parts]).buffer(-t,join_style='mitre')
    gs=[g for g in (U.geoms if hasattr(U,'geoms') else [U]) if g.area>30]
    return unary_union(gs)
def rnd(G,r=3):  # Ecken minimal brechen
    return G.buffer(-r,quad_segs=24).buffer(r,quad_segs=24) if r else G
def d(G):
    s=''
    for g in (G.geoms if hasattr(G,'geoms') else [G]):
        g=g.simplify(0.012)
        for r in [g.exterior,*g.interiors]:
            c=list(r.coords)[:-1];s+='M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in c)+'Z'
    return s
def fit(Gs,R=212,cx=None):
    U=unary_union(Gs);import shapely
    m=shapely.minimum_bounding_circle(U);r=shapely.minimum_bounding_radius(U);c=m.centroid
    k=R/r
    O=[affinity.translate(affinity.scale(G,k,k,origin=(c.x,c.y)),256-c.x,256-c.y) for G in Gs]
    V=unary_union(O);dx=(256-V.centroid.x)*.75;dy=(256-V.centroid.y)*.12
    O=[affinity.translate(G,dx,dy) for G in O]
    m=max(math.dist(p,(256,256)) for G in O for g in getattr(G,'geoms',[G]) for p in g.exterior.coords)
    return [affinity.scale(G,R/m,R/m,origin=(256,256)) for G in O],k*R/m
def save(f,Gs,cols,bg,R=212,rot=0):
    if rot: 
        U=unary_union(Gs);o=U.centroid;Gs=[affinity.rotate(G,rot,origin=o) for G in Gs]
    Gs,k=fit(Gs,R)
    open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">\n<rect width="512" height="512" fill="{bg}"/>\n'+'\n'.join(f'<path d="{d(G)}" fill="{c}"/>' for G,c in zip(Gs,cols))+'\n</svg>\n')
    print(f,'Massstab',round(k,3),'Teile',[len(getattr(G,'geoms',[G])) for G in Gs])
def bart(x,y,side,w,l1=50,l2=66,h=30,g=14):
    """zwei Zaehne, unterer laenger, y = Oberkante"""
    s=side
    def B(y0,l): return box(min(x,x+s*(w/2+l)),y0,max(x,x+s*(w/2+l)),y0+h)
    return [B(y,l1),B(y+h+g,l2)]
