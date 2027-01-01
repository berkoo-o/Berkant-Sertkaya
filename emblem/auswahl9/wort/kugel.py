# Zeichenwerkzeug für die Wortkugel (Kreis mit Radius 100, y nach unten).
# Jeder Buchstabe ist eine geschlossene Kette von Kanten: Kreisbogen, Längenbogen (Meridian), Waagerechte oder Strahl.
# Ecken = Schnittpunkte der Kanten (Newton), wahlweise gerundet. Ausgabe: echte kubische Bézierkurven mit wenigen Punkten.
import math
import numpy as np
from scipy.optimize import fsolve
TAU=.30          # Krümmung der Längenbögen: x = a · (1 − TAU · (y/100)²)
class Kreis:     # Kreis um die Mitte, Parameter = Winkel in Grad
    def __init__(s,r): s.r=r
    def p(s,t): w=math.radians(t); return np.array([s.r*math.cos(w),s.r*math.sin(w)])
    def nahe(s,q): return math.degrees(math.atan2(q[1],q[0]))
class Laengs:    # Längenbogen bei a (am Äquator), um d nach rechts versetzt (Strichbreite senkrecht zur Kurve gemessen)
    def __init__(s,a,d=0,tau=None): s.a=a; s.d=d; s.tau=TAU if tau is None else tau
    def p(s,y): v=y/100; st=2*s.a*s.tau*v/100; return np.array([s.a*(1-s.tau*v*v)+s.d*math.sqrt(1+st*st),y])
    def nahe(s,q): return q[1]
BAUCH=0.0        # Durchhang der Breitenbögen: Blick von schräg oben auf die Kugel (0 = gerade)
class Waag:      # Breitenbogen (Parabel, genau als Bézierkurve darstellbar): in der Mitte BAUCH/2 tiefer, am Kugelrand BAUCH/2 höher
    def __init__(s,y): s.y=y; s.b=BAUCH
    def p(s,x): return np.array([x,s.y+s.b*(.5-(x/100)**2)])
    def nahe(s,q): return q[0]
class Strahl:    # Gerade durch einen Punkt mit Winkel
    def __init__(s,q,w): s.q=np.array(q,float); s.e=np.array([math.cos(math.radians(w)),math.sin(math.radians(w))])
    def p(s,t): return s.q+s.e*t
    def nahe(s,q): return float((np.array(q)-s.q)@s.e)
def ab(k,t,h=1e-3): return (k.p(t+h)-k.p(t-h))/(2*h)
def schnitt(k,l,q):
    f=lambda z:k.p(z[0])-l.p(z[1]); z,_,ok,_=fsolve(f,[k.nahe(q),l.nahe(q)],full_output=True)
    if ok!=1 or np.linalg.norm(f(z))>1e-5: raise ValueError(f'kein Schnittpunkt nahe {q}')
    return z
def weg(k,t0,t1,r):  # Parameter, der von t0 aus r Einheiten Richtung t1 liegt
    n=400; ts=np.linspace(t0,t1,n); P=np.array([k.p(t) for t in ts]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    if r>L[-1]/1.999: r=L[-1]/2
    return float(np.interp(r,L,ts))
def strecke(k,t0,t1):  # Kante von t0 bis t1 als kubische Kurven
    if isinstance(k,Strahl) or (isinstance(k,Waag) and not k.b): a,b=k.p(t0),k.p(t1); return [(a,a+(b-a)/3,a+(b-a)*2/3,b)]
    n=1 if isinstance(k,Waag) else max(1,math.ceil(abs(t1-t0)/(45 if isinstance(k,Kreis) else 60))); o=[]
    for i in range(n):
        a,b=t0+(t1-t0)*i/n,t0+(t1-t0)*(i+1)/n; T=(b-a)/3; P,Q=k.p(a),k.p(b)
        if isinstance(k,Kreis): T=math.degrees(4/3*math.tan(math.radians(b-a)/4))
        o.append((P,P+ab(k,a)*T,Q-ab(k,b)*T,Q))
    return o
def kette(E,kr=.56):
    # E = Liste von (Kante, Startpunkt ungefähr, Eckradius am Start)
    n=len(E); S=[schnitt(E[i-1][0],E[i][0],E[i][1]) for i in range(n)]; an=[s[1] for s in S]; en=[S[(i+1)%n][0] for i in range(n)]; o=[]; T=[]
    for i,(k,_,r) in enumerate(E):
        r2=E[(i+1)%n][2]; a,b=an[i],en[i]
        if isinstance(k,Kreis):  # kürzesten Weg nehmen
            while b-a>180: b-=360
            while b-a<-180: b+=360
        T.append((weg(k,a,b,r) if r else a, weg(k,b,a,r2) if r2 else b))
    for i,(k,_,r) in enumerate(E):
        if r:
            l,(_,e)=E[i-1][0],T[i-1]; A,B=l.p(e),k.p(T[i][0]); C=k.p(an[i]); da=ab(l,e); db=ab(k,T[i][0]); da*=np.sign(da@(C-A)); db*=np.sign(db@(C-B))
            o.append((A,A+da/np.linalg.norm(da)*np.linalg.norm(C-A)*kr,B+db/np.linalg.norm(db)*np.linalg.norm(C-B)*kr,B))
        o+=strecke(k,*T[i])
    return o
def pfadtext(Ks,dez=2):
    kr=lambda u,v:abs(u[0]*v[1]-u[1]*v[0])<1e-7
    z=lambda v:(f'{v:.{dez}f}'.rstrip('0').rstrip('.') or '0'); w=lambda p:z(p[0])+' '+z(p[1]); o=''
    for S in Ks:
        o+='M'+w(S[0][0])
        for p,a,b,c in S: o+=('L'+w(c)) if kr(a-p,c-p) and kr(b-p,c-p) else 'C'+w(a)+' '+w(b)+' '+w(c)
        o+='Z'
    return o
def buchstaben(s=17,q=15,g=6.5,ro=17,ri=5,oben=(-53.5,-1,50),unten=(-44,-18.5,34),fq=(-52,None),tq=(26,None),n_ende=52,c_oben=-44,rn=16,rund=9,luft=0,rand=100):
    # oben / unten: Mitte der Fugen zwischen den Buchstaben am Äquator
    e=g/2; R=rand; I=R-s; L=lambda a,d=0:Laengs(a,d); W=Waag; KR,KI,KQ=Kreis(R),Kreis(I),Kreis(R-q); o={}
    a,b,c=oben; k,l,m=unten
    # f: Ringbogen vom Äquator bis zur Fuge, dazu der Querstrich
    y=fq[0]; h=q
    o['f']=[kette([(W(-e),(-R,-e),0),(KR,(-R,-e),0),(L(a,-e),(a*.8,-85),0),(KI,(a*.85,-70),0),(W(y),(-65,y),0),(L(a,-e-luft),(a,y),0),(W(y+h),(a,y+h),0),(KI,(-I,y+h),0)])]
    # u
    o['u']=[kette([(L(a,e),(a,-e),ro),(KR,(a*.8,-85),0),(L(a,e+s),(a*.6,-90),0),(W(-e-q),(a+s,-e-q),rund),(L(b,-e-s),(b-s,-e-q),rund),(KR,(b-s,-97),0),(L(b,-e),(b,-99),0),(W(-e),(b,-e),0)])]
    # n oben: Bogen folgt dem Kugelrand
    o['n1']=[kette([(L(b,e),(b,-e),0),(KR,(b,-99),0),(L(c,-e),(c*.8,-88),ro),(W(-e),(c,-e),0),(L(c,-e-s),(c-s,-e),0),(KQ,(c*.55,-78),rund),(L(b,e+s),(b+s,-84),rund),(W(-e),(b+s,-e),0)])]
    # c: oberer Arm folgt dem Kugelrand und endet waagerecht, unterer Arm läuft gerade bis zum Rand
    co=c_oben; xr=lambda y,r:math.sqrt(r*r-y*y)
    o['c']=[kette([(L(c,e),(c,-e),ro),(KR,(c*.8,-85),0),(W(co),(xr(co,R),co),0),(KI,(xr(co,I),co),0),(L(c,e+s),(c*.85+s,-55),ri),(W(-e-q),(c+s,-e-q),ri),(KR,(xr(e+q,R),-e-q),0),(W(-e),(R,-e),0)])]
    # t
    y=tq[0]
    o['t']=[kette([(W(e),(-R,e),0),(KI,(-I,e),0),(W(y),(-I,y),0),(L(k,-e-luft),(k,y),0),(W(y+h),(k,y+h),0),(KI,(-65,y+h),0),(L(k,-e),(k*.85,75),0),(KR,(k*.8,88),0)])]
    # i
    d=19; f=e+d
    o['i']=[kette([(W(e),(k,e),0),(L(l,-e),(l,e),0),(W(f),(l,f),0),(L(k,e),(k,f),0)]),kette([(W(f+g),(k,f+g),0),(L(l,-e),(l,f+g),0),(KR,(l*.8,98),0),(L(k,e),(k*.8,92),0)])]
    # o
    o['o']=[kette([(W(e),(l,e),ro*1.3),(L(m,-e),(m,e),ro*1.3),(KR,(m*.75,95),ro*1.1),(L(l,e),(l*.75,98),ro*1.1)]),kette([(L(l,e+s),(l+s,e+q),rund),(KQ,(l+s,84),rund),(L(m,-e-s),(m-s,82),rund),(W(e+q),(m-s,e+q),rund)])]
    # n unten: rechtes Bein folgt dem Kugelrand, Schnitt zeigt zur Kugelmitte (Winkel n_ende)
    en=Strahl((0,0),n_ende); cs=lambda r:(r*math.cos(math.radians(n_ende)),r*math.sin(math.radians(n_ende)))
    o['n2']=[kette([(W(e),(m,e),0),(KR,(R,e),rn),(en,cs(R),0),(KI,cs(I),0),(W(e+q),(I,e+q),ri),(L(m,e+s),(m+s,e+q),ri),(KR,(m*.8+s,88),0),(L(m,e),(m*.75,95),0)])]
    return o
def kugel(neig=0,**kw):
    d=''.join(pfadtext(v) for v in buchstaben(**kw).values())
    return f'<path fill-rule="evenodd"{f" transform=\"rotate({neig})\"" if neig else ""} d="{d}"/>'
