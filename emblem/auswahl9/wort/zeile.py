# Die flache Zeile „function.“: dieselben Buchstaben wie auf der Kugel, gerade gelegt (Grundlinie y = 0, x-Höhe X)
import numpy as np
from kugel import pfadtext
def umriss(P,kr=.58):
    n=len(P); V=[np.array(p[:2],float) for p in P]; r=[p[2] if len(p)>2 else 0 for p in P]; ein=[];aus=[];S=[]
    for i in range(n):
        a,b,c=V[i-1],V[i],V[(i+1)%n]; ein.append(b+(a-b)/np.linalg.norm(a-b)*r[i]); aus.append(b+(c-b)/np.linalg.norm(c-b)*r[i])
    for i in range(n):
        if r[i]: b=V[i]; S.append((ein[i],ein[i]+(b-ein[i])*kr,aus[i]+(b-aus[i])*kr,aus[i]))
        p,q=aus[i],ein[(i+1)%n]
        if np.linalg.norm(q-p)>1e-6: S.append((p,p+(q-p)/3,p+(q-p)*2/3,q))
    return S
def wort(X=100,s=27,q=24,w=84,R=36,r=11,A=140,sp=13,g=10,text='function.',punkt=None):
    e=0; d=[]; x=0; kasten={}
    def setz(P,b,nach=0):
        nonlocal x; d.extend(umriss([(p[0]+x,-p[1],*p[2:]) for p in k]) for k in P); return b
    for i,c in enumerate(text):
        x0=x
        if c in 'uno':
            if c=='u': P=[[(0,X),(s,X),(s,q,r),(w-s,q,r),(w-s,X),(w,X),(w,0),(0,0,R)]]
            if c=='n': P=[[(0,X),(w,X,R),(w,0),(w-s,0),(w-s,X-q,r),(s,X-q,r),(s,0),(0,0)]]
            if c=='o': P=[[(0,X,R),(w,X,R),(w,0,R),(0,0,R)],[(s,X-q,r),(s,q,r),(w-s,q,r),(w-s,X-q,r)]]
            b=w
        if c=='c':
            b=w-5; l=q+11; P=[[(0,X,R),(b,X,R),(b,X-l-2),(b-s,X-l-2),(b-s,X-q,r),(s,X-q,r),(s,q,r),(b-s,q,r),(b-s,l+2),(b,l+2),(b,0,R),(0,0,R)]]
        if c=='f':
            n=11; b=n+s+24; P=[[(n,A,R),(b,A),(b,A-q),(n+s,A-q,r),(n+s,X),(b-1,X),(b-1,X-q+2),(n+s,X-q+2),(n+s,0),(n,0),(n,X-q+2),(0,X-q+2),(0,X),(n,X)]]
        if c=='t':
            n=11; b=n+s+25; P=[[(n,A-10),(n+s,A-10),(n+s,X),(b,X),(b,X-q+2),(n+s,X-q+2),(n+s,q,r),(b,q),(b,0),(n,0,R),(n,X-q+2),(0,X-q+2),(0,X),(n,X)]]
        if c=='i': b=s; P=[[(0,X),(s,X),(s,0),(0,0)],[(0,A),(s,A),(s,X+g),(0,X+g)]]
        if c=='.': b=s+1; P=[[(0,s),(b,s),(b,0),(0,0)]]
        setz(P,b); kasten[i]=(x,x+b)
        paar=text[i:i+2]; x+=b+sp+{'fu':-1,'ct':-3,'ti':-1,'n.':-1}.get(paar,0)
    ende=max(v[1] for v in kasten.values())
    return dict(d=pfadtext(d),breite=ende,kasten=kasten)
