from lib import *; import sys
pi=math.pi
def stern(r,n,r2,a0=pi/2): return [((r if i%2==0 else r2)*math.cos(a0+i*pi/n),(r if i%2==0 else r2)*math.sin(a0+i*pi/n)) for i in range(2*n)]
def box(x,y,w,h): return [(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)]
def pics():
    c=lambda x,y,r:[(x+a,y+b) for a,b in ring(r,60)]
    def haus(p): p([(-.75,-.7),(.75,-.7),(.75,.1),(0,.8),(-.75,.1)]); p(box(0,-.35,.36,.7),0)
    def muenze(p): p(ring(.8)); p(ring(.62),0); p(ring(.40))
    def urne(p): p(box(0,-.3,1.5,.85)); p(box(0,.02,.8,.12),0); p(dreh(box(0,.42,.55,.62),.12)); p(box(0,-.02,.7,.10),0)
    def zug(p): p(box(0,.05,1.0,1.3)); p(box(0,.28,.7,.42),0); p(c(-.27,-.33,.11),0); p(c(.27,-.33,.11),0); p([(-.45,-.62),(-.28,-.62),(-.5,-.9),(-.7,-.9)]); p([(.45,-.62),(.28,-.62),(.5,-.9),(.7,-.9)])
    def windrad(p):
        p([(-.05,.2),(.05,.2),(.09,-.95),(-.09,-.95)])
        for i in range(3): p(dreh([(-.03,0),(.10,.2),(.02,.78),(-.05,.78)],i*2*pi/3+.25,0,.2))
        p(c(0,.2,.11))
    def waage(p): p(box(0,-.05,.10,1.4)); p(box(0,.55,1.4,.10)); p(box(0,-.78,.7,.12)); p([(-.98,-.05),(-.34,-.05),(-.48,-.32),(-.84,-.32)]); p([(.98,-.05),(.34,-.05),(.48,-.32),(.84,-.32)]); [p([(s*.66-.025,.55),(s*.66+.025,.55),(s*.66+.30*k+.02,-.05),(s*.66+.30*k-.02,-.05)]) for s in (-1,1) for k in (-1,1)]
    def saeulen(p): p([(-.85,.35),(0,.85),(.85,.35)]); p(box(0,-.72,1.7,.18)); [p(box(x,-.13,.2,.8)) for x in (-.56,-.19,.19,.56)]
    def fabrik(p): p([(-.85,-.75),(-.85,.0),(-.45,.3),(-.45,.0),(-.05,.3),(-.05,.0),(.35,.3),(.35,.0),(.85,0),(.85,-.75)]); p(box(.62,.4,.2,.9)); [p(box(x,-.35,.2,.2),0) for x in (-.5,0,.5)]
    def baum(p): p(box(0,-.80,.20,.34)); p([(-.72,-.66),(.72,-.66),(0,.12)]); p([(-.56,-.18),(.56,-.18),(0,.52)]); p([(-.40,.26),(.40,.26),(0,.95)])
    return [maske(f,300,1.2) for f in (haus,muenze,urne,zug,windrad,waage,saeulen,baum)]
IN=dict(i1='CC1A2E',i2='86102A'); RAND=['8C0E22','BB1427','E01E2B']; PIC=['FF8472','E23A40']
def szene(ax=.285,ay=.285,ang=.24,lift=0,tief=1,big=.955,pic=1,rings=(1.62,1.49,1.36),step=.20,weich=0,st=('5E0A1D','8C0E22','BB1427','E01E2B')):
    bod=.20-step*3*tief-.004; L=['cam 0 -1.35 5.2 0 -.045 0 .272 0 5','sun -.62 .62 1.05 .14 1.12 1.05 .99','sky .60 .30 .29 .80 .57 .52']
    L+=mats([IN['i1'],IN['i2'],'FFF3EB','FFF3EB'],.10)+mats(st)+mats(RAND)+mats(PIC,.10)
    L.append(f'grid {D}g_e1n.bin 11 300 3'); 
    for k in range(3): L.append(f'lay {bod+step*(3-k)*tief+.0013*(3-k)} {min(.02,step*tief+.0012)} {4+k} {8+k} {k} 0 1 0 0 0')
    L.append(f'lay {bod} .02 7 7 -1 0 1 0 0 0')
    T,a,O2,mn=faltblatt(ax,ay); lo=min(0,O2[2]); h=max(0,weich-abs(O2[2]))/max(weich,1e-9); lo-=h*h*weich/4; c,s=math.cos(ang),math.sin(ang); k={'i1':0,'i2':1,'o1':2,'o2':3}; g=lambda p:[big*(p[0]*c-p[1]*s),big*(p[0]*s+p[1]*c),big*(p[2]-lo)+bod+.004+lift]
    for t,n,e,q in T:
        w=[g(p) for p in t]; L.append('tri '+' '.join('%.6f'%x for p in w for x in p)+f' {k[n]} {k[n]} {e[0]} {e[1]} {e[2]}')
        if pic and n[0]=='i': # Symbol: aufrecht mit Fuss zur Mitte
            m=[(w[1][i]+w[2][i])*.5*.72+w[0][i]*.28 for i in range(3)]; nn=cr(sub(w[1],w[0]),sub(w[2],w[0])); l=math.sqrt(sum(v*v for v in nn)); nn=[v/l for v in nn]; y=sub([(w[1][i]+w[2][i])/2 for i in range(3)],w[0]); l=math.sqrt(sum(v*v for v in y)); y=[v/l for v in y]; x=cr(y,nn)
            L.append(f'pic {3+2*q+(n=="i2")} {11 if n=="i1" else 12} '+' '.join('%.6f'%v for v in m+x+y)+f' {.097*big}')
    
    # Freiraum: Abstand jeder Blattkante zu den Ringen, solange sie unter deren Oberkante liegt
    fr=9
    for t,n,e,q in T:
        w=[g(p) for p in t]
        for i in range(3):
            for u in np.linspace(0,1,9):
                p=[w[i][j]*(1-u)+w[(i+1)%3][j]*u for j in range(3)]
                for m in range(3):
                    if p[2]<bod+step*(3-m)*tief+.0013*(3-m)+.002: fr=min(fr,rings[m]-math.hypot(p[0],p[1]))
    return L,(mn,fr)
def vorb(rings=(1.62,1.49,1.36)):
    y,x=(np.mgrid[0:300,0:300]+.5)/300*6-3; r=np.hypot(x,y); P=pics(); np.stack([R-r for R in rings]+[p*3/1.2 for p in P]).astype(np.float32).tofile(D+'g_e1n.bin')
if __name__=='__main__':
    vorb(); L,m=szene(); print(m); render(L,int(sys.argv[1]),int(sys.argv[2]),'e1.png')
