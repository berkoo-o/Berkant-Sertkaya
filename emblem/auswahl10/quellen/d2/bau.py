import numpy as np
from math import radians as R
from shapely.geometry import Polygon, LineString, MultiPolygon, Point
from shapely.ops import unary_union
from shapely import affinity
def pch(keys):
    k=np.array(keys,float); x,y=k[:,0],k[:,1]; h=np.diff(x); d=np.diff(y)/h; m=np.r_[d[0],[0 if a*b<=0 else 2*a*b/(a+b) for a,b in zip(d,d[1:])],d[-1]]
    def f(q):
        i=np.clip(np.searchsorted(x,q,'right')-1,0,len(h)-1); t=(q-x[i])/h[i]
        return y[i]*(1+2*t)*(1-t)**2+m[i]*h[i]*t*(1-t)**2+y[i+1]*t*t*(3-2*t)+m[i+1]*h[i]*t*t*(t-1)
    return f
def spl(x,Y,q):
    n=len(x); h=np.diff(x); A=np.eye(n); B=np.zeros_like(Y)
    for i in range(1,n-1): A[i,i-1:i+2]=[h[i-1],2*(h[i-1]+h[i]),h[i]]; B[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    M=np.linalg.solve(A,B); i=np.clip(np.searchsorted(x,q,'right')-1,0,n-2); H=h[i][:,None]; a=(x[i+1]-q)[:,None]; b=(q-x[i])[:,None]
    return M[i]*a**3/6/H+M[i+1]*b**3/6/H+(Y[i]/H-M[i]*H/6)*a+(Y[i+1]/H-M[i+1]*H/6)*b
def arc(seg, start=(0,0), head=0, n=1600):
    """seg: Liste (Laenge, Drehung in Grad); weiche Uebergaenge der Kruemmung"""
    L=[s[0] for s in seg]; T=sum(L); s=np.linspace(0,T,n); ds=s[1]
    k=np.zeros(n); a=0
    for l,d in seg:
        m=(s>=a)&(s<=a+l); k[m]=R(d)/l; a+=l
    g=max(3,int(.028*n)); ker=np.hanning(2*g+1); ker/=ker.sum()
    k=np.convolve(np.pad(k,g,mode='edge'),ker,'valid')
    h=R(head)+np.cumsum(k)*ds
    return np.c_[start[0]+np.cumsum(np.cos(h))*ds, start[1]+np.cumsum(np.sin(h))*ds]
def cat(P,n=1600):
    P=np.array(P,float); d=np.r_[0,np.cumsum(np.sqrt(np.hypot(*np.diff(P,axis=0).T)))]
    c=spl(d,P,np.linspace(0,d[-1],4000))
    return res(c,n)
def res(c,n=1600):
    a=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; q=np.linspace(0,a[-1],n)
    return np.c_[np.interp(q,a,c[:,0]),np.interp(q,a,c[:,1])]
def band(P,w,i0=0,i1=None,cut0=0,cut1=0,r=9,bauch=.05,roh=False):
    """gefuellter Strich; stumpfe Enden, cut = Schraege in Grad, bauch = leichte Woelbung"""
    i1=len(P) if i1 is None else i1
    T=np.gradient(P,axis=0); T/=np.hypot(*T.T)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    l=P+N*w[:,None]/2; q=P-N*w[:,None]/2; st=6
    parts=[Polygon([l[i],l[min(i+st,i1-1)],q[min(i+st,i1-1)],q[i]]).convex_hull for i in range(i0,i1-1,st)]
    def kappe(p,t,b,c):
        n=np.array([-t[1],t[0]]); u=np.linspace(-1,1,15); o=np.tan(R(c))*b/2; vor=abs(o)
        e=[p+n*k*b/2+t*(vor+o*k+b*bauch*(1-k*k)) for k in u]
        return Polygon([p-n*b/2-t*1,*e,p+n*b/2-t*1])
    if i1==len(P): parts.append(kappe(P[-1],T[-1],w[-1],cut1))
    if i0==0: parts.append(kappe(P[0],-T[0],w[0],cut0))
    g=unary_union([p.buffer(0 if roh else .4) for p in parts if p.area>0])
    if roh: g=g.buffer(.05)
    return g.buffer(-r).buffer(r) if r else g
def xor(P,w,teile,**k):
    """Ueberkreuzungen werden ausgespart: Abschnitte paarweise gegeneinander gekippt"""
    t=[0,*teile,len(P)]; g=None
    for a,b in zip(t,t[1:]):
        s=band(P,w,a,min(b+1,len(P)),r=0,roh=True,**k); g=s if g is None else g.symmetric_difference(s)
    return g.buffer(1).buffer(-1)
def dreh(P,a=0,sx=1,sy=1,vor=0):
    c,s=np.cos(R(vor)),np.sin(R(vor)); P=P@np.array([[c,s],[-s,c]])*[sx,sy]
    c,s=np.cos(R(a)),np.sin(R(a)); return P@np.array([[c,s],[-s,c]])
def t(r,d): return (abs(R(d))*r,d)
def over(P,w,order,gap,**k):
    """order: Liste (i0,i1) von unten nach oben; jeder obere Abschnitt stanzt eine Luecke in alles darunter"""
    g=None; f=k.get('ext',90)
    c={a:b for a,b in k.items() if a!='ext'}
    for (a,b) in order:
        s=band(P,w,a,b,**c)
        g=s if g is None else g.difference(s.buffer(gap,cap_style=2)).union(s)
    return g
def rund(g,a=7): return g.buffer(a).buffer(-a-5).buffer(5)

def fit(g,rad=400,c=(540,540),how='kreis'):
    from shapely import minimum_bounding_circle
    m=minimum_bounding_circle(g); r=(m.area/np.pi)**.5; s=rad/r
    g=affinity.translate(g,-m.centroid.x,-m.centroid.y); g=affinity.scale(g,s,s,origin=(0,0)); return affinity.translate(g,*c),s
def pfad(g):
    g=g.simplify(.25); gs=g.geoms if isinstance(g,MultiPolygon) else [g]; o=''
    for p in gs:
        for r in [p.exterior,*p.interiors]:
            o+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in list(r.coords)[:-1])+'Z'
    return o
def svg(f,g,fg='#14110F',bg=None):
    b=f'<rect width="1080" height="1080" fill="{bg}"/>' if bg else ''
    open(f,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">{b}<path fill-rule="evenodd" fill="{fg}" d="{pfad(g)}"/></svg>')

# ---------------------------------------------------------------- Handschrift
N0=1600; N1=2400
def W(k): return pch(k)(np.linspace(0,1,N1))
def f(x): return int(x*N1)
def ger(a,b,k=6): return [tuple(np.array(a)+(np.array(b)-a)*x) for x in np.linspace(0,1,k)]
def hand(P,w,a=.035,s=1):  # langsamer Druckwechsel der Hand
    u=np.linspace(0,1,len(P)); return w*(1+a*np.sin(2*np.pi*(1.7*u+.13*s))+a*.7*np.sin(2*np.pi*(3.9*u+.37*s)))
def linie(c,w,a): P=res(dreh(cat(c),a),N1); return P,hand(P,W(w))
def fenster(c,w,a,ab,uml=.06,cut1=8):
    """Schlaufe verschmilzt mit sich; nur der gerade Strich wird hell, wo er sie kreuzt"""
    P,ww=linie(c,w,a); L=band(P,ww,0,f(ab-uml),r=0); M=band(P,ww,f(ab-uml)-8,f(ab)+8,r=0); B=band(P,ww,f(ab),N1,r=0,cut1=cut1)
    return L.symmetric_difference(B).union(M.difference(L.intersection(B)))
def platte(c,w,a,ab,gap,uml=.09,fr=.12,cut1=8):
    """Strich liegt oben und haelt Abstand zu seiner eigenen Schlaufe"""
    P,ww=linie(c,w,a); q=ab-uml-fr
    G=band(P,ww,f(ab),N1,r=0,cut1=cut1).buffer(gap,cap_style=2)
    return band(P,ww,0,f(q),r=0).difference(G).union(band(P,ww,f(q)-8,f(ab-uml),r=0)).union(band(P,ww,f(ab-uml)-8,N1,r=0,cut1=cut1))
def bau():
    e1=fenster([(100,-370),(30,-160),(0,120),(170,490),(480,460),(640,80),(480,-270),(130,-410),(-240,-345),(-455,-60),(-375,175)]+ger((-130,205),(985,-25),7),
        [(0,150),(.45,165),(.6,195),(.72,210),(1,325)],-24,.60)
    e2=platte([(260,250),(345,510),(560,460),(650,140),(565,-190),(260,-405),(-120,-435),(-430,-245),(-490,80),(-360,250)]+ger((-90,255),(810,120),6),
        [(0,290),(.12,250),(.22,160),(.4,158),(.54,205),(.7,300),(1,385)],-38,.62,72)
    e1=e1.buffer(18).buffer(-20).buffer(2)  # Ecken laufen zusammen wie Tinte: ein einziges Stueck, gut zu sticken
    return {1:(e1,'#E01E2B','#F6EFE2'),2:(rund(e2,10),'#F6EFE2','#E01E2B')}
if __name__=='__main__':
    for k,(g,bg,fg) in bau().items():
        z=fit(g,470)[0]; svg(f'{k}.svg',z); p=fit(g,385,(540,528))[0]; svg(f'{k}_profil.svg',p,fg,bg)
        q=[t for t in (z.geoms if isinstance(z,MultiPolygon) else [z])]
        print(k,'Teile',len(q),[round(t.area) for t in q],'Loecher',[round(Polygon(i).area) for t in q for i in t.interiors],
          'Rest nach Oeffnen 44 px schwarz',round(z.difference(z.buffer(-22).buffer(22)).area/z.area,4),'max. Abstand',round(max(Point(540,540).distance(Point(c)) for t in (p.geoms if isinstance(p,MultiPolygon) else [p]) for c in t.exterior.coords)))
