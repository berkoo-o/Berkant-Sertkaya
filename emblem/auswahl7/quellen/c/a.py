from lib import *
import sys,os
def herm(p,tp,q,tq,h1,h2,n=60): p,tp,q,tq=map(lambda z:np.array(z,float),(p,tp,q,tq)); return bez(p,p+tp*h1,q-tq*h2,q,n=n)
def build(k=3,R=450,w=62,yl=212,edge=115,rl=90,sx=225,pw=2.0,gap=20,up=True,closed=False,tail=None,cy=0,ym=None,rx=None,h=.7,inset=.40):
    ym=ym or R-w/2; ctr=np.r_[0,np.linspace(yl,ym,k)]; Re=R-w/2
    def y(v,X): s=np.sign(v);a=abs(v); return s*(a*edge+(ctr[a]-a*edge)*np.exp(-np.abs(X/sx)**pw))
    def slope(v,x): return (y(v,x+.5)-y(v,x-.5))
    vs=list(range(-k,k+1)); n=len(vs)
    # Kehren: gemeinsames Ende je Paar, Aussenrand beruehrt Kreis
    turn=[]
    for i in range(n-1):
        ym_=(abs(vs[i])+abs(vs[i+1]))/2*edge
        xo=math.sqrt(max(Re**2-(ym_)**2,0)); turn.append(xo)
    P=[]
    for i,v in enumerate(vs):
        d=1 if i%2==0 else -1
        xL=-(turn[i-1] if (i>0 and d>0) else turn[i] if (d<0 and i<n-1) else 0) 
        # Enden: links/rechts
        left = turn[i-1] if d>0 and i>0 else (turn[i] if d<0 and i<n-1 else None)
        right= turn[i] if d>0 and i<n-1 else (turn[i-1] if d<0 and i>0 else None)
        e=math.sqrt(max(Re**2-(abs(v)*edge)**2,0))
        a=-(left-edge*inset*1.25) if left else -(e*.92)
        b=(right-edge*inset*1.25) if right else (e*.92 if tail is None else tail)
        if v: 
            X=np.linspace(a,b,200)[::d]; P.append(np.c_[X,y(v,X)])
        else:
            s=-1 if up else 1; y0=s*rl; 
            q1=bez((d*a if d>0 else b,0),(-d*rl*2.7,0),(-d*rl*1.25,y0),(0,y0),n=90)
            q1=bez((-d*(-a if d>0 else b),0),(-d*rl*2.9,0),(-d*rl*1.35,y0),(0,y0),n=90)
            q2=bez((0,y0),(d*rl*1.35,y0),(d*rl*2.9,0),(d*(b if d>0 else -a),0),n=90)
            t=np.linspace(0,2*pi,241); c=np.c_[d*rl*np.sin(t),y0*np.cos(t)]
            P.append(('L',q1,c,q2))
    first=[];second=[];cur=first
    for i,p in enumerate(P):
        if isinstance(p,tuple):
            _,q1,c,q2=p; seg0=q1[0];t0=np.array([1. if i%2==0 else -1,0]); 
        else: seg0=p[0]; t0=(p[1]-p[0]); t0/=np.linalg.norm(t0)
        if i>0:
            pr=cur[-1]; tp=pr[-1]-pr[-2]; tp/=np.linalg.norm(tp); d=1 if (i-1)%2==0 else -1
            H=abs(seg0[1]-pr[-1][1]); xo=d*turn[i-1]
            m=np.array([xo,(seg0[1]+pr[-1][1])/2]); dn=np.array([0,1.])
            cur.append(herm(pr[-1],tp,m,dn,abs(xo-pr[-1][0])*h,H*.28)[1:]); cur.append(herm(m,dn,seg0,t0,H*.28,abs(xo-seg0[0])*h)[1:])
        if isinstance(p,tuple):
            cur+= [q1,c[1:121]]; cur=second; cur+=[c[120:],q2[1:]]
        else: cur.append(p[1:] if i else p)
    A=np.vstack(first);B=np.vstack(second); return A,B,(q1,c,q2)
def ink(A,B,parts,w,gap,closed=False,W=None):
    f=lambda L:LineString(L).buffer(w/2,quad_segs=32)
    q1,c,q2=parts; a=f(A);b=f(B)
    T=LineString(np.vstack([c[150:],q2])).buffer(w/2+gap,cap_style='flat',quad_segs=32)
    cut=LineString(np.vstack([q1,c[:75]])).buffer(w/2+1,cap_style='flat')
    if closed: 
        r=LineString(c).buffer(w/2,quad_segs=32); return unary_union([a.difference(LineString(c).buffer(w/2+gap,quad_segs=32).intersection(cut.buffer(2))),b,r])
    # Schlaufe laeuft unter dem oberen Zug durch
    return unary_union([a.difference(T),b])
if __name__=='__main__':
    os.makedirs('ska',exist_ok=True); [os.remove('ska/'+f) for f in os.listdir('ska')]
    V={'a1':dict(),'a2':dict(cl=1),'a3':dict(cl=1,up=False),'a4':dict(cl=1,w=66,yl=222,rl=94,edge=112),'a5':dict(cl=1,k=2,w=92,yl=255,edge=165,rl=112,sx=250,gap=26),'a6':dict(cl=1,tail=430),'a7':dict(cl=1,k=4,w=46,yl=190,edge=90,rl=84,sx=210,gap=18),'a8':dict(cl=1,w=62,yl=225,edge=104,rl=100,sx=200,pw=2.6)}
    for n,k in V.items():
        k=dict(k);cl=k.pop('cl',0); r=build(**k); w=k.get('w',62); g=ink(*r,w,k.get('gap',20),cl); svg(fit(g),f'ska/{n}.svg')
