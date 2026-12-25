from shapely.geometry import Point,box
import subprocess,shapely
from l2 import *
src=open('r6.py').read().split("ey=[aug")[0]; exec(src)
def lok(x1,y1,x2,y2,s=sl): return rnd(P((x1,y1+s*(x1-88)),(x2,y1+s*(x2-88)),(x2,y2+s*(x2-88)),(x1,y2+s*(x1-88))),6)
# ---------- 1 Zeitung
def z1():
    fg=hand(30,0,(574,653,732,809),(122,150,148,122),60)
    pal=A.scale(Point(0,0).buffer(1,quad_segs=96),68,147); pal=A.translate(pal,62,692).intersection(box(-60,500,64,900))
    fi=both([rnd(U(fg+[pal]),7,5)])
    r,p,dx,yb,lid=138,80,36,416,380
    ey=[aug(294,yb,r,p,dx,4),aug(706,yb,r,p,dx,4,lid)]
    br=[bar(152,236,440,187,54),bar(558,324,854,324,54)]
    tx=[ln(230,452,y,38,sl) for y in(618,692,766)]+[mir(lok(230,599,452,785))]
    top,bot,dip,xl,f=92,896,52,88,489
    pg=rnd(P((xl,top),(f,top+dip),(f,bot+dip),(xl,bot)),12)
    S=U(both([pg])); F=U(fi); G=F.buffer(22,quad_segs=24)
    paper=rnd(S.difference(U([e[0] for e in ey]+br+tx)).difference(G),9.6,1)
    weiss=U([e[0] for e in ey]).difference(G); pup=U([e[1] for e in ey]).buffer(1)
    return dict(mark=U([paper,pup,F]),paper=paper,finger=F,weiss=weiss,pup=pup,text=U(br+tx).difference(G))
# ---------- 2 abgezogene Ecke
def z2():
    S=box(190,190,810,810).buffer(130,quad_segs=48)
    A0,B0=(290,60),(940,710); L=math.hypot(650,650); wel=lambda g:A.translate(A.rotate(g,45,origin=(0,0)),*A0); loc=lambda g:A.rotate(A.translate(g,-290,-60),-45,origin=(0,0))
    s=loc(S); b=45; falz=46; gap=26; k=.7; ring=42
    cr=[(x,-4*b*(x/L)*(1-x/L)) for x in [L*(-.3+1.6*i/200) for i in range(201)]]
    oben=Polygon(cr+[(cr[-1][0],-2000),(cr[0][0],-2000)]); band=LineString(cr).buffer(falz/2)
    fl=A.scale(s.intersection(box(-2000,-2000,2000,0)),1,-k,origin=(0,0))
    flap=U([fl,Polygon(cr).intersection(box(0,-500,L,0)).buffer(.5)]).buffer(3).buffer(-3)
    lappen=rnd(flap.difference(band),12,2)
    mitte=A.translate(LineString(cr),0,falz/2+74)
    lin=shapely.ops.substring(mitte,.325,.655,normalized=True).buffer(14,quad_segs=24) if 0 else LineString([p for p in mitte.coords if L*.29<p[0]<L*.7]).buffer(14.5,quad_segs=24)
    ex,ey_=706,302; r=172
    au=C(ex,ey_,r).difference(C(ex+44,ey_-54,52)); au=rnd(loc(au).difference(U([band.buffer(gap),flap])),9.6,1)
    face=U([El(222,452,50,82),mund((206,712),(390,890),(618,790),64)])
    body=s.difference(oben).difference(loc(face)).difference(lappen)
    rg=s.intersection(oben).difference(s.buffer(-ring))
    skin=rnd(U([body,rg,band.intersection(s)]),9.6)
    rot=lambda g:A.rotate(wel(g),-8,origin=(500,500))
    fen=s.intersection(oben).difference(band)
    return dict(mark=U(list(map(rot,[skin,lin,au]))),skin=rot(skin),lin=rot(lin),au=rot(au),lappen=rot(lappen),under=rot(s.buffer(-ring/2).intersection(oben)),form=rot(s))
def messen(g,n):
    # duennste schwarze und weisse Stelle (grob): Oeffnen/Schliessen mit r=8.9
    r=8.9
    a=g.difference(g.buffer(-r,quad_segs=32).buffer(r+.15,quad_segs=32)); w=box(-200,-200,1200,1200).difference(g)
    b=w.difference(w.buffer(-r,quad_segs=32).buffer(r+.15,quad_segs=32))
    f=lambda q:[(round(x.centroid.x),round(x.centroid.y),round(x.area)) for x in polys(q) if x.area>6]
    print(n,'Teile',len(polys(g)),'Loecher',sum(len(p.interiors) for p in polys(g)),'bounds',[round(v) for v in g.bounds],'duenn schwarz',f(a),'weiss',f(b))
Z={1:z1(),2:z2()}
def kreisfit(g,R=440,cx=540,cy=520):
    c=shapely.minimum_bounding_circle(g); x,y=c.centroid.x,c.centroid.y; q=R/shapely.minimum_bounding_radius(g)
    return lambda h:A.translate(A.scale(h,q,q,origin=(x,y)),cx-x,cy-y)
for k,z in Z.items():
    f=fit(z['mark']); m=f(z['mark']); messen(m,k); open(f'neuC{k}.svg','w').write(svg([(m,'#000')]))
OR,DK,CR,KO,PI='#FF6420','#14110F','#F6EFE2','#2238F0','#FFA3CB'
z=Z[1]; F=kreisfit(z['mark']); f=lambda *n:[F(z[a]) for a in n]
seiten=lambda: F(U([z['paper'],z['weiss'],z['text']]))
P1={'a':svg([(F(U([z['text'],z['weiss']])).buffer(1),CR),(F(z['paper']),DK),(F(z['pup']),DK),(F(z['finger']),CR)],1080,OR),
 'b':svg([(F(z['paper']),CR),(F(z['weiss']).buffer(-0),'#FFFFFF' if 0 else CR),(F(z['pup']),DK),(F(z['finger']),CR)],1080,'#1FA45B'),
 'c':svg([(F(z['weiss']).buffer(1),CR),(F(z['paper']),DK),(F(z['pup']),DK),(F(z['finger']),DK)],1080,OR)}
z=Z[2]; F2=kreisfit(z['form'])
P2_={'a':svg([(F2(z['under']),CR),(F2(z['lappen']).buffer(2),CR),(F2(z['skin']),PI),(F2(z['lin']),KO),(F2(z['au']),KO)],1080,KO),
 'b':svg([(F2(z['under']),CR),(F2(z['lappen']).buffer(2),'#FF6420'),(F2(z['skin']),CR),(F2(z['lin']),'#5A22C8'),(F2(z['au']),'#5A22C8')],1080,'#5A22C8'),
 'c':svg([(F2(z['under']),CR),(F2(z['lappen']).buffer(2),CR),(F2(z['skin']),DK),(F2(z['lin']),DK),(F2(z['au']),DK)],1080,'#FF8FC2')}
for n,s in P1.items(): open(f'neup1C{n}.svg','w').write(s)
for n,s in P2_.items(): open(f'neup2{n}.svg','w').write(s)
h=''
for k in(1,2):
    s=open(f'{k}.svg').read()
    for bg,inv in(('#fff',0),('#000',1)):
        t=s.replace('#000','#fff') if inv else s
        h+=f'<div style="background:{bg};width:700px;height:520px;display:flex;align-items:center;gap:14px">'+''.join(f'<div style="width:{w}px;height:{w}px;flex:none">{t}</div>' for w in(420,140,48,24))+'</div>'
h='<body style="margin:0;display:grid;grid-template-columns:700px 700px">'+h+''.join(f'<div style="display:flex;gap:6px;padding:6px;background:#888">'+''.join(f'<div style="width:225px;height:225px;border-radius:50%;overflow:hidden">{s}</div>' for s in q.values())+'</div>' for q in(P1,P2_))
open('neuprC.html','w').write(h); subprocess.run(['node','shot.mjs','neuprC.html','neuprC.png','1400','1290'])
