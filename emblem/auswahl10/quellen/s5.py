import os,sys; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from strich import *
from shapely.geometry import Point, box
from shapely.ops import split
U=unary_union; rot=lambda g,a:affinity.rotate(g,a,origin=(540,540))
ROT,CREME,DUNKEL='#E01E2B','#F6EFE2','#14110F'
def weg(g,a=5200): return U([q for q in getattr(g,'geoms',[g]) if q.area>a])
def raus(n,g,f=CREME,h=ROT,R=388,dy=-10,mix=.3):
    g=weg(g); svg(f'{n}.svg',setze(g,480),DUNKEL); svg(f'{n}_profil.svg',setze(g,R,mix,(540,540+dy)),f,h)
S=lambda P,W,e=(14,-14),r=15: strich(P,W,e,r)
def liste(xs,oben,unten,b,bez_,wq,l,win,neig=14,eq=(4,-12)):
    o=[S([(x+neig,oben[i]),(x-7,540),(x+neig*.4,unten[i])],[(0,b*1.04),(.5,b*1.08),(1,b*.9)],(16-6*(i%2),-12-6*((i+1)%2))) for i,x in enumerate(xs)]
    q=S(bez(*bez_),wq,eq); return rot(U([q]+[unter(x,q,l) for x in o]),win)
X4=(262,447,632,817)

X=(232,437,642,847)
raus('r1',liste(X,(190,120,150,225),(905,960,935,870),148,((20,800),(300,800),(680,440),(1060,190)),[(0,262),(.5,205),(1,112)],60,7,eq=(-10,-16)))
raus('r2',liste(X,(190,120,150,225),(905,960,935,870),148,((20,830),(320,800),(680,400),(1060,230)),[(0,270),(.5,200),(1,96)],60,7,eq=(-10,-16)))
raus('r3',liste(X,(200,120,160,240),(890,960,930,860),146,((10,745),(330,900),(660,300),(1070,300)),[(0,110),(.42,250),(1,120)],60,7,eq=(6,-14)))
raus('r4',liste(X,(190,120,150,225),(905,960,935,870),148,((20,800),(300,800),(680,440),(1060,190)),[(0,262),(.5,205),(1,112)],60,7,eq=(-10,-16)),ROT,CREME)
