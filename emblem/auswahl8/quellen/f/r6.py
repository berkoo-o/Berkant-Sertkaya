from bogen import *
V=[]
def both(l): return l+[mir(g) for g in l]
def hand(xo,xe,ys,ls,w,palm=True):
    """Finger greifen von hinten um die Kante; xo Aussenrand"""
    r=[]
    for y,l,t in zip(ys,ls,(-7,0,6,12)):
        a=[(xo+w*.42,y-w*.44)]; h=w/2
        r.append(rnd(P((xo,y-h*.9),(xo+l,y-h+t),(xo+l,y+h+t),(xo,y+h*.9)),h*.88,1))
    return r
def zeitung(top,bot,dip,eyes,brow,text,fi,xl=88,zack=0,nz=7,gap=22,sp=22,ub=1):
    f=500-sp/2; pg=[(xl,top),(f,top+dip)]
    if zack:
        for i in range(2*nz+1):
            t=i/(2*nz); pg.append((f+(xl-f)*t, bot+dip*ub*(1-t)-(zack if i%2 else 0)))
    else: pg+=[(f,bot+dip*ub),(xl,bot)]
    pg=rnd(P(*pg),8); S=U(both([pg])); F=U(fi)
    g=S.difference(U([e[0] for e in eyes]+brow+text)); g=U([g]+[e[1] for e in eyes]).difference(F.buffer(gap,quad_segs=24))
    return U([rnd(g,7,1),F])
def ln(x1,x2,y,w,sl): return bar(x1,y+sl*(x1-88),x2,y+sl*(x2-88),w,5)
sl=.125
def aug(x,y,r,p,dx,dy,lid=None):
    if lid is None: return (C(x,y,r),C(x+dx,y+dy,p))
    b=box(0,lid,1000,1000); return (rnd(C(x,y,r).intersection(b),7),C(x+dx,y+dy,p).intersection(b))
h3=both(hand(30,0,(560,642,724),(165,185,165),58))
h4=both(hand(30,0,(500,582,664,746),(160,185,180,150),58))
ey=[aug(292,400,130,72,46,8),aug(708,400,130,72,46,8,370)]
br=[bar(150,232,432,178,58),bar(566,312,850,312,58)]
t1=[ln(255,452,y,38,sl) for y in(620,694,768)]+[P((548,642),(745,617),(745,788),(548,813))]
V.append(zeitung(100,860,52,ey,br,t1,h3))
V.append(zeitung(100,870,52,ey,br,t1,h3,zack=34))
V.append(zeitung(100,860,52,ey,br,t1[:0]+[ln(255,452,y,38,sl) for y in(640,714,788)]+[mir(ln(255,452,y,38,sl)) for y in(640,714,788)],h4))
# Mund als Bildfeld ueber beide Seiten? Text unter Augen, Lider beide
e2=[aug(x,410,140,78,46,2,372) for x in(290,710)]
V.append(zeitung(100,860,52,e2,both([ln(140,440,240,58,sl)]),t1,h3))
# breit wie echte Doppelseite, grosse Augen
e3=[aug(292,410,150,82,54,8),aug(708,410,150,82,54,8,372)]
b3=[bar(140,222,440,160,60),bar(556,308,860,308,60)]
t3=[ln(255,452,y,42,sl) for y in(650,738)]+[P((548,660),(745,635),(745,790),(548,815))]
V.append(zeitung(80,860,52,e3,b3,t3,h3))
V.append(zeitung(80,870,52,e3,b3,t3,h3,zack=40,nz=6))
# Kopf sichtbar: Haarschopf ueber der Zeitung
g=zeitung(180,860,52,[(A.translate(a,0,50),A.translate(b,0,50)) for a,b in e3],[A.translate(b,0,50) for b in b3],[A.translate(b,0,18) for b in t3],[A.translate(b,0,20) for b in h3])
kopf=C(500,250,190).intersection(P((0,0),(1000,0),(1000,125),(500,210),(0,125)))
V.append(U([g,rnd(kopf,8)]))
# gerissene Loecher
import random
def zack(x,y,r,n=11):
    return rnd(Polygon([(x+(r if i%2 else r*1.22)*math.cos(math.pi*i/n),y+(r if i%2 else r*1.22)*math.sin(math.pi*i/n)) for i in range(2*n)]),5)
V.append(zeitung(80,860,52,[(zack(292,410,135),C(345,416,80)),(zack(708,410,135),C(761,416,80))],both([ln(140,440,190,56,sl)]),t3,h3))
bogen(V,'r6')
