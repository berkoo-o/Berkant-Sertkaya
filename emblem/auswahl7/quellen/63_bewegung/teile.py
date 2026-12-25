import re,json,numpy as np
d=re.search(r' d="([^"]+)"',open('/tmp/claude-0/s/292135342584/scratchpad/emblem/t/e/1.svg').read()).group(1)
T=[]
for s in re.split(r'(?=M)',d):
    n=list(map(float,re.findall(r'-?[\d.]+',s)))
    if n: T.append(np.array(n).reshape(-1,2))
lid=max(T,key=lambda t:np.ptp(t[:,0])); T=[t for t in T if t is not lid]
pup=min(T,key=lambda t:abs(t[:,0].min()-359)); T=[t for t in T if t is not pup]
b=pup[(pup[:,1]>480)]; A=np.c_[2*b,np.ones(len(b))]; x=np.linalg.lstsq(A,(b**2).sum(1),rcond=None)[0]; c=x[:2]; r=np.sqrt(x[2]+c@c)
print('Mitte',c.round(2),'Radius',r.round(2),'Fehler',np.abs(np.hypot(*(b-c).T)-r).max().round(2))
S=[]
for t in T:
    q=t-c; w=np.degrees(np.arctan2(q[:,1],-q[:,0]))  # 0 = links, 90 = unten, 180 = rechts
    rr=np.hypot(*q.T); S.append(dict(p=t.tolist(),w0=w.min(),w1=w.max(),r0=rr.min(),r1=rr.max()))
S.sort(key=lambda s:s['w0'])
for s in S: print({k:round(v,1) for k,v in s.items() if k!='p'})
a=np.vstack([lid,pup]+T); print('Lid',lid.min(0),lid.max(0),'alles',a.min(0),a.max(0))
json.dump(dict(c=c.tolist(),r=float(r),lid=lid.tolist(),pup=pup.tolist(),S=S),open('/tmp/claude-0/s/292135342584/scratchpad/emblem/t/a63/teile.json','w'))
