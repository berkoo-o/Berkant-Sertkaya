from lib2 import *
import sys
def zeichen1():
    S,A,w,g=182,226,56,31; R=450
    B=[ober(S,A,0).difference(ober(S,A,w)),ober(S,A,w+g).difference(ober(S,A,2*w+g)),ober(S,A,2*(w+g))]
    R=226+3*w+2*g-2; up=U(B);full=ober(S,A,0);dn=m(up);fd=m(full)
    k=U([up.difference(fd.buffer(g).intersection(L)),dn.difference(full.buffer(g).intersection(RR))]).intersection(ell(0,0,R,n=720))
    k=k.difference(L.intersection(full).intersection(Polygon())) 
    k=k.buffer(-8,quad_segs=24).buffer(8,quad_segs=24)
    k=U([p for p in k.geoms if p.area>2500])
    i=ell(0,-84,172,n=720).difference(full.buffer(34)); i=i.buffer(-8,quad_segs=24).buffer(8,quad_segs=24)
    return k,i
def zeichen2():
    g=web(158,248,56,34,3,1,mode='frei',gap=21); ps=[p for p in g.geoms if p.area>50]
    k=U(ps).buffer(-6).buffer(6); return k,ell(0,0,126,n=720)
def lage(k,i,s=900,c=(500,500)):
    g=U([k,i]);a,b,cc,d=g.bounds;f=s/max(cc-a,d-b);T=lambda q:AF.translate(AF.scale(q,f,f,origin=(0,0)),c[0]-f*(a+cc)/2,c[1]-f*(b+d)/2)
    return T(k),T(i)
def pruef(g,n):
    dk=g.difference(g.buffer(-7.9).buffer(8.6)); lu=g.buffer(7.9).buffer(-8.6).difference(g)
    print(n,'zu duenn',round(sum(p.area for p in getattr(dk,'geoms',[dk]) if p.area>12)),'zu enge Luecke',round(sum(p.area for p in getattr(lu,'geoms',[lu]) if p.area>12)),'kleinstes Teil',round(min(p.area for p in g.geoms)),'Teile',len(g.geoms),[round(v) for v in g.bounds])
def muster():
    N=8;W=3000/N;S=W/pi;C=139;w,g=22,13;o=3*w+2*g; x=np.linspace(-1.5*W,3000+1.5*W,9000)
    def bund(sg):
        ln=LineString(np.c_[x,200+sg*C*np.cos((x-W/2)/S)]); b=lambda r:ln.buffer(r,quad_segs=32)
        return U([b(w/2),b(o/2).difference(b(o/2-w))]),b(o/2)
    (u,uf),(d,df)=bund(-1),bund(1); T1=[];T2=[];I=[]
    for k in range(-1,N+2):  # Kreuzung bei x=k*W; vor Auge k (Mitte (k+.5)W)
        z=box((k-.5)*W,-99,(k+.5)*W,499)
        # u ist in Auge 0 oben; faellt an Kreuzung k ungerade
        if k%2: d=d.difference(uf.buffer(g).intersection(z))
        else: u=u.difference(df.buffer(g).intersection(z))
    for k in range(-1,N+1):
        cx=(k+.5)*W; I.append(ell(cx,200-34,68).difference(uf.buffer(14)).difference(df.buffer(14)).buffer(-3).buffer(3))
    return U([u,d]+I).buffer(-2).buffer(2).intersection(box(0,0,3000,400))
E1=lage(*zeichen1());E2=lage(*zeichen2())
if __name__=='__main__':
    for n,(k,i) in((1,E1),(2,E2)):
        g=U([k,i]);svg(g,f'{n}.svg');pruef(g,n)
    svg(muster(),'muster.svg',vb='0 0 3000 400')
