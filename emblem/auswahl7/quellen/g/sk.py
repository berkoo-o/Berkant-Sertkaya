from lib import *
import os; os.makedirs('sk',exist_ok=True)
def treppe(fo,fi,N,h,D,mode,g=7,pup=None,ph=0,m=24,depth=None,hs=20,hw=10):
    st=[]
    for i in range(N):
        us=np.linspace(0,1,m); o=[];n=[]
        for u in us:
            t=(i+u)/N+ph; x,y=fo(t); a,b=fi(t); e=h*(u-.5)
            o.append((x,y+e)); n.append((a,b+e))
        T=poly(o+n[::-1]); st.append((T.centroid.y,T))
    st.sort(key=lambda s:s[0])
    K=Polygon(); done=pup is None
    for y,T in st:
        if not done and y>0: 
            P,foot=pup; K=K.difference(foot).union(P); done=True
        B=sweep(T,D); wall=B.difference(T)
        K=K.difference(B.buffer(g))
        if mode=='topblack': K=K.union(T).union(hatch(wall.difference(T.buffer(g)),hs,hw,90))
        if mode=='wallblack': K=K.union(wall).union(T.difference(T.buffer(-g)))
        if mode=='lino': K=K.union(T).union(wall.difference(T.buffer(g)))
        if mode=='topempty': K=K.union(wall)
        if mode=='tophatch': K=K.union(wall).union(hatch(T,hs,hw,0))
        if mode=='wallhatch': K=K.union(hatch(wall,hs,hw,0)).union(T.difference(T.buffer(-g)))
    return K
def nested(fs,k0,m=200):
    """Unmoegliches Zweieck: Flaeche = aeusserer Streifen auf Lid 1, innerer Streifen auf Lid 2"""
    pass
S={}
P=lambda x,y,r,ry=None:(disc(x,y,r,ry),disc(x,y,r+8,(ry or r)+8))
S['01']=treppe(almond(450,230),almond(250,95),10,34,120,'wallblack',pup=P(0,10,95,95))
S['02']=treppe(almond(450,230),almond(250,95),10,34,120,'topblack',pup=P(0,10,95,95))
S['03']=treppe(ell(450,240),ell(220,100),10,40,130,'topblack')
S['04']=treppe(ell(450,240),ell(220,100),10,40,130,'wallblack')
S['05']=treppe(almond(450,250),almond(230,95),8,46,90,'lino',pup=P(0,10,80,80))
S['06']=treppe(ell(450,240),ell(220,100),8,50,130,'topempty',pup=P(0,0,90,70))
# 07 Raute als Penrose-Treppe
def raute(W,H):
    c=[(-W,0),(0,-H),(W,0),(0,H)]
    def f(t):
        t=(t%1)*4; i=int(t)%4; u=t-int(t); a=c[i];b=c[(i+1)%4]; return (a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u)
    return f
S['07']=treppe(raute(460,265),raute(230,132),12,36,100,'topblack',pup=P(0,0,90),m=2)
S['08']=treppe(raute(460,265),raute(230,132),8,46,110,'wallblack',pup=P(0,0,90),m=2)
# 09 Zwei Haken
def haken(W,H,w,rot=False):
    A0,A1,A2=almond(W,H),almond(W-w*1.55,H-w),almond(W-w*3.1,H-2*w)
    L=np.linspace
    up=lambda f:[f(t) for t in L(0,.5,120)]; dn=lambda f:[f(t) for t in L(.5,1,120)]
    # aussen oben (A0..A1) -> rechte Ecke -> innen unten (A1..A2)
    F=U([poly(up(A0)+up(A1)[::-1]),poly(dn(A1)+dn(A2)[::-1])]); 
    c=poly([A0(.5),A1(.5),A2(.5)]) 
    return F
F=haken(450,300,72); G=A.rotate(F,180,origin=(0,0))
S['09']=U([F,hatch(G.difference(F.buffer(8)),30,15,45),disc(0,0,80)])
S['10']=U([F,G.difference(G.buffer(-9)).difference(F.buffer(8)),disc(0,0,80)])
# 11 Phasensprung senkrecht
al=poly([almond(450,280)(t) for t in np.linspace(0,1,400,endpoint=False)])
st=60
top=U([box(-450+k*st,-400,-450+k*st+st/2,0) for k in range(16)]); bot=U([box(-450+k*st+st/2,0,-450+k*st+st,400) for k in range(16)])
S['11']=U([al.intersection(U([top,bot])).difference(disc(0,0,150)),disc(0,0,110)])
# 12 Ringe halb versetzt
def ring(R,r): return disc(0,0,R).difference(disc(0,0,r))
Lh=box(-600,-600,0,600);Rh=box(0,-600,600,600)
S['12']=U([U([ring(450,390),ring(330,270),ring(210,150),disc(0,0,90)]).intersection(Lh),U([ring(390,330),ring(270,210),ring(150,90)]).intersection(Rh)])
# 13 verdrehter Ring: Streifen wandert von aussen nach innen (zweizaehlig)
def dreh(Ro,Ri,ry,n=300):
    a=np.linspace(0,pi,n); f=lambda a:.5-.5*np.cos(a)
    mid=Ro+(Ri-Ro)*f(a)
    o=np.c_[Ro*np.cos(a),Ro*np.sin(a)*ry]; m1=np.c_[mid*np.cos(a),mid*np.sin(a)*ry]
    return poly(list(o)+list(m1[::-1]))
F=dreh(450,250,1);G=A.rotate(F,180,origin=(0,0))
S['13']=U([F,G,disc(0,0,130)])
D0=ring(450,230);S['14']=U([F,G,hatch(D0.difference(U([F,G]).buffer(9)),36,18,0),disc(0,0,120)])
# 15 waagerechte Balken vor/hinter Pupille
b=[box(-450,y,450,y+50) for y in range(-275,276,100)]
al2=poly([almond(450,300)(t) for t in np.linspace(0,1,400,endpoint=False)])
R=disc(0,0,170);
S['15']=U([al2.intersection(U(b)).difference(R.buffer(14)),R.intersection(U([box(-200,y+50,200,y+100) for y in range(-275,276,100)]))])
# 16 Raute unmoeglicher Rahmen
def rr(W,H):return raute(W,H)
def hk(W,w):
    k=.6; R0,R1,R2=[raute(W-i*w,(W-i*w)*k) for i in range(3)]
    fs=[]
    for q in range(4):
        a,b=q/4,(q+1)/4-1e-9; c,d=(q+1)/4,(q+2)/4-1e-9
        fs.append(U([poly([R0(a),R0(b),R1(b),R1(a)]),poly([R1(c),R1(d),R2(d),R2(c)])]))
    return fs
f=hk(460,110); S['16']=U([f[0].buffer(-6),f[2].buffer(-6),hatch(f[1].buffer(-6),26,13,0),hatch(f[3].buffer(-6),26,13,0),disc(0,0,70)])
for k,g in S.items(): svg(fit(g),f'sk/{k}.svg')
