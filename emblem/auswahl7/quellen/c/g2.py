from lib import *
import os
def res(P,step=3):
    ls=LineString(P); n=int(ls.length/step); return np.array([ls.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)])
def make(k=3,w=36,g=22,r0=145,Cx=300,rc=100,al=38,h=(.5,.42),lowgap=None,tail=((-20,150),(-10,330)),capend=True,full=False,cut=200,lh=(.42,.36),sk=60,glatt=16,run=.6,drop=.5):
    q=w+g; W=k*w+(k-1)*g; low=r0+W+(lowgap or g); Cy=(low-r0)/2; a=math.radians(al)
    u=np.array([math.cos(a),math.sin(a)])
    S=np.array([Cx+rc*math.sin(a),Cy-rc*math.cos(a)]); E=np.array([Cx+rc*math.sin(a),Cy+rc*math.cos(a)])
    m=lambda P:(np.array(P)*[-1,1])
    top=np.array([0,-r0]);bot=np.array([0,low]); D=np.linalg.norm(S-top); D2=np.linalg.norm(E-bot)
    up=bez(top,top+[D*h[0],0],S-u*D*h[1],S,n=160); ul=np.array([-u[0],u[1]])
    th=np.linspace(-90+al,90-al,90); cor=np.c_[Cx+rc*np.cos(np.radians(th)),Cy+rc*np.sin(np.radians(th))]
    lo=bez(E,E+ul*D2*h[1],bot+[D2*h[0],0],bot,n=160)
    ring=arc(0,0,r0,-90,270,420)
    Q=res(np.vstack([up,cor[1:],lo[1:]]),2); ker=np.exp(-.5*(np.arange(-60,61)/glatt)**2);ker/=ker.sum()
    Z=np.c_[[np.convolve(np.pad(Q[:,z],60,'reflect',reflect_type='odd'),ker,'valid') for z in (0,1)]].T
    b=np.clip((Q[:,0]-60)/150,0,1)[:,None];b=b*b*(3-2*b);Q=Z*b+Q*(1-b)
    i1=np.argmin(np.hypot(*(Q-S).T));i2=np.argmin(np.hypot(*(Q-E).T)); up,cor,lo=Q[:i1+1],Q[i1:i2+1],Q[i2:]
    lap=[('lcor',m(cor)[::-1]),('wing',m(up)[::-1]),('ring1',ring[:211]),('ring2',ring[210:]),('out',up),('rcor',cor),('low',np.vstack([lo,m(lo)[::-1]]))]
    # Normale nach aussen (links der Laufrichtung), Lagen: aussen=0 ... innen=k-1
    def off(P,o):
        T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[T[:,1],-T[:,0]]; return P+N*np.asarray(o).reshape(-1,1)
    lane=lambda j:((k-1)/2-j)*q
    A=[];B=[];paths=[]
    seq={n:i for i,(n,_) in enumerate(lap)}
    segs={}
    for j in range(k):
        for n,P in lap:
            if n=='lcor':
                pass
                pass
            elif n=='low':
                H=off(P,lane(j))[:len(lo)]; e=off(lap[0][1],lane(j)-q); t0=e[1]-e[0]; t0/=np.linalg.norm(t0); D3=np.linalg.norm(e[0]-H[-1])
                segs[n,j]=np.vstack([H,bez(H[-1],H[-1]-[D3*lh[0],0],e[0]-t0*D3*lh[1],e[0],n=160)[1:]])
            else: segs[n,j]=off(P,lane(j))
    for j in range(k-1): segs['lcor',j]=off(lap[0][1],lane(j+1))
    f=lambda L,c='round':LineString(L).buffer(w/2,quad_segs=24,join_style='round',cap_style=c)
    # Faden: Ende(tail)->wing0->ring->out->rcor->low->lcor->wing1...
    p2=[];p1=[]
    for j in range(k):
        st_=segs['wing',j]
        if j==0:
            st_=st_[sk:];p=st_[0];t=st_[0]-st_[1];t/=np.linalg.norm(t); e=np.array(tail[1])+p; c=np.array(tail[0])+p
            T=bez(p,p+t*abs(e[0]-p[0])/u[0]*run*1.0,e-[0,abs(e[1]-p[1])*drop],e,n=80)[::-1]; pre=T[:-1]
        else: pre=segs['lcor',j-1]
        p1.append(np.vstack([pre[-40:] if j else pre,st_,segs['ring1',j]]))
        L=[segs['ring2',j],segs['out',j][1:],segs['rcor',j][1:],segs['low',j][1:]]
        if j<k-1: L.append(segs['lcor',j][1:])
        else: L[-1]=L[-1][-L[-1][:,0]<cut]
        p2.append(np.vstack(L))
    P2=[res(p) for p in p2];P1=[res(p) for p in p1]
    # oberer Zug: ring2+out als Band
    band=np.vstack([lap[3][1][60:],lap[4][1]]); ov=LineString(band).buffer(W/2+g,cap_style='flat',quad_segs=48)
    lowz=LineString(np.vstack([lap[1][1],lap[2][1][:150]])).buffer(W/2+4,cap_style='flat',quad_segs=48)
    a=unary_union([f(p) for p in P1]).difference(ov.intersection(lowz)); b=unary_union([f(p) for p in P2])
    return unary_union([a,b])
V={'h5':dict(w=43,g=23,r0=140,al=44,h=(.42,.36),rc=106,Cx=295,tail=((0,0),(-165,500)),run=1.,drop=.6,cut=165),
     'h7':dict(w=42,g=26,r0=143,al=43,h=(.44,.36),rc=106,Cx=310,tail=((0,0),(-158,470)),run=.95,drop=.6,cut=190,glatt=22,lh=(.45,.34))}
if __name__=='__main__':
    os.makedirs('skg',exist_ok=True); [os.remove('skg/'+f) for f in os.listdir('skg')]
    for n,k in V.items(): svg(fit(affinity.scale(make(**k),-1,1,origin=(0,0)).buffer(-8).buffer(8,quad_segs=16)),f'skg/{n}.svg')
