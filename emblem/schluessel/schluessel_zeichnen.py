# Zeichnet das Emblem (Knoten wird Schluessel) in drei Farben, braucht shapely: python schluessel_zeichnen.py
import math
from knoten import *
def uv(u,v): return ((u-v)/math.sqrt(2),-(u+v)/math.sqrt(2))
SAND='#EBDDC0'
def bau(name,bg,knoten,schaft=None,a=107,q=50,w=53,qs=50,r=42,e=43,f=28,stub=30,g=13,L=136,bart_='zaehne',R=212):
    t=qs*math.tan(math.radians(22.5)); K=uv(-a,-a-f-t); x=K[0]; yb=K[1]+t; I=[('p',x,yb+L),(x-qs,yb,qs,-1)]
    for u,v in ((-a+q,a-q),(a-q,a-q),(a-q,-a+q)): I.append((*uv(u,v),q,1))
    I.append((*uv(-a-e,-a+r),r,1)); I.append(('p',*uv(a+stub,-a+2*r)))
    P=belt(I); part,LL,ev,C=weave(P,w,g,0)
    fuss=Point(x,yb+L-4); y1=yb+L; S=[]; h=w/2
    if bart_=='zaehne':  # zwei kraeftige Zaehne, unterer laenger, breite Kerbe
        z=36; k=24; u=20; S=[box(x,y1-u-2*z-k,x+h+44,y1-u-z-k),box(x,y1-u-z,x+h+66,y1-u)]
    if bart_=='kurbel': # die Linie selbst knickt zum Bart: gleiche Staerke, Kerbe unten
        S=[box(x,y1-w,x+h+86,y1).difference(box(x+h+8,y1-w+30,x+h+42,y1+1)), box(x+h+42,y1-w,x+h+86,y1+18)]
    if bart_=='block':  # Block mit einer Kerbe und Schaftspitze
        S=[box(x,y1-22-96,x+h+62,y1-22).difference(box(x+h+26,y1-22-66,x+h+63,y1-22-30))]
    G=fuse(part+S); T=list(G.geoms) if hasattr(G,'geoms') else [G]
    un=[p for p in T if p.buffer(1).contains(fuss)]; rest=[p for p in T if p not in un]
    print('  Fugen',[round(A.distance(B),1) for i,A in enumerate(T) for B in T[i+1:]])
    Gs=[rnd(unary_union(rest),2),rnd(unary_union(un),2)]; save(f'{name}.svg',Gs,[knoten,schaft or knoten],bg,R=R)
for n,b,k_,s_ in (('schluessel_sand',SAND,BLAU,ROT),('schluessel_blau',BLAU,HANF,'#F0303C'),('schluessel_rot',ROT,HELL,None)): bau(n,b,k_,s_,R=208)
