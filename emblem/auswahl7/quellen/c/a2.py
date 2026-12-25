from lib import *
import os
def bis(f,a,b):
    fa=f(a)
    for _ in range(50):
        m=(a+b)/2; fm=f(m)
        if (fm>0)==(fa>0): a=m
        else: b=m
    return (a+b)/2
def build(k=3,R=450,w=64,yl=218,edge=112,rl=94,sx=225,pw=2.0,start=.9,tail=None,asym=0,mid=2.8,lean=1.33,ym=None,pn=2.0,flat=0):
    nr=lambda c:(abs(c[0])**pn+abs(c[1])**pn)**(1/pn)
    Re=R-w/2; ctr=np.r_[0,np.linspace(yl,ym or Re,k)]
    vs=list(range(-k,k+1)); n=len(vs)
    y=lambda v,X:-rl*np.exp(-(np.asarray(X)/sx)**2) if v==0 else np.sign(v)*(abs(v)*edge+(ctr[abs(v)]-abs(v)*edge)*np.exp(-np.abs(X/sx)**pw))
    # Mittelzeile getrennt: am Rand waagerecht y=0
    def tan(v,x,s):
        t=np.array([1.,(y(v,x+.5)-y(v,x-.5))]); return t/np.linalg.norm(t)
    turns=[]
    for i in range(n-1):
        s=1 if i%2==0 else -1; v1,v2=vs[i],vs[i+1]
        def T(xm):
            t=tan(v1,s*xm,s)+tan(v2,s*xm,s); t/=np.linalg.norm(t)
            ymid=(y(v1,s*xm)+y(v2,s*xm))/2; nn=np.array([-t[1],t[0]])
            def hit(v): 
                q=bis(lambda q:(ymid+q*nn[1])-y(v,s*xm+q*nn[0]),-edge*2,edge*2); return np.array([s*xm+q*nn[0],ymid+q*nn[1]])
            p,q=hit(v1),hit(v2); c=(p+q)/2; r=np.linalg.norm(p-q)/2; return p,q,c,r,t
        xm=bis(lambda x:(lambda o:nr(o[2]+o[2]/np.linalg.norm(o[2])*o[3])-Re)(T(x)),40,Re-10); p,q,c,r,t=T(xm)
        a=np.linspace(0,pi,60)[:,None]; e1=(p-c); e2=s*t*r; turns.append((p,c+e1*np.cos(a)+e2*np.sin(a),q,s*t))
    first=[];second=[];cur=first;parts=None
    for i,v in enumerate(vs):
        d=1 if i%2==0 else -1
        x0=turns[i-1][2][0] if i else -d*(Re**pn-(k*edge)**pn)**(1/pn)*start
        x1=turns[i][0][0] if i<n-1 else (d*(Re**pn-(k*edge)**pn)**(1/pn)*start if tail is None else d*tail)
        if v:
            X=np.linspace(x0,x1,200); cur.append(np.c_[X,y(v,X)])
        else:
            y0=-rl
            z0=turns[i-1][2];z1=turns[i][0];h0=h1=abs(z0[0])*.36
            q1=bez(z0,z0-turns[i-1][3]*h0,(-d*rl*lean,y0),(0,y0),n=90); q2=bez((0,y0),(d*rl*lean,y0),z1-turns[i][3]*h1,z1,n=90)
            t=np.linspace(0,2*pi,241); c=np.c_[d*rl*np.sin(t),y0*np.cos(t)]
            first+=[q1,c[1:121]]; cur=second; cur+=[c[120:],q2[1:]]; parts=(q1,c,q2)
        if i<n-1: cur.append(turns[i][1])
    cl=lambda P:(lambda L:L[np.r_[True,np.linalg.norm(np.diff(L,axis=0),axis=1)>.5]])(np.vstack(P))
    def glatt(L):
        ls=LineString(L); m=int(ls.length/3); Q=np.array([ls.interpolate(j/m,normalized=True).coords[0] for j in range(m+1)])
        ker=np.exp(-.5*(np.arange(-24,25)/6.)**2); ker/=ker.sum(); S=np.c_[[np.convolve(np.pad(Q[:,z],24,'reflect',reflect_type='odd'),ker,'valid') for z in (0,1)]].T
        b=np.clip((np.abs(Q[:,0])-170)/70,0,1)[:,None]; b=b*b*(3-2*b); return S*b+Q*(1-b)
    return glatt(cl(first)),glatt(cl(second)),parts
def ink(A,B,parts,w,gap):
    f=lambda L:LineString(L).buffer(w/2,quad_segs=32,join_style='round')
    q1,c,q2=parts; r=LineString(c)
    # der ankommende Zug endet mit Luecke am Ring (laeuft darunter durch)
    wing=LineString(q1).buffer(w/2+6,cap_style='flat')
    return unary_union([f(A).difference(r.buffer(w/2+gap,quad_segs=48).intersection(wing)),f(B),r.buffer(w/2,quad_segs=48)])
if __name__=='__main__':
    os.makedirs('ska',exist_ok=True); [os.remove('ska/'+f) for f in os.listdir('ska')]
    V={'c5':dict(sx=300,edge=108,w=64,yl=230,rl=102,pn=2.7,lean=1.42),'c9':dict(sx=310,edge=110,w=58,yl=226,rl=100,pn=2.7,lean=1.42)}
    for n,k in V.items():
        k=dict(k);g=k.pop('g',20); w=k.get('w',64); svg(fit(ink(*build(**k),w,g)),f'ska/{n}.svg')
