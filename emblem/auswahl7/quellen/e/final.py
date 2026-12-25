from lib import *
from sk5 import stufen, linse2
import shapely, sys
def lin(a,b,n,pw=1): return [a+(b-a)*(i/(n-1))**pw for i in range(n)]
def ecken(g,r): return U([rund(p,r) for p in polys(g)])
def E(n=9,r0=272,r1=529,ri=162,pup=122,lid_h=250,g=34,grow=1.10,px=-33,g0=20,g1=31,pw=1.25,W=1000,r=5):
    st=stufen(n,180,180,ri,lin(r0,r1,n,pw),g0,g1,grow,1,1.9,1.5)
    obb=lambda y: box(-3000,y,3000,3000)
    st=[s.intersection(obb(1)) for s in st]
    # erste und letzte Stufe buendig unter der Lidfuge; Pupille gleiche Kante
    f=U([s.union(Polygon()) for s in st]); y0=g1/2
    s0=st[0]; st[0]=s0.intersection(obb(y0)) if s0.bounds[3]-y0>24 else s0
    f=U([s.intersection(obb(y0)) if i else s0 for i,s in enumerate(st)]+[disc(pup).intersection(obb(y0))]).intersection(obb(g0/2))
    top=g0/2
    f=U([f.intersection(obb(y0))]); f=A.translate(f,px,-y0)
    R=(W*W/4+lid_h**2)/(2*lid_h)
    lid=disc_big(R,(0,R-lid_h-g)).intersection(box(-W,-lid_h-g-9,W,-g))
    return U([ecken(lid,r+3),ecken(f,r)])
def D(n=9,start=60,sweep=300,ri=128,r0=203,r1=306,g0=20,g1=29,grow=1.115,h=342,q=.42,r=5):
    f=U(stufen(n,start,sweep,ri,lin(r0,r1,n),g0,g1,grow,-1,1.2,0)); f=ecken(f,r-1)
    m=U([A.scale(linse2(1000,h,q=q),1,s,origin=(0,0)) for s in(1,-1)])
    return rund(m,9).difference(f)
def pruef(name,g):
    b=g.bounds; d1=g.difference(g.buffer(-7.9).buffer(8.6)); d2=g.buffer(7.9).buffer(-8.4).difference(g); duenn=max([p.area for p in polys(d1)]+[0]); l=max([p.area for p in polys(d2)]+[0])
    teile=polys(g); print(name,[round(x) for x in b],'Teile',len(teile),'kleinstes',round(min(p.area for p in teile)),'duenn<16',round(duenn),'Luecke<16',round(l),'Flaeche%',round(100*g.area/1e6,1))
def optisch(g,size=900,k=.35):
    g=fit(g,size); c=g.centroid; dy=(500-c.y)*k; dx=0; return A.translate(g,dx,dy)
def profil(g,f,bg,col,cy=520,R=430,dreh=0):
    mc=shapely.minimum_bounding_circle(g); c=mc.centroid; rr=math.sqrt(mc.area/math.pi); s=R/rr
    h=A.translate(A.scale(g,s,s,origin=(c.x,c.y)),540-c.x,cy-c.y)
    a=h.bounds; h=A.translate(h,0,(cy-(a[1]+a[3])/2)*.7)
    d=max(math.hypot(x-540,y-520) for p in polys(h) for x,y in p.exterior.coords); 
    if d>430: h=A.scale(h,430/d,430/d,origin=(540,520))
    svg(h,f,col,1080,f'<rect width="1080" height="1080" fill="{bg}"/>')
if __name__=='__main__':
    g1=optisch(E()); g2=optisch(D(),900)
    for k,g in((1,g1),(2,g2)): pruef(k,g); svg(g,f'{k}.svg')
    V=[('#E01E2B','#F6EFE2'),('#F6EFE2','#E01E2B'),('#FFB0D0','#E01E2B'),('#14110F','#FF4A2B'),('#4A1BFF','#F6EFE2'),('#E01E2B','#FFB0D0')]
    import os; os.makedirs('pf',exist_ok=True)
    for i,(b,c) in enumerate(V):
        profil(g1,f'pf/1_{i}.svg',b,c); profil(g2,f'pf/2_{i}.svg',b,c)
    profil(g1,'1_profil.svg','#E01E2B','#F6EFE2'); profil(g2,'2_profil.svg','#FFB0D0','#E01E2B')
    s=[]
    for k,g in((1,g1),(2,g2)):
        for n,h in (('45',A.rotate(g,45,origin=(500,500))),('90',A.rotate(g,90,origin=(500,500))),('m',A.scale(g,-1,1,origin=(500,500))),('180',A.rotate(g,180,origin=(500,500)))): svg(h,f'pf/z{k}_{n}.svg')
