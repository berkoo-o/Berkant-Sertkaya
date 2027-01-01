import sys; sys.path.insert(0,__file__.rsplit('/',1)[0])
from lib import *
S=1536; g=(np.arange(S)+.5)/S*2-1; X,Y=np.meshgrid(g,-g); RR=np.hypot(X,Y); PH=np.arctan2(Y,X)
rng=np.random.default_rng(3)
G={}; GRUND=.5+.5*np.sin(PH*96+5*np.sin(RR*26)); STUFE=.5+.5*np.sin(RR*170+1.5*np.sin(PH*36))
def studio(px,spp,rot=0.):
    s=start(px,spp); s.view_settings.exposure=.32
    env([((-.62,.62,.8),.34,.95,28,.10,(1,.96,.93),5.2),((1,.05,.42),.16,1.3,-6,.05,(1,.90,.86),5),((.1,-1,.30),1.3,.10,0,.05,(1,.62,.58),2.2),((.30,.42,1),.05,.7,-34,.05,(1,1,1),1.6),((-1,-.5,.35),.10,.8,12,.05,(1,.7,.66),2.2)],base=(.022,.004,.007),horizon=(.10,.02,.026))
    if rot:
        nt=bpy.context.scene.world.node_tree; e=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT'); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot
        nt.links.new(tc.outputs['Generated'],mp.inputs[0]); nt.links.new(mp.outputs[0],e.inputs[0])
    cam=camera(85); look(cam,(0,-.22,7.0),(0,0,.0)); cam.data.lens=36/2/1.014*7.02
    area('key',(-2.2,2.6,3.4),(0,0,0),.3,70,(1,.95,.92))
    G['CH']=metal('chrom','#ddd7d3',.06); G['SAT']=metal('satin','#d3cbc7',.24)
    G['BG']=mat('bg','#7d0f19',.42,coat=.5,coat_rough=.25)
    lathe('bg',[(6,-.15,0),(.95,-.15,0)],[G['BG']]); return s
def bezel(inner=.845):
    CH=G['CH']
    lathe('aussen',[(1.0,-.14,0),(1.0,.05,0)]+arc(.965,.05,.035,0,180,14,0)+[(.93,-.1,0)],[CH])
    # Riffelung wie ein Muenzrand
    N=1440; a=np.arange(N)/N*TAU; w=np.abs(np.sin(a*80))**.8
    R=[];pr=[(.9295,-.02,0),(.9290,.058,.2),(.925,.066,1),(.890,.050,1),(.8805,.040,1),(.8800,-.02,0)]
    for r,z,k in pr: rr=r+0*a; R.append(np.stack([rr*np.cos(a),rr*np.sin(a),z-.011*k*(1-w)],1))
    rings('riffel',R,[0]*(len(R)-1),[metal('riff','#ded8d4',.13)])
    lathe('innen',[(.8795,-.1,0),(.8795,.07,0)]+arc(.862,.07,.0170,0,180,10,0)+[(inner,-.12,0)],[CH])
def smooth(P,step,it):
    Q=[];m=len(P)
    for j in range(m):
        A,B=P[j],P[(j+1)%m]; k=max(1,int(np.linalg.norm(B-A)/step)); Q+=[A+(B-A)*t/k for t in range(k)]
    Q=np.array(Q)
    for _ in range(it): Q=(np.roll(Q,1,0)+2*Q+np.roll(Q,-1,0))/4
    return Q
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def hx(c): return '#%02x%02x%02x'%tuple(int(round(max(0,min(255,v)))) for v in c)
def ramp(k,st):
    for (a,ca),(b,cb) in zip(st,st[1:]):
        if k<=b: return hx(mix(hexrgb(ca),hexrgb(cb),(k-a)/(b-a)))
    return st[-1][1]
# ---------------- 1: Wendeltreppe ----------------
def treppe(var='v',t=9.,n=15):
    CH=G['CH']; HZ=.052; 
    guil=STUFE
    lathe('dish',[(.846,-.08,0),(.0001,-.08,0)],[enamel('grund','#780c19' if var=='v' else '#d81a28',GRUND,.0035)]); bezel()
    ang=math.radians(23.); a0=math.radians(18.); tot=ang*(n-1); w=math.radians(29)
    lead=-.10+(tot+.95)*s5(.18,2.28,t); sp=.055
    for i in range(n):
        k=i/(n-1); R=.365+.405*k**.85; r0=.05; z=-.055+i*HZ
        a=np.linspace(-w/2,w/2,30); P=np.concatenate([np.stack([R*np.cos(a),R*np.sin(a)],1),np.stack([r0*np.cos(a[::-1]),r0*np.sin(a[::-1])],1)[::5]]); Q=smooth(P,.006,40)
        if var=='m' or (var=='g' and i>=n-4): top=metal('st%d'%i,'#e6ddd7',.20,ray,.006)
        else: top=enamel('st%d'%i,ramp(k,[(0,'#a30f1e'),(.35,'#d8182a'),(.75,'#ff2b3a'),(1,'#ff4a48')]),guil,.0030)
        e=.012
        prof=[(0,z,0),(0,z+.032,0),(-.0035,z+.042,0),(-.010,z+.0465,0),(-.017,z+.0465,0),(-.022,z+.043,1),(-.034,z+.0425,1)]
        o=plate('stufe%d'%i,Q,prof,[CH,top],1,capb=0)
        x=ang*i-lead; th=ang*i-sp*math.log1p(math.exp(min(x/sp,60))) if x/sp<60 else lead
        o.rotation_euler=(0,0,a0-th)
    top=-.055+n*HZ
    lathe('nabe',[(.085,-.07,0),(.085,top,0)]+arc(.055,top,.03,0,90,8,0)+[(.045,top+.026,0),(.0001,top+.018,1)],[CH,enamel('kn','#ff2f3c',None,rough=.12)],N=128)
# ---------------- 2: Blick durch die Lamellen ----------------
def blick(t=9.):
    CH=G['CH']; LM=metal('lam','#e9e5e4',.12); zc=-.42; R0=.56; hh=.40
    f=lambda r: zc+hh*math.sqrt(max(0,1-(r/R0)**2))
    # Iris = Arena von oben: Sitzreihen aus Emaille mit Metallkanten, zur Buehne hin absteigend, durch Gaenge geteilt
    sw=s5(.5,2.25,t); rows=[(.455,.385),(.380,.310),(.305,.235),(.230,.160)]
    for ri,(ro,rin) in enumerate(rows):
        zt=-.13-.07*ri; E=enamel('rang%d'%ri,['#ff3340','#ee2230','#d21826','#b01020'][ri],.5+.5*np.sin(RR*240),.002,rough=.2)
        m=12; gap=.020; tw=(1-sw)*(1.5 if ri%2 else -1.5)
        for q in range(m):
            h0=math.pi/m; ao=h0-gap/2/ro; ai=h0-gap/2/rin; A=np.linspace(-ao,ao,16); B=np.linspace(ai,-ai,16)
            Q=smooth(np.concatenate([np.stack([ro*np.cos(A),ro*np.sin(A)],1),np.stack([rin*np.cos(B),rin*np.sin(B)],1)]),.004,14)
            o=plate('sitz%d_%d'%(ri,q),Q,[(0,zc,0),(0,zt-.012,0),(-.003,zt-.003,0),(-.0065,zt,0),(-.0095,zt,0),(-.0125,zt-.003,1),(-.02,zt-.003,1)],[CH,E],1,capb=0); o.rotation_euler=(0,0,TAU*q/m+tw+ri*0)
    lathe('buehne',[(.150,zc,0),(.150,-.395,0)]+arc(.138,-.395,.012,0,90,6,0)+[(.125,-.386,0),(.0001,-.36,0)],[CH],N=128)
    lathe('dish',[(.846,zc,0),(.0001,zc,0)],[enamel('grund','#a81320',GRUND,.0035)]); lathe('wand',[(.846,-.1,0),(.846,zc,0)],[CH]); bezel()
    op=s5(.30,2.2,t); n=10; M=241; xs=np.linspace(-1,1,M); Rm=.843; d0=2*Rm/n
    for i in range(n):
        y0=(i-(n-1)/2)*d0*.985; hw=d0*.455; cs=[(-1,.0),(-1,.03),(-.93,.055),(-.70,.09),(-.35,.112),(0,.12),(.35,.112),(.70,.09),(.93,.055),(1,.03),(1,.0)]
        sg=1 if y0>0 else -1; V=[]
        for c,z in cs:
            yy=y0+c*hw; L=math.sqrt(max(Rm**2-yy*yy,1e-4)); x=xs*L; a=.43*op*np.exp(-(np.abs(x)/.47)**2.6)
            V.append(np.stack([x,sg*(abs(yy)+a*(1-abs(yy)/Rm)),np.full(M,z-.045)],1))
        rings('lam%d'%i,V[::-1],[0]*(len(cs)-1),[LM],closed=False)
def turm(t=9.):
    CH=G['CH']; lathe('dish',[(.846,-.08,0),(.0001,-.08,0)],[enamel('grund','#7a0d1a',GRUND,.0035)]); bezel()
    N=480; ph=np.arange(N)/N*TAU; n=8; gu=STUFE
    for i in range(n):
        k=i/(n-1); r=.815*(1-.83*k**.95); q=polyr(ph,3,1.,4.)*r; P=np.stack([q*np.cos(ph),q*np.sin(ph)],1); z=-.078+i*.075
        E=enamel('e%d'%i,ramp(k,[(0,'#a30f1e'),(.35,'#d8182a'),(.75,'#ff2b3a'),(1,'#ff4a48')]),gu,.003)
        o=plate('l%d'%i,P,[(0,z,0),(0,z+.055,0),(-.0035,z+.066,0),(-.010,z+.0705,0),(-.017,z+.0705,0),(-.022,z+.067,1),(-.034,z+.0665,1)] if i<n-1 else [(0,z,0),(0,z+.055,0),(-.0035,z+.066,0),(-.010,z+.0705,0),(-.05,z+.10,0),(-.09,z+.118,0)],[CH,E],1 if i<n-1 else 0,capb=0); o.rotation_euler=(0,0,math.radians(90+13.5*(n-1-i)))
if __name__=='__main__':
    m,var,t,px,spp,dst=sys.argv[1:7]; studio(int(px),int(spp)); t=float(t)
    {'A':lambda:treppe(var,t),'E':lambda:blick(t),'F':lambda:turm(t)}[m]()
    out(dst)
