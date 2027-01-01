from lib import *
import os; os.makedirs('sk',exist_ok=True)
S={}
def fan(n,a0,sweep,r0,r1,ri,gap,grow=1.0,dirn=-1,pw=1.0,rr=0):
    w=np.array([grow**i for i in range(n)]); w=w/w.sum()*sweep; a=a0; o=[]
    for i in range(n):
        ro=r0+(r1-r0)*(i/(n-1))**pw; b=a+dirn*w[i]
        o.append(seg(ri,ro,min(a,b),max(a,b),gap,rr=rr)); a=b
    return o
# 01 offener Faecher, Stufen werden laenger UND breiter
S['01_faecher']=U(fan(10,60,300,170,460,95,20,1.16)+[disc(55)])
# 02 dasselbe im Augenlid
f=U(fan(10,20,330,110,330,70,16,1.14)+[disc(40)])
o=linse(1000,300); S['02_lider']=U([linse(1000,330).difference(linse(840,262)),f.intersection(linse(800,250))])
# 03 Halbgeschlossen: gerader Lidschnitt, Faecher haengt darunter
f=U(fan(9,180,180,180,470,100,22,1.18,dirn=1)); 
S['03_halb']=U([f,disc(70).intersection(box(-99,0,99,99)),box(-300,-60,480,-22)])
# 04 Exzentrische Pupille: Stufen zwischen grossem Kreis und versetzter Pupille
o=[]
n=12
for i in range(n):
    a0=-90+i*360/n; o.append(seg(120,1000,a0,a0+360/n,20,c=(0,150)).intersection(disc(460)))
S['04_exzentrisch']=U(o+[disc(70,(0,150))])
# 05 Mandel aus Stufen: Umriss = Auge, Stufen wachsen von links nach rechts
o=[]
for i,s in enumerate(fan(13,170,340,900,900,120,20,1.0)): o.append(s.intersection(linse(1000,150+i*22,150+i*22)))
S['05_mandelstufen']=U(o+[disc(75)])
# 06 Lid laeuft in Spirale ueber, massive Stufensilhouette mit Pupillenloch
sil=U(fan(11,0,330,200,470,0,0,1.12)); S['06_silhouette']=sil.difference(disc(110))
# 07 Treppe im Vollkreis ausgespart
S['07_negativ']=disc(470).difference(U(fan(10,75,300,150,420,90,18,1.15)+[disc(50)]))
# 08 Zwei Faecher als Lider (Punktsymmetrie vermeiden: oben gross, unten klein)
ob=U([seg(170,250+i*24,180-i*20-20,180-i*20,18) for i in range(9)]); un=U([seg(170,440-i*22,-20*i-20,-20*i,18) for i in range(9)])
S['08_volle_runde']=U([ob,disc(95)])
# 09 Baender: jede Stufe ein Bogenband, Konzentrisch versetzt (Treppenschacht von oben)
o=[]
for k in range(4):
    for i in range(12):
        pass
o=[seg(120+i*28,170+i*36,90-i*33-33,90-i*33,16) for i in range(10)]
S['09_schacht']=U(o+[disc(70)])
# 10 Auge, dessen Oberlid Treppe ist
o=[]
for i in range(9):
    x=-440+i*98; h=60+i*0+ 250*math.sin(math.pi*(i+.5)/9); o.append(box(x,-h,x+80,-20))
S['10_lidstufen']=U([U(o).difference(disc(180)),disc(110),linse(1000,10,260).difference(linse(860,30,205)).intersection(box(-600,10,600,600))])
# 11 Faecher mit Schraegblick (Ellipse) + dicker Lidbogen oben
f=A.scale(U(fan(11,40,320,160,450,90,20,1.13)+[disc(55)]),1,.62,origin=(0,0))
S['11_ellipse']=f
# 12 Faecher in grossem Oberlid: Bogen dick->duenn
lid=disc(470).difference(disc(400,(0,60)))
S['12_sichellid']=U([lid,A.translate(U(fan(9,200,280,120,330,75,18,1.17)+[disc(42)]),0,60).intersection(disc(380,(0,60)))])
# 13 Stufen als Rechtecke gedreht (Bretter), offen
o=[]
for i in range(11):
    L=150+i*32; b=box(90,-(26+i*5),90+L,26+i*5); o.append(A.rotate(b,-60+i*29,origin=(0,0)))
S['13_bretter']=U(o)
# 14 Tangentiale Stufen (Schluss am Kreis), glatte Aussenkurve
o=[]
for i in range(9):
    o.append(seg(110,1000,200-i*36-36,200-i*36,22).intersection(disc(200+i*30,( (i*2),0))))
S['14_9stufen']=U(o)
for k,g in S.items(): svg(fit(g),f'sk/{k}.svg')
