from ext import *; import base64
from scipy.spatial import cKDTree
q=load('Superhero_Female_FullBody')[2]; P,F=weld(q[2],q[3]); keep=P[F][:,:,0].min(1)>0.46; F=F[keep]; us=np.unique(F); mp=-np.ones(len(P),int); mp[us]=np.arange(len(us)); P=P[us];F=mp[F]
for _ in range(3): P,F=loop(P,F)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
X,Y,Z=P[:,2].copy(),P[:,0].copy(),P[:,1].copy()
hw=Y>.62; Zc=Z[hw].mean(); 
tip=np.interp(X,[-.097,-.085,-.072,-.060,-.050,-.036,-.027,-.010],[.800,.803,.821,.824,.833,.834,.817,.818])
K=.70
u=np.where(Y>K,(Y-K)/(tip-K),(Y-K)/.12); v=(X+.0985)/(.105)      # Laengs- und Querkoordinate der Borsten
# Daumen
bx,by=-.020,.652; tx,ty=.021,.728; L=np.hypot(tx-bx,ty-by); d=np.array([tx-bx,ty-by])/L; n=np.array([d[1],-d[0]])
al=(X-bx)*d[0]+(Y-by)*d[1]; pe=(X-bx)*n[0]+(Y-by)*n[1]
w=ss(-.006,.004,X+.30*np.clip(.705-Y,0,1))*ss(.63,.68,Y)*(Y<.745)
ut=al/L*1.02; u=u*(1-w)+w*ut; v=v*(1-w)+w*(1.0+ (pe+.004)/.105)
# Spreizen und Strecken
th=np.radians(24)*w*ss(.0,.35,al/L); cx,cy=bx+d[0]*.01,by+d[1]*.01; c,s=np.cos(th),np.sin(th); X1=cx+(X-cx)*c+(Y-cy)*s; Y1=cy-(X-cx)*s+(Y-cy)*c
ex=.050*np.clip((u-.62)/.38,0,1.1)**1.6; dr=np.radians(24); d2=np.array([d[0]*np.cos(dr)+d[1]*np.sin(dr),-d[0]*np.sin(dr)+d[1]*np.cos(dr)]); X1=X1+w*(np.maximum(al,0)*.2+ex*.8)*d2[0]; Y1=Y1+w*(np.maximum(al,0)*.2+ex*.8)*d2[1]
m=(1-w)*(np.clip(Y-K,0,1)+ex); a=(X+.052)*4.8+.0; X2=X1+m*np.tan(a)*1.; Y2=Y1+(1-w)*(np.clip(Y-K,0,1)*.10+ex)
# Hand etwas breiter, Unterarm in einem Bogen nach links unten
X2=(X2+.05)*1.12; Y2=Y2-.70; 
# leichte Woelbung der Finger nach vorn/hinten
Z2=(Z-Zc); Z2=Z2+ .9*np.clip(Y2,0,1)**2*np.where(w>.5,0,1)+ .012*np.cos((v-.5)*3)
b=np.clip(-.055-Y2,0,1); R=.16; an=np.minimum(b/R,1.25); 
# Biegung um Mittelpunkt links: Achse laeuft auf Kreis
px=-R*(1-np.cos(an))-np.maximum(b-1.25*R,0)*np.sin(1.25); py=-.055-R*np.sin(an)-np.maximum(b-1.25*R,0)*np.cos(1.25)
XX=np.where(b>0,px+X2*np.cos(an),X2); YY=np.where(b>0,py-X2*np.sin(an)*1.0,Y2)
Q=np.c_[XX,YY,Z2]
fn=np.cross(Q[F[:,1]]-Q[F[:,0]],Q[F[:,2]]-Q[F[:,0]]); N=np.zeros_like(Q)
for k in range(3): np.add.at(N,F[:,k],fn)
N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
T=cKDTree(Q); o=np.zeros(len(Q))
for r,wg in ((.005,.5),(.012,.5)):
    for i,j in enumerate(T.query_ball_point(Q,r)):
        dd=Q[j]-Q[i]; l=np.linalg.norm(dd,axis=1); mm=l>1e-5
        if mm.any(): c_=(dd[mm]@N[i])/l[mm]; o[i]+=wg*np.clip(c_,0,None).mean()-wg*.35*np.clip(-c_,0,None).mean()
e=lambda a,t:base64.b64encode(a.astype(t).tobytes()).decode()
H=np.c_[u,v,np.full(len(u),1.)]
print(Q.min(0),Q.max(0),u.min(),u.max(),v.min(),v.max()); open('hand.js','w').write(f"window.HEADS=window.HEADS||{{}};HEADS.h={{p:'{e(Q,'f4')}',n:'{e(N,'f4')}',i:'{e(F,'u4')}',c:'{e(o,'f4')}',h:'{e(H,'f4')}'}};\n")
