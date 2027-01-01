# Symmetrische Reichstagskuppel, die rote Rampe windet sich nur innen
from fertig import *
def s(n,bg=B,fl=H,ro=RB,glasf=None,cx=256,base=362,a=196,h=250,c=62,fr=28,rw=26,rk=(-.38,.38),w=50,ys=(300,206),dr=(84,50),platte=(212,34),rnd=6,voll=False,g=18,d='s',fuss=22,rippen=True):
    D=Dome(cx,base,a,h,c); K=D.poly(); innen=D.poly(o=fr/2 if not voll else 0)
    # Rampe als flache S-freie Bogen: links hoch, rechts tief, symmetrischer Schwung je Windung
    def b(y,dz):
        r=D.r(y)+24; P=[(cx-r+2*r*i/200, y-dz/2+dz*(i/200)+ .10*r*math.sin(math.pi*i/200)) for i in range(201)]
        return LineString(P).buffer(w/2,cap_style=2,quad_segs=Q)
    F=U([b(y,dz) for y,dz in zip(ys,dr)]).intersection(innen)
    P_=box(cx-platte[0],base-1,cx+platte[0],base+platte[1])
    if voll:
        k_=K.difference(U([b(y,dz) for y,dz in zip(ys,dr)])); 
        if rippen: k_=k_.difference(U([D.rib(x,g) for x in rk]))
        k_=rund(k_.difference(box(0,base-g,512,base+2)),rnd); save(d,n,bg,[(U([k_,rund(box(cx-platte[0],base,cx+platte[0],base+platte[1]),rnd)]),fl)]); return
    G=[K.difference(D.poly(o=fr)),K.intersection(box(0,0,512,D.top+fr)),K.intersection(box(0,base-fuss,512,base)),P_]+[D.rib(x,rw).intersection(K) for x in rk]
    L=[(innen,glasf)] if glasf else []
    save(d,n,bg,L+[(F,ro),(rund(U(G),rnd),fl)])
s('1'); s('2',bg=R,ro=B); s('3',bg=R,voll=True,rippen=False,w=26); s('4',fl=HF); s('5',bg=R,glasf=B,ro=RB); s('6',bg=R,voll=True,w=24,g=16); s('7',bg=S,fl=B,ro=R); s('8',ys=(318,248,186),dr=(70,56,36),w=36)
