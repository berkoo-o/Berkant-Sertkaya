# Schneider: glatte Polygonringe -> kubische Bezier, Toleranz tol
import numpy as np
def _bez(c,t): t=t[:,None]; return (1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3]
def _fit(P,a,b,tol,out,tief=0):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; L=d[-1]; t=d/L
    for it in range(12):
        B1=3*(1-t)**2*t; B2=3*(1-t)*t*t; B0=(1-t)**3+B1; B3=t**3+B2
        A1=a*B1[:,None]; A2=b*B2[:,None]; R=P-P[0]*B0[:,None]-P[-1]*B3[:,None]
        M=np.array([[np.sum(A1*A1),np.sum(A1*A2)],[np.sum(A1*A2),np.sum(A2*A2)]]); v=np.array([np.sum(A1*R),np.sum(A2*R)])
        try: s=np.linalg.solve(M,v)
        except np.linalg.LinAlgError: s=np.array([L/3,L/3])
        if s.min()<L*.05 or s.max()>L: s=np.array([L/3,L/3])
        c=np.array([P[0],P[0]+a*s[0],P[-1]+b*s[1],P[-1]]); D=_bez(c,t)-P; e=np.hypot(*D.T)
        if e.max()<tol: out.append(c); return
        d1=3*((1-t)**2)[:,None]*(c[1]-c[0])+6*((1-t)*t)[:,None]*(c[2]-c[1])+3*(t*t)[:,None]*(c[3]-c[2])
        d2=6*(1-t)[:,None]*(c[2]-2*c[1]+c[0])+6*t[:,None]*(c[3]-2*c[2]+c[1]); q=(d1**2).sum(1)+(D*d2).sum(1)
        t=np.clip(t-(D*d1).sum(1)/np.where(abs(q)<1e-9,1e-9,q),0,1)
    if len(P)<5: out.append(np.array([P[0],P[0]+(P[-1]-P[0])/3,P[-1]-(P[-1]-P[0])/3,P[-1]])); return
    k=int(np.clip(np.argmax(e),2,len(P)-3)); m=P[k+1]-P[k-1]; m/=np.hypot(*m); _fit(P[:k+1],a,-m,tol,out); _fit(P[k:],m,b,tol,out)
def ring(c,tol=.02):
    P=np.array(c)[:-1,:2]; o=[P[0]]
    for q in P[1:]:
        if np.hypot(*(q-o[-1]))>.05: o.append(q)
    if np.hypot(*(o[0]-o[-1]))<=.05: o.pop()
    P=np.array(o); n=len(P); E=np.roll(P,-1,0)-P; ln=np.hypot(*E.T); T=E/ln[:,None]
    w=np.abs(np.arctan2(np.roll(T,1,0)[:,0]*T[:,1]-np.roll(T,1,0)[:,1]*T[:,0],(np.roll(T,1,0)*T).sum(1)))
    hi=w/np.minimum(ln,np.roll(ln,1))>.09          # Punkte auf Eckrundungen (Radius 6)
    # Kante i (P[i]->P[i+1]) gehoert zur Rundung, wenn beide Enden gekruemmt sind
    k=np.where(ln>12,2,(hi&np.roll(hi,-1)&(ln<1.0)).astype(int))   # 0 Kurve, 1 Rundung, 2 Gerade
    b=[i for i in range(n) if k[i]!=k[i-1]]; s=''
    for j,i in enumerate(b):
        e=b[(j+1)%len(b)]; e=e if e>i else e+n; Q=P[[m%n for m in range(i,e+1)]]
        ta=T[i] if k[i]>k[i-1] and k[i]==2 or k[i]==0 and k[i-1]==1 else T[i-1]; e%=n; te=T[e-1] if k[e-1]==0 and k[e]==1 else T[e]
        if not s: s=f'M{Q[0][0]:.2f} {Q[0][1]:.2f}'
        if len(Q)==2 or np.abs((Q-Q[0])@np.array([-(Q[-1]-Q[0])[1],(Q[-1]-Q[0])[0]])).max()/np.hypot(*(Q[-1]-Q[0]))<.01: s+=f'L{Q[-1][0]:.2f} {Q[-1][1]:.2f}'; continue
        o=[]; _fit(Q,ta,-te,tol,o); s+=''.join('C'+' '.join(f'{x:.2f} {y:.2f}' for x,y in q[1:]) for q in o)
    return s+'Z'
