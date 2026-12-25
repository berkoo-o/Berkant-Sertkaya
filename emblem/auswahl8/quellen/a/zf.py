from kit import *
def build(R=450,cx=-62,w=570,h=400,a=36,lw=30,p=108,tw=54,tl=50,up=(-2,-1,0,1),lo=(-1.5,-.5,.5),iris=(0,-20,134),hl=(48,-36,34),sx=275,pull=500,step=20,stepR=62,tb=(38,64),g=24,cl=1,left=1,shape=None,sh=(108,66),sl=100,lid=24,phase=0):
    fab=shape or disc(-cx,0,R); xr=R-cx+40; xl=-(R+cx)-40
    c=w/2
    def mea(x0,x1,s,p=p):  # von x0 (Mitte) nach aussen
        d=1 if x1>x0 else -1; P=[(x0-d*60,0),(x0,0)]; x=x0
        while (x1-x)*d>0:
            P+=[(x,s*a),(x+d*p/2,s*a)]; x+=d*p/2; s=-s
        return LineString(P).buffer(lw/2,join_style='mitre',cap_style='flat')
    M=[mea(sx+sl+stepR,xr,1)]
    if left: M.append(mea(-c-step+10,xl,-1))
    M=ri(ro(U(M),10),7)
    op=almond(0,0,w,h)
    s=ro(Polygon([(sx-sl,-sh[0]),(sx-sl,sh[0]),(sx+sl,sh[1]),(sx+sl,-sh[1])]),30)
    A0,B0=tb; t=ro(Polygon([(sx-A0,-34),(sx+A0,-34),(sx+B0,pull),(sx-B0,pull)]),26)
    k=lambda y:A0+(B0-A0)*(y+34)/(pull+34)-27
    ho=ro(Polygon([(sx-k(pull-128),pull-128),(sx+k(pull-128),pull-128),(sx+k(pull-30),pull-30),(sx-k(pull-30),pull-30)]),12)
    H=U([s,t]).buffer(g,quad_segs=RES)
    rad=(w*w/4+h*h/4)/h; T=[]
    for sg,L in((1,up),(-1,lo)):
        for i in L:
            q=A.translate(A.rotate(rr(-tw/2,-rad-40,tw/2,-rad+tl,13),math.degrees((i+phase)*p/rad),origin=(0,0)),0,rad-h/2)
            T.append(q if sg>0 else A.scale(q,1,-1,origin=(0,0)))
    f=fab.difference(U([op,M,H]).buffer(.05)); f=ro(f,9)
    f=U([f]+[q.intersection(fab).difference(H) for q in T])
    e=ro(disc(*iris).intersection(A.translate(op,0,tl+lid)),12).difference(disc(iris[0]+hl[0],iris[1]+hl[1],hl[2]))
    B=U([f,e,s.difference(t.buffer(g-2,quad_segs=RES)),t.difference(ho)])
    return U([q for q in polys(B) if q.area>900]),dict(fab=fab,iris=e,pull=U([s.difference(t.buffer(g-2,quad_segs=RES)),t.difference(ho)]),stoff=f)
if __name__=='__main__':
    V=dict(
     a=build()[0],
     b=build(w=600,h=430,p=116,tw=60,tl=52,lw=32,iris=(0,-22,144),cx=-60,sx=288,pull=510)[0],
     c=build(w=540,h=400,p=92,tw=46,tl=46,lw=26,a=34,up=(-2.5,-1.5,-.5,.5,1.5),lo=(-2,-1,0,1),cx=-50,sx=262,sl=92)[0],
     d=build(w=600,h=430,p=116,tw=60,tl=52,lw=32,iris=(0,-22,144),cx=-60,sx=288,pull=510,shape=rr(-405,-330,525,370,150))[0])
    for k,q in V.items(): open(f'y_{k}.svg','w').write(svg(fit(q)[0]))
