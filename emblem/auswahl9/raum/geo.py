# Flache Fassung: alle Kanten sind Projektionen von Längen- und Breitenkreisen (oder der Kugelrand), parallel versetzt für überall gleiche Fugen.
# Ecken werden gerundet, danach wird jede Kante mit wenigen kubischen Bézierkurven angenähert (Fehler < 0,0003 Kugelradien).
import numpy as np
from scipy.optimize import fsolve,brentq
D=np.radians
def matrix(neig,achse):
    b,c=D(neig),D(-achse); return np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]])@np.array([[1,0,0],[0,np.cos(b),-np.sin(b)],[0,np.sin(b),np.cos(b)]])
def kugel(la,lo,r=1): return r*np.array([np.cos(D(la))*np.sin(D(lo)),np.sin(D(la)),np.cos(D(la))*np.cos(D(lo))])
class Kurve:
    def __init__(s,f,a,b,v=0): s.f,s.a,s.b,s.v=f,a,b,v   # Laufrichtung a→b; v = Versatz nach innen (rechts der Laufrichtung, y nach oben)
    def __call__(s,t):
        h=(s.b-s.a)*1e-4; p=s.f(t); d=s.f(t+h)-s.f(t-h); d=d/np.hypot(*d); return p+s.v*np.array([d[1],-d[0]])
    def tan(s,t): h=(s.b-s.a)*1e-3; d=s(t+h)-s(t-h); return d/np.hypot(*d)
MISCH=.28   # 0 = reine Parallelprojektion (Linien streifen den Kugelrand), 1 = winkeltreue Projektion (Linien kreuzen ihn); dazwischen bleibt es räumlich und ohne Splitter
def bild(v):   # Punkt auf der Kugel → Bild; radial, daher bleiben Geraden durch die Mitte gerade und der Kugelrand ein Kreis
    r=np.hypot(v[0],v[1]); w=np.arctan2(r,v[2]); return v[:2]*(((1-MISCH)*np.sin(w)+MISCH*np.tan(w/2))/max(r,1e-9))
def laenge(M,lo,a,b,v=0): return Kurve(lambda t:bild(M@kugel(t,lo)),a,b,v)
def breite(M,la,a,b,v=0): return Kurve(lambda t:bild(M@kugel(la,t)),a,b,v)
def auslauf(M,art,wert,innen,aussen):   # Linie über den Kugelrand hinaus: Kurve, Parameter kurz hinter dem Rand, Winkel des Kreuzungspunkts
    P=(lambda t:M@kugel(t,wert)) if art=='l' else (lambda t:M@kugel(wert,t)); t=brentq(lambda t:P(t)[2],innen,aussen); X=P(t); return (lambda x:bild(P(x))),t+np.sign(aussen-innen)*9,np.degrees(np.arctan2(X[1],X[0]))
def rand(a,b,r=1,v=0): return Kurve(lambda t:r*np.array([np.cos(D(t)),np.sin(D(t))]),a,b,v)   # Winkel in Grad, 0 = rechts
def gerade(p,q,v=0): p,q=np.array(p,float),np.array(q,float); return Kurve(lambda t:p+(q-p)*t,0,1,v)
def form(K,r=.03):   # geschlossener Umriss im Uhrzeigersinn (y oben); r = Zahl oder Liste je Ecke i (zwischen Kante i und i+1)
    n=len(K); rr=[r]*n if np.isscalar(r) else r; E=[]
    for i in range(n):   # Schnittpunkte der versetzten Kanten
        k,q=K[i],K[(i+1)%n]; u=np.linspace(-.03,1.03,420); A=np.array([k(k.a+(k.b-k.a)*x) for x in u]); B=np.array([q(q.a+(q.b-q.a)*x) for x in u]); a,b=A[:-1,None],A[1:,None]; c,d=B[None,:-1],B[None,1:]; X=lambda o,e,f:(e-o)[...,0]*(f-o)[...,1]-(e-o)[...,1]*(f-o)[...,0]; tr=np.argwhere((X(a,b,c)*X(a,b,d)<0)&(X(c,d,a)*X(c,d,b)<0)); assert len(tr),f'Ecke {i} nicht gefunden'; j=min(tr,key=lambda t:t[1]-t[0])
        v,_,ok,_=fsolve(lambda x:k(k.a+(k.b-k.a)*x[0])-q(q.a+(q.b-q.a)*x[1]),[u[j[0]],u[j[1]]],full_output=True); assert ok==1,f'Ecke {i} ungenau'; E.append(v)
    S=[]
    for i in range(n):
        k=K[i]; t0,t1=E[i-1][1],E[i][0]; assert t1>t0,f'Kante {i} verschwindet'; S.append([t0,t1])
    seg=[]; run=[]
    for i in range(n):   # Ausrundung: Mittelpunkt mit Abstand r zu beiden Kanten
        k,q,ra=K[i],K[(i+1)%n],rr[i]; inn=lambda c,x:(lambda t:c(t)+ra*np.array([c.tan(t)[1],-c.tan(t)[0]]))(c.a+(c.b-c.a)*x)
        lk=max(1e-6,np.hypot(*(k(k.b)-k(k.a)))); lq=max(1e-6,np.hypot(*(q(q.b)-q(q.a)))); c=np.clip(k.tan(k.a+(k.b-k.a)*E[i][0])@q.tan(q.a+(q.b-q.a)*E[i][1]),-1,1); z=ra*np.tan(np.arccos(c)/2)
        v,_,ok,_=fsolve(lambda x:inn(k,x[0])-inn(q,x[1]),[E[i][0]-z/lk,E[i][1]+z/lq],full_output=True); assert ok==1,f'Rundung {i}'; run.append((v,inn(k,v[0])))
    for i in range(n):
        k=K[i]; t0,t1=run[i-1][0][1],run[i][0][0]; assert t1>t0,f'Kante {i} zu kurz für die Rundung'; seg.append(('k',k,k.a+(k.b-k.a)*t0,k.a+(k.b-k.a)*t1)); q=K[(i+1)%n]; seg.append(('r',rr[i],q(q.a+(q.b-q.a)*run[i][0][1])))
    return seg
def _bez(P,t0,t1):   # ein kubischer Bogen mit vorgegebenen Endrichtungen
    u=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; u/=u[-1]
    for _ in range(12):
        B=np.array([(1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3]); A1,A2=B[1][:,None]*t0,B[2][:,None]*-t1; R=P-(B[0]+B[1])[:,None]*P[0]-(B[2]+B[3])[:,None]*P[-1]; m=np.array([[np.sum(A1*A1),np.sum(A1*A2)],[np.sum(A1*A2),np.sum(A2*A2)]]); a,b=np.linalg.solve(m,[np.sum(A1*R),np.sum(A2*R)]); C=np.array([P[0],P[0]+a*t0,P[-1]-b*t1,P[-1]]); Q=B.T@C; d1=3*((1-u)**2)[:,None]*(C[1]-C[0])+6*(u*(1-u))[:,None]*(C[2]-C[1])+3*(u**2)[:,None]*(C[3]-C[2]); e=Q-P; u=np.clip(u-np.sum(e*d1,1)/np.maximum(np.sum(d1*d1,1),1e-9),0,1); u[0],u[-1]=0,1
    return C,np.abs(e).max()
def fz(v): v=round(v,2); return str(int(v)) if v==int(v) else f'{v:.2f}'.rstrip('0')
def svg(seg,g,cx,cy):
    q=lambda p:f'{fz(cx+g*p[0])} {fz(cy-g*p[1])}'; d='M'+q(seg[0][1](seg[0][2]))
    def bogen(k,a,b,tiefe=0):
        P=np.array([k(t) for t in np.linspace(a,b,60)]); C,e=_bez(P,k.tan(a),k.tan(b))
        if e>3e-4 and tiefe<4: m=(a+b)/2; return bogen(k,a,m,tiefe+1)+bogen(k,m,b,tiefe+1)
        return 'C'+' '.join(q(c) for c in C[1:])
    for s in seg: d+=bogen(*s[1:]) if s[0]=='k' else f'A{fz(s[1]*g)} {fz(s[1]*g)} 0 0 1 {q(s[2])}'
    return d+'Z'
