from lib import *
import os; os.makedirs('sk',exist_ok=True)
def out(n,g): svg(fit(g),f'sk/{n:02d}.svg')
X=lambda a,b,n=900: np.linspace(a,b,n)
# Einheit: x Phase*S
S=200
def strand(sg,A,ph=1.5*pi,w=60,S=S,f=np.cos): x=X(-ph,ph); return band(x*S,sg*A*f(x),w)
def clip(g,W,H=2000): return g.intersection(box(-W,-H,W,H))
# 1 zwei Straenge, verwebt, Pupille haengt am Lid
A=250;w=74
o=strand(-1,A,2.6,w); u=strand(1,A,2.6,w)
xr=pi/2*S
gapR=o.buffer(18).intersection(box(0,-999,999,999)); gapL=u.buffer(18).intersection(box(-999,-999,0,999))
g=U([o.difference(gapL),u.difference(gapR)])
iris=ell(0,-60,150).intersection(under(X(-1.5,1.5)*S,-A*np.cos(X(-1.5,1.5)),A*np.cos(X(-1.5,1.5))*.99))
out(1,U([g,iris]))
# 2 Kontrastlinie: dick im Scheitel
x=X(-2.5,2.5);wv=22+88*np.abs(np.cos(x))**1.3
g=U([band(x*S,-A*np.cos(x),wv),band(x*S,A*np.cos(x),wv),ell(0,0,95)]); out(2,g)
# 3 Kreis, Gegenwechsel
R=450;x=X(-1.3*pi,1.3*pi);SS=R/ (1.18*pi/1.0)*1.25
d=ell(0,0,R); a=215
top=under(x*SS,-999*np.ones_like(x),-a*np.cos(x)); bot=under(x*SS,a*np.cos(x),999*np.ones_like(x))
g=U([d.intersection(top.symmetric_difference(bot)),ell(0,0,120)]); out(3,g)
# 4 Schar in Scheibe mit Verflechtung
def schar(R,S,A,d,w,n,gap=16,k0=0,ph=2.6):
    x=X(-ph*pi,ph*pi,1600); ups=[band(x*S,-A*np.cos(x)-k*d-k0,w) for k in range(n)]; dn=[AF.scale(q,1,-1,origin=(0,0)) for q in ups]
    return ups,dn
u_,d_=schar(450,190,170,62,34,8)
UU=U(u_);DD=U(d_)
# links oben ueber, rechts unten ueber
L=box(-999,-999,0,999);RR=box(0,-999,999,999)
g=U([UU.difference(DD.buffer(16).intersection(L)),DD.difference(UU.buffer(16).intersection(RR))]).intersection(ell(0,0,450))
out(4,U([g,ell(0,0,95)]))
# 5 gedaempfte Welle: grosse Mitte, volle Tropfen
x=X(-3.5*pi,3.5*pi,2400); env=np.exp(-(np.abs(x)/3.6)**1.15); y=300*np.cos(x)*env; S5=62
ff=under(x*S5*1.0,-np.abs(y),np.abs(y)); c=under(X(-pi/2,pi/2)*S5,-300*np.cos(X(-pi/2,pi/2)),300*np.cos(X(-pi/2,pi/2)))
out(5,ff.difference(ell(0,0,70)).union(ell(0,0,30)))
# 6 wie 5 aber Mitte weit
def q6(S0=170,A=300):
    parts=[];cx=0
    x=X(-pi/2,pi/2); eye=under(x*S0,-A*np.cos(x),A*np.cos(x)); parts.append(eye.difference(eye.buffer(-46)).union(ell(0,0,120)))
    p=pi/2*S0
    for k,f in enumerate([.42,.2]):
        W=S0*f;ce=p+W*pi/2+18
        for s in(-1,1): parts.append(under(s*ce+x*W*s,-A*f*1.4*np.cos(x),A*f*1.4*np.cos(x)))
        p=ce+W*pi/2
    return U(parts)
out(6,q6())
# 7 Streifen, die sich woelben (Gauss), Scheibe
st=[]
for k in range(8):
    x=X(-480,480); b0=26+k*58; y=b0+ (215-b0*.36)*np.exp(-(x/170)**2); st+=[band(x,y,32),band(x,-y,32)]
out(7,U(st+[ell(0,0,120)]).intersection(ell(0,0,450)))
# 8 zwei Baender aus je 3 Linien verwebt
def multi(sg,A,S,ds,w,ph): 
    x=X(-ph,ph,1200);return U([band(x*S,sg*A*np.cos(x),2*abs(d)+w).difference(band(x*S,sg*A*np.cos(x),2*abs(d)-w)) if d else band(x*S,sg*A*np.cos(x),w) for d in ds]),band(x*S,sg*A*np.cos(x),2*max(ds)+w)
m1,f1=multi(-1,270,205,[0,52],26,2.7);m2,f2=multi(1,270,205,[0,52],26,2.7)
g=U([m1.difference(f2.buffer(18).intersection(L)),m2.difference(f1.buffer(18).intersection(RR)),ell(0,0,105)]);out(8,g)
# 9 Quadratisch: hohe Amplitude, dick, Enden senkrecht geschnitten
x=X(-pi,pi); g=U([band(x*140,-390*np.cos(x),95),band(x*140,390*np.cos(x),95)]).intersection(box(-440,-440,440,440)); out(9,U([g,ell(0,0,105)]))
# 10 Flaeche oben massiv, unten Linie: schwerer Blick
x=X(-2.35,2.35);lid=under(x*S,-300*np.cos(x)-40,-120*np.cos(x)); g=U([lid,band(x*S,250*np.cos(x),50)])
i=ell(0,30,150).intersection(under(x*S,-120*np.cos(x)-5,250*np.cos(x)));out(10,U([g,i]))
# 11 konzentrische Schar mit gemeinsamen Knoten, Fuellung wechselnd
x=X(-1.5*pi,1.5*pi,1500); S11=105;g=Polygon()
for a_ in [420,340,260,180]:
    g=g.symmetric_difference(under(x*S11,-np.abs(a_*np.cos(x)),np.abs(a_*np.cos(x))))
out(11,g.union(ell(0,0,95)))
# 12 Kreis negativ: zwei Sinus als Luecke in Scheibe
s1=band(X(-pi,pi)*170,-190*np.cos(X(-pi,pi)),44);s2=AF.scale(s1,1,-1,origin=(0,0))
g=ell(0,0,450).difference(s1.union(s2)); x=X(-pi/2,pi/2);e=under(x*170,-190*np.cos(x),190*np.cos(x))
g=g.difference(e).union(ell(0,0,115)); out(12,g)
# 13 Naht: Auge aus Phasenschar
g=[]
for k in range(7):
    a_=300*np.cos(k*pi/6) ; x=X(-pi/2-1,pi/2+1); g.append(band(x*230,a_*np.cos(x),24))
out(13,U(g).difference(ell(0,0,150)).union(ell(0,0,115)))
# 14 schraeg gestellt 45 Grad gestaucht
x=X(-2.6,2.6);wv=30+80*np.abs(np.cos(x))
g=U([band(x*S,-A*np.cos(x),wv),band(x*S,A*np.cos(x),wv)]);out(14,AF.rotate(U([g,ell(0,0,100)]),-35,origin=(0,0)))
# 15 Tropfenfluegel: Linsenring, Fluegelflaechen gefuellt
x=X(-2.45,2.45);y=290*np.cos(x);k=np.abs(x)>pi/2
eye=under(X(-pi/2,pi/2)*S,-290*np.cos(X(-pi/2,pi/2)),290*np.cos(X(-pi/2,pi/2)))
f=under(x*S,-np.abs(y),np.abs(y)).difference(eye.buffer(-1)); g=U([f.difference(eye.buffer(16)),eye.difference(ell(0,0,185)),ell(0,0,120)]);out(15,g)
# 16 Baender mit Streifen aussen: Echo der Kurven oben und unten
x=X(-pi,pi,1200);g=[]
for k in range(5):
    y=-(230+0*k)*np.cos(x)-k*78; q=band(x*145,y,46-k*0); g.append(q)
up=U(g);dn=AF.scale(up,1,-1,origin=(0,0)); xx=X(-pi,pi)
hi=box(-999,-999,999,0); g=U([up.intersection(hi),dn.intersection(box(-999,0,999,999)),ell(0,0,110)]);out(16,g.intersection(ell(0,0,460)))
