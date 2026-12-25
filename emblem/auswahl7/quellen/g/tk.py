from tr import *
def massiv(fo,fi,N,h,D,l=20,ph=0,m=60,dirn=1,rille=0,loch=True,pup=None,op=8,kontur=None,auge=None):
    """schwarzer Koerper, Tritte als Loecher. l = Linienstaerke der Trittraender"""
    st=[];MI=dict(join_style=2,mitre_limit=2.5)
    for i in range(N):
        us=np.linspace(0,1,m); o=[];n=[]
        for u in us:
            t=(i+u)/N+ph; x,y=fo(t); a,b=fi(t); e=dirn*h*(u-.5)
            o.append((x,y+e)); n.append((a,b+e))
        T=poly(o+n[::-1]); st.append((T.centroid.y,T,o,n))
    st.sort(key=lambda s:s[0]); W=Polygon(); S=Polygon()
    for y,T,o,n in st:
        B=sweep(T,D); W=W.difference(B.buffer(l*.5 if 0 else 0)).difference(T.boundary.buffer(l/2,**MI)).union(T.buffer(-l/2,**MI)); S=S.union(B.buffer(l/2,**MI))
        if rille: 
            for d in rille: W=W.union(kante(o,d[0],d[1]).difference(T.buffer(l/2)).intersection(B.buffer(-l/2,**MI)))
    W=W.buffer(-op,**MI).buffer(op,**MI)
    W=MultiPolygon([p for p in (W.geoms if W.geom_type!='Polygon' else [W]) if p.area>1500])
    if not loch: S=U([Polygon(p.exterior) for p in (S.geoms if S.geom_type!='Polygon' else [S])])
    K=S.difference(W)
    if auge: K=K.difference(auge)
    if pup: K=K.union(pup)
    K=K.buffer(op,**MI).buffer(-op,**MI)
    return K
if __name__=='__main__':
    S={}
    S['a']=massiv(al(450,300),al(215,105),8,64,90,ph=1/16)
    S['b']=massiv(al(450,300),al(215,105),8,64,90,ph=1/16,loch=False,auge=disc(0,14,64))
    S['c']=massiv(al(450,300),al(215,105),10,56,90,ph=0,loch=False,auge=disc(0,14,64))
    S['d']=massiv(ell(450,320),ell(225,130),9,64,130,ph=0,loch=False,auge=disc(0,14,64))
    S['e']=massiv(al(450,320),al(235,130),7,80,100,ph=1/14,loch=False,auge=disc(0,14,80).difference(disc(0,14,44)))
    S['f']=massiv(al(450,330),al(260,160),8,64,90,ph=1/16,loch=False,auge=al and poly([(x,y+20) for x,y in [al(190,92)(t) for t in np.linspace(0,1,300,endpoint=False)]]).difference(disc(0,20,62)))
    S['g']=massiv(al(450,330),al(230,130),12,48,90,ph=1/24,loch=False,auge=disc(0,14,70))
    S['h']=massiv(al(450,330),al(230,130),8,64,130,ph=1/16,loch=False,auge=disc(0,14,70),rille=[(36,58),(82,104)],l=24)
    for k,g in S.items(): svg(fit(g),f's4/{k}.svg')
