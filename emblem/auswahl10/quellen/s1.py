import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from strich import *
U=unary_union; rot=lambda g,a:affinity.rotate(g,a,origin=(540,540))
ROT,CREME,DUNKEL='#E01E2B','#F6EFE2','#14110F'
def spur(y0,y1,x0,x1,k0,k1): d=x1-x0; return bez((x0,y0),(x0+d*k0,y0),(x1-d*k1,y1),(x1,y1))
def ueber(q,rest,l): return U([q]+[unter(x,q,l) for x in rest])
def raus(n,g,f=CREME,h=ROT,R=392,dy=-8):
    svg(f'{n}.svg',setze(g,480),DUNKEL); svg(f'{n}_profil.svg',setze(g,R,.3,(540,540+dy)),f,h)
# --- Spurwechsel mit drei Bahnen: einer wechselt, zwei ruecken auf
def bahn3(bq,bo,l,win,x=(170,910),k=(.7,.7),Y=(230,540,850),ko=(.45,.5),aus=((0,0),(0,0)),ends=((14,-10),(14,-16))):
    q=strich(spur(Y[0],Y[2],x[0],x[1],*k),[(0,bq*1.08),(.5,bq*.94),(1,bq)],ends[0],14)
    o=[strich(spur(Y[i+1],Y[i],x[0]+aus[i][0],x[1]+aus[i][1],*ko),[(0,bo),(.5,bo*1.05),(1,bo*.92)],ends[1],14) for i in range(2)]
    return rot(ueber(q,o,l),win)
raus('k1',bahn3(230,190,84,-14))
raus('k2',bahn3(250,170,90,-8,Y=(210,545,870),aus=((40,30),(-30,-60))))
raus('k3',bahn3(220,200,80,-24,k=(.62,.62),x=(140,940)))
# steiler, kompakter
raus('k4',bahn3(240,196,86,18,x=(230,850),k=(.75,.75),Y=(200,540,880)))
# nur einer, zwei Reste auf jeder Seite kurz: Kreuzung als Schlagstrich
raus('k5',bahn3(300,150,84,-14,Y=(235,560,845),aus=((-20,40),(60,-20))))
# --- vier Bahnen, aber zwei tauschen: oben und unten bleiben ruhig
def tausch(b,l,win):
    Y=(170,417,663,910); x=(180,900)
    a=strich(spur(Y[1],Y[2],*x,.55,.55),[(0,b*1.1),(.5,b),(1,b*1.1)],(12,-12),14); c=strich(spur(Y[2],Y[1],*x,.55,.55),[(0,b),(1,b)],(12,-12),14)
    o=[strich([(x[0]+30,Y[0]-6),(540,Y[0]-26),(x[1]-60,Y[0])],[(0,b),(1,b*.9)],(12,-12),14),strich([(x[0]+70,Y[3]),(540,Y[3]+20),(x[1]-20,Y[3]-6)],[(0,b*.9),(1,b)],(12,-12),14)]
    return rot(U([a,unter(c,a,l)]+o),win)
raus('t1',tausch(150,60,-12)); 
def einer(b,l,win,n=4):
    # n parallele Striche, einer faellt schraeg ueber alle
    o=[strich([(250+i*190,190+30*(i%2)),(236+i*190,540),(246+i*190,900-40*((i+1)%2))],[(0,b),(.5,b*1.06),(1,b*.92)],(14,-16),14) for i in range(n)]
    q=strich(bez((110,760),(330,820),(640,360),(980,300)),[(0,b*1.2),(.5,b*1.5),(1,b*1.1)],(10,-10),14)
    return rot(ueber(q,o,l),win)
raus('t2',einer(112,58,6))
