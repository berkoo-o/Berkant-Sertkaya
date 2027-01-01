from tk2 import *
def hakenauge(W,H,W2,H2,lines,g=20,pr=80,ry=None,op=8.5,rund=2.5,pc=(0,0),fv=0):
    def C(s,sg):
        w=W+(W2-W)*s/2; hh=H+(H2-H)*s/2; R=(w*w+hh*hh)/(2*hh); cy=(R-hh)
        a=np.linspace(0,2*pi,1800,endpoint=False); return poly(np.c_[R*np.cos(a),R*np.sin(a)-sg*cy])
    Cu=lambda s:C(s,-1); Cl=lambda s:C(s,1)
    LI=box(-900,-900,0,900); RE=box(0,-900,900,900)
    rot=lambda q:A.rotate(q,180,origin=(0,0)); M=lambda s:Cl(s).intersection(Cu(1+s))
    FR=rot(M(0).difference(M(1)).intersection(LI))
    def Z(a,b):
        L=M(a).difference(M(b)).intersection(LI)
        R=U([Cl(a).difference(Cl(b)).intersection(Cu(0)).intersection(RE).difference(Cl(1)), Cu(1+a).difference(Cu(1+b)).intersection(Cl(1)).intersection(RE)]).difference(FR)
        return U([L.buffer(.08),R.buffer(.08)]).buffer(1).buffer(-1)
    G0=Z(0,1); F0=rot(G0)
    F=F0.difference(G0.buffer(g,quad_segs=24)); G=U([Z(a,b) for a,b in lines]).difference(F.buffer(g,quad_segs=24))
    auf=lambda q:teile(q.buffer(-op,quad_segs=16).buffer(op,quad_segs=16),2500)
    F=auf(F);G=auf(G)
    return U([F,G,disc(*pc,pr,ry)])
if __name__=='__main__':
    S={}; t3=((0,.2),(.4,.6),(.8,1)); t2=((0,1/3),(2/3,1)); f5=((0,.2),(.4,.6))
    S['a']=hakenauge(450,330,200,125,t3,pr=72)
    S['b']=hakenauge(450,330,200,125,t2,pr=72,g=28)
    S['c']=hakenauge(450,360,210,160,t3,pr=84)
    S['d']=hakenauge(450,340,230,150,((0,.36),),pr=86,g=30)
    S['e']=hakenauge(450,350,190,125,t3,pr=72,g=23)
    S['f']=hakenauge(450,300,190,100,t2,pr=66,g=26)
    S['g']=treppe2(al(450,330),ell(235,130),8,68,110,ph=1/16,ball=(0,14,80),l=28)
    S['h']=treppe2(al(450,345),ell(215,120),8,78,130,ph=1/16,ball=(0,16,80),l=28)
    for k,g in S.items(): svg(fit(g),f's6/{k}.svg')
