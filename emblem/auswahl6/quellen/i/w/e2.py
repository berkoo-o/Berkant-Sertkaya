from lib import *; import sys; from e1 import box
pi=math.pi; H=4.2
# Tunnelbuch: Blick durch runde Papierlagen in eine Strassenschlucht, in der Sonne steht eine Tuer offen
def stadt():
    G=[]; rnd=np.random.default_rng(12)
    hor=[-.60,-.50,-.41,-.33,-.26]   # Grundlinie je Lage
    def fen(p,x,y,w,h,nx,ny,skip=.25,f=.5):
        for i in range(nx):
            for j in range(ny):
                if rnd.random()>skip: p(box(x+w*((i+.5)/nx-.5),y-h*(j+.5)/ny,w/nx*f,h/ny*f*1.05),0)
    def giebel(p,x,w,h,b=-2,t=.5): p([(x-w/2,b),(x+w/2,b),(x+w/2,h),(x,h+w*t),(x-w/2,h)])
    def stufen(p,x,w,h,n=4):
        p(box(x,(h-2)/2,w,h+2)); [p(box(x,h+(i+.5)*w*.13,w*(1-(i+1)/(n+.6)),w*.135)) for i in range(n)]
    def kirche(p,x,w,h): giebel(p,x,w,h,-2,2.1); p(box(x,h+w*2.25,.014,w*.5)); p(box(x,h+w*2.32,w*.28,.014))
    def turm(p,x,h,s): p([(x-.030*s,-2),(x+.030*s,-2),(x+.012*s,h),(x-.012*s,h)]); p([(x+a*s,h+b*s) for a,b in ring(.075,50)]); p(box(x,h+.10*s,.05*s,.07*s)); p([(x-.010*s,h+.1*s),(x+.010*s,h+.1*s),(x+.003*s,h+.42*s),(x-.003*s,h+.42*s)])
    def rad(p,x,h,s,a0): 
        p([(x-.016*s,-2),(x+.016*s,-2),(x+.008*s,h),(x-.008*s,h)]); [p(dreh([(-.006*s,0),(.020*s,.07*s),(.004*s,.30*s),(-.007*s,.30*s)],a0+i*2*pi/3,x,h)) for i in range(3)]; p([(x+a*s,h+b*s) for a,b in ring(.017,24)])
    def kran(p,x,h,s): p(box(x,(h-2)/2,.028*s,h+2)); p(box(x-.10*s,h,.62*s,.026*s)); p([(x-.013*s,h),(x+.013*s,h),(x,h+.10*s)]); p([(x,h+.10*s),(x-.36*s,h+.01),(x-.36*s,h-.0),(x,h+.09*s)]); p([(x,h+.10*s),(x+.19*s,h+.01),(x+.19*s,h),(x,h+.09*s)]); p(box(x-.30*s,h-.08*s,.008,.16*s)); p(box(x-.30*s,h-.18*s,.06*s,.045*s)); p(box(x+.17*s,h-.03*s,.06*s,.05*s))
    boden=lambda p,k:p([(-2,-2),(2,-2),(2,hor[k]),(-2,hor[k])])
    def l0(p):
        boden(p,0); p(box(-.90,-.6,.42,2.2)); fen(p,-.86,.42,.28,.95,3,6,.2); giebel(p,-.55,.30,-.10); fen(p,-.55,-.13,.22,.30,2,2,.1); p(box(-.55,-.02,.055,.06),0)
        p(box(.92,-.7,.46,2.2)); fen(p,.90,.33,.32,.9,3,6,.2); stufen(p,.545,.31,-.06); fen(p,.545,-.10,.22,.32,2,2,.1)
        p(box(.86,.43,.012,.14)); p(box(.86,.47,.09,.010)); p(box(.86,.44,.06,.010)) # Antenne
    def l1(p):
        boden(p,1); stufen(p,-.70,.26,.26); fen(p,-.70,.22,.18,.55,2,4,.2); giebel(p,-.40,.24,.00); fen(p,-.40,-.03,.17,.30,2,2,.1); giebel(p,.42,.26,.03,t=.7); fen(p,.42,.00,.18,.32,2,2,.1); p(box(.70,-.7,.30,2.1)); fen(p,.70,.31,.21,.7,3,5,.25); kran(p,-.90,.56,.01)
    def l2(p): boden(p,2); kirche(p,-.52,.155,.23); p(box(-.52,.16,.05,.09),0); giebel(p,-.30,.20,-.03); fen(p,-.30,-.06,.13,.18,2,2,.1); giebel(p,.31,.20,-.05,t=.7); fen(p,.31,-.08,.13,.18,2,2,.1); p(box(.54,-.8,.20,2.06)); fen(p,.54,.20,.14,.5,2,5,.2)
    def l3(p): boden(p,3); turm(p,.40,.40,1.05); giebel(p,-.23,.15,-.04); giebel(p,-.38,.15,.07); fen(p,-.23,-.05,.10,.12,2,1,0); giebel(p,.24,.14,-.07); giebel(p,.52,.14,.02); fen(p,.24,-.09,.09,.11,2,1,0)
    def l4(p):
        boden(p,4)
        rad(p,-.335,.33,.85,.35); giebel(p,-.16,.10,-.14); giebel(p,-.27,.11,-.10); giebel(p,.17,.10,-.15); giebel(p,.28,.11,-.09)
    for f in (l0,l1,l2,l3,l4): G.append(maske(f,1100,1.6,3))
    return G
def bau():
    y,x=(np.mgrid[0:1100,0:1100]+.5)/1100*3.2-1.6; r=np.hypot(x,y); G=[R-r for R in (.955,.875)]+stadt()
    sun=np.hypot(x,y-.13)-.47; tb,tt=-.40,.13
    tuer=np.maximum(np.abs(x)-.10,np.abs(y-(tb+tt)/2)-(tt-tb)/2); G.append(np.maximum(sun,-tuer).astype(np.float32))
    G.append(maske(lambda p:p([(.10,tb),(.10,tt),(.235,tt+.05),(.235,tb)]),1100,1.6,3)) # Tuerblatt
    def figur(p):
        fx,fy,q=-.035,-.345,.225; Q=lambda *a:p([(fx+q*u*.80,fy+q*v) for u,v in a])
        p([(fx+a*q*.066,fy+q*(.905+b*.085)) for a,b in ring(1,40)]); Q((-.045,.74),(.045,.74),(.045,.83),(-.045,.83))
        Q((-.15,.40),(-.165,.70),(-.11,.775),(.11,.775),(.165,.70),(.15,.40)); Q((-.165,.70),(-.235,.40),(-.185,.385),(-.11,.62)); Q((.165,.70),(.215,.39),(.165,.38),(.11,.62))
        Q((-.15,.42),(-.005,.42),(-.045,.0),(-.15,.0)); Q((.15,.42),(.0,.42),(.055,.05),(.15,.05)); Q((-.17,.0),(-.04,.0),(-.04,.03),(-.17,.03))
    G.append(maske(lambda p:p([(-.15,-.5),(.15,-.5),(.15,.2),(-.15,.2)]),1100,1.6,1)); G.append(maske(figur,1100,1.6,3)); np.stack(G).astype(np.float32).tofile(D+'g_e2.bin')
def szene(cols,rim,dz=.10,hint=.12,sunl='sun -.50 .72 1.25 .16 1.12 1.05 1.0',sky='sky .50 .32 .31 .82 .66 .65',eb=.38,es=.56):
    L=[f'cam 0 0 {H} 0 0 0 {1/H} 0 4',sunl,sky]+mats(cols[:-1]+rim); n=len(cols)-1; m=2*n
    L+=mats(['FFF6F0'],-es)+mats([cols[-1]],-eb)+mats(['C81528'],-.25)+mats(['FFC9BC'],-.12); L.append(f'grid {D}g_e2.bin 11 1100 1.6'); z=0
    zf=-(n-2)*dz+.045; L+=mats(['3B0615'])
    for k in range(n): L.append(f'lay {z} .016 {k} {n+k} {k} 0 {(H-z)/H} 0 0 0'); z-=dz
    L.append(f'lay {zf} .012 {m+4} {m+4} 10 0 {(H-zf)/H} 0 0 0'); z-=.02; L.append(f'lay {z+.05} .008 {m+3} {m+3} 8 0 {(H-z)/H} 0 0 0'); L.append(f'lay {z} .016 {m} {m} 7 0 {(H-z)/H} 0 0 0'); z-=hint
    L.append(f'lay {z+.03} .01 {m+2} {m+2} 9 0 {(H-z)/H} 0 0 0'); L.append(f'lay {z} .02 {m+1} {m+1} -1 0 1 0 0 0'); return L
FARB=['3F0616','6E0A1E','8E0E22','BE1629','E4303A','F96456','FF9A88','FFAA9B']; RIM=['8C1428','A81A30','C8283A','E84648','FF7464','FF9C8A','FFBFB0']
if __name__=='__main__':
    bau(); S=int(sys.argv[1]) if len(sys.argv)>1 else 640; render(szene(FARB,RIM),S,int(sys.argv[2]) if len(sys.argv)>2 else 28,'e2.png')
