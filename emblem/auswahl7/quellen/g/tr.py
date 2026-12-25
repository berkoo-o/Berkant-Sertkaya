from lib import *
def kante(ps,D0,D1):
    """Flaeche zwischen Kurve+D0 und Kurve+D1 (senkrecht verschoben), auch bei Umkehrpunkten sauber"""
    q=[Polygon([(a,b+D0),(x,y+D0),(x,y+D1),(a,b+D1)]).buffer(.05) for (a,b),(x,y) in zip(ps,ps[1:]) if abs(a-x)>1e-6]
    return U(q) if q else Polygon()
def treppe(fo,fi,N,h,D,g=18,stre=2,pr=100,pc=(0,0),pg=26,ph=0,m=60,riser='voll',dirn=1,innen=False,mini=700,op=7,vorne=False):
    st=[]
    for i in range(N):
        us=np.linspace(0,1,m); o=[];n=[]
        for u in us:
            t=(i+u)/N+ph; x,y=fo(t); a,b=fi(t); e=dirn*h*(u-.5)
            o.append((x,y+e)); n.append((a,b+e))
        T=poly(o+n[::-1]); st.append((T.centroid.y,T,o,n))
    st.sort(key=lambda s:s[0]); K=Polygon()
    MI=dict(join_style=2,mitre_limit=2.2); Pu=disc(*pc,pr); drin=False
    for y,T,o,n in st:
        if vorne and not drin and y>0: K=K.difference(Pu.buffer(pg)).union(Pu); drin=True
        B=sweep(T,D); K=K.difference(B.buffer(g,**MI))
        W=Polygon(); d=0; hw=(D-stre*g)/stre
        for k in range(stre):
            W=W.union(kante(o,d+g,d+g+hw)); d+=g+hw
        r=Polygon()
        for e in ([o[0],n[0]],[o[-1],n[-1]]):
            r=r.union(kante(e,g,h*2 if riser=='voll' else g))
        if innen: r=r.union(kante(n,g,D))
        vis=B.difference(T.buffer(g,**MI))
        kn=kante(o,0,D+1)
        W=W.intersection(vis); r=r.intersection(vis).difference(kn.buffer(g*.0+.5))
        K=K.union(T).union(W).union(r)
    if not vorne: K=K.difference(Pu.buffer(pg)).union(Pu)
    K=K.buffer(-op,**MI).buffer(op,**MI)
    K=MultiPolygon([p for p in (K.geoms if K.geom_type!='Polygon' else [K]) if p.area>mini])
    return K
def ell(W,H): return lambda t:(-W*math.cos(2*pi*t),-H*math.sin(2*pi*t))
al=almond
if __name__=='__main__':
    S={}
    S['a']=treppe(al(450,300),al(215,105),8,64,72,ph=1/16,pr=96)
    S['b']=treppe(al(450,300),al(215,105),8,64,80,stre=1,ph=1/16,pr=96)
    S['c']=treppe(al(450,310),al(120,80),8,64,76,ph=1/16,pr=105,pg=60)
    S['d']=treppe(al(450,310),al(120,80),8,64,76,ph=1/16,pr=120,pg=24)
    S['e']=treppe(al(450,310),al(120,80),8,64,76,ph=0,pr=105,pg=60)
    S['f']=treppe(al(450,310),al(120,80),10,56,76,ph=1/20,pr=105,pg=60)
    S['g']=treppe(al(450,330),al(260,170),8,64,76,ph=1/16,pr=95)
    S['h']=treppe(al(450,310),al(120,80),8,64,76,ph=1/16,pr=105,pg=60,dirn=-1)
    S['i']=treppe(ell(450,320),ell(120,80),8,70,112,stre=3,ph=1/16,pr=110,pg=55)
    S['j']=treppe(al(450,310),al(120,80),6,84,80,stre=1,ph=1/12,pr=105,pg=60)
    S['k']=treppe(al(450,310),al(120,80),12,46,76,ph=1/24,pr=105,pg=60,riser='leer')
    S['l']=treppe(al(450,310),al(230,130),8,64,76,ph=1/16,pr=105,vorne=True,pg=20)
    for k,g in S.items(): svg(fit(g),f's3/{k}.svg')
