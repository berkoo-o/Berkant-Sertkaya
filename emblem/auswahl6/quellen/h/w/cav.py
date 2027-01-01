import re,base64,numpy as np
from scipy.spatial import cKDTree
s=open('heads.js').read(); e=open('eyes.js').read()
g=lambda k,f,src,t:np.frombuffer(base64.b64decode(re.search(r"HEADS\."+k+r"=\{.*?"+f+r":'([^']+)'",src).group(1)),t)
P=g('f','p',s,'f4').reshape(-1,3);N=g('f','n',s,'f4').reshape(-1,3);PE=g('e','p',e,'f4').reshape(-1,3);NE=g('e','n',e,'f4').reshape(-1,3)
A=np.concatenate([P,PE]);T=cKDTree(A)
def cav(X,Nx):
    o=np.zeros(len(X))
    for r,w in ((.007,.45),(.018,.55)):
        for i,j in enumerate(T.query_ball_point(X,r)):
            d=A[j]-X[i]; l=np.linalg.norm(d,axis=1); m=l>1e-5
            if m.any():
                c=(d[m]@Nx[i])/l[m]; o[i]+=w*np.clip(c,0,None).mean()-w*.35*np.clip(-c,0,None).mean()
    return o
a,b=cav(P,N),cav(PE,NE); print(np.percentile(a,[1,10,50,90,99]),np.percentile(b,[1,50,99]))
f=lambda x:base64.b64encode(x.astype('f4').tobytes()).decode()
open('cav.js','w').write(f"HEADS.f.c='{f(a)}';HEADS.e.c='{f(b)}';\n")
