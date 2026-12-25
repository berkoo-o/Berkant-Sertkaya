from lib import *
import glob,os
for f in glob.glob('sk4/*'): os.remove(f)
os.makedirs('sk4',exist_ok=True)
def out(n,g): svg(fit(g),f'sk4/{n}.svg')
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
out('a_1',steil(172,218,60,28,146,-62)); out('a_2',steil(172,218,60,28,118,0,lid=0)); out('a_3',steil(168,205,66,32,150,-72,gi=30)); out('a_4',steil(180,240,64,32,165,-85,gi=34))
out('a_5',steil(172,205,48,24,140,-62,n=4))
# Gewebe
def gewebe(S,A,w,g,n,r,gap=18,clip=D,dy=0,lid=0):
    B=[ober(S,A,k*(w+g)).difference(ober(S,A,k*(w+g)+w)) for k in range(n)];C=[m(q) for q in B]; P=[]
    for i,b in enumerate(B):
        P.append(b.difference(U([c.buffer(gap) for j,c in enumerate(C) if (i+j)%2])))
    for j,c in enumerate(C):
        P.append(c.difference(U([b.buffer(gap) for i,b in enumerate(B) if (i+j)%2==0])))
    return U(P+[iris(S,A,r,dy,g) if lid else ell(0,dy,r)]).intersection(clip)
out('w1',gewebe(150,200,46,40,5,ell and 104)); out('w2',gewebe(130,220,56,46,4,98)); out('w3',gewebe(175,170,50,44,4,104)); out('w4',gewebe(120,200,66,52,3,92,20)); out('w5',gewebe(143,230,60,48,3,120,20,box(-449,-999,449,999),-50,1))
# fett, genau eine Periode
def kont(S,A,w0,w1,p,ph): 
    t=X(-ph,ph);return band(t*S,-A*np.cos(t),w0+w1*np.abs(np.cos(t))**p)
def fk(S,A,w0,w1,p,gap,r,dy,lid=1,gi=30):
    u_=kont(S,A,w0,w1,p,pi*1.2);d_=m(u_); W=S*pi; c=box(-W,-999,W,999)
    e=under(X(-pi/2,pi/2)*S,-A*np.cos(X(-pi/2,pi/2)),A*np.cos(X(-pi/2,pi/2)))
    i=ell(0,dy,r); 
    if lid: i=i.difference(u_.buffer(gi)).difference(d_.buffer(gi))
    return U([u_.difference(d_.buffer(gap).intersection(L)),d_.difference(u_.buffer(gap).intersection(RR)),i]).intersection(c)
out('q_1',fk(143,300,130,0,1,32,112,-70)); out('q_2',fk(143,300,84,90,1.5,30,112,-70)); out('q_3',fk(143,330,104,90,1.5,30,125,-40)); out('q_4',fk(143,240,110,70,1.5,30,105,-50)); out('q_5',fk(143,300,84,90,1.5,30,100,0,0))
