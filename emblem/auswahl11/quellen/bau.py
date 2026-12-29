# Drei exakte Zeichen: 77 Umkehr, 78 Tausch, 79 Seitenwechsel. Alles aus Geraden und Kreisboegen, feste Bahnbreite.
import os, math, re, numpy as np; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union as U
from shapely import affinity as A, minimum_bounding_circle as mbc
RT,CR,DK,NB,PT,SD='#E01E2B','#F6EFE2','#14110F','#12304A','#0F5257','#E8CC92'
def arc(c,r,a0,a1,n=1440): t=np.radians(np.linspace(a0,a1,n)); return [(c[0]+r*math.cos(x),c[1]+r*math.sin(x)) for x in t]
def bahn(P,b): return LineString(P).buffer(b/2,cap_style=2,join_style=1,quad_segs=64)
def pf(g):
    o=''
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        for r in [p.exterior,*p.interiors]: o+='M'+'L'.join(f'{x:.2f} {y:.2f}' for x,y in list(r.coords)[:-1])+'Z'
    return o
def svg(f,L,bg=None): open(f+'.svg','w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">'+(f'<rect width="1080" height="1080" fill="{bg}"/>' if bg else '')+''.join(f'<path fill="{c}" fill-rule="evenodd" d="{pf(g)}"/>' for g,c in L)+'</svg>')
def ein(f,g,R=470,dreh=0):
    g=A.rotate(g,dreh,origin=(0,0)); k=mbc(g); s=R/math.sqrt(k.area/math.pi); c=k.centroid; svg(f,[(A.translate(A.scale(g,s,s,origin=(0,0)),540-c.x*s,540-c.y*s),DK)])
def pro(f,L,bg,s,x,y,dreh=0): Q=box(-20,-20,1100,1100); svg(f,[(A.translate(A.scale(A.rotate(g,dreh,origin=(0,0)),s,s,origin=(0,0)),x,y).intersection(Q),c) for g,c in L],bg)
# 77: Oeffnung zeigt nach unten (0,1), Naht bei Winkel 0 Grad (rechts der Mitte tauschen Form und Grund). b = Bahn = Luecke
def umkehr(b,l,art,sp=0,naht=-45):
    # Halbringe um (0,0) plus Schenkel nach unten; Radienfolge b/2.. ; links der Naht Ringe 1 und 3, rechts Ring 2 und 0
    ring=lambda r0,r1:(Point(0,0).buffer(r1,quad_segs=128).difference(Point(0,0).buffer(r0,quad_segs=128)) if r0 else Point(0,0).buffer(r1,quad_segs=128)).intersection(box(-3000,-3000,3000,0)).union(box(-r1,0,-r0,l)).union(box(r0,0,r1,l))
    keil=Polygon([(0,0),*[(5000*math.cos(math.radians(t)),5000*math.sin(math.radians(t))) for t in np.linspace(naht,90,40)],(0,5000)])  # rechte Seite ab der Naht
    r=[0,b,2*b,3*b]; r=[x+b*.0 for x in r]
    li=U([ring(b*.0+b,2*b)]) ; a=ring(2*b,3*b); i=ring(0,b) if False else None
    L=U([ring(r[2],r[3]),ring(0,r[1])]); Rr=ring(r[1],r[2])
    links=L.difference(keil); rechts=Rr.intersection(keil)
    if sp: n=bahn([(0,0),(4000*math.cos(math.radians(naht)),4000*math.sin(math.radians(naht)))],sp); links=links.difference(n); rechts=rechts.difference(n)
    if art=='steg':
        for rr in (r[1],r[2]): links=links.union(Point(rr*math.cos(math.radians(naht)),rr*math.sin(math.radians(naht))).buffer(b*.16,quad_segs=48))
    return U([links,rechts])
for n,(art,sp,w) in {'A0':('',0,45),'A1':('',44,45),'A3':('',0,-135),'A4':('',0,90)}.items():
    ein(n,umkehr(160,420,art,sp,-90),470,w); g=umkehr(160,3000,art,sp*1.1,-90); wr=math.radians(w); pro(n+'_profil',[(g,CR)],RT,.82,540+95*math.sin(wr),540-40*math.cos(wr)-20,w)
# Tausch: zwei Bahnen drehen drei Viertel im Kreis, im letzten Viertel tauschen innen und aussen.
# Ein Mass: Fuge = Schlitz = Innenradius der engen Kurve (gap), Bahn b
def linien(b,gap,L):
    d=b+gap; r1=b/2+gap; r2=r1+d; c=(r1+r2,0)
    return arc((0,0),r2,-90,-360)+arc(c,r1,180,270)[1:]+[(c[0]+L,-r1)], arc((0,0),r1,-90,-360)+arc(c,r2,180,270)[1:]+[(c[0]+L,-r2)], r1
def tausch(b,gap,L):
    a,i,r1=linien(b,gap,L); loch=Point(0,0).buffer(gap+2,quad_segs=128).difference(box(0,-1000,1000,0)); return bahn(a,b),bahn(i,b).union(loch)
TB,TG,TS,TX,TY=170,72,.91,458,566
a,i=tausch(TB,TG,150); ein('77',U([a,i]),475)
a,i=tausch(TB,TG,1500); pro('77_profil',[(a,CR),(i,RT)],NB,TS,TX,TY); pro('77_petrol_profil',[(a,SD),(i,RT)],PT,TS,TX,TY); pro('77_rot_profil',[(a.union(i),CR)],RT,TS,TX,TY)
if __name__=='__main__':
    import json; q=lambda P:[(round(x*TS+TX,2),round(y*TS+TY,2)) for x,y in P[::12]+[P[-1]]]; la,li,r1=linien(TB,TG,520); T=lambda g:A.translate(A.scale(g,TS,TS,origin=(0,0)),TX,TY).intersection(box(-20,-20,1100,1100))
    json.dump(dict(aussen=pf(T(a)),innen=pf(T(i)),ma=q(la),mi=q(li),wa=(TB+20)*TS,wi=(TB+2*TG+6)*TS),open('anim.json','w'))
# 79: Bahn 1 laeuft gerade durch, Bahn 2 begleitet sie, biegt rechtwinklig ab und kreuzt sie. Koordinaten: gerade = x-Achse, dann -> 45 Grad
def seite(b,gap,l0,l1,l2,R,x0=0):
    d=b+gap; rot=bahn([(-l0,-d),(x0-R,-d)]+arc((x0-R,-d+R),R,-90,0)+[(x0,l1)],b); ger=bahn([(-l0,0),(l2,0)],b).difference(rot.buffer(gap,quad_segs=64,join_style=1)); return rot,ger
for n,(R,gp) in {'C0':(330,56),'C1':(260,62)}.items():
    r,g=seite(160,gp,560,420,470,R); ein(n,U([r,g]),475,45); r,g=seite(160,gp,1500,1500,1500,R); pro(n+'_profil',[(g,CR),(r,RT)],NB,.92,600,490,45)

import shutil
for a_,b_ in (('C0','78'),('A0','79')):
    for e in ('.svg','_profil.svg'): shutil.copy(a_+e,b_+e)
