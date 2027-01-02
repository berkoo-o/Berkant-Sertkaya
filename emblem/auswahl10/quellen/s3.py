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
raus('p1',liste(X4,(190,130,150,215),(905,950,930,880),122,((70,735),(330,850),(640,350),(1010,300)),[(0,120),(.45,205),(1,150)],60,7))
raus('p2',liste(X4,(230,130,160,120),(870,955,900,950),122,((40,640),(300,900),(660,220),(1045,430)),[(0,95),(.5,220),(1,120)],60,7))
raus('p3',liste(X4,(190,130,150,215),(905,950,930,880),126,((60,800),(300,790),(660,440),(1010,215)),[(0,235),(.5,185),(1,105)],62,7,eq=(-10,-16)))
raus('p4',liste((300,540,780),(170,120,190),(900,955,890),160,((60,760),(330,850),(640,330),(1020,290)),[(0,130),(.45,230),(1,160)],70,7))
raus('p5',liste(X4,(190,130,150,215),(905,950,930,880),122,((70,735),(330,850),(640,350),(1010,300)),[(0,120),(.45,205),(1,150)],60,7),ROT,CREME)
# h3 sauber: links Strichlagen quer, rechts laufen die Striche an der Naht entlang, Umriss leicht schief
def feld(form,naht,l,nl,nr,win,wl,br,gr):
    K=form; c=LineString(kurve(bez(*naht))); C=list(c.coords); T=split(box(-300,-300,1400,1400),LineString([(C[0][0]-60,-400)]+C+[(C[-1][0]+20,1500)])); T=sorted(T.geoms,key=lambda g:g.centroid.x)
    b,g=nl; H=[S([(-80,540+(i-(len(wl)-1)/2)*(b+g)+wl[i]+26),(300,540+(i-(len(wl)-1)/2)*(b+g)+wl[i]-4),(1200,540+(i-(len(wl)-1)/2)*(b+g)+wl[i]-60)],[(0,b),(.4,b*1.05),(1,b)]) for i in range(len(wl))]
    L=T[0].difference(c.buffer(l/2)); li=U(H).intersection(K).intersection(L)
    re=[]; d=l/2
    for w in br:
        a=c.buffer(d+w,cap_style=2,resolution=48).difference(c.buffer(d,cap_style=2,resolution=48)).intersection(T[1]).intersection(K); re.append(a); d+=w+gr
    e=lambda q:q.buffer(-15).buffer(30).buffer(-15)
    return rot(U([e(li)]+[e(x) for x in re]),win)
K=Point(540,540).buffer(480,quad_segs=96); E=rot(affinity.scale(K,.94,1.0),20)
N=((420,-120),(250,330),(700,640),(610,1200))
raus('q1',feld(E,N,62,(132,68),0,0,(0,0,0,0,0),(140,150,170),62),R=400,dy=0)
raus('q2',feld(E,((330,-120),(250,430),(790,560),(740,1200)),66,(160,76),0,-10,(0,0,0,0),(170,200),66),R=400,dy=0)
raus('q3',feld(E,((560,-120),(280,330),(760,700),(480,1200)),66,(160,76),0,8,(0,0,0,0),(170,210),66),R=400,dy=0)
r=box(170,130,910,950).buffer(90)
raus('q4',feld(rot(affinity.skew(r,-8),0),((560,-120),(240,360),(800,680),(500,1200)),66,(160,76),0,-6,(0,0,0,0),(170,230),66),R=392,dy=-8)
