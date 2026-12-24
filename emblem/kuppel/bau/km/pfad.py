# Polygonring -> SVG-Pfad: echte Geraden als L, glatte Stuecke als kubische Bezier (Toleranz .02)
import sys,numpy as np
sys.path.insert(0,'/tmp/claude-0/s/292135342584/scratchpad/emblem/p/ka')
from fit import _fit
def ring(c,tol=.02,eck=6,lang=9):
    P=np.array(c)[:-1,:2]; o=[P[0]]
    for q in P[1:]:
        if np.hypot(*(q-o[-1]))>.02: o.append(q)
    if np.hypot(*(o[0]-o[-1]))<=.02: o.pop()
    P=np.array(o); w=lambda P:np.degrees(np.abs((lambda a,b:np.arctan2(a[:,0]*b[:,1]-a[:,1]*b[:,0],(a*b).sum(1)))(P-np.roll(P,1,0),np.roll(P,-1,0)-P)))
    # kollineare Punkte entfernen
    while True:
        k=w(P)>.004
        k|=~np.roll(k,1)  # nie zwei Nachbarn gleichzeitig
        if k.all(): break
        P=P[k]
    n=len(P); E=np.roll(P,-1,0)-P; ln=np.hypot(*E.T); T=E/ln[:,None]; W=w(P)
    L=ln>lang; brk=[i for i in range(n) if L[i] or L[i-1] or W[i]>eck]
    if not brk: brk=[0]
    s=f'M{P[brk[0]][0]:.2f} {P[brk[0]][1]:.2f}'
    for j,i in enumerate(brk):
        e=brk[(j+1)%len(brk)]; e=e if e>i else e+n; X=P[[m%n for m in range(i,e+1)]]
        if len(X)==2: s+=f'L{X[-1][0]:.2f} {X[-1][1]:.2f}'; continue
        ta=T[i-1] if L[i-1] and W[i]<=eck else None; te=T[e%n] if L[e%n] and W[e%n]<=eck else None
        def tan(a,b,c): # Tangente im Punkt a aus Kreis durch a,b,c
            u=b-a; v=c-a; x=u/np.hypot(*u); y=(c-b)/np.hypot(*(c-b)); d=np.arctan2(x[0]*y[1]-x[1]*y[0],x@y)*np.hypot(*u)/np.hypot(*(c-a)); return np.array([x[0]*np.cos(-d)-x[1]*np.sin(-d),x[0]*np.sin(-d)+x[1]*np.cos(-d)])
        if ta is None: ta=tan(*X[:3])
        if te is None: te=-tan(X[-1],X[-2],X[-3])
        q=[]; _fit(X,ta,-te,tol,q); s+=''.join('C'+' '.join(f'{x:.2f} {y:.2f}' for x,y in k[1:]) for k in q)
    return s+'Z'
