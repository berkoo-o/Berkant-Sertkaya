from lib import *
import os
def strands(P,k,w,g):
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];N=np.c_[-T[:,1],T[:,0]]
    return [P+N*((i-(k-1)/2)*(w+g)) for i in range(k)]
def res(P,step=4):
    ls=LineString(P); n=int(ls.length/step); return np.array([ls.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)])
def eye(k=3,w=36,g=22,r0=150,a=390,yc=85,low=None,corner='round',Lx=-440,Ly=300,cr_=100,under=True,joins=True):
    W=k*w+(k-1)*g; low=low or r0+W+g
    # Zug 1: linker Fluegel -> oben -> Ring bis unten ; Zug 2: Ring unten -> links hoch -> oben -> rechter Winkel -> Unterlid
    wing=bez((Lx,Ly),(Lx+110,Ly-260),(-r0*1.55,-r0),(0,-r0),n=200)
    c=arc(0,0,r0,-90,270,400)
    out=bez((0,-r0),(r0*1.55,-r0),(a-150,yc-cr_-60),(a-20,yc-cr_*.62),n=200)
    t1=out[-1]-out[-2];t1/=np.linalg.norm(t1)
    cor=bez(out[-1],out[-1]+t1*cr_*.95,(a-30+cr_*.55,yc+cr_*.9),(a-70,yc+cr_*.95),n=100)
    t2=cor[-1]-cor[-2];t2/=np.linalg.norm(t2)
    lo=bez(cor[-1],cor[-1]+t2*110,(170,low),(0,low),n=120); lo2=bez((0,low),(-170,low),(-290,low-75),(-430,low-215),n=120)
    A=res(np.vstack([wing,c[1:210]])); B=res(np.vstack([c[190:],out[1:],cor[1:]])); C=res(np.vstack([cor[-3:],lo[1:],lo2[1:]]))
    B=res(np.vstack([c[190:],out[1:],cor[1:],lo[1:],lo2[1:]]))
    f=lambda L:LineString(L).buffer(w/2,quad_segs=24,join_style='round')
    fA=[f(s) for s in strands(A,k,w,g)]; fB=[f(s) for s in strands(B,k,w,g)]
    ringo=Point(0,0).buffer(r0+W/2+g,quad_segs=64); 
    wingzone=LineString(wing).buffer(W/2+4,cap_style='flat')
    wingb=LineString(wing[:150]).buffer(W/2+g,cap_style='flat')
    a_=unary_union(fA).difference(ringo.intersection(wingzone)); 
    ring=unary_union([f(s) for s in strands(res(c),k,w,g)]) 
    lower=LineString(np.vstack([lo[-60:],lo2])).buffer(W/2+4,cap_style='flat')
    b_=unary_union(fB); b_=b_.difference(wingb.intersection(lower))
    # rechter Fluegel liegt ueber dem Ring
    ov=LineString(out[:130]).buffer(W/2+g,cap_style='flat'); 
    return a_,b_,ring,ov,out,c,W
def comp(mode=0,**k):
    a,b,ring,ov,out,c,W=eye(**k)
    # links: Fluegel unter Ring; rechts: Ring unter dem auslaufenden Fluegel
    zone=LineString(c[8:150]).buffer(W/2+3,cap_style='flat')
    low=unary_union([a]).difference(ov.intersection(zone))
    rr=ring.intersection(LineString(c[190:]).buffer(W/2+3,cap_style='flat'))
    return unary_union([low,b,rr])
if __name__=='__main__':
    os.makedirs('skg',exist_ok=True); [os.remove('skg/'+f) for f in os.listdir('skg')]
    for n,k in {'g1':dict(),'g2':dict(w=46,g=26,k=2,r0=130),'g3':dict(k=4,w=28,g=18,r0=160),'g4':dict(w=40,g=22,r0=140,Lx=-420,Ly=420)}.items(): svg(fit(comp(**k)),f'skg/{n}.svg')
