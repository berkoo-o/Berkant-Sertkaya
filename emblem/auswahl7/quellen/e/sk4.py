from lib import *
from sk3 import F,lin,geo
import os; os.makedirs('sk4',exist_ok=True)
S={}
def oval(x): return x
# D6: Schluesselloch (Luecke unten), Stufen von unten rechts ueber oben nach unten links
def D(n,start,sweep,ri,r0,r1,gap,grow,W=1000,ho=330,hu=330,dirn=1,clip=None,cy=0,tip=10):
    f=A.translate(U(F(n,start,sweep,ri,lin(r0,r1,n),gap,grow,dirn)),0,cy)
    if clip: f=f.intersection(clip)
    return rund(linse(W,ho,hu),tip).difference(f)
S['D6_schluessel']=D(9,-68,316,108,170,330,22,1.15,ho=345,hu=345)
S['D7_schluessel_gross']=D(9,-66,312,112,175,440,24,1.15,ho=330,hu=330,clip=linse(860,272))
S['D8_oben']=D(9,60,300,118,175,440,24,1.17,dirn=-1,clip=linse(860,272))
# D9 Kern + freistehendes Lid
K=linse(1000,300); 
S['D9_doppellid']=U([D(9,60,300,112,170,300,22,1.17,ho=312,hu=312,dirn=-1),linse(1130,440,10).difference(linse(1130,375,40)).difference(box(-900,-60,900,900))])
# E: Lid + Treppe als Unterlid
def E(n,r0,r1,lid,gap,grow,ri,pup,g2,px=0,pw=1,ro=None):
    ros=ro or [r0+(r1-r0)*(i/(n-1))**pw for i in range(n)]
    f=U(F(n,180,180,ri,ros,gap,grow,1)).difference(box(-2000,-2000,2000,g2/2))
    return U([A.translate(U([f,disc(pup).intersection(box(-2000,g2/2,2000,2000))]),px,0),lid])
def kup(w,h,g2,rx=0): return rund(linse(w,h,1).intersection(box(-2000,-2000,2000,-g2/2)),rx) if rx else linse(w,h,1).intersection(box(-2000,-2000,2000,-g2/2))
S['E5_bis_rand']=E(8,235,500,kup(1040,265,28),26,1.15,158,112,28)
S['E6_versetzt']=E(8,250,560,kup(1040,265,28),26,1.15,158,112,28,px=-40,pw=1.25)
S['E7_hoch']=E(8,240,470,kup(1000,330,28),28,1.16,165,120,28)
S['E8_schraeg']=A.rotate(E(8,240,450,kup(1040,265,28),26,1.16,158,112,28),-10,origin=(0,0))
# E9 Lid tief ueber der Pupille, mehr Stufen sichtbar (Schnitt oberhalb der Mitte)
def Eb(n,a0,sw,ri,r0,r1,pup,cut,g2,lid,grow,gap):
    f=U(F(n,a0,sw,ri,lin(r0,r1,n),gap,grow,1)); g=U([f,disc(pup)]).intersection(box(-2000,-cut+g2,2000,2000)); return U([g,A.translate(lid,0,-cut+g2/2)])
S['E9_tief']=Eb(9,165,210,150,235,450,106,50,28,kup(1060,250,28),1.16,26)
S['E10_steil']=E(9,215,480,kup(1000,240,30),26,1.2,160,112,30)
# E11 geschwungenes Lid: untere Kante gewoelbt, Faecher folgt der Kante
bo=disc_big(1500,(0,1500-60)); lid=linse(1040,280,1).difference(bo).intersection(box(-900,-900,900,0))
g=U([U(F(9,172,196,150,lin(230,455,9),26,1.16,1)),disc(108)]).intersection(disc_big(1500,(0,1500-60+28)))
S['E11_gewoelbt']=U([lid,g])
S['E12_zwei']=U([E(8,235,470,kup(1040,265,28),26,1.15,158,112,28),])
if __name__=='__main__':
    for k,g in S.items(): svg(fit(g),f'sk4/{k}.svg')
