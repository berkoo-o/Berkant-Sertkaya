import math
from math import sin,cos,pi,radians as R
from shapely.geometry import Polygon
from shapely.affinity import rotate,translate
rot,bl,ha,he='#E01E2B','#12304A','#E9CB94','#F6EFE0'
def svg(n,bg,s): open(f'{n}.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512"><rect width="512" height="512" fill="{bg}"/>{s}</svg>')
def pfad(g):
    p=list(g.simplify(.04).exterior.coords)[:-1]; return 'M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in p)+'Z'
def litze(a,p,k,bauch,steig=1.5,m=120):
    c=steig*p/pi; T=[-pi/2+pi*i/m for i in range(m+1)]; y0=(k-.5)*p; y1=(k+.5)*p; h=c*pi/2
    o=[(a*sin(t),y0-c*t) for t in T]+[(a+bauch*sin(pi*i/60),y0-h+p*i/60) for i in range(1,60)]+[(a*sin(t),y1-c*t) for t in T[::-1]]+[(-a-bauch*sin(pi*i/60),y1+h-p*i/60) for i in range(1,60)]
    return o
def fertig(poly,fuge,rund): g=Polygon(poly).buffer(-fuge/2-rund,quad_segs=24).buffer(rund,quad_segs=24); return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
def tau(n,bg,f,a,p,dreh,bauch,fuge,rund,ks,steig=1.5):
    s=''
    for k in ks: g=translate(rotate(fertig(litze(a,p,k,bauch,steig),fuge,rund),dreh,origin=(0,0)),256,256); s+=f'<path d="{pfad(g)}" fill="{rot if k==0 else f}"/>'
    svg(n,bg,s)
def ring(n,bg,f,R0,a,k,bauch,fuge,rund,rote,dreh=0,steig=1.5):
    p=2*pi*R0/k; s=''
    for i in range(k):
        q=[]
        for x,y in litze(a,p,i,bauch,steig): w=y/R0+R(dreh); r=R0+x; q.append((256+r*sin(w),256-r*cos(w)))
        s+=f'<path d="{pfad(fertig(q,fuge,rund))}" fill="{rot if i in rote else f}"/>'
    svg(n,bg,s)
def fertig(poly,fuge,rund,zu=110):
    # Fuge abziehen, Kerben mit grossem Radius schliessen, Spitzen runden
    g=Polygon(poly).buffer(-fuge/2,quad_segs=32).buffer(zu,quad_segs=64).buffer(-zu-rund,quad_segs=64).buffer(rund,quad_segs=32)
    return max(g.geoms,key=lambda q:q.area) if g.geom_type!='Polygon' else g
def glatt(g,sig=7.5,ds=1.0):
    L=g.exterior.length; N=int(L/ds); P_=[g.exterior.interpolate(i*L/N) for i in range(N)]; X=[p.x for p in P_]; Y=[p.y for p in P_]
    w=int(3*sig/ds); K=[math.exp(-.5*(j*ds/sig)**2) for j in range(-w,w+1)]; S=sum(K); K=[k/S for k in K]
    return Polygon([(sum(k*X[(i+j-w)%N] for j,k in enumerate(K)),sum(k*Y[(i+j-w)%N] for j,k in enumerate(K))) for i in range(N)])
_f=fertig
def fertig(poly,fuge,rund,zu=110): return glatt(_f(poly,fuge,rund,zu))
al=range(-5,6)
tau('A1_tau',bl,ha,126,122,40,14,14,6,al); tau('A2_tau_hell',he,bl,126,122,40,14,14,6,al)
ring('C1_ring8',bl,ha,140,68,8,9,12,5,(0,)); ring('C2_ring7',bl,ha,137,70,7,10,13,6,(0,),0,1.4); ring('C3_ring8_hell',he,bl,140,68,8,9,12,5,(0,))
