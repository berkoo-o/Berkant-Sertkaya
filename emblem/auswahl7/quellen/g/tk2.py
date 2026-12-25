from tr import *
MI=dict(join_style=2,mitre_limit=2.5)
def glatt(g,r):  # Ecken leicht runden, beide Richtungen
    return g.buffer(-r,quad_segs=12).buffer(2*r,quad_segs=12).buffer(-r,quad_segs=12)
def teile(g,m): return MultiPolygon([p for p in (g.geoms if g.geom_type!='Polygon' else [g]) if p.area>m])
def treppe2(fo,fi,N,h,D,l=24,ph=0,m=80,ball=(0,14,66),op=11,rund=3,ring=None,rillen=None,lo=None,sehne=0):
    lo=lo or l; st=[]
    for i in range(N):
        us=np.linspace(0,1,m); o=[];n=[]
        for u in us:
            t=(i+u)/N+ph; x,y=fo(t); a,b=fi(t); e=h*(u-.5)
            o.append((x,y+e)); n.append((a,b+e))
        if sehne: n=[n[0],n[-1]]
        T=poly(o+n[::-1]); st.append((T.centroid.y,T,o))
    st.sort(key=lambda s:s[0]); S=Polygon(); W=[]
    for y,T,o in st:
        B=sweep(T,D); W=[w.difference(B) for w in W]+[T]; S=S.union(B)
    W=U([teile(w.buffer(-l/2-op,**MI).buffer(op,**MI),2500) for w in W])
    S=S.buffer(l/2,**MI); S=U([Polygon(p.exterior) for p in (S.geoms if S.geom_type!='Polygon' else [S])])
    K=S.difference(W)
    if rillen:
        for y,T,o in st:
            pass
    x,y,r=ball; K=K.difference(disc(x,y,r))
    if ring: K=K.union(disc(x,y,ring))
    return glatt(K,rund) if rund else K
def hakenauge(W,H,p=(0,.0),lines=((0,.2),(.4,.6)),g=18,pr=84,tri=False,W2=None,H2=None):
    def C(s,sg):  # sg -1: obere Kante
        w=W+(W2-W)*s/2; hh=H+(H2-H)*s/2; R=(w*w+hh*hh)/(2*hh); cy=(R-hh)
        a=np.linspace(0,2*pi,1400,endpoint=False); return poly(np.c_[R*np.cos(a),R*np.sin(a)-sg*cy*1.0])
    Cu=lambda s:C(s,-1); Cl=lambda s:C(s,1)
    LI=box(-900,-900,0,900); RE=box(0,-900,900,900); Al0=Cu(0).intersection(Cl(0)); A2=Cu(2).intersection(Cl(2))
    rot=lambda q:A.rotate(q,180,origin=(0,0))
    M=lambda s:Cl(s).intersection(Cu(1+s))
    GL=M(0).difference(M(1)).intersection(LI); FR=rot(GL)
    def Z(a,b,gg):
        L=M(a).difference(M(b)).intersection(LI)
        R=U([Cl(a).difference(Cl(b)).intersection(Cu(0)).intersection(box(0,0,900,900) if 0 else RE).difference(Cl(1)), Cu(1+a).difference(Cu(1+b)).intersection(Cl(1)).intersection(RE)]).difference(FR.buffer(gg,**MI))
        return U([L.buffer(.05),R.buffer(.05)])
    full=Z(0,1,g/2); F=rot(full)
    G=U([Z(a,b,g/2) for a,b in lines]).difference(F.buffer(g,**MI))
    G=teile(G.buffer(-6,**MI).buffer(6,**MI),1500)
    F=teile(F.buffer(-6,**MI).buffer(6,**MI),1500)
    return U([F,G,disc(0,0,pr)])
if __name__=='__main__':
    S={}
    S['a']=treppe2(al(450,300),ell(220,105),8,64,90,ph=1/16,ball=(0,12,64))
    S['b']=treppe2(al(450,330),ell(235,130),8,68,110,ph=1/16,ball=(0,14,74))
    S['c']=treppe2(al(450,330),ell(215,125),10,58,120,ph=1/20,ball=(0,16,70),l=22)
    S['d']=treppe2(al(450,330),ell(235,130),7,76,110,ph=1/14,ball=(0,16,74))
    S['e']=hakenauge(450,310,W2=215,H2=140,pr=78)
    S['f']=hakenauge(450,330,W2=230,H2=150,pr=88,lines=((.3,.6),))
    S['g']=hakenauge(450,380,W2=230,H2=190,pr=100)
    S['h']=hakenauge(450,310,W2=190,H2=120,pr=70,lines=((0,.18),(.36,.54),(.72,.9)))
    for k,g in S.items(): svg(fit(g),f's5/{k}.svg')
