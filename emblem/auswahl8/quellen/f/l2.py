from bogen import *
def sup(cx,cy,a,b,n=2.8,kinn=0.0,N=360):
    r=[]
    for i in range(N):
        t=2*math.pi*i/N;c,s=math.cos(t),math.sin(t)
        x=abs(c)**(2/n)*(1 if c>0 else -1);y=abs(s)**(2/n)*(1 if s>0 else -1)
        r.append((cx+a*x*(1-kinn*(y+1)/2),cy+b*y))
    return Polygon(r)
def mund(p0,p1,p2,w=56): return LineString(bez(p0,p1,p2)).buffer(w/2,quad_segs=24)
def peel(S,A0,B0,bulge,k,eye,face,ring=40,gap=24,falz=40,stil='weiss',skew=0,lines=0):
    ax,ay=A0;bx,by=B0;dx,dy=bx-ax,by-ay;L=math.hypot(dx,dy);nx,ny=dy/L,-dx/L
    ang=math.degrees(math.atan2(dy,dx)); loc=lambda g:A.translate(A.rotate(g,-ang,origin=A0),-ax,-ay); wel=lambda g:A.rotate(A.translate(g,ax,ay),ang,origin=A0)
    s=loc(S)                           # Falz liegt jetzt auf y=0, Ecke oben (y<0)
    x0,x1=-0,L; m=L/2
    cr=bez((-200,0+200*4*bulge/L),(m,-2*bulge-200*4*bulge/L*1) ,(L+200,200*4*bulge/L),n=120) if 0 else [(x,-4*bulge*(x/L)*(1-x/L)) for x in [L*(-.3+1.6*i/160) for i in range(161)]]
    oben=Polygon(cr+[(cr[-1][0],-2000),(cr[0][0],-2000)])
    seg=s.intersection(box(-2000,-2000,2000,0))
    fl=A.scale(seg,1,-k,origin=(0,0)); 
    if skew: fl=A.skew(fl,xs=skew,origin=(0,0))
    flap=U([fl,Polygon(cr).intersection(box(0,-500,L,0)).buffer(.5)]).buffer(3).buffer(-3)
    under=s.intersection(oben)
    body=s.difference(oben).difference(loc(U(face)))
    band=LineString(cr).buffer(falz/2)
    e=loc(eye)
    if stil=='weiss':
        # Umschlag ist Loch im Koerper, Falzband schwarz
        f=flap.difference(band)
        if lines:
            st=U([A.translate(LineString(cr),0,falz/2+40+i*68).buffer(14) for i in range(lines)]).intersection(f.buffer(-44)); 
        else: st=Point(0,0).buffer(.01)
        b=body.difference(rnd(f,8,2))
        rg=under.difference(s.buffer(-ring))
        g=U([rnd(U([b,rg,band.intersection(s)]),7),rnd(st,8) if lines else st,e.difference(U([band,flap]).buffer(gap))])
        return wel(g),wel(f),wel(under)
def auge(x,y,r,hx=.3,hy=-.3,h=.3): return C(x,y,r).difference(C(x+r*hx,y+r*hy,r*h))
def ringauge(x,y,r=140): return U([C(x,y,r).difference(C(x,y,r*.7)),C(x,y,r*.42)])
