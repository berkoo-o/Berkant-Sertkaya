from zf import *
from fn import nadel
PA=dict(w=548,h=424,p=102,tw=51,tl=49,lw=28,a=39,up=(-2,-1,0,1),lo=(-1.5,-.5,.5),cx=-47,sx=262,sl=94,sh=(110,66),iris=(0,-20,140),hl=(50,-38,35),step=36,pull=505)
q1,P1=build(**PA,shape=rr(-440,-348,560,376,140))
N,T=nadel(hl=(-24,-22,22),naht=(1170,5,46),w=76); q2=U([N,T])
f1,s1=fit(q1); f2,s2=fit(q2)

for nm,f,s in(('1',f1,s1),('2',f2,s2)):
    print(nm,'scale',round(s,3),'Formen',len(polys(f)),'Loecher',sum(len(p.interiors) for p in polys(f)),[round(v) for v in f.bounds],f.is_valid)
    for lab,d in(('Linie',f.difference(f.buffer(-9).buffer(9.6))),('Luecke',f.buffer(9).buffer(-9.6).difference(f))):
        print('  ',lab,[(round(p.area),[round(v) for v in p.centroid.coords[0]]) for p in polys(d) if p.area>25])
pp=lambda g,c:f'<path fill="{c}" fill-rule="evenodd" d="{path(g)}"/>'
def prof(fn,bg,items): open(fn,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="{bg}"/>'+''.join(pp(g,c) for g,c in items)+'</svg>')
K,O,CR,D,RD='#1F3BE6','#FF5B1A','#F6EFE2','#14110F','#E01E2B'
# Profil 1: Stoff fuellt das ganze Bild, Naht laeuft bis zum Kreisrand
cc=(20,52); s=.88; PB={**PA,'pull':470,'R':900}
W_=box(-900,-900,900,900); _,B=build(**PB,shape=W_)
tr=lambda q,c,s:A.translate(A.scale(A.translate(q,-c[0],-c[1]),s,s,origin=(0,0)),540,520)
off=W_.difference(B['stoff']).union(U([Polygon(p.exterior) for p in polys(B['pull'])]).buffer(24,quad_segs=RES))
off=ro(ri(U([p for p in polys(off) if p.area>900]),6),8)
print('Radius',max(Point(cc).distance(Point(q)) for p in polys(off) for q in p.exterior.coords)*s)
prof('neu1A.svg',K,[(tr(off,cc,s),CR),(tr(B['iris'],cc,s),D),(tr(B['pull'],cc,s),D)])
