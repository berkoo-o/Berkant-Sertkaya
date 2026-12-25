from lib import *
import os; os.makedirs('sk',exist_ok=True)
def save(g,n): svg(fit(g),f'sk/{n}.svg')
def lens(th,a,b):
    "Polarradius einer Linse aus zwei Kreisboegen"
    R=(a*a+b*b)/(2*b); d=R-b; s=np.abs(np.sin(th)); return -d*s+np.sqrt(d*d*s*s+R*R-d*d)
def spir(Rf,u0,u1,duty,n=1400):
    u=np.linspace(u0,u1,n); th=2*pi*u; d=duty(u,th) if callable(duty) else duty
    i=Rf(u-d/2,th); o=Rf(u+d/2,th)
    f=lambda r:np.c_[500+r*np.cos(th),500+r*np.sin(th)]
    A,B=f(o),f(i); return unary_union([Polygon([A[k],A[k+1],B[k+1],B[k]]).buffer(.05) for k in range(n-1)])
# 1 Kreis->Mandel-Spirale gleichmaessig
def R1(u,th,N=5,c=3,p=62,a=460,b=275):
    u=np.maximum(u,0); w=np.clip((u-c+1)/(N-c+1),0,1.2); w=w**1.2; return (1-w)*u*p+w*lens(th,a,b)
g=spir(lambda u,t:R1(u,t),.15,5,.55); save(g,'01')
# 2 wenige Windungen, sehr fett
g=spir(lambda u,t:R1(u,t,3,2,95,460,270),.1,3,.62); save(g,'02')
# 3 Mellan: Spirale, Staerke zeichnet Auge
def dark(x,y):
    X=(x-500)/430;Y=(y-500)/430; r=np.hypot(x-500,y-490)
    up=-.50*(1-np.abs(X/.93)**2.0); lo=.42*(1-np.abs(X/.93)**2.0)
    inside=(Y>up)&(Y<lo)&(np.abs(X)<.93)
    d=np.where(inside,.0,.55)
    d=np.where(np.abs(Y-up)<.07,1,d); d=np.where(np.abs(Y-lo)<.045,.95,d)
    ir=inside|(np.abs(Y-up)<.07)
    d=np.where(ir&(r<175),.62,d); d=np.where(ir&(r<185)&(r>150),1,d); d=np.where(r<80,1,d); 
    return d
pt=52; u=np.linspace(.12,8.4,5200); th=2*pi*u; r=u*pt; x=500+r*np.cos(th);y=500+r*np.sin(th); D=dark(x,y); k=np.hanning(61);k/=k.sum(); D=np.convolve(np.pad(D,30,'edge'),k,'valid')
save(vst(np.c_[x,y],15+D*22),'03')
# 4 Serpentine waagerecht, Staerke zeichnet
P=[];rows=13;h=64
for i in range(rows):
    Y=110+i*h; X=np.linspace(130,870,160); X=X if i%2==0 else X[::-1]; P.append(np.c_[X,np.full(160,Y)])
    if i<rows-1: s=1 if i%2==0 else -1; P.append(arc(870 if s>0 else 130,Y+h/2,h/2,-90,90*1 if s>0 else -270,20)[1:-1])
P=np.vstack(P); D=dark(P[:,0],P[:,1]); D=np.convolve(np.pad(D,8,'edge'),np.hanning(19)[1:-1]/np.hanning(19).sum(),'valid')
save(vst(P,17+D*28),'04')
# 5 senkrechte Serpentine in Mandelform, Iris als Loch mit Pupille
P=[];n=13;xs=np.linspace(80,920,n)
for i,xx in enumerate(xs):
    e=300*(1-((xx-500)/500)**2)
    P+= [(xx,500-e),(xx,500+e)] if i%2==0 else [(xx,500+e),(xx,500-e)]
g=st(P,36); c=Point(500,500); g=unary_union([g.difference(c.buffer(175)),c.buffer(150).difference(c.buffer(112)),c.buffer(60)]); save(g,'05')
# 6 fetter Strich: Unterlid->Oberlid->Iris, Ende weiter
w=78
A=cr([(60,520),(200,380),(400,290),(560,280),(760,370),(930,520),(800,640),(600,715),(400,700),(210,610),(60,520)],30)
top=np.vstack([bez((30,560),(200,250),(720,140),(960,520)),bez((960,520),(800,760),(420,820),(180,600))[1:]])
ir=cr([(180,600),(110,500),(210,370),(420,330),(600,400),(630,540),(520,640),(400,590),(400,460),(520,400)],30)
save(st(np.vstack([top,ir]),w),'06')
# 7 dreifaches Band: Lid-Schleife + Iris
def multi(P,k=3,w=30,g=24):
    L=LineString(P); return unary_union([L.offset_curve((i-(k-1)/2)*(w+g)).buffer(w/2,cap_style='round') for i in range(k)])
P=np.vstack([bez((60,640),(300,120),(700,120),(900,470)),bez((900,470),(960,580),(860,640),(780,640))[1:],bez((780,640),(560,760),(330,740),(330,520))[1:],arc(500,500,150,180,500,100)[1:]])
save(multi(P),'07')
# 8 Faltband
def poly(*p): return Polygon(p)
w=120
top=Polygon(np.vstack([arc(500,820,560,214,326),arc(500,820,440,320,220)])); bot=Polygon(np.vstack([arc(500,180,560,34,146),arc(500,180,440,140,40)]))
g=over(top,bot,22); g=unary_union([g,Point(500,500).buffer(120).difference(Point(500,500).buffer(50))]); save(g,'08')
# 9 Spule: Mandel + Spirale als Iris, Faden faellt senkrecht
u=np.linspace(.25,3,300);r=u*62; sp=np.c_[500+r*np.cos(2*pi*u),420+r*np.sin(2*pi*u)]
sp=np.vstack([sp,[(686,560),(686,980)]])
th=np.linspace(0,2*pi,400); L=lens(th,470,280); al=Polygon(np.c_[500+L*np.cos(th),420+L*np.sin(th)]); ring=al.buffer(0).difference(al.buffer(-40))
save(over(st(sp,38),ring,20),'09')
# 10 Mandel aus 2 Strichen mit Oesen an den Ecken
P=np.vstack([bez((500,770),(300,770),(200,640),(120,560)),bez((120,560),(20,460),(60,380),(130,400))[1:],bez((130,400),(200,420),(180,520),(120,600))[1:]])
P=cr([(500,640),(300,600),(150,500),(60,420),(60,340),(130,320),(180,390),(150,500),(120,600)],30)
Q=cr([(120,690),(130,520),(300,310),(500,250),(700,310),(860,470),(930,600),(900,680),(820,660),(830,560),(860,470),(930,330)],30)
save(st(Q,64),'10')
# 11 Spirale Mandel mit Wechselstaerke (Schwelllinie oben fett)
g=spir(lambda u,t:R1(u,t,4,2.2,80,460,285),.12,4,lambda u,t:.5-.2*np.sin(t)); save(g,'11')
# 12 Zeilen, die um die Pupille ausweichen, Serpentine
P=[];n=8
for i in range(n):
    v=(i-(n-1)/2); X=np.linspace(-430,430,200); s=np.sign(v); base=v*92
    push=np.exp(-(X/190)**2)*(s*150)*np.exp(-(abs(v)-.5)/1.6)
    row=np.c_[500+X,500+base+push]; P.append(row if i%2==0 else row[::-1])
    if i<n-1: P.append(arc(930 if i%2==0 else 70,500+base+46,46,-90,90 if i%2==0 else -270,20)[1:-1])
g=unary_union([st(np.vstack(P),46),Point(500,500).buffer(88)]); save(g,'12')
# 13 Mandelspirale mit eckigem Zug (Rauten)
def dia(u,t): return u*100/(np.abs(np.cos(t))*.55+np.abs(np.sin(t))*1.0)
save(spir(lambda u,t:np.where(u>0,dia(np.maximum(u,0),t),0),.3,3.5,.55),'13')
# 14 ein Strich: Iris-Ring, der als Oberlid weiterlaeuft, Unterlid unterfuehrt
P=np.vstack([bez((40,560),(200,270),(420,200),(560,200)),bez((560,200),(800,200),(800,640),(540,640))[1:],bez((540,640),(300,640),(300,330),(520,300))[1:],bez((520,300),(720,290),(860,400),(960,560))[1:],bez((960,560),(760,850),(300,850),(60,700))[1:]])
save(st(P,70),'14')
# 15 Strahlen/Schleifen-Rosette in Mandel, Pupille bleibt frei
t=np.linspace(0,2*pi*5,2400); r=.68+.32*np.cos(t*9/5); L=lens(t,470,300); save(st(np.c_[500+r*L*np.cos(t),500+r*L*np.sin(t)],22),'15')
