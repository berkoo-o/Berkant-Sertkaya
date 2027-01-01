from fin import *
def opt(g): # optisch: Flaechenschwerpunkt und Kasten mitteln
    return fit(g)
g1=fit(auge(450,350,190,125,2,.2,88,ende='stumpf')).simplify(.003)
VAR={'r':dict(ring=50,ball=(0,12,98)),'o':dict(ball=(0,18,100))}
def t(v): return fit(treppe2(al(450,325),ell(250,145),8,72,132,ph=1/16,l=28,sehne=1,m=220,**VAR[v])).simplify(.003)
g2=t('r'); svg(t('o'),'2o.svg')
svg(g1,'1.svg'); svg(g2,'2.svg')
for n,g in (('1',g1),('2',g2)):
    f=g.buffer(-7.9).buffer(7.9); l=g.buffer(7.9).buffer(-7.9)
    a=[p for p in getattr(g.difference(f.buffer(.6)),'geoms',[]) if p.area>12]; b=[p for p in getattr(l.difference(g.buffer(.6)),'geoms',[]) if p.area>12]
    print(n,'Teile',len(getattr(g,'geoms',[g])),'zu duenn',[(round(p.centroid.x),round(p.centroid.y),round(p.area)) for p in a],'Luecke eng',[(round(p.centroid.x),round(p.centroid.y),round(p.area)) for p in b],[round(v) for v in g.bounds],'Schwerpunkt',round(g.centroid.x),round(g.centroid.y))
def prof(name,g,bg,col,s,dy,extra=None):
    tr=lambda q:A.translate(A.scale(q,s,s,origin=(500,500)),40,dy)
    e=''
    if extra: q,c=extra; e=f'<path fill="{c}" fill-rule="evenodd" d="{path(tr(q))}"/>'
    open(name,'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080"><rect width="1080" height="1080" fill="{bg}"/>{e}<path fill="{col}" fill-rule="evenodd" d="{path(tr(g))}"/></svg>')
prof('1_profil.svg',g1,'#E01E2B','#F6EFE2',.93,20)
ge=lambda g:U([Polygon(p.exterior) for p in getattr(g,'geoms',[g])]).buffer(-6)
prof('2_profil.svg',g2,'#FF4A1C','#1F0A3D',.86,16,(ge(g2),'#FFF4E3'))
prof('p1b.svg',g1,'#5B2BFF','#FFF4E3',.93,20)
prof('p1c.svg',g1,'#F6EFE2','#E01E2B',.93,20)
prof('p2b.svg',t('o'),'#E01E2B','#F6EFE2',.86,16)
prof('p2c.svg',g2,'#E01E2B','#F6EFE2',.86,16)
import os; os.makedirs('dr',exist_ok=True)
for n,g in (('1',g1),('2',g2)):
    for w in (0,45,90,135): svg(fit(A.rotate(g,w,origin=(500,500)),850),f'dr/{n}_{w}.svg')
    svg(fit(A.scale(g,-1,1,origin=(500,500)),850),f'dr/{n}_spiegel.svg')
