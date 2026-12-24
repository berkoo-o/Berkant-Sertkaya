"""Reichstagskuppel mit rotem Faden: das Band laeuft hinter den Glasrippen und tritt rechts vor der Kuppel gerade aus.
Aufruf: python fertig.py -> f/*.svg (Farbfassungen und Feinheiten), fertig.svg"""
import shutil
from lib import *
def rund(g,r): return g.buffer(-r,quad_segs=Q).buffer(2*r,quad_segs=Q).buffer(-r,quad_segs=Q)
def emblem(n,bg=B,fl=H,ro=RB,cx=256,base=310,a=184,h=256,c=80,fr=22,rw=22,rk=.39,fuss=20,luft=16,w=46,pitch=88,xt=350,d1=90,d2=56,xo=0,
           top=352,ga=328,tw=(36,84),ar=28,cw=54,rnd=5,d='f'):
    D=Dome(cx,base,a,h,c); K=D.poly(); yb=base-fuss-luft-w/2; y2=yb-pitch
    glas=rund(U([K.difference(D.poly(o=fr)),K.intersection(box(0,0,512,D.top+20)),K.intersection(box(0,base-fuss,512,base))]+[D.rib(s*rk,rw).intersection(K) for s in(-1,1)]),rnd)
    innen=D.poly(o=fr/2)                                   # Band endet verdeckt unter dem Rahmen: saubere Kante genau auf dem Umriss
    b1=band(cx-a-10,xt,d1,yb,w); b2=band(cx-D.r(y2-d2)-10,cx+D.r(y2)-xo,d2,y2,w)
    faden=U([b.intersection(innen) for b in(b1,b2)])
    xr=cx+rk*D.r(yb)+rw/2+14; aus=b1.intersection(box(xr,0,700,700))   # Austritt vor der Kuppel, gleiche Farbe, nahtlos
    i,o=tw; inn=2*(cx-o); f=(inn-3*cw)/4
    haus_=U([box(i,top,2*cx-i,560),box(i,ga,o,560),box(2*cx-o,ga,2*cx-i,560),Polygon([(o,top+1),(o,top),(cx,ga),(2*cx-o,top),(2*cx-o,top+1)])])
    haus_=rund(haus_.difference(U([box(o+k*(f+cw),top+ar,o+k*(f+cw)+f,600) for k in range(4)])),rnd)
    save(d,n,bg,[(faden,ro),(glas,fl),(aus,ro),(haus_,fl)])
if __name__=='__main__':
    emblem('1_blau',d='farben'); emblem('2_sand',d='farben',bg=S,fl=B,ro=R); emblem('3_hanf',d='farben',fl=HF)
    shutil.copy(D_+'/farben/1_blau.svg',D_+'/fertig.svg')
