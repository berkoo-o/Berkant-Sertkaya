from lib import *
import os,shutil; shutil.rmtree('sk2',ignore_errors=True); os.makedirs('sk2')
def save(g,n): svg(fit(g),f'sk2/{n}.svg')
def serp(k=3,R=418,ylid=205,edge=112,w=62,rl=88,oben=True,sx=210,gap=20,tail=0,circle=True,lidp=1,loops=1):
    """k Zeilen je Seite; Mitte mit Schlaufe"""
    ctr=np.r_[0,np.linspace(ylid,R-w/2+8,k)]
    def row(v,X):
        s=np.sign(v);a=abs(v); b=a*edge; c=ctr[a]; B=np.exp(-np.abs(X/sx)**2.2)
        return s*(b+(c-b)*B)
    rows=[]; vs=list(range(-k,k+1)); ends=[]
    for v in vs:
        ye=abs(v)*edge+ (0); xe=math.sqrt(max(R*R-ye*ye,0)) if circle else R
        ends.append(max(xe-edge*.42,120))
    P=[];loopidx=None
    for i,v in enumerate(vs):
        d=1 if i%2==0 else -1
        xr=ends[i]; xl=-ends[i]
        if v!=0:
            X=np.linspace(xl,xr,160)[::d]; P.append(np.c_[X,row(v,X)])
        else:
            s=-1 if oben else 1
            # von +x nach -x (d=-1) oder umgekehrt
            q=[]
            y0=s*rl
            a=bez((d*-xr,0),(d*-xr*.55,0),(d*-rl*1.35,y0),(0,y0),n=60)
            t=np.linspace(0,2*pi*loops,int(140*loops)); 
            # Kreis, Start oben (0,y0) Richtung d
            c=np.c_[d*rl*np.sin(t),y0*np.cos(t)]
            b=bez((0,y0),(d*rl*1.35,y0),(d*xr*.55,0),(d*xr,0),n=60)
            P+= [a,c[1:],b[1:]]
        if i<len(vs)-1:
            p=P[-1][-1]; x2=ends[i+1]*d; y2=row(vs[i+1],np.array([x2]))[0]
            q=(x2,y2); h=edge*.66
            m=max(abs(p[0]),abs(x2))-0
            P.append(bez(p,(d*(max(abs(p[0]),abs(x2))+h),p[1]),(d*(max(abs(p[0]),abs(x2))+h),y2),q,n=50)[1:-1])
    return P
def solid(P,w,gap):
    L=np.vstack(P); L=L[np.r_[True,np.linalg.norm(np.diff(L,axis=0),axis=1)>.3]]
    return L
def crossing(L,w,gap,len_=1.6):
    "Selbstkreuzungen finden, spaeterer Zug liegt oben"
    ls=LineString(L); from shapely.ops import substring
    n=len(L); X=[]
    S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]
    segs=[LineString(L[i:i+2]) for i in range(n-1)]
    from shapely import STRtree
    tr=STRtree(segs)
    for i,s in enumerate(segs):
        for j in tr.query(s):
            if j>i+3 and segs[j].crosses(s): 
                p=s.intersection(segs[j]); X.append((S[i]+Point(L[i]).distance(p),S[j]+Point(L[j]).distance(p)))
    return ls,X
def draw(L,w,gap,flip=[]):
    from shapely.ops import substring
    ls,X=crossing(L,w,gap); g=ls.buffer(w/2,cap_style='round',quad_segs=24)
    for k,(a,b) in enumerate(X):
        o,u=(b,a) if k not in flip else (a,b)
        h=w*2.6; O=substring(ls,o-h,o+h).buffer(w/2,cap_style='flat'); O2=substring(ls,o-h,o+h).buffer(w/2+gap,cap_style='flat')
        U=substring(ls,u-h*.75,u+h*.75).buffer(w/2+.5,cap_style='flat')
        g=unary_union([g.difference(U.intersection(O2).difference(O)),O]) 
    return g,len(X)
for n,kw,w,g in [('A7',dict(k=3,w=62),62,22),('A7b',dict(k=3,w=66,oben=False),66,22),('A9',dict(k=4,edge=88,w=46,ylid=180,rl=80,sx=190),46,18),('A5',dict(k=2,edge=165,w=84,ylid=240,rl=100,sx=230),84,26),('A7r',dict(k=3,w=60,circle=False,R=440),60,22)]:
    L=solid(serp(**kw),w,g); G,c=draw(L,w,g); print(n,c); save(G,n)
# B Lot: Lid, Iris, Pupille faellt senkrecht
def lot(w,rI,hole,yl,g,turn=1):
    a=430;y0=330; up=250;lo=230
    P=[bez((-a,y0),(-a*.5,y0-up*1.28),(a*.5,y0-up*1.28),(a,y0)),bez((a,y0),(a*.55,y0+lo*1.25),(-a*.45,y0+lo*1.3),(-a+75,y0+20))[1:]]
    # vom linken Winkel in den Iriskreis: tangential oben? 
    P=[P[0],P[1]]
    return np.vstack(P)
def B(n,w,g,ri):
    a=440;y0=300
    # Start Pupille unten lang -> hoch -> Spirale nach aussen -> Unterlid -> Oberlid
    t=np.linspace(0,1.25,200); 
    r=ri*.0+ri*np.clip(t*1.0,0,1)
    # senkrecht hoch bis Mitte, Halbkreis rechts oben, voller Ring, links heraus zur Ecke
    P=[np.array([(0,900),(0,y0)]), ]
    # kleiner Bogen: aus (0,y0) nach oben in Ring
    P.append(bez((0,y0),(0,y0-ri*.75),(ri*1.0,y0-ri*.75),(ri,y0))[1:])
    th=np.linspace(0,1.5*pi,140); P.append(np.c_[ri*np.cos(th),y0+ri*np.sin(th)][1:])
    P.append(bez((0,y0-ri),(ri*1.6,y0-ri),(a*.66,y0-40),(a,y0+20))[1:])
    P.append(bez((a,y0+20),(a*.5,y0+300),(-a*.5,y0+300),(-a,y0+20))[1:])
    P.append(bez((-a,y0+20),(-a*.6,y0-320),(a*.3,y0-330),(a*.9,y0-120))[1:])
    L=np.vstack(P); G,c=draw(L,w,g); print(n,c); save(G,n)
B('B1',62,20,135); 
# C Mellan kraeftig
def mel(n,pt,N,wmin,wmax,f,k=41):
    u=np.linspace(.0,N,5200); th=2*pi*u; r=pt*(u+.35); x=r*np.cos(th);y=r*np.sin(th); D=f(x/ (pt*N),y/(pt*N)); q=np.hanning(k+2)[1:-1];q/=q.sum(); D=np.convolve(np.pad(D,k//2,'edge'),q,'valid')
    save(vst(np.c_[x,y],wmin+D*(wmax-wmin)),n)
def f1(X,Y):
    r=np.hypot(X,Y); up=-.52*np.clip(1-np.abs(X/.98)**1.8,0,1); lo=.44*np.clip(1-np.abs(X/.98)**1.8,0,1)
    ins=(Y>up)&(Y<lo); d=np.where(ins,0,1.); d=np.where(ins&(r<.40),.95,d); d=np.where(ins&(r<.30),.35,d); d=np.where(r<.17,1,d); return d
mel('C1',54,8,16,40,f1); mel('C2',72,6,17,56,f1,61)
def f2(X,Y):
    d=f1(X,Y); up=-.52*np.clip(1-np.abs(X/.98)**1.8,0,1);lo=.44*np.clip(1-np.abs(X/.98)**1.8,0,1); ins=(Y>up)&(Y<lo)
    return np.where(ins,1-d,np.clip(1.0-2.2*np.minimum(np.abs(Y-up),np.abs(Y-lo)),0,1)*0)
mel('C3',54,8,16,40,lambda X,Y:np.where(f1(X,Y)>.5,0,1.))
