from ext import *
import base64
from collections import defaultdict
out='window.HEADS={};\n'
for key,n,i,y0 in [('m','Superhero_Male_FullBody',2,1.44),('f','Superhero_Female_FullBody',2,1.40)]:
    q=load(n)[i]; P,F=weld(q[2],q[3]); 
    keep=(P[F][:,:,1].max(1)>y0)&(np.abs(P[F][:,:,0]).max(1)<0.2); F=F[keep]
    # groesste Zusammenhangskomponente
    par=np.arange(len(P))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for a,b,c in F: par[f(a)]=f(b); par[f(b)]=f(c)
    r=np.array([f(a) for a in F[:,0]]); u,c=np.unique(r,return_counts=True); print(key,len(F),sorted(c)[::-1][:8])
    us=np.unique(F); mp=-np.ones(len(P),int); mp[us]=np.arange(len(us)); P=P[us];F=mp[F]
    for _ in range(2): P,F=loop(P,F)
    fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros_like(P)
    for k in range(3): np.add.at(N,F[:,k],fn)
    N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    print(P.shape,F.shape,P.min(0),P.max(0))
    e=lambda a,t:base64.b64encode(a.astype(t).tobytes()).decode()
    out+=f"HEADS.{key}={{p:'{e(P,'f4')}',n:'{e(N,'f4')}',i:'{e(F,'u4')}'}};\n"
open('heads.js','w').write(out)
