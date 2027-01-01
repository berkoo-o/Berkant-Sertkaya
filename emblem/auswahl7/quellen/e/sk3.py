from lib import *
from sk1 import fan
import os; os.makedirs('sk3',exist_ok=True)
S={}
def F(n,a0,sweep,ri,ros,gap,grow,dirn=-1,minw=0):
    w=np.array([grow**i for i in range(n)]); w=w/w.sum()*sweep; a=a0;o=[]
    for i in range(n):
        b=a+dirn*w[i]; o.append(seg(ri,ros[i],min(a,b),max(a,b),gap)); a=b
    return o
def geo(a,b,n): return [a*(b/a)**(i/(n-1)) for i in range(n)]
def lin(a,b,n): return [a+(b-a)*i/(n-1) for i in range(n)]
# D: volle Mandel
S['D1']=linse(1000,330).difference(U(F(9,62,300,112,lin(170,318,9),20,1.17)))
S['D2_gross']=linse(1000,330).difference(U(F(9,75,300,120,lin(180,390,9),22,1.17)).intersection(linse(880,285)))
# D3 Mandel, weisser Faecher waechst bis er unten/links ganz aus der Mandel bricht
S['D3_bricht']=linse(1000,330).difference(U(F(9,95,285,120,lin(170,470,9),24,1.17)))
# D4 Mandel asymmetrisch: Oberlid hoch, Unterlid flach, Iris vom Oberlid verdeckt
L=linse(1000,250,320); I=linse(1000-110,190,275)
S['D4_oben_flach']=L.difference(U(F(9,30,300,118,lin(190,330,9),22,1.17)).intersection(I))
# D5 10 Stufen, Start oben Mitte, volle Drehung weniger Spalt
S['D5_340']=linse(1000,335).difference(U(F(10,92,338,108,lin(165,325,10),20,1.16)))
# E Kuppel+Faecher
def E(n,r0,r1,dome,gap,grow,ri,pup,g2):
    f=U(F(n,180,180,ri,lin(r0,r1,n),gap,grow,1)); k=box(-2000,0,2000,2000)
    f=f.difference(box(-2000,-2000,2000,g2/2)); d=dome.intersection(box(-2000,-2000,2000,-g2/2))
    return U([f,d,disc(pup).intersection(box(-2000,g2/2,2000,2000))])
S['E1_kuppel']=E(8,230,430,disc(430),26,1.17,150,108,28)
S['E2_mandelkuppel']=E(8,230,430,linse(1040,250),26,1.17,150,108,28)
S['E3_sichel']=E(8,230,430,linse(1040,330).difference(disc_big(900,(0,870-40))),26,1.17,150,108,28)
S['E4_flachlid']=E(8,220,420,box(-480,-110,480,0),26,1.17,150,108,28)
# G zwei Laeufe
def G(n,r0,r1,ri,gap,pw,pup,grow=1,rot=0,geoL=False):
    ros=geo(r0,r1,n) if geoL else [r0+(r1-r0)*(i/(n-1))**pw for i in range(n)]
    f=U(F(n,180,180,ri,ros,gap,grow)); return A.rotate(U([f,A.rotate(f,180,origin=(0,0)),disc(pup)]),rot,origin=(0,0))
S['G1']=G(6,185,480,120,24,1.5,82)
S['G2_geo']=G(6,180,500,120,24,1,82,1.0,0,True)
S['G3_5']=G(5,190,480,125,26,1.4,85)
S['G4_rot']=G(6,185,480,120,24,1.5,82,1.0,-20)
S['G5_schmal']=G(6,190,500,120,24,2.0,82,.88)
S['G6_7']=G(7,185,500,125,22,1.7,86,.93)
if __name__=='__main__':
    for k,g in S.items(): svg(fit(g),f'sk3/{k}.svg')
