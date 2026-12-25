from lib import *
from b import schale
import random
# Kugelhaus im Schnitt mit roter Wendeltreppe
R=1.62; T=.10; ZC=1.70
def bau(px,spp,out=None):
    s=start(px,spp); s.cycles.adaptive_threshold=.02; W,Rm=weiss(),rot(); cove('#E4D7C8')
    W2=mat('innen','#EFECE6',.6)
    op=math.radians(124); mid=math.radians(-63); a0=mid+op/2; a1=mid-op/2+2*math.pi
    fl=[-.98,-.34,.30,.94]
    wb,sh,rb,kl=B(),B(),B(),B()
    lz=lambda z: math.asin(max(-1,min(1,z/R)))
    # Zeilen: (Oberkante, Art) Art 0 voll, 1 Fenster; ab Boden 0 ist der Keil offen
    seq=[(math.radians(-80),0,0)]
    for q in np.linspace(-80,math.degrees(lz(-.98)),8)[1:]: seq.append((math.radians(q),0,0))
    for k,f in enumerate(fl):
        lo,hi=f+.17,f+.46
        seq.append((lz(lo),0,1))
        for u in (.25,.5,.75,1): seq.append((lz(lo+(hi-lo)*u),1 if k<3 else 0,1))
        if k<3: seq.append((lz(f+.64),0,1))
    for q in np.linspace(math.degrees(seq[-1][0]),83,5)[1:]: seq.append((math.radians(q),0,1))
    for q in (85.5,88): seq.append((math.radians(q),0,0))
    lat=[q[0] for q in seq]; row=[q[1:] for q in seq[1:]]
    n=15; st=(a1-a0)/n; lon=[a0]; col=[]
    for i in range(n):
        for u,c in ((.11,0),(.305,1),(.5,1),(.695,1),(.89,1),(1,0)):
            lon.append(a0+(i+u)*st); col.append(c)
        # letzter Streifen als Pfosten
    for q in range(1,31): lon.append(a1+(op)*q/30 if q<30 else a0+2*math.pi); col.append(2)
    lon=lon[:-1]; # geschlossen: letzte Kante = erste
    ni,nj=len(row),len(col)
    # Ringschluss: eigener Aufbau ueber modulo
    vs=[];fs=[];idx={}
    def P(i,j,k):
        j%=nj
        if (i,j,k) not in idx:
            r=(R-T,R)[k]; a,o=lat[i],lon[j]; idx[i,j,k]=len(vs); vs.append((r*math.cos(a)*math.cos(o),r*math.cos(a)*math.sin(o),r*math.sin(a)))
        return idx[i,j,k]
    def voll(i,j):
        j%=nj
        if not 0<=i<ni: return False
        ty,off=row[i]
        if col[j]==2: return not off
        if col[j]==1 and ty==1: return False
        return True
    for i in range(ni):
        for j in range(nj):
            if not voll(i,j): continue
            fs.append((P(i,j,1),P(i,j+1,1),P(i+1,j+1,1),P(i+1,j,1))); fs.append((P(i,j,0),P(i+1,j,0),P(i+1,j+1,0),P(i,j+1,0)))
            if not voll(i-1,j) and i>0: fs.append((P(i,j,0),P(i,j+1,0),P(i,j+1,1),P(i,j,1)))
            if not voll(i+1,j) and i<ni-1: fs.append((P(i+1,j,1),P(i+1,j+1,1),P(i+1,j+1,0),P(i+1,j,0)))
            if not voll(i,j-1): fs.append((P(i,j,1),P(i+1,j,1),P(i+1,j,0),P(i,j,0)))
            if not voll(i,j+1): fs.append((P(i,j+1,0),P(i+1,j+1,0),P(i+1,j+1,1),P(i,j+1,1)))
    for i_ in (0,): fs+=[tuple(P(0,j,1) for j in range(nj))[::-1],tuple(P(0,j,0) for j in range(nj))]
    fs+=[tuple(P(ni,j,1) for j in range(nj)),tuple(P(ni,j,0) for j in range(nj))[::-1]]
    sh.poly(vs,fs,Matrix.Translation((0,0,ZC)))
    def sektor(b,r0,r1,z0,z1,b0,b1,n=64):
        p=[(r1*math.cos(b0+(b1-b0)*i/n),r1*math.sin(b0+(b1-b0)*i/n)) for i in range(n+1)]+[(r0*math.cos(b1+(b0-b1)*i/n),r0*math.sin(b1+(b0-b1)*i/n)) for i in range(n+1)]
        N=len(p); vs=[(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p]; m=n+1; fs=[]
        for i in range(n):
            o0,o1,q0,q1=i,i+1,2*m-1-i,2*m-2-i
            fs+=[(o0,q0,q1,o1),(o0+N,o1+N,q1+N,q0+N),(o0,o1,o1+N,o0+N),(q1,q0,q0+N,q1+N)]
        fs+=[(0,N,2*m-1+N,2*m-1),(m-1,m,m+N,m-1+N)]; b.poly(vs,fs,Matrix.Translation((0,0,ZC)))
    ri=.52; rin=lambda *z: math.sqrt((R-T)**2-max(q*q for q in z))-.004
    # Erdgeschoss als volle Scheibe, die oberen Boeden enden am Schnitt
    wb.cyl(0,0,rin(fl[0],fl[0]-.07),ZC+fl[0]-.07,ZC+fl[0],128)
    for f in fl[1:]: sektor(wb,ri,rin(f,f-.07),f-.07,f,a0+.0,a1-.0)
    # Bruestung an der Treppenoeffnung
    for f in fl[1:]:
        for i in range(0,25):
            a=a0+.08+(a1-a0-.16)*i/24; wb.box(ri+.02,ri+.035,-.0075,.0075,ZC+f+.0005,ZC+f+.17,Matrix.Rotation(a,4,'Z'))
        sektor(wb,ri+.012,ri+.044,f+.1705,f+.19,a0+.06,a1-.06)
    # Trennwaende mit Tueroeffnung am inneren Ende
    for k,U in enumerate(((.18,.5,.82),(.2,.5,.8),(.2,.5,.8))):
        f=fl[k]
        for u in U:
            a=a0+u*(a1-a0); z1=fl[k+1]-.0705; wb.box(ri+.3,rin(f,z1)-.01,-.018,.018,ZC+f+.0005,ZC+z1,Matrix.Rotation(a,4,'Z'))
    # Einrichtung: Lage in Polarkoordinaten (Winkelanteil 0..1, Radius)
    def L(u,r,k,rz=0): 
        a=a0+u*(a1-a0); return Matrix.Translation((r*math.cos(a),r*math.sin(a),ZC+fl[k]+.0006))@Matrix.Rotation(a+rz,4,'Z')  # lokal +x = nach aussen
    def figur(M,h=.34):
        kl.prism([(.045*math.cos(q*math.pi/8),.032*math.sin(q*math.pi/8)) for q in range(16)],.0,h*.8,M); kl.ball(0,0,h*.91,.036,M)
    def regal(M,b=.34,hh=.44,n=4):
        kl.box(0,.07,-b/2,-b/2+.014,0,hh,M); kl.box(0,.07,b/2-.014,b/2,0,hh,M); kl.box(.06,.07,-b/2+.0145,b/2-.0145,0,hh,M)
        for i in range(n+1):
            z=i*(hh-.014)/n; kl.box(0,.0595,-b/2+.0145,b/2-.0145,z,z+.014,M)
            if i<n:
                y=-b/2+.03
                while y<b/2-.05:
                    q=random.uniform(.014,.026); 
                    if random.random()<.85: kl.box(.008,.05,y,y+q,z+.0145,z+.0145+random.uniform(.05,.078),M)
                    y+=q+.003
    def tisch(M,b=.3,t=.16,h=.15):
        kl.box(-t/2,t/2,-b/2,b/2,h,h+.018,M)
        for x in (-1,1):
            for y in (-1,1): kl.box(x*(t/2-.02)-.008,x*(t/2-.02)+.008,y*(b/2-.02)-.008,y*(b/2-.02)+.008,0,h-.0005,M)
    def stuhl(M):
        kl.box(-.045,.045,-.045,.045,.08,.095,M); kl.box(.033,.045,-.045,.045,.0955,.2,M); kl.box(-.012,.012,-.012,.012,0,.0795,M)
    def sofa(M): kl.box(-.08,.08,-.2,.2,0,.09,M); kl.box(.04,.08,-.2,.2,.0905,.2,M); kl.box(-.08,.0395,-.2,-.16,.0905,.14,M); kl.box(-.08,.0395,.16,.2,.0905,.14,M)
    def lampe(M): kl.cyl(0,0,.05,0,.012,20,M); kl.cyl(0,0,.007,.0125,.34,10,M); kl.prism([(.06*math.cos(q*math.pi/10),.06*math.sin(q*math.pi/10)) for q in range(20)],.3405,.42,M)
    def baum(M,h=.2,r=.12): kl.cyl(0,0,.05,0,.06,16,M); kl.cyl(0,0,.012,.0605,h,10,M); kl.ball(0,0,h+r*.8,r,M)
    random.seed(5)
    # Etage 0 (unten): kleiner Plenarsaal links, Baum und Figur rechts
    for k,u,r,f in ((0,.03,1.02,baum),(0,.97,.98,baum),(2,.03,1.16,lampe),(1,.985,1.2,lampe)): f(L(u,r,k))
    regal(L(.27,1.0,0),.46); regal(L(.73,1.0,0),.46); regal(L(.4,1.0,0),.46); regal(L(.6,1.0,0),.46)
    tisch(L(.95,.9,1),.34,.18); stuhl(L(.95,1.06,1)); figur(L(.9,1.12,1))
    sofa(L(.055,1.22,1)); tisch(L(.06,.94,1),.2,.12,.09); figur(L(.15,.95,1))
    regal(L(.3,1.34,1),.5); regal(L(.7,1.34,1),.5)
    tisch(L(.05,.92,2),.34,.17); stuhl(L(.05,1.07,2)); figur(L(.96,.85,2)); regal(L(.3,1.17,2),.46); regal(L(.7,1.17,2),.46); baum(L(.985,1.12,2),.16,.09)
    baum(L(.05,.85,3),.12,.1); baum(L(.95,.82,3),.12,.09); figur(L(.88,.78,3),.3)
    # Halbrund aus Sitzbaenken vor der Treppe, Besucher, eine Figur auf der Treppe
    for r0,o0 in ((.74,40),(.95,46)):
        sektor(kl,r0,r0+.09,fl[0]+.0006,fl[0]+.075,mid-math.radians(o0),mid+math.radians(o0),40); sektor(kl,r0+.092,r0+.112,fl[0]+.0006,fl[0]+.15,mid-math.radians(o0),mid+math.radians(o0),40)
    P0=lambda gr,r,z: Matrix.Translation((r*math.cos(mid+math.radians(gr)),r*math.sin(mid+math.radians(gr)),ZC+z))@Matrix.Rotation(mid+math.radians(gr),4,'Z')
    for gr,r,z,hh in ((-34,.78,fl[0]+.0755,.2),(-26,.78,fl[0]+.0755,.21),(20,.99,fl[0]+.0755,.2),(36,.78,fl[0]+.0755,.2),(-58,.8,fl[0]+.0006,.33),(62,.72,fl[0]+.0006,.33)): figur(P0(gr,r,z),hh)
    # Treppe: Spindel, Stufen, geschlossene Wange als Band
    zt=ZC+fl[3]; zb=ZC+fl[0]; turns=3; N=54; tot=turns*2*math.pi; ph=mid+math.radians(200); ro=.44
    rb.cyl(0,0,.05,zb+.0005,zt+.30,40); rb.ball(0,0,zt+.33,.075)
    dz=(zt-zb)/N
    for i in range(N):
        a=ph+tot*i/N; z=zb+dz*(i+1); da=tot/N*1.05; m=4
        rb.prism([(.045*math.cos(a+da/2),.045*math.sin(a+da/2))]+[(ro*math.cos(a+da*q/m),ro*math.sin(a+da*q/m)) for q in range(m+1)],z-dz*.8,z)
    for i in (33,16):
        a=ph+tot*(i+.5)/N; figur(Matrix.Translation((.27*math.cos(a),.27*math.sin(a),zb+dz*(i+1)+.0006))@Matrix.Rotation(a+math.pi/2,4,'Z'),.33)
    n=240; vs=[]; fs=[]
    for i in range(n+1):
        a=ph+tot*i/n; z=zb+(zt-zb)*i/n
        lo,hi=max(z-.045,zb+.001),z+.17
        for r,q in ((ro+.001,lo),(ro+.03,lo),(ro+.03,hi),(ro+.001,hi)): vs.append((r*math.cos(a),r*math.sin(a),q))
    for i in range(n):
        for q in range(4): A=i*4+q; C=i*4+(q+1)%4; fs.append((A,C,C+4,A+4)[::-1])
    fs+=[(0,1,2,3)[::-1],tuple(4*n+q for q in range(4))][::1]
    rb.poly(vs,fs)
    sh.ob('s',W,.006,2,40); wb.ob('w',W2,.005); rb.ob('r',Rm,.004); kl.ob('k',W,.003,1)
    p=B(); p.cyl(0,0,.62,0,.13,96); p.ob('p',W,.02)
    c=camera(105); az=mid; look(c,(10.6*math.cos(az),10.6*math.sin(az),6.6),(0,0,1.62))
    world(strength=.42,color='#FFFDF8')
    area('k',(-4.2,-7.5,8),(0,0,1.6),2.4,820,(1,.965,.91)); area('f',(8,-3,4),(0,0,1.5),5,90,(.92,.95,1)); area('r',(2,7,6),(0,0,1.5),3,150)
    if out: print(render(out))
if __name__=='__main__': bau(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
