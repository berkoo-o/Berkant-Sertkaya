from kit import *
def needle(hl=292,W=286,L=960,s0=112,s1=84,tip=17,pt=170):
    sl=(s0-s1)/2/(L-pt-470)
    top=bez(((-hl,0),(-hl,-W*.30),(-W*.70,-W/2),(0,-W/2)),((0,-W/2),(170,-W/2),(230,-s0/2-sl*240),(470,-s0/2)),n=200)+[(L-pt,-s1/2)]
    top+=bez(((L-pt,-s1/2),(L-pt+60,-s1/2+60*sl),(L-pt*.3,-tip-12),(L-tip,-tip+4)),n=80)
    P=Polygon(top+[(x,-y) for x,y in top[::-1]]).buffer(0); return ro(P,tip-4)
def nadel(ang=42,w=74,g=22,iris=76,hole=(446,196),hl=(24,-26,20),seg=(('l',50),('a',335,176),('a',430,75),('a',370,82)),front=265,naht=None,nk={}):
    n=needle(**nk); ring=n.difference(ro(almond(0,0,*hole),9))
    L=LineString(turtle(0,0,-90,*seg)); sub=lambda a,b:LineString([L.interpolate(s) for s in np.linspace(a,b,300)])
    fr=sub(0,front).buffer(w/2,cap_style='flat',quad_segs=RES)
    tot=L.length
    if naht:  # ab hier Heftstiche: Start, Anzahl, Luecke
        s0,k,lu=naht; T=ro(sub(0,s0).buffer(w/2,cap_style='flat',quad_segs=RES),16); l=(tot-s0-k*lu)/k
        T=U([T]+[ro(sub(s0+lu+i*(l+lu),s0+(i+1)*(l+lu)).buffer(w/2,cap_style='flat',quad_segs=RES),20) for i in range(k)])
    else: T=ro(L.buffer(w/2,cap_style='flat',quad_segs=RES),20)
    T=T.difference(n.buffer(g,quad_segs=RES).difference(sub(0,front+20).buffer(w/2+1,cap_style='flat',quad_segs=RES)))
    N=ring.difference(fr.buffer(g,quad_segs=RES)); N=U([ro(p,6) for p in polys(N)])
    T=U([T,disc(0,0,iris)]); T=ri(T,10)   # kleine Kehle am Uebergang
    if hl:
        v=A.rotate(Point(hl[0],hl[1]),-ang,origin=(0,0)); T=T.difference(disc(v.x,v.y,hl[2]))
    T=U([ro(p,5) for p in polys(T) if p.area>1200])
    r=lambda q:A.rotate(q,ang,origin=(0,0)); return r(N),r(T)
if __name__=='__main__':
    V=dict(a=nadel(hl=None),b=nadel(hl=(-22,24,22)),
     c=nadel(hl=(-22,24,22),naht=(1115,5,46)),d=nadel(hl=(-22,24,22),naht=(1090,4,50),w=80),
     e=nadel(hl=(-22,24,22),naht=(1115,6,44),w=78,seg=(('l',50),('a',335,176),('a',390,60),('a',330,122))),
     f=nadel(hl=(-22,24,22),naht=(1090,4,50),w=80,seg=(('l',50),('a',335,176),('a',430,40),('a',500,-110)),ang=36))
    for k,(a,b) in V.items(): open(f'x_{k}.svg','w').write(svg(fit(U([a,b]))[0]))
