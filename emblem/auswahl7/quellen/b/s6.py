from lib import *
import glob,os
for f in glob.glob('sk6/*'): os.remove(f)
os.makedirs('sk6',exist_ok=True)
def out(n,g): svg(fit(g),f'sk6/{n}.svg')
X=lambda a,b,n=1600: np.linspace(a,b,n)
L=box(-2999,-2999,0,2999);RR=box(0,-2999,2999,2999);m=lambda g:AF.scale(g,1,-1,origin=(0,0))
def ober(S,A,o,ph=2.4*pi):
    """Flaeche oberhalb der um o nach oben versetzten Kurve (echte Parallele)"""
    x=X(-ph,ph); f=under(x*S,-A*np.cos(x),np.full_like(x,2500)); return box(-2999,-2999,2999,2999).difference(f.buffer(o,quad_segs=64)) if o else box(-2999,-2999,2999,2999).difference(f)
def par(S,A,ws,gs,gap):
    o=0;b=[]
    for w,g in zip(ws,gs+[0]): b.append(ober(S,A,o).difference(ober(S,A,o+w))); o+=w+g
    up=U(b); full=ober(S,A,0).difference(ober(S,A,o)); dn=m(up);fd=m(full)
    return U([up.difference(fd.buffer(gap).intersection(L)),dn.difference(full.buffer(gap).intersection(RR))])
def auge(S,A): return m(ober(S,A,0)).symmetric_difference(box(-2999,-2999,2999,2999)).difference(ober(S,A,0)).intersection(box(-S*pi/2,-999,S*pi/2,999))
D=ell(0,0,450)
def iris(S,A,r,dy,gap): return ell(0,dy,r).difference(ober(S,A,0).buffer(gap))
def steil(S,A,w,g,r,dy,n=3,lid=1,W=None,gi=None):
    gi=gi or g
    return U([par(S,A,[w]*n,[g]*(n-1),g),iris(S,A,r,dy,gi) if lid else ell(0,dy,r)]).intersection(D)
def lin(x): return np.where(np.abs(x)<pi/2,np.cos(x),pi/2-np.abs(x))
ALL=box(-2999,-2999,2999,2999)
def obL(S,A,o):
    x=X(-3*pi,3*pi,2400); f=under(x*S,-A*lin(x),np.full_like(x,2800)); return ALL.difference(f.buffer(o,quad_segs=96) if o else f)
def web(S,A,w,g,n,r,dy=0,lid=0,gap=18,mode='rand',par0=0,wa=None):
    wa=wa or w; ws=[w]*(n-1)+[wa]
    o=0;B=[]
    for k in range(n): B.append(obL(S,A,o).difference(obL(S,A,o+ws[k]))); o+=ws[k]+g
    o-=g; C=[m(b) for b in B]
    inn=ALL.difference(obL(S,A,o)).intersection(m(ALL.difference(obL(S,A,o))))   # grosse Mandel
    if mode=='rand':
        inn2=ALL.difference(obL(S,A,o-ws[-1]-gap)).intersection(m(ALL.difference(obL(S,A,o-ws[-1]-gap))))
        ring=inn.difference(ALL.difference(obL(S,A,o-ws[-1])).intersection(m(ALL.difference(obL(S,A,o-ws[-1])))))
        P=[ring];N=n-1
    else: P=[];N=n;inn2=inn
    for i in range(N):
        for j in range(N): pass
    for i in range(N): P.append(B[i].difference(U([C[j].buffer(gap,join_style=2) for j in range(N) if (i+j+par0)%2]+[Polygon()])).intersection(inn2))
    for j in range(N): P.append(C[j].difference(U([B[i].buffer(gap,join_style=2) for i in range(N) if (i+j+par0)%2==0]+[Polygon()])).intersection(inn2))
    I=ell(0,dy,r)
    if lid: I=I.difference(obL(S,A,0).buffer(g))
    return U(P+[I])
def a(S,A,w,g,r,dy,gi,n=3,R=450,cr=9):
    k=U([par(S,A,[w]*n,[g]*(n-1),g),ell(0,dy,r).difference(ober(S,A,0).buffer(gi))]).intersection(ell(0,0,R))
    return k.buffer(-cr).buffer(2*cr-cr)
if __name__=='__main__':
    out('p1',a(172,204,62,30,118,0,30)); out('p2',a(172,204,62,30,140,-52,30)); out('p3',a(172,204,62,30,158,-82,30));out('p4',a(172,204,62,30,190,-128,30))
    out('p5',a(176,200,66,34,150,-70,34)); out('p6',a(168,196,48,26,140,-66,26,n=4))
    out('r1',web(150,240,56,40,3,112,mode='frei')); out('r2',web(160,220,70,40,2,118,mode='frei',gap=24)); out('r3',web(150,225,60,42,3,135,-62,1,mode='frei',gap=22)); out('r4',web(135,200,64,40,3,96,mode='frei',gap=22));out('r5',web(150,215,74,42,2,115,mode='frei',gap=26,par0=1)); out('r6',web(140,215,78,44,3,100,mode='frei',gap=26))
