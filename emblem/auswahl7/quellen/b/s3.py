from lib import *
import glob,os
for f in glob.glob('sk3/*'): os.remove(f)
os.makedirs('sk3',exist_ok=True)
def out(n,g): svg(fit(g),f'sk3/{n}.svg')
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
out('a3',U([par(190,175,[60]*3,[28]*2,28),ell(0,0,104)]).intersection(D))
out('a3lid',U([par(190,175,[60]*3,[28]*2,28),iris(190,175,140,-55,26)]).intersection(D))
out('a4lid',U([par(185,165,[42]*4,[24]*3,24),iris(185,165,130,-50,24)]).intersection(D))
out('a3steil',U([par(175,215,[60]*3,[28]*2,28),iris(175,215,140,-70,28)]).intersection(D))
out('a3tief',U([par(165,175,[68,68,68],[28]*2,28),iris(165,175,120,-60,26)]).intersection(D))
out('a2',U([par(200,185,[100]*2,[36],36),iris(200,185,145,-55,30)]).intersection(D))
# fett 2 Baender
def fett(S,A,w,gap,r,dy,W,lid=1):
    return U([par(S,A,[w],[],gap),iris(S,A,r,dy,gap) if lid else ell(0,dy,r)]).intersection(box(-W,-999,W,999))
out('q1',fett(170,150,150,34,115,-45,430)); out('q2',fett(150,190,150,34,115,-60,430)); out('q3',fett(140,230,130,32,110,-70,430)); out('q4',fett(190,150,190,36,120,-45,430))
# e: Echo, runde Spitzen
def e(S,A,w,gp,n,r,W=440,cr=9):
    up=U([ober(S,A,k*(w+gp)).difference(ober(S,A,k*(w+gp)+w)) for k in range(n)]); g=U([up,m(up)]).intersection(box(-W,-999,W,999)); g=g.buffer(cr).buffer(-2*cr).buffer(cr); return U([g,r])
out('e1',e(150,235,48,30,4,ell(0,0,112))); out('e2',e(165,170,50,30,4,ell(0,0,105))); out('e3',e(120,260,54,32,3,ell(0,0,95),400))
# Netz mit Vollmaske
def x_or(S,A,w,gp,n,r):
    up=U([ober(S,A,k*(w+gp)).difference(ober(S,A,k*(w+gp)+w)) for k in range(n)]);g=up.symmetric_difference(m(up)).intersection(D); return U([g.buffer(-9).buffer(9),r])
out('x1',x_or(185,170,50,50,5,ell(0,0,105)));out('x2',x_or(130,170,56,56,5,ell(0,0,90)))
# k: Scheibe, gedaempft
t=X(-4*pi,4*pi,3000)
def k(S,a,p): y=a*np.abs(np.cos(t))*p(np.abs(t)); return ell(0,0,450).difference(under(t*S,-y-10,y+10))
out('k1',U([k(125,230,lambda q:np.where(q<pi/2,1,np.where(q<1.5*pi,.55,.3))),ell(0,-20,112).difference(ell(0,0,0.1))]))
kk=k(190,230,lambda q:1+0*q);out('k2',U([kk,iris(190,230,150,-85,26)]))
