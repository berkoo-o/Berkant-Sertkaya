from lib import *
import random
# umgeblaetterte Stadt
def bau(px,spp,k=1.,out=None):
    s=start(px,spp); W,Rm=weiss(),rot(); cove()
    H=2.0; R=.85; TH=2.45*k; n=Vector((-1,.35,0)).normalized(); ts=.07; z0=.22; s0=.12
    def bieg(p):
        """Punkt (x,y,h ueber Platte) -> Lage auf der gebogenen Stadt"""
        x,y,h=p; q=x*n.x+y*n.y; e=q-s0
        if e<=0: return Vector((x,y,z0+h))
        a=min(e/R,TH); L=e-a*R
        dq=(R-h)*math.sin(a)+L*math.cos(a); dz=R-(R-h)*math.cos(a)+L*math.sin(a)
        return Vector((x+n.x*(dq-e),y+n.y*(dq-e),z0+dz))
    pl=B(); N=56; g=[-H+2*H*i/N for i in range(N+1)]
    vs=[bieg((x,y,h)) for h in (-ts,0) for y in g for x in g]; m=N+1; o=m*m; fs=[]
    for j in range(N):
        for i in range(N):
            a=j*m+i; fs+=[(a,a+m,a+m+1,a+1),(a+o,a+1+o,a+m+1+o,a+m+o)]
    for i in range(N):
        fs+=[(i,i+1,i+1+o,i+o),((N*m)+i+1,(N*m)+i,(N*m)+i+o,(N*m)+i+1+o),((i+1)*m,i*m,i*m+o,(i+1)*m+o),(i*m+N,(i+1)*m+N,(i+1)*m+N+o,i*m+N+o)]
    pl.poly(vs,fs); pl.ob('pl',W,0,angle=60)
    random.seed(4); hs=B(); c=.8
    for i in range(5):
        for j in range(5):
            cx,cy=-H+.4+c*i,-H+.4+c*j
            for (dx,dy) in ((-.15,-.15),(.15,-.15),(-.15,.15),(.15,.15)):
                x,y=cx+dx,cy+dy; h=random.choice([.18,.25,.3,.4,.55]); r=.125
                b0=bieg((x,y,0)); b1=bieg((x,y,.1)); up=(b1-b0).normalized(); ex=(bieg((x+.05,y,0))-bieg((x-.05,y,0))).normalized(); ey=up.cross(ex)
                M=Matrix((ex,ey,up)).transposed().to_4x4(); M.translation=b0
                hs.box(-r,r,-r,r,.0,h,M)
                if random.random()<.5: hs.box(-r*.5,r*.4,-r*.4,r*.5,h,h+.05,M)
    hs.ob('h',W,.01)
    rb=B(); rb.box(-H,H,-H,H,0,.12); rb.ob('r',Rm,.02)
    cc=camera(85); look(cc,(1.5,-10,9.5),(-.1,.15,.5))
    world(strength=.5,color='#FFFDF8')
    area('k',(-6,-4,8),(0,0,.5),2.6,620,(1,.96,.9)); area('f',(8,-3,5),(0,0,1),5,110,(.9,.95,1))
    if out: print(render(out))
if __name__=='__main__': bau(400,20,1,sys.argv[1])
