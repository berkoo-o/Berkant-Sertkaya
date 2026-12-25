from tk2 import *
import sys
def auge(W,H,W2,H2,n=2,m=.2,pr=80,op=8.2,rund=3,ry=None,ende='eck'):
    """zwei Lidbaender (voll / Linien), jedes laeuft aussen -> innen weiter. s=0 aussen, 1 Mitte, 2 innen"""
    def C(s,sg):
        w=W+(W2-W)*s/2; hh=H+(H2-H)*s/2; R=(w*w+hh*hh)/(2*hh); cy=(R-hh)
        a=np.linspace(0,2*pi,2400,endpoint=False); return poly(np.c_[R*np.cos(a),R*np.sin(a)-sg*cy])
    Cu=lambda s:C(s,-1); Cl=lambda s:C(s,1)
    LI=box(-900,-900,0,900); RE=box(0,-900,900,900); rot=lambda q:A.rotate(q,180,origin=(0,0))
    M=lambda s:Cl(s).intersection(Cu(1+s)); d=m/2
    def FR(a,b): return rot(M(a).difference(M(b)).intersection(LI))
    Aus=Cu(d).intersection(Cl(d))
    def Z(a,b):
        L=M(a).difference(M(b)).intersection(LI)
        # Trennung an der rechten Ecke: ausserhalb Cl(1+d) bzw. innerhalb der Innenkante des anderen Bandes
        R=U([Cl(a).difference(Cl(b)).intersection(Aus).intersection(RE), Cu(1+a).difference(Cu(1+b)).intersection(rot(M(2-1+d))if 0 else Cl(1)).intersection(RE)])
        R=U([Cl(a).difference(Cl(b)).intersection(Aus).intersection(RE).difference(Cl(1)),
             Cu(1+a).difference(Cu(1+b)).intersection(Cl(2)).intersection(RE)])
        R=R.difference(FR(d,1-d).buffer(GAP,quad_segs=24))
        return U([L.buffer(.08),R.buffer(.08)]).buffer(1).buffer(-1)
    GAP=m*(H-H2)/2*.93
    F=rot(Z(d,1-d)); 
    L=(1-n*m)/n; G=U([Z(d+k*(L+m),d+k*(L+m)+L) for k in range(n)])
    auf=lambda q:teile(q.buffer(-op,quad_segs=16).buffer(op,quad_segs=16),2500)
    print('Linie',round(L*(H-H2)/2,1),'Luecke',round(m*(H-H2)/2,1))
    lb=L*(H-H2)/2
    if ende=='rund': G=teile(G.buffer(-lb*.46,quad_segs=24).buffer(lb*.46,quad_segs=24),2500)
    elif ende=='stumpf':
        teil=[]; C1=Cl(1)
        for k in range(n):
            a_=d+k*(L+m); b_=a_+L; q=Z(a_,b_)
            for sg,s0,innen in ((1,a_,0),(-1,1+a_,1)):   # unterer Bogen aussen, oberer Bogen innen
                w=W+(W2-W)*s0/2; hh=H+(H2-H)*s0/2; R=(w*w+hh*hh)/(2*hh); c=(0,-sg*(R-hh))
                # aeussere Kante: letzter Punkt auf dem Kreis R rechts
                best=None
                for p in (q.geoms if q.geom_type!='Polygon' else [q]):
                    for x,y in p.exterior.coords:
                        if x>5 and abs(math.hypot(x-c[0],y-c[1])-R)<.6 and C1.contains(Point(x,y))==bool(innen):
                            an=math.atan2(sg*(y-c[1]),x)
                            if (best is None or an<best): best=an
                # alles jenseits dieses Winkels im Streifen weg
                b1=1e4; an=best; e=(math.cos(an),sg*math.sin(an)); t=(math.sin(an),-sg*math.cos(an))
                P0=(c[0]+e[0]*(R+2),c[1]+e[1]*(R+2)); P1=(c[0]+e[0]*(R-L*(H-H2)*.9),c[1]+e[1]*(R-L*(H-H2)*.9)); le=90
                q=q.difference(poly([P0,P1,(P1[0]+t[0]*le,P1[1]+t[1]*le),(P0[0]+t[0]*le,P0[1]+t[1]*le)]))
            teil.append(q)
        G=glatt(teile(U(teil).buffer(-op,**MI).buffer(op,**MI),2500),4)
    else: G=glatt(teile(G.buffer(-op,**MI).buffer(op,**MI),2500),4)
    F=glatt(teile(F.buffer(-10,**MI).buffer(10,**MI),2500),4)
    return U([F,G,disc(0,0,pr,ry)])
def sup(W,H,p=2.8):
    f=lambda c:math.copysign(abs(c)**(2/p),c)
    return lambda t:(-W*f(math.cos(2*pi*t)),-H*f(math.sin(2*pi*t)))
if __name__=='__main__':
    S={}
    S['a']=auge(450,350,190,125,2,.2,88,ende='stumpf')
    S['b']=auge(450,335,190,118,2,.2,84,ende='stumpf')
    S['c']=auge(450,350,170,110,3,.155,76,ende='stumpf')
    S['d']=treppe2(al(450,310),ell(245,135),8,66,120,ph=1/16,ball=(0,18,98),l=28,sehne=1)
    S['e']=treppe2(al(450,310),ell(262,152),8,66,120,ph=1/16,ball=(0,20,112),l=28,ring=58,sehne=1)
    S['f']=treppe2(al(450,325),ell(250,145),8,72,132,ph=1/16,ball=(0,22,106),l=28,ring=54,sehne=1)
    for k,g in S.items(): svg(fit(g),f's10/{k}.svg')
