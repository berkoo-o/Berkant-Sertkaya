from lib import *
def treppe(fo,fi,N,h,D,mode,g=18,pup=None,ph=0,m=40,hs=36,hw=18,ec=0,ol=18,dirn=1):
    st=[]
    for i in range(N):
        us=np.linspace(0,1,m); o=[];n=[]
        for u in us:
            t=(i+u)/N+ph; x,y=fo(t); a,b=fi(t); e=dirn*h*(u-.5)
            o.append((x,y+e)); n.append((a,b+e))
        T=poly(o+n[::-1]); st.append((T.centroid.y,T))
    st.sort(key=lambda s:s[0]); K=Polygon(); done=pup is None
    for y,T in st:
        if not done and y>ec:
            K=K.difference(pup.buffer(g)).union(pup); done=True
        B=sweep(T,D)
        K=K.difference(B.buffer(g,join_style=2))
        if mode=='streif':
            K=K.union(T); d=0
            while d+g+hw<=D+1: K=K.union(sweep(T,d+g+hw).difference(sweep(T,d+g))); d+=g+hw
        if mode=='wall': K=K.union(B.difference(T)).union(T.difference(T.buffer(-ol,join_style=2)))
        if mode=='empty': K=K.union(B.difference(T))
        if mode=='lino': K=K.union(T).union(B.difference(sweep(T,g)))
        if mode=='nurtop': K=K.union(T)
    return K
def ell(W,H): return lambda t:(-W*math.cos(2*pi*t),-H*math.sin(2*pi*t))
S={}; al=almond
S['A1']=treppe(al(450,300),al(215,105),8,64,72,'streif',pup=disc(0,8,92))
S['A2']=treppe(al(450,300),al(215,105),8,64,72,'streif',pup=disc(0,8,92),ph=1/16)
S['A3']=treppe(al(450,290),al(230,115),10,54,100,'wall',pup=disc(0,8,96),ol=16,g=16)
S['A4']=treppe(ell(450,300),ell(225,120),8,64,108,'streif',pup=disc(0,-6,105))
S['A5']=treppe(ell(450,300),ell(225,120),8,70,110,'lino',pup=disc(0,-6,100),ph=1/16)
S['A6']=treppe(al(450,300),al(215,105),6,80,110,'empty',pup=disc(0,8,92))
S['A7']=treppe(al(450,300),al(215,105),8,70,60,'nurtop',pup=disc(0,8,92),g=22)
S['A8']=treppe(al(450,330),al(230,130),12,48,72,'streif',pup=disc(0,8,105),ph=1/24)
# B: Schroeder-Treppe um die Mandel
def stufen(W,H,n):
    f=lambda x:H*(1-(x/W)**2)
    xs=np.linspace(-W,W,n+1); return xs,[f((a+b)/2) for a,b in zip(xs,xs[1:])]
def schr(W,H,n,v,mode,g=9):
    xs,hh=stufen(W,H,n); T=[];Rr=[]
    for sg in(-1,1):
        prev=0
        for (a,b),y in zip(zip(xs,xs[1:]),hh):
            y*=sg
            T.append(poly([(a,y),(b,y),(b+v[0],y+v[1]),(a+v[0],y+v[1])]))
            Rr.append(poly([(a,prev),(a,y),(a+v[0],y+v[1]),(a+v[0],prev+v[1])])); prev=y
        Rr.append(poly([(W,prev),(W,0),(W+v[0],v[1]),(W+v[0],prev+v[1])]))
    return T,Rr
T,Rr=schr(400,260,7,(70,70),0); S['B1']=U([U([t.buffer(-9) for t in T]),disc(35,35,95)])
S['B2']=U([U([t.buffer(-9) for t in Rr]),disc(35,35,95)])
# B3 Baelle hinter Lamellen, Phasensprung links/rechts
def lam(W,H,n,rp,rg,blk=True):
    M=poly([al(W,H)(t) for t in np.linspace(0,1,400,endpoint=False)]); s=2*H/n; o=[]
    for k in range(n):
        y=-H+k*s; o.append(box(-W,y,0,y+s/2)); o.append(box(0,y+s/2,W,y+s))
    return U([M.intersection(U(o)).difference(disc(0,0,rg)),disc(0,0,rp)])
S['B3']=lam(450,330,6,150,182)
# B4 dto. Kreis, Ball in Gegenphase
def gegen(R,n,r):
    s=2*R/n; a=U([box(-R,-R+k*s,R,-R+k*s+s/2) for k in range(n)]); b=U([box(-R,-R+k*s+s/2,R,-R+k*s+s) for k in range(n)])
    M=poly([al(R,R*.62)(t) for t in np.linspace(0,1,400,endpoint=False)])
    return U([disc(0,0,R).difference(M).intersection(a),M.difference(disc(0,0,r)).intersection(b).buffer(0),disc(0,0,r)])
S['B4']=gegen(450,11,120)
# B5 Haken mit Streifen (drei Flaechen, Laengsstreifen)
def hak(W,H,w,g=9):
    A=[al(W-1.7*i*w,H-i*w) for i in range(3)]; L=np.linspace
    up=lambda f:[f(t) for t in L(0,.5,150)]; dn=lambda f:[f(t) for t in L(.5,1,150)]
    return A,up,dn
A_,up,dn=hak(450,330,95)
F=U([poly(up(A_[0])+up(A_[1])[::-1]),poly(dn(A_[1])+dn(A_[2])[::-1])]); G=A.rotate(F,180,origin=(0,0))
def laengs(i,j,seg,n):
    o=[]; 
    for k in range(n):
        q=[]
        for z in ((k+.0)/n,(k+.5)/n):
            f=lambda t,z=z:tuple((1-z)*np.array(A_[i](t))+z*np.array(A_[j](t))); q.append([f(t) for t in (np.linspace(0,.5,150) if seg else np.linspace(.5,1,150))])
        o.append(poly(q[0]+q[1][::-1]))
    return U(o)
S['B5']=U([F,laengs(1,2,1,3).difference(F.buffer(18)),laengs(0,1,0,3).difference(F.buffer(18)),disc(0,0,82)])
# B6 Blivet-Auge: links drei Baender, rechts werden Baender zu Luecken
def bliv(n,W,H,w):
    o=[]
    for k in range(n):
        a,b=al(W-k*w*1.35,H-k*w),al(W-(k+.5)*w*1.35,H-(k+.5)*w); c=al(W-(k+1)*w*1.35,H-(k+1)*w)
        o.append(poly([a(t) for t in np.linspace(0,1,400,endpoint=False)]).difference(poly([b(t) for t in np.linspace(0,1,400,endpoint=False)])).intersection(box(-600,-600,0,600)))
        o.append(poly([b(t) for t in np.linspace(0,1,400,endpoint=False)]).difference(poly([c(t) for t in np.linspace(0,1,400,endpoint=False)])).intersection(box(0,-600,600,600)))
    return U(o)
S['B6']=U([bliv(3,450,320,84),disc(0,0,58)])
# B7 Stufenhaken: zwei Treppen greifen ineinander, Ring
def sh(N,Ro,Ri,h):
    o=[]
    for i in range(N):
        a=np.linspace(pi*i/N,pi*(i+1)/N,30); r=Ro-(Ro-Ri)*i/N
        o.append(poly([(Ro*math.cos(q),Ro*math.sin(q)) for q in a]+[((r-h)*math.cos(q),(r-h)*math.sin(q)) for q in a[::-1]]))
    return U(o)
F=sh(5,450,250,30); S['B7']=U([F,A.rotate(F,180,origin=(0,0)),disc(0,0,130)])
# B8 stehende Treppe, zweizaehlig: nur Tritte als Balken um Pupille
o=[]
for sg in(1,-1):
    for i in range(5):
        x0=-450+i*180*0+0
        y=-330+i*66
        q=box(-450+i*70,y,-60+i*102,y+36); o.append(q if sg==1 else A.rotate(q,180,origin=(0,0)))
S['B8']=U([U(o).difference(disc(0,0,125)),disc(0,0,95)])
for k,g in S.items(): svg(fit(g),f's2/{k}.svg')
