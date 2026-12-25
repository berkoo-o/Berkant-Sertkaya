from lib import *
import glob,os
for f in glob.glob('sk5/*'): os.remove(f)
os.makedirs('sk5',exist_ok=True)
def out(n,g): svg(fit(g),f'sk5/{n}.svg')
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
out('m1',web(150,240,50,40,3,110)); out('m2',web(150,240,46,34,4,118,mode='frei')); out('m3',web(170,190,50,36,3,112)); out('m4',web(140,200,44,34,4,100)); out('m5',web(150,240,56,40,3,112,mode='frei'))
out('m6',web(170,200,60,34,2,118)); out('m7',web(160,220,70,40,2,118,mode='frei',gap=24)); out('m8',web(150,230,44,34,3,130,-60,1,wa=70)); out('m9',web(170,170,52,36,3,105,mode='frei')); out('m10',web(130,250,60,44,3,100,mode='frei',par0=1))
def a(S,A,w,g,r,dy,gi,R=450): return U([par(S,A,[w]*3,[g]*2,g),ell(0,dy,r).difference(ober(S,A,0).buffer(gi))]).intersection(ell(0,0,R))
out('n1',a(172,215,62,30,128,-28,30));out('n2',a(172,215,62,30,122,-14,30));out('n3',a(172,215,62,30,135,-50,30));out('n4',a(172,215,62,30,112,0,30));out('n5',a(172,205,68,32,170,-105,32))
