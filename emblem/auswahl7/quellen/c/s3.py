exec(open('s2.py').read().split("for n,kw,w,g in")[0].replace('sk2','sk3'))
from s1 import lens
def go(n,L,w,g,flip=[]):
    G,c=draw(solid([np.array(L)],w,g),w,g,flip); print(n,c); save(G,n)
# D radialer Maeander um die Pupille
def rad(n,N,w,ri,a,b,ring=False,p0=pi/2):
    P=[]; 
    for i in range(2*N):
        th=p0+2*pi*(i+.5)/(2*N)
        # Winkel so verziehen, dass Abstaende aussen gleichmaessig sind
        ph=np.arctan2(np.sin(th)*1.0,np.cos(th)*1.35)
        Ro=float(lens(np.array(ph),a,b)); q=[ri,Ro]; q=q if i%2==0 else q[::-1]
        P+=[(r*np.cos(ph if r>ri*1.1 else th),r*np.sin(ph if r>ri*1.1 else th)) for r in q]
    ls=LineString(P); g=ls.buffer(w/2,join_style='round',cap_style='round',quad_segs=16); g=g.buffer(w*.30).buffer(-w*.30) if 0 else g
    save(g,n)
rad('D1',14,38,135,450,270); rad('D2',10,54,150,450,290); rad('D3',18,28,120,450,300)
# E einlinige Spirale, Mandel, Ende faellt
def E(n,w,p,turns,a,b):
    u=np.linspace(.18,turns,500); P=[np.c_[u*p*np.cos(2*pi*u),u*p*np.sin(2*pi*u)]]
    r=turns*p; # endet bei Winkel 2pi*turns -> .25: unten
    P.append(bez((0,r),(-r*.9,r),(-a*.6,b*.35),(-a,0))[1:])
    P.append(bez((-a,0),(-a*.5,-b*1.33),(a*.5,-b*1.33),(a,0))[1:])
    P.append(bez((a,0),(a*.55,b*1.25),(-a*.1,b*1.45),(-a*.62,b*.92))[1:])
    return P
go('E1',np.vstack(E('E',58,82,2.25,450,275)),58,20)
go('E2',np.vstack(E('E',78,112,1.25,450,275)),78,20)
# F drei Zuege
L=solid(serp(k=1,R=430,ylid=265,edge=205,w=104,rl=112,sx=300),104,28); go('F1',L,104,26)
# G dreifach gelegter Faden: Schlaufe
def G(n,k,w,g,rl=150):
    P=np.vstack([bez((-470,120),(-330,-120),(-160,-rl-60),(0,-rl-60),n=80),arc(0,-30,rl+30,-90,270,200,ry=rl+30)[1:],bez((0,-rl-60),(160,-rl-60),(330,-120),(470,120),n=80)[1:]])
    from shapely.ops import substring
    ls=LineString(P); 
    s=[ls.offset_curve((i-(k-1)/2)*(w+g)) for i in range(k)]
    return s
def band(n,P,k,w,g,up):
    ls=LineString(P);W=k*w+(k-1)*g; from shapely.ops import substring
    n0=len(P)//2; 
    A=[substring(ls,0,up,normalized=True),substring(ls,up,1,normalized=True)]
    f=lambda l:unary_union([l.offset_curve((i-(k-1)/2)*(w+g)).buffer(w/2,cap_style='round') for i in range(k)])
    a,b=f(A[0]),f(A[1]); save(unary_union([a.difference(A[1].buffer(W/2+g,cap_style='flat')),b]),n)
P=np.vstack([bez((-470,250),(-330,-60),(-170,-190),(0,-190),n=80),arc(0,0,190,-90,90,100)[1:],arc(0,0,190,90,270,100)[1:],bez((0,-190),(170,-190),(330,-60),(470,250),n=80)[1:]])
band('G1',P,3,34,22,.62)
# H senkrechte Straehnen: Maeander oben hin, unten zurueck
def H(n,m,w,ri,a,b):
    xs=np.linspace(-a,a,m); P=[]
    f=lambda x:b*(1-(x/ (a*1.12))**2)
    inn=lambda x: math.sqrt(max(ri*ri-x*x,0)) if abs(x)<ri else w*.9
    for s in (-1,1):
        X=xs if s<0 else xs[::-1]
        for i,x in enumerate(X):
            q=[(x,s*inn(x)),(x,s*f(x))]; P+= q if i%2==0 else q[::-1]
    save(LineString(P).buffer(w/2,quad_segs=16),n)
H('H1',14,36,150,440,300)
# I Serpentine + Spule statt Ring, Iris 2 Windungen
go('I1',solid(serp(k=3,w=56,rl=100,ylid=225,loops=1),56,20),56,20)
