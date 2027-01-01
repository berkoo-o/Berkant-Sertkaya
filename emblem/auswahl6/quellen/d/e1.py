# Entwurf 1: Kopf im roten Strickkragen.  e1.py <aus|ordner> <px> <spp> <bild|a-b> [hg1 hg2]
from fig import *
out,px,spp,fr=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; bg=sys.argv[5:7] or ['#ffc4d2','#ff7a9c']
s=setup(px,spp); world(color='#ffe6ea',strength=.26); backdrop(*bg)
W=porz('w','#f5ece0',rough=.42,coat=.3,sss=0)
d=np.load('fig_fein.npz'); V0=d['V']; F0=d['F']; keep=V0[:,2]>-1.62; F0=F0[keep[F0].all(1)]; ix=np.cumsum(keep)-1; V0=V0[keep]; F0=ix[F0]
PIV=np.array((0,.22,-1.2))
KN,NR=26,None
def pose(t):
    """t in s -> Hub, Drehung, Neigung, Schluss des Kragens"""
    up=s5(.0,1.42,t); 
    hub=.14-2.75*(1-up)+.10*np.sin(np.pi*ss(.80,2.05,t))**2
    yaw=math.radians(62)-math.radians(82)*s5(.98,2.28,t); roll=math.radians(5)*s5(1.2,2.25,t); pitch=math.radians(-3)*s5(1.2,2.25,t)+math.radians(7)*np.sin(np.pi*ss(.5,1.9,t))**2
    zu=1-s5(.05,1.14,t); return hub,yaw,roll,pitch,zu
def kopfpunkte(t):
    hub,yaw,roll,pitch,_=pose(t); R=np.array(Euler((pitch,roll,yaw)).to_matrix()); return (V0-PIV)@R.T+PIV+np.array((0,0,hub))
def weit(P,z,rx,ry,yc,g,b_=.13):
    """Dehnt die Ellipse (rx,ry) um (0,yc) gerade so weit, dass der Kopf in der Hoehe z mit Abstand g hineinpasst"""
    k=np.exp(-((P[:,2]-z)/b_)**4); x=P[:,0]; y=P[:,1]-yc; h=np.hypot(x,y)+1e-9; x=x*(1+g/h); y=y*(1+g/h); m=np.max(np.hypot(x/rx,y/ry)*k); q=1+.05*np.log1p(np.exp(min((m-1)/.05,60)))-.05*np.log(2)*np.exp(-abs(m-1)*20)*0; return rx*q,ry*q
REST=[(-1.62,.56,.60,.30,0),(-1.25,.62,.72,.12,0),(-.88,.70,.88,-.02,0),(-.74,.82,1.0,-.03,.5),(-.82,.95,1.12,-.02,1),(-1.10,1.02,1.17,.03,1),(-1.42,1.00,1.13,.10,1),(-1.68,.92,1.04,.16,1)]
ZUZ=[(-1.55,.50,.54,.24),(-1.20,.26,.27,.18),(-.80,.09,.09,.12),(-.52,.20,.20,.10),(-.66,.42,.43,.10),(-1.02,.62,.65,.12),(-1.38,.80,.86,.17),(-1.68,.96,1.05,.21)]
def kragen(t,P):
    zu=pose(t)[4]; o=[]
    for (z,x,y,c,a),(z1,x1,y1,c1) in zip(REST,ZUZ):
        z_=lerp(z,z1,zu); x_=lerp(x,x1,zu); y_=lerp(y,y1,zu); c_=lerp(c,c1,zu); g=.07+.26*a
        o.append((z_,*weit(P,z_,x_,y_,c_,g),c_))
    return o[::-1]
R=garn('garn','#e3202c',KN,dark='#a30f1a'); R2=garn('garn2','#e3202c',38,dark='#a30f1a'); FL=mat('flaum','#f0454e',rough=.9,sheen=.4)
body=[(-1.40,.60,.70,.24),(-1.62,.85,.90,.25),(-1.78,1.22,1.0,.26),(-1.98,1.66,1.06,.27),(-2.25,2.02,1.12,.28),(-2.7,2.22,1.16,.28),(-3.5,2.3,1.16,.28)][::-1]
def flaum(name,ob,n,seed,L=.055):
    """feine Haerchen, fest an Garnpunkten verankert"""
    rg=np.random.default_rng(seed); cu=ob.data; S=[]
    for sp in cu.splines:
        a=np.empty(len(sp.points)*4,np.float32); sp.points.foreach_get('co',a); r=np.empty(len(sp.points),np.float32); sp.points.foreach_get('radius',r); S.append((a.reshape(-1,4)[:,:3],r))
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=.0016; c.bevel_resolution=0
    for _ in range(n):
        P,r=S[rg.integers(len(S))]; i=rg.integers(len(P)-3); T=P[i+1]-P[i]; T/=np.linalg.norm(T); q=rg.normal(size=3); q2=rg.normal(size=3); l=L*rg.uniform(.5,1.4)
        N=q-T*(q@T); N/=np.linalg.norm(N); B=np.cross(T,N); k=np.linspace(0,1,5)[:,None]; p=P[i]+N*r[i]*.95+(N*.7+T*q2[0]*.6)*l*k+B*q2[1]*l*.6*k**2+T*q2[2]*l*.4*k**2
        sp=c.splines.new('POLY'); sp.points.add(4); sp.points.foreach_set('co',np.c_[p,np.ones(5)].astype(np.float32).ravel()); sp.points.foreach_set('radius',np.array((1,1,.9,.7,.3),np.float32))
    c.materials.append(FL); return link(bpy.data.objects.new(name,c))
BR=int(round(rev(body)[1]*38/.80)); FM=mat('f','#6d0b13',rough=.9)
def pulli(P):
    o=[]
    for z,x,y,c in body:
        o.append((z,*weit(P,z,x,y,c,.11,.2),c))
    f,_=rev(o); NV[0]=BR; op=knit('pulli',f,38,range(1,BR-1),R2,r=.185); fl=flaum('fl2',op,2600,5)
    v,u=np.meshgrid(np.linspace(0,1,60),np.linspace(0,1,128,endpoint=False),indexing='ij'); e=1e-3; Q=f(u,v); N=np.cross(f(u+e,v)-f(u-e,v),f(u,np.minimum(v+e,1))-f(u,np.maximum(v-e,0))); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    return [op,fl,grid('futter',Q-N*SGN*.045,FM)]
SGN=1
NREIH=int(round(rev([r[:4] for r in REST][::-1])[1]*KN/.80))
cam=camera(85); look(cam,(2.6,-9.45,.45),(-.02,0,-.56))
area('key',(-5.6,-3.6,3.6),(0,0,-.5),2.0,560,(1,.96,.9)); area('rim',(4,3.4,2.5),(0,0,-.5),2,420,(1,.9,.9)); area('fill',(4,-5,0),(0,0,0),4,45,(1,.8,.85))
tmp=[]
def stelle(t):
    for o in tmp: q=o.data; bpy.data.objects.remove(o); (bpy.data.meshes if isinstance(q,bpy.types.Mesh) else bpy.data.curves).remove(q)
    tmp.clear(); P=kopfpunkte(t); tmp.append(mesh('kopf',P,F0,W)); tmp.extend(pulli(P)); fk,_=rev(kragen(t,P),wmin=.62*pose(t)[4]); NV[0]=NREIH
    o=knit('kragen',fk,KN,range(1,NREIH-1),R,r=.185); tmp.append(o); tmp.append(flaum('fl',o,2200,3))
if '-' in fr or ',' in fr:
    a=[int(x) for x in fr.split(',')] if ',' in fr else range(*map(int,fr.split('-')))
    for i in a: stelle(min(i/12.5,2.32)); print(i,render(f'{out}/{i:03d}.png'),flush=True)
    print('FERTIG',flush=True)
else: stelle(float(fr)); print(render(out)); print('FERTIG')
