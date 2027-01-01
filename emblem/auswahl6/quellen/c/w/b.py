from lib import *
# Kugelhaus im Schnitt mit roter Wendeltreppe
R=1.6; T=.09; ZC=1.72
def schale(b,r0,r1,lat,lon,mask):
    """Kugelschale aus Zellen; lat/lon Grenzwerte in rad, mask[i][j] = gefuellt. Fenster = offene Zellen"""
    ni,nj=len(lat)-1,len(lon)-1; idx={}; vs=[]; fs=[]
    def P(i,j,k):
        key=(i,j,k)
        if key not in idx:
            r=(r0,r1)[k]; a,o=lat[i],lon[j]; idx[key]=len(vs); vs.append((r*math.cos(a)*math.cos(o),r*math.cos(a)*math.sin(o),r*math.sin(a)))
        return idx[key]
    at=lambda i,j: 0<=i<ni and 0<=j<nj and mask[i][j]
    for i in range(ni):
        for j in range(nj):
            if not mask[i][j]: continue
            fs.append((P(i,j,1),P(i,j+1,1),P(i+1,j+1,1),P(i+1,j,1))); fs.append((P(i,j,0),P(i+1,j,0),P(i+1,j+1,0),P(i,j+1,0)))
            if not at(i-1,j): fs.append((P(i,j,0),P(i,j+1,0),P(i,j+1,1),P(i,j,1)))
            if not at(i+1,j): fs.append((P(i+1,j,1),P(i+1,j+1,1),P(i+1,j+1,0),P(i+1,j,0)))
            if not at(i,j-1): fs.append((P(i,j,1),P(i+1,j,1),P(i+1,j,0),P(i,j,0)))
            if not at(i,j+1): fs.append((P(i,j+1,0),P(i+1,j+1,0),P(i+1,j+1,1),P(i,j+1,1)))
    b.poly(vs,fs,Matrix.Translation((0,0,ZC)))
def bau(px,spp,out=None):
    s=start(px,spp); W,Rm=weiss(),rot(); cove()
    op=math.radians(118); mid=math.radians(-62)          # Oeffnung und ihre Richtung
    a0=mid+op/2; a1=mid-op/2+2*math.pi
    fl=[-1.02,-.38,.26,.9]                               # Bodenhoehen relativ zur Mitte
    wb=B(); sh=B(); rb=B()
    # Schale mit Fensterbaendern je Geschoss
    lat=[]; typ=[]
    def lz(z): return math.asin(max(-1,min(1,z/R)))
    marks=[-math.radians(80)]+[0]*0
    seq=[(-math.radians(74),0)]
    for q in np.linspace(-74,math.degrees(lz(-1.02))+0,5)[1:]: seq.append((math.radians(q),0))
    for f in fl[:4]:
        lo,hi=f+.17,f+.47
        seq.append((lz(lo),0))
        for u in (1/3,2/3,1): seq.append((lz(lo+(hi-lo)*u),1))
        if f<.9: seq.append((lz(f+.64),0))
    for q in np.linspace(math.degrees(seq[-1][0]),89.5,5)[1:]: seq.append((math.radians(q),0))
    lat=[q[0] for q in seq]; row=[q[1] for q in seq[1:]]
    n=16; lon=[]; col=[]; st=(a1-a0)/n
    lon=[a0]
    for i in range(n):
        for u,c in ((.14,0),(.38,1),(.62,1),(.86,1),(1,0)): lon.append(a0+(i+u)*st); col.append(c)
    mask=[[not(row[i] and col[j]) for j in range(len(col))] for i in range(len(row))]
    schale(sh,R-T,R,lat,lon,mask)
    # Boeden: Kreisringsektoren
    ri=.44
    def sektor(b,r0,r1,z0,z1,b0,b1,n=48,r1b=None):
        r1b=r1b or r1
        p=[(r1*math.cos(b0+(b1-b0)*i/n),r1*math.sin(b0+(b1-b0)*i/n)) for i in range(n+1)]+[(r0*math.cos(b1+(b0-b1)*i/n),r0*math.sin(b1+(b0-b1)*i/n)) for i in range(n+1)]
        N=len(p); vs=[(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p]; m=n+1; fs=[]
        for i in range(n):
            o0,o1,q0,q1=i,i+1,2*m-1-i,2*m-2-i
            fs+=[(o0,q0,q1,o1),(o0+N,o1+N,q1+N,q0+N),(o0,o1,o1+N,o0+N),(q1,q0,q0+N,q1+N)]
        fs+=[(0,N,2*m-1+N,2*m-1),(m-1,m,m+N,m-1+N)]
        b.poly(vs,fs,Matrix.Translation((0,0,ZC)))
    for f in fl:
        rr=math.sqrt((R-T)**2-max(abs(f),abs(f-.07))**2)-.004
        sektor(wb,ri,rr,f-.07,f,a0,a1)
    # Trennwaende
    for k,f in enumerate(fl[:3]):
        for u in ((.2,.42,.7),(.12,.36,.6,.85),(.25,.5,.78))[k]:
            a=a0+u*(a1-a0); z1=fl[k+1]-.07; rr=math.sqrt((R-T)**2-max(abs(f),abs(z1))**2)-.004
            wb.box(ri+.18,rr,-.02,.02,ZC+f,ZC+z1,Matrix.Rotation(a,4,'Z'))
    # Treppe
    zb,zt=.0,ZC+1.05; N=44; turn=3.05*2*math.pi
    rb.cyl(0,0,.055,0.1,zt+.25)
    for i in range(N):
        a=mid+turn*i/N; z=.16+(zt-.16)*i/N; da=turn/N*1.12
        m=6; pts=[(.05*math.cos(a),.05*math.sin(a))]+[(.36*math.cos(a+da*q/m),.36*math.sin(a+da*q/m)) for q in range(m+1)]
        rb.prism(pts,z,z+.055)
    sh.ob('s',W,.006,2,50); wb.ob('w',W,.006); rb.ob('r',Rm,.006)
    # Sockel
    p=B(); p.cyl(0,0,1.0,0,.1,96); p.ob('p',W,.02)
    c=camera(85); look(c,(4.6,-9.2,5.6),(0,0,1.62))
    world(strength=.5,color='#FFFDF8')
    area('k',(-5,-7,7.5),(0,0,1.6),2.6,620,(1,.96,.9)); area('f',(8,-3,5),(0,0,1),5,110,(.9,.95,1))
    if out: print(render(out))
if __name__=='__main__': bau(400,20,sys.argv[1])
