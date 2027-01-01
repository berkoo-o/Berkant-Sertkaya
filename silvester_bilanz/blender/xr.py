"""Röntgenbild einer Kinderhand mit Böller, gerechnet über die durchstrahlte Dicke (kein Foto). Einheit mm, x nach rechts, y nach oben."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter as gf
import math
S=8.0; X0,X1,Y0,Y1=-78,78,-92,118; W,H=round((X1-X0)*S),round((Y1-Y0)*S)
X,Y=np.meshgrid(X0+(np.arange(W)+.5)/S,Y1-(np.arange(H)+.5)/S); r_=np.random.default_rng(4)
def rau(sig,seed): n=np.random.default_rng(seed).normal(size=(H//2+1,W//2+1)); n=gf(n,sig*S/2); n/=n.std(); return np.kron(n,np.ones((2,2)))[:H,:W]
SP=np.abs(rau(.35,1))*.6+rau(.8,2)*.25; VER=rau(6,3)
def achse(a,b):
    a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); t=(b-a)/L; s=(X-a[0])*t[0]+(Y-a[1])*t[1]; d=(X-a[0])*(-t[1])+(Y-a[1])*t[0]; return s,d,L
BONE=np.zeros((H,W)); WEICH=np.zeros((H,W)); GAP=[]
def knochen(a,b,r0,rm,r1,epi=None,bog=0.,spitze=False,dicht=1.):
    """Röhrenknochen: breite Enden, schlanker Schaft, harte Rinde; epi = 0/1: Wachstumsfuge an diesem Ende"""
    global BONE
    s,d,L=achse(a,b); d=d-bog*np.sin(np.pi*np.clip(s/L,0,1)); u=np.clip(s/L,0,1); w0=np.exp(-(u/.20)**1.7); w1=np.exp(-((1-u)/(.17 if not spitze else .12))**1.7); R=rm+(r0-rm)*w0+(r1-rm)*w1
    # gerundete Enden
    e0=min(r0*.55,L*.12); e1=min(r1*(.75 if not spitze else .9),L*.12); k=np.where(s<e0,1-((e0-s)/e0)**2,np.where(s>L-e1,1-((s-L+e1)/e1)**2,1.)); R=R*np.sqrt(np.clip(k,0,1)); R=R*(1+.02*VER*.5)
    t=2*np.sqrt(np.clip(R*R-d*d,0,None)); mark=np.clip(np.sin(np.pi*np.clip(u,0,1))*1.25-.18,0,1); Ri=R*(.30+.42*mark); ti=2*np.sqrt(np.clip(Ri*Ri-d*d,0,None)); T=t-ti*(.50+.25*mark); T=T*(1+.16*SP*(1-mark)*.9)
    T=T+.9*((t>0)&(t<1.)).astype(float)*0
    if epi is not None:
        g=s-(3.4 if epi==0 else L-3.6)-.35*np.sin(d*1.1); T=T*(1-.72*np.exp(-(g/.42)**2))
    BONE=np.maximum(BONE,T*dicht)+.22*np.minimum(BONE,T*dicht)
def klumpen(c,rx,ry,w=0.,e=2.4,dicht=1.):
    global BONE
    c_,s_=math.cos(math.radians(w)),math.sin(math.radians(w)); dx,dy=X-c[0],Y-c[1]; u=(dx*c_+dy*s_)/rx; v=(-dx*s_+dy*c_)/ry; q=(np.abs(u)**e+np.abs(v)**e)**(1/e)+.03*VER; t=2*min(rx,ry)*np.sqrt(np.clip(1-q*q,0,None)); rand=np.exp(-((q-.93)/.055)**2)*(q<1); T=(t*.62*(1+.16*SP)+rand*2.6)*dicht; BONE=np.maximum(BONE,T)+.30*np.minimum(BONE,T)
def fleisch(a,b,ra,rb): 
    global WEICH
    s,d,L=achse(a,b); u=np.clip(s/L,0,1); D=np.hypot(d,s-u*L); R=ra+(rb-ra)*u; t=2*np.sqrt(np.clip(R*R-D*D,0,None)); WEICH=np.maximum(WEICH,t)
pt=lambda p,w,l:(p[0]+l*math.sin(math.radians(w)),p[1]+l*math.cos(math.radians(w)))
# Finger: Grundgelenk, Winkel, Längen (Grund-, Mittel-, Endglied)
F=[((-27,22),-15,(29,16.5,13.5),4.3),((-9.5,27),-4.5,(33,20.5,14.5),4.7),((8.5,24.5),4.5,(31,19.5,14.5),4.5),((24.5,16.5),15,(25,13.5,12.5),3.9)]
BAS=[(-15.5,-25),(-5.5,-27),(4.,-28),(12.5,-28)]
for (m,w,Ls,r),b in zip(F,BAS):
    knochen(b,m,r*1.12,r*.62,r*1.22,epi=1); fleisch(b,m,11.,10.2); p=m; w_=w
    for i,l in enumerate(Ls):
        a=pt(p,w_,1.3); w2=w_+(.0 if i==0 else (1.5 if w<0 else -1.5)*i*.5); q=pt(a,w2,l); R=r*(1.08,.94,.80)[i]
        if i<2: knochen(a,q,R*1.05,R*.62,R*.86,epi=0)
        else: knochen(a,q,R*1.05,R*.48,R*.72,epi=0,spitze=True)
        fleisch(p,q,(r*1.72,r*1.56,r*1.44)[i],(r*1.56,r*1.44,r*1.36)[i]); p=q; w_=w2
# Daumen
p=(-24,-27); q=pt(p,-44,30); knochen(p,q,5.2,3.1,5.3,epi=0); fleisch((-14,-22),q,15,9.6); a=pt(q,-38,1.3); q2=pt(a,-36,21); knochen(a,q2,4.9,2.9,4.1,epi=0); fleisch(q,q2,8.6,7.6); a=pt(q2,-34,1.2); q3=pt(a,-33,15.5); knochen(a,q3,4.5,2.3,3.5,epi=0,spitze=True); fleisch(q2,q3,7.6,6.6)
# Handwurzel, Elle, Speiche
for c,rx,ry,w,e in [((-20.5,-34),5.2,4.6,-30,2.6),((-12.5,-34.2),4.2,4.4,0,2.8),((-3.4,-38.),5.6,8.2,5,2.5),((7.8,-37),5.6,6.6,-12,2.7),((-12.6,-46.5),5.0,8.0,52,2.4),((-1.,-51.5),6.4,5.0,8,2.3),((11.3,-48.),5.0,4.4,-28,2.6),((13.6,-44.2),3.0,3.2,0,2.3)]: klumpen(c,rx,ry,w,e)
knochen((-9.5,-98),(-8.,-57.5),6.5,6.2,12.,epi=1); knochen((13.,-98),(12.,-58.5),4.4,4.2,7.,epi=1)
fleisch((-2,-20),(1,-52),25,20); fleisch((1,-50),(2,-100),20.5,22.); fleisch((-10,8),(14,4),20,19); fleisch((18,-6),(10,-40),15,15)
WEICH=gf(WEICH,1.1*S/2)
# Schwimmhäute weicher Übergang
WEICH=np.maximum(WEICH,.98*gf(WEICH,2.2*S/2))
# Böller quer in der Hand: Pappröhre, Pulverkern, Tonpfropfen, Lunte
a,b=(-50,-22),(53,21); s,d,L=achse(a,b); R=14.5; innen=(s>0)&(s<L); t=2*np.sqrt(np.clip(R*R-d*d,0,None))*innen; Ri=9.6; ti=2*np.sqrt(np.clip(Ri*Ri-d*d,0,None))*innen; pap=t-ti
lag=1+.10*np.sin(np.abs(d)*6.); ton=ti*(((s<11)|(s>L-11))); pul=ti*((s>=11)&(s<=L-15))*(1+.10*rau(.5,8)+.06*rau(2,9)); lufts=0
LU=np.zeros((H,W)); P0=np.array(b,float)-np.array([math.cos(math.atan2(43,103)),math.sin(math.atan2(43,103))])*16; wl=math.atan2(43,103); P=[]
for k in range(70): P.append(P0.copy()); wl+=.0105 if k>10 else 0; P0=P0+np.array([math.cos(wl),math.sin(wl)])*.62
for p in P: D=np.hypot(X-p[0],Y-p[1]); LU=np.maximum(LU,2*np.sqrt(np.clip(1.5**2-D*D,0,None)))
mu=.0140*WEICH+.098*BONE+.0135*pap*lag+.060*ton+.034*pul+.15*LU
mu=gf(mu,.10*S); hell=1-np.exp(-mu*1.0); I=.022+.965*hell**1.12
# Streustrahlung, Rauschen, Einblendung (Blendenrand)
I=I*.94+.06*gf(I,5*S); I+=.010*np.random.default_rng(6).normal(size=I.shape)*(1.2-I)+.006*rau(.25,7)
bx=np.minimum(X-X0-4.5,X1-4.5-X); by=np.minimum(Y-Y0-4.5,Y1-4.5-Y); k=1/(1+np.exp(-np.minimum(bx,by)*3.2)); I=I*k+.004*(1-k); I=np.clip(I,0,1)
im=Image.fromarray((I*65535/256).astype(np.uint8)); d_=ImageDraw.Draw(im); f=lambda n,f_='font_IT800.ttf':ImageFont.truetype(f_,n)
px=lambda x,y:(round((x-X0)*S),round((Y1-y)*S)); d_.text(px(61,104),'R',font=f(86),fill=250,anchor='mm')
for i in range(11): y=-76+i*10; x=68; d_.line([px(x,y),px(x-(4 if i%5==0 else 2.2),y)],fill=205,width=4)
d_.line([px(68,-76),px(68,24)],fill=205,width=4); d_.text(px(61,-82),'10 cm',font=f(26,'font_IT600.ttf'),fill=205,anchor='mm')
im.save('xr.png'); print(im.size)
