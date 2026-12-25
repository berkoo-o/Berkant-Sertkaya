from lib import *
from sk1 import fan
import os,glob; os.makedirs('sk2',exist_ok=True)
S={}
def el(rx,ry,a,z,cx=0,cy=0): return (cx+rx*math.cos(rad(a)), cy-ry*math.sin(rad(a))-z)
def stair3d(n,a0,sweep,ri,ro,k,h,grow=1.0,fuge=18,wall='voll',ro_fn=None,ri_fn=None,base=0):
    # Schraegblick: Trittflaechen schwarz, Setzstufen/Waende weiss mit Fuge; Maler-Reihenfolge nach Tiefe
    w=np.array([grow**i for i in range(n)]); w=w/w.sum()*sweep; F=[]; a=a0
    for i in range(n):
        b=a+w[i]; m=(a+b)/2; R=ro_fn(i) if ro_fn else ro; r=ri_fn(i) if ri_fn else ri; z=base+(i+1)*h
        T=np.linspace(a,b,24)
        top=Polygon([el(R,R*k,t,z) for t in T]+[el(r,r*k,t,z) for t in T[::-1]])
        aus=[]
        # aeussere Wand sichtbar wo sin<0 (vorn); innere Wand sichtbar wo sin>0 (hinten)
        for RR,vorn in((R,1),(r,0)):
            t2=[t for t in np.linspace(a,b,60) if (math.sin(rad(t))<0)==bool(vorn)]
            if len(t2)>1: aus.append(Polygon([el(RR,RR*k,t,z) for t in t2]+[el(RR,RR*k,t,0) for t in t2[::-1]]))
        # Setzstufen
        for t in (a,b): aus.append(Polygon([el(R,R*k,t,z),el(r,r*k,t,z),el(r,r*k,t,0),el(R,R*k,t,0)]))
        F.append((math.sin(rad(m)),top,aus)); a=b
    F.sort(key=lambda f:-f[0])
    schwarz=Polygon(); 
    for _,top,aus in F:
        wand=U([p.buffer(0) for p in aus])
        schwarz=schwarz.difference(U([wand,top]).buffer(fuge,join_style=2,mitre_limit=2))
        if wall=='voll': schwarz=schwarz.union(wand.difference(top.buffer(fuge,join_style=2,mitre_limit=2)))
        else: schwarz=schwarz.union(top)
    return schwarz
# A Treppe schraeg, Trittflaechen schwarz
S['A_schraeg_tritt']=U([stair3d(12,-60,330,170,460,.6,16,1.05,wall='tritt'),A.scale(disc(95),1,.75)])
S['B_schraeg_wand']=U([stair3d(11,-80,330,190,460,.55,20,1.03,wall='voll'),A.translate(A.scale(disc(100),1,.8),0,-60)])
# B2 nur Waende (Tritte weiss)
def neg(n,a0,sw,ri,ro,k,h,fuge=16):
    g=stair3d(n,a0,sw,ri,ro,k,h,1.05,fuge,'voll'); return g
# G Zwei Laeufe: oben und unten, Spitzen links/rechts
def zwei(n,r0,r1,ri,gap,pw=1.6,pup=70,k=1.0,rot=0):
    o=[]
    for h in (0,180):
        for i in range(n):
            ro=r0+(r1-r0)*(i/(n-1))**pw; a=h+180-i*180/n; o.append(seg(ri,ro,a-180/n,a,gap))
    return A.scale(A.rotate(U(o+[disc(pup)]),rot,origin=(0,0)),1,k,origin=(0,0))
S['G_zwei_laeufe']=zwei(6,190,470,105,20)
S['G2_zwei_flach']=zwei(7,230,500,110,20,2.2,72,1,0)
# H symmetrisch: Laenge aus Mandel, gestuft
def mandel(n,W,H,ri,gap,pup,off=0,stufe=True,hu=None):
    L=linse(W,H,hu); o=[]
    for i in range(n):
        a=off+i*360/n; m=a+180/n
        ray=LineString([(0,0),P(2000,m)]).intersection(L); ro=ray.length
        o.append(seg(ri,ro,a,a+360/n,gap) if stufe else seg(ri,2000,a,a+360/n,gap).intersection(L))
    return U(o+[disc(pup)])
S['H_mandel_sym']=mandel(14,1000,270,120,20,72,-180/14)
S['H2_mandel_sym16']=mandel(12,1000,320,130,22,78,-15)
# D Volle Mandel, Faecher als Loecher, letzte Stufe bricht durch
f=fan(10,40,310,150,300,95,0,1.13)
f=[x.buffer(-9,join_style=2) for x in f]
S['D_vollmandel']=linse(1000,340).difference(U(f[:-1]+[disc(0.1)]))
# E Halbgeschlossen mit schwerem Lid, Faecher waechst links->rechts
f=[]
n=9; w=np.array([1.17**i for i in range(n)]); w=w/w.sum()*180; a=180
for i in range(n): f.append(seg(130,230+i*30,a,a+w[i],22)); a+=w[i]
lid=box(-420,-120,490,-24)
S['E_schwerlid']=U([*f,disc(92).intersection(box(-99,0,99,99)),lid])
# E2 Lid als Bogen (gewoelbt), Faecher darunter ausgeschnitten
B=disc_big(620,(20,560)); lid=B.difference(disc_big(620,(20,650))).intersection(box(-480,-200,520,140))
g=U(fan(11,150,300,170,400,100,20,1.14,dirn=1)+[disc(66)]).difference(disc_big(3000,(0,-3060)))
S['E2_schlaf']=U([g,box(-460,40-190,460,-90)]) 
# F geschwungene Stufen, offen
def bieg(g,k):
    from shapely import transform, segmentize
    g=segmentize(g,6)
    def T(c):
        r=np.hypot(c[:,0],c[:,1]); t=np.arctan2(c[:,1],c[:,0])+k*(r/460)**1.0
        return np.c_[r*np.cos(t),r*np.sin(t)]
    return transform(g,T)
S['F_geschwungen']=U([bieg(U(fan(10,50,310,170,460,100,22,1.14)),-.7),disc(60)])
# I Stufen als Bogen ueber Pupille (Oberlid), Unterlid = ein Zug
o=[seg(190,300+i*26,180-i*20-20,180-i*20,20) for i in range(9)]
S['I_bogen']=U(o+[disc(130)])
# J wachsende Stufen mit Aussenkante als ebene (gerade) Bretter + Mandelspitze
o=[];a=0;n=11
for i in range(n):
    w=16+i*3.4; ro=200*(1.095**i)
    o.append(Polygon([P(100,a),P(ro,a),P(ro/math.cos(rad(w/2))*0+ro*1.0,a+w),P(100,a+w)]).difference(disc(110)).buffer(-10,join_style=2)); a+=w
S['J_kanten']=U(o+[disc(68)])
# K Ein-Zug: Spirale als Band mit Stufen-Aussenkante (Silhouette) in Mandel
sil=U(fan(9,-20,320,210,470,0,0,1.12)); 
S['K_silh_auge']=U([sil.difference(disc(165)),disc(95)])
if __name__=='__main__':
    for k,g in S.items(): svg(fit(g),f'sk2/{k}.svg')
