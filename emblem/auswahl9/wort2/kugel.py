# Zeichenwerkzeug für die Wortkugel (Kreis mit Radius 100, y nach unten).
# Jeder Buchstabe ist eine geschlossene Kette von Kanten: Kreisbogen, Längenbogen (Meridian), Waagerechte oder Strahl.
# Ecken = Schnittpunkte der Kanten (Newton), wahlweise gerundet. Ausgabe: echte kubische Bézierkurven mit wenigen Punkten.
import math
import numpy as np
from scipy.optimize import fsolve,minimize
TAU=.30          # Krümmung der Längenbögen: x = a · (1 − TAU · (y/100)²)
class Kreis:     # Kreis um die Kugelmitte (oder um m), Parameter = Winkel in Grad
    def __init__(s,r,m=(0,0)): s.r=r; s.m=np.array(m,float)
    def p(s,t): w=math.radians(t); return s.m+np.array([s.r*math.cos(w),s.r*math.sin(w)])
    def nahe(s,q): return math.degrees(math.atan2(q[1]-s.m[1],q[0]-s.m[0]))
def innenkreis(R,w0,d0,w1,d1):  # Innenkante zum Kugelrand: Kreis, der beim Winkel w0 den Abstand d0 und bei w1 den Abstand d1 vom Rand hat (Strich wird stetig dünner oder dicker)
    e=lambda w:np.array([math.cos(math.radians(w)),math.sin(math.radians(w))]); A,B=e(w0)*(R-d0),e(w1)*(R-d1); wm=(w0+w1)/2; C=e(wm)*(R-(d0+d1)/2)
    M=np.array([2*(B-A),2*(C-A)]); m=np.linalg.solve(M,np.array([B@B-A@A,C@C-A@A])); return Kreis(float(np.linalg.norm(A-m)),m)
ZART=.0          # so viel schmaler werden die Stämme am Pol (0 = überall gleich breit)
class Laengs:    # Längenbogen bei a (am Äquator), um d (halbe Fuge) und w (Strichbreite, zum Pol hin schmaler) nach rechts versetzt
    def __init__(s,a,d=0,w=0,tau=None): s.a=a; s.d=d; s.w=w; s.tau=TAU if tau is None else tau
    def p(s,y): v=y/100; st=2*s.a*s.tau*v/100; return np.array([s.a*(1-s.tau*v*v)+(s.d+s.w*(1-ZART*v*v))*math.sqrt(1+st*st),y])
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
class Frei:      # freie kubische Kurve durch vier Punkte (Haken des f, Bein des n), Parameter 0 … 1
    def __init__(s,*P): s.P=[np.array(q,float) for q in P]
    def p(s,t): a,b,c,d=s.P; u=1-t; return a*u**3+3*b*u*u*t+3*c*u*t*t+d*t**3
    def nahe(s,q): ts=np.linspace(-.1,1.1,121); return float(ts[np.argmin([np.hypot(*(s.p(t)-q)) for t in ts])])
def ab(k,t,h=1e-3): return (k.p(t+h)-k.p(t-h))/(2*h)
def schnitt(k,l,q):
    f=lambda z:k.p(z[0])-l.p(z[1]); z,_,ok,_=fsolve(f,[k.nahe(q),l.nahe(q)],full_output=True)
    if ok!=1 or np.linalg.norm(f(z))>1e-5: raise ValueError(f'kein Schnittpunkt nahe {q}')
    return z
def weg(k,t0,t1,r):  # Parameter, der von t0 aus r Einheiten Richtung t1 liegt
    n=400; ts=np.linspace(t0,t1,n); P=np.array([k.p(t) for t in ts]); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    return float(np.interp(r,L,ts))
def strecke(k,t0,t1):  # Kante von t0 bis t1 als kubische Kurven
    if isinstance(k,Strahl) or (isinstance(k,Waag) and not k.b): a,b=k.p(t0),k.p(t1); return [(a,a+(b-a)/3,a+(b-a)*2/3,b)]
    n=1 if isinstance(k,(Waag,Frei)) else max(1,math.ceil(abs(t1-t0)/(45 if isinstance(k,Kreis) else 60))); o=[]
    for i in range(n):
        a,b=t0+(t1-t0)*i/n,t0+(t1-t0)*(i+1)/n; T=(b-a)/3; P,Q=k.p(a),k.p(b)
        if isinstance(k,Kreis): T=math.degrees(4/3*math.tan(math.radians(b-a)/4))
        o.append((P,P+ab(k,a)*T,Q-ab(k,b)*T,Q))
    return o
GLATT=.6         # Rundungen: Anteil, um den der Bogen beidseits länger ausläuft (Krümmung steigt stetig an, statt zu springen)
def krumm(k,t,sg):  # Krümmung einer Kante in Laufrichtung sg
    h=.05 if not isinstance(k,Frei) else 1e-3; a,b,c=k.p(t-h),k.p(t),k.p(t+h); v=(c-a)/2/h; w=(c-2*b+a)/h/h; return sg*(v[0]*w[1]-v[1]*w[0])/np.linalg.norm(v)**3
def halb(A,u,ka,M,m,km):  # kubische Kurve von A (Richtung u, Krümmung ka) nach M (Richtung m, Krümmung km)
    x=lambda a,b:a[0]*b[1]-a[1]*b[0]; D=M-A; um=x(u,m); h1=x(u,D)/um; h0=(x(D,m)-1.5*km*h1*h1)/um
    z,_,ok,_=fsolve(lambda z:[x(u,D-z[1]*m)-1.5*ka*z[0]**2,x(D-z[0]*u,m)-1.5*km*z[1]**2],[h0,h1],full_output=True); L=np.linalg.norm(D)
    return z if ok==1 and min(z)>.05*L and max(z)<1.2*L else None
def rundung(k0,e0,s0,k1,e1,s1,R):  # Ecke zwischen zwei Kanten als zwei Kurven mit stetiger Krümmung; R = Kreisradius in der Mitte
    A,B=k0.p(e0),k1.p(e1); u=ab(k0,e0)*s0; v=ab(k1,e1)*s1; u/=np.linalg.norm(u); v/=np.linalg.norm(v); x=lambda a,b:a[0]*b[1]-a[1]*b[0]
    sg=np.sign(x(u,v)); phi=math.acos(max(-1,min(1,float(u@v)))); C=A+u*x(B-A,v)/x(u,v); m=u+v; m/=np.linalg.norm(m); b=(v-u)/np.linalg.norm(v-u)
    for f in np.linspace(1,.6,21):   # falls nötig, die Mitte etwas enger runden
        Q=R*f; M=C+b*Q*(1/math.cos(phi/2)-1); h=halb(A,u,krumm(k0,e0,s0),M,m,sg/Q); i=halb(B,-v,-krumm(k1,e1,s1),M,-m,-sg/Q)
        if h is not None and i is not None: return [(A,A+u*h[0],M-m*h[1],M),(M,M+m*i[1],B-v*i[0],B)]
    raise ValueError(f'Rundung nahe {C} geht nicht auf')
class Kuppe:     # runder Abschluss zwischen zwei Stämmen in einem Zug: beginnt bei y0 auf dem ersten, berührt die Kante k im Scheitel und endet bei y1 auf dem zweiten Stamm
    def __init__(s,k,y0,y1): s.k=k; s.y0=y0; s.y1=y1
    def bau(s,k0,e0,s0,k1,e1,s1):  # Scheitellage und Scheitelkrümmung so, dass sich die Krümmung über den ganzen Bogen so wenig wie möglich ändert
        A,B=k0.p(e0),k1.p(e1); u=ab(k0,e0)*s0; v=ab(k1,e1)*s1; u/=np.linalg.norm(u); v/=np.linalg.norm(v); x=lambda a,b:a[0]*b[1]-a[1]*b[0]
        weit=np.linalg.norm(B-A); t0=s.k.nahe((A+B)/2+(u-v)*weit/4); r=abs(s.k.nahe(s.k.p(t0)+(B-A)/8)-t0)
        def teile(z):
            q=t0+z[0]*r; M=s.k.p(q); m=ab(s.k,q); m=m/np.linalg.norm(m)*np.sign(m@(B-A)); sg=np.sign(x(u,m)); km=sg*math.exp(z[1])*2/weit
            h=halb(A,u,krumm(k0,e0,s0),M,m,km); i=halb(B,-v,-krumm(k1,e1,s1),M,-m,-km)
            return None if h is None or i is None else [(A,A+u*h[0],M-m*h[1],M),(M,M+m*i[1],B-v*i[0],B)]
        def rauh(z):
            T=teile(z)
            if T is None: return 1e6
            o=0.
            for S in T:
                F=Frei(*S); ts=np.linspace(0,1,33); P=np.array([F.p(q) for q in ts]); c=np.array([biegung(F,q) for q in ts]); L=np.hypot(*np.diff(P,axis=0).T); o+=np.sum(np.diff(c)**2/L)
            return o*weit**3
        best=min(((rauh((a,b)),(a,b)) for a in np.linspace(-1.5,1.5,7) for b in np.linspace(-1.2,.8,11)),key=lambda w:w[0])
        if best[0]>=1e6: raise ValueError('Kuppe geht nicht auf')
        return teile(minimize(rauh,best[1],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-5)).x)
def kette(E):
    # E = Liste von (Kante, Startpunkt ungefähr, Rundungsradius am Start oder (Radius, Auslauf) oder eine Kuppe, die von der vorigen Kante herüberführt); Startpunkt None = glatter Anschluss am Anfang einer freien Kurve bzw. am Ende der vorigen
    def ecke(k,l,q):
        if q is not None: return schnitt(k,l,q)
        return np.array([k.nahe(l.p(0)),0.]) if isinstance(l,Frei) else np.array([1.,l.nahe(k.p(1))])
    KU=[r if isinstance(r,Kuppe) else None for _,_,r in E]; E=[(k,q,0 if u else r) for (k,q,r),u in zip(E,KU)]
    GL=[r[1] if isinstance(r,tuple) else GLATT for _,_,r in E]; E=[(k,q,r[0] if isinstance(r,tuple) else r) for k,q,r in E]
    n=len(E); S=[np.array([KU[i].y0,KU[i].y1],float) if KU[i] else ecke(E[i-1][0],E[i][0],E[i][1]) for i in range(n)]; an=[s[1] for s in S]; en=[S[(i+1)%n][0] for i in range(n)]; o=[]; T=[]
    lang=[]; sinn=[]; tang=[]
    for i,(k,_,r) in enumerate(E):
        if isinstance(k,Kreis):  # kürzesten Weg nehmen
            while en[i]-an[i]>180: en[i]-=360
            while en[i]-an[i]<-180: en[i]+=360
        P=np.array([k.p(x) for x in np.linspace(an[i],en[i],200)]); lang.append(float(np.sum(np.hypot(*np.diff(P,axis=0).T)))); sinn.append(1. if en[i]>an[i] else -1.)
    for i,(k,_,r) in enumerate(E):  # Drehwinkel der Ecke und Länge, die ihre Rundung auf den Kanten braucht
        u=ab(E[i-1][0],en[i-1])*sinn[i-1]; v=ab(k,an[i])*sinn[i]; phi=math.acos(max(-1,min(1,float(u@v/np.linalg.norm(u)/np.linalg.norm(v))))); tang.append((math.tan(phi/2),r*math.tan(phi/2)*(1+GL[i]) if r else 0))
    fak=[1.]*n   # passt es auf einer Kante nicht, werden beide Rundungen im gleichen Verhältnis kleiner
    for i in range(n):
        x=tang[i][1]+tang[(i+1)%n][1]
        if x>lang[i]*.98: f=lang[i]*.98/x; fak[i]=min(fak[i],f); fak[(i+1)%n]=min(fak[(i+1)%n],f)
    for i,(k,_,r) in enumerate(E):
        a,b=an[i],en[i]; j=(i+1)%n; r1=tang[i][1]*fak[i]; r2=tang[j][1]*fak[j]; T.append((weg(k,a,b,r1) if r1 else a, weg(k,b,a,r2) if r2 else b))
    for i,(k,_,r) in enumerate(E):
        if KU[i]: o+=KU[i].bau(E[i-1][0],T[i-1][1],sinn[i-1],k,T[i][0],sinn[i])
        if r: o+=rundung(E[i-1][0],T[i-1][1],sinn[i-1],k,T[i][0],sinn[i],r*fak[i])
        if abs(T[i][1]-T[i][0])>1e-6: o+=strecke(k,*T[i])
    return o
def pfadtext(Ks,dez=2):
    kr=lambda u,v:abs(u[0]*v[1]-u[1]*v[0])<1e-7
    z=lambda v:(f'{v:.{dez}f}'.rstrip('0').rstrip('.') or '0'); w=lambda p:z(p[0])+' '+z(p[1]); o=''
    for S in Ks:
        o+='M'+w(S[0][0])
        for p,a,b,c in S: o+=('L'+w(c)) if kr(a-p,c-p) and kr(b-p,c-p) else 'C'+w(a)+' '+w(b)+' '+w(c)
        o+='Z'
    return o
def biegung(F,t):  # Krümmung einer freien Kurve (Vorzeichen nach Drehsinn)
    a,b,c,d=F.P; u=1-t; v=3*((b-a)*u*u+2*(c-b)*u*t+(d-c)*t*t); w=6*((c-2*b+a)*u+(d-2*c+b)*t); return (v[0]*w[1]-v[1]*w[0])/np.linalg.norm(v)**3
def haken(k,B,w):  # Haken: löst sich vom Kreis k und läuft mit stetig zunehmender Krümmung nach B, dort in Richtung w; nirgends flacher als der Kreis, damit nichts hinausragt
    tb=np.array([math.cos(math.radians(w)),math.sin(math.radians(w))]); x=lambda a,b:a[0]*b[1]-a[1]*b[0]; k0=1/k.r; best=None
    for v in np.arange(k.nahe(B)%360-40,k.nahe(B)%360-3,.5):
        A=k.p(v); ta=ab(k,v); ta/=np.linalg.norm(ta); D=B-A
        if x(ta,tb)<.02 or x(ta,D)<=0 or x(D,tb)<=0: continue
        for km in np.geomspace(1.05*k0,9*k0,28):   # Krümmung am Ende des Hakens
            h=halb(A,ta,k0,B,tb,km)
            if h is None: continue
            F=Frei(A,A+ta*h[0],B-tb*h[1],B); c=np.array([biegung(F,t) for t in np.linspace(0,1,25)])
            if c.min()<.97*k0: continue
            g=float(np.max(np.abs(np.diff(c)))*np.linalg.norm(D)+c.max()*4)   # gleichmäßiger Anstieg, keine enge Stelle
            if best is None or g<best[0]: best=(g,F)
    if best is None: raise ValueError('Haken geht nicht auf')
    return best[1]
def buchstaben(s=14.5,q=13.7,g=7.5,oben=(-51,-2,47),unten=(-45.5,-21.5,33),ro=18,ri=7,rand=100,
    f_quer=-42,f_ende=-85,f_w=0,f_wi=0,f_dick=14,
    c_auf=-41,c_ro=20,c_ri=6,c_dick=(12,14),c_tau=None,
    t_st=-80,t_tau=.2,t_quer=19,t_ro=15,t_ri=10,
    i_punkt=17,i_s=None,u_h=9,n_h=(-76,-77),o_h=(26,12,(71,69),(72.5,72)),
    n_ro=15,n_ri=6,n_rs=4,n_fuss=50,n_schnitt=20,n_dick=(14,14),ro_n=12):
    # oben / unten: Mitte der Fugen zwischen den Buchstaben am Äquator; alle Maße in Einheiten (Kugelradius 100)
    e=g/2; R=rand; I=R-s; L=lambda a,d=0,w=0,tau=None:Laengs(a,d,w,tau); W=Waag; KR,KI,KQ=Kreis(R),Kreis(I),Kreis(R-q); o={}; js=i_s or s
    a,b,c=oben; k,l,m=unten; hy=lambda y,x:float(W(y).p(x)[1]); ri_=lambda w:np.array([math.cos(math.radians(w)),math.sin(math.radians(w))])
    # f: Stamm und Haken liegen außen auf dem Kugelrand, erst zur Fuge hin neigt sich der Haken stetig nach vorn; darunter der Querstrich
    y=f_quer; T=L(a,-e); B=T.p(f_ende); D=T.p(f_ende+f_dick); H1=haken(KR,B,f_w); H2=haken(KI,D,f_wi); H2=Frei(*H2.P[::-1])
    o['f']=[kette([(W(-e),(-R,-e),0),(KR,(-R,-e),0),(H1,None,0),(T,B,0),(H2,None,0),(KI,None,0),(W(y),(-75,y),0),(T,(a,y),0),(W(y+q),(a,y+q),0),(KI,(-I,y+q),0)])]
    # u
    o['u']=[kette([(L(a,e),(a,-e),ro),(KR,(a*.8,-85),0),(L(a,e,s),(a*.6,-90),0),(L(b,-e,-s),None,Kuppe(W(-e-q),*[hy(-e-q,(a+b)/2)-u_h]*2)),(KR,(b-s,-97),0),(L(b,-e),(b,-99),0),(W(-e),(b,-e),0)])]
    # n oben: Bogen folgt dem Kugelrand
    o['n1']=[kette([(L(b,e),(b,-e),0),(KR,(b,-99),0),(L(c,-e),(c*.8,-88),ro_n),(W(-e),(c,-e),0),(L(c,-e,-s),(c-s,-e),0),(L(b,e,s),None,Kuppe(KQ,n_h[0],n_h[1])),(W(-e),(b+s,-e),0)])]
    # c: oberer Arm folgt dem Kugelrand, Ecke zum Stamm weich gerundet (kein Keil), unterer Arm läuft bis zum Rand
    co=c_auf; xr=lambda y,r:math.sqrt(r*r-y*y); KC=innenkreis(R,-66,c_dick[0],math.degrees(math.asin(co/R)),c_dick[1])   # Arm wird zur Ecke hin etwas dünner
    o['c']=[kette([(L(c,e),(c,-e),ro),(KR,(c*.8,-85),c_ro),(W(co),(xr(co,R),co),0),(KC,(xr(co,I),co),0),(L(c,e,s,c_tau),(c*.85+s,-55),c_ri),(W(-e-q),(c+s,-e-q),ri),(KR,(xr(e+q,R),-e-q),0),(W(-e),(R,-e),0)])]
    # t: gerader Stamm ragt oben über den Querstrich, der bis zum Kugelrand reicht; Fuß folgt dem Kugelrand nach rechts
    y=t_quer; p=t_st; P1=L(p,0,0,t_tau); P2=L(p,0,s,t_tau)
    o['t']=[kette([(W(e),(p,e),0),(P2,(p+s,e),0),(W(y),(p+s,y),0),(L(k,-e),(k,y),0),(W(y+q),(k,y+q),0),(P2,(p+s,y+q),0),(KI,(p+s,60),t_ri),(L(k,-e),(k*.85,75),0),(KR,(k*.8,88),0),(P1,(p*.93,63),t_ro),(W(y+q),(p,y+q),0),(KR,(-93,y+q),0),(W(y),(-97,y),0),(P1,(p,y),0)])]
    # i
    f=e+i_punkt
    o['i']=[kette([(W(e),(k,e),0),(L(k,e,js),(k+js,e),0),(W(f),(k+js,f),0),(L(k,e),(k,f),0)]),kette([(W(f+g),(k,f+g),0),(L(k,e,js),(k+js,f+g),0),(KR,(k*.8+js,97),0),(L(k,e),(k*.8,92),0)])]
    # o
    ho,hi,bo,bi=o_h
    o['o']=[kette([(L(m,-e),None,Kuppe(W(e),*[hy(e,(l+m)/2)+ho]*2)),(L(l,e),None,Kuppe(KR,bo[1],bo[0]))]),kette([(L(m,-e,-s),None,Kuppe(W(e+q),*[hy(e+q,(l+m)/2)+hi]*2)),(L(l,e,s),None,Kuppe(KQ,bi[1],bi[0]))])]
    # n unten: rechtes Bein folgt außen dem Kugelrand wie beim Entwurf, der Fuß ist gerade geschnitten (Winkel n_schnitt)
    A=ri_(n_fuss)*R; FS=Strahl(A,n_schnitt); Ni=innenkreis(R,0,n_dick[0],n_fuss,n_dick[1])
    o['n2']=[kette([(W(e),(m,e),0),(KR,(R,e),n_ro),(FS,A,0),(Ni,ri_(n_fuss+4)*(R-n_dick[1]),0),(W(e+q),(R-s,e+q),n_rs),(L(m,e,s),(m+s,e+q),n_ri),(KR,(m*.8+s,88),0),(L(m,e),(m*.75,95),0)])]
    return o
def kugel(neig=0,**kw):
    d=''.join(pfadtext(v) for v in buchstaben(**kw).values())
    return f'<path fill-rule="evenodd"{f" transform=\"rotate({neig})\"" if neig else ""} d="{d}"/>'
