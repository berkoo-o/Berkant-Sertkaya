import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
which=sys.argv[1]; px=int(sys.argv[2]); spp=int(sys.argv[3]); dst=sys.argv[4]
s=start(px,spp)
S=2048; g=(np.arange(S)+.5)/S*2-1; X,Y=np.meshgrid(g,-g); RR=np.hypot(X,Y); PH=np.arctan2(Y,X)
sun=.5+.5*np.sin(PH*120+6*np.sin(RR*30))
CH=metal('chrom','#dcd6d2',.07); CHM=metal('matt','#cfc8c4',.28)
env([((-.55,.6,.9),.45,.9,25,.12,(1,.97,.94),7),((.9,-.1,.55),.18,1.2,-8,.06,(1,.93,.9),6),((0,-1,.35),1.3,.12,0,.06,(1,.8,.78),2.5),((.2,.3,1),.12,.5,-30,.08,(1,1,1),1.2)],base=(.03,.006,.009),horizon=(.12,.03,.035))
cam=camera(85); look(cam,(0,-.6,7.0),(0,0,0)); cam.data.lens=36/2/1.03*7.03
def bezel(z=0,inner=.86):
    p=[(1.0,-.1,0)]+arc(.95,.05,.05,0,90,6,0)+[(.94,.1,0)]+arc(.90,.06,.04,90,180,6,0)+[(inner,-.08,0)]
    return lathe('bezel',p,[CH],N=256)
bgm=mat('bg','#5c0d14',.5); bk=box('bg',(8,8,.1),(0,0,-.2),bgm)
if which=='F':
    E=enamel('em','#E01E2B',sun,.004)
    lathe('dish',[(.9,-.06,0),(.0001,-.06,0)],[enamel('em2','#8e0f1a',sun,.004)])
    bezel(); N=360; ph=np.arange(N)/N*TAU; n=9
    for i in range(n):
        r=.80*(1-i/n)**.92; th=i*math.radians(11); q=polyr(ph,3,1.,5.)*r*1.03
        P=np.stack([q*np.cos(ph+th),q*np.sin(ph+th)],1); z=-.05+i*.075; b=.012
        prof=[(0,z,0),(0,z+.055,0),(-.003,z+.064,0),(-.010,z+.07,0),(-.022,z+.07,0),(-.027,z+.066,1),(-.05,z+.064,1)]
        plate('l%d'%i,P,prof,[CH,E],1)
if which=='B':
    E=enamel('em','#E01E2B',sun,.004); E2=enamel('em2','#a5101c',sun,.004)
    lathe('dish',[(.9,.0,0),(.7,-.25,0),(.0001,-.3,0)],[E2]); bezel()
    N=240; ph=np.arange(N)/N*TAU
    def shell(k,R,th,open_,tw,mo,mi):
        tb=polyr(ph,3,1.,4.)*open_; rr=[];bd=[]
        def ring(r,t): return np.stack([r*np.sin(t)*np.cos(ph+tw),r*np.sin(t)*np.sin(ph+tw),r*np.cos(t)],1)
        for q in np.linspace(1,0,40): rr.append(ring(R,tb+(math.pi*.75-tb)*q)); bd.append(0)
        e=.012/R
        for a in np.linspace(0,1,7)[1:]: rr.append(ring(R-th*a,tb-e*np.sin(a*math.pi))); bd.append(1)
        bd[39]=1
        for q in np.linspace(0,1,40)[1:]: rr.append(ring(R-th,tb+(math.pi*.75-tb)*q)); bd.append(2)
        V=np.concatenate(rr); return rings('sh%d'%k,rr[::-1] if False else rr,bd[:-1],[mo,CH,mi],V[:,:2]/R/2+.5)
    for k in range(5):
        R=.80-.135*k; o=shell(k,R,.05,math.radians(62-1.5*k),math.radians(90+16*k),CH if k%2==0 else E,E if k%2==0 else CH); o.rotation_euler=(math.radians(0),0,0)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.14,segments=96,ring_count=48); c=bpy.context.object; c.data.materials.append(enamel('k','#ff2a35',None,rough=.1)); bpy.ops.object.shade_smooth()
if which=='E':
    E=enamel('em','#E01E2B',sun,.005)
    # rote Kuppel
    p=[(.62*math.sin(a),-.35+.42*math.cos(a),0) for a in np.linspace(math.pi/2,1e-4,40)]; lathe('dom',p,[E],uvs=.62)
    lathe('dish',[(.9,-.36,0),(.0001,-.36,0)],[enamel('em2','#5c0d14',None)]); bezel()
    n=11; M=161; xs=np.linspace(-1,1,M)
    for i in range(n):
        y0=-.80+1.6*(i)/(n-1); L=math.sqrt(max(.87**2-y0*y0,.01)); x=xs*L
        sg=1 if y0>1e-6 else -1
        w=.055; a=.36*np.exp(-(x/.33)**2*1.)
        def f(y): # Lamelle weicht der Oeffnung aus
            s=np.sign(y) if abs(y)>1e-6 else 1; u=abs(y)/.88; return s*(abs(y)+a*(1-u)**1.0)
        if i==n//2: continue
        yc=f(y0); hw=.062*(1-.45*a/.36*(1-abs(y0)/.88))
        cs=[(-1,-.0),(-.98,.03),(-.75,.075),(-.35,.10),(0,.108),(.35,.10),(.75,.075),(.98,.03),(1,0)]
        V=[np.stack([x,yc+c*hw,np.full(M,z)+.02],1) for c,z in cs]; o=rings('s%d'%i,V,[0]*(len(cs)-1),[CH],closed=False)
if which=='A':
    E=enamel('em','#E01E2B',sun,.004); lathe('dish',[(.9,-.06,0),(.0001,-.06,0)],[enamel('em2','#8e0f1a',sun,.004)]); bezel()
    n=15; w=math.radians(27)
    for i in range(n):
        th=math.radians(100)-i*math.radians(22.5); R=.34+.47*(i/(n-1))**.9; r0=.07; z=-.04+i*.045
        a=np.linspace(-w/2,w/2,24); P=np.concatenate([np.stack([R*np.cos(a),R*np.sin(a)],1),np.stack([r0*np.cos(a[::-1]),r0*np.sin(a[::-1])],1)[::3]])
        # Ecken runden durch Unterteilung + Glaettung
        Q=[]; m=len(P)
        for j in range(m):
            A,B=P[j],P[(j+1)%m]; k=max(1,int(np.linalg.norm(B-A)/.008)); Q+= [A+(B-A)*t/k for t in range(k)]
        Q=np.array(Q)
        for _ in range(10): Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
        c,s_=math.cos(th),math.sin(th); Q=Q@np.array([[c,s_],[-s_,c]])
        prof=[(0,z,0),(0,z+.03,0),(-.003,z+.037,0),(-.008,z+.04,0),(-.016,z+.04,0),(-.02,z+.037,1),(-.03,z+.036,1)]
        plate('t%d'%i,Q,prof,[CH,E],1)
    lathe('nabe',[(.09,0,0),(.09,.66,0)]+arc(.05,.66,.04,0,90,6,0)+[(.0001,.70,0)],[CH],N=96)
out(dst)
